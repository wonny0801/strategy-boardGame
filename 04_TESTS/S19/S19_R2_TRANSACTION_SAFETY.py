#!/usr/bin/env python3
"""S19-R2 independent rollback and fail-closed regression.
Natural games are separate from synthetic threshold fixtures.
"""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"03_ENGINE"))
from S19_HUMAN_ENGINE_ADAPTER import S19HumanGame
from S19_HUMAN_CLI import Terminal, digest
from S17_S16_INTEGRATED_ENGINE import Blocked
from S19_R1_LIVE_CHOICE_BOUNDARIES import Scenario, new_game, one_round

def eligible_action(fault):
    calls=[]
    def provider(game,n,tier,available,source):
        calls.append((n,tier,source))
        if fault=="invalid": return "T1-99"
        if fault=="none": return None
        if fault=="interrupt": raise EOFError("simulated disconnect")
        if fault=="exception": raise RuntimeError("simulated input exception")
        if fault=="stale": return "T1-01"  # tested against taken card separately
        return available[0][0]
    g=S19HumanGame(seed=19201,decision_provider=provider)
    g.start_round(order_choices={"N01":1,"N02":2,"N03":3,"N04":4})
    # N04 starts with R18; approved TECH-H awards R35, crossing tier 1.
    # Other players use basic actions, never competing for TECH-H.
    while g.current()!="N04":
        n=g.current()
        assert g.place(n,"ECON-F") is True
        g.finish_action(n)
    before=g.snap()
    events=list(g.events)
    steps=g.step
    try:
        g.place("N04","TECH-H")
    except Blocked as err:
        assert "interrupted" in str(err),str(err)
    else: raise AssertionError("expected callback failure")
    assert calls==[("N04",1,"ACTION")],calls
    assert g.snap()==before,(fault,"gameplay changed")
    assert g.events==events and g.step==steps,(fault,"log changed")
    assert not getattr(g,"_s19_unfinished",None)
    # A newly supplied human answer can now safely retry the uncommitted action.
    g._human_decision_provider=lambda game,n,tier,available,source:available[0][0]
    assert g.place("N04","TECH-H") is True
    assert g.tech_owners and g.p("N04").R>=40
    print(json.dumps({"case":"ACTION_"+fault,"status":"PASS",
      "pre_sha":digest(before),"post_reject_sha":digest(before),
      "event_count":len(events),"action_retry":"PASS"}))

def synthetic_two_tier_failure():
    # SYNTHETIC: R80 without tier-1 ownership cannot arise by approved
    # automatic unlock. This tests callback stepper mechanics, NOT a legal match.
    selected=[]
    def provider(game,n,tier,available,source):
        selected.append((tier,[x[0] for x in available]))
        if tier==1:return "T1-04"  # +10 R, triggering tier 2
        raise EOFError("stop at second tier")
    g=S19HumanGame(seed=19202,decision_provider=provider)
    g.start_round(order_choices={"N01":1,"N02":2,"N03":3,"N04":4})
    while g.current()!="N04":
        n=g.current();assert g.place(n,"ECON-F") is True;g.finish_action(n)
    g.p("N04").R=80
    before=g.snap();events=list(g.events);steps=g.step
    try:g.place("N04","TECH-F") # N04 +3: R90, T1-04 ->100, tier2
    except Blocked:pass
    else:raise AssertionError("expected tier 2 stop")
    assert [x[0] for x in selected]==[1,2],selected
    assert g.snap()==before and g.events==events and g.step==steps
    g._human_decision_provider=lambda game,n,tier,available,source:("T1-04" if tier==1 else "T2-02")
    assert g.place("N04","TECH-F") is True
    assert g.p("N04").R==100 and g.p("N04").VP==before["players"]["N04"]["VP"]+10
    assert g.tech_owners["T1-04"]=="N04" and g.tech_owners["T2-02"]=="N04"
    assert len([a for a in g.events[-1]["atoms"] if a[0]=="CLAIM"])==2
    print(json.dumps({"case":"SYNTHETIC_two_tiers","status":"PASS",
      "tier_order":[1,2],"R_before":80,"R_after":100,
      "recovered_claims":["T1-04","T2-02"],"fixture":"NOT_LEGAL_MATCH"}))

def ag04_committed_failure():
    # Re-use R1 legitimate 4-player fixture: real AG04 RNG draw seed19341.
    sc=Scenario("AG04");ui,g,_=new_game(19341,sc)
    one_round(ui,g)
    g.start_round(order_choices=ui.order_choices(g))
    ui.actions(g)
    calls=[]
    def provider(game,n,tier,available,source):
        calls.append((n,tier,source))
        if len(calls)==2:raise EOFError("fail after first nation's claim")
        return available[0][0]
    g._human_decision_provider=provider
    try:ui.agenda(g)
    except Blocked as err:
        assert "BLOCKED" in str(err)
    else:raise AssertionError("must fail closed")
    assert g.agenda_card=="AG-04" and len(calls)==2,calls
    grants=[e for e in g.events if e["action"]=="AG04_RESEARCH_SIMULTANEOUS"]
    claims=[e for e in g.events if e["action"]=="AG04_TECH_CARD"]
    assert len(grants)==1 and len(claims)==1
    assert len(g.tech_owners)==1
    assert g._s19_unfinished=="AG04_RESOLUTION"
    before=g.snap();events=list(g.events);steps=g.step
    try:g.vote(g.vote_order()[-1],"FOR",0,0)
    except Blocked:pass
    else:raise AssertionError("duplicate final vote allowed")
    assert g.snap()==before and g.events==events and g.step==steps
    print(json.dumps({"case":"LEGAL_AG04_committed_failure","status":"BLOCKED",
      "seed":19341,"grant_steps":[e["step"] for e in grants],
      "claim_steps":[e["step"] for e in claims],
      "snapshot_sha":digest(before),"event_count":len(events),
      "reentry":"BLOCKED_NO_DUPLICATE"}))

if __name__=="__main__":
    for fault in ("invalid","none","interrupt","exception"):
        eligible_action(fault)
    synthetic_two_tier_failure()
    ag04_committed_failure()
    print("S19-R2 checkpoint and fail-closed assertions PASS; real human playtest NOT RUN")
