"""Actual HTTP + Chromium integration, independent source-event comparison."""
import json
import faulthandler
import os
import sys
import threading
import time
import tempfile
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from S20_WEB_SERVER import Session, make_server, public_state
from S19_HUMAN_CLI import Terminal, digest

# Test-only diagnostics. Never export session tokens or private engine state.
diag = {"stage": "startup", "url": None, "held_get": 0, "held_post": 0,
        "ledger_verified": False, "rejection_trace": False}
def mark(stage):
    diag["stage"] = stage
    print("DIAG", stage, flush=True)

def watchdog():
    print("DIAG WATCHDOG TIMEOUT", {k:v for k,v in diag.items() if k != "url"}, flush=True)
    faulthandler.dump_traceback(file=sys.stderr, all_threads=True)
    try:
        if diag["url"]:
            with urllib.request.urlopen(diag["url"] + "/api/state", timeout=3) as response:
                v=json.load(response)
            print("DIAG PUBLIC", json.dumps({k:v.get(k) for k in ("status","revision","feedback","choice")}), flush=True)
    except Exception as exc:
        print("DIAG public query failed", type(exc).__name__, flush=True)
    print("DIAG screenshots: existing checkpoints only; sync Playwright cannot safely capture from watchdog thread", flush=True)
    os._exit(124)

