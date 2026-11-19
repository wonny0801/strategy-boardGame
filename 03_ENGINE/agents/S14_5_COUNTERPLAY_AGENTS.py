"""S14.5 role-based counterplay AI. Experimental policy, not a rules/profile patch.

Public observation + engine legal actions only. Never forces a military player to
acquire the market. Quantified scores are strategy heuristics, NOT game values.
"""
from S14_AGENTS import Agent as Candidate
from S14_4_PLANNING_AGENTS import upkeep, price

ROLES=('military_guard','market_counter','adaptive_guard')
MARKET='ECON-MARKET-TAKEOVER'

def fee_projection(obs):
    """Public, non-causal fee opportunity estimate; future purchases unknown."""
    owner=obs.get('market_owner')
    me=obs['actor']
    players=obs['players']
    ranks=sorted(((p['M'],n) for n,p in players.items()),reverse=True)
    lead= max(x['M'] for x in players.values())
    leaders=[n for n,p in players.items() if p['M']==lead]
    current=obs.get('U',0)
    if current is None:current=0
    rounds_left=7-obs['round']
    # Historical U accrual is stochastic; no assumption of guaranteed earnings.
    gross=max(0,int(current))*rounds_left
    return {'owner':owner,'leader':leaders[0] if len(leaders)==1 else None,
            'lead_M':lead,'rivals_M':sum(p['M'] for n,p in players.items() if n!=me),
            'current_U':max(0,int(current)),'rounds_left':rounds_left,
            'gross_heuristic':gross}

