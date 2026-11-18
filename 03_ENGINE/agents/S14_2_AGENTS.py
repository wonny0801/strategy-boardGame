"""S14.2 opt-in strategies. No engine, DEC or numeric trial profile changes."""
from S14_AGENTS import Agent as S141Agent

class Agent(S141Agent):
    """Use existing S14.1 legal-move planner with a market-first military conversion.
    All choices use public observation; no state injection or privileged engine access.
    """
    def __init__(self, policy, seed):
        assert policy in ('hybrid', 'hybrid_late', 'hybrid_fast', 'market_rush', 'military_wait', 'military', 'market',
                          'economy', 'politics', 'research', 'adaptive', 'random_legal')
        self.strategy=policy
        super().__init__('market' if policy.startswith('hybrid') or policy=='market_rush' else 'military' if policy=='military_wait' else policy, seed)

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

    def strategic_bonus(self, obs, action):
        base=super().strategic_bonus(obs,action)
        if self.strategy in ('market_rush','hybrid_fast') and self.policy=='market' and obs.get('market_owner') is None:
            p=obs['players'][obs['actor']]
            if action=='ECON-MARKET-TAKEOVER' and p['B']>=60 and p['G']>=120:return 5000.0
            if p['B']<60:
                if action=='MIL-M-B1' and p['G']>=55:return 1100.0
                if action=='MIL-M-B2' and p['G']>=45:return 900.0
                if action.startswith('REINFORCE-'):return 1000.0
                if action in ('ECON-H-CASH','ECON-U-CASH','NU-01'):return 850.0 if p['G']<190 else 25.0
            if p['B']>=60 and p['G']<120 and action in ('ECON-H-CASH','ECON-U-CASH','NU-01'):return 1700.0
        if self.strategy=='military_wait' and action=='MIL-VICTORY':
            if obs.get('market_owner') is None:
                return -1000000.0  # delay reservation, not the military rule
            p=obs['players'][obs['actor']]
            opponents=sum(v['M'] for n,v in obs['players'].items() if n!=obs['actor'])
            if p['M']>=max(106,opponents-18):return 4000.0
        return base

    def objective(self, nation, available):
        return super().objective(nation,available)
