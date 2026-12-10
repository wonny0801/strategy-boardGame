#!/usr/bin/env python3
"""S15 factorial 2x2: same seeds, roles, draft rules, engine, independent VP/U checks.
A original AI/baseline; B support-defence AI/baseline;
C original AI/experimental POL-M-FIX=6; D support-defence AI/experimental.
All four arms keep the original four role labels and objective-selection policy.
"""
import argparse,collections,hashlib,itertools,json,pathlib,statistics,sys
from S13B_COMPLETE_RULE_ENGINE import NAMES
from S14_AGENTS import Agent
from S15_BALANCE_PROFILES import use_profile,selftest,PROFILES
import S14_SIMULATION_RUNNER as runner
from S14_8_VP_LEDGER_AUDIT import audit,negative_tests
from S14_2_COMBINED_COMPETITION import oracle as u_oracle
from S14_3_SAME_OWNER_SEARCH import independent_termination
from S14_5_COUNTERPLAY_COMPETITION import fee_oracle

ROLES=("economy","politics","military","research")
ARMS={"A":("baseline",False),"B":("baseline",True),
      "C":("politics_fixed_6",False),"D":("politics_fixed_6",True)}

class DefensiveAgent(Agent):
    """Changes prioritization only, not rules or observations; original policy unaltered."""
    def score(self,obs,a):
        base=super().score(obs,a)
        if self.policy not in ("economy","research"): return base
        p=obs["players"][obs["actor"]]
        if a=="POL-U" and p["P"]<=45:
            # Urgent recover to avoid 0-rate next-round income and VP penalty.
            return base+(180 if p["P"]<=30 else 100)
        if a=="POL-F" and p["P"]<=30:
            return base+110
        return base

def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()

