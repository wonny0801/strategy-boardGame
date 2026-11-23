#!/usr/bin/env python3
"""Independent source-derived optimistic military investment lower bound.

Enumerates actual S13 actions without injecting them into any game. This
optimistic bound ignores opponent occupancy, round-specific income, P penalty,
per-round upkeep, victory slot and timing, and thus NEVER proves feasibility.
"""
import itertools,json
from S13B_COMPLETE_RULE_ENGINE import GENERAL,START,NAMES
from S18_COMPETITIVE_AGENTS import upkeep
assert GENERAL["MIL-M-B1"]==(55,"B",10,-6)
assert GENERAL["MIL-M-B2"]==(45,"B",8,-6)
assert GENERAL["MIL-H-S"]==(90,"S",9,0)
assert START[2][2]==15 and START[2][3]==5
base=[]
for i,n in enumerate(NAMES):
    B=START[i][2];S=START[i][3];conditional=6 if n=="N03" else 0
    bonuses=[(0,0)] if n!="N03" else [(0,0),(12,1)] # NU-06 once, consumes a worker
    solutions=[]
    for (Sbonus,NUworkers),x1,x2,h in itertools.product(bonuses,range(7),range(7),range(7)):
        # Each S and B premium position one per round, B1 and B2 max6 each.
        m=B+S+conditional+Sbonus+10*x1+8*x2+9*h
        needF=max(0,(125-m+2)//3)
        if needF>24:continue
        G=55*x1+45*x2+90*h
        workers=x1+x2+h+needF+NUworkers+1 # MIL-VICTORY at least one
        finalB=B+10*x1+8*x2+3*needF
        for_extra_O=upkeep(finalB)+(8 if n=="N03" else 0)
        solutions.append(dict(M=m+3*needF,actions=workers,G=G,B=finalB,
               P_loss=6*(x1+x2),upkeep_O=upkeep(finalB),
               conditional_C=conditional,NU06_used=NUworkers,
               B1=x1,B2=x2,H_S=h,MIL_F=needF,
               required_O=max(upkeep(finalB),8 if n=="N03" else 0)))
    a=min(solutions,key=lambda x:(x["actions"],x["G"],x["P_loss"]))
    g=min(solutions,key=lambda x:(x["G"],x["actions"]))
    base.append(dict(nation=n,initial=dict(B=B,S=S,C_if_oil_ge_8=conditional,M_if_oil_condition=B+S+conditional),
                     optimistic_min_actions=a,optimistic_min_gold=g))
assert len(base)==4
print("S18_R5_COST_BOUND "+json.dumps(dict(status="PASS",model="optimistic / NOT legal game path",results=base),ensure_ascii=False))