def main():
    session=Session(19001)
    server=make_server(session,0)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url="http://127.0.0.1:"+str(server.server_port)
    diag["url"]=url
    def state():
        return json.load(urllib.request.urlopen(url+"/api/state",timeout=5))
    def send(data,token=None):
        req=urllib.request.Request(url+"/api/choice",json.dumps(data).encode(),
            {"Content-Type":"application/json","X-Session-Token":token or session.token})
        try:
            return urllib.request.urlopen(req,timeout=5).status
        except urllib.error.HTTPError as e:
            return e.code
    def wait(old=None):
        for _ in range(500):
            v=state()
            if v["status"]=="blocked":
                raise AssertionError("engine blocked")
            if v["choice"] and v["choice"]["id"]!=old:
                return v
            time.sleep(.02)
        raise AssertionError("prompt timeout")
    def privacy(v):
        forbidden={"deck","discard_pile","rng","seed","pre_state","post_state","agenda_tech_choices","_s19_place","_s19_ag04"}
        def check(x):
            if isinstance(x,dict):
                assert not forbidden.intersection(x),x.keys()
                for y in x.values():check(y)
            elif isinstance(x,list):
                for y in x:check(y)
        check(v)
    mark("Chromium start")
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,timeout=20000)
        page=browser.new_page(viewport={"width":1920,"height":1080})
        page.set_default_timeout(20000)
        page.set_default_navigation_timeout(20000)
        mark("Chromium ready")
        Path("s20-evidence").mkdir(exist_ok=True)
        print("Chromium",browser.version)
        page.goto(url)
        page.get_by_role("button",name="새 게임 시작").wait_for()
        page.screenshot(path="s20-evidence/menu.png")
        page.get_by_role("button",name="새 게임 시작").click()
        v=wait()
        page.locator("#choices button").first.wait_for()
        page.screenshot(path="s20-evidence/setup.png")
        old=v["choice"]["id"]
        assert send({"id":old,"index":-1})==400
        assert send({"id":old,"index":True})==400
        assert send({"id":old,"index":0},"wrong")==403
        assert state()==v
        page.reload()
        page.get_by_text(v["choice"]["caption"],exact=True).wait_for()
        assert state()==v
        # All setup choices explicit; no injected engine state.
        picks=[]
        while not any(str(o).startswith("place ") for o in v["choice"]["options"]):
            c=v["choice"];privacy(v)
            expect(page.locator("#choices")).to_have_attribute("data-prompt-id",c["id"])
            expect(page.locator("#choices button").first).to_be_enabled()
            page.locator("#choices button").first.click()
            picks.append(0)
            v=wait(c["id"])
            page.get_by_text(v["choice"]["caption"],exact=True).wait_for()
        mark("game setup complete")
        c=v["choice"];privacy(v)
        before=v["state"]
        i=next(i for i,o in enumerate(c["options"]) if str(o).startswith("place ECON-F :"))
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",c["id"])
        expect(page.locator("#choices button").first).to_be_enabled()
        tile=page.locator("#board button").filter(has_text="ECON-F")
        tile.wait_for()
        expect(tile).to_be_enabled()
        page.screenshot(path="s20-evidence/board-before.png")
        # Hold one genuine old response, let newer polls complete first.
        held=[]
        def delay_one(route):
            if not held:
                mark("basic old GET fetch start")
                response=route.fetch(timeout=10000)
                held.append((route,response))
                diag["held_get"]=1
                mark("basic old GET fetch complete")
            else:
                route.continue_()
        page.route("**/api/state",delay_one)
        for _ in range(30):
            page.wait_for_timeout(100)
            if held:break
        assert held and held[0][1].json()["choice"]["id"]==c["id"]
        mark("ECON-F click start")
        tile.click()
        mark("ECON-F click complete")
        picks.append(i)
        after=wait(c["id"])
        assert send({"id":c["id"],"index":i})==409
        assert state()==after
        privacy(after)
        assert after["state"]["players"]!=before["players"]
        original=session.game.events
        assert original[-1]["action"]=="ECON-F",original[-1]["action"]
        assert after["state"]["events"][-1]["step"]==original[-1]["step"]
        assert after["state"]["events"][-1]["action"]==original[-1]["action"]
        assert after["state"]["players"]==public_state(session.game)["players"]
        # Compare identical choices through original Terminal, including full events.
        class StopReplay(Exception):pass
        class Replay(Terminal):
            def __init__(self):
                super().__init__(output=lambda _:None)
                self.game=None
                self.i=0
            def order_choices(self,game):
                self.game=game
                return super().order_choices(game)
            def ask(self,caption,options=None,default=None):
                if self.i==len(picks):raise StopReplay()
                value=picks[self.i];self.i+=1
                return value
        replay=Replay()
        try:replay.run(seed=19001)
        except StopReplay:pass
        assert replay.game.snap()==session.game.snap()
        assert replay.game.events==original
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",after["choice"]["id"])
        diag["ledger_verified"]=True
        mark("ECON-F prefix verified")
        print("PASS ECON-F locator prefix",len(picks),digest(replay.game.snap()),digest(original),flush=True)
        before_delayed=(digest(session.game.snap()),digest(session.game.events))
        mark("basic old GET deliver start")
        with page.expect_response(lambda response: response.request == held[0][0].request, timeout=20000) as delivered:
            held[0][0].fulfill(response=held[0][1])
        mark("basic old GET response event received; finished wait start")
        assert delivered.value.finished() is None
        diag["held_get"]=0
        mark("basic old GET finished")
        assert delivered.value.json()["revision"]==v["revision"]
        page.wait_for_timeout(200)
        assert before_delayed==(digest(session.game.snap()),digest(session.game.events))
        assert page.locator("#choices").get_attribute("data-prompt-id")==after["choice"]["id"]
        page.unroute("**/api/state",delay_one)
        assert state()==after
        mark("basic delayed GET verification complete")
        print("PASS delayed old GET delivered after newer revision",flush=True)
        Path("s20-evidence").mkdir(exist_ok=True)
        page.screenshot(path="s20-evidence/board.png")
        print("prefix",len(picks),digest(replay.game.snap()),digest(original))
        print("viewport",page.locator("body").evaluate("(b)=>({width:b.scrollWidth,height:b.scrollHeight,viewportWidth:innerWidth,viewportHeight:innerHeight})"),flush=True)
        # Separate adversarial duplicate DOM click on the current finish choice.
        expect(page.locator("#choices button").first).to_be_enabled()
        old=after["choice"]["id"]
        with page.expect_request(lambda req:req.url.endswith("/api/choice") and req.method=="POST"):
            page.locator("#choices button").first.evaluate("(b)=>{b.click();b.click()}")
        after=wait(old)
        assert sum(e["action"]=="ECON-F" for e in session.game.events)==1
        print("PASS duplicate DOM click; next prompt",after["choice"]["caption"],flush=True)
        # Race two valid submissions for same pending prompt.
        c=after["choice"]
        with ThreadPoolExecutor(2) as pool:
            results=list(pool.map(lambda _:send({"id":c["id"],"index":0}),range(2)))
        assert sorted(results)==[200,409],results
        v=wait(c["id"]);privacy(v)
        mark("duplicate and concurrent input verification complete")
        # New local session: legal reservation then deliberate premature approval.
        private_rejection=tempfile.TemporaryDirectory(prefix='ui3-reject-private-')
        reject=Session(19001,record_dir=private_rejection.name,aliases={'N01':'anonymous_test_n01'});srv=make_server(reject,0)
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        reject_url="http://127.0.0.1:"+str(srv.server_port)
        diag["url"]=reject_url
        diag["ledger_verified"]=False
        mark("rejection session created")
        def rs():return json.load(urllib.request.urlopen(reject_url+"/api/state",timeout=5))
        def rw(old=None):
            for _ in range(500):
                q=rs();assert q["status"]!="blocked",q["feedback"]
                if q["choice"] and q["choice"]["id"]!=old:return q
                time.sleep(.02)
            raise AssertionError("rejection prompt timeout")
        page.goto(reject_url);page.get_by_role("button",name="새 게임 시작").click()
        q=rw()
        def choose_q(q,index):
            c=q["choice"];expect(page.locator("#choices")).to_have_attribute("data-prompt-id",c["id"])
            option=c["options"][index]
            if isinstance(option,str) and option.startswith("place "):
                aid=option.split()[1]
                category={"ECON":"경제","POL":"정치","MIL":"군사","TECH":"기술","REINFORCE":"증원","NU":"궁극기"}[aid.split("-")[0]]
                page.locator(".board-categories").get_by_role("button",name=category,exact=True).click()
                page.locator('[data-action-id="%s"]' % aid).click()
            else:
                target=page.locator('#choices button[data-option-index="%s"]' % index)
                for _ in range(32):
                    if target.count():break
                    next_button=page.locator(".choice-page button").last
                    assert next_button.count() and next_button.is_enabled()
                    next_button.click()
                expect(target).to_be_enabled()
                target.click()
            return rw(c["id"])
        while not any(str(o).startswith("place ") for o in q["choice"]["options"]):q=choose_q(q,0)
        i=next(i for i,o in enumerate(q["choice"]["options"]) if o.startswith("place ECON-GROWTH :"))
        q=choose_q(q,i)
        mark("ECON-GROWTH reserved")
        assert "ACTION_AFTER" in q["choice"]["caption"]
        i=q["choice"]["options"].index("approve ECON-GROWTH")
        snap=digest(reject.game.snap()); count=len(reject.game.events)
        # Force the real POST acknowledgement to arrive after the newer
        # engine result has already been rendered, plus hold a real old GET.
        held_get=[]; held_post=[]
        def hold_old(route):
            if not held_get:
                mark("rejection old GET fetch start")
                held_get.append((route,route.fetch(timeout=10000)))
                diag["held_get"]=1
                mark("rejection old GET fetch complete")
            else:route.continue_()
        def hold_receipt(route):
            mark("rejection POST fetch start")
            held_post.append((route,route.fetch(timeout=10000)))
            diag["held_post"]=1
            mark("rejection POST fetch complete")
        page.route("**/api/state",hold_old)
        page.route("**/api/choice",hold_receipt)
        for _ in range(30):
            page.wait_for_timeout(100)
            if held_get:break
        assert held_get and held_get[0][1].json()["revision"]==q["revision"]
        old_choice=q["choice"]["id"]
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",old_choice)
        mark("approval click start")
        page.locator("#choices button").nth(i).click()
        mark("approval click complete")
        for _ in range(30):
            page.wait_for_timeout(100)
            if held_post:break
        assert held_post and held_post[0][1].status==200
        mark("server rejection wait start")
        q=rw(old_choice)
        mark("server rejection received")
        assert digest(reject.game.snap())==snap
        assert len(reject.game.events)==count+1 and not reject.game.events[-1]["legality"]
        assert reject.game.events[-1]["action"]=="APPROVE_ECON-GROWTH"
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",q["choice"]["id"])
        diag["ledger_verified"]=True
        mark("rejection ledger and prompt verified")
        trace=reject.terminal.last_rejection
        print("REJECTION_TRACE",json.dumps(dict(trace=trace,server_feedback=q["feedback"],revision=q["revision"],event_reason=reject.game.events[-1]["skip_reason"],before_sha=snap,after_sha=digest(reject.game.snap()))),flush=True)
        diag["rejection_trace"]=True
        assert trace["terminal_result"] is True and trace["direct_rejection"] is True,trace
        assert "threshold or cost unmet" in q["feedback"],q["feedback"]
        expect(page.locator("#notice")).to_have_text(q["feedback"])
        expect(page.locator("#notice")).to_have_attribute("data-revision",str(q["revision"]))
        mark("DOM feedback verified")
        # Deliver actual older GET, then the HTTP acknowledgement.
        mark("rejection old GET deliver start")
        with page.expect_response(lambda response: response.request == held_get[0][0].request, timeout=20000) as delivered_old:
            held_get[0][0].fulfill(response=held_get[0][1])
        mark("rejection old GET response event received; finished wait start")
        assert delivered_old.value.finished() is None
        diag["held_get"]=0
        mark("rejection old GET deliver complete")
        assert delivered_old.value.json()["revision"]<q["revision"]
        mark("held POST deliver start")
        # The DIAG run proved that Response.finished() on this fulfilled POST
        # never resolved, despite its response event. Observe actual application
        # consumption instead: its busy flag is cleared only after fetch settles
        # and the subsequent refresh completes. No product hooks or DOM writes.
        assert page.evaluate("busy") is True
        assert held_post[0][1].json()["accepted"] is True
        page.screenshot(path="s20-evidence/rejection-before-receipt.png",timeout=10000)
        with page.expect_response(lambda response: response.request == held_post[0][0].request, timeout=20000) as delivered_post:
            held_post[0][0].fulfill(response=held_post[0][1])
        assert delivered_post.value.status==200
        mark("held POST response event received; application consumption wait start")
        # wait_for_function uses string evaluation blocked by the real CSP.
        # Poll the same read-only page.evaluate already proven above, bounded
        # by monotonic time and the process watchdog; retain the DOM oracle.
        deadline=time.monotonic()+15
        while page.evaluate("busy") is not False:
            assert time.monotonic()<deadline,"POST receipt not consumed"
            page.wait_for_timeout(50)
        expect(page.locator("#choices button").first).to_be_enabled(timeout=15000)
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",q["choice"]["id"])
        expect(page.locator("#notice")).to_have_text(q["feedback"])
        expect(page.locator("#notice")).to_have_attribute("data-revision",str(q["revision"]))
        assert rs()==q and digest(reject.game.snap())==snap and len(reject.game.events)==count+1
        diag["held_post"]=0
        mark("held POST delivered and consumed by application")
        mark("route removal start")
        page.unroute("**/api/state",hold_old);page.unroute("**/api/choice",hold_receipt)
        mark("route removal complete")
        expect(page.locator("#choices button").first).to_be_enabled()
        # Observe actual equal-revision polling, not just a timeout.
        mark("equal revision polls start")
        for _ in range(2):
            with page.expect_response(lambda response:response.url.endswith("/api/state"), timeout=20000) as polled:
                pass
            assert polled.value.finished() is None
            assert polled.value.json()["revision"]==q["revision"]
            expect(page.locator("#notice")).to_have_text(q["feedback"])
        assert rs()==q and digest(reject.game.snap())==snap and len(reject.game.events)==count+1
        mark("equal revision polls complete; menu navigation start")
        page.get_by_role("button",name="거래소",exact=True).click()
        expect(page.locator("#notice")).to_have_text(q["feedback"])
        assert rs()==q
        page.get_by_role("button",name="게임판",exact=True).click()
        mark("menu navigation complete; reload start")
        page.reload()
        mark("reload complete")
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",q["choice"]["id"])
        expect(page.locator("#notice")).to_have_text(q["feedback"])
        assert rs()==q
        print("PASS rejection feedback delayed receipt, stale GET, equal revision polls, menu and reload",flush=True)
        privacy(q)
        page.screenshot(path="s20-evidence/rejection.png")
        print("PASS actual engine rejection feedback and unchanged snap",snap,digest(reject.game.events),flush=True)
        # Follow-up legal finish advances the same match and clears old rejection.
        mark("legal follow-up start")
        q=choose_q(q,q["choice"]["options"].index("finish action"))
        assert q["feedback"]==""
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",q["choice"]["id"])
        expect(page.locator("#notice")).to_have_text("")
        assert reject.game.events[-1]["action"]=="ADVANCE"
        print("PASS legal follow-up clears rejection",flush=True)
        # Independent operator-only JSON validation of actual engine rejection,
        # preserved event provenance, input ownership and later legal continuation.
        assert reject.abort("focused rejection evidence captured")
        assert reject.record.saved and reject.record.save_error is None
        raw=json.loads(Path(reject.record.path).read_text(encoding="utf-8"))
        errors=[e for e in raw["errors"] if e["kind"]=="ENGINE_REJECTED"]
        assert len(errors)==1,errors
        err=errors[0]
        rejected_input=next(x for x in raw["inputs"] if x["sequence"]==err["input_sequence"])
        assert err["prompt_id"]==old_choice==rejected_input["prompt_id"]
        assert err["actor"]==rejected_input["actor"]
        assert err["participant_id"]==rejected_input["participant_id"]
        assert err["engine_event_action"]=="APPROVE_ECON-GROWTH"
        assert err["engine_event_step"]==reject.game.events[count]["step"]
        assert err["followup_legal_input_sequence"] is not None
        assert rejected_input["engine_outcome"]=="ENGINE_REJECTED"
        assert rejected_input["input_receipt"] is True
        assert rejected_input["engine_event_action"]=="APPROVE_ECON-GROWTH"
        assert raw["outcome"]=="ABORTED"
        assert raw["state_sha256"]==digest(raw["game_state"])
        assert raw["event_sha256"]==digest(raw["events"])
        print("PASS real rejected ECON-GROWTH input and structured operator-only JSON event linkage",
              err["engine_event_step"],err["input_sequence"],err["followup_legal_input_sequence"],flush=True)
        private_rejection.cleanup()

        mark("legal follow-up complete; rejection HTTP shutdown start")
        srv.shutdown();srv.server_close()
        mark("rejection HTTP shutdown complete; browser close start")
        browser.close()
        mark("browser close complete; Playwright context exit start")
    mark("Playwright context exit complete; initial HTTP shutdown start")
    server.shutdown();server.server_close()
    mark("initial HTTP shutdown complete")
    print("PASS actual Chromium, HTTP, reload, invalid/stale/duplicate input, original S19 snapshot and event equality, public field check")
if __name__=="__main__":
    # Bound the whole test, including response.finished and shutdown.
    faulthandler.enable()
    timer=threading.Timer(180,watchdog)
    timer.daemon=True
    faulthandler.dump_traceback_later(195,exit=True)
    timer.start()
    try:
        main()
    finally:
        timer.cancel()
        faulthandler.cancel_dump_traceback_later()
