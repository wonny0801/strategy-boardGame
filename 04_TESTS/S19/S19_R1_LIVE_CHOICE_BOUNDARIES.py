#!/usr/bin/env python3
"""S19-R1 exact CLI decision-boundary tests; no injected match resources/states."""
import io, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"03_ENGINE"))
from S19_HUMAN_CLI import Terminal, NAMES, digest
from S19_HUMAN_ENGINE_ADAPTER import S19HumanGame
from S17_S16_INTEGRATED_ENGINE import Illegal
from S19_INPUT_PATH_TESTS import first_or_matching

def pick(options, text):
    return str(options.index(text)+1)

class Scenario:
    def __init__(self, kind):
        self.kind=kind
        self.game=None
        self.prompts=[]
        self.menus=[]
        self.did_purchase=False
        self.did_approval=False
        self.rejected_wrong_actor=False
    def bind(self,g):
        self.game=g
    def __call__(self,caption,options):
        self.prompts.append(caption)
        g=self.game
        if "action number" in caption: return "1"
        if "ACTION_BEFORE" in caption:
            n=caption.split()[0]
            placement=g.p(n).placements
            requested=None
            if self.kind=="AG04":
                if g.r==1 and n=="N01":
                    requested=("TECH-H" if placement==0 else "TECH-F" if placement==1 else None)
                if g.r==2 and n=="N03":
                    requested=("TECH-H" if placement==0 else "TECH-F" if placement==1 else None)
            if self.kind=="APPROVE" and n=="N02":
                requested=({1:["POL-U","POL-F","POL-F"],
                            2:["POL-U"],3:["POL-F"],
                            4:["POL-U","POL-SPECIAL","ECON-H-CASH"]}.get(g.r,[]))
                requested=requested[placement] if placement<len(requested) else None
            if self.kind=="OIL" and n=="N01" and g.r==1 and placement==0:
                requested="ECON-H-CASH"
            if requested:
                name="place "+requested+" : "
                for i,x in enumerate(options):
                    if x.startswith(name):return str(i+1)
                raise AssertionError(("requested legal action absent",caption,name))
            for name in ("ECON-F","POL-F","TECH-F"):
                for i,x in enumerate(options):
                    if x.startswith("place "+name+" : "):return str(i+1)
            return "1"
        if "BETWEEN_COMPLETED_ATOMS" in caption:
            n=caption.split()[0]
            if self.kind=="OIL" and n=="N01" and not self.did_purchase:
                self.did_purchase=True
                assert "purchase oil" in options
                if not self.rejected_wrong_actor:
                    # Actual disallowed cross-actor attempt: original S13B
                    # records rejection event but never changes snap.
                    ui=self.ui
                    before=g.snap()
                    assert not ui.submit(g,"purchase","N02",1,
                                         boundary="between_completed_atoms")
                    assert g.snap()==before
                    self.rejected_wrong_actor=True
                return pick(options,"purchase oil")
            if self.kind=="APPROVE" and n=="N02" and g.r==4 and not self.did_approval:
                name="approve POL-SPECIAL"
                if name in options:
                    self.did_approval=True
                    return pick(options,name)
            return "1"
        if "atomic oil count" in caption:return pick(options,1)
        if "ACTION_AFTER" in caption:return pick(options,"finish action")
        if "vote on" in caption:return pick(options,"FOR" if self.kind=="AG04" else "AGAINST")
        if "influence votes" in caption:return pick(options,1 if 1 in options else 0)
        if "additional votes" in caption:return pick(options,0)
        if "industry decision" in caption:return pick(options,"pass")
        if "technology tier" in caption:
            self.menus.append((caption,list(options)))
            # Deliberately request T1-01 when available, otherwise choose T1-02.
            # Shows the second eligible country sees a refreshed list.
            if any(x.startswith("T1-01 ") for x in options):
                return next(str(i+1) for i,x in enumerate(options) if x.startswith("T1-01 "))
            if any(x.startswith("T1-02 ") for x in options):
                return next(str(i+1) for i,x in enumerate(options) if x.startswith("T1-02 "))
            return "1"
        return first_or_matching(caption,options)

def new_game(seed,scenario):
    output=[]
    ui=Terminal(scripted=scenario,output=output.append)
    scenario.ui=ui
    g=S19HumanGame(seed=seed,game_id="S19-R1-"+scenario.kind+"-"+str(seed),
                   decision_provider=ui.live_tech_choice)
    scenario.bind(g)
    return ui,g,output

def one_round(ui,g,with_agenda=True):
    g.start_round(order_choices=ui.order_choices(g))
    ui.actions(g)
    assert all(g.avail(n)==0 for n in NAMES)
    if with_agenda:
        ui.agenda(g)
        ui.industry(g)
        g.settle_round()
    assert g.invariant()

