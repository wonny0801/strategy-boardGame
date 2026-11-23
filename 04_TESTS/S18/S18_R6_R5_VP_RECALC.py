#!/usr/bin/env python3
"""S18-R6: independently recompute ALL SEVEN R5 actual normal-VP winners.

Replays archived, frozen R5 agent/runner identical inputs and compares SHA of
every serialized original S17 event to R5 Actions artifact 14790748054.
Separates U (gold) from any VP source. No game state injection.
"""
import collections,gzip,hashlib,json,pathlib,tempfile
from S18_R5_COMPETITION import game
from S17_S16_INTEGRATED_ENGINE import INDUSTRY
EXPECTED={
(18502,2,"N01"):("c88b1d64d18bef398d494944ec72b21a998245381df7465b572a9523779527fe",101),
(18503,2,"N01"):("eedfa7a9fb2537c1456f927d1227eb5d850602f003781fd52669fb4225b9e9ba",101),
(18501,1,"N02"):("8953e04e6627867e3d87eb5e4e8f15fb14a19a61520dba3a2102b5ed906ea561",127),
(18502,1,"N02"):("8f772da65768d916e04f3a522386eb99079122f7ea41493d4e537cf030a1628d",125),
(18503,1,"N02"):("7d6726cf5c3ee1cdab5d9c3a3ad8614756361b4c5c928a7815ecac11286190f3",129),
(18504,1,"N02"):("282f0e35a589fa187be7331c5ac324944f414d3c1da0a1412078a3ba7f2b5e59",145),
(18504,3,"N04"):("971ea17e8eeb5c228c6aa82917e54d2168d32a9074973aac347fb6a26aa9ffaf",97),
}
report=[]
with tempfile.TemporaryDirectory(prefix="s18-r6-r5-vp-") as tmp:
    out=pathlib.Path(tmp)
    for (seed,rot,n),(sha,expected_vp) in EXPECTED.items():
        row=game(seed,rot,"normal_vp","standard",out)
        assert row["military_nation"]==n and row["winner"]==n
        assert row["end"]=="NORMAL" and row["vp"][n]==expected_vp
        original=gzip.decompress((out/(row["id"]+".jsonl.gz")).read_bytes())
        assert row["event_sha256"]==sha==hashlib.sha256(original).hexdigest()
        events=[json.loads(line) for line in original.splitlines()]
        initial=events[0]["pre_state"]["players"][n]["VP"]
        added=collections.Counter()
        Gold_U=0
        round_ledger=[]
        for e in events:
            assert e["legality"] is True
            q=e["pre_state"]["players"][n];p=e["post_state"]["players"][n]
            if q["VP"]!=p["VP"]:added[e["action"]]+=p["VP"]-q["VP"]
            for atom in e["atoms"]:
                if not isinstance(atom,list) or not atom:continue
                if atom[0]=="U_PAID" and atom[1]==n:
                    assert p["G"]>=q["G"]+atom[2] or e["action"]=="ROUND_END"
                    Gold_U+=atom[2]
                if e["action"]=="INDUSTRY_DEVELOP" and e["player"]==n and atom[0]=="VP":
                    assert atom[1] in [x[3] for x in INDUSTRY]
                    assert p["VP"]-q["VP"]==atom[1]
                if e["action"]=="INDUSTRY_DEVELOP" and e["player"]==n and atom[0]=="LEVEL":
                    assert row["industry_levels"][n]>=atom[1]
            assert e["post_state"]["U_created"]==e["post_state"]["U_paid"]+e["post_state"]["U_destroyed"]+e["post_state"]["U"]
            if e["action"]=="ROUND_END":
                round_ledger.append(dict(round=e["round"],B_pre=q["B"],B_post=p["B"],
                    O_pre=q["O"],O_post=p["O"],G_pre=q["G"],G_post=p["G"],
                    P_pre=q["P"],P_post=p["P"],rate_post=p["rate"]))
        assert initial+sum(added.values())==expected_vp
        assert dict(added)==row["vp_sources"][n]
        assert added["INDUSTRY_DEVELOP"]==79
        assert added.get("FINAL_6R",0)==sum(row["military_final_breakdown"].values())
        assert added.get("TX",0)==0 # TX allocated within FINAL_6R when present
        f=row["military_final_breakdown"]
        assert set(f)=={"POL_FINAL","NF","NO","TX"}
        assert f["TX"]==0
        # U earns G, not VP. Never impute an indirect VP from U without proof.
        report.append(dict(id=row["id"],nation=n,seed=seed,rotation=rot,
          event_sha256=sha,initial_VP=initial,industry_VP=added["INDUSTRY_DEVELOP"],
          national_ultimate_VP=added.get("NU-04",0)+added.get("NU-08",0),
          political_final_VP=f["POL_FINAL"],national_fixed_VP=f["NF"],
          chosen_objective_VP=f["NO"],TX_VP=f["TX"],
          other_event_VP=sum(v for k,v in added.items() if k not in ("INDUSTRY_DEVELOP","FINAL_6R","NU-04","NU-08")),
          total_VP=expected_vp,U_paid_as_G=Gold_U,industry_level=row["industry_levels"][n],
          final_M=row["M"][n],military_ULT=list(row["military_actions_NU"]),round_ledger=round_ledger))
print("S18_R6_R5_VP_RECALC "+json.dumps(dict(status="PASS",recomputed=7,winners=report),ensure_ascii=False))
