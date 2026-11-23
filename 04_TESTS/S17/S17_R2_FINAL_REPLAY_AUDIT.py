#!/usr/bin/env python3
"""S17-R2 actual legal replay verification with independent E26I source oracle.

S17-R1 game scripts are reused unchanged as actual legal behavior generators.
The canonical expected values are in S17_R2_CANONICAL_ORACLE, not the engine.
All evidence outputs go to --output; historic fixtures/logs remain untouched.
"""
import argparse, gzip, hashlib, json, pathlib, sys
from S17_R2_CANONICAL_ORACLE import (verify_industry_event, verify_purchase_event,
    S16_INDUSTRY_APPROVED)
from S17_R1_LEGAL_PLAYTHROUGHS import run as run_original_game
from S17_R1_FOUR_POLICY_AI import run as run_original_ai
from S17_SMOKE import play as run_original_smoke
from S17_S16_INTEGRATED_ENGINE import NAMES

ECONOMY_BASELINE={"status":"NORMAL","round":6,
                  "VP":{"N01":201,"N02":66,"N03":-28,"N04":-10},
                  "industry_G_O_I_VP":[730,11,5,149],"actions":120,
                  "U_created":9,"U_paid":9,"U_destroyed":0,"U":0}
MILITARY_BASELINE={"status":"MILITARY","round":6,"actions":120,
                   "U_created":9,"U_paid":0,"U_destroyed":9,"U":0}
SMOKE_BASELINE={
    17001:{"VP":{"N01":8,"N02":66,"N03":-42,"N04":101},"industry_N01":2},
    17002:{"VP":{"N01":2,"N02":64,"N03":-42,"N04":97},"industry_N01":2}}
AI_BASELINE={17701:{"N01":4,"N02":90,"N03":49,"N04":112},
             17702:{"N01":8,"N02":86,"N03":67,"N04":124}}

def dump_events(g,path):
    data="".join(json.dumps(e,sort_keys=True,ensure_ascii=False,separators=(",",":"))+"\n"
                 for e in g.events).encode("utf-8")
    path.write_bytes(gzip.compress(data,mtime=0))
    return {"event_sha256":hashlib.sha256(data).hexdigest(),
            "gzip_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
            "event_count":len(g.events)}

def compare_ag04_no_double_count(g):
    results=[]
    events=g.events
    for i,event in enumerate(events):
        if event["action"]!="AG04_RESEARCH_SIMULTANEOUS":continue
        end=next(j for j in range(i+1,len(events)) if events[j]["action"]=="AGENDA_RESOLVE")
        chain=events[i:end+1]
        for a,b in zip(chain,chain[1:]):
            assert a["post_state"]==b["pre_state"],(g.id,a["step"],b["step"])
        first,last=chain[0]["pre_state"],chain[-1]["post_state"]
        sub=chain[:-1]
        for n in NAMES:
            for field in ("G","O","R","VP","temp","Q","S"):
                delta=sum(e["post_state"]["players"][n][field]-
                          e["pre_state"]["players"][n][field] for e in sub)
                actual=last["players"][n][field]-first["players"][n][field]
                assert actual==delta,(g.id,n,field,actual,delta)
                parent=chain[-1]["post_state"]["players"][n][field] - chain[-1]["pre_state"]["players"][n][field]
                assert parent==0,("parent duplicated child state",n,field)
        # TX only changes once, whether eligible before/after card.
        claims=sum(1 for e in chain for atom in e["atoms"] if atom[0]=="TX-01_CLAIM")
        assert claims<=1
        assert not any(a[0] in ("R","G","O","VP","W","S") for a in chain[-1]["atoms"])
        results.append({"round":event["round"],"child_events":len(sub),
                        "parent_delta_zero":True,"TX_claims":claims})
    return results

def action_oracle(g,actions):
    # Each recorded placement must correspond to one actual legal game event.
    game_actions=[e for e in g.events if e["player"] in NAMES and
                  e["action"] in {a["action"] for a in actions} and
                  e["legality"] and e["action"] not in ("PURCHASE_OIL","INDUSTRY_OIL_PURCHASE")]
    expected=[(a["round"],a["actor"],a["action"],a["number"]) for a in actions]
    observed=[(e["round"],e["player"],e["action"],
               e["pre_state"]["players"][e["player"]]["action_order"]) for e in game_actions]
    assert expected==observed,("placement order/number mismatch",expected[:4],observed[:4])
    for e in game_actions:
        n=e["player"];pre,post=e["pre_state"],e["post_state"]
        assert post["players"][n]["placements"]==pre["players"][n]["placements"]+1
    return {"worker_placements":len(game_actions),"action_order_match":True,
            "worker_consumption_match":True}

