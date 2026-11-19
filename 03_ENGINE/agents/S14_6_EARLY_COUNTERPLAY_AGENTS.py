"""S14.6 experimental policy-only intervention.

Identical military/other-country policies in all arms; only the market-role
agent changes. All actions are selected from the engine legal action list.
Never changes rules, state, RNG, or approved numerical profiles.
"""
import math
from S14_5_COUNTERPLAY_AGENTS import Agent as Prior, fee_projection
from S14_4_PLANNING_AGENTS import upkeep, price
from S13B_COMPLETE_RULE_ENGINE import GENERAL, BASICS

MARKET = "ECON-MARKET-TAKEOVER"
ARMS = ("counter_suppress", "counter_allow", "counter_early")
CASH = ("ECON-H-CASH", "ECON-U-CASH", "ECON-F", "NU-01")
BUILD = ("MIL-M-B1", "MIL-M-B2", "MIL-F")
REINFORCE = ("REINFORCE-A", "REINFORCE-B")

class Agent(Prior):
    def __init__(self, policy, seed):
        self.intervention = policy if policy in ARMS else None
        super().__init__("market_counter" if self.intervention else policy, seed)
        self.plan_log = {"refused": 0, "reserved": 0, "pursued": 0, "abandoned": 0}

    def _takeover_utility(self, obs):
        p = obs["players"][obs["actor"]]
        fee = fee_projection(obs)
        remaining = max(0, 6 - obs["round"])
        leader_enemy = fee["leader"] not in (None, obs["actor"])
        # Scenarios in G; NOT a guaranteed fee forecast.
        outstanding = fee["current_U"]
        scenarios = {"low": outstanding,
                     "base": outstanding + 8 * remaining,
                     "high": outstanding + 20 * remaining}
        # VP20 is NOT converted into gold. Scores below are AI-only ranks.
        opportunity = (20 * 3.0 + (20 if leader_enemy else 0)
                       + scenarios["base"] * .35 - 120 * .28
                       - 15 * (obs["round"] >= 5))
        b_short = max(0, 60 - p["B"])
        g_short = max(0, 120 - p["G"])
        gold_rate = p.get("rate", 100) / 100
        remaining_workers = p["workers"] + p.get("temp", 0)
        # Approximation not a reachability proof: cost and contention discount.
        affordability = b_short * 1.8 + g_short * (1.1 if gold_rate == 0 else .28)
        risk = (17 if obs["occupied"].get(MARKET) not in (None, obs["actor"]) else 0)
        risk += 12 if remaining_workers <= 1 else 0
        risk += max(0, upkeep(max(p["B"], 60)) - p["O"]) * .8
        return opportunity - affordability - risk, scenarios

    def select(self, obs):
        if self.intervention is None:
            return super().select(obs)
        legal = obs["legal_actions"]
        assert legal
        owner = obs["market_owner"]
        # Arm A suppression is only an agent action policy, not game-rule removal.
        if self.intervention == "counter_suppress":
            if MARKET not in legal:
                return super().select(obs)
            remaining = [a for a in legal if a != MARKET]
            assert remaining, "suppression leaves no legal alternative"
            self.plan_log["refused"] += 1
            return super().select(dict(obs, legal_actions=remaining))
        if owner is not None and owner != obs["actor"]:
            self.plan_log["abandoned"] += 1
            return super().select(obs)
        base = super().select(obs)
        if self.intervention == "counter_allow":
            return base
        p = obs["players"][obs["actor"]]
        score, scenarios = self._takeover_utility(obs)
        r = obs["round"]
        if owner is not None or r > 3 or score < -65:
            self.plan_log["abandoned"] += 1
            return base
        # Explicit resource and opportunity-cost controller; no flat bonus.
        self.plan_log["pursued"] += 1
        available = p["G"] >= 120 and p["B"] >= 60
        if MARKET in legal and available:
            self.plan_log["reserved"] += 1
            return MARKET, round(score, 5), [(MARKET, round(score, 5))]
        b_deficit = max(0, 60 - p["B"])
        # Without enough gold to fund an expensive B action AND approval,
        # prioritize legally available cash/worker slots. No future U is certain.
        eligible = []
        for a in legal:
            if a in REINFORCE and r <= 3 and p["workers"] <= 2:
                eligible.append((85 + 4 * b_deficit, a))
            if a in BUILD and b_deficit:
                if a in GENERAL:
                    cost, target, gain, _ = GENERAL[a]
                elif a in BASICS:
                    target, gain = BASICS[a]; cost = 0
                else:
                    continue
                if target == "B" and p["G"] - cost >= (90 if r <= 2 else 120):
                    eligible.append((60 + 3 * min(gain, b_deficit) - cost * .18, a))
            if a in CASH:
                gain = GENERAL[a][2] if a in GENERAL else BASICS[a][1] if a in BASICS else 75
                net = gain * (p.get("rate", 100) / 100) if a != "NU-01" else gain
                if p["G"] < 120 + (55 if b_deficit else 0):
                    eligible.append((65 + max(0, min(net, 120 + 55 - p["G"])) * .25, a))
        if eligible:
            priority, action = max(eligible, key=lambda x: x[0])
            # Do not blindly override a significantly superior available VP action.
            if score > -25 or p["B"] >= 45:
                return action, round(priority, 5), sorted(eligible, reverse=True)[:5]
        return base

    def oil_request(self, obs):
        if self.intervention not in ("counter_allow", "counter_early"):
            return super().oil_request(obs)
        p = obs["players"][obs["actor"]]
        if obs["market_owner"] is None:
            oil_needed = max(0, upkeep(p["B"]) - p["O"])
            reserve = 120 + (45 if p["B"] < 60 and obs["round"] <= 3 else 0)
            return max(0, min(oil_needed, max(0, p["G"]-reserve)//price(p, obs["actor"])))
        return super().oil_request(obs)
