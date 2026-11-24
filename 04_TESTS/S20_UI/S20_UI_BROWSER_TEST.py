"""Actual HTTP + Chromium integration, independent source-event comparison."""
import json
import threading
import time
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from playwright.sync_api import sync_playwright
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
            page.wait_for_function("(id)=>document.querySelector(\x27#choices\x27).dataset.promptId===id && !document.querySelector(\x27#choices button\x27).disabled",arg=c["id"])
            page.locator("#choices button").first.click()
            picks.append(0)
            v=wait(c["id"])
            page.get_by_text(v["choice"]["caption"],exact=True).wait_for()
        c=v["choice"];privacy(v)
        before=v["state"]
        i=next(i for i,o in enumerate(c["options"]) if str(o).startswith("place ECON-F :"))
        page.wait_for_function("(id)=>document.querySelector('#choices').dataset.promptId===id",arg=c["id"])
        tile=page.locator("#board button").filter(has_text="ECON-F")
        tile.wait_for()
        page.wait_for_function("()=>Array.from(document.querySelectorAll(\x27#board button\x27)).some(b=>b.textContent.startsWith(\x27ECON-F\x27)&&!b.disabled)")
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
        tile.evaluate("(b)=>{b.click();b.click()}")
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
        page.wait_for_function("(id)=>document.querySelector(\x27#choices\x27).dataset.promptId===id",arg=after["choice"]["id"])
        held[0][0].fulfill(response=held[0][1])
        page.wait_for_timeout(150)
        assert page.locator("#choices").get_attribute("data-prompt-id")==after["choice"]["id"]
        page.unroute("**/api/state",delay_one)
        assert state()==after
        print("PASS delayed old GET delivered after newer revision")
        Path("s20-evidence").mkdir(exist_ok=True)
        page.screenshot(path="s20-evidence/board.png")
        print("prefix",len(picks),digest(replay.game.snap()),digest(original))
        # Race two valid submissions for same pending prompt.
        c=after["choice"]
        with ThreadPoolExecutor(2) as pool:
            results=list(pool.map(lambda _:send({"id":c["id"],"index":0}),range(2)))
        assert sorted(results)==[200,409],results
        privacy(wait(c["id"]))
        browser.close()
    server.shutdown()
    print("PASS actual Chromium, HTTP, reload, invalid/stale/duplicate input, original S19 snapshot and event equality, public field check")
if __name__=="__main__":main()
