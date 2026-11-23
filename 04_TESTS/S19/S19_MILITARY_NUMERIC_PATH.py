#!/usr/bin/env python3
"""S19 numeric-menu pathway reproduction attempt for documented S18 N03 military route.

Policies may *propose* numeric answers; every action, purchase, vote,
industry decision and finish command passes S19 Terminal.choose/submit.
No direct AI runner mutation, no state injection and no forced action.
"""
import json
import random
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"03_ENGINE"))
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"03_ENGINE/agents"))
from S19_HUMAN_CLI import Terminal, NAMES, INDUSTRY, digest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"S17"))
from S17_R1_LEGAL_PLAYTHROUGHS import state_ledger
from S18_R3_V02_MILITARY_AGENTS import S18R3V02Agent
from S18_R2_COMPETITIVE_AGENTS import S18R2Agent
from S18_COMPETITIVE_AGENTS import POLICIES


class NumericMilitaryPolicy:
    def __init__(self,seed,rotation=0):
        self.seed=seed
        self.g=None
        self.assignments={n:POLICIES[(j+rotation)%4] for j,n in enumerate(NAMES)}
        self.agents={n:(S18R3V02Agent if self.assignments[n]=="military" else S18R2Agent)(
            self.assignments[n],seed*17+j,"adaptive") for j,n in enumerate(NAMES)}
        self.purchases=set()
        self.pending_oil=0
        self.vote_cache=None

    def bind(self,game):
        self.g=game

    def obs(self,n):
        obs=self.g.observe(n)
        obs["round"]=self.g.r
        obs["industry_level"]=self.g.industry_levels[n]
        obs["influence"]=self.g.influence[n]
        obs["agenda_01"]=self.g.agenda_01
        return obs

    @staticmethod
    def pick(options, wanted):
        for i,option in enumerate(options):
            if str(option)==str(wanted):
                return str(i+1)
        raise AssertionError(("scripted option not legal",wanted,options))

    def __call__(self,caption,options):
        g=self.g
        if "action number" in caption:return "1"
        if "technology tier" in caption:
            n=caption.split()[0]
            tier=int(caption.split("tier ")[1].split(":")[0])
            choice=self.agents[n].tech_choices(self.obs(n)).get(tier)
            if choice:
                for i,option in enumerate(options):
                    if str(option).startswith(choice+" "):return str(i+1)
            return "1"
        if "ACTION_BEFORE" in caption:
            n=caption.split()[0];agent=self.agents[n]
            obs=self.obs(n)
            key=(g.r,n,g.p(n).placements)
            if key not in self.purchases:
                quantity=agent.oil_request(obs)
                price=max(8,20-g.p(n).D-(2 if n=="N01" else 0))
                qty=min(quantity,g.p(n).G//price)
                self.purchases.add(key)
                if qty and "purchase oil before placement" in options:
                    self.pending_oil=qty
                    return self.pick(options,"purchase oil before placement")
            action,score,top=agent.select(self.obs(n))
            for i,v in enumerate(options):
                if str(v).startswith("place "+action+" : "):return str(i+1)
            raise AssertionError(("agent action not legal",g.r,n,action,options))
        if caption.startswith("oil count"):
            qty=self.pending_oil
            self.pending_oil=0
            return self.pick(options,qty)
        if "ACTION_AFTER" in caption:
            return self.pick(options,"finish action")
        if "vote on" in caption:
            n=caption.split(":")[0]
            self.vote_cache=self.agents[n].vote_choice(g,n,g.agenda_card)
            return self.pick(options,self.vote_cache[0])
        if "influence votes" in caption:
            return self.pick(options,self.vote_cache[1])
        if "additional votes" in caption:
            return self.pick(options,self.vote_cache[2])
        if "industry decision" in caption:
            n=caption.split()[0];agent=self.agents[n]
            p=g.p(n);lvl=g.industry_levels[n]
            if lvl>=5:return self.pick(options,"pass")
            if agent.policy not in ("economy","politics") and lvl>=2:
                return self.pick(options,"pass")
            costG,costO,costI,_=INDUSTRY[lvl]
            cost=max(0,costG-(20 if g.agenda_01 else 0))+50*max(0,costI-g.influence[n])
            price=max(8,20-p.D-(2 if n=="N01" else 0))
            missing=max(0,costO-p.O)
            if missing and p.G>=cost+missing*price and "purchase oil" in options:
                self.pending_oil=missing
                return self.pick(options,"purchase oil")
            if p.G>=cost and p.O>=costO and (agent.policy=="economy" or cost<=120):
                if "develop" in options:return self.pick(options,"develop")
            return self.pick(options,"pass")
        if caption.startswith("industry oil buy"):
            qty=self.pending_oil
            self.pending_oil=0
            return self.pick(options,qty)
        return "1"


def main():
    seed=18210
    policy=NumericMilitaryPolicy(seed,rotation=0)
    ui=Terminal(scripted=policy,output=lambda line: None)
    draft=NAMES[:]
    random.Random(seed).shuffle(draft)
    game=ui.run(seed=seed,draft=draft,
                objectives={"N01":"NO-01","N02":"NO-02","N03":"NO-07","N04":"NO-08"})
    print(json.dumps({"case":"s19_military_numeric_seed18210_rot0",
                      "status":game.ended,
                      "round":game.r,
                      "actions":len(ui.inputs),
                      "input_sha256":digest(ui.inputs),
                      "event_sha256":digest(game.events),
                      "military_end":sum(e["action"]=="MILITARY_AUTO_END" for e in game.events),
                      "final_6R":sum(e["action"]=="FINAL_6R" for e in game.events),
                      "U_balance":game.U_created==game.U_paid+game.U_destroyed+game.U}))
    assert game.invariant()
    state_ledger(game)  # independent S17 original-event audit, applied to S19 numeric path
    if game.ended!="MILITARY":
        print("S19 G5 NOT OBSERVED in numeric script; no forced success or injected state")
        return
    ending=game.events[-1]
    assert ending["action"]=="MILITARY_AUTO_END"
    assert ending["player"]=="N03"
    assert not any(e["action"]=="FINAL_6R" for e in game.events)
    assert game.U==0
    print("S19 G5 PASS for actual N03 numeric CLI input path")


if __name__=="__main__":main()
