"""Seven policy-specific deterministic one-step heuristic AI actors.
Action selection uses public observation only. No hidden AI planning information.
Heuristic weights are policy parameters (not rule modifications). Random uses dedicated seed.
"""
import random, math, hashlib
from S13B_COMPLETE_RULE_ENGINE import NAMES, GENERAL, BASICS, TECH, THRESHOLDS
POLICIES=('economy','politics','military','research','market','adaptive','random_legal')
WEIGHTS={
 'economy':{'G':.05,'Q':1.65,'P':.04,'VP':1.0,'R':.12,'B':.08,'S':.08,'O':.16,'D':1.2,'W':6},
 'politics':{'G':.02,'Q':.1,'P':.75,'VP':3.8,'R':.09,'B':.02,'S':.02,'O':.08,'D':.01,'W':5},
 'military':{'G':.027,'Q':.09,'P':.015,'VP':.32,'R':.05,'B':2.7,'S':2.0,'O':1.05,'D':.1,'W':8},
 'research':{'G':.019,'Q':.16,'P':.02,'VP':1.25,'R':2.0,'B':.05,'S':.10,'O':.2,'D':.05,'W':5},
 'market':{'G':.034,'Q':.28,'P':.05,'VP':1.8,'R':.05,'B':1.35,'S':.05,'O':.65,'D':.22,'W':7},
 'adaptive':{'G':.037,'Q':.55,'P':.2,'VP':2.0,'R':.65,'B':.61,'S':.48,'O':.5,'D':.3,'W':7},
 'random_legal':{'G':0,'Q':0,'P':0,'VP':0,'R':0,'B':0,'S':0,'O':0,'D':0,'W':0}}