class Agent(Candidate):
    def __init__(self,policy,seed):
        self.role=policy if policy in ROLES else None
        base={'military_guard':'military','market_counter':'market',
              'adaptive_guard':'adaptive'}.get(policy,policy)
        super().__init__(base,seed)
        self.role_decisions={'market_rejected':0,'market_selected':0,'military_reserve_selected':0,
                             'switches':0}
    def phase(self,obs):
        if self.role!='adaptive_guard':return
        p=obs['players'][obs['actor']]
        leader=fee_projection(obs)
        own=p['M'];me=obs['actor']
        own_gap=max(0,125-own,leader['rivals_M']+1-own)
        # Public VP, military, ownership, political and research progress.
        rival_vp=max(q['VP'] for n,q in obs['players'].items() if n!=me)
        if leader['owner']==me:
            phase='economy' if p['Q']<95 and obs['round']<=4 else 'politics'
        elif leader['owner'] is None and p['B']>=45 and p['G']>=110 and obs['round']<=4 and leader['leader']!=me:
            phase='market'
        elif (own_gap<=39 or leader['leader']==me) and obs['round']>=3 and p['O']>=max(2,upkeep(p['B'])-3):
            phase='military'
        elif p['R']>=90 and p['R']<235 and obs['round']<=4 and p['G']>=70:
            phase='research'
        elif p['P']<=30 or rival_vp-p['VP']>=24 and obs['round']>=4:
            phase='politics'
        else:
            phase='adaptive'
        if phase!=self.policy:self.role_decisions['switches']+=1
        self.policy=phase
    def action_number(self,available,obs):
        self.phase(obs)
        return super().action_number(available,obs)
    def tech_choices(self,obs):
        self.phase(obs)
        return super().tech_choices(obs)
    def oil_request(self,obs):
        self.phase(obs)
        req=super().oil_request(obs)
        if self.role=='military_guard':
            p=obs['players'][obs['actor']]
            needed=upkeep(p['B'])+(2 if obs['round']<6 else 0)
            reserve=90 if p['M']>=65 and obs['round']>=4 else 45
            return max(req,min(8,max(0,needed-p['O']),max(0,p['G']-reserve)//price(p,obs['actor'])))
        return req
    def objective(self,n,available):
        return super().objective(n,available)
    def select(self,obs):
        self.phase(obs)
        opts=obs['legal_actions']
        assert opts, 'no action after termination'
        p=obs['players'][obs['actor']]
        me=obs['actor'];r=obs['round']
        owner=obs['market_owner']
        f=fee_projection(obs)
        rival_sum=f['rivals_M']
        threshold=max(125,rival_sum+1)
        military_gap=max(0,threshold-p['M'])
        fee_risk= f['leader']==me and owner is None
        scored={a:self.score(obs,a)+self.strategic_bonus(obs,a) for a in opts}
        if self.role=='military_guard':
            # Market ownership is not a military specialist's default objective.
            # Legal market reservation consumes a worker and approval 120G.
            # With current published trial values there is no measured
            # military-specific payoff that justifies diverting those resources.
            if MARKET in scored:
                scored[MARKET]-=100000.0
                self.role_decisions['market_rejected']+=1
            for a in opts:
                if a=='MIL-VICTORY':
                    scored[a]+=550 if r>=4 and military_gap<=21 and p['O']>=upkeep(p['B']) else -500
                if a in ('MIL-H-S','NU-06') and military_gap>0:
                    scored[a]+=220 if p['G']>=90 or a=='NU-06' else -80
                if a=='MIL-U-O':
                    scored[a]+=300 if p['O']<upkeep(p['B'])+3 else -65
                if a=='POL-U' and p['P']<=30:
                    scored[a]+=300
                if a in ('MIL-M-B1','MIL-M-B2') and fee_risk and p['B']<80:
                    scored[a]+=95 if p['G']>=130 else -50
        elif self.role=='market_counter':
            # Evaluate a takeover by realized ledger exposure and denial of
            # the public military leader. No unseen rival purchases predicted.
            leader_enemy=f['leader'] is not None and f['leader']!=me
            available_cash=p['G']>=120
            can_take=p['B']>=60 and available_cash and owner is None
            future_rounds=6-r
            U=f['current_U']
            denial=leader_enemy and U>0
            if MARKET in scored:
                if not can_take:
                    scored[MARKET]-=280 if p['B']<51 or p['G']<90 else 70
                elif r==6 and U==0:
                    scored[MARKET]-=500
                else:
                    # Fee opportunity compared with 120G and one worker;
                    # the 20VP achievement is real but not converted to G.
                    # Prioritize if enough rounds or current outstanding U
                    # and leader denial. These are policy utilities only.
                    horizon=35*future_rounds+2*U+(180 if denial else 0)
                    scored[MARKET]+=max(-240,horizon-120)
                if f['leader']==me and not denial:scored[MARKET]-=210
                if not can_take or r>=6 or f['leader']==me:
                    self.role_decisions['market_rejected']+=1
            if owner is None:
                if p['B']<60 and p['G']>=145 and r<=4:
                    for a in ('MIL-M-B1','MIL-M-B2','MIL-F'):
                        if a in scored:scored[a]+=240
                if p['B']>=55 and p['G']<145 and r<=5:
                    for a in ('ECON-H-CASH','ECON-U-CASH','NU-01'):
                        if a in scored:scored[a]+=240
                if f['leader']!=me and f['current_U']>0 and r<=4:
                    if MARKET in scored and can_take:scored[MARKET]+=170
            if owner==me:
                for a in ('ECON-H-PROD','ECON-U-CASH','POL-U','POL-M-FIX'):
                    if a in scored:scored[a]+=45
        elif self.role=='adaptive_guard':
            if owner is not None and owner!=me and MARKET in scored:
                scored[MARKET]-=100000
            if self.policy=='military' and MARKET in scored:
                scored[MARKET]-=100000
        chosen=max(opts,key=lambda a:(scored[a],-opts.index(a)))
        if chosen==MARKET:self.role_decisions['market_selected']+=1
        if chosen=='MIL-VICTORY':self.role_decisions['military_reserve_selected']+=1
        return chosen,round(scored[chosen],5),sorted(scored.items(),key=lambda item:-item[1])[:5]
