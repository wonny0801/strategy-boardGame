#!/usr/bin/env python3
"""S18 replay verification: exact same input must yield the same complete event hash.
Replays are NOT additional independent matches or win-rate samples.
"""
import json,pathlib,tempfile
from S18_COMPETITION import game
cases=[(18001,0,"baseline","adaptive"),
       (18001,1,"candidate","adaptive"),
       (18002,2,"candidate","stop4"),
       (18002,3,"baseline","stop4")]
out=[]
with tempfile.TemporaryDirectory(prefix="s18-replay-") as tmp:
    dest=pathlib.Path(tmp)
    for seed,rotation,version,scenario in cases:
        first=game(seed,rotation,version,scenario,dest)
        second=game(seed,rotation,version,scenario,dest)
        assert first==second,("full result mismatch",seed,rotation,version,scenario)
        assert first["event_sha256"]==second["event_sha256"]
        out.append(dict(seed=seed,rotation=rotation,version=version,scenario=scenario,
                        status="PASS",events=first["events"],event_sha256=first["event_sha256"]))
print(json.dumps(dict(replays=len(out),status="PASS",results=out),ensure_ascii=False))
