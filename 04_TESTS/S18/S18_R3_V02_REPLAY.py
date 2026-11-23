#!/usr/bin/env python3
"""R3-v0.2 same-input complete event and AI decision log reproducibility."""
import tempfile,pathlib,json
from S18_R3_V02_COMPETITION import game
checks=[]
with tempfile.TemporaryDirectory(prefix="s18-r3v02-replay-") as tmp:
    out=pathlib.Path(tmp)
    for seed,rotation,version in [(18207,0,"r2"),(18208,1,"r3v02")]:
        a=game(seed,rotation,version,"standard",out)
        b=game(seed,rotation,version,"standard",out)
        assert a==b and a["event_sha256"]==b["event_sha256"]
        checks.append(dict(seed=seed,rotation=rotation,version=version,
                           sha=a["event_sha256"],status="PASS"))
print(json.dumps(dict(status="PASS",verified=len(checks),cases=checks)))
