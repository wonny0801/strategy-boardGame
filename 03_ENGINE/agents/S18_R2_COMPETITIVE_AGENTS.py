#!/usr/bin/env python3
"""S18-R2 policy candidate. Only legal action/vote/purchase/industry API calls.
Thresholds below are strategy preferences, NOT rule modifications.
"""
from S18_COMPETITIVE_AGENTS import S18Agent,upkeep
from S14_AGENTS import Agent
from S17_R2_CANONICAL_ORACLE import S16_INDUSTRY_APPROVED as STAGES

VERSION_R2="S18-R2-policy-v0.3"
class S18R2Agent(S18Agent):
    def select(self,obs):
        if self.policy not in ("economy","military"):
            return super().select(obs)
        p=obs["players"][obs["actor"]]; r=obs["round"]; legal=obs["legal_actions"]; level=obs.get("industry_level",0)
        occupied=obs["occupied"]; scores={}
        rivals=sum(v["M"] for n,v in obs["players"].items() if n!=obs["actor"])
        # Agent.score already incorporates one-step and opportunity cost; strategic_bonus is added ONCE.
        for a in legal:
            val=Agent.score(self,obs,a)
            if self.policy=="economy":
                wants_stage=level<5 and not (level>=4 and self.scenario=="stop4")
                stage_G=STAGES[min(level,4)][0] if wants_stage else 0
                stage_O=STAGES[min(level,4)][1] if wants_stage else 0
                need_cushion=stage_G+50+(stage_O*max(8,20-p["D"]-(2 if obs["actor"]=="N01" else 0)))
                # Keep support above income suppression. R1 overspent on Q, then rate=0.
                if a=="POL-U":
                    val+=430 if p["P"]<=32 else 320 if p["P"]<=46 else 125 if p["P"]<=58 else -45
                if a=="POL-F" and p["P"]<=34:val+=170
                if a in ("ECON-H-CASH","ECON-U-CASH"):
                    val+=230 if p["G"]<need_cushion and p["rate"]>0 else 110 if p["G"]<need_cushion+80 and p["rate"]>0 else 0
                if a=="ECON-F" and p["rate"]>0 and p["G"]<need_cushion:val+=50
                if a=="ECON-H-PROD":
                    # Two-round payback matters; avoid buying unlimited Q at P=0.
                    val+=190 if r==1 and p["Q"]<100 and p["P"]>=40 else 100 if r==2 and p["Q"]<105 and p["P"]>=40 else -280
                if a=="ECON-M-PROD":
                    val+=95 if r<=2 and p["Q"]<90 and p["P"]>=40 else -130
                if a.startswith("REINFORCE-"):
                    val+=200 if r<=5 else 70
                if a=="REINFORCE-A" and wants_stage and p["O"]<stage_O+upkeep(p["B"]):val+=55
                if a=="MIL-U-O" and wants_stage and p["O"]<stage_O+upkeep(p["B"]):val+=145
                if a in ("POL-M-FIX","POL-M-SCALE") and wants_stage and p["P"]<=40 and p["G"]<need_cushion:val+=8
                if a=="ECON-MARKET-TAKEOVER":
                    val+=90 if not wants_stage and p["B"]>=60 and p["G"]>=160 and obs["market_owner"] is None else -500
                if a.startswith("TECH-") and r>=5 and not wants_stage:val+=65
                if a=="POL-SPECIAL":val-=220
            else:
                # R1 bug: double-counted S14 planning by invoking strategic_bonus twice.
                val+=Agent.strategic_bonus(self,obs,a)
                b=p["B"]; oil_req=upkeep(b); gap=max(0,max(125,rivals+1)-p["M"])
                if a.startswith("REINFORCE-"):val+=260 if r<=5 else 100
                if a=="POL-U" and p["P"]<=54 and r<=5:val+=900\n                if a=="POL-U" and p["P"]<=30:val+=250\n                if a=="POL-F" and p["P"]<=34:val+=500
                if a=="MIL-U-O" and p["O"]<oil_req+5:val+=210
                if a=="MIL-H-S" and p["G"]>=100 and gap>0:val+=320
                if a in ("MIL-M-B1","MIL-M-B2") and gap>0 and p["G"]>=85 and p["O"]>=oil_req:\n                    val+=830 if b<70 else 330\n                if a=="NU-06" and gap>0:val+=420\n                if a=="NU-05" and p["O"]<oil_req+6:val+=180
                if a=="MIL-VICTORY":
                    if r>=4 and p["M"]>rivals and p["M"]>=125 and p["O"]>=oil_req:val+=350
                    else:val-=400
                if a=="ECON-MARKET-TAKEOVER":val-=1500
                if a in ("ECON-H-CASH","ECON-U-CASH") and p["rate"]==0:val-=500
            scores[a]=val
        chosen=max(legal,key=lambda a:scores[a])
        return chosen,round(scores[chosen],3),sorted(scores.items(),key=lambda item:-item[1])[:5]

    def oil_request(self,obs):
        p=obs["players"][obs["actor"]]; price=max(8,20-p["D"]-(2 if obs["actor"]=="N01" else 0))
        if self.policy=="economy":
            # Action-phase oil purchase is optional: reserve stage gold first, but
            # explicitly recognize industry-phase legal oil purchase at unchanged price.
            # Do not create the R1 deadlock where stage price is reserved forever.
            level=obs.get("industry_level",0)
            if level>=5 or (level==4 and self.scenario=="stop4"):return 0
            stage_G,stage_O,_,_=STAGES[level]
            gap=max(0,stage_O+upkeep(p["B"])-p["O"])
            budget=max(0,p["G"]-stage_G)
            return min(gap,budget//price,4)
        if self.policy=="military":
            need=max(0,upkeep(p["B"])+4-p["O"])
            reserve=90 if p["M"]<125 else 15
            return min(need,max(0,p["G"]-reserve)//price,4)
        return super().oil_request(obs)

    def develop(self,game,n):
        if self.policy=="economy":
            level=game.industry_levels[n]
            if level>=5 or (level==4 and self.scenario=="stop4"):return False
            g,o,i,vp=STAGES[level];p=game.p(n)
            g=max(0,g-(20 if game.agenda_01 else 0))
            gold=g+50*max(0,i-game.influence[n])
            oilshort=max(0,o-p.O)
            price=max(8,20-p.D-(2 if n=="N01" else 0))
            if p.G<gold+oilshort*price:return False
            if oilshort and not game.industry_purchase(n,oilshort):return False
            return game.industry_develop(n)
        return super().develop(game,n)
