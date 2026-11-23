#!/usr/bin/env python3
"""S18 isolated policy layer; NEVER changes engine rules or state directly.
All decisions use public observations, own resources, legal actions and revealed card.
Heuristic constants are AI preferences, not game parameters.
"""
from S14_AGENTS import Agent
from S13B_COMPLETE_RULE_ENGINE import TECH, THRESHOLDS
from S17_R2_CANONICAL_ORACLE import S16_INDUSTRY_APPROVED

POLICIES=("economy","politics","military","research")
VERSION="S18-policy-v0.1"

def upkeep(b):
    return 0 if b<=20 else 2 if b<=40 else 5 if b<=60 else 9 if b<=80 else 14 if b<=100 else 20 if b<=120 else 25

class S18Agent(Agent):
    def __init__(self, policy, seed, scenario="adaptive"):
        super().__init__(policy,seed)
        self.scenario=scenario

    def select(self, obs):
        legal=obs["legal_actions"]; assert legal
        me=obs["actor"]; p=obs["players"][me]; r=obs["round"]; left=7-r
        lvl=obs.get("industry_level",0); score={}
        for a in legal:
            val=super().score(obs,a)
            if self.policy=="economy":
                # Investment cash-flow: prioritize early Q and sufficient G/O/I
                gneed=S16_INDUSTRY_APPROVED[lvl][0] if lvl<5 else 0
                reserve=max(0,gneed-(20 if obs.get("agenda_01") else 0))
                if lvl<5 and (self.scenario!="stop4" or lvl<4):
                    if a=="ECON-H-PROD" and r<=3: val+=max(0,left-2)*24
                    if a in ("ECON-H-CASH","ECON-U-CASH","ECON-F") and p["G"]<reserve+45: val+=45
                    if a=="REINFORCE-A" and r<=5: val+=48
                    if a=="MIL-U-O" and p["O"]<S16_INDUSTRY_APPROVED[lvl][1]:val+=20
                    if a=="POL-U" and p["P"]<31:val+=115
                    if a=="POL-M-FIX" or a=="POL-M-SCALE":
                        if obs.get("influence",0)<S16_INDUSTRY_APPROVED[lvl][2] and p["G"]<reserve+50:val+=25
                if lvl>=4 and self.scenario=="stop4":
                    if a.startswith("TECH-"):val+=20
                    if a=="POL-U" and p["P"]<=50:val+=40
                if a=="ECON-MARKET-TAKEOVER":
                    # Do not force market takeover; cost competes with industry.
                    val+=35 if lvl>=4 and p["G"]>=300 else -150
            elif self.policy=="politics":
                if a=="POL-U" and p["P"]<=70:val+=95
                if a=="POL-F" and p["P"]<=50:val+=32
                if a in ("POL-M-FIX","POL-M-SCALE") and p["P"]>=30:val+=18
                if a in ("ECON-H-CASH","ECON-U-CASH") and p["G"]<100:val+=35
                if a.startswith("REINFORCE-") and r<=4:val+=20
                if a=="POL-SPECIAL":val-=180  # avoid historic repeated VP route
                if a.startswith("TECH-") and obs["tx_owner"] is None and p["R"]>=220:val+=12
            elif self.policy=="military":
                val+=super().strategic_bonus(obs,a)
                enemies=sum(q["M"] for n,q in obs["players"].items() if n!=me)
                if a=="MIL-VICTORY" and p["M"]>enemies and p["M"]>=125 and p["O"]>=upkeep(p["B"]):val+=450
                if a=="ECON-MARKET-TAKEOVER":val-=900  # military-owner U strategy, no forced takeover
                if a=="POL-U" and p["P"]<=31:val+=100
            elif self.policy=="research":
                if a.startswith("TECH-") and obs["tx_owner"] is None:val+=max(0,350-p["R"])*.04
                if a in ("TECH-H","TECH-M") and p["R"]<320:val+=75
                if a=="POL-U" and p["P"]<=30:val+=100
                if a in ("ECON-H-CASH","ECON-U-CASH") and p["G"]<110:val+=70
                if a.startswith("REINFORCE-") and r<=4:val+=30
            # Gold impairment can make income actions unproductive.
            if a in ("ECON-H-CASH","ECON-U-CASH","ECON-F") and p["rate"]==0:val-=150
            if a=="POL-U" and p["P"]<20:val+=150
            score[a]=val
        best=max(legal,key=lambda a:(score[a],-legal.index(a)))
        return best,round(score[best],4),sorted(score.items(),key=lambda x:-x[1])[:5]

    def oil_request(self,obs):
        p=obs["players"][obs["actor"]]
        if self.policy=="economy" and obs.get("industry_level",0)<5:
            level=obs["industry_level"]
            goal=S16_INDUSTRY_APPROVED[level][1]+upkeep(p["B"])
            need=max(0,goal-p["O"])
            cost=max(8,20-p["D"]-(2 if obs["actor"]=="N01" else 0))
            # preserve enough gold to pursue stage, rather than unconditional purchases
            target=S16_INDUSTRY_APPROVED[level][0]
            return min(need, max(0,p["G"]-target)//cost, 4)
        return super().oil_request(obs)

    def vote_choice(self,game,n,card):
        """Public revealed card and own public portfolio; counter-votes never tamper with votes."""
        p=game.p(n); others=[game.p(k) for k in game.players if k!=n]
        # Independent preference heuristic; FOR is not forced for every card.
        if card=="AG-01":
            own=game.industry_levels[n]<5 and p.G>=25
            rival=any(game.industry_levels[q.id]<5 and q.G>=100 for q in others)
            want=own or (self.policy=="economy" and not rival)
        elif card=="AG-02":
            want=(self.policy in ("economy","military")) or p.O<upkeep(p.B)+2
        elif card=="AG-03":
            want=p.P<=70 or self.policy=="politics"
        elif card=="AG-04":
            best=max([q.R for q in others] or [0])
            want=(self.policy=="research" or (p.R>=best-35 and game.tx_owner is None))
        elif card=="AG-05":
            want=self.policy=="military" or p.B>=60
        else: # AG06: R6 reward is explicitly zero
            want=game.r<6 and (p.rate>0 or p.P>30)
        side="FOR" if want else "AGAINST"
        # Spend influence for votes only if an outcome could plausibly matter.
        influence=game.influence[n]
        base=min(influence, 2 if self.policy=="politics" else 1)
        prior=list(game.agenda_votes.values())
        fav=sum(v["count"] for v in prior if v["side"]=="FOR")
        anti=sum(v["count"] for v in prior if v["side"]=="AGAINST")
        extra=0
        # 50G opportunity cost: allow at most one swing vote, reserve cash for industrial I.
        if self.policy=="politics" and game.r<6 and p.G>=150:
            if (side=="FOR" and fav+base<=anti) or (side=="AGAINST" and anti+base<=fav):
                extra=1
        return side,base,extra

    def develop(self,game,n):
        lvl=game.industry_levels[n]
        if lvl>=5:return False
        if self.policy=="economy" and lvl==4 and self.scenario=="stop4":return False
        if self.policy not in ("economy","politics") and lvl>=2:return False
        g,o,i,_=S16_INDUSTRY_APPROVED[lvl]
        cost=max(0,g-(20 if game.agenda_01 else 0))+50*max(0,i-game.influence[n])
        p=game.p(n)
        if p.O<o:
            # Legal industry-purchase only; no state injection.
            qty=o-p.O
            price=max(8,20-p.D-(2 if n=="N01" else 0))
            if p.G>=cost+qty*price:game.industry_purchase(n,qty)
        if p.G<cost or p.O<o:return False
        # Late investment cost/VP judgment, especially when step 5 displaces other options.
        if self.policy!="economy" and cost>120:return False
        if self.policy=="economy" and lvl==4 and game.r==6 and cost>p.G:return False
        return game.industry_develop(n)
