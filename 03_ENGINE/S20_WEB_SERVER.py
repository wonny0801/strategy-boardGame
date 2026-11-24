"""Local pass-and-play web bridge. No rules implemented in HTTP handlers."""
import argparse
import json
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from S19_HUMAN_CLI import Terminal, S19HumanGame, NAMES, GENERAL, BASICS, APPROVALS, NU_EFFECTS, action_description

ASSETS = Path(__file__).with_name("s20_ui")
PLAYER_FIELDS = ("G","O","VP","P","B","M","R","Q","S","C","D","I","workers","temp","objective","used","claimed","rate","final_breakdown")
ACTIONS = sorted(set(GENERAL) | set(BASICS) | set(APPROVALS) | set(NU_EFFECTS) | {"MIL-VICTORY","REINFORCE-A","REINFORCE-B"})

def public_state(game):
    s = game.snap()
    return dict(round=game.r, phase=game.phase, turn=game.current(),
        oil_prices={n:max(8,20-game.p(n).D-(2 if n=="N01" else 0)) for n in s["players"]},
        upkeep={n:max(0,game.oil_cost(game.p(n).B)-(1 if game.agenda_05 else 0)) for n in s["players"]},
        agenda_chair=game.agenda_chair if game.phase in ("agenda","industry") else None,
        turn_phase=game.turn_phase, order=list(game.order), ended=game.ended,
        occupied=s["occupied"], closed=s["closed"], tech_owners=s["tech_owners"],
        tx_owner=s["tx_owner"], market_owner=s["market_owner"], U=s["U"],
        industry_levels=s["industry_levels"], influence=s["influence"],
        agenda_card=game.agenda_card if game.phase in ("agenda","industry") else None,
        players={n:{k:p[k] for k in PLAYER_FIELDS if k in p} for n,p in s["players"].items()},
        events=[dict(step=e["step"],round=e["round"],action=e["action"],player=e["player"])
                for e in game.events[-40:]])

class BrowserTerminal(Terminal):
    def __init__(self, session):
        super().__init__(output=lambda _: None)
        self.session = session
        self.game = None
        self.feedback = ""
        self.last_rejection = None  # operator/test only; never serialized

    def submit(self, game, method, *args, **kwargs):
        self.feedback = ""
        event_count = len(game.events)
        before = game.snap() if method == "approve" else None
        result = super().submit(game, method, *args, **kwargs)
        # Legacy Game.approve can return a truthy record with legality=False.
        # Terminal.submit only treats literal False as rejection. Normalize
        # the direct approval record here, not nested child events of place.
        direct_rejection = method == "approve" and any(
            e.get("legality") is False and e.get("player") == args[0]
            and e.get("action") == "APPROVE_" + args[1]
            for e in game.events[event_count:])
        if direct_rejection:
            if game.snap() != before:
                raise AssertionError("Rejected approval changed gameplay state")
            if result:
                self.errors += 1
        if not result or direct_rejection:
            # Map only known public rejection classes, never arbitrary exception text.
            reasons = {"threshold/cost unmet": "threshold or cost unmet", "not reserved or already closed": "reservation unavailable", "historical mode / reservation / B60 / G120 / prior owner": "market acquisition conditions unmet", "illegal boundary / foreign player / ended": "action not permitted at this boundary"}
            reason = next((reasons[e.get("skip_reason")] for e in reversed(game.events[event_count:]) if not e.get("legality") and e.get("skip_reason") in reasons), "conditions not met or action not permitted")
            self.feedback = "Engine rejected: " + method + " — " + reason + "; choose again if available."
            self.last_rejection = dict(method=method, terminal_result=result, direct_rejection=direct_rejection, reason=reason, feedback=self.feedback)
            return False
        return result

    def public(self, game):
        self.game = game

    def order_choices(self, game):
        self.game = game
        return super().order_choices(game)

    def live_tech_choice(self, game, n, tier, available, source):
        self.game = game
        return super().live_tech_choice(game,n,tier,available,source)

    def ask(self, caption, options=None, default=None):
        # All S19 decisions are finite lists. Never invent a default.
        if not options:
            raise RuntimeError("Unsupported unbounded prompt")
        start = time.monotonic()
        result = self.session.wait_choice(self.game, caption, list(options), self.feedback)
        self.feedback = ""
        self.inputs.append({"question": caption, "options": list(options), "input": str(result+1)})
        self.timing.append({"question": caption, "elapsed_s": time.monotonic()-start, "source": "browser_unverified"})
        return result

