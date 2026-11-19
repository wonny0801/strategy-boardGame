"""S14.7 paired market-right intervention. Engine and S14.5 strategies unchanged.

Arm A differs from B solely by preventing the dedicated economy/counterplay
agent from selecting the market reservation placement.  Preparation choices,
objective, action-number, tech and oil policies are identical until divergence.
"""
from S14_5_COUNTERPLAY_AGENTS import Agent as S145Agent

MARKET="ECON-MARKET-TAKEOVER"
POLICIES={
    "candidate_suppress":("market",True),
    "candidate_allow":("market",False),
    "counter_suppress":("market_counter",True),
    "counter_allow":("market_counter",False),
}
class Agent(S145Agent):
    def __init__(self, policy, seed):
        self.intervention=POLICIES.get(policy)
        self.intervention_stats={"suppressed_legal_offers":0}
        super().__init__(self.intervention[0] if self.intervention else policy, seed)

    def select(self, obs):
        if not self.intervention or not self.intervention[1]:
            return super().select(obs)
        if MARKET not in obs["legal_actions"]:
            return super().select(obs)
        actions=[a for a in obs["legal_actions"] if a!=MARKET]
        assert actions, "Market suppression must not remove the only legal action"
        self.intervention_stats["suppressed_legal_offers"]+=1
        # Only this agent's choice menu is changed. Engine/other actors and
        # purchase/approval rules continue to run unmodified.
        return super().select(dict(obs,legal_actions=actions))
