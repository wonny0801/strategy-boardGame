"""S14.3 experimental market-owner -> military-victory AI. Public observation, legal actions only.
Policy priorities are NOT game rules and never change engine state.
"""
from S14_2_AGENTS import Agent as PriorAgent

class Agent(PriorAgent):
    POLICIES=('market_military','market_military_oil','market_military_fast')
    def __init__(self, policy, seed):
        if policy in self.POLICIES:
            self.conversion=policy
            super().__init__('market',seed)
        else:
            self.conversion=None
            super().__init__(policy,seed)
    def _set_phase(self, obs):
        if self.conversion:
            self.policy='military' if obs.get('market_owner')==obs['actor'] else 'market'
        else:
            super()._set_phase(obs)
    def action_number(self, available, obs):
        self._set_phase(obs)
        return super().action_number(available,obs)
    def oil_request(self, obs):
        self._set_phase(obs)
        amount=super().oil_request(obs)
        if not self.conversion or self.policy!='military':return amount
        p=obs['players'][obs['actor']]
        b=p['B'];oil=p['O'];gold=p['G']
        upkeep=0 if b<=20 else 2 if b<=40 else 5 if b<=60 else 9 if b<=80 else 14 if b<=100 else 20 if b<=120 else 25
        # Preserve the upkeep reserve and cash for post-takeover military investments.
        target=upkeep+(5 if self.conversion=='market_military_oil' else 3)
        price=max(8,20-p['D']-(2 if obs['actor']=='N01' else 0))
        return max(amount,min(5,max(0,target-oil),max(0,gold-80)//price))
    def select(self, obs):
        self._set_phase(obs)
        return super().select(obs)
    def tech_choices(self, obs):
        self._set_phase(obs)
        return super().tech_choices(obs)
    def strategic_bonus(self, obs, action):
        base=super().strategic_bonus(obs,action)
        if not self.conversion:return base
        p=obs['players'][obs['actor']]
        r=obs['round'];me=obs['actor']
        owner=obs.get('market_owner')
        if owner!=me:
            if owner is not None:return base-200 if action=='ECON-MARKET-TAKEOVER' else base
            # First acquire the market legitimately. Prioritize cash and B, but
            # avoid 120G spend on the last round where conversion is infeasible.
            if action=='ECON-MARKET-TAKEOVER':
                if p['B']>=60 and p['G']>=120:return base+(1000 if r<=4 else 150)
                return base-200
            if action in ('MIL-M-B1','MIL-M-B2') and p['B']<60 and p['G']>=150:
                return base+250
            if action in ('ECON-H-CASH','ECON-U-CASH','NU-01') and p['G']<180:
                return base+200
            if action.startswith('REINFORCE-') and r<=3:return base+250
            return base
        # Market is already owned by this nation: continue military buildup,
        # NOT indefinite market accumulation. Consider each worker and the
        # 6-round horizon while protecting gold/oil for upkeep.
        enemy=sum(q['M'] for n,q in obs['players'].items() if n!=me)
        deficit=max(0,max(125,enemy+1)-p['M'])
        if action=='MIL-VICTORY':
            if r<4:return base-1000
            if deficit<=0:return base+2200
            if deficit<=22 and r>=5:return base+950
            return base-650
        if action=='MIL-H-S' and p['G']>=90 and deficit>0:return base+950
        if action=='NU-06' and deficit>0:return base+1050
        if action=='MIL-U-O':
            fee=0 if p['B']<=20 else 2 if p['B']<=40 else 5 if p['B']<=60 else 9 if p['B']<=80 else 14 if p['B']<=100 else 20 if p['B']<=120 else 25
            return base+(1000 if p['O']<fee+3 else -130)
        if action in ('ECON-H-CASH','ECON-U-CASH','NU-01'):
            if p['G']<100:return base+950
            if p['G']<175 and deficit>0:return base+420
        if action.startswith('REINFORCE-') and r<=5:return base+500
        if action=='POL-U' and p['P']<42:return base+350
        if action in ('MIL-M-B1','MIL-M-B2') and p['B']>=60:return base-350
        if action=='ECON-MARKET-TAKEOVER':return base-1000
        return base
