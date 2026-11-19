#!/usr/bin/env python3
"""S14.8 4-role cross-over tournament, deterministic legal games, VP audit.

96 conditions = 24 policy permutations x 4 repeated seed blocks; all entries,
including failures, remain in denominators. No state injection or rule edits.
"""
import argparse, collections, csv, gzip, hashlib, itertools, json, pathlib, statistics
from S13B_COMPLETE_RULE_ENGINE import NAMES
from S14_AGENTS import Agent
import S14_SIMULATION_RUNNER as runner
from S14_8_VP_LEDGER_AUDIT import audit, negative_tests
from S14_2_COMBINED_COMPETITION import oracle as legacy_oracle
from S14_3_SAME_OWNER_SEARCH import independent_termination
from S14_5_COUNTERPLAY_COMPETITION import fee_oracle

BASE="8afebecea6352ae497332a4a0a3e9f34553a5b5f"
ROLES=("economy","politics","military","research")
FILES={"engine":"03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py",
       "runner":"03_ENGINE/runners/S14_SIMULATION_RUNNER.py",
       "policy":"03_ENGINE/agents/S14_AGENTS.py",
       "vp_oracle":"04_TESTS/S14/S14_8_VP_LEDGER_AUDIT.py",
       "competition":"04_TESTS/S14/S14_8_STRATEGY_COMPETITION.py"}
def sha(path):return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
def layout(i,start):
    k=i-start
    perm=list(itertools.permutations(ROLES))[k%24]
    return dict(zip(NAMES,perm))
def mean(values):
    return round(statistics.mean(values),4) if values else None
def summarize(entries,matches):
    valid=[m for m in matches if m["status"] in ("NORMAL","MILITARY")]
    out={"attempts":len(matches),"valid_games":len(valid),
         "termination_counts":dict(collections.Counter(m["status"] for m in matches)),
         "unique_conditions":len({(m["seed"],m["mapping"]) for m in matches}),
         "winners_by_nation":dict(collections.Counter(m["winner"] for m in valid)),
         "by_policy":{},"by_nation":{},"by_seat":{},"by_objective":{}}
    for dim,name in (("by_policy","policy"),("by_nation","nation"),
                     ("by_seat","seat"),("by_objective","objective")):
        for key in sorted({str(x[name]) for x in entries}):
            sub=[x for x in entries if str(x[name])==key]
            out[dim][key]={"entries":len(sub),"wins":sum(x["win"] for x in sub),
                "normal_mean_VP":mean([x["final_VP"] for x in sub if x["status"]=="NORMAL"]),
                "mean_margin_to_winner":mean([x["VP_gap"] for x in sub if x["status"]=="NORMAL"]),
                "mean_G":mean([x["G_final"] for x in sub]),
                "mean_O":mean([x["O_final"] for x in sub]),
                "mean_M":mean([x["M_final"] for x in sub]),
                "mean_R":mean([x["R_final"] for x in sub]),
                "mean_P":mean([x["P_final"] for x in sub]),
                "market_owner_count":sum(x["market_owner"] for x in sub),
                "tech_owner_count":sum(x["tx_owned"] for x in sub),
                "military_wins":sum(x["win"] and x["status"]=="MILITARY" for x in sub),
                "component_mean":{c:mean([x["components"].get(c,0) for x in sub])
                    for c in sorted({c for x in sub for c in x["components"]})}}
    return out
def run(args):
    if args.count<1:raise ValueError("count must be positive")
    negative_tests()
    out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
    hashes={k:sha(p) for k,p in FILES.items()}
    entries=[];matches=[];errors=[];seen=set()
    with gzip.open(out/"S14_8_EVENTS.jsonl.gz","wt",encoding="utf-8") as f, gzip.open(
      out/"S14_8_DECISIONS.jsonl.gz","wt",encoding="utf-8") as decisions_log:
      for i in range(args.start,args.start+args.count):
        mapping=layout(i,args.start)
        match,nations,events,decisions=runner.run_one(
            i,hashes["engine"],hashes["policy"],
            profile="S14.8-four-role-crossover",agent_class=Agent,
            mapping_override=mapping,fixed_orders=False)
        m={"index":i,"seed":match["seed"],"status":match["status"],
           "winner":match["winner"],"end_round":match["end_round"],
           "mapping":match["nation_to_agent"],"draft":match["draft_order"],
           "objectives":match["objectives"],"action_orders":match["action_number_history"],
           "replay_sha256":match["replay_sha256"],"error":match["errors"],
           "U_created":match["U_created"],"U_paid":match["U_paid"],
           "U_destroyed":match["U_destroyed"],"U_outstanding":match["U_outstanding"]}
        matches.append(m)
        for e in events:
            f.write(json.dumps({"index":i,"event":e},ensure_ascii=False)+"\n")
        for d in decisions:
            decisions_log.write(json.dumps({"index":i,"decision":d},ensure_ascii=False)+"\n")
        if match["status"] not in ("NORMAL","MILITARY"):
            errors.append({"index":i,"failure":"incomplete","status":match["status"],"error":match["errors"]})
            continue
        try:
            result=audit(match,nations,events)
            legacy_oracle(match,events)
            independent_termination(match,events)
            fee_oracle(match,events)
        except Exception as exc:
            errors.append({"index":i,"failure":"oracle","error":repr(exc)})
            continue
        for n in nations:
            player=n["nation"];final=n["final_VP"]
            winner_vp=max(x["final_VP"] for x in nations)
            entries.append({"index":i,"seed":match["seed"],"nation":player,
               "policy":n["agent"],"seat":n["seat"],"objective":n["objective"],
               "initial_VP":n["initial_VP"],"final_VP":final,
               "VP_gap":winner_vp-final,"status":match["status"],
               "win":int(match["winner"]==player),
               "G_final":n["G_final"],"O_final":n["O_final"],"M_final":n["M_final"],
               "R_final":n["R_final"],"P_final":n["P_final"],
               "Q_final":n["Q_final"],"B_final":n["B_final"],
               "oil_spent":n["oil_spent"],"oil_purchased":n["oil_purchased"],
               "market_owner":n["market_owned"],"tx_owned":n["tx_owned"],
               "tech_claims":n["tech_claims"],"components":result["components"][player],
               "transactions":result["transactions"][player]})
        if len(matches)<=4 or len(matches)%24==0:
            print("match",len(matches),"status",m["status"],"winner",m["winner"],flush=True)
    metrics=summarize(entries,matches)
    metrics.update({"base_main":BASE,"hashes":hashes,"start":args.start,"count":args.count,
        "oracle_failures":errors,"audited_games":len(entries)//4,
        "matched_unique_seed_policy":len({(x["seed"],x["mapping"]) for x in matches})==len(matches),
        "note":"No balance approval, experimental outcomes only; cross-over controls nation-policy but objective is policy dependent."})
    (out/"S14_8_METRICS.json").write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"S14_8_MATCHES.json").write_text(json.dumps(matches,ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"S14_8_VP_COMPONENTS.json").write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"attempts":len(matches),"valid":len(matches)-len([m for m in matches if m["status"] not in ("NORMAL","MILITARY")]),
                      "audited":len(entries)//4,"failures":len(errors),"termination":metrics["termination_counts"]}))
    if errors:raise SystemExit("S14.8 FAIL: see metrics oracle_failures")
    if len(matches)!=args.count or len(entries)!=4*args.count:raise SystemExit("S14.8 missing game")
    return metrics
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--start",type=int,default=21000)
    p.add_argument("--count",type=int,default=96)
    p.add_argument("--out",required=True)
    run(p.parse_args())
