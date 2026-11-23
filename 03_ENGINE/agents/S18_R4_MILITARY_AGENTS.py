#!/usr/bin/env python3
"""S18-R4 isolated decision policies; no game mutation or rule parameter edits."""
from S18_R3_V02_MILITARY_AGENTS import S18R3V02Agent
from S18_R3_MILITARY_AGENTS import S18R3CounterAgent
from S18_COMPETITIVE_AGENTS import upkeep
from S18_R2_COMPETITIVE_AGENTS import S18R2Agent
VERSION_R4="S18-R4-oil-and-opportunity-military-v0.1"
COUNTER_VERSION="S18-R4-legal-counterplay-v0.1"

def oil_forecast(obs):
    n=obs["actor"];p=obs["players"][n];r=obs["round"]
    rivals=sum(q["M"] for qn,q in obs["players"].items() if qn!=n)
    b=p["B"];o=p["O"];m=p["M"]
    future_b=min(141,b+10 if r>=4 or m>=92 else b+18)
    future_upkeep=upkeep(future_b)
    current_upkeep=upkeep(b)
    finish_gap=max(0,max(125,rivals+1)-m)
    price=max(8,20-p["D"]-(2 if n=="N01" else 0))
    # N03's C6 is conditional on O>=8; it cannot be simulated as a free oil grant.
    correction_loss=6 if n=="N03" and o<8 else 0
    target=max(current_upkeep+1,future_upkeep+(2 if finish_gap<=30 else 0),
               8 if n=="N03" and m>=90 else 0)
    return dict(current_upkeep=current_upkeep,post_B=future_b,post_B_upkeep=future_upkeep,
                target_O=target,short_O=max(0,target-o),own_O=o,
                immediate_G_price=price,enemy_M=rivals,win_gap=finish_gap,
                conditional_C_loss=correction_loss,
                victory_reserved=obs["occupied"].get("MIL-VICTORY")==n,
                special_open=r>=4 and "MIL-VICTORY" in obs["legal_actions"])

class S18R4Agent(S18R3V02Agent):
    def select(self,obs):
        selected,_,_=super().select(obs)
        if self.policy!="military":return super().select(obs)
        p=obs["players"][obs["actor"]]; legal=obs["legal_actions"];f=oil_forecast(obs)
        scores=dict(self.last_scores);gap=f["win_gap"];r=obs["round"]
        late=r>=4; O=p["O"];B=p["B"];G=p["G"]
        immediate_B_oil=upkeep(B+10)
        if "MIL-U-O" in scores:
            if f["short_O"]>0:
                scores["MIL-U-O"]+=430 if late and gap<=45 else 240
                if O+4<immediate_B_oil and late:scores["MIL-U-O"]+=310
            else:scores["MIL-U-O"]-=360
        if "NU-05" in scores and f["short_O"]>0:
            scores["NU-05"]+=400 if gap<=60 else 210
        for a in ("MIL-M-B1","MIL-M-B2"):
            if a in scores:
                target_o=upkeep(B+(10 if a.endswith("B1") else 8))
                if O<target_o:
                    scores[a]-=420 if late else 220
                elif late and gap<=30:
                    scores[a]+=160
                if G<90 and gap>20:scores[a]-=160
        if "MIL-H-S" in scores and O>=f["current_upkeep"] and G>=100:
            scores["MIL-H-S"]+=145 if gap<=48 else 50
        if "MIL-VICTORY" in scores:
            after_one=(10 if "MIL-M-B1" in legal else 8 if "MIL-M-B2" in legal else 3)
            near=gap<=after_one+2
            enough=O>=upkeep(B+after_one)
            if late and near and enough:
                scores["MIL-VICTORY"]+=1100
            elif gap>20 or not enough:scores["MIL-VICTORY"]-=400
        # When already owns victory slot, do not take normal VP over a legal threshold.
        if f["victory_reserved"] and gap<=10 and O>=immediate_B_oil and "MIL-M-B1" in scores:
            scores["MIL-M-B1"]+=2800
        self.last_scores=scores
        pick=max(legal,key=lambda a:scores[a])
        return pick,round(scores[pick],4),sorted(scores.items(),key=lambda item:-item[1])[:5]

    def oil_request(self,obs):
        if self.policy!="military":return super().oil_request(obs)
        p=obs["players"][obs["actor"]];f=oil_forecast(obs)
        if f["short_O"]<=0:return 0
        unit=f["immediate_G_price"];G=p["G"]
        # Never purchase illegal quantities: only return affordable integer
        # requests within original game.purchase(action_before).
        can_free="MIL-U-O" in obs["legal_actions"]
        gap=f["win_gap"]
        near=obs["round"]>=4 and gap<=35
        if can_free and f["short_O"]<=4 and not near:return 0
        reserve=55 if gap>10 else 0
        if near and f["victory_reserved"]:reserve=55 if "MIL-M-B1" in obs["legal_actions"] else 0
        budget=max(0,G-reserve)
        # No unrestricted early oil speculation; require reachable payoff.
        max_o=7 if near else 4
        return min(max_o,f["short_O"],budget//unit)

    def planning_snapshot(self,obs):
        out=super().planning_snapshot(obs)
        if self.policy=="military":out.update(oil_forecast(obs))
        return out

class S18R4CounterAgent(S18R3CounterAgent):
    """Legal soft-opponent bids for scarce slots/U when own economic cost is credible."""
    def select(self,obs):
        a,score,top=super().select(obs)
        if self.policy not in ("economy","politics","research"):return a,score,top
        n=obs["actor"];p=obs["players"][n];legal=obs["legal_actions"]
        enemy=max((q["M"] for k,q in obs["players"].items() if k!=n),default=0)
        if enemy<75:return a,score,top
        ranked=dict(top)
        def consider(action,bonus,condition):
            if action in legal and condition:
                ranked[action]=max(ranked.get(action,-100000.0),score+bonus)
        consider("MIL-H-S",62,enemy>=95 and p["G"]>=105)
        consider("MIL-U-O",44,enemy>=92 and p["O"]<5)
        consider("ECON-H-CASH",30,enemy>=85 and p["rate"]>0 and p["G"]<120)
        consider("MIL-VICTORY",82,enemy>=116 and obs["round"]>=4)
        # Approve only under genuinely earned B60 + G120. No fictitious takeover.
        if obs["market_owner"] is None and p["B"]>=60 and p["G"]>=180:
            consider("ECON-MARKET-TAKEOVER",110,
                     self.policy=="economy" and obs["round"]<=5)
        pick=max(ranked,key=lambda x:ranked[x])
        if pick!=a:return pick,ranked[pick],sorted(ranked.items(),key=lambda x:-x[1])[:5]
        return a,score,top
