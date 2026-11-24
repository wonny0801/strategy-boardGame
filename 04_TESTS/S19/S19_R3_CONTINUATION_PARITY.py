#!/usr/bin/env python3
"""S19-R3 continuation parity tests: legal inputs vs explicitly synthetic tiers."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"03_ENGINE"))
from S19_R1_LIVE_CHOICE_BOUNDARIES import Scenario,new_game,one_round
from S19_HUMAN_CLI import digest
from S17_S16_INTEGRATED_ENGINE import Blocked

def ag04_game(interrupt=None,synthetic=False,tx_mode=None):
    sc=Scenario("AG04")
    ui,g,_=new_game(19341,sc)
    one_round(ui,g)
    g.start_round(order_choices=ui.order_choices(g))
    ui.actions(g)
    if tx_mode:
        g.p("N01").R=318 if tx_mode=="pre" else 310
    if synthetic:
        # SYNTHETIC fixture only: T1 unclaimed at R88 does not arise
        # naturally because prior crossings trigger automatic unlock.
        g.p("N01").R=88
    original=ui.live_tech_choice
    calls=[]
    def provider(game,n,tier,available,source):
        calls.append((n,tier,[v[0] for v in available]))
        if (synthetic or tx_mode) and n=="N01":
            if tier==1:return "T1-04"
            if tier==2:
                if interrupt=="second_tier" and not getattr(provider,"did",False):
                    provider.did=True
                    raise EOFError("synthetic tier2 pause")
                return "T2-02"
        if interrupt=="invalid_card" and len(calls)==1 and not getattr(provider,"did",False):
            provider.did=True
            return "T1-99"
        if interrupt in ("before_first","after_first") and len(calls)==(1 if interrupt=="before_first" else 2):
            if not getattr(provider,"did",False):
                provider.did=True
                raise EOFError("human input stopped")
        result=original(game,n,tier,available,source)
        if interrupt=="last_card" and len(calls)==2:
            g._s19_pause_stage="batch_end"
        if interrupt=="tx_after" and len(calls)==1:
            g._s19_pause_stage="card"
        return result
    g._human_decision_provider=provider
    if interrupt=="tx_before":g._s19_pause_stage="tx_before_batch"
    if interrupt=="tx_pre_card":g._s19_pause_stage="card"
    try:
        ui.agenda(g)
    except Blocked:
        assert g._s19_ag04 is not None
        assert g._s19_ag04["last_vote_committed"] is True
        assert g.agenda_result is None
        assert len([e for e in g.events if e["action"]=="AG04_RESEARCH_SIMULTANEOUS"])==1
        before_events=list(g.events)
        before=digest(g.snap())
        try:g.vote(g.vote_order()[-1],"FOR",0,0)
        except Blocked:pass
        else:raise AssertionError("duplicate vote accepted")
        assert before_events==g.events and before==digest(g.snap())
        ui.agenda(g)  # CLI explicit resume command, never second vote
    assert g.agenda_result=="FOR" and g.phase=="industry"
    assert g._s19_ag04 is None
    state=g.snap();old_events=list(g.events)
    try:g.resume_agenda()
    except Blocked:pass
    else:raise AssertionError("duplicate AG04 resume succeeded")
    assert state==g.snap() and old_events==g.events
    assert len([e for e in g.events if e["action"]=="AG04_RESEARCH_SIMULTANEOUS"])==1
    assert len([e for e in g.events if e["action"]=="AGENDA_RESOLVE" and e["round"]==2 and any(a[0]=="AG04_CHILD_EVENTS_LEDGER_ONLY" for a in e["atoms"])])==1
    return g,calls

def check_ag04():
    base,_=ag04_game()
    for name in ("before_first","after_first","invalid_card","last_card","tx_before","tx_pre_card","tx_after"):
        resumed,calls=ag04_game(name)
        assert resumed.snap()==base.snap(),(name,"snapshot divergence")
        assert resumed.events==base.events,(name,"event divergence")
        print(json.dumps({"case":"LEGAL_AG04_"+name,"status":"PASS",
          "events":len(base.events),"ledger_sha":digest(base.events),
          "claims":len([e for e in resumed.events if e["action"]=="AG04_TECH_CARD"])}))
    base,_=ag04_game(synthetic=True)
    resumed,calls=ag04_game("second_tier",synthetic=True)
    assert [t for n,t,menu in calls if n=="N01"]==[1,2,2],calls
    assert resumed.snap()==base.snap() and resumed.events==base.events
    print(json.dumps({"case":"SYNTHETIC_AG04_same_nation_tier2","status":"PASS",
     "tier_calls":[1,2,2],"scope":"NOT_LEGAL_MATCH"}))

def check_tx_claim_fixture():
    for mode in ("pre","post"):
        base,_=ag04_game(tx_mode=mode)
        resumed,_=ag04_game("tx_before" if mode=="pre" else "tx_after",tx_mode=mode)
        assert base.snap()==resumed.snap() and base.events==resumed.events
        claims=[e for e in resumed.events if any(a[0]=="TX-01_CLAIM" for a in e["atoms"])]
        assert len(claims)==1,claims
        expected="AG04_TX_PRE_BATCH" if mode=="pre" else "AG04_TX_AFTER_CARD"
        assert claims[0]["action"]==expected,claims
        assert resumed.tx_owner=="N01"
        print(json.dumps({"case":"SYNTHETIC_TX_"+mode,"status":"PASS",
          "claim_action":expected,"ledger_sha":digest(resumed.events),
          "scope":"NOT_LEGAL_MATCH"}))

def parent_game(kind,stop=False):
    sc=Scenario(kind);ui,g,_=new_game(19331 if kind=="OIL" else 19332,sc)
    if kind=="APPROVE":
        for _ in range(3):one_round(ui,g)
    g.start_round(order_choices=ui.order_choices(g))
    original=ui.atomic_boundary
    interrupted=False
    def hook(game,n,pos):
        nonlocal interrupted
        original(game,n,pos)
        event_name="PURCHASE_OIL" if kind=="OIL" else "APPROVE_POL-SPECIAL"
        if (stop and not interrupted and
            any(e["action"]==event_name and e["legality"] for e in game.events)):
            interrupted=True
            raise EOFError("pause after committed child atom")
    if stop:ui.atomic_boundary=hook
    try:ui.actions(g)
    except Blocked:
        assert stop and interrupted
        assert g._s19_unfinished=="PLACE_WITH_COMMITTED_CHILD"
        assert g._s19_place["phase"]=="hook"
        child="PURCHASE_OIL" if kind=="OIL" else "APPROVE_POL-SPECIAL"
        assert len([e for e in g.events if e["action"]==child and e["legality"]])==1
        ui.actions(g) # explicit resume command via CLI
    if stop:assert interrupted
    assert getattr(g,"_s19_unfinished",None) is None and g._s19_place is None
    return g

def check_parent():
    for kind in ("OIL","APPROVE"):
        base=parent_game(kind)
        resumed=parent_game(kind,True)
        assert base.snap()==resumed.snap(),kind
        assert base.events==resumed.events,(kind,"atom ledger divergence")
        atom="PURCHASE_OIL" if kind=="OIL" else "APPROVE_POL-SPECIAL"
        assert len([e for e in resumed.events if e["action"]==atom and e["legality"]])==1
        print(json.dumps({"case":"LEGAL_PARENT_"+kind,"status":"PASS",
            "ledger_sha":digest(resumed.events),
            "committed_child_count":1}))

class TechChildScenario(Scenario):
    def __call__(self,caption,options):
        g=self.game
        if "ACTION_BEFORE" in caption and caption.startswith("N04 ") and g.r==1 and g.p("N04").placements==0:
            return next(str(i+1) for i,x in enumerate(options) if x.startswith("place TECH-H : "))
        if ("BETWEEN_COMPLETED_ATOMS" in caption and caption.startswith("N04 ") and not self.did_purchase):
            self.did_purchase=True
            return str(options.index("purchase oil")+1)
        return super().__call__(caption,options)

def tech_child_game(interrupt=False):
    sc=TechChildScenario("TECH_CHILD")
    ui,g,_=new_game(19351,sc)
    original=ui.live_tech_choice
    did=[False]
    def provider(game,n,tier,available,source):
        if interrupt and n=="N04" and not did[0]:
            did[0]=True
            raise EOFError("interrupt tech after completed oil child")
        return original(game,n,tier,available,source)
    g._human_decision_provider=provider
    g.start_round(order_choices=ui.order_choices(g))
    try:ui.actions(g)
    except Blocked:
        assert interrupt and did[0]
        assert g._s19_unfinished=="PLACE_WITH_COMMITTED_CHILD"
        assert g._s19_place["phase"]=="tail"
        assert not g.atom_window
        assert g.turn_phase=="ACTION_BEFORE"
        before=g.snap();events=list(g.events)
        assert len([e for e in events if e["action"]=="PURCHASE_OIL" and e["legality"]])==1
        ui.actions(g)
        assert len([e for e in g.events if e["action"]=="PURCHASE_OIL" and e["legality"]])==1
    assert sc.did_purchase
    state=g.snap();old_events=list(g.events)
    try:g.resume_place()
    except Blocked:pass
    else:raise AssertionError("duplicate parent resume succeeded")
    assert state==g.snap() and old_events==g.events
    return g

def check_parent_tech_tail():
    baseline=tech_child_game()
    resumed=tech_child_game(True)
    assert baseline.snap()==resumed.snap()
    assert baseline.events==resumed.events
    print(json.dumps({"case":"LEGAL_PARENT_OIL_THEN_TECH_FAILURE","status":"PASS",
      "event_sha":digest(baseline.events),"purchase_count":1,
      "open_atom_window_after_recovery":False}))

if __name__=="__main__":
    check_ag04()
    check_parent()
    check_parent_tech_tail()
    check_tx_claim_fixture()
    print("S19-R3 resume parity PASS; actual 4-person playtest NOT RUN")
