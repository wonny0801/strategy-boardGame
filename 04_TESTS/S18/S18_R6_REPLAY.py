#!/usr/bin/env python3
"""Full original event/replay SHA for distinct new seeded country-policy routes."""
import pathlib,tempfile,json
from S18_R6_COMPETITION import game
cases=[(18601,0,"r4","standard"),(18602,1,"s_route","standard"),
       (18603,2,"b_route","standard"),(18605,3,"s_route","original_d3")]
report=[]
with tempfile.TemporaryDirectory(prefix="s18-r6-sha-replay-") as t:
    d=pathlib.Path(t)
    for seed,rot,policy,mode in cases:
        a=game(seed,rot,policy,mode,d)
        b=game(seed,rot,policy,mode,d)
        assert a==b and a["event_sha256"]==b["event_sha256"]
        report.append(dict(seed=seed,rotation=rot,policy=policy,mode=mode,event_sha256=a["event_sha256"],status="PASS"))
print("S18_R6_REPLAY "+json.dumps(dict(status="PASS",n=len(report),replays=report)))
