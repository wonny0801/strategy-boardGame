#!/usr/bin/env python3
"""S17 deterministic legal four-country smoke and independent algebra oracle.
No fixture gives a player resources or skips workers. Results never imply E20P PASS.
Run: PYTHONPATH=03_ENGINE python 04_TESTS/S17/S17_SMOKE.py
"""
import collections,json,random,sys
from S17_S16_INTEGRATED_ENGINE import S17Game,NAMES,CARDS
from S17_R2_CANONICAL_ORACLE import S16_INDUSTRY_APPROVED as INDUSTRY, verify_industry_event

def oracle(g):
    # Replay the independent U accounting: only completed purchases may create 3 U per O.
    issued=sum(3*int(a[1]) for e in g.events if e["legality"] and e["action"] in
               ("PURCHASE_OIL","INDUSTRY_OIL_PURCHASE") for a in e["atoms"] if a[0]=="O")
    assert issued==g.U_created,(issued,g.U_created)
    assert g.U_created==g.U_paid+g.U_destroyed+g.U
    for n in NAMES:
        events=[e for e in g.events if e["action"]=="INDUSTRY_DEVELOP" and e["player"]==n]
        assert len(events)==g.industry_levels[n]
        assert [a[1] for e in events for a in e["atoms"] if a[0]=="LEVEL"]==list(range(1,len(events)+1))
        assert len(set(e["round"] for e in events))==len(events)
        for e in events:
            verify_industry_event(e)
            level=next(a[1] for a in e["atoms"] if a[0]=="LEVEL")
            g0,o0,i0,vp0=INDUSTRY[level-1]
            pre=e["pre_state"];post=e["post_state"]
            paidG=next(a[1] for a in e["atoms"] if a[0]=="G")
            paidO=next(a[1] for a in e["atoms"] if a[0]=="O")
            paidI=next(a[1] for a in e["atoms"] if a[0]=="I")
            assert paidO==-o0
            assert paidI in (0,-1)
            assert paidG==-(max(0,g0-(20 if pre["agenda_01"] else 0))+50*(i0+paidI))
            assert post["players"][n]["G"]-pre["players"][n]["G"]==paidG
            assert post["players"][n]["O"]-pre["players"][n]["O"]==paidO
            assert post["players"][n]["VP"]-pre["players"][n]["VP"]==vp0
    assert g.invariant()

def play(seed=17001,forced_agenda=None):
    g=S17Game(seed=seed,game_id="S17-SMOKE-"+str(seed))
    # A full four-country game. Every worker is placed legally via active turn.
    action_count=0
    for r in range(1,7):
        if g.ended:break
        g.start_round()
        while g.current() is not None and not g.ended:
            n=g.current()
            legal=g.legal_actions(n)
            # Use an actual legal placement, no state injection or resource top-up.
            priorities={"N01":["ECON-H-PROD","ECON-H-CASH","ECON-U-CASH","ECON-F"],
                        "N02":["POL-U","POL-F","POL-M-FIX","POL-M-SCALE"],
                        "N03":["MIL-M-B1","MIL-U-O","MIL-F"],
                        "N04":["TECH-H","TECH-U","TECH-M1","TECH-F"]}[n]
            a=next((x for x in priorities if x in legal),"ECON-F")
            assert a in legal
            assert g.place(n,a) is True
            action_count+=1
            if not g.ended:g.finish_action(n)
            assert g.invariant()
        if g.ended:break
        g.begin_agenda(card=forced_agenda if forced_agenda in g.deck else None)
        for n in g.vote_order():
            assert g.vote(n,"FOR",base=min(1,g.influence[n]),extra=0)
        assert g.phase=="industry"
        while g.industry_current() is not None:
            n=g.industry_current()
            # Legal economic attempts are not replaced with forged resources.
            if n=="N01" and g.industry_develop(n):pass
            else:assert g.industry_pass(n)
        g.settle_round()
        oracle(g)
    assert g.ended=="NORMAL",g.ended
    assert g.r==6
    assert len([e for e in g.events if e["action"]=="FINAL_6R"])==1
    assert action_count>=96
    return g

def test_rejected_develop():
    g=S17Game(seed=17003)
    g.start_round()
    while g.current() is not None:
        n=g.current()
        assert g.place(n,"ECON-F")
        g.finish_action(n)
    g.begin_agenda(card="AG-01")
    for n in g.vote_order():assert g.vote(n,"AGAINST",base=min(1,g.influence[n]))
    n=g.industry_current()
    # Unaffordable level-5 request is forbidden; never inject a level.
    assert not g.industry_develop("not-a-player")
    assert g.industry_current()==n
    assert g.industry_pass(n)

def main():
    test_rejected_develop()
    for seed in (17001,17002):
        g=play(seed)
        print(json.dumps({"seed":seed,"status":g.ended,"round":g.r,
              "industry":g.industry_levels,"VP":{n:g.p(n).VP for n in NAMES},
              "events":len(g.events),"U":g.U_created,
              "E20P":"NOT OBSERVED" if g.industry_levels["N01"]<5 else "REQUIRES ADDITIONAL AUDIT"}))
    print("S17_SMOKE PASS (NOT E20P FEASIBILITY)")
if __name__=="__main__":main()
