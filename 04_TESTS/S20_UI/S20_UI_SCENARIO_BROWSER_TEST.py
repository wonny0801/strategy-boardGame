"""Legal browser prefixes replayed against original Terminal; no state injection."""
import copy,json,threading,time,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
from S19_HUMAN_CLI import Terminal,NAMES,digest
from S20_WEB_SERVER import Session,make_server
from S19_R1_LIVE_CHOICE_BOUNDARIES import Scenario
from S19_R3_CONTINUATION_PARITY import TechChildScenario

class StopPrefix(Exception):pass

def plan(kind,seed):
    sc=TechChildScenario(kind) if kind=="TECH_CHILD" else Scenario(kind)
    # Original oil fixture includes an intentional illegal cross-actor call.
    # Omit that direct call; browser rejection tests separately cover HTTP.
    sc.rejected_wrong_actor=True
    draft=list(NAMES)
    goals={"N01":"NO-01","N02":"NO-02","N03":"NO-07","N04":"NO-08"}
    trace=[]; result={}
    class Recorder(Terminal):
        def __init__(self):
            super().__init__(output=lambda _:None)
            self.game=None
        def order_choices(self,g):
            self.game=g;sc.bind(g);sc.ui=self
            return super().order_choices(g)
        def ask(self,caption,options=None,default=None):
            g=self.game
            if g:
                events=g.events
                child={"OIL":"PURCHASE_OIL","APPROVE":"APPROVE_POL-SPECIAL","TECH_CHILD":"PURCHASE_OIL"}.get(kind)
                done=(kind=="AG04" and any(e["action"]=="AG04_TECH_CARD" for e in events)
                      and g.phase=="industry")
                if child and "ACTION_AFTER" in caption:
                    done=any(e["action"]==child and e["legality"] for e in events)
                    if kind=="TECH_CHILD":done=done and bool(g.p("N04").claimed)
                if done:
                    result.update(snap=copy.deepcopy(g.snap()),events=copy.deepcopy(events),caption=caption,options=list(options))
                    raise StopPrefix()
            if caption.startswith("Draft next"):
                i=options.index(draft[len(trace)])
            elif "public objective" in caption:
                i=options.index(goals[caption.split()[0]])
            else:
                i=int(sc(caption,options))-1
            trace.append((caption,list(options),i))
            return i
    try:Recorder().run(seed=seed)
    except StopPrefix:pass
    assert result,kind
    return trace,result

def run_case(browser,kind,seed):
    trace,expected=plan(kind,seed)
    session=Session(seed);server=make_server(session,0)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url="http://127.0.0.1:"+str(server.server_port)
    page=browser.new_page(viewport={"width":1920,"height":1080})
    def state():return json.load(urllib.request.urlopen(url+"/api/state",timeout=5))
    def wait(old=None):
        for _ in range(500):
            v=state()
            assert v["status"]!="blocked",v["feedback"]
            if v["choice"] and v["choice"]["id"]!=old:return v
            time.sleep(.01)
        raise AssertionError("no prompt")
    def rendered(c):
        page.wait_for_function("(id)=>document.querySelector('#choices').dataset.promptId===id && !document.querySelector('#choices button').disabled",arg=c["id"])
    def privacy(v):
        forbidden={"seed","rng","deck","discard_pile","pre_state","post_state","_s19_ag04","_s19_place","agenda_tech_choices"}
        def check(x):
            if isinstance(x,dict):
                assert not forbidden.intersection(x)
                for y in x.values():check(y)
            elif isinstance(x,list):
                for y in x:check(y)
        check(v)
    try:
        page.goto(url);page.get_by_role("button",name="새 게임 시작").click()
        v=wait(); menus=[]
        for caption,options,i in trace:
            c=v["choice"];privacy(v)
            assert (c["caption"],c["options"])==(caption,options),(kind,caption,c)
            rendered(c)
            if "technology tier" in caption:
                menus.append(list(options))
                page.reload();rendered(c);assert state()==v
                page.screenshot(path="s20-evidence/"+kind+"-technology-"+str(len(menus))+".png")
            page.locator("#choices button").nth(i).click()
            v=wait(c["id"])
        assert v["choice"]["caption"]==expected["caption"]
        assert v["choice"]["options"]==expected["options"]
        privacy(v)
        assert session.game.snap()==expected["snap"],kind
        assert session.game.events==expected["events"],kind
        events=session.game.events
        if kind=="AG04":
            assert len(menus)==2,menus
            assert not any(x.startswith("T1-01 ") for x in menus[1])
            assert sum(e["action"]=="AG04_RESEARCH_SIMULTANEOUS" for e in events)==1
            assert sum(e["action"]=="AG04_TECH_CARD" for e in events)==2
        else:
            atom="APPROVE_POL-SPECIAL" if kind=="APPROVE" else "PURCHASE_OIL"
            assert sum(e["action"]==atom and e["legality"] for e in events)==1
        print(json.dumps(dict(case=kind,seed=seed,inputs=len(trace),events=len(events),snap_sha=digest(expected["snap"]),event_sha=digest(events),status="PASS")))
    finally:
        page.close();server.shutdown();server.server_close()

if __name__=="__main__":
    Path("s20-evidence").mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for kind,seed in [("TECH_CHILD",19351),("AG04",19341),("OIL",19331),("APPROVE",19332)]:
            run_case(browser,kind,seed)
        browser.close()