def experiment(args):
    if args.count<1:raise ValueError("positive count required")
    selftest();negative_tests()
    out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
    engine_hash=sha("03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py")
    agent_hash=sha("03_ENGINE/agents/S14_AGENTS.py")
    source_hashes={p:sha(p) for p in
        ("03_ENGINE/balance/S15_BALANCE_PROFILES.py",
         "04_TESTS/S15/S15_BALANCE_EXPERIMENT.py")}
    rows=[];matches=[];errors=[]
    for arm,(profile,defence) in ARMS.items():
        with use_profile(profile):
            for k in range(args.count):
                idx=args.start+k
                mapping=dict(zip(NAMES,list(itertools.permutations(ROLES))[k%24]))
                match,nations,events,decisions=runner.run_one(
                    idx,engine_hash,agent_hash,
                    profile="S15-"+arm+"-"+profile,
                    agent_class=DefensiveAgent if defence else Agent,
                    mapping_override=mapping,fixed_orders=False)
                m={"arm":arm,"index":idx,"profile":profile,
                    "ai_defence":defence,"status":match["status"],
                    "seed":match["seed"],"winner":match["winner"],
                    "replay_sha256":match["replay_sha256"],
                    "mapping":mapping,"draft":match["draft_order"],
                    "objectives":match["objectives"],
                    "order":match["action_number_history"],
                    "U_created":match["U_created"],"U_paid":match["U_paid"],
                    "U_destroyed":match["U_destroyed"],
                    "U_outstanding":match["U_outstanding"],"error":match["errors"]}
                matches.append(m)
                if match["status"] not in ("NORMAL","MILITARY"):
                    errors.append({"arm":arm,"index":idx,"reason":"incomplete","status":match["status"],
                                   "detail":match["errors"]});continue
                try:
                    ledger=audit(match,nations,events)
                    u_oracle(match,events)
                    independent_termination(match,events)
                    fee_oracle(match,events)
                except Exception as exc:
                    errors.append({"arm":arm,"index":idx,"reason":"oracle","detail":repr(exc)})
                    continue
                high=max(n["final_VP"] for n in nations)
                for n in nations:
                    player=n["nation"]
                    rows.append({"arm":arm,"index":idx,"seed":match["seed"],
                         "nation":player,"policy":n["agent"],"objective":n["objective"],
                         "status":match["status"],"win":int(match["winner"]==player),
                         "VP":n["final_VP"],"VP_gap":high-n["final_VP"],
                         "P":n["P_final"],"G":n["G_final"],"Q":n["Q_final"],
                         "R":n["R_final"],"M":n["M_final"],
                         "oil_spent":n["oil_spent"],"tx":n["tx_owned"],
                         "components":ledger["components"][player],
                         "political_recovery_actions":sum(
                             1 for x in decisions if x["actor"]==player and
                             x["action"] in ("POL-F","POL-U","POL-H"))})
                if args.events:
                    with open(out/("events_"+arm+".jsonl"),"a",encoding="utf-8") as f:
                        f.write(json.dumps({"index":idx,"events":events},ensure_ascii=False)+"\n")
                if k%24==23 or k==args.count-1:
                    print(arm,k+1,"/",args.count,"completed",flush=True)
    summary={"status":"EXPERIMENTAL; NO OFFICIAL PROMOTION",
             "base_main":"2ec1b96e0795f84bf883d26a306fb2e5b0034e27",
             "start":args.start,"conditions_per_arm":args.count,
             "expected_matches":args.count*len(ARMS),"observed_matches":len(matches),
             "audited_matches":len(rows)//4,"errors":errors,"source_hashes":source_hashes,
             "engine_sha256":engine_hash,"agent_sha256":agent_hash,"arms":{}}
    for arm in ARMS:
        sub=[x for x in rows if x["arm"]==arm]
        games=[m for m in matches if m["arm"]==arm]
        result={"games":len(games),"audited":len(sub)//4,
                "terminal":dict(collections.Counter(m["status"] for m in games)),
                "roles":{}}
        for role in ROLES:
            sample=[x for x in sub if x["policy"]==role]
            normal=[x for x in sample if x["status"]=="NORMAL"]
            avg=lambda key,ss:round(statistics.mean(x[key] for x in ss),4) if ss else None
            result["roles"][role]={"entries":len(sample),
                "wins":sum(x["win"] for x in sample),
                "military_wins":sum(x["win"] and x["status"]=="MILITARY" for x in sample),
                "normal_VP_mean":avg("VP",normal),"normal_gap_mean":avg("VP_gap",normal),
                "P_mean":avg("P",sample),"G_mean":avg("G",sample),
                "Q_mean":avg("Q",sample),"R_mean":avg("R",sample),
                "recovery_actions_mean":avg("political_recovery_actions",sample),
                "support_zero_count":sum(x["P"]==0 for x in sample),
                "mean_political_penalty":round(statistics.mean(
                  x["components"].get("political_penalty",0) for x in sample),4) if sample else None}
        summary["arms"][arm]=result
    (out/"S15_METRICS.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"S15_MATCHES.json").write_text(json.dumps(matches,ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"S15_COMPONENTS.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
    if errors or len(matches)!=args.count*4 or len(rows)!=args.count*16:
        raise SystemExit("S15 FAILED: inspect S15_METRICS.json errors")
    # Check 2x2 paired input conditions; objective dependence is held by unmodified selection policy.
    for k in range(args.count):
        ms=[m for m in matches if m["index"]==args.start+k]
        assert len(ms)==4 and len({m["seed"] for m in ms})==1
        assert len({json.dumps(m["mapping"],sort_keys=True) for m in ms})==1
        assert len({m["draft"] for m in ms})==1
        assert len({m["objectives"] for m in ms})==1
    print("S15 PASS",summary["observed_matches"],"legal audited matches")
    return summary

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--start",type=int,default=31000)
    p.add_argument("--count",type=int,default=4)
    p.add_argument("--out",required=True)
    p.add_argument("--events",action="store_true")
    experiment(p.parse_args())
