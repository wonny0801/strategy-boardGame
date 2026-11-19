#!/usr/bin/env python3
"""S14.7 legal four-nation paired experiments, event-source U accounting and ITT.

S14.5 historical scenarios are replayed separately, never pooled with new seeds.
No rule edits, state injections, selective successful-only causal estimates, or
cross-arm forced matching of divergent event histories.
"""
import argparse,collections,csv,gzip,hashlib,json,math,pathlib,statistics
from S13B_COMPLETE_RULE_ENGINE import NAMES
import S14_SIMULATION_RUNNER as runner
import S14_5_COUNTERPLAY_COMPETITION as s145
from S14_2_COMBINED_COMPETITION import oracle as legacy_oracle
from S14_3_SAME_OWNER_SEARCH import independent_termination
from S14_7_COUNTERPLAY_AGENTS import Agent

BASE="a95e60e729c1922304be6d3f78575c3a2bb9cd08"
ROOT={
 "engine":"03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py",
 "adapter":"03_ENGINE/S14_AI_COMPETITION_ENGINE.py",
 "runner":"03_ENGINE/runners/S14_SIMULATION_RUNNER.py",
 "candidate":"03_ENGINE/agents/S14_AGENTS.py",
 "s145":"03_ENGINE/agents/S14_5_COUNTERPLAY_AGENTS.py",
 "s147":"03_ENGINE/agents/S14_7_COUNTERPLAY_AGENTS.py",
 "oracle145":"04_TESTS/S14/S14_5_COUNTERPLAY_COMPETITION.py",
 "oracle147":"04_TESTS/S14/S14_7_COUNTERFACTUAL_COMPETITION.py"}
TEMPLATES=s145.TEMPLATES
METRICS=("military_win","military_any_win","military_U","military_denied","military_lead_rounds",
         "military_G","military_O","military_B","military_M","military_VP",
         "military_oil_spent","military_oil_purchased","military_gold_military",
         "economic_win","economic_G","economic_O","economic_B","economic_M",
         "economic_VP","economic_owner_U","economic_fee_owned",
         "military_end","normal_end","market_takeover")
