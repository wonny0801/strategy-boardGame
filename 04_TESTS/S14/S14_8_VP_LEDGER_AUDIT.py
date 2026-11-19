#!/usr/bin/env python3
"""S14.8 independent, event-sourced VP reconciliation. No engine/rule mutations."""
import collections
import json
from S13B_COMPLETE_RULE_ENGINE import NAMES

def category(action, atoms, player):
    if action == "FINAL_6R":
        return "final_" + next((str(a[1]) for a in atoms if len(a)>2 and a[0]==player and a[1] in ("POL_FINAL","NF","NO","TX")), "other")
    if action == "ROUND_END": return "political_penalty"
    if action.startswith("APPROVE_ECON-MARKET"): return "market_takeover_20vp"
    if action.startswith("APPROVE_"): return "special_achievement"
    if action.startswith("TECH"): return "research_action_or_claim"
    if action.startswith("POL"): return "political_action"
    if action.startswith("ECON"): return "economic_action"
    if action.startswith("MIL"): return "military_action"
    if action.startswith("NU-"): return "ultimate"
    if action.startswith("ROUND_START"): return "production"
    return "other_" + action

def audit(match, nations, events):
    """Use snapshots rather than engine final_breakdown to avoid circular scoring.

    Reconcile each *individual* transition, classify its actual VP delta, require
    continuity across events, and check every country against exported final VP.
    """
    if not events: raise AssertionError("empty event ledger")
    failures=[]
    baseline={n:int(events[0]["pre_state"]["players"][n]["VP"]) for n in NAMES}
    totals=dict(baseline)
    components={n:collections.Counter({"initial":baseline[n]}) for n in NAMES}
    transactions={n:[] for n in NAMES}
    previous=None
    for e in events:
        pre=e["pre_state"];post=e["post_state"]
        if previous is not None:
            for n in NAMES:
                if pre["players"][n]["VP"] != previous["players"][n]["VP"]:
                    failures.append({"step":e["step"],"country":n,"cause":"noncontiguous VP snapshots"})
        for n in NAMES:
            a=int(pre["players"][n]["VP"]);b=int(post["players"][n]["VP"]);d=b-a
            if not d:continue
            relevant=[x for x in e.get("atoms",[]) if isinstance(x,(list,tuple)) and len(x)>2 and x[0]==n]
            if e["action"]=="FINAL_6R":
                attributed=sum(int(x[2]) for x in relevant if x[1] in ("POL_FINAL","NF","NO","TX"))
                if attributed!=d:
                    failures.append({"step":e["step"],"country":n,"cause":"final atom mismatch","delta":d,"atoms":relevant})
                for x in relevant:
                    if x[1] in ("POL_FINAL","NF","NO","TX"):components[n]["final_"+x[1]]+=int(x[2])
            else:
                cat=category(e["action"],e.get("atoms",[]),n)
                components[n][cat]+=d
                if e["action"].startswith("APPROVE_ECON-MARKET") and d!=20:
                    failures.append({"step":e["step"],"country":n,"cause":"DEC165 VP mismatch","delta":d})
                if e["action"]=="ROUND_END":
                    penalties=sum(int(x[2]) for x in relevant if x[1] in ("CAUTION","RIOT"))
                    if penalties!=d:
                        failures.append({"step":e["step"],"country":n,"cause":"politics penalty mismatch","delta":d,"atoms":relevant})
            totals[n]+=d
            transactions[n].append({"step":e["step"],"round":e["round"],"action":e["action"],"delta":d})
        previous=post
    exported={r["nation"]:r for r in nations}
    if set(exported)!=set(NAMES):failures.append({"cause":"missing nation results"})
    for n in NAMES:
        actual=int(events[-1]["post_state"]["players"][n]["VP"])
        if totals[n]!=actual:failures.append({"country":n,"cause":"snapshot reconciliation","expected":totals[n],"actual":actual})
        if n in exported:
            if int(exported[n]["final_VP"])!=actual:
                failures.append({"country":n,"cause":"runner exported VP mismatch","actual":actual,"exported":exported[n]["final_VP"]})
            if int(exported[n]["initial_VP"])!=baseline[n]:
                failures.append({"country":n,"cause":"initial VP mismatch"})
        if sum(components[n].values())!=actual:
            failures.append({"country":n,"cause":"component sum mismatch"})
    if match["status"]=="NORMAL" and events[-1]["action"]!="FINAL_6R":
        failures.append({"cause":"missing NORMAL terminal final"})
    if match["status"]=="MILITARY" and events[-1]["action"]!="MILITARY_AUTO_END":
        failures.append({"cause":"missing MILITARY terminal"})
    if failures: raise AssertionError(json.dumps(failures[:12],ensure_ascii=False))
    return {"status":match["status"],"winner":match["winner"],"totals":totals,
            "components":{n:dict(components[n]) for n in NAMES},
            "transactions":transactions,"event_count":len(events)}

def negative_tests():
    sample={"status":"NORMAL","winner":"N01"}
    players={n:{"VP":10} for n in NAMES}
    ev={"step":1,"round":6,"action":"FINAL_6R","atoms":[["N01","NF",5]],
        "pre_state":{"players":players},
        "post_state":{"players":{**players,"N01":{"VP":15}}}}
    nations=[{"nation":n,"initial_VP":10,"final_VP":15 if n=="N01" else 10} for n in NAMES]
    assert audit(sample,nations,[ev])["totals"]["N01"]==15
    corrupted=[dict(x) for x in nations];corrupted[0]={**corrupted[0],"final_VP":16}
    try:audit(sample,corrupted,[ev])
    except AssertionError:pass
    else:raise AssertionError("negative mismatch not detected")
    ev2={**ev,"atoms":[["N01","NF",4]]}
    try:audit(sample,nations,[ev2])
    except AssertionError:pass
    else:raise AssertionError("negative final atom mismatch not detected")
    print("VP oracle positive/negative selftests PASS")

if __name__=="__main__":negative_tests()
