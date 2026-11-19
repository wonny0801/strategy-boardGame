"""S14.4 bounded public-observation planning agent (experimental, never a rule patch).

The lookahead is a *resource/action feasibility heuristic*, not a cloned game.
It never reads Game, RNG, private objectives, future turns or injected state.
The action returned is always taken from obs['legal_actions'].
"""
import math
from dataclasses import dataclass, replace
from S14_AGENTS import Agent as Candidate
from S13B_COMPLETE_RULE_ENGINE import GENERAL, BASICS

MARKET_B = 60
MARKET_G = 120
MILITARY_M = 125
HORIZON = 6

def upkeep(b):
    return 0 if b <= 20 else 2 if b <= 40 else 5 if b <= 60 else 9 if b <= 80 else 14 if b <= 100 else 20 if b <= 120 else 25

def price(p, nation):
    return max(8, 20 - p['D'] - (2 if nation == 'N01' else 0))

@dataclass(frozen=True)
class Plan:
    G: int
    O: int
    B: int
    S: int
    P: int
    rate: int
    workers: int
    moves: int
    taken: frozenset
    market: bool
    reserved: bool
    q: int
    score: float = 0

def military_target(obs):
    me = obs['actor']
    return max(MILITARY_M, 1 + sum(v['M'] for n,v in obs['players'].items() if n != me))

def remaining_actions(obs):
    p = obs['players'][obs['actor']]
    # Four fresh workers at each future round; extra workers are counted only when earned.
    return p['workers'] + p.get('temp', 0) + 4 * (HORIZON - obs['round'])

def pay(amount, rate):
    return amount if rate == 100 else (amount + 1)//2 if rate == 50 else 0

def step(state, action, nation, obs):
    """Approximate only known deterministic immediate effects; no future RNG."""
    if state.workers <= 0 or action in state.taken and action not in BASICS:
        return None
    if action == 'ECON-MARKET-TAKEOVER':
        if state.market or obs['market_owner'] is not None or not (state.B >= MARKET_B and state.G >= MARKET_G):
            return None
        return replace(state, G=state.G-MARKET_G, market=True, workers=state.workers-1,
                       moves=state.moves+1,taken=state.taken|{action})
    if action == 'MIL-VICTORY':
        if obs['round'] < 4 or state.reserved:
            return None
        return replace(state,workers=state.workers-1,moves=state.moves+1,reserved=True,
                       taken=state.taken|{action})
    if action in ('REINFORCE-A','REINFORCE-B'):
        if action in state.taken:return None
        return replace(state,workers=state.workers+1,O=state.O+(action=='REINFORCE-A'),
                       moves=state.moves+1,taken=state.taken|{action})
    if action in GENERAL:
        cost,target,amount,delta=GENERAL[action]
        if state.G < cost or action in state.taken or action=='POL-H' and obs['round'] < 4:return None
        g,o,b,s,p,q = state.G-cost,state.O,state.B,state.S,max(0,state.P+delta),state.q
        if target=='G':g+=pay(amount,state.rate)
        elif target=='O':o+=amount
        elif target=='B':b+=amount
        elif target=='S':s+=amount
        elif target=='P':p=min(100,p+amount+(4 if nation=='N02' else 0))
        elif target=='Q':q+=amount
        # Technology, VP, research rewards and stage unlocks deliberately not predicted.
        return replace(state,G=g,O=o,B=b,S=s,P=p,q=q,workers=state.workers-1,
                       moves=state.moves+1,taken=state.taken|{action})
    if action in BASICS:
        target,amount=BASICS[action]
        values={'G':state.G,'O':state.O,'B':state.B,'S':state.S,'P':state.P,'q':state.q}
        if target=='G':values['G']+=pay(amount,state.rate)
        elif target=='O':values['O']+=amount
        elif target=='B':values['B']+=amount
        elif target=='P':values['P']=min(100,values['P']+amount+(4 if nation=='N02' else 0))
        return replace(state,**values,workers=state.workers-1,moves=state.moves+1)
    if action in ('NU-01','NU-05','NU-06'):
        allowed={'NU-01':'N01','NU-05':'N03','NU-06':'N03'}
        if allowed[action]!=nation or action in state.taken:return None
        return replace(state,G=state.G+(75 if action=='NU-01' else 0),
                       O=state.O+(6 if action=='NU-05' else 0),
                       S=state.S+(12 if action=='NU-06' else 0),
                       workers=state.workers-1,moves=state.moves+1,taken=state.taken|{action})
    return None