def test_atomic_oil():
    sc=Scenario("OIL");ui,g,_=new_game(19331,sc)
    one_round(ui,g)
    events=[e for e in g.events if e["action"]=="PURCHASE_OIL" and e["legality"]]
    assert sc.did_purchase and sc.rejected_wrong_actor
    assert len(events)==1
    e=events[0]
    assert "between_completed_atoms" in e["legal_boundaries"]
    assert e["post_state"]["U_created"]-e["pre_state"]["U_created"]==3
    assert e["post_state"]["players"]["N01"]["O"]-e["pre_state"]["players"]["N01"]["O"]==1
    assert any(v["action"]=="PURCHASE_OIL" and not v["legality"] for v in g.events)
    print(json.dumps({"case":"F_H_atomic_oil_and_foreign_reject","status":"PASS",
                      "step":e["step"],"U_issued":3,"wrong_actor_state_unchanged":True}))

def test_atomic_approval():
    sc=Scenario("APPROVE");ui,g,_=new_game(19332,sc)
    for _ in range(4):
        one_round(ui,g)
    events=[e for e in g.events if e["action"]=="APPROVE_POL-SPECIAL" and e["legality"]]
    assert sc.did_approval and len(events)==1
    e=events[0]
    # Approval's original S13B event names the achievement atom, not the
    # invocation window. Prove the hook from the actual CLI prompt and ordering.
    assert any("N02 BETWEEN_COMPLETED_ATOMS" in p for p in sc.prompts)
    assert e["pre_state"]["players"]["N02"]["P"]>=80
    assert e["post_state"]["players"]["N02"]["VP"]-e["pre_state"]["players"]["N02"]["VP"]==24
    assert "POL-SPECIAL" in e["post_state"]["closed"]
    print(json.dumps({"case":"G_atomic_special_approval","status":"PASS","step":e["step"],
                      "P":e["pre_state"]["players"]["N02"]["P"]}))

def test_ag04_collision():
    # No forced agenda card. Search a bounded seed fixture for an actual
    # second-round AG04 random reveal; no result used for balance claims.
    evidence=None
    for seed in range(19340,19440):
        sc=Scenario("AG04");ui,g,_=new_game(seed,sc)
        one_round(ui,g)
        if g.agenda_card=="AG-04":
            continue
        g.start_round(order_choices=ui.order_choices(g))
        ui.actions(g)
        if not (g.p("N01").R==39 and g.p("N03").R==39):
            continue
        ui.agenda(g)
        if g.agenda_card!="AG-04":
            continue
        claimed=[e for e in g.events if e["action"]=="AG04_TECH_CARD"]
        assert len(claimed)>=2,claimed
        first=[e for e in claimed if any(a==["CLAIM","T1-01"] for a in e["atoms"])]
        second_claim=[e for e in claimed if any(a==["CLAIM","T1-02"] for a in e["atoms"])]
        assert first and second_claim
        assert {first[0]["player"],second_claim[0]["player"]}=={"N01","N03"}
        assert first[0]["step"]<second_claim[0]["step"]
        assert g.tech_owners["T1-01"]==first[0]["player"]
        assert g.tech_owners["T1-02"]==second_claim[0]["player"]
        assert sc.menus and all("AG04" in x[0] for x in sc.menus)
        assert not any("technology tier" in p for p in sc.prompts[:sc.prompts.index(next(p for p in sc.prompts if "vote on AG-04" in p))])
        other=second_claim[0]["player"]
        second_menu=next(options for cap,options in sc.menus if cap.startswith(other+" technology tier 1"))
        assert not any(v.startswith("T1-01 ") for v in second_menu)
        grant=next(e for e in g.events if e["action"]=="AG04_RESEARCH_SIMULTANEOUS")
        assert all(grant["post_state"]["players"][n]["R"]-grant["pre_state"]["players"][n]["R"]==2 for n in NAMES)
        evidence={"case":"D_E_AG04_live_reselection","status":"PASS","seed":seed,
                  "claim_steps":[first[0]["step"],second_claim[0]["step"]],
                  "grant_step":grant["step"],"menu_count":len(sc.menus)}
        break
    if not evidence:
        print('{"case":"D_E_AG04_live_reselection","status":"BLOCKED","reason":"no eligible two-nation AG04 random draw within search range"}')
        raise AssertionError("missing legal AG04 collision scenario")
    print(json.dumps(evidence))

def test_no_implicit_choice_and_public():
    sc=Scenario("OIL");ui,g,output=new_game(19333,sc)
    # Query public rendering without drawing agenda; no deck, draw order or
    # full event pre/post state may appear in the rendered player view.
    output.clear()
    ui.public(g)
    shown="\n".join(output)
    assert "deck=" not in shown and "discard_pile=" not in shown
    assert "pre_state" not in shown and "post_state" not in shown
    assert "agenda_tech_choices" not in shown
    assert not sc.menus
    assert g.phase=="setup"
    print('{"case":"J_public_whitelist_no_pre_reveal","status":"PASS"}')

def main():
    test_atomic_oil()
    test_atomic_approval()
    test_ag04_collision()
    test_no_implicit_choice_and_public()
    print("S19-R1 boundary tests PASS; same-action multi-tier legal path separately assessed")

if __name__=="__main__":
    main()
