#!/usr/bin/env python3
"""S19 scenario tests operate through the same Terminal menu/submit boundary.
No test injects resources, VP, stage, workers or phase.
"""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"03_ENGINE"))
from S19_HUMAN_CLI import Terminal, NAMES
from S17_S16_INTEGRATED_ENGINE import S17Game
from S19_INPUT_PATH_TESTS import first_or_matching


def round_actions(policy, seed):
    ui=Terminal(scripted=policy,output=lambda line:None)
    game=S17Game(seed=seed)
    game.start_round(order_choices=ui.order_choices(game))
    ui.actions(game)
    assert not game.ended and all(game.avail(n)==0 for n in NAMES)
    assert game.phase=="actions"
    return ui,game


def forced_vote(outcome):
    voter_index=[0]
    def policy(caption,options):
        if "vote on" in caption:
            i=voter_index[0];voter_index[0]+=1
            target={"FOR":["FOR"]*4,
                    "AGAINST":["AGAINST"]*4,
                    "TIE_VOID":["FOR","AGAINST","FOR","AGAINST"]}[outcome][i]
            return str(options.index(target)+1)
        if "influence votes" in caption: return str(options.index(1)+1) if 1 in options else "1"
        return first_or_matching(caption,options)
    ui,game=round_actions(policy,seed=19200+{"FOR":1,"AGAINST":2,"TIE_VOID":3}[outcome])
    ui.agenda(game)
    assert game.agenda_result==outcome,(outcome,game.agenda_result)
    events=[e for e in game.events if e["action"]=="AGENDA_RESOLVE"]
    assert len(events)==1
    if outcome=="AGAINST":
        assert any(a[0]=="NO_EFFECT" for a in events[0]["atoms"])
    if outcome=="TIE_VOID":
        assert any(a[0]=="TIE_VOID" for a in events[0]["atoms"])
    assert sum(e["action"]=="AGENDA_VOTE" for e in game.events)==4
    ui.industry(game)
    assert game.industry_current() is None
    game.settle_round()
    assert game.invariant()
    print(json.dumps({"case":"agenda_"+outcome,"status":"PASS","votes":len(game.agenda_votes),
                      "industry_levels":game.industry_levels,"U":game.U_created}))


def paid_votes():
    seen=[0]
    def policy(caption,options):
        if "vote on" in caption: return str(options.index("FOR")+1)
        if "influence votes" in caption: return str(options.index(0)+1)
        if "additional votes" in caption:
            seen[0]+=1
            return str(options.index(1 if seen[0]==1 else 0)+1)
        return first_or_matching(caption,options)
    ui,game=round_actions(policy,19301)
    ui.agenda(game)
    paid=[e for e in game.events if e["action"]=="AGENDA_VOTE" and any(a==["G",-50] for a in e["atoms"])]
    assert len(paid)==1
    assert paid[0]["post_state"]["players"][paid[0]["player"]]["G"] == paid[0]["pre_state"]["players"][paid[0]["player"]]["G"]-50
    assert sum(v["extra"] for v in game.agenda_votes.values())==1
    print('{"case":"extra_vote_50G","status":"PASS"}')


def tech_ultimate():
    def policy(caption,options):
        if "ACTION_BEFORE" in caption and caption.startswith("N04"):
            for name in ("NU-07","TECH-F"):
                for i,v in enumerate(options):
                    if v.startswith("place "+name):
                        return str(i+1)
        return first_or_matching(caption,options)
    ui,game=round_actions(policy,19302)
    assert "NU-07" in game.p("N04").used
    assert sum(cid.startswith("T1-") for cid in game.p("N04").claimed)==1
    first=game.p("N04").claimed[0]
    assert game.tech_owners[first]=="N04"
    before=game.snap()
    assert not ui.submit(game,"place","N04","NU-07")
    assert game.snap()==before
    print(json.dumps({"case":"ultimate_technology","status":"PASS","card":first}))


def main():
    for result in ("FOR","AGAINST","TIE_VOID"):
        forced_vote(result)
    paid_votes()
    tech_ultimate()
    print("S19_SCENARIOS: PASS in covered trial input paths; not full human gameplay")


if __name__=="__main__":main()
