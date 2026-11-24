"""Actual HTTP + Chromium integration, independent source-event comparison."""
import json
import threading
import time
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from S20_WEB_SERVER import Session, make_server, public_state
from S19_HUMAN_CLI import Terminal, digest

def main():
    session=Session(19001)
    server=make_server(session,0)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url="http://127.0.0.1:"+str(server.server_port)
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
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        page=browser.new_page(viewport={"width":1920,"height":1080})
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
                response=route.fetch()
                held.append((route,response))
            else:
                route.continue_()
        page.route("**/api/state",delay_one)
        for _ in range(30):
            page.wait_for_timeout(100)
            if held:break
        assert held and held[0][1].json()["choice"]["id"]==c["id"]
        tile.click()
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
        print("PASS ECON-F locator prefix",len(picks),digest(replay.game.snap()),digest(original),flush=True)
        before_delayed=(digest(session.game.snap()),digest(session.game.events))
        with page.expect_response(lambda response: response.request == held[0][0].request) as delivered:
            held[0][0].fulfill(response=held[0][1])
        assert delivered.value.finished() is None
        assert delivered.value.json()["revision"]==v["revision"]
        page.wait_for_timeout(200)
        assert before_delayed==(digest(session.game.snap()),digest(session.game.events))
        assert page.locator("#choices").get_attribute("data-prompt-id")==after["choice"]["id"]
        page.unroute("**/api/state",delay_one)
        assert state()==after
        print("PASS delayed old GET delivered after newer revision")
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
        # New local session: legal reservation then deliberate premature approval.
        reject=Session(19001);srv=make_server(reject,0)
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        reject_url="http://127.0.0.1:"+str(srv.server_port)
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
            page.locator("#choices button").nth(index).click()
            return rw(c["id"])
        while not any(str(o).startswith("place ") for o in q["choice"]["options"]):q=choose_q(q,0)
        i=next(i for i,o in enumerate(q["choice"]["options"]) if o.startswith("place ECON-GROWTH :"))
        q=choose_q(q,i)
        assert "ACTION_AFTER" in q["choice"]["caption"]
        i=q["choice"]["options"].index("approve ECON-GROWTH")
        snap=digest(reject.game.snap()); count=len(reject.game.events)
        # Force the real POST acknowledgement to arrive after the newer
        # engine result has already been rendered, plus hold a real old GET.
        held_get=[]; held_post=[]
        def hold_old(route):
            if not held_get:
                held_get.append((route,route.fetch()))
            else:route.continue_()
        def hold_receipt(route):
            held_post.append((route,route.fetch()))
        page.route("**/api/state",hold_old)
        page.route("**/api/choice",hold_receipt)
        for _ in range(30):
            page.wait_for_timeout(100)
            if held_get:break
        assert held_get and held_get[0][1].json()["revision"]==q["revision"]
        old_choice=q["choice"]["id"]
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",old_choice)
        page.locator("#choices button").nth(i).click()
        for _ in range(30):
            page.wait_for_timeout(100)
            if held_post:break
        assert held_post and held_post[0][1].status==200
        q=rw(old_choice)
        assert digest(reject.game.snap())==snap
        assert len(reject.game.events)==count+1 and not reject.game.events[-1]["legality"]
        assert reject.game.events[-1]["action"]=="APPROVE_ECON-GROWTH"
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",q["choice"]["id"])
        trace=reject.terminal.last_rejection
        print("REJECTION_TRACE",json.dumps(dict(trace=trace,server_feedback=q["feedback"],revision=q["revision"],event_reason=reject.game.events[-1]["skip_reason"],before_sha=snap,after_sha=digest(reject.game.snap()))),flush=True)
        assert trace["terminal_result"] is True and trace["direct_rejection"] is True,trace
        assert "threshold or cost unmet" in q["feedback"],q["feedback"]
        expect(page.locator("#notice")).to_have_text(q["feedback"])
        expect(page.locator("#notice")).to_have_attribute("data-revision",str(q["revision"]))
        # Deliver actual older GET, then the HTTP acknowledgement.
        with page.expect_response(lambda response: response.request == held_get[0][0].request) as delivered_old:
            held_get[0][0].fulfill(response=held_get[0][1])
        assert delivered_old.value.finished() is None
        assert delivered_old.value.json()["revision"]<q["revision"]
        with page.expect_response(lambda response: response.request == held_post[0][0].request) as delivered_post:
            held_post[0][0].fulfill(response=held_post[0][1])
        assert delivered_post.value.finished() is None
        page.unroute("**/api/state",hold_old);page.unroute("**/api/choice",hold_receipt)
        expect(page.locator("#choices button").first).to_be_enabled()
        # Observe actual equal-revision polling, not just a timeout.
        for _ in range(2):
            with page.expect_response(lambda response:response.url.endswith("/api/state")) as polled:
                pass
            assert polled.value.finished() is None
            assert polled.value.json()["revision"]==q["revision"]
            expect(page.locator("#notice")).to_have_text(q["feedback"])
        assert rs()==q and digest(reject.game.snap())==snap and len(reject.game.events)==count+1
        page.get_by_role("button",name="거래소",exact=True).click()
        expect(page.locator("#notice")).to_have_text(q["feedback"])
        assert rs()==q
        page.get_by_role("button",name="게임판",exact=True).click()
        page.reload()
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",q["choice"]["id"])
        expect(page.locator("#notice")).to_have_text(q["feedback"])
        assert rs()==q
        print("PASS rejection feedback delayed receipt, stale GET, equal revision polls, menu and reload",flush=True)
        privacy(q)
        page.screenshot(path="s20-evidence/rejection.png")
        print("PASS actual engine rejection feedback and unchanged snap",snap,digest(reject.game.events),flush=True)
        # Follow-up legal finish advances the same match and clears old rejection.
        q=choose_q(q,q["choice"]["options"].index("finish action"))
        assert q["feedback"]==""
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",q["choice"]["id"])
        expect(page.locator("#notice")).to_have_text("")
        assert reject.game.events[-1]["action"]=="ADVANCE"
        print("PASS legal follow-up clears rejection",flush=True)
        srv.shutdown();srv.server_close()
        browser.close()
    server.shutdown()
    print("PASS actual Chromium, HTTP, reload, invalid/stale/duplicate input, original S19 snapshot and event equality, public field check")
if __name__=="__main__":main()
