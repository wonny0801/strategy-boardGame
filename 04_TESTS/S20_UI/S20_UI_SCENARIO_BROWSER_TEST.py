"""Legal browser prefixes replayed against original Terminal; no state injection."""
import copy,json,tempfile,threading,time,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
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
                    actor,parent={"OIL":("N01","ECON-H-CASH"),"TECH_CHILD":("N04","TECH-H"),"APPROVE":("N02","ECON-H-CASH")}[kind]
                    done=(caption.startswith(actor+" ") and len(events)>=2 and events[-1]["action"]==parent and events[-1]["player"]==actor and events[-2]["action"]==child and events[-2]["player"]==actor and events[-2]["legality"])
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
    private=tempfile.TemporaryDirectory(prefix="ui3-tech-child-") if kind=="TECH_CHILD" else None
    session=Session(seed,record_dir=private.name if private else None);server=make_server(session,0)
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
        expect(page.locator("#choices")).to_have_attribute("data-prompt-id",c["id"])
        if page.locator('#choices button[data-option-index]').count():
            expect(page.locator('#choices button[data-option-index]').first).to_be_enabled()
        else:
            expect(page.locator('#board button[data-option-index]').first).to_be_enabled()
    def submit_option(c,i):
        option=c["options"][i]
        caption=c["caption"]
        specialized=(
            ("기술", "technology tier" in caption) if "technology tier" in caption else
            ("정치", any(x in caption for x in ("vote on","influence votes","additional votes"))) if any(x in caption for x in ("vote on","influence votes","additional votes")) else
            ("산업", any(x in caption for x in ("industry decision","industry oil buy"))) if any(x in caption for x in ("industry decision","industry oil buy")) else None
        )
        if specialized:
            page.locator("#tabs").get_by_role("button",name=specialized[0],exact=True).click()
            target=page.locator('#board .specialized-card[data-option-index="%s"]' % i)
            expect(target).to_be_visible()
            if specialized[0]=="기술":
                expect(page.locator("#board .specialized-decisions")).to_contain_text("연구력 기준")
                assert page.locator("#board .specialized-card").count()==len(c["options"])
            assert target.get_attribute("data-prompt-id")==c["id"]
            assert page.locator('#choices button[data-option-index="%s"]' % i).count()==0
            page.screenshot(path="s20-evidence/"+kind+"-ui3-"+specialized[0]+"-"+str(i)+".png")
            target.click()
            page.locator("#tabs").get_by_role("button",name="게임판",exact=True).click()
            return
        if isinstance(option,str) and option.startswith("place "):
            aid=option.split()[1]
            category={"ECON":"경제","POL":"정치","MIL":"군사","TECH":"기술","REINFORCE":"증원","NU":"궁극기"}[aid.split("-")[0]]
            page.locator(".board-categories").get_by_role("button",name=category,exact=True).click()
            tile=page.locator('[data-action-id="%s"]' % aid)
            expect(tile).to_be_enabled()
            tile.click()
            return
        target=page.locator('#choices button[data-option-index="%s"]' % i)
        for _ in range(32):
            if target.count():
                expect(target).to_be_enabled()
                target.click()
                return
            next_button=page.locator(".choice-page button").last
            assert next_button.count() and next_button.is_enabled(),("option inaccessible",c["caption"],i)
            next_button.click()
        raise AssertionError("option not reached")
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
        baseline_seats=None
        baseline_vp=None
        baseline_order=None
        observed_orders=set()
        before_first_round=None
        actor_ui_probes=0
        cross_turn_actor_probes=0
        def seat_boxes():
            # One atomic browser task avoids re-rendering between locator
            # visibility and each individual bounding_box() fetch.
            for n in NAMES:
                expect(page.locator('[data-nation="%s"]' % n)).to_be_visible(timeout=10000)
            boxes=page.evaluate("""() => Object.fromEntries(
              ["N01","N02","N03","N04"].map(n=>{
                const element=document.querySelector('[data-nation="'+n+'"]');
                const rect=element?.getBoundingClientRect();
                return [n,rect&&rect.width>0&&rect.height>0 ?
                  {x:rect.x,y:rect.y,width:rect.width,height:rect.height} : null];
              }))""")
            assert set(boxes)==set(NAMES)
            assert all(boxes.values()),("missing fixed nation panel at atomic measurement",boxes)
            return boxes
        print("Chromium",browser.version,"case",kind,flush=True)
        for caption,options,i in trace:
            c=v["choice"];privacy(v)
            assert (c["caption"],c["options"])==(caption,options),(kind,caption,c)
            rendered(c)
            # R3 real prompt ownership: HTTP actor, header, nation focus, menu invariance.
            claimed_actor=caption.split()[0].rstrip(":") if caption.split() else None
            if claimed_actor in NAMES and v["state"].get("players"):
                assert c["actor"]==claimed_actor,(kind,caption,c["actor"])
                expect(page.locator("#phase")).to_contain_text("결정권자 "+claimed_actor)
                panel=page.locator('[data-nation="%s"]' % claimed_actor)
                expect(panel).to_have_attribute("data-decider","true")
                expect(panel).to_contain_text("실제 결정권자")
                assert panel.evaluate("(e)=>getComputedStyle(e).outlineStyle")=="dashed"
                assert all(page.locator('[data-nation="%s"]'%other).get_attribute("data-decider")=="false"
                           for other in NAMES if other!=claimed_actor)
                if actor_ui_probes<2 and (kind=="AG04" and "vote" in caption or
                                           kind=="TECH_CHILD" and "BETWEEN_COMPLETED_ATOMS" in caption):
                    before_menu=state()
                    page.locator("#tabs").get_by_role("button",name="기술",exact=True).click()
                    expect(page.locator("#phase")).to_contain_text("결정권자 "+claimed_actor)
                    expect(panel).to_have_attribute("data-decider","true")
                    assert state()==before_menu
                    page.screenshot(path="s20-evidence/"+kind+"-actor.png")
                    page.locator("#tabs").get_by_role("button",name="게임판",exact=True).click()
                    expect(page.locator("#choices")).to_have_attribute("data-prompt-id",c["id"])
                    assert state()==before_menu
                    actor_ui_probes+=1
                if v["state"]["turn"]!=claimed_actor:
                    cross_turn_actor_probes+=1
            current_order=tuple(v["state"].get("order") or ())
            if len(current_order)==4:
                observed_orders.add(current_order)
                if before_first_round is None and v["state"].get("round")==0:
                    before_first_round={"order":current_order,"seats":seat_boxes()}
                    assert all(before_first_round["seats"].values())
            if baseline_seats is None and v["state"].get("phase")=="actions":
                baseline_seats=seat_boxes()
                assert all(baseline_seats.values())
                baseline_vp={n:v["state"]["players"][n]["VP"] for n in NAMES}
                baseline_order=list(v["state"]["order"])
            if "technology tier" in caption:
                menus.append(list(options))
                page.reload();rendered(c);assert state()==v
                page.screenshot(path="s20-evidence/"+kind+"-technology-"+str(len(menus))+".png")
            if "BETWEEN_COMPLETED_ATOMS" in caption and options[i]!="continue action":
                page.screenshot(path="s20-evidence/"+kind+"-atomic.png")
            submit_option(c,i)
            v=wait(c["id"])
        assert v["choice"]["caption"]==expected["caption"]
        assert v["choice"]["options"]==expected["options"]
        privacy(v)
        assert session.game.snap()==expected["snap"],kind
        assert session.game.events==expected["events"],kind
        events=session.game.events
        # Original legal prefix: chronological public VP changes must reconcile
        # exactly to the engine current VP (including initial draft VP).
        public_state=v["state"]
        for n in NAMES:
            ledger=public_state["public_catalog"]["nations"][n]
            assert ledger["initial_vp"]==session.game.p(n).initial_vp
            assert ledger["vp_reconciled"] is True,(kind,n,ledger)
            assert ledger["initial_vp"]+ledger["vp_event_sum"]==session.game.p(n).VP
            assert ledger["vp_event_sum"]==sum(x["delta"] for x in ledger["public_vp_events"])
            assert len({x["step"] for x in ledger["public_vp_events"]})==len(ledger["public_vp_events"])
            assert ledger["tx01_owned"]==(session.game.tx_owner==n)
        assert public_state["public_catalog"]["tx01"]["owner"]==session.game.tx_owner
        print("PASS R3 actual legal VP source reconciliation",kind,
              {n:(public_state["public_catalog"]["nations"][n]["initial_vp"],
                  public_state["public_catalog"]["nations"][n]["vp_event_sum"],
                  session.game.p(n).VP) for n in NAMES},flush=True)
        if kind in ("AG04","TECH_CHILD"):
            assert actor_ui_probes>=1,("no genuine actor UI inspected",kind)
            if kind=="AG04":
                assert cross_turn_actor_probes>=1,"no cross-turn decision actor checked"
            print("PASS R3 actual decision actor header/panel/menu",kind,
                  actor_ui_probes,cross_turn_actor_probes,flush=True)
        if kind=="APPROVE":
            assert baseline_seats is not None
            final_seats=seat_boxes()
            for n in NAMES:
                assert abs(final_seats[n]["x"]-baseline_seats[n]["x"])<=2
                if n in ("N01","N02"):
                    assert abs(final_seats[n]["y"]-baseline_seats[n]["y"])<=2
                else:
                    bottom=lambda b:b["y"]+b["height"]
                    assert abs(bottom(final_seats[n])-bottom(baseline_seats[n]))<=2
                assert (final_seats[n]["y"]<350 if n in ("N01","N02") else final_seats[n]["y"]>650)
            assert any(session.game.p(n).VP!=baseline_vp[n] for n in NAMES)
            assert before_first_round is not None, "no actual pre-round order-choice state observed"
            assert tuple(baseline_order)!=before_first_round["order"], (
                "initial order selection did not modify engine order",
                before_first_round["order"],baseline_order)
            assert len(observed_orders)>=2,("legal action order never changed",observed_orders)
            for n in NAMES:
                initial=before_first_round["seats"][n]
                final=final_seats[n]
                assert abs(initial["x"]-final["x"])<=2
                if n in ("N01","N02"):
                    assert abs(initial["y"]-final["y"])<=2
                else:
                    assert abs(initial["y"]+initial["height"]-final["y"]-final["height"])<=2
            print("PASS fixed seats after legal VP change and pre-round action-order selection",
                  before_first_round["order"],baseline_order,sorted(observed_orders),flush=True)
        if kind=="AG04":
            assert len(menus)==2,menus
            assert not any(x.startswith("T1-01 ") for x in menus[1])
            assert sum(e["action"]=="AG04_RESEARCH_SIMULTANEOUS" for e in events)==1
            assert sum(e["action"]=="AG04_TECH_CARD" for e in events)==2
            grant=next(e for e in events if e["action"]=="AG04_RESEARCH_SIMULTANEOUS")
            tx=next(e for e in events if e["action"]=="AG04_TX_PRE_BATCH")
            cards=[e for e in events if e["action"]=="AG04_TECH_CARD"]
            assert grant["step"]<tx["step"]<cards[0]["step"]<cards[1]["step"]
            assert len({e["player"] for e in cards})==2
            assert all(grant["post_state"]["players"][n]["R"]-grant["pre_state"]["players"][n]["R"]==2 for n in NAMES)
            print("AG04 grant/TX checkpoint/card steps",grant["step"],tx["step"],[e["step"] for e in cards],flush=True)
        else:
            atom="APPROVE_POL-SPECIAL" if kind=="APPROVE" else "PURCHASE_OIL"
            assert sum(e["action"]==atom and e["legality"] for e in events)==1
            actor,parent={"OIL":("N01","ECON-H-CASH"),"TECH_CHILD":("N04","TECH-H"),"APPROVE":("N02","ECON-H-CASH")}[kind]
            assert events[-2]["action"]==atom and events[-1]["action"]==parent
            assert events[-2]["player"]==events[-1]["player"]==actor
            assert any(cap.startswith(actor+" BETWEEN_COMPLETED_ATOMS") and opts[i] in ("purchase oil","approve POL-SPECIAL") for cap,opts,i in trace)
            print("atomic child/parent",actor,events[-2]["step"],events[-1]["step"],flush=True)
            if private:
                assert session.abort("technology child record comparison") and session.record.saved
                raw=json.loads(Path(session.record.path).read_text(encoding="utf-8"))
                assert raw["state_sha256"]==digest(expected["snap"])
                assert raw["event_sha256"]==digest(events)
                child,parent_input=(
                    [item for item in raw["inputs"] if item["engine_event_step"]==event["step"]]
                    for event in events[-2:]
                )
                assert len(child)==len(parent_input)==1
                child,parent_input=child[0],parent_input[0]
                assert parent_input["sequence"]<child["sequence"]
                assert parent_input["option"].startswith("place TECH-H ")
                assert child["prompt_caption"].startswith("atomic oil count ")
                for item,event in zip((child,parent_input),events[-2:]):
                    assert item["actor"]==event["player"]==actor
                    assert item["participant_id"]==raw["participants"][actor]["id"]
                    assert item["engine_event_action"]==event["action"]
                    assert item["input_receipt"] and item["engine_outcome"]=="ENGINE_ACCEPTED"
                print("PASS actual TECH_CHILD JSON child and parent event linkage",
                      child["engine_event_step"],parent_input["engine_event_step"],flush=True)
        print(json.dumps(dict(case=kind,seed=seed,inputs=len(trace),events=len(events),snap_sha=digest(expected["snap"]),event_sha=digest(events),status="PASS")))
    finally:
        page.close();server.shutdown();server.server_close()
        if private:private.cleanup()

if __name__=="__main__":
    Path("s20-evidence").mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch()
        import sys
        cases=[("TECH_CHILD",19351),("AG04",19341),("OIL",19331),("APPROVE",19332)]
        if len(sys.argv)>1:
            cases=[(kind,seed) for kind,seed in cases if kind==sys.argv[1]]
            assert len(cases)==1
        for kind,seed in cases:
            run_case(browser,kind,seed)
        browser.close()
