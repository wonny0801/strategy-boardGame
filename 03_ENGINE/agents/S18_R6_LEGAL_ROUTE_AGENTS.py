#!/usr/bin/env python3
"""S18-R6 two preregistered lawful, nation-agnostic portfolio planners.

Only game.observe + public legal actions, and actual action_before oil purchase.
No direct S17Game/player/state edits; nation NU availability from legal_actions.
"""
from S18_R4_MILITARY_AGENTS import S18R4Agent
from S18_COMPETITIVE_AGENTS import upkeep

VERSION_S="S18-R6-legal-S-portfolio-v0.1"
VERSION_B="S18-R6-legal-B-portfolio-v0.1"

class S18R6RouteAgent(S18R4Agent):
    def __init__(self,policy,seed,scenario="adaptive",route="s"):
        super().__init__(policy,seed,scenario)
        self.route=route
        self.last_scores={}

    def plan(self,obs):
        me=obs["actor"];p=obs["players"][me];r=obs["round"]
        enemies=sum(v["M"] for k,v in obs["players"].items() if k!=me)
        remaining=max(0,6-r)
        if me=="N03":
            # National bonuses are always earned by original NU placements.
            target_B=75 if self.route=="s" else 81
            target_S=44 if self.route=="s" else 35
        else:
            target_B=73 if self.route=="s" else 91
            target_S=54 if self.route=="s" else 36
        current_upkeep=upkeep(p["B"])
        next_B=p["B"]+(10 if p["G"]>=55 else 8)
        future_upkeep=upkeep(next_B)
        if r==6:target_o=max(current_upkeep,future_upkeep)
        elif r>=4:target_o=max(current_upkeep+3,future_upkeep+2)
        else:target_o=max(current_upkeep+3,future_upkeep+3)
        if me=="N03":target_o=max(8,target_o)
        return dict(route=self.route,target_B=target_B,target_S=target_S,
          current_B=p["B"],current_S=p["S"],M=p["M"],enemy_total=enemies,
          M_gap=max(0,max(125,enemies+1)-p["M"]),current_O=p["O"],
          desired_O=target_o,short_O=max(0,target_o-p["O"]),
          current_upkeep=current_upkeep,next_B_upkeep=future_upkeep,
          remaining_rounds=remaining,rate=p["rate"],P=p["P"],G=p["G"])

    def planning_snapshot(self,obs):
        f=super().planning_snapshot(obs)
        f.update(self.plan(obs))
        return f

    def select(self,obs):
        if self.policy!="military":return super().select(obs)
        p=obs["players"][obs["actor"]];n=obs["actor"];r=obs["round"]
        legal=obs["legal_actions"];plan=self.plan(obs)
        G=p["G"];O=p["O"];P=p["P"];B=p["B"];S=p["S"];M=p["M"]
        need_B=max(0,plan["target_B"]-B)
        need_S=max(0,plan["target_S"]-S)
        gap=plan["M_gap"];remain=plan["remaining_rounds"]
        slot=obs["occupied"].get("MIL-VICTORY")==n
        pending_o=max(0,plan["desired_O"]-O)
        income_impairment= p["rate"]<100
        # Score values are policy preferences, never game bonuses.
        score={}
        for a in legal:
            v=-220.0
            if a=="REINFORCE-A":
                v=820 if r<=5 and p["placements"]<=3 else 720
                if O<plan["desired_O"]:v+=120
                if r==6:v=500 if gap>20 else 760
            elif a=="REINFORCE-B":
                v=815 if r<=5 and p["placements"]<=3 else 680
                if r==6:v=500 if gap>20 else 755
            elif a=="MIL-H-S":
                v=(1050 if need_S>=9 else 660 if gap>0 else -500)
                if M>=125:v-=600
                if O<plan["current_upkeep"] and r<6:v-=160
            elif a=="MIL-M-B1":
                v=1010 if need_B>=10 else 780 if gap>0 else -300
                if O<upkeep(B+10) and r>=4:v-=420
                if P<=38 and r<=5:v-=260
                if slot and gap<=10 and O>=upkeep(B+10):v=3000
                if M>=125:v-=900
            elif a=="MIL-M-B2":
                v=890 if need_B>=8 else 680 if gap>0 else -300
                if O<upkeep(B+8) and r>=4:v-=420
                if P<=38 and r<=5:v-=270
                if slot and gap<=8 and O>=upkeep(B+8):v=2900
                if M>=125:v-=900
            elif a=="MIL-U-O":
                v=1100 if pending_o>=4 else 900 if pending_o>0 else 300 if O<plan["current_upkeep"]+4 else -350
                if r==6 and O>=upkeep(B) and gap>20:v=120
                if slot and gap<=10 and O<upkeep(B):v=1700
            elif a=="POL-U":
                predicted=P-10-(6 if B<plan["target_B"] else 0)
                v=1280 if predicted<=30 and r<=5 else 1000 if P<48 and r<=5 else 320 if P<60 and r<=4 else 80
                if P<=15 and r<=5:v=1600
                if r==6:v=100 if G>=45 else -60
            elif a=="POL-F":
                v=680 if P<38 and r<=5 else 370 if P<48 and r<=5 else 70
                if r==6:v=-60
            elif a=="ECON-H-CASH":
                v=1480 if G<95 else 1150 if G<145 else 750 if G<200 and r<=4 else 220
                if p["rate"]==50:v-=150
                if p["rate"]==0:v=-450
            elif a=="ECON-U-CASH":
                v=1250 if G<65 else 870 if G<105 else 460 if G<165 and r<=4 else 0
                if p["rate"]==50:v-=130
                if p["rate"]==0:v=-450
            elif a=="ECON-F":
                v=470 if G<48 and p["rate"]>0 else 180 if G<75 and p["rate"]>0 else -100
            elif a=="MIL-F":
                v=230 if gap>0 else -500
                if gap<=3 and M+3>=125 and slot and O>=upkeep(B+3):v=2700
                if G<45 and need_B>0:v=130
            elif a=="MIL-VICTORY":
                v=2400 if M>=125 and M>plan["enemy_total"] and O>=upkeep(B) else 1800 if r>=4 and gap<=18 and O>=upkeep(B+10) else -320
                if r==6 and gap<=30:v+=150
            elif a=="NU-01":
                v=1510 if G<155 else 1120
            elif a=="NU-03":
                v=1570 if P<43 else 1100 if P<55 else 390
            elif a=="NU-05":
                v=1500 if O<14 else 910
            elif a=="NU-06":
                v=1900
            elif a=="NU-02":
                v=350 if r<=2 else 80
            elif a in ("NU-04","NU-07","NU-08"):
                v=80
            # Make remaining M strategy switch based on missing intrinsic
            # nation-specific S/NU, while never making game powers synthetic.
            if a=="MIL-H-S" and n=="N03" and "NU-06" in legal:v-=500
            if a=="MIL-M-B1" and r>=5 and M>=115:v+=320
            if a=="MIL-M-B2" and r>=5 and M>=118:v+=280
            if a=="MIL-VICTORY" and M>=125 and O<upkeep(B):v=-100
            score[a]=v
        self.last_scores=score
        chosen=max(legal,key=lambda a:score[a])
        return chosen,round(score[chosen],4),sorted(score.items(),key=lambda kv:-kv[1])[:5]

    def oil_request(self,obs):
        if self.policy!="military":return super().oil_request(obs)
        p=obs["players"][obs["actor"]]
        f=self.plan(obs)
        price=max(8,20-p["D"]-(2 if obs["actor"]=="N01" else 0))
        target=f["desired_O"]
        if f["M_gap"]<=15 and obs["round"]>=4:target=max(target,upkeep(p["B"]+10))
        if obs["round"]==6 and f["M_gap"]>30:
            target=max(0,upkeep(p["B"]))
        missing=max(0,target-p["O"])
        if not missing:return 0
        free_oil="MIL-U-O" in obs["legal_actions"]
        if free_oil and missing<=4 and f["M_gap"]>12:return 0
        # Gold reservation for next legal B1 or S, never a purchase on credit.
        reserve=90 if p["S"]<f["target_S"] and obs["round"]<=5 else 55 if f["M_gap"]>0 else 0
        if f["M_gap"]<=12 and obs["round"]>=4:reserve=55
        affordable=max(0,(p["G"]-reserve)//price)
        if p["G"]>205 and missing>0:affordable=max(affordable,(p["G"]-55)//price)
        return min(missing,affordable,6)
