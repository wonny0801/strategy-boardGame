#!/usr/bin/env python3
"""R5 replay: same S17 events, legal actions, national goals and entire summary."""
import tempfile,pathlib,json
from S18_R5_COMPETITION import game
cases=[(18501,0,"r4","standard"),(18502,1,"normal_vp","standard"),(18503,2,"hybrid","standard"),(18505,3,"hybrid","original_d3")]
checks=[]
with tempfile.TemporaryDirectory(prefix="s18r5replay-") as tmp:
    out=pathlib.Path(tmp)
    for seed,rot,policy,mode in cases:
        a=game(seed,rot,policy,mode,out);b=game(seed,rot,policy,mode,out)
        assert a==b and a["event_sha256"]==b["event_sha256"]
        checks.append(dict(seed=seed,rotation=rot,policy=policy,mode=mode,sha=a["event_sha256"],status="PASS"))
print(json.dumps(dict(status="PASS",checks=len(checks),cases=checks)))
