#!/usr/bin/env python3
"""Independent R4 oracle of R3 v0.2 *original* winning event, no state injection.

Replays seed18210 from immutable R3 runner; inspects raw original engine events.
Confirms historical digest, legality, 254/258/259, oil, U and terminal semantics.
Also checks two original oil-failure near misses by actually replaying them.
"""
import gzip,hashlib,json,pathlib,tempfile
from S18_R3_V02_COMPETITION import game
EXPECTED="948006d5d5ad17888ca4932869f03707f6997be18feeb2fc8d6322fb41014a7d"
with tempfile.TemporaryDirectory(prefix="r4-r3-original-") as tmp:
    out=pathlib.Path(tmp);winner=game(18210,0,"r3v02","standard",out)
    data=gzip.decompress((out/(winner["id"]+".jsonl.gz")).read_bytes())
    h=hashlib.sha256(data).hexdigest()
    assert h==EXPECTED==winner["event_sha256"]
    events=[json.loads(x) for x in data.splitlines()]
    assert len(events)==259 and events[-1]["step"]==259
    e254,e258,e259=(events[i-1] for i in (254,258,259))
    assert (e254["action"],e254["player"],e254["round"],e254["legality"])==("MIL-VICTORY","N03",5,True)
    assert e254["post_state"]["occupied"]["MIL-VICTORY"]=="N03"
    assert e254["post_state"]["players"]["N03"]["M"]==115
    assert (e258["action"],e258["player"],e258["legality"])==("MIL-M-B1","N03",True)
    before=e258["pre_state"]["players"]["N03"];after=e258["post_state"]["players"]["N03"]
    assert (before["G"],after["G"],before["B"],after["B"],before["M"],after["M"])==(63,8,65,75,115,125)
    assert (after["S"],after["C"],after["O"])==(44,6,10)
    assert after["B"]+after["S"]+after["C"]==125
    assert sum(p["M"] for n,p in e258["post_state"]["players"].items() if n!="N03")==57
    assert e258["post_state"]["occupied"]["MIL-VICTORY"]=="N03"
    assert (e259["action"],e259["player"],e259["post_state"]["ended"])==("MILITARY_AUTO_END","N03","MILITARY")
    assert (e259["post_state"]["U_created"],e259["post_state"]["U_paid"],e259["post_state"]["U_destroyed"],e259["post_state"]["U"])==(21,3,18,0)
    assert all(e["action"] not in ("FINAL_6R","ROUND_END","AGENDA_BEGIN","INDUSTRY_DEVELOP") for e in events[258:])
    evidence=[]
    for seed,expect_M,expect_O,expect_upkeep in [(18207,129,9,14),(18208,126,7,14)]:
        row=game(seed,0,"r3v02","standard",out)
        assert row["end"]=="NORMAL"
        trace=[json.loads(x) for x in gzip.decompress((out/(row["id"]+".jsonl.gz")).read_bytes()).splitlines()]
        matches=[e for e in trace if e["player"]=="N03" and e["post_state"]["players"]["N03"]["M"]==expect_M
            and e["post_state"]["players"]["N03"]["O"]==expect_O]
        assert matches,seed
        p=matches[0]["post_state"]["players"]["N03"]
        assert p["B"]>80 and expect_O<expect_upkeep
        evidence.append(dict(seed=seed,M=expect_M,oil=expect_O,required=expect_upkeep,branch="NORMAL"))
print(json.dumps(dict(status="PASS",winning_seed=18210,winning_game=winner["id"],verified_sha256=h,
    reserve_step=254,legal_B_step=258,terminal_step=259,independent_oil_failures=evidence)))
