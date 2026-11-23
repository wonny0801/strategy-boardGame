#!/usr/bin/env python3
"""S17-R2 canonical-independent negative controls and AG-04 atom ledger audit.

Only synthetic fixtures use in-memory research thresholds or temporary mutation.
No mutations are committed to rules or canonical numeric data. In particular
S17_R2_CANONICAL_ORACLE does not import INDUSTRY from the game engine.
"""
import json
import S17_S16_INTEGRATED_ENGINE as engine
from S17_R2_CANONICAL_ORACLE import (
    S16_INDUSTRY_APPROVED, expected_industry, verify_industry_event)
from S17_S16_INTEGRATED_ENGINE import S17Game,NAMES

RESULTS=[]
def check(name,fn):
    try:RESULTS.append({"name":name,"status":"PASS","details":fn()})
    except Exception as exc:RESULTS.append({"name":name,"status":"FAIL","error":repr(exc)})

def ready(seed=17801):
    game=S17Game(seed=seed)
    game.start_round()
    while game.current():
        n=game.current()
        assert game.place(n,"ECON-F") is True
        game.finish_action(n)
    return game

def agenda_for(game,card="AG-02",choices=None):
    game.begin_agenda(card=card,tech_choices=choices)
    for n in game.vote_order():
        assert game.vote(n,"FOR",base=min(1,game.influence[n]))
    assert game.phase=="industry"

def ordinary_canonical():
    assert tuple(map(sum, zip(*S16_INDUSTRY_APPROVED)))==(750,11,5,149)
    assert expected_industry(4,1,True).paid_g==170
    assert expected_industry(1,0,False).paid_g==85
    assert expected_industry(1,0,True).paid_g==65
    assert expected_industry(5,1,False).awarded_vp==70
    return "independent literals E26I CAND-IND-02 + AG01 + I->50G"

def mutation(which):
    original=engine.INDUSTRY
    try:
        rows=list(original);row=list(rows[0])
        row[0 if which=="G" else 3]+=1
        rows[0]=tuple(row);engine.INDUSTRY=tuple(rows)
        game=ready(17810 if which=="G" else 17811)
        agenda_for(game)
        n=game.industry_current()
        assert game.industry_develop(n)
        ev=game.events[-1]
        detected=False
        try:verify_industry_event(ev)
        except AssertionError:detected=True
        assert detected,("mutation escaped oracle",which)
        return {"mutated_engine_only":which,"independent_oracle":"EXPECTED_FAIL_DETECTED",
                "real_engine_restored":True}
    finally:engine.INDUSTRY=original

def ag04_chain():
    game=ready(17820)
    # Explicit synthetic fixture: eligibility thresholds only, not a played match.
    game.p("N01").R=153
    game.p("N02").R=255
    agenda_for(game,"AG-04",{
        "N01":{1:"T1-04",2:"T2-04",3:"T3-04"},
        "N02":{4:"T4-04"}})
    agenda=[e for e in game.events if e["action"].startswith("AG04_") or e["action"]=="AGENDA_RESOLVE"]
    for a,b in zip(agenda,agenda[1:]):
        assert a["post_state"]==b["pre_state"],(a["action"],b["action"],"disconnected atoms")
    assert agenda[0]["action"]=="AG04_RESEARCH_SIMULTANEOUS"
    assert agenda[1]["action"]=="AG04_TX_PRE_BATCH"
    for n in NAMES:
        pre,post=agenda[0]["pre_state"],agenda[0]["post_state"]
        assert post["players"][n]["R"]-pre["players"][n]["R"]==2
    assert game.tx_owner=="N02"
    tx=[e for e in agenda if any(a[0]=="TX-01_CLAIM" for a in e["atoms"])]
    assert len(tx)==1
    cards=[e for e in agenda if e["action"]=="AG04_TECH_CARD"]
    n01=[next(a[1] for a in e["atoms"] if a[0]=="CLAIM")
         for e in cards if e["player"]=="N01"]
    assert n01==["T1-04","T2-04","T3-04"],n01
    assert any(next((a[1] for a in e["atoms"] if a[0]=="CLAIM"),None)=="T4-04"
               for e in cards if e["player"]=="N02")
    # Resource delta and effect atoms are compared exactly once per card.
    for ev in cards:
        pre,post=ev["pre_state"],ev["post_state"]
        n=ev["player"]
        change={k:post["players"][n][k]-pre["players"][n][k]
                for k in ("G","O","VP","R","Q","temp","S")}
        effect=[a for a in ev["atoms"] if a[0] in ("G","O","VP","R","Q","W","S")]
        assert len(effect)==1,effect
        target,amount=effect[0]
        key="temp" if target=="W" else target
        assert change[key]==amount,(ev["step"],target,amount,change)
        assert all(value==0 for k,value in change.items() if k!=key),change
    summary=agenda[-1]
    assert summary["action"]=="AGENDA_RESOLVE"
    assert ["AG04_CHILD_EVENTS_LEDGER_ONLY"] in summary["atoms"]
    for n in NAMES:
        assert all(summary["post_state"]["players"][n][k]==
                   summary["pre_state"]["players"][n][k] for k in ("G","O","VP","R","Q","temp","S"))
    for ev in agenda:
        assert ev["post_state"]["U_created"]==ev["pre_state"]["U_created"]
    assert game.p("N01").temp==1
    while game.industry_current():game.industry_pass(game.industry_current())
    game.settle_round()
    expires=[e for e in game.events if e["action"]=="S17_TEMP_WORKER_EXPIRE"]
    assert len(expires)==1 and expires[0]["player"]=="N01"
    ex=expires[0]
    assert ex["pre_state"]["players"]["N01"]["temp"]==1
    assert ex["post_state"]["players"]["N01"]["temp"]==0
    assert len([a for a in ex["atoms"] if a[0]=="TEMP_WORKER_EXPIRE"])==1
    assert game.p("N01").tech_worker_grants==1
    assert game.p("N01").placements==4
    return {"fixture":"SYNTHETIC","AG04_child_events":len(agenda)-1,
            "exclusive_card_order":n01,"TX_owner":game.tx_owner,
            "worker_grant_and_expiry_logged":True,"parent_double_count":False}

def ag04_simultaneous_tx():
    game=ready(17821)
    for n in ("N01","N02"):game.p(n).R=318
    agenda_for(game,"AG-04")
    start=next(e for e in game.events if e["action"]=="AG04_TX_PRE_BATCH")
    owner=next(n for n in game.order if n in ("N01","N02"))
    assert start["post_state"]["tx_owner"]==owner
    assert sum(1 for e in game.events for a in e["atoms"] if a[0]=="TX-01_CLAIM")==1
    return {"fixture":"SYNTHETIC","prioritized_TX":owner}

check("R2_CANONICAL_VALUES",ordinary_canonical)
check("R2_NEGATIVE_G_MUTATION",lambda:mutation("G"))
check("R2_NEGATIVE_VP_MUTATION",lambda:mutation("VP"))
check("R2_AG04_ATOMIC_CHAIN",ag04_chain)
check("R2_AG04_SIMULTANEOUS_TX",ag04_simultaneous_tx)

if __name__=="__main__":
    print(json.dumps(RESULTS,ensure_ascii=False,indent=2))
    assert all(x["status"]=="PASS" for x in RESULTS)
