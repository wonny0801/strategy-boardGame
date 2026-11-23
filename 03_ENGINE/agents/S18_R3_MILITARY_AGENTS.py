#!/usr/bin/env python3
"""S18-R3 military-only horizon policy, S17 interface only. No engine mutation.
R2 comparator uses S18R2Agent unchanged. All numeric scoring coefficients here are
AI preference weights and never gameplay costs, resources or victory conditions.
"""
from S18_R2_COMPETITIVE_AGENTS import S18R2Agent
from S18_COMPETITIVE_AGENTS import upkeep
from S14_AGENTS import Agent
from S13B_COMPLETE_RULE_ENGINE import GENERAL
VERSION_R3="S18-R3-military-horizon-v0.1"

def forecast(obs):
    n=obs["actor"]; p=obs["players"][n]; r=obs["round"]
    rivals=sum(q["M"] for k,q in obs["players"].items() if k!=n)
    # Estimate one successful B action per remaining round for possible rival response.
    projected=max(125,rivals+1+max(0,6-r)*10)
    # Caution threshold on next round depends on P after anticipated -6 for a B placement
    next_P=max(0,p["P"]-10-6)
    next_rate=0 if next_P<=15 else 50 if next_P<=30 else 100
    income=p["Q"]*next_rate//100
    future_upkeep=upkeep(p["B"]+10)
    cur_upkeep=upkeep(p["B"])
    return dict(target=projected,minimum=max(125,rivals+1),
                deficit=max(0,projected-p["M"]),opponent_M=rivals,
                predicted_next_P=next_P,predicted_next_rate=next_rate,
                next_income_G=income,current_upkeep_O=cur_upkeep,
                projected_upkeep_O=future_upkeep,
                income_at_risk_G=max(0,p["Q"]-income),
                affordable_B=int(p["G"]>=55),affordable_S=int(p["G"]>=90),
                oil_coverage=p["O"]-cur_upkeep,
                can_reserve_special=r>=4 and "MIL-VICTORY" in obs["legal_actions"])

