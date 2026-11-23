#!/usr/bin/env python3
"""R4 full-event, legal-counterplay replay; duplicates NOT extra competition samples."""
import tempfile,pathlib,json
from S18_R4_COMPETITION import game
cases=[(18401,0,"r4","standard"),(18405,2,"r3v02","original_d3"),(18407,1,"r4","enhanced_d3")]
records=[]
with tempfile.TemporaryDirectory(prefix="s18-r4-replay-") as tmp:
    out=pathlib.Path(tmp)
    for seed,rotation,policy,mode in cases:
        a=game(seed,rotation,policy,mode,out)
        b=game(seed,rotation,policy,mode,out)
        assert a==b and a["event_sha256"]==b["event_sha256"]
        records.append(dict(seed=seed,rotation=rotation,policy=policy,mode=mode,event_sha256=a["event_sha256"],status="PASS"))
print(json.dumps(dict(status="PASS",verified=len(records),cases=records)))