def economic_audit(g,actions,industrial):
    expected=ECONOMY_BASELINE
    assert g.ended==expected["status"] and g.r==expected["round"]
    assert {n:g.p(n).VP for n in NAMES}==expected["VP"]
    a=action_oracle(g,actions)
    assert a["worker_placements"]==expected["actions"]
    canonical=[verify_industry_event(e) for e in g.events if e["action"]=="INDUSTRY_DEVELOP"]
    assert len(canonical)==5 and all(e["nation"]=="N01" for e in canonical)
    assert [e["round"] for e in canonical]==[1,2,3,4,5]
    values=[sum(e["actual_G_O_I_VP"][i] for e in canonical) for i in range(4)]
    assert values==expected["industry_G_O_I_VP"],values
    assert [e["expected_G_O_I_VP"] for e in canonical]==[
        [35,1,1,4],[65,1,1,8],[110,2,1,21],[170,3,1,46],[350,4,1,70]]
    assert g.U_created==expected["U_created"] and g.U_paid==expected["U_paid"]
    assert g.U_destroyed==expected["U_destroyed"] and g.U==expected["U"]
    # Independent source of U: successful purchases ONLY, not card/O/industry costs.
    purchases=[verify_purchase_event(e) for e in g.events if e["action"]=="INDUSTRY_OIL_PURCHASE"]
    action_oil=[e for e in g.events if e["action"]=="PURCHASE_OIL" and e["legality"]]
    assert sum(e["U"] for e in purchases)+3*sum(
        e["post_state"]["players"][e["player"]]["O"]-
        e["pre_state"]["players"][e["player"]]["O"] for e in action_oil)==9
    assert len({(a["round"],a["actor"],a["number"]) for a in actions})<=len(actions)
    assert g.industry_rounds["N01"]==[1,2,3,4,5]
    assert sum(row[0] for row in S16_INDUSTRY_APPROVED)==750
    assert sum(row[1] for row in S16_INDUSTRY_APPROVED)==11
    assert sum(row[2] for row in S16_INDUSTRY_APPROVED)==5
    assert sum(row[3] for row in S16_INDUSTRY_APPROVED)==149
    return {"seed":17601,"status":"PASS_FEASIBILITY","normal_round":6,
            "canonical_industry":canonical,"industry_totals_G_O_I_VP":values,
            "action_oracle":a,"oil_purchases":purchases,"U_created":g.U_created,
            "U_paid":g.U_paid,"U_destroyed":g.U_destroyed,"U_outstanding":g.U,
            "AG04_atoms":compare_ag04_no_double_count(g)}

def military_audit(g,actions):
    base=MILITARY_BASELINE
    assert g.ended==base["status"] and g.r==base["round"]
    a=action_oracle(g,actions)
    assert a["worker_placements"]==base["actions"]
    assert (g.U_created,g.U_paid,g.U_destroyed,g.U)==(9,0,9,0)
    terminal=[(i,e) for i,e in enumerate(g.events) if e["action"]=="MILITARY_AUTO_END"]
    assert len(terminal)==1
    index,last=terminal[0]
    assert last["player"]=="N03" and last["round"]==6
    assert last["pre_state"]["phase"]=="actions"
    assert g.events[index-1]["player"]=="N03"
    assert last["post_state"]["ended"]=="MILITARY"
    assert last["post_state"]["U"]==0
    assert last["post_state"]["U_destroyed"]-last["pre_state"]["U_destroyed"]==9
    assert all(e["action"] not in ("AGENDA_BEGIN","INDUSTRY_DEVELOP","ROUND_END","FINAL_6R")
               for e in g.events[index:])
    assert not any(e["action"]=="FINAL_6R" for e in g.events)
    return {"seed":17602,"status":"PASS_MILITARY","round":6,"owner":"N03",
            "terminal_step":last["step"],"terminal_branch":"MILITARY",
            "U_created":9,"U_paid":0,"U_destroyed":9,"U_outstanding":0,
            "no_post_termination_phases":True,"action_oracle":a,
            "AG04_atoms":compare_ag04_no_double_count(g)}

def run_all(output):
    output.mkdir(parents=True,exist_ok=True)
    results={}
    for mode,seed in (("economy",17601),("military",17602)):
        g,actions,industrial,issues,ledger=run_original_game(mode,seed)
        assert not issues,issues
        audit=economic_audit(g,actions,industrial) if mode=="economy" else military_audit(g,actions)
        audit.update(dump_events(g,output/f"{mode}_raw_events.jsonl.gz"))
        (output/f"{mode}_legal_actions.json").write_text(json.dumps(actions,ensure_ascii=False,indent=2))
        (output/f"{mode}_industry_ledger.json").write_text(json.dumps(industrial,ensure_ascii=False,indent=2))
        (output/f"{mode}_all_resource_deltas.json").write_text(json.dumps(ledger,ensure_ascii=False,indent=2))
        results[mode]=audit
    smoke={}
    for seed,b in SMOKE_BASELINE.items():
        g=run_original_smoke(seed)
        assert g.ended=="NORMAL" and g.r==6
        assert {n:g.p(n).VP for n in NAMES}==b["VP"]
        assert g.industry_levels["N01"]==b["industry_N01"]
        smoke[str(seed)]={"status":"PASS_NORMAL","VP":b["VP"],**dump_events(g,output/f"smoke_{seed}_raw_events.jsonl.gz")}
    results["smoke"]=smoke
    ai={}
    for seed in (17701,17702,17703):
        first=run_original_ai(seed);second=run_original_ai(seed)
        assert first==second
        assert first["status"]=="NORMAL" and first["round"]==6
        if seed in AI_BASELINE:assert first["VP"]==AI_BASELINE[seed]
        ai[str(seed)]={"status":"PASS_NORMAL","baseline_match":True,"results":first}
    results["four_axis_ai"]=ai
    code=pathlib.Path("03_ENGINE/S17_S16_INTEGRATED_ENGINE.py").read_bytes()
    results["engine_sha256"]=hashlib.sha256(code).hexdigest()
    results["source"]="S16 E46R E26I S16-only trial; canonical oracle is independent of engine.INDUSTRY"
    (output/"s17_r2_replay_audit.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
    print(json.dumps({"economy":results["economy"]["status"],
                      "military":results["military"]["status"],
                      "smoke":list(smoke),"ai":list(ai),
                      "industry_totals":results["economy"]["industry_totals_G_O_I_VP"],
                      "engine_sha256":results["engine_sha256"]},ensure_ascii=False))
if __name__=="__main__":
    cli=argparse.ArgumentParser();cli.add_argument("--output",required=True)
    run_all(pathlib.Path(cli.parse_args().output))