class Agent:
 def __init__(self,policy,seed):
  assert policy in POLICIES
  self.policy=policy;self.seed=seed;self.rng=random.Random(seed)
 def objective(self,n,available):
  p=self.policy
  target={'economy':'NO-01','politics':'NO-02','military':'NO-03','research':'NO-04','market':'NO-03','adaptive':'NO-01'}.get(p)
  if p=='random_legal':return self.rng.choice(available)
  if target in available:return target
  fallback=[x for x in available if int(x[-2:])<=4]
  return fallback[0] if fallback else available[-1]
 def action_number(self,available,obs):
  if self.policy=='random_legal':return self.rng.choice(sorted(available))
  if self.policy=='military' and obs['round']>=4:return min(available)
  if self.policy in ('research','economy','market') and obs['round']<=4:return min(available)
  if self.policy=='politics' and obs['round']>=5:return min(available)
  return min(available) if self.rng.random()<.8 else max(available)
 def tech_choices(self,obs):
  taken=obs['tech_owners']; choices={}
  desired={'economy':[3,3,1,1], 'politics':[1,2,3,3], 'military':[2,4,4,2],
           'research':[4,4,4,4], 'market':[1,1,3,1], 'adaptive':[4,2,3,4]}.get(self.policy,[])
  for tier,cards in TECH.items():
   avail=[cid for cid,_,_ in cards if cid not in taken]
   if not avail:continue
   if self.policy=='random_legal':chosen=self.rng.choice(avail)
   else:
    pref=f'T{tier}-{desired[tier-1]:02d}'
    chosen=pref if pref in avail else avail[0]
   choices[tier]=chosen
  return choices
 def oil_request(self,obs):
  n=obs['actor'];p=obs['players'][n];r=obs['round'];G,O,B,D=p['G'],p['O'],p['B'],p['D']
  oil_cost=0 if B<=20 else 2 if B<=40 else 5 if B<=60 else 9 if B<=80 else 14 if B<=100 else 20 if B<=120 else 25
  if self.policy=='random_legal':return self.rng.choice([0,0,0,1,2]) if G>=70 else 0
  if self.policy=='military':target=max(oil_cost+1,8 if n=='N03' and B>=40 else 0)
  elif self.policy=='market':target=max(oil_cost+2, 8 if n=='N03' else 0)
  elif self.policy=='adaptive':target=oil_cost+1
  else:target=oil_cost
  need=max(0,target-O)
  price=max(8,20-D-(2 if n=='N01' else 0))
  budget=max(0,G-(120 if self.policy=='market' and B>=45 and obs['market_owner'] is None else 90 if self.policy=='military' else 0))
  return min(need,budget//price,3 if self.policy=='military' else 8)
 def score(self,obs,a):
  p=obs['players'][obs['actor']];r=obs['round'];w=WEIGHTS[self.policy]
  if self.policy=='random_legal':return self.rng.random()
  term=6-r; score=0.0
  if a in GENERAL:
   cost,target,amount,pdelta=GENERAL[a];mult= (1+term*.33) if target=='Q' else 1
   score=amount*w.get(target,0)*mult-cost*w['G']+pdelta*w['P']
   if target=='G' and p['rate']==50:score*=.65
   if target=='G' and p['rate']==0:score= pdelta*w['P']
   if target=='PVP':score=(p['P']//10)*w['VP']
   if a.startswith('TECH') and p['R']<320:
    nxt=next((t for t in THRESHOLDS if t>p['R']),320)
    if p['R']+amount>=nxt:score+=13*w['VP']
   if target=='B' and r>=4:score+=max(0,p['B']-45)*.08*w['B']
  elif a in BASICS:
   target,amount=BASICS[a];score=amount*w[target]
  elif a.startswith('REINFORCE-'):
   slots=sum(x not in obs['occupied'] for x in ('REINFORCE-A','REINFORCE-B'))
   score=w['W']*(1.2 if r<=3 else .7)+(w['O'] if a.endswith('A') else 0)
   if slots==2 and a.endswith('A'):score+=1
  elif a.startswith('NU-'):
   effects={'NU-01':('G',75),'NU-02':('Q',18),'NU-03':('P',25),'NU-04':('VP',12),'NU-05':('O',6),'NU-06':('S',12),'NU-07':('R',28),'NU-08':('VP',16)}
   t,val=effects[a];score=val*w[t]*(1+term*.25 if t=='Q' else 1)
   if a in ('NU-07','NU-08'):score+=8
   if a=='NU-05' and p['O']<8:score+=5
  else:
   if a=='ECON-MARKET-TAKEOVER':score= (72 if self.policy=='market' else 38 if self.policy=='adaptive' else 15) if p['B']>=60 and p['G']>=120 else (-30 if self.policy!='market' or p['B']<48 else 6)
   elif a=='ECON-GROWTH':score=56 if p['Q']>=100 and p['G']>=100 and p['O']>=3 else -18
   elif a=='POL-SPECIAL':score=68 if p['P']>=80 and p['G']>=90 else -14
   elif a=='TECH-INNOV':score=54 if r>=4 and p['R']>=155 and p['G']>=80 else -16
   elif a=='MIL-VICTORY':
    enemy=sum(q['M'] for k,q in obs['players'].items() if k!=obs['actor'])
    score=210 if p['M']>=125 and p['M']>enemy else (24 if self.policy=='military' and p['M']>enemy*.8 else -35)
  # Resource-aware military/market pacing: invest in cash and energy before attack.
  if self.policy in ('military','market'):
   current_o=p['O'];b=p['B'];future_cost=0 if b<=20 else 2 if b<=40 else 5 if b<=60 else 9 if b<=80 else 14 if b<=100 else 20 if b<=120 else 25
   if a=='MIL-U-O' and current_o<future_cost+4:score+=40 if self.policy=='military' else 27
   if a=='ECON-U-CASH' and p['G']<145:score+=32
   if a=='ECON-H-CASH' and p['G']<115 and p['P']>=26:score+=30
   if a=='ECON-H-PROD' and r<=2 and p['G']>=155:score+=16
   if a.startswith('MIL-M-B') and p['G']<95:score-=18
   if self.policy=='market' and a.startswith('MIL-M-B') and b>=60:score-=50
   if self.policy=='market' and a=='ECON-MARKET-TAKEOVER' and b>=60 and p['G']>=120:score+=250
   if self.policy=='military' and a=='MIL-VICTORY' and p['M']>=125 and p['O']>=future_cost:score+=270
  if self.policy=='adaptive':
   enemy_max=max(q['M'] for k,q in obs['players'].items() if k!=obs['actor'])
   if a.startswith('MIL-') and enemy_max>70:score+=8
   if a.startswith('POL-') and p['P']<=30:score+=15
   if a.startswith('TECH-') and obs['tx_owner'] is None and p['R']>=200:score+=15
  if a=='POL-F' and p['P']>=90:score-=12
  if a in ('ECON-H-PROD','ECON-M-PROD') and term==0:score-=22
  # deterministic seeded tie jitter, independently of engine PRNG
  return score+self.rng.random()*.0001

 def strategic_bonus(self,obs,a):
  """Finite-horizon visible-state planning. Scores are AI priorities, never rule values."""
  if self.policy not in ('military','market'):return 0.0
  p=obs['players'][obs['actor']];r=obs['round']
  G,B,O,M,S=p['G'],p['B'],p['O'],p['M'],p['S']
  occ=obs['occupied'];slots=obs['legal_actions']
  owner=obs['market_owner'];me=obs['actor']
  fee=0 if B<=20 else 2 if B<=40 else 5 if B<=60 else 9 if B<=80 else 14 if B<=100 else 20 if B<=120 else 25
  if self.policy=='market':
   if owner is not None:return 0.0
   reserved=occ.get('ECON-MARKET-TAKEOVER')==me
   if a=='ECON-MARKET-TAKEOVER':
    # Do not reserve in a round where the prerequisites cannot plausibly be met.
    if B>=60 and G>=120:return 1000.0
    if B>=50 and G>=90:return 130.0
    return -180.0
   if B<60:
    deficit=60-B
    if a in ('MIL-M-B1','MIL-M-B2','MIL-F'):
     gain=10 if a=='MIL-M-B1' else 8 if a=='MIL-M-B2' else 3
     if G>=120+(55 if a=='MIL-M-B1' else 45 if a=='MIL-M-B2' else 0):
      return 210.0+min(deficit,gain)*7
     if G>=55 and a=='MIL-M-B1' and deficit>=8:return 100.0
     if G>=45 and a=='MIL-M-B2' and deficit>=8:return 95.0
    if a in ('ECON-H-CASH','ECON-U-CASH','ECON-F','NU-01'):
     return 180.0 if G<175 else 65.0
   elif G<120:
    if a in ('ECON-H-CASH','ECON-U-CASH','ECON-F','NU-01'):return 340.0
   if B>=60 and G>=120 and not reserved and a=='ECON-MARKET-TAKEOVER':return 1200.0
   if a=='MIL-U-O' and O<fee+2:return 80.0
   if a in ('MIL-M-B1','MIL-M-B2','MIL-F') and B>=60:return -220.0
   if reserved and G<120 and a in ('ECON-H-CASH','ECON-U-CASH','ECON-F','NU-01'):return 450.0
   return 0.0
  # Military path: protect political gold income and pay upkeep, then stack S/B.
  rivals=sum(q['M'] for k,q in obs['players'].items() if k!=me)
  target=max(125,rivals+1)
  deficit=max(0,target-M)
  reserved=occ.get('MIL-VICTORY')==me
  if a=='MIL-VICTORY':
   if r<4:return -1000.0
   if deficit==0 and O>=fee:return 2500.0
   if deficit<=19 and O>=fee:return 1700.0
   return -500.0
  # Late-turn zero-rate ECON cash cannot fund S; keep support above caution.
  if a=='POL-U':
   if p['P']<42 and r<=5:return 690.0
   if p['P']<36:return 490.0
  if a=='POL-F' and p['P']<30:return 200.0
  if a=='MIL-U-O':
   if O<fee+2:return 750.0 if fee>0 else 90.0
   if O<fee+6 and r<=5:return 230.0
   return -100.0
  if a=='MIL-H-S':
   if G>=90 and deficit>0:return 620.0
   return -150.0
  if a=='NU-06' and deficit>0:return 670.0
  if a in ('ECON-H-CASH','ECON-U-CASH','ECON-F','NU-01'):
   if p['rate']==0 and a!='NU-01':return -210.0
   if G<95:return 570.0
   if G<165 and deficit>0:return 510.0
   if G<220 and deficit>30:return 290.0
   return -90.0
  if a in ('MIL-M-B1','MIL-M-B2'):
   if B>=80:return -280.0
   cost=55 if a=='MIL-M-B1' else 45
   if G<cost+85:return -160.0
   if O<fee+2:return -100.0
   return 360.0 if deficit>0 else -120.0
  if a=='MIL-F':
   return 110.0 if deficit>0 and B<80 else -130.0
  if a.startswith('REINFORCE-') and deficit>0:
   # Spend one worker to gain two: otherwise four workers cannot fund
   # political stability, oil, gold, and military growth in the same round.
   return 2100.0 if r<=5 else 1150.0
  return 0.0

 def select(self,obs):
  opts=obs['legal_actions'];assert opts
  scored={a:self.score(obs,a)+self.strategic_bonus(obs,a) for a in opts}
  pick=max(opts,key=lambda x:scored[x]);return pick,round(scored[pick],5),sorted(scored.items(),key=lambda x:-x[1])[:5]