def layout(index,start,preset,arm):
    k=index-start; template=TEMPLATES[(k//4)%len(TEMPLATES)];rotation=k%4
    roles={n:template[(i+rotation)%4] for i,n in enumerate(NAMES)}
    military=next(n for n,p in roles.items() if p=="military")
    economy=next(n for n,p in roles.items() if p=="market")
    transformed={n:("military_guard" if p=="military" else
                    preset+"_"+("allow" if arm=="B" else "suppress") if p=="market" else p)
                 for n,p in roles.items()}
    # A template with 2 military roles is intentionally not used: do not
    # accidentally assert which of them is the designated military specialist.
    return transformed,military,economy
def experiment_layout(index,start,preset,arm):
    k=index-start
    template=TEMPLATES[(k//4)%len(TEMPLATES)]
    rotation=k%4
    roles={n:template[(i+rotation)%4] for i,n in enumerate(NAMES)}
    military=next(n for n,p in roles.items() if p=="military")
    economy=next(n for n,p in roles.items() if p=="market")
    mapping={}
    for n,p in roles.items():
        if n==military:mapping[n]="military_guard"
        elif n==economy:mapping[n]=preset+("_suppress" if arm=="A" else "_allow")
        else:mapping[n]=p
    return mapping,military,economy
def payee_U(fee,n):
    return sum(x["U"] for x in fee["owned_payments"]+fee["unowned_payments"] if x["winner"]==n)
def trace(events,fee,m,nations,military,economic):
    ns={n["nation"]:n for n in nations}
    assert military!=economic
    def by_role(name,prefix):
        row=ns[name];reserve=[];military_gold=0;purchase_gold=0;oil_purchased=0
        initial=None;after=None;production_gold=0;gold_rate_events=[]
        for e in events:
            pre=e["pre_state"]["players"][name]
            post=e["post_state"]["players"][name]
            if initial is None:initial=pre
            if e["action"]=="APPROVE_ECON-MARKET-TAKEOVER" and e["player"]==name:
                after={"pre":{k:pre[k] for k in ("G","O","B","Q","VP")},
                       "post":{k:post[k] for k in ("G","O","B","Q","VP")},
                       "round":e["round"],"step":e["step"],"U":e["pre_state"]["U"]}
            if e["player"]==name:
                if e["action"]=="MIL-VICTORY":reserve.append([e["round"],e["step"]])
                if e["action"] in ("MIL-M-B1","MIL-M-B2","MIL-H-S"):
                    military_gold+=max(0,pre["G"]-post["G"])
                if e["action"]=="PURCHASE_OIL":
                    purchase_gold+=max(0,pre["G"]-post["G"])
                    oil_purchased+=max(0,post["O"]-pre["O"])
                if e["action"]=="ROUND_START":
                    production_gold+=max(0,post["G"]-pre["G"])
            if e["player"]==name and pre["rate"]!=post["rate"]:
                gold_rate_events.append([e["round"],e["step"],pre["rate"],post["rate"]])
        U=payee_U(fee,name)
        result={prefix+"_win":int(m["winner"]==name),
                prefix+"_G":row["G_final"],prefix+"_O":row["O_final"],
                prefix+"_B":row["B_final"],prefix+"_M":row["M_final"],
                prefix+"_VP":row["final_VP"],prefix+"_U":U}
        extras={"reservation":reserve,"oil_purchased":oil_purchased,"oil_purchase_gold":purchase_gold,
                "military_gold":military_gold,"production_G_lower_bound":production_gold,
                "rate_changes":gold_rate_events,"takeover_atom":after}
        return result,extras
    mil,mi=by_role(military,"military")
    econ,ec=by_role(economic,"economic")
    mil.update({"military_any_win":mil["military_win"],
                "military_lead_rounds":sum(x["sole"]==military for x in fee["leaders_by_round"]),
                "military_denied":sum(x["U"] for x in fee["owned_payments"]
                     if x["military_leader"]==military and x["winner"]!=military),
                "military_oil_spent":ns[military]["oil_spent"],
                "military_oil_purchased":mi["oil_purchased"],
                "military_gold_military":mi["military_gold"]})
    mil["military_win"]=int(m["status"]=="MILITARY" and m["winner"]==military)
    econ.update({"economic_owner_U":sum(x["U"] for x in fee["owned_payments"] if x["winner"]==economic),
                 "economic_fee_owned":int(fee["takeover"] is not None and fee["takeover"]["owner"]==economic)})
    return {**mil,**econ,"military_end":int(m["status"]=="MILITARY"),
            "normal_end":int(m["status"]=="NORMAL"),
            "market_takeover":int(fee["takeover"] is not None)},mi,ec

def ownership_audit(events,fee,owner):
    t=fee["takeover"]
    if not t:return None
    approvals=[e for e in events if e["action"]=="APPROVE_ECON-MARKET-TAKEOVER"]
    assert len(approvals)==1 and approvals[0]["player"]==owner
    e=approvals[0]
    n=owner; pre=e["pre_state"];post=e["post_state"]
    p=pre["players"][n];q=post["players"][n]
    assert p["B"]>=60 and p["G"]>=120
    assert q["G"]==p["G"]-120 and q["VP"]==p["VP"]+20
    assert pre["U"]==post["U"] and pre["U_created"]==post["U_created"]
    assert post["market_owner"]==n
    # An actual legal placement in the same round must precede the approval.
    reservation=[x for x in events if x["round"]==e["round"] and x["step"]<e["step"]
                 and x["player"]==n and x["action"]=="ECON-MARKET-TAKEOVER"]
    assert reservation,("no prior reservation",n,e["step"])
    place=reservation[-1];a=place["pre_state"]["players"][n];b=place["post_state"]["players"][n]
    # Action worker is spent at placement; the reservation/approval are distinct.
    assert a["workers"]+a.get("temp",0)-b["workers"]-b.get("temp",0)==1,("worker cost",place["step"])
    assert post["U"]==pre["U"],("wrong U transfer",e["step"])
    paid=sum(x["U"] for x in fee["owned_payments"] if x["winner"]==n and x["step"]>e["step"])
    denied=sum(x["U"] for x in fee["owned_payments"] if x["step"]>e["step"]
              and x["military_leader"] not in (None,n))
    return {"owner":n,"round":e["round"],"step":e["step"],"basic_B":p["B"],
            "G_paid":120,"worker_paid":1,"VP_awarded":20,
            "unpaid_U_inherited":pre["U"],"later_U_owner_G":paid,
            "fee_denied_other_sole_leaders_G":denied,
            "snapshot_before":{k:p[k] for k in ("G","O","B","Q","VP","P","M")},
            "snapshot_after":{k:q[k] for k in ("G","O","B","Q","VP","P","M")}}
def paired(data,key):
    diffs=[float(x["B"][key])-float(x["A"][key]) for x in data]
    n=len(diffs)
    if not n:return {"n":0}
    mean=statistics.mean(diffs)
    se=(statistics.stdev(diffs)/math.sqrt(n)) if n>1 else float("nan")
    return {"n":n,"mean_B_minus_A":round(mean,5),
            "paired_normal_95":[round(mean-1.96*se,5),round(mean+1.96*se,5)] if n>1 else None,
            "positive":sum(v>0 for v in diffs),"negative":sum(v<0 for v in diffs),
            "zero":sum(v==0 for v in diffs)}
def run(args):
    out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
    sources={k:s145.sha(v) for k,v in ROOT.items()}
    faults=[];rows=[];pairs=[];cases=[];replays=collections.Counter()
    presets=("candidate","counter") if args.preset=="both" else (args.preset,)
    with gzip.open(out/"S14_7_EVENTS.jsonl.gz","wt",encoding="utf8") as log:
      for preset in presets:
        for index in range(args.start,args.start+args.count):
            pair={}
            for arm in ("A","B"):
                mapping,military,economic=experiment_layout(index,args.start,preset,arm)
                try:
                    m,nations,events,decisions=runner.run_one(index,sources["engine"],sources["s147"],
                        profile="S14.7-"+preset+"-"+arm,agent_class=Agent,
                        mapping_override=mapping,fixed_orders=True)
                    assert m["status"] in ("NORMAL","MILITARY"),m["status"]
                    legacy_oracle(m,events)
                    independent_termination(m,events)
                    fee=s145.fee_oracle(m,events)
                    values,mil_extra,eco_extra=trace(events,fee,m,nations,military,economic)
                    take=ownership_audit(events,fee,m["market_owner"]) if fee["takeover"] else None
                    # A suppresses only the designated market role. Opponent takeover
                    # remains legal, so never silently assume A must have zero owners.
                    if arm=="A" and take and take["owner"]==economic:
                        raise AssertionError("suppressed economic role took market")
                    row={"index":index,"seed":m["seed"],"preset":preset,"arm":arm,
                         "status":m["status"],"winner":m["winner"],"military":military,
                         "economic":economic,"takeover_round":take["round"] if take else None,
                         "market_owner":m["market_owner"],"takeover_owner":take["owner"] if take else None,
                         "fee_denial_G":fee["denial_fee"],
                         "owned_fee_G":fee["owned_fee"],"unowned_fee_G":fee["unowned_fee"],
                         "U_created":m["U_created"],"U_paid":m["U_paid"],
                         "U_destroyed":m["U_destroyed"],"U_balance":m["U_outstanding"],
                         "draft":m["draft_order"],"seats":m["seat_order"],
                         "objectives":m["objectives"],"orders":m["action_number_history"],
                         "mapping":m["nation_to_agent"],"replay_sha256":m["replay_sha256"],
                         **values}
                    row["economic_after_takeover_U"]=take["later_U_owner_G"] if take and take["owner"]==economic else 0
                    rows.append(row);pair[arm]=row;replays[m["replay_sha256"]]+=1
                    cases.append({"index":index,"preset":preset,"arm":arm,"seed":m["seed"],
                                  "takeover":take,"leaders":fee["leaders_by_round"],
                                  "military_detail":mil_extra,"economy_detail":eco_extra,
                                  "fee":fee,"nations":nations,
                                  "decisions":decisions,"replay_sha256":m["replay_sha256"]})
                    for e in events:log.write(json.dumps({"index":index,"preset":preset,"arm":arm,"event":e},
                                 ensure_ascii=False,sort_keys=True)+"\n")
                except Exception as exc:
                    faults.append({"index":index,"preset":preset,"arm":arm,"error":repr(exc)})
                    break
            if len(pair)==2:
                for key in ("seed","draft","seats","objectives"):
                    if str(pair["A"][key])!=str(pair["B"][key]):
                        faults.append({"index":index,"preset":preset,"mismatch":key})
                for arm in pair:
                    for step in json.loads(pair[arm]["orders"]):
                        if step["numbers"]!={n:i+1 for i,n in enumerate(NAMES)}:
                            faults.append({"index":index,"preset":preset,"arm":arm,"action_number":step})
                pairs.append({"preset":preset,**pair})
            if (index-args.start+1)%24==0:print("progress",preset,index-args.start+1,args.count,flush=True)
    by_arm={}
    for preset in presets:
        by_arm[preset]={}
        for arm in ("A","B"):
            sub=[r for r in rows if r["preset"]==preset and r["arm"]==arm]
            by_arm[preset][arm]={"games":len(sub),"normal":sum(x["status"]=="NORMAL" for x in sub),
                    "military":sum(x["status"]=="MILITARY" for x in sub),
                    "military_specialist_wins":sum(x["military_win"] for x in sub),
                    "military_any_wins":sum(x["military_any_win"] for x in sub),
                    "economic_wins":sum(x["economic_win"] for x in sub),
                    "takeovers":sum(x["market_takeover"] for x in sub),
                    "economic_takeovers":sum(x["economic_fee_owned"] for x in sub),
                    "takeover_by_round":dict(collections.Counter(str(x["takeover_round"]) for x in sub if x["takeover_round"])),
                    "military_U_G_total":sum(x["military_U"] for x in sub),
                    "economic_U_G_total":sum(x["economic_U"] for x in sub),
                    "economic_owned_fee_G_total":sum(x["economic_after_takeover_U"] for x in sub),
                    "military_fee_denied_G":sum(x["military_denied"] for x in sub)}
    comparisons={preset:{key:paired([p for p in pairs if p["preset"]==preset],key) for key in METRICS} for preset in presets}
    strata={}
    for preset in presets:
        selected=[p for p in pairs if p["preset"]==preset]
        strata[preset]={}
        for role in ("military","economic"):
            groups=collections.defaultdict(list)
            for p in selected:
                groups[p["A"][role]].append(p)
            strata[preset][role+"_nation"]={
                nation:{"pairs":len(group),
                        "market_takeovers_B":sum(z["B"]["market_takeover"] for z in group),
                        "military_U":paired(group,"military_U"),
                        "military_M":paired(group,"military_M"),
                        "military_win":paired(group,"military_win"),
                        "economic_VP":paired(group,"economic_VP"),
                        "economic_win":paired(group,"economic_win")}
                for nation,group in sorted(groups.items())}
        templates=collections.defaultdict(list)
        for p in selected:
            templates[str(((p["A"]["index"]-args.start)//4)%len(TEMPLATES))].append(p)
        strata[preset]["opponent_template"]={
            name:{"pairs":len(group),
                  "market_takeovers_B":sum(z["B"]["market_takeover"] for z in group),
                  "military_U":paired(group,"military_U"),
                  "military_M":paired(group,"military_M"),
                  "economic_VP":paired(group,"economic_VP")}
            for name,group in sorted(templates.items())}
    stats={"base_main":BASE,"start":args.start,"end":args.start+args.count-1,
           "seed_formula":"1400000+7919*index","presets":presets,"games":len(rows),
           "pairs":len(pairs),"by_arm":by_arm,"paired_ITT":comparisons,"stratified_ITT":strata,
           "takeovers_total":sum(x["market_takeover"] for x in rows),
           "new_oracle_errors":faults,"source_sha256":sources,
           "caution":"Policy-permission ITT. Ownership-fee transfer is event-grounded; the wins of selected acquired games are NOT takeover causal estimates. Gold and VP distinct. Normal CI exploratory and not robust with low event counts."}
    (out/"S14_7_METRICS.json").write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding="utf8")
    (out/"S14_7_CASES.json").write_text(json.dumps(cases,ensure_ascii=False,indent=2),encoding="utf8")
    if rows:
        fields=list(rows[0])
        with (out/"S14_7_MATCHES.csv").open("w",newline="",encoding="utf8") as fp:
            w=csv.DictWriter(fp,fieldnames=fields);w.writeheader()
            for row in rows:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in row.items()})
    print(json.dumps({"games":len(rows),"pairs":len(pairs),"by_arm":by_arm,
                     "oracle_faults":faults[:8]},ensure_ascii=False),flush=True)
    if faults or len(pairs)!=len(presets)*args.count:raise SystemExit(1)
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--start",type=int,default=19000)
    ap.add_argument("--count",type=int,default=96)
    ap.add_argument("--preset",choices=("candidate","counter","both"),default="both")
    ap.add_argument("--out",required=True)
    run(ap.parse_args())
