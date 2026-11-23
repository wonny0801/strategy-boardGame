#!/usr/bin/env python3
"""S18-R5 isolated country-specialization policies, preserving R4/R3 and engine.

Only legal S17 observation + action/industry API used. Preference scoring, NOT
gameplay balance. Normal-VP and hybrid differ from instant-win R4 comparator.
"""
from S18_R4_MILITARY_AGENTS import S18R4Agent,oil_forecast
from S18_COMPETITIVE_AGENTS import upkeep
from S17_R2_CANONICAL_ORACLE import S16_INDUSTRY_APPROVED as STAGES
VERSION_NORMAL="S18-R5-military-normal-VP-v0.1"
VERSION_HYBRID="S18-R5-military-hybrid-v0.1"

class R5NormalVPAgent(S18R4Agent):
    """Military lead M55/100 NF objectives, then legal gold/P/industry VP route."""
    def select(self,obs):
        base,_,_=super().select(obs)
        if self.policy!="military":return base,_,_
        n=obs["actor"];p=obs["players"][n];r=obs["round"]
        legal=obs["legal_actions"];f=oil_forecast(obs)
        scores=dict(self.last_scores)
        level=obs.get("industry_level",0)
        opponents=obs["players"]
        max_enemy=max(x["M"] for k,x in opponents.items() if k!=n)
        # Military lead is cash-flow advantage through U and objective NO-03,
        # NOT assumed to give direct VP for M.
        target_M=max(57,max_enemy+5,101 if n=="N03" else 0)
        if p["M"]>=target_M:
            for a in ("MIL-M-B1","MIL-M-B2","MIL-H-S","MIL-F"):
                if a in scores:scores[a]-=1550
            if "MIL-U-O" in scores and p["O"]>=upkeep(p["B"])+2:scores["MIL-U-O"]-=760
        elif p["M"]>=45:
            for a in ("MIL-M-B1","MIL-M-B2","MIL-H-S"):
                if a in scores:scores[a]-=350
        if "MIL-VICTORY" in scores:
            # Legitimate exception if genuine victory already reachable.
            if p["M"]<125:scores["MIL-VICTORY"]-=1600
        if "ECON-H-CASH" in scores and p["rate"]>0:
            scores["ECON-H-CASH"]+=350 if p["G"]<180 else 180
        if "ECON-U-CASH" in scores and p["rate"]>0:scores["ECON-U-CASH"]+=210 if p["G"]<140 else 75
        if "POL-U" in scores:scores["POL-U"]+=(510 if r>=4 and p["P"]<70 else 160 if p["P"]<70 else -100)
        if "POL-H" in scores and p["P"]<65 and p["G"]>=120:scores["POL-H"]+=230
        if "POL-F" in scores and p["P"]<75:scores["POL-F"]+=150
        if "NU-04" in scores:scores["NU-04"]+=1250
        if "NU-08" in scores:scores["NU-08"]+=900
        if "TECH-U" in scores and n=="N04" and r<=5:scores["TECH-U"]+=160
        # Industry stage VP is objectively reachable but cannot be magically
        # awarded; invest in I via legal political P10I actions if needed.
        if level<4:
            g,o,i,_=STAGES[level]
            if "POL-M-FIX" in scores and p["P"]>30 and p["G"]<g+100:
                scores["POL-M-FIX"]+=250
            if "POL-M-SCALE" in scores and p["P"]>30 and p["G"]<g+100:
                scores["POL-M-SCALE"]+=245
        self.last_scores=scores
        choice=max(legal,key=lambda a:scores[a])
        return choice,round(scores[choice],4),sorted(scores.items(),key=lambda x:-x[1])[:5]

    def oil_request(self,obs):
        if self.policy!="military":return super().oil_request(obs)
        p=obs["players"][obs["actor"]]
        # Avoid buying oil needed only for B increases this policy won't make.
        if p["M"]>=max(57,max([v["M"] for k,v in obs["players"].items() if k!=obs["actor"]])+5,101 if obs["actor"]=="N03" else 0):
            current=upkeep(p["B"]);short=max(0,current+1-p["O"])
            price=max(8,20-p["D"]-(2 if obs["actor"]=="N01" else 0))
            return min(short,max(0,(p["G"]-50)//price),4)
        return super().oil_request(obs)

    def develop(self,game,n):
        if self.policy!="military":return super().develop(game,n)
        level=game.industry_levels[n]
        if level>=4:return False
        g,o,i,vp=STAGES[level]
        p=game.p(n)
        cost=max(0,g-(20 if game.agenda_01 else 0))+50*max(0,i-game.influence[n])
        price=max(8,20-p.D-(2 if n=="N01" else 0))
        shortage=max(0,o-p.O)
        # R5 VP route: actual engine industry payment only; conservative
        # future oil reserve for maintained military lead.
        if p.G<cost+shortage*price:return False
        if shortage:
            if not game.industry_purchase(n,shortage):return False
        return game.industry_develop(n)

class R5HybridAgent(R5NormalVPAgent):
    """R4 plan while credible; switch based on observed remaining-action gap."""
    def select(self,obs):
        # Score both by separately named AI policies on the *same legal obs*.
        # No hidden future information or state modifications.
        base,_,_=S18R4Agent.select(self,obs)
        military_scores=dict(self.last_scores)
        n=obs["actor"];p=obs["players"][n];r=obs["round"]
        f=oil_forecast(obs)
        # Optimistic one efficient B+10 and S+9 per remaining future round,
        # generously assuming availability. This is heuristic, not a proof.
        remaining=max(0,6-r)
        reachable=p["M"]+remaining*19+(13 if r<=5 else 0)
        abandon=(r>=3 and reachable<max(125,f["enemy_M"]+1)) or (r>=5 and f["win_gap"]>20)
        if not abandon:
            return base,_,_
        choice,score,top=R5NormalVPAgent.select(self,obs)
        self.last_scores["__R5_HYBRID_BRANCH__"]=1.0
        return choice,score,top

    def develop(self,game,n):
        return R5NormalVPAgent.develop(self,game,n)
