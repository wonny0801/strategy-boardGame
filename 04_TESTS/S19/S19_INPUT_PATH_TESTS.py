#!/usr/bin/env python3
"""S19 input-path integration, not simulated human participants."""
import hashlib
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"03_ENGINE"))
from S19_HUMAN_CLI import Terminal, digest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"S17"))
from S17_R1_LEGAL_PLAYTHROUGHS import state_ledger
from S17_S16_INTEGRATED_ENGINE import S17Game, NAMES


def first_or_matching(caption, options):
    # Every result is a numbered command passed through Terminal.ask, exactly
    # like human numeric input. No AI agent calls the engine directly.
    if options:
        preferred=[]
        if "Draft" in caption: preferred=["N01","N02","N03","N04"]
        elif "objective" in caption: preferred=["NO-01","NO-02","NO-03","NO-04"]
        elif "action number" in caption: preferred=["1","2","3","4"]
        elif "technology tier" in caption:
            # Avoid reserved-card collision in hypothetical AG04 precommits.
            slot=NAMES.index(caption.split()[0])
            return str(min(slot+1,len(options)))
        elif "ACTION_BEFORE" in caption:
            # Favor low-resource, non-damaging paths; every selected action is
            # supplied by the engine's legal_actions() at this exact turn.
            preferred=["place POL-F", "place ECON-F", "place TECH-F", "place MIL-F"]
        elif "ACTION_AFTER" in caption: preferred=["finish action"]
        elif "vote on" in caption: preferred=["FOR"]
        elif "industry decision" in caption: preferred=["develop","pass"]
        elif "influence votes" in caption: preferred=["0"]
        elif "additional votes" in caption: preferred=["0"]
        elif "choose" in caption: preferred=["1"]
        for key in preferred:
            for i,option in enumerate(options):
                if str(option).startswith(key):
                    return str(i+1)
    return "1"


def test_normal():
    output=[]
    terminal=Terminal(scripted=first_or_matching,output=output.append)
    game=terminal.run(seed=19001)
    assert game.ended=="NORMAL"
    assert game.r==6
    assert sum(e["action"]=="FINAL_6R" for e in game.events)==1
    assert sum(e["action"]=="ROUND_END" for e in game.events)==6
    assert sum(e["action"]=="AGENDA_RESOLVE" for e in game.events)==6
    assert game.invariant()
    state_ledger(game)  # independent original-event oil, VP, politics, industry, DEC109 audit
    assert game.U_created==game.U_paid+game.U_destroyed+game.U
    assert all(e["legality"] for e in game.events)
    print(json.dumps({"test":"interface_normal","result":"PASS","round":game.r,
                      "events":len(game.events),"input_count":len(terminal.inputs),
                      "input_sha256":digest(terminal.inputs),
                      "event_sha256":digest(game.events),"end":"NORMAL"}))
    return digest(game.events)


def test_invalid_numeric():
    attempts=iter(["not_a_number","999","1"])
    terminal=Terminal(scripted=lambda c,o:next(attempts),output=lambda x:None)
    selected=terminal.choose("test invalid numeric",["valid"])
    assert selected=="valid"
    assert terminal.errors==2
    assert len(terminal.inputs)==3
    print('{"test":"invalid_numeric","result":"PASS"}')


def test_reject_engine():
    t=Terminal(scripted=first_or_matching,output=lambda x:None)
    g=S17Game(seed=19002)
    g.start_round()
    n=g.current()
    before=g.snap()
    assert t.submit(g,"place",n,"INVALID-CELL") is False
    assert g.snap()==before
    assert t.submit(g,"purchase",n,999999) is False
    assert g.snap()==before
    assert t.submit(g,"industry_develop",n) is False
    assert g.snap()==before
    print('{"test":"invalid_engine_path","result":"PASS"}')


def main():
    test_invalid_numeric()
    test_reject_engine()
    a=test_normal()
    b=test_normal()
    assert a==b,(a,b)
    print('{"test":"same_input_replay","result":"PASS"}')
    print('S19_INPUT_PATH: PARTIAL (normal automation only; military-human-path NOT RUN)')


if __name__=="__main__":
    main()
