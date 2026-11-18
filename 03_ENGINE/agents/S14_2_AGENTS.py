"""S14.2 opt-in strategies. No engine, DEC or numeric trial profile changes."""
from S14_AGENTS import Agent as S141Agent

class Agent(S141Agent):
    """Use existing S14.1 legal-move planner with a market-first military conversion.
    All choices use public observation; no state injection or privileged engine access.
    """
    def __init__(self, policy, seed):
        assert policy in ('hybrid', 'hybrid_late', 'military', 'market',
                          'economy', 'politics', 'research', 'adaptive', 'random_legal')
        self.strategy=policy
        super().__init__('market' if policy.startswith('hybrid') else policy, seed)

    def _set_phase(self, obs):
        if not self.strategy.startswith('hybrid'):
            return
        owner=obs.get('market_owner')
        # The hybrid must own the market before converting to military expansion.
        self.policy='military' if owner==obs['actor'] else 'market'

    def oil_request(self, obs):
        self._set_phase(obs)
        return super().oil_request(obs)

    def select(self, obs):
        self._set_phase(obs)
        return super().select(obs)

    def tech_choices(self, obs):
        self._set_phase(obs)
        return super().tech_choices(obs)

    def objective(self, nation, available):
        return super().objective(nation,available)
