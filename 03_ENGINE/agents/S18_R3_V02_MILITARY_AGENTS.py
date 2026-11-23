#!/usr/bin/env python3
"""S18-R3 v0.2: military early support-rate and B/oil opportunity correction only."""
from S18_R3_MILITARY_AGENTS import S18R3Agent,forecast as previous_forecast

VERSION_R3_V02="S18-R3-military-income-forecast-v0.2"
class S18R3V02Agent(S18R3Agent):
    def select(self,obs):
        action,value,top=super().select(obs)
        if self.policy!="military":return action,value,top
        p=obs["players"][obs["actor"]];r=obs["round"]
        legal=obs["legal_actions"]
        scores=dict(self.last_scores)
        two_B= p["B"]<75 and p["G"]>=100 and r<=4
        expected_P=max(0,p["P"]-10-(12 if two_B else 6))
        expected_rate=0 if expected_P<=15 else 50 if expected_P<=30 else 100
        if r<=5 and expected_rate<100:
            if "POL-U" in scores:scores["POL-U"]+=690 if r<=4 else 420
            if "POL-F" in scores:scores["POL-F"]+=360 if p["P"]<=48 else 160
        if r<=5 and p["P"]<=45 and "POL-U" in scores:scores["POL-U"]+=160
        for a in ("MIL-M-B1","MIL-M-B2"):
            if a in scores and r<=5:
                # Losing half/whole next-round income costs more than a late B.
                after_P=max(0,p["P"]-6-10)
                scores[a]-=430 if after_P<=30 else 180 if after_P<=40 else 0
        if "MIL-U-O" in scores and p["O"]>=previous_forecast(obs)["current_upkeep_O"]+5:
            scores["MIL-U-O"]-=410
        if "ECON-H-CASH" in scores and p["rate"]>0 and r<=4:scores["ECON-H-CASH"]+=50
        self.last_scores=scores
        chosen=max(legal,key=lambda a:scores[a])
        return chosen,round(scores[chosen],4),sorted(scores.items(),key=lambda v:-v[1])[:5]
    def planning_snapshot(self,obs):
        f=previous_forecast(obs);p=obs["players"][obs["actor"]];r=obs["round"]
        planned=2 if p["B"]<75 and p["G"]>=100 and r<=4 else 1
        P=max(0,p["P"]-10-6*planned)
        f.update(planned_B_actions=planned,predicted_next_P=P,
                 predicted_next_rate=(0 if P<=15 else 50 if P<=30 else 100),
                 income_at_risk_G=p["Q"]-(0 if P<=15 else (p["Q"]+1)//2 if P<=30 else p["Q"]))
        return f