def estimate(state, obs):
    """Deterministic public-state budget; only estimates, not impossibility proofs."""
    target=military_target(obs)
    # N03 public fixed O>=8 bonus; no other hidden effect assumed.
    c=6 if obs['actor']=='N03' and state.O>=8 else 0
    gap=max(0,target-state.B-state.S-c)
    gold_gap=max(0, (0 if state.market else MARKET_G)-state.G)
    b_gap=max(0, MARKET_B-state.B) if not state.market else 0
    oil_gap=max(0,upkeep(state.B)-state.O)
    # Remaining rounds are treated as approximate, not as perfect future move forecasts.
    future=HORIZON-obs['round']
    future_oil=max(0,upkeep(state.B)*min(future,2)-state.O)
    future_income=state.q*(future if state.rate==100 else 0)
    # 'feasible' is optimistic: upper bound on possible military growth by available workers.
    # Base B +10, S +9, N03 one-time NU-06 +12. Never claim proof from it.
    boost=12 if obs['actor']=='N03' and 'NU-06' not in state.taken else 0
    feasible_m=state.B+state.S+c+boost+9*max(0,state.workers)
    pressure=0 if state.market else 160+4*b_gap+0.48*gold_gap
    military=4.3*gap+0.75*future_oil+0.9*oil_gap
    solvency=max(0,95-state.G)*0.55+max(0,40-state.P)*0.42
    cash_help=min(100,future_income)*0.12
    reservation_bonus=45 if state.reserved and gap<=24 and obs['round']>=4 else -18 if state.reserved else 0
    late_market=60 if state.market and future==0 and gap>0 else 0
    return -(pressure+military+solvency+late_market)+cash_help+reservation_bonus - 0.9*state.moves, gap, feasible_m

