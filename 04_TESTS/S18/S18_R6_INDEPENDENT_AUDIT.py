#!/usr/bin/env python3
"""R6 independent post-run audit: do not trust aggregate winner/milestone labels.

Parse 64 original per-event gzip files, independently validate total U, own-turn
military wins, legal actions, game SHA, and per-national first bottleneck evidence.
"""
import argparse,collections,gzip,hashlib,json,pathlib
p=argparse.ArgumentParser()
p.add_argument("--directories",nargs="+",required=True)
p.add_argument("--output",required=True)
args=p.parse_args()
def sumU(s):
    assert s["U_created"]==s["U_paid"]+s["U_destroyed"]+s["U"]
rows=[];out=[]
for directory in args.directories:
    directory=pathlib.Path(directory)
    data=json.loads((directory/"results.json").read_text())
    assert json.loads((directory/"failures.json").read_text())==[]
    for row in data:
        original=gzip.decompress((directory/(row["id"]+".jsonl.gz")).read_bytes())
        sha=hashlib.sha256(original).hexdigest()
        assert sha==row["event_sha256"]
        ev=[json.loads(line) for line in original.splitlines()]
        assert len(ev)==row["events"]
        for e in ev:
            assert e.get("legality",True) is True,(row["id"],e["step"],"illegal event counted")
            sumU(e["post_state"])
        n=row["military_nation"]
        own=[e for e in ev if e["action"]=="MILITARY_AUTO_END"]
        if row["end"]=="MILITARY":
            assert len(own)==1 and own[0]==ev[-1]
            last=own[0]["pre_state"];mil=last["players"][n]
            enemy=sum(q["M"] for k,q in last["players"].items() if k!=n)
            required=(0 if mil["B"]<=20 else 2 if mil["B"]<=40 else 5 if mil["B"]<=60 else 9 if mil["B"]<=80 else 14 if mil["B"]<=100 else 20 if mil["B"]<=120 else 25)
            assert own[0]["player"]==n and last["occupied"].get("MIL-VICTORY")==n
            assert mil["M"]>=125 and mil["M"]>enemy and mil["O"]>=required
            assert len([e for e in ev if e["action"]=="FINAL_6R"])==0
        else:
            assert not own and len([e for e in ev if e["action"]=="FINAL_6R"])==1
        maxm=max(e["post_state"]["players"][n]["M"] for e in ev)
        reductions=[]
        for e in ev:
            if e["action"]=="ROUND_END":
                a=e["pre_state"]["players"][n];b=e["post_state"]["players"][n]
                if b["B"]<a["B"]:
                    reductions.append(dict(round=e["round"],B_before=a["B"],B_after=b["B"],
                           oil_before=a["O"],oil_after=b["O"],M_before=a["M"],M_after=b["M"]))
        actions=collections.Counter(a[3] for a in row["actions"] if a[1]==n)
        rival_slots=collections.Counter(e["action"] for e in ev if e["player"]!=n and e["action"] in
          ("MIL-H-S","MIL-U-O","MIL-VICTORY","ECON-H-CASH","ECON-U-CASH","ECON-MARKET-TAKEOVER","APPROVE_ECON-MARKET-TAKEOVER"))
        out.append(dict(game=row["id"],mode=row["scenario"],version=row["version"],country=n,
           seed=row["seed"],rotation=row["rotation"],end=row["end"],winner_policy=row["winner_policy"],
           max_observed_M=maxm,final_M=row["M"][n],milestone125="M125" in row["military_milestones"],
           stage80="M80" in row["military_milestones"],stage100="M100" in row["military_milestones"],
           oil_failure_after_round=reductions,actions=dict(actions),rival_slots=dict(rival_slots),
           market_owner=row["market_owner"],U=row["U"],event_sha256=sha))
        # Distinguish the original DEC109 U->G flows from final scoring VP.
        u_paid=[]
        for event in ev:
            for atom in event.get("atoms",[]):
                if isinstance(atom,(list,tuple)) and atom and str(atom[0]).startswith("U_PAID"):
                    u_paid.append(dict(step=event["step"],round=event["round"],atom=atom))
        out[-1]["U_payment_events"]=u_paid
        out[-1]["VP_breakdown"]=row.get("military_final_breakdown",{})
        out[-1]["VP_event_sources"]=row["vp_sources"][n]
        out[-1]["industry_level"]=row["industry_levels"][n]
        out[-1]["national_ultimate_uses"]=row.get("military_actions_NU",[])
        out[-1]["gold_oil_rate_bottlenecks"]={
            "G_lt_55":sum(1 for d in row["military_decisions"] if d["G"]<55),
            "G_lt_90":sum(1 for d in row["military_decisions"] if d["G"]<90),
            "P_le_30":sum(1 for d in row["military_decisions"] if d["P"]<=30),
            "rate_half_or_zero":sum(1 for d in row["military_decisions"] if d["rate"]<100),
            "oil_below_current_upkeep":sum(1 for d in row["military_decisions"] if d["O"] < (0 if d["B"]<=20 else 2 if d["B"]<=40 else 5 if d["B"]<=60 else 9 if d["B"]<=80 else 14 if d["B"]<=100 else 20 if d["B"]<=120 else 25)),
            "MIL_H_S_rival_occupied":sum(1 for d in row["military_decisions"] if "MIL-H-S" in d["occupied"] and d["occupied"]["MIL-H-S"]!=n),
        }
        out[-1]["military_rounds"]=row["military_rounds"]
        out[-1]["military_decisions"]=row["military_decisions"]
        rows.append(row)
assert len(rows)==64 and len({(x["seed"],x["rotation"],x["version"],x["scenario"]) for x in rows})==64
report=dict(status="PASS",actual=len(rows),unique_seeds=len({x["seed"] for x in rows}),
            normal=sum(x["end"]=="NORMAL" for x in rows),
            military=sum(x["end"]=="MILITARY" for x in rows),
            military_games=[x for x in out if x["end"]=="MILITARY"],
            countries={n:{v:{mode:dict(games=len(q),military=sum(x["end"]=="MILITARY" for x in q),
                     normal_wins=sum(x["end"]=="NORMAL" and x["winner_policy"]=="military" for x in q),
                     M125=sum(x["milestone125"] for x in q),
                     max_M=max([x["max_observed_M"] for x in q] or [0]),
                     maintenance_B_reductions=sum(bool(x["oil_failure_after_round"]) for x in q))
                  for mode in ("standard","original_d3")
                  for q in [[x for x in out if x["country"]==n and x["version"]==v and x["mode"]==mode]]}
                for v in ("r4","s_route","b_route")} for n in ("N01","N02","N03","N04")},
            normal_military_winners=[x for x in out if x["end"]=="NORMAL" and x["winner_policy"]=="military"],
            legal_threshold_misses=[x for x in out if x["milestone125"] and x["end"]!="MILITARY"],
            U_payments_by_strategy={},raw_per_game=out)
pathlib.Path(args.output).write_text(json.dumps(report,ensure_ascii=False,indent=2))
print("S18_R6_INDEPENDENT_AUDIT "+json.dumps({k:v for k,v in report.items() if k!="raw_per_game"},ensure_ascii=False))
