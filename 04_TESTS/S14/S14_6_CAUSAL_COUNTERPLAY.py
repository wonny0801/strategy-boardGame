#!/usr/bin/env python3
"""S14.6 paired policy intervention; real S14Game matches only, no state injection."""
import argparse, collections, csv, gzip, hashlib, json, pathlib, statistics
from S13B_COMPLETE_RULE_ENGINE import NAMES
import S14_SIMULATION_RUNNER as runner
from S14_2_COMBINED_COMPETITION import oracle as legacy_oracle
from S14_3_SAME_OWNER_SEARCH import independent_termination
from S14_5_COUNTERPLAY_COMPETITION import fee_oracle, sha
from S14_6_EARLY_COUNTERPLAY_AGENTS import Agent

BASE="1861ff7e9115856036a7219579449d6f05db3662"
ROOT={"engine":"03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py",
      "adapter":"03_ENGINE/S14_AI_COMPETITION_ENGINE.py",
      "runner":"03_ENGINE/runners/S14_SIMULATION_RUNNER.py",
      "policy":"03_ENGINE/agents/S14_6_EARLY_COUNTERPLAY_AGENTS.py",
      "test":"04_TESTS/S14/S14_6_CAUSAL_COUNTERPLAY.py"}
TEMPLATES=(("military_guard","market","politics","research"),
           ("military_guard","market","economy","random_legal"),
           ("military_guard","market","adaptive","politics"),
           ("military_guard","market","research","economy"),
           ("military_guard","market","military","politics"),
           ("military_guard","market","politics","random_legal"))