class S18R3Agent(S18R2Agent):
    def select(self,obs):
        if self.policy!="military":return super().select(obs)
        p=obs["players"][obs["actor"]]; r=obs["round"]
        f=forecast(obs); G=p["G"];O=p["O"];P=p["P"];B=p["B"];M=p["M"]
        legal=obs["legal_actions"];scores={}
        for a in legal:
            s=Agent.score(self,obs,a)
            # Explicit lookahead: 1 action to gain 2 temporary workers (net +1).
            if a.startswith("REINFORCE-"):
                s+=940 if r<=5 else 430
                if a=="REINFORCE-A" and O<f["projected_upkeep_O"]+1:s+=100
            elif a=="POL-U":
                if r<=5:
                    s+=1150 if f["predicted_next_rate"]==0 else 940 if f["predicted_next_rate"]==50 else 180
                elif P<=30:s+=220
            elif a=="POL-F":
                if r<=5:s+=610 if f["predicted_next_rate"]==0 else 260 if f["predicted_next_rate"]==50 else 15
                elif P<=15:s+=45
            elif a=="ECON-H-CASH":
                if p["rate"]>0:
                    s+=790 if G<85 else 660 if G<170 else 330 if G<265 and f["deficit"]>0 else 5
            elif a=="ECON-U-CASH":
                if p["rate"]>0:
                    s+=690 if G<55 else 560 if G<105 else 290 if G<175 else 5
            elif a=="ECON-F":
                if p["rate"]>0:s+=150 if G<50 else 85 if G<95 else 3
            elif a=="NU-01":
                s+=610 if G<120 else 200 if G<195 else 0
            elif a=="NU-05":
                s+=770 if O<f["projected_upkeep_O"]+5 else 70
            elif a=="NU-06":
                s+=850 if f["deficit"]>0 else 0
            elif a=="MIL-U-O":
                # 4 free O, but one worker is not always optimal. Avoid overstock.
                missing=f["current_upkeep_O"]+2-O
                s+=940 if missing>3 else 700 if missing>0 else 280 if O<f["projected_upkeep_O"]+2 else -120
            elif a=="MIL-M-B1" or a=="MIL-M-B2":
                cost,_,gain,pdelta=GENERAL[a]
                next_O=upkeep(B+gain)
                oil_risk=max(0,next_O-O)
                p_risk=0 if P>=42 else 80 if P>=28 else 210
                s+=(900 if B<65 else 690 if B<85 else 440) if f["deficit"]>0 else 0
                s-=oil_risk*26+p_risk
                if G<cost+30:s-=210
                if r>=5 and f["deficit"]>0:s+=135
            elif a=="MIL-H-S":
                s+=950 if G>=125 and f["deficit"]>0 else 560 if G>=90 and f["deficit"]>0 else 0
                if G<110:s-=175
                if r>=5 and f["deficit"]>0:s+=140
            elif a=="MIL-F":
                s+=260 if f["deficit"]>0 else 0
                if G<45 or r==6:s+=120
            elif a=="MIL-VICTORY":
                if M>=125 and M>f["opponent_M"] and O>=f["current_upkeep_O"]:
                    s+=10000
                elif M>=115 and M+12>=f["minimum"] and O>=f["current_upkeep_O"] and r>=4:
                    s+=1050  # Reserve only for plausible own-turn completion.
                else:
                    s-=10000
            elif a=="ECON-MARKET-TAKEOVER":
                s-=10000 # military earns unowned U without purchasing market
            elif a in ("TECH-H","TECH-M1","TECH-M2","TECH-U"):
                s-=130
            if f["deficit"]==0 and a in ("MIL-M-B1","MIL-M-B2","MIL-H-S"):
                s-=200
            scores[a]=round(s,4)
        self.last_scores=dict(scores)
        pick=max(legal,key=lambda a:scores[a])
        return pick,scores[pick],sorted(scores.items(),key=lambda z:(-z[1],legal.index(z[0])))[:5]

    def oil_request(self,obs):
        if self.policy!="military":return super().oil_request(obs)
        p=obs["players"][obs["actor"]];price=max(8,20-p["D"]-(2 if obs["actor"]=="N01" else 0))
        f=forecast(obs); O=p["O"];G=p["G"]
        # Purchase at legal action_before only when upkeep deficit cannot be covered
        # by a currently available free oil slot. Preserve one military investment.
        missing=max(0,f["current_upkeep_O"]+1-O)
        can_oil="MIL-U-O" in obs["legal_actions"]
        if can_oil and missing<=4:return 0
        reserve=55 if f["deficit"]>0 and p["B"]<80 else 90 if f["deficit"]>0 else 0
        return min(3,missing,max(0,(G-reserve)//price))

    def planning_snapshot(self,obs):
        return forecast(obs) if self.policy=="military" else {}

class S18R3CounterAgent(S18R2Agent):
    """Separately labeled D3 opposition; legal unforced rival optimization."""
    def select(self,obs):
        a,score,top=super().select(obs)
        if self.policy not in ("economy","politics","research"):return a,score,top
        n=obs["actor"];p=obs["players"][n];legal=obs["legal_actions"]
        threat=max((q["M"] for k,q in obs["players"].items() if k!=n),default=0)
        if threat<65:return a,score,top
        # A rival may rationally deny the one premium S slot or 4-O slot when
        # military leader is close to 125; no coercion: only a soft utility bump.
        weights={a:float(v) for a,v in top}
        if "MIL-H-S" in legal and p["G"]>=125 and threat>=95 and self.policy=="economy":
            weights["MIL-H-S"]=max(weights.get("MIL-H-S",-1e4),score+30)
        if "MIL-U-O" in legal and p["O"]<3 and threat>=80:
            weights["MIL-U-O"]=max(weights.get("MIL-U-O",-1e4),score+18)
        # High-cost market takeover is never scripted; even where it is legal,
        # enforce the historic economic R2 valuation only, no forced owner.
        best=max(weights,key=lambda k:weights[k])
        if best!=a:return best,weights[best],sorted(weights.items(),key=lambda v:-v[1])[:5]
        return a,score,top
