#!/usr/bin/env python3
"""S18-R3 same policy/seed/seat entire game and original event SHA reproduction."""
import tempfile,pathlib,json
from S18_R3_COMPETITION import game
checks=[]
with tempfile.TemporaryDirectory(prefix="s18-r3-replay-") as tmp:
    output=pathlib.Path(tmp)
    for seed,rot,version,mode in [(18201,0,"r3","standard"),
                                  (18202,1,"r2","standard"),
                                  (18205,3,"r3","contested")]:
        a=game(seed,rot,version,mode,output)
        b=game(seed,rot,version,mode,output)
        assert a==b and a["event_sha256"]==b["event_sha256"]
        checks.append(dict(seed=seed,rotation=rot,version=version,mode=mode,
                          event_sha256=a["event_sha256"],status="PASS"))
print(json.dumps(dict(status="PASS",tests=len(checks),cases=checks)))