def layout(index,start,arm):
    k=index-start
    template=TEMPLATES[(k//4)%len(TEMPLATES)]
    mapping={n:template[(j+k%4)%4] for j,n in enumerate(NAMES)}
    mapping={n:("counter_"+arm if p=="market" else p) for n,p in mapping.items()}
    assert list(mapping.values()).count("counter_"+arm)==1
    assert list(mapping.values()).count("military_guard")==1
    return mapping

def trace_role(events, nation, fee, row):
    gold=collections.Counter()
    oil_bought=0; oil_cost=0; paid_military=0; reservations=[]; missed=[]
    for e in events:
        if e["player"] != nation:continue
        a=e["action"]
        pre=e["pre_state"]["players"][nation]
        post=e["post_state"]["players"][nation]
        if a.startswith("MIL-") and a!="MIL-VICTORY":
            paid_military+=max(0,pre["G"]-post["G"])
        if a=="PURCHASE_OIL":
            oil_bought+=max(0,post["O"]-pre["O"])
            oil_cost+=max(0,pre["G"]-post["G"])
        if a=="MIL-VICTORY": reservations.append({"round":e["round"],"step":e["step"]})
        if a=="ROUND_END":
            gold["settlement_gold_delta"]+=post["G"]-pre["G"]
    payouts=sum(p["U"] for p in fee["unowned_payments"]+fee["owned_payments"] if p["winner"]==nation)
    denials=sum(p["U"] for p in fee["owned_payments"] if p["military_leader"]==nation and p["winner"]!=nation)
    lead_rounds=sum(nation==p["sole"] for p in fee["leaders_by_round"])
    return {"military_nation":nation,"military_win":int(row["status"]=="MILITARY" and row["winner"]==nation),
            "normal_win":int(row["status"]=="NORMAL" and row["winner"]==nation),
            "U_received_G":payouts,"U_denied_mechanical_G":denials,
            "leader_rounds":lead_rounds,"oil_purchased":oil_bought,"oil_purchase_G":oil_cost,
            "military_actions_G_spent":paid_military,"reservation":reservations,
            "gold_round_end_delta":gold["settlement_gold_delta"]}

def paired_stats(pairs,key,first="A",second="B"):
    diffs=[float(p[second][key])-float(p[first][key]) for p in pairs]
    n=len(diffs)
    if not n:return {"n":0,"mean_delta":None}
    avg=statistics.mean(diffs)
    sd=statistics.stdev(diffs) if n>1 else 0
    # Exploratory paired normal CI, not a claim of causal identification
    se=sd/(n**.5)
    return {"n":n,"mean_delta":round(avg,5),
            "paired_normal_95":[round(avg-1.96*se,5),round(avg+1.96*se,5)],
            "discordant_positive":sum(x>0 for x in diffs),
            "discordant_negative":sum(x<0 for x in diffs)}

def run(args):
    out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
    hashes={name:sha(path) for name,path in ROOT.items()}
    rows=[];roles=[];faults=[];details=[];pairs=[]
    with gzip.open(out/"S14_6_EVENTS.jsonl.gz","wt",encoding="utf8") as stream:
      for idx in range(args.start,args.start+args.count):
        pair={}
        for arm,policy in (("A","suppress"),("B","allow"),("C","early")):
            mapping=layout(idx,args.start,policy)
            military=next(n for n,v in mapping.items() if v=="military_guard")
            try:
                m,nations,events,decisions=runner.run_one(
                    idx,hashes["engine"],hashes["policy"],profile="S14.6-"+arm,
                    agent_class=Agent,mapping_override=mapping,fixed_orders=True)
                if m["status"] not in ("NORMAL","MILITARY"):
                    raise AssertionError("unfinished match "+str(m["status"]))
                legacy_oracle(m,events)
                independent_termination(m,events)
                fee=fee_oracle(m,events)
                q=next(n for n in nations if n["nation"]==military)
                trace=trace_role(events,military,fee,m)
                trace.update({"final_G":q["G_final"],"final_B":q["B_final"],
                              "final_M":q["M_final"],"final_O":q["O_final"],
                              "final_VP":q["final_VP"],"oil_upkeep":q["oil_spent"],
                              "final_P":q["P_final"]})
                obj=json.loads(m["objectives"]) if isinstance(m["objectives"],str) else m["objectives"]
                row={"index":idx,"seed":m["seed"],"arm":arm,"status":m["status"],
                     "winner":m["winner"],"military_nation":military,
                     "mapping":m["nation_to_agent"],"objectives":m["objectives"],
                     "draft":m["draft_order"],"seats":m["seat_order"],
                     "orders":m["action_number_history"],
                     "takeover_round":fee["takeover"]["round"] if fee["takeover"] else None,
                     "owner":m["market_owner"],"replay_sha256":m["replay_sha256"],
                     "oracle":"PASS",**trace}
                rows.append(row)
                roles.append({"index":idx,"arm":arm,"military":military,
                              "military_win":trace["military_win"],
                              "U_received_G":trace["U_received_G"],
                              "final_B":trace["final_B"],"final_M":trace["final_M"],
                              "final_G":trace["final_G"],"final_O":trace["final_O"],
                              "final_VP":trace["final_VP"]})
                details.append({"index":idx,"arm":arm,"takeover":fee["takeover"],
                                "fee_oracle":fee,"military":trace,
                                "nation_results":nations,"decisions":decisions,
                                "replay_sha256":m["replay_sha256"]})
                pair[arm]=row
                for event in events:
                    stream.write(json.dumps({"index":idx,"arm":arm,"event":event},sort_keys=True,ensure_ascii=False)+"\n")
            except Exception as exc:
                faults.append({"index":idx,"arm":arm,"error":repr(exc)})
                break
        if len(pair)==3:
            for field in ("seed","draft","seats"):
                # orders are fixed across arms; if encoded metadata differs, fail.
                if len({str(pair[a][field]) for a in ("A","B","C")})!=1:
                    faults.append({"index":idx,"pairing":field})
            for a in pair:
                for history in json.loads(pair[a]["orders"]):
                    if history["numbers"] != {n:j+1 for j,n in enumerate(NAMES)}:
                        faults.append({"index":idx,"arm":a,"pairing":"nonfixed_action_numbers"})
            if len({str(pair[a]["objectives"]) for a in ("A","B","C")})!=1:
                # Objective differences are a recorded confound, not silently ignored.
                for a in pair:pair[a]["objective_pairing_mismatch"]=True
            pairs.append(pair)
        if (idx-args.start+1)%16==0:print("conditions",idx-args.start+1,"/",args.count,flush=True)
    by_arm={}
    for arm in ("A","B","C"):
        sub=[x for x in rows if x["arm"]==arm]
        by_arm[arm]={"games":len(sub),"military_wins":sum(x["military_win"] for x in sub),
                     "military_ends":sum(x["status"]=="MILITARY" for x in sub),
                     "takeovers":sum(bool(x["owner"]) for x in sub),
                     "early_takeovers":sum(x["takeover_round"] is not None and x["takeover_round"]<=3 for x in sub),
                     "military_win_rate":sum(x["military_win"] for x in sub)/len(sub) if sub else None}
    metrics={"base_sha":BASE,"index_start":args.start,"requested_conditions":args.count,
             "completed_pairs":len(pairs),"games":len(rows),"by_arm":by_arm,
             "paired_B_minus_A":{key:paired_stats(pairs,key,"A","B") for key in
                  ("military_win","U_received_G","final_G","final_O","final_B","final_M","final_VP")},
             "paired_C_minus_A":{key:paired_stats(pairs,key,"A","C") for key in
                  ("military_win","U_received_G","final_G","final_O","final_B","final_M","final_VP")},
             "objective_mismatch_pairs":sum(any(p[a].get("objective_pairing_mismatch") for a in p) for p in pairs),
             "source_sha256":hashes,"faults":faults,"interpretation":"ITT comparison of randomized-seed fixed policies, not fee-takeover causality unless legal ownership transfers occur. Observed takeover-only comparison is selected and NOT causal."}
    (out/"S14_6_METRICS.json").write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding="utf8")
    (out/"S14_6_SCENARIOS.json").write_text(json.dumps(details,ensure_ascii=False,indent=2),encoding="utf8")
    with (out/"S14_6_MATCHES.csv").open("w",newline="",encoding="utf8") as f:
        if rows:
            # reservation is a variable-length JSON; csv serialized for portability.
            flattened=[{k:(json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v) for k,v in x.items()} for x in rows]
            writer=csv.DictWriter(f,fieldnames=sorted({k for row in flattened for k in row}))
            writer.writeheader();writer.writerows(flattened)
    print(json.dumps({"by_arm":by_arm,"pairs":len(pairs),"faults":faults[:5]},ensure_ascii=False),flush=True)
    if faults or len(pairs)!=args.count:raise SystemExit(1)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--start",type=int,default=18000)
    ap.add_argument("--count",type=int,default=96)
    ap.add_argument("--out",required=True)
    run(ap.parse_args())
