#!/usr/bin/env python3
"""Event-grounded early market takeover feasibility audit.

Not an exhaustive state-space search; absence of a successful path is never
declared mathematically impossible. Inputs are real S14.6 event replays.
"""
import argparse, collections, gzip, json, pathlib
MARKET="ECON-MARKET-TAKEOVER"
def run(input_file,out_file):
    groups=collections.defaultdict(list)
    with gzip.open(input_file,"rt",encoding="utf8") as src:
        for line in src:
            item=json.loads(line)
            groups[(item["index"],item["arm"])].append(item["event"])
    records=[];counts=collections.Counter()
    for (idx,arm),events in groups.items():
        markets=[e for e in events if e["action"]=="APPROVE_ECON-MARKET-TAKEOVER"]
        if markets:assert len(markets)==1
        best=[]
        for r in (1,2,3):
            per=[]
            for e in events:
                if e["round"]!=r:continue
                for n,p in e["pre_state"]["players"].items():
                    occupied=e["pre_state"]["occupied"]
                    eligible=occupied.get(MARKET)==n
                    per.append({"nation":n,"B":p["B"],"G":p["G"],
                                "workers":p["workers"]+p.get("temp",0),
                                "reserved":eligible,"step":e["step"],
                                "B_deficit":max(0,60-p["B"]),
                                "G_deficit":max(0,120-p["G"])})
            # Best observed resource state; not simultaneous free workers proof.
            feasible=[x for x in per if x["B"]>=60 and x["G"]>=120]
            reservation=[x for x in per if x["reserved"]]
            best.append({"round":r,"observations":len(per),
                         "B_max":max((x["B"] for x in per),default=None),
                         "G_max":max((x["G"] for x in per),default=None),
                         "simultaneous_B60_G120":len(feasible),
                         "reservation_observations":len(reservation),
                         "best_shortfall":min((x["B_deficit"]+x["G_deficit"] for x in per),default=None)})
        early=[e for e in markets if e["round"]<=3]
        for e in early:
            n=e["player"];p=e["pre_state"]["players"][n];q=e["post_state"]["players"][n]
            assert p["B"]>=60 and p["G"]>=120 and q["G"]==p["G"]-120
            assert q["VP"]==p["VP"]+20
        if early:counts["early"]+=1
        elif markets:counts["late"]+=1
        else:counts["none"]+=1
        records.append({"index":idx,"arm":arm,"takeover":({"round":markets[0]["round"],
            "step":markets[0]["step"],"nation":markets[0]["player"]} if markets else None),
            "by_round":best,"verdict":"OBSERVED" if early else "NOT OBSERVED",
            "impossibility_proven":False})
    result={"games":len(records),"counts":dict(counts),"records":records,
            "limitation":"Observed action event frontier ONLY; unvisited legal paths, technology, contention, and worker alternations not exhausted. No impossibility proof."}
    pathlib.Path(out_file).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")
    print(json.dumps({"games":len(records),"counts":dict(counts)},ensure_ascii=False))
    return result
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--events",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args();run(a.events,a.out)
