#!/usr/bin/env python3
"""S18-R2 same-input reproducibility, two candidate policies, no extra win samples."""
import tempfile,pathlib,json
from S18_R2_COMPETITION import game
checks=[]
with tempfile.TemporaryDirectory(prefix="s18-r2-replay-") as tmp:
    output=pathlib.Path(tmp)
    for seed,rotation,policy,scenario in [(18101,0,"r2","adaptive"),
                                         (18102,2,"candidate","adaptive"),
                                         (18103,1,"r2","stop4")]:
        a=game(seed,rotation,policy,scenario,output)
        b=game(seed,rotation,policy,scenario,output)
        assert a==b and a["event_sha256"]==b["event_sha256"]
        checks.append(dict(seed=seed,rotation=rotation,policy=policy,scenario=scenario,
                           event_sha256=a["event_sha256"],status="PASS"))
print(json.dumps(dict(status="PASS",verified=len(checks),cases=checks)))