class Agent(Candidate):
    POLICIES=('planning','planning_cash','planning_early')
    def __init__(self,policy,seed):
        self.planning_policy=policy if policy in self.POLICIES else None
        super().__init__('market' if self.planning_policy else policy,seed)
        self.planning_stats={'nodes':0,'decisions':0,'fallbacks':0,'infeasible':0,'market_abandoned':0}
    def _state(self,obs):
        p=obs['players'][obs['actor']]
        taken=set(obs['occupied']) | set(p.get('used',[]))
        return Plan(G=p['G'],O=p['O'],B=p['B'],S=p['S'],P=p['P'],
                    rate=p['rate'],q=p['Q'],workers=p['workers']+p.get('temp',0),
                    moves=0,taken=frozenset(taken), market=obs['market_owner']==obs['actor'],
                    reserved=obs['occupied'].get('MIL-VICTORY')==obs['actor'])
    def _options(self,obs,first=False):
        # Only root is real engine legality; future menu is a discounted approximation.
        if first:return list(obs['legal_actions'])
        return [a for a in ('MIL-H-S','MIL-M-B1','MIL-M-B2','MIL-U-O','MIL-F',
                           'ECON-H-CASH','ECON-U-CASH','ECON-F','POL-U','POL-F',
                           'REINFORCE-A','REINFORCE-B','NU-01','NU-05','NU-06',
                           'ECON-MARKET-TAKEOVER','MIL-VICTORY') if a not in obs['occupied'] or a in BASICS]
    def _search(self,obs,first):
        n=obs['actor']; root=self._state(obs)
        # Search depth is deliberately bounded: deterministic, no privileged cloned engine.
        initial=step(root,first,n,obs)
        if initial is None:return None
        beams=[initial]
        best=None
        for depth in range(3):
            evaluated=[]
            for s in beams:
                value,gap,cap=estimate(s,obs)
                self.planning_stats['nodes']+=1
                evaluated.append((value,s,gap,cap))
                if depth < 2:
                    for act in self._options(obs):
                        ss=step(s,act,n,obs)
                        if ss is not None:
                            evaluated.append((estimate(ss,obs)[0],ss,0,0))
            evaluated.sort(key=lambda x:x[0],reverse=True)
            if best is None or evaluated[0][0]>best:best=evaluated[0][0]
            beams=[x[1] for x in evaluated[:6]]
        # A modest policy variant changes only heuristic assumptions, never the rules.
        if first=='ECON-MARKET-TAKEOVER':
            if obs['round']>=5 and obs['market_owner'] is None:best-=110
            if self.planning_policy=='planning_early' and obs['round']<=3:best+=35
        return best
    def select(self,obs):
        if not self.planning_policy:return super().select(obs)
        legal=obs['legal_actions']
        assert legal, 'runner must not call select after termination'
        self.planning_stats['decisions']+=1
        owner=obs['market_owner'];me=obs['actor']
        if owner is not None and owner!=me:
            self.planning_stats['market_abandoned']+=1
            # Market cannot be acquired by this nation; switch to legal Candidate.
            self.policy='military'
            return super().select(obs)
        if owner is None:
            # Market preparation is a separately planned milestone. The earlier
            # Candidate's public legal market actions are a validated fallback
            # for achieving B60/G120, before we run the new finite-horizon
            # military conversion planner. Do not sacrifice acquisition rate
            # by treating the distant military gap as the immediate objective.
            self.policy='market'
            p=obs['players'][me]
            b_moves=max(0,math.ceil((MARKET_B-p['B'])/10))
            cash_needed=max(0,MARKET_G+55*b_moves-p['G'])
            cash_moves=math.ceil(cash_needed/max(1,pay(100,p['rate'])))
            minimum=b_moves+cash_moves+1  # purchase reservation action
            if obs['round']<=5:
                # Preserve a validated legal acquisition controller in the
                # setup stage. 'minimum' is recorded as an optimistic estimate,
                # not used as a hard impossibility gate (it omits income and
                # tech/cash bonuses and was suppressing legitimate takeovers).
                choice,rank,top=super().select(obs)
                return choice,rank,top
        if obs['round']==6 and owner!=me and 'ECON-MARKET-TAKEOVER' in legal:
            # No last-round speculative takeover unless military target already met.
            if obs['players'][me]['M']<military_target(obs):
                self.planning_stats['infeasible']+=1
        scored={}
        for a in legal:
            v=self._search(obs,a)
            if v is None:
                self.planning_stats['fallbacks']+=1
                v=self.score(obs,a)*0.15-500
            if a=='ECON-MARKET-TAKEOVER' and obs['round']==6 and obs['players'][me]['M']<military_target(obs):v-=300
            # Stabilize ties: baseline score is only a secondary tie-break, not primary policy.
            scored[a]=v+0.0001*self.score(obs,a)
        chosen=max(legal,key=lambda a:(scored[a],-legal.index(a)))
        ranked=sorted(scored.items(),key=lambda t:-t[1])[:5]
        return chosen,round(scored[chosen],5),ranked
    def oil_request(self,obs):
        if not self.planning_policy:return super().oil_request(obs)
        if obs['market_owner'] is None:
            # The legal market acquisition needs its original cash reserve;
            # post-takeover military oil budget is separately re-optimized.
            self.policy='market'
            return super().oil_request(obs)
        p=obs['players'][obs['actor']]
        cost=upkeep(p['B'])
        target=cost+(3 if obs['round']<6 else 0)
        if obs['actor']=='N03':target=max(target,8)
        reserve=MARKET_G if obs['market_owner'] is None and p['B']>=MARKET_B else 90 if obs['market_owner']==obs['actor'] else 30
        available=max(0,p['G']-reserve)
        return min(8,max(0,target-p['O']),available//price(p,obs['actor']))
    def action_number(self,available,obs):
        if self.planning_policy:return min(available)
        return super().action_number(available,obs)
    def tech_choices(self,obs):
        if self.planning_policy:
            # Retain public legal card choice from Candidate, no future RNG inspection.
            self.policy='military' if obs['market_owner']==obs['actor'] else 'market'
        return super().tech_choices(obs)