class Session:
    def __init__(self, seed=19001):
        self.cv = threading.Condition()
        self.seed = seed
        self.pending = None
        self.answer = None
        self.status = "menu"
        self.view = {}
        self.game = None
        self.token = secrets.token_urlsafe(32)
        self.revision = 0
        self.feedback = ""
        self.terminal = None

    def start(self):
        with self.cv:
            if self.status != "menu":
                return False
            self.status = "running"
            self.revision += 1
            threading.Thread(target=self.run, daemon=True).start()
            return True

    def run(self):
        try:
            terminal = BrowserTerminal(self)
            self.terminal = terminal
            game = terminal.run(seed=self.seed)
            with self.cv:
                self.game = game
                self.view = public_state(game)
                self.status = "ended"
                self.revision += 1
                self.cv.notify_all()
        except Exception:
            # No traceback, raw engine object or seed crosses HTTP.
            with self.cv:
                self.pending = None
                self.status = "blocked"
                self.feedback = "Engine session stopped; consult local operator log."
                self.revision += 1
                self.cv.notify_all()
            import traceback
            traceback.print_exc()

    def wait_choice(self, game, caption, options, feedback=""):
        with self.cv:
            self.game = game
            self.view = public_state(game) if game else {}
            if game:
                self.view["board"] = [
                    dict(id=a, description=action_description(game,game.current(),a), unlimited=a in BASICS, round_locked=a in ("POL-H","POL-SPECIAL","TECH-INNOV","MIL-VICTORY") and game.r<4)
                    for a in ACTIONS]
            self.view = json.loads(json.dumps(self.view))
            self.feedback = feedback
            self.revision += 1
            self.answer = None
            self.pending = dict(id=secrets.token_urlsafe(18), caption=caption,
                                options=options, actor=(caption.split()[0].rstrip(":") if caption.split()[0].rstrip(":") in NAMES else (game.current() if game and game.phase=="actions" else None)))
            self.cv.notify_all()
            while self.answer is None:
                self.cv.wait()
            answer = self.answer
            self.answer = None
            return answer

    def snapshot(self):
        with self.cv:
            # Immutable serialized copy; never inspect a running engine here.
            return json.loads(json.dumps(dict(status=self.status, state=self.view,
                choice=self.pending, token=self.token, revision=self.revision, feedback=self.feedback)))

    def choose(self, request):
        with self.cv:
            p = self.pending
            if not p or request.get("id") != p["id"]:
                return 409
            i = request.get("index")
            if type(i) is not int or not 0 <= i < len(p["options"]):
                return 400
            self.pending = None
            self.revision += 1
            self.feedback = ""
            self.answer = i
            self.cv.notify_all()
            return 200

def make_server(session, port=8765):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, data, mime="application/json"):
            if isinstance(data, dict):
                data = json.dumps(data, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(data)

        def valid_host(self):
            return self.headers.get("Host") == "127.0.0.1:%d" % self.server.server_port

        def do_GET(self):
            if not self.valid_host():
                return self.reply(403, {})
            if self.path == "/api/state":
                return self.reply(200, session.snapshot())
            files = {"/":("index.html","text/html; charset=utf-8"),
                     "/style.css":("style.css","text/css"),
                     "/app.js":("app.js","text/javascript")}
            if self.path not in files:
                return self.reply(404,{})
            name,mime = files[self.path]
            self.reply(200,(ASSETS/name).read_bytes(),mime)

        def do_POST(self):
            if not self.valid_host() or self.headers.get("X-Session-Token") != session.token:
                return self.reply(403,{})
            if self.headers.get("Origin") not in (None, "http://127.0.0.1:%d" % self.server.server_port):
                return self.reply(403,{})
            try:
                size = int(self.headers.get("Content-Length","0"))
                if not 0 < size <= 4096:
                    raise ValueError()
                data = json.loads(self.rfile.read(size))
                if not isinstance(data,dict):
                    raise ValueError()
            except (ValueError, UnicodeError):
                return self.reply(400,{})
            if self.path == "/api/start":
                code = 200 if session.start() else 409
            elif self.path == "/api/choice":
                code = session.choose(data)
            else:
                code = 404
            self.reply(code,dict(accepted=code==200, meaning="input receipt only; engine outcome follows in state"))
    return ThreadingHTTPServer(("127.0.0.1",port),Handler)

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--seed",type=int,default=19001)
    args=parser.parse_args()
    server=make_server(Session(args.seed),args.port)
    print("Open http://127.0.0.1:%d" % server.server_port,flush=True)
    server.serve_forever()
