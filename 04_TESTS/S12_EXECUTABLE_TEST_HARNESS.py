#!/usr/bin/env python3
"""DEC-164 A | S11-MPR-TRIAL-v0.6 | deterministic, source-derived restricted MPR.
No market takeover, no invented official numeric values; scripted choices are disclosed fixtures.
Run: python S12_EXECUTABLE_TEST_HARNESS.py --out ./S12_RUN --seed 16420261117
"""
import argparse,csv,json,random,copy,math,hashlib,collections,pathlib,traceback
from dataclasses import dataclass,field,asdict
PROFILE='S11-MPR-TRIAL-v0.6'
NAMES=['N01','N02','N03','N04']
START=[(120,2,15,0,0,60),(135,2,15,0,0,50),(120,4,15,5,0,50),(120,2,15,0,18,50)]
THRESHOLDS=[40,90,155,235]
TECH={1:[('T1-01','G',35),('T1-02','O',2),('T1-03','Q',9),('T1-04','R',10)],2:[('T2-01','G',65),('T2-02','VP',10),('T2-03','Q',17),('T2-04','W',1)],3:[('T3-01','G',95),('T3-02','O',5),('T3-03','VP',19),('T3-04','S',12)],4:[('T4-01','G',180),('T4-02','O',9),('T4-03','VP',36),('T4-04','R',65)]}
GENERAL={'ECON-H-CASH':(0,'G',100,-8),'ECON-H-PROD':(120,'Q',28,0),'ECON-U-CASH':(0,'G',60,0),'ECON-U-DISC':(90,'D',4,0),'ECON-M-PROD':(65,'Q',13,0),'ECON-M-DISC':(45,'D',2,0),'POL-H':(70,'P',32,0),'POL-U':(0,'P',20,0),'POL-M-FIX':(0,'VP',9,0),'POL-M-SCALE':(0,'PVP',0,0),'TECH-H':(75,'R',32,-8),'TECH-U':(0,'R',15,0),'TECH-M1':(0,'R',11,0),'TECH-M2':(0,'R',11,0),'MIL-H-S':(90,'S',9,0),'MIL-U-O':(0,'O',4,0),'MIL-M-B1':(55,'B',10,-6),'MIL-M-B2':(45,'B',8,-6)}
BASICS={'ECON-F':('G',18),'POL-F':('P',10),'TECH-F':('R',7),'MIL-F':('B',3)}
SPECIALS={'ECON-GROWTH','TECH-INNOV','POL-SPECIAL','MIL-VICTORY'}
class Illegal(Exception):pass
class Blocked(Exception):pass
@dataclass
class Player:
    id:str; G:int; O:int; B:int; S:int; R:int; Q:int; P:int=50; VP:int=0; D:int=0
    workers:int=4; temp:int=0; rate:int=100; M:int=0; C:int=0
    claimed:list=field(default_factory=list); used:list=field(default_factory=list); objective:str=''; initial_vp:int=0
    draft_order:int=0; action_order:int=0; final_breakdown:dict=field(default_factory=dict)
    placements:int=0; oil_spent:int=0; tech_worker_grants:int=0
class Game:
 def __init__(self,seed=16420261117,game_id='fixture',draft=None,objectives=None):
    self.seed=seed;self.rng=random.Random(seed);self.id=game_id;self.r=0;self.phase='setup';self.players={x:Player(x,*START[i]) for i,x in enumerate(NAMES)}
    self.order=NAMES[:];self.turn_i=0;self.occupied={};self.closed=set();self.tech_owners={};self.tx_owner=None
    self.U=0;self.U_created=0;self.U_paid=0;self.U_destroyed=0;self.U_carried=0;self.market_owner=None;self.ended=None;self.events=[];self.step=0;self.atom_window=False
    self.draft(draft or NAMES,objectives or {'N01':'NO-01','N02':'NO-02','N03':'NO-07','N04':'NO-08'})
    self.refresh()
 def p(self,n):return self.players[n]
 def refresh(self):
    for p in self.players.values():p.C=6 if p.id=='N03' and p.O>=8 else 0;p.M=p.B+p.S+p.C
 def snap(self):return {'round':self.r,'phase':self.phase,'turn':self.current() if self.phase=='actions' else None,'players':{n:asdict(p) for n,p in self.players.items()},'occupied':dict(self.occupied),'closed':sorted(self.closed),'tech_owners':dict(self.tech_owners),'tx_owner':self.tx_owner,'U':self.U,'U_created':self.U_created,'U_paid':self.U_paid,'U_destroyed':self.U_destroyed,'market_owner':self.market_owner,'ended':self.ended}
 def record(self,player,action,before,atoms=None,legality=True,reason='',boundary='',branch=None):
    self.step+=1;event={'game_id':self.id,'profile_id':PROFILE,'seed':self.seed,'step':self.step,'round':self.r,'turn_order':list(self.order),'player':player,'action':action,'pre_state':before,'legality':legality,'cost':{'G':sum(-x[1] for x in (atoms or []) if len(x)==2 and x[0] in ('G','G_PREPAY') and isinstance(x[1],int) and x[1]<0),'O':sum(-x[1] for x in (atoms or []) if len(x)==2 and x[0]=='O' and isinstance(x[1],int) and x[1]<0)},'atoms':atoms or [],'legal_boundaries':boundary,'post_state':self.snap(),'U_ledger':{'outstanding':self.U,'issued':self.U_created,'paid':self.U_paid,'destroyed':self.U_destroyed},'win_check':self.ended=='MILITARY','termination_branch':branch or self.ended,'skip_reason':reason}
    self.events.append(event);return event
 def draft(self,order,objs):
    if set(order)!=set(NAMES) or len(order)!=4:raise Illegal('draft order must be permutation')
    selected=[]
    for i,n in enumerate(order):
      obj=objs[n]
      if obj in selected:raise Illegal('selected NO already taken')
      if obj in ('NO-05','NO-06','NO-07','NO-08') and obj!='NO-'+str(int(n[-1])+4).zfill(2):raise Illegal('hard goal other owner')
      if obj not in ['NO-%02d'%j for j in range(1,9)]:raise Illegal('unknown goal')
      selected.append(obj);p=self.p(n);p.draft_order=i+1;p.objective=obj;p.VP=(10 if int(obj[-2:])<=4 else 0)+2*i;p.initial_vp=p.VP
 def current(self):
    if self.phase!='actions':return None
    for offset in range(4):
      n=self.order[(self.turn_i+offset)%4]
      if self.p(n).workers+self.p(n).temp>0:return n
    return None
 def start_round(self):
    if self.ended or self.r>=6:raise Illegal('already ended')
    self.r+=1;self.phase='income';before=self.snap();atoms=[]
    for p in self.players.values():
      income=self.pay(p.Q,p.rate);p.G+=income;atoms.append([p.id,'regular_income',income]);p.workers=4;p.temp=0;p.placements=0
    prev=list(self.order)
    priority=sorted(NAMES,key=lambda n:(self.p(n).VP,-self.p(n).action_order if self.r>1 else prev.index(n)))
    # Fixture policy: each priority holder selects the lowest unclaimed action-order number.
    self.order=priority
    for i,n in enumerate(priority):self.p(n).action_order=i+1
    self.occupied={};self.turn_i=0;self.phase='actions';self.record(None,'ROUND_START',before,atoms,boundary='income completed; order chosen; workers prepared')
 def pay(self,amount,rate):return amount if rate==100 else (amount+1)//2 if rate==50 else 0
 def avail(self,n):return self.p(n).workers+self.p(n).temp
 def require_turn(self,n):
    if self.ended or self.phase!='actions' or self.current()!=n:raise Illegal('not current legal active player')
 def advance(self,n):
    self.turn_i=(self.order.index(n)+1)%4
 def consume(self,p):
    if p.workers>0:p.workers-=1
    elif p.temp>0:p.temp-=1
    else:raise Illegal('no worker')
    p.placements+=1
 def oil_cost(self,b):
    if b<=20:return 0
    if b<=40:return 2
    if b<=60:return 5
    if b<=80:return 9
    if b<=100:return 14
    if b<=120:return 20
    return 25
 def purchase(self,n,count=1,boundary='action_before'):
    self.require_turn(n);before=self.snap();p=self.p(n)
    price=max(8,20-p.D-(2 if n=='N01' else 0));cost=price*count
    if count<1 or boundary not in ('action_before','action_after','between_completed_atoms') or (boundary=='between_completed_atoms') != self.atom_window or p.G<cost:
      self.record(n,'PURCHASE_OIL',before,legality=False,reason='invalid boundary, count or insufficient G');return False
    p.G-=cost;p.O+=count;self.U+=3*count;self.U_created+=3*count;self.refresh();self.record(n,'PURCHASE_OIL',before,[["G",-cost],["O",count],["U",3*count]],boundary=boundary);self.check_win(n);return True
 def tech_unlock(self,n,choice=None):
    p=self.p(n);effects=[];choice=choice or {}
    guard=0
    while True:
      pending=next((t for t,th in enumerate(THRESHOLDS,1) if p.R>=th and not any(x.startswith('T'+str(t)+'-') for x in p.claimed)),None)
      if pending is None:break
      available=[v for v in TECH[pending] if v[0] not in self.tech_owners]
      if not available:raise Blocked('no remaining card at stage '+str(pending))
      selected=choice.get(pending,available[0][0]);card=next((c for c in available if c[0]==selected),None)
      if card is None:raise Illegal('invalid tech selection '+selected)
      cid,target,amount=card;self.tech_owners[cid]=n;p.claimed.append(cid);effects.append(['CLAIM',cid]);self.apply_target(p,target,amount,tech=True);effects.append([target,amount]);guard+=1
      if guard>5:raise Blocked('tech unlock recursion')
    if p.R>=320 and self.tx_owner is None:self.tx_owner=n;effects.append(['TX-01_CLAIM',n])
    return effects
 def apply_target(self,p,t,amount,tech=False,political=False):
    if t=='G':p.G+=amount if tech or not political else self.pay(amount,p.rate)
    elif t=='O':p.O+=amount
    elif t=='Q':p.Q+=amount
    elif t=='D':p.D+=amount
    elif t=='R':p.R+=amount
    elif t=='VP':p.VP+=amount
    elif t=='S':p.S+=amount
    elif t=='B':p.B+=amount
    elif t=='P':p.P=min(100,p.P+amount+(4 if p.id=='N02' and political else 0))
    elif t=='W':p.temp+=amount;p.tech_worker_grants+=amount
    elif t=='PVP':p.VP+=p.P//10
    else:raise Blocked('unapproved target '+t)
    self.refresh()
 def place(self,n,action,tech_choices=None,boundary_hook=None):
    self.require_turn(n);before=self.snap();p=self.p(n);atoms=[]
    if action=='MARKET-TAKEOVER':return self.record(n,action,before,legality=False,reason='SKIP DEC075: action excluded from legal_actions')
    if action not in GENERAL and action not in BASICS and action not in SPECIALS and action not in ('REINFORCE-A','REINFORCE-B') and not action.startswith('NU-'):
      return self.record(n,action,before,legality=False,reason='unknown action')
    if action in GENERAL and action in self.occupied or action in SPECIALS and (action in self.occupied or action in self.closed) or action.startswith('REINFORCE-') and action in self.occupied or action in SPECIALS and action in self.closed:
      return self.record(n,action,before,legality=False,reason='occupied or permanently closed')
    if action in ('TECH-INNOV','POL-SPECIAL') and self.r<4 or action=='MIL-VICTORY' and self.r<4:
      return self.record(n,action,before,legality=False,reason='not open before round 4')
    if action=='POL-H' and self.r<4:return self.record(n,action,before,legality=False,reason='POL-H not open until round 4')
    if action.startswith('NU-'):
      owner={'NU-01':'N01','NU-02':'N01','NU-03':'N02','NU-04':'N02','NU-05':'N03','NU-06':'N03','NU-07':'N04','NU-08':'N04'}.get(action)
      if owner!=n or action in p.used or action=='NU-04' and p.P<65 or action=='NU-08' and p.R<155:
        return self.record(n,action,before,legality=False,reason='NU owner/used/condition')
    if action in GENERAL and p.G<GENERAL[action][0]:return self.record(n,action,before,legality=False,reason='insufficient prepayment')
    if action in GENERAL and action=='POL-H' and self.r<4:return self.record(n,action,before,legality=False,reason='political premium locked')
    self.consume(p)
    if action in GENERAL:
      self.occupied[action]=n;cost,target,amount,pdelta=GENERAL[action];p.G-=cost
      if cost:atoms.append(['G_PREPAY',-cost])
      if pdelta:
       p.P=max(0,p.P+pdelta);atoms.append(['P_FIRST',pdelta]);self.check_win(n)
       if not self.ended and boundary_hook is not None:
        self.atom_window=True
        try:boundary_hook(self,n,'after_P_atom')
        finally:self.atom_window=False
      if not self.ended:
        if target=='R' and n=='N04':amount+=3
        self.apply_target(p,target,amount,political=target=='P' or target=='G' and action.startswith('ECON'))
        atoms.append([target,amount if target!='G' or not action.startswith('ECON') else self.pay(amount,p.rate)])
        if target=='R':atoms.extend(self.tech_unlock(n,tech_choices))
    elif action in BASICS:
      target,amount=BASICS[action];amount+=3 if n=='N04' and target=='R' else 0
      self.apply_target(p,target,amount,political=target in ('G','P'));atoms.append([target,amount]);
      if target=='R':atoms.extend(self.tech_unlock(n,tech_choices))
    elif action.startswith('NU-'):
      p.used.append(action);target,amount={'NU-01':('G',75),'NU-02':('Q',18),'NU-03':('P',25),'NU-04':('VP',12),'NU-05':('O',6),'NU-06':('S',12),'NU-07':('R',28),'NU-08':('VP',16)}[action]
      self.apply_target(p,target,amount,tech=action=='NU-01');atoms.append([target,amount])
      if target=='R':atoms.extend(self.tech_unlock(n,tech_choices))
    elif action.startswith('REINFORCE-'):
      self.occupied[action]=n;p.temp+=2;atoms.append(['TEMP_WORKERS',2])
      if action=='REINFORCE-A':p.O+=1;atoms.append(['O_DIRECT',1]);self.refresh()
    else:self.occupied[action]=n;atoms.append(['RESERVE',action])
    self.refresh();self.record(n,action,before,atoms,boundary='complete legal atoms; next player turn');
    if not self.ended:self.check_win(n)
    self.advance(n);return True
 def approve(self,n,action):
    self.require_turn(n);before=self.snap();p=self.p(n)
    if self.occupied.get(action)!=n or action in self.closed:return self.record(n,'APPROVE_'+action,before,legality=False,reason='not reserved or already closed')
    if action=='ECON-GROWTH':ok=p.Q>=100 and p.G>=100 and p.O>=3;g,o,vp=100,3,24
    elif action=='TECH-INNOV':ok=self.r>=4 and p.R>=155 and p.G>=80;g,o,vp=80,0,20
    elif action=='POL-SPECIAL':ok=self.r>=4 and p.P>=80 and p.G>=90;g,o,vp=90,0,24
    else:return self.record(n,'APPROVE_'+action,before,legality=False,reason='not manually approvable')
    if not ok:return self.record(n,'APPROVE_'+action,before,legality=False,reason='threshold/cost unmet')
    p.G-=g;p.O-=o;p.VP+=vp;self.closed.add(action);self.refresh();self.record(n,'APPROVE_'+action,before,[['G',-g],['O',-o],['VP',vp],['CLOSE',action]],boundary='single approved achievement atom');self.check_win(n);return True
 def check_win(self,n):
    if self.ended or self.r<4 or self.occupied.get('MIL-VICTORY')!=n:return False
    p=self.p(n)
    if p.M>=125 and p.M>sum(x.M for x in self.players.values() if x.id!=n) and p.O>=self.oil_cost(p.B):
      before=self.snap();self.ended='MILITARY';discard=self.U;self.U_destroyed+=discard;self.U=0;self.phase='ended';self.record(n,'MILITARY_AUTO_END',before,[['U_DESTROY',discard]],boundary='self completed atom',branch='MILITARY');return True
    return False
 def settle_round(self):
    if self.ended:raise Illegal('military ended')
    if self.phase!='actions' or any(self.avail(n)>0 for n in NAMES):raise Illegal('workers still unplaced')
    before=self.snap();atoms=[]
    for p in self.players.values():
      old=p.B;maint=self.oil_cost(p.B)
      if maint>p.O:
        # candidate plateau boundary and current B; no 120 hard cap
        p.B=max(b for b in [0,20,40,60,80,100,120,old] if b<=old and self.oil_cost(b)<=p.O);maint=self.oil_cost(p.B)
      p.O-=maint;p.oil_spent+=maint;atoms.append([p.id,'UPKEEP',old,p.B,maint])
    self.refresh()
    maxM=max(p.M for p in self.players.values());leaders=[p for p in self.players.values() if p.M==maxM]
    if self.U:
      if len(leaders)==1:
        val=self.U;leaders[0].G+=val;self.U_paid+=val;atoms.append(['U_PAID',leaders[0].id,val]);self.U=0
      elif self.r==6:
        self.U_destroyed+=self.U;atoms.append(['U_DESTROY_TIE',self.U]);self.U=0
      else:self.U_carried+=self.U;atoms.append(['U_CARRIED',self.U])
    self.occupied={}
    for p in self.players.values():
      p.temp=0;p.P=max(0,p.P-10)
      if p.P<=15:p.VP-=10;p.rate=0;atoms.append([p.id,'RIOT',-10])
      elif p.P<=30:p.VP-=4;p.rate=50;atoms.append([p.id,'CAUTION',-4])
      else:p.rate=100
    self.phase='between_rounds';self.record(None,'ROUND_END',before,atoms,boundary='DEC109 complete through political step')
    if self.r==6:self.finalize()
 def finalize(self):
    before=self.snap();atoms=[];self.refresh()
    # NOTE: no other unspecified 'field final scoring' is invented; only approved NF/NO/political/TX.
    political=sorted(self.players.values(),key=lambda p:-p.P)
    p_vps=[20,12,6,0]
    for p in political:
      indices=[i for i,x in enumerate(political) if x.P==p.P];award=p_vps[max(indices)];p.VP+=award;p.final_breakdown['POL_FINAL']=award;atoms.append([p.id,'POL_FINAL',award])
    for n,p in self.players.items():
      nf={'N01':p.Q>=100,'N02':p.P>=70,'N03':p.M>=100,'N04':p.R>=235}[n]
      nv=20 if nf else 0;p.VP+=nv;p.final_breakdown['NF']=nv;atoms.append([n,'NF',nv])
      no=p.objective
      cond={'NO-01':p.Q>=75,'NO-02':p.P>=45,'NO-03':p.M>=55,'NO-04':p.R>=90,'NO-05':p.Q>=115 and n=='N01','NO-06':p.P>=80 and n=='N02','NO-07':p.M>=115 and n=='N03','NO-08':p.R>=320 and n=='N04'}[no]
      nv=(10 if int(no[-2:])<=4 else 25) if cond else 0;p.VP+=nv;p.final_breakdown['NO']=nv;atoms.append([n,'NO',nv])
      tx=math.floor(.20*p.R) if self.tx_owner==n else 0;p.VP+=tx;p.final_breakdown['TX']=tx;atoms.append([n,'TX',tx])
    self.phase='ended';self.ended='NORMAL';self.record(None,'FINAL_6R',before,atoms,boundary='normal 6R only',branch='NORMAL')
 def legal_actions(self,n):
    p=self.p(n);actions=list(BASICS)
    actions +=[a for a,v in GENERAL.items() if a not in self.occupied and p.G>=v[0] and not (a=='POL-H' and self.r<4)]
    actions +=[a for a in SPECIALS if a not in self.occupied and a not in self.closed and (a not in ('POL-SPECIAL','TECH-INNOV','MIL-VICTORY') or self.r>=4)]
    actions +=[a for a in ('REINFORCE-A','REINFORCE-B') if a not in self.occupied]
    actions +=[a for a in ('NU-01','NU-02','NU-03','NU-04','NU-05','NU-06','NU-07','NU-08') if a not in p.used and {'NU-01':'N01','NU-02':'N01','NU-03':'N02','NU-04':'N02','NU-05':'N03','NU-06':'N03','NU-07':'N04','NU-08':'N04'}[a]==n and (a!='NU-04' or p.P>=65) and (a!='NU-08' or p.R>=155)]
    return actions

def fixture(seed=16420261117):
 g=Game(seed,game_id='case');g.r=4;g.phase='actions';g.order=NAMES[:];g.turn_i=0
 return g

def turn(g,n):
 g.order=[n]+[x for x in NAMES if x!=n];g.turn_i=0

def run_case(i,seed=16420261117):
 g=fixture(seed);a=g.p('N01');b=g.p('N02');c=g.p('N03');d=g.p('N04');obs={};expect='';status='PASS'
 def ok(cond,msg):
  if not cond:raise AssertionError(msg)
 def state(p):return {'G':p.G,'O':p.O,'B':p.B,'S':p.S,'C':p.C,'M':p.M,'P':p.P,'R':p.R,'Q':p.Q,'VP':p.VP,'W':p.workers,'temp':p.temp,'U':g.U}
 if i==1:
  a.G=18;a.O=0;g.purchase('N01');obs=state(a);ok((a.G,a.O,g.U)==(0,1,3),'N01 rate');expect='G-18 O+1 U+3'
 elif i==2:
  a.G=8;a.D=20;g.purchase('N01');obs=state(a);ok((a.G,a.O,g.U)==(0,3,3),'floor8');expect='G-8 O+1 U+3'
 elif i==3:
  turn(g,'N02');b.G=40;b.O=0;g.purchase('N02',2);obs=state(b);ok((b.G,b.O,g.U)==(0,2,6),'purchase2');expect='G-40 O+2 U+6'
 elif i==4:
  a.G=7;a.D=20;before=g.snap();g.purchase('N01');obs={'zero_change':g.snap()==before};ok(obs['zero_change'],'insufficient purchase changed state');expect='insufficient G => zero state change'
 elif i in (5,6):
  n='N01' if i==5 else 'N03';turn(g,n);p=g.p(n)
  if i==6:p.O=7;g.refresh()
  before=(p.O,p.M,g.U);g.place(n,'REINFORCE-A');obs={'before':before,'after':state(p)}
  ok(p.O==before[0]+1 and p.temp==2 and p.workers==3 and g.U==0 and (i!=6 or p.C==6),'reinforcement A');expect='worker -1, Wtemp+2, O+1, U+0; N03 C activates on O8'
 elif i==7:
  turn(g,'N03');c.O=8;g.refresh();g.place('N03','NU-05');obs=state(c);ok((c.O,c.C,g.U)==(14,6,0),'NU05');expect='O14, C6 unchanged, U0'
 elif i in (8,30):
  n='N03' if i==8 else 'N01';turn(g,n);p=g.p(n);p.Q=100;p.G=100;p.O=8 if i==8 else 3;g.refresh();g.place(n,'ECON-GROWTH');turn(g,n);g.approve(n,'ECON-GROWTH');obs=state(p)|{'closed':'ECON-GROWTH' in g.closed};ok((p.G,p.O,p.VP,g.U)==(0,5 if i==8 else 0,p.initial_vp+24,0) and 'ECON-GROWTH' in g.closed,'growth');expect='G-100 O-3 VP+24 permanently closed; N03 C off when O5'
 elif i in (9,10):
  turn(g,'N04');d.R=18 if i==9 else 37;g.place('N04','TECH-F',tech_choices={1:'T1-01'});obs=state(d)|{'claimed':d.claimed};ok(d.R==(28 if i==9 else 47) and (i==9 or len(d.claimed)==1),'N04 research');expect='R+10, threshold40 first card once if crossed'
 elif i==11:
  turn(g,'N04');d.R=292;g.place('N04','NU-07',tech_choices={1:'T1-01',2:'T2-01',3:'T3-01',4:'T4-01'});obs={'R':d.R,'claimed':d.claimed,'tx_owner':g.tx_owner,'VP':d.VP};ok(d.R==320 and g.tx_owner=='N04' and len(d.claimed)==4,'NU07/TX');expect='R320, stages 1-4 claimed in sequence, TX N04; no immediate TX VP'
 elif i==12:
  g.tx_owner='N04';d.R=320;g.r=6;g.phase='between_rounds';g.finalize();obs={'TX_N04':d.final_breakdown['TX'],'TX_others':[g.p(n).final_breakdown['TX'] for n in NAMES[:3]]};ok(obs=={'TX_N04':64,'TX_others':[0,0,0]},'TX 0.20');expect='TX64 only N04, S8 original 0.10 immutable'
 elif i==13:
  turn(g,'N01');g.place('N01','REINFORCE-A');turn(g,'N01');g.place('N01','REINFORCE-B');obs=state(a);ok(a.placements==2 and a.workers+a.temp==6 and a.O==3,'both reinforcements');expect='2 placements + 6 workers remaining = 8 total, A O+1 once'
 elif i==14:
  turn(g,'N01');a.R=90;a.claimed=['T1-01'];g.tech_owners['T1-01']='N01';g.place('N01','TECH-F',tech_choices={2:'T2-04'});obs={'worker_temp':a.temp,'claimed':a.claimed,'placements':a.placements,'current':g.current()};ok(a.temp==1 and a.placements==1 and g.current()!='N01','tech worker next turn');expect='one temp granted without immediate consecutive action'
 elif i==15:
  turn(g,'N01');a.rate=0;a.G=0;b.rate=0;b.G=0;g.place('N01','NU-01');obs={'N01_G':a.G,'N02_G':b.G,'N02_NU01_in_actions':'NU-01' in g.legal_actions('N02')};ok(obs=={'N01_G':75,'N02_G':0,'N02_NU01_in_actions':False},'NU01 protection');expect='owner N01 +75 G protected; N02 cannot use'
 elif i==16:
  a.rate=50;a.G=0;a.P=31;g.place('N01','ECON-H-CASH');obs=state(a);ok((a.P,a.G,a.rate)==(23,50,50),'locked rate');expect='P31->23, G+50 locked rate50'
 elif i==17:
  turn(g,'N03');c.B=115;c.G=55;c.O=25;g.refresh();g.place('N03','MIL-M-B1');obs=state(c)|{'upkeep':g.oil_cost(c.B)};ok((c.B,c.G,c.O,obs['upkeep'])==(125,0,25,25),'prepay and B');expect='G-55 P-6 B+10 no immediate O debit, upkeep25'
 elif i in (18,19,20):
  c.B={18:200,19:121,20:140}[i];c.O={18:19,19:24,20:25}[i];g.refresh()
  for p in g.players.values():p.workers=0;p.temp=0
  g.r=4;g.settle_round();obs=state(c);want={18:(100,5),19:(120,4),20:(140,0)}[i];ok((c.B,c.O)==want,'upper upkeep');expect=f'B{want[0]} O{want[1]} after upkeep'
 elif i in (21,22,23,24):
  for p in g.players.values():p.workers=0;p.temp=0;p.B=15;p.O=2;p.S=0
  a.B=30 if i==24 else 15;b.B=25 if i==24 else (21 if i==21 else 15)
  if i==24:a.O=0;b.O=2 # pre leader A30 > B25, post A20 < B25
  g.U=3 if i==21 else 12;g.U_created=g.U;g.r=6 if i in (23,24) else 5;g.refresh()
  if i==21:b.S=10
  g.refresh();g.settle_round();obs={'U':g.U,'paid':g.U_paid,'destroyed':g.U_destroyed,'A_G':a.G,'B_G':b.G,'A_M':a.M,'B_M':b.M}
  ok((i==21 and g.U_paid==3 and g.U==0) or (i==22 and g.U==12 and g.U_paid==0) or (i==23 and g.U_destroyed==12 and g.U==0) or (i==24 and g.U_paid==12 and b.M>a.M),'U settle');expect='after-upkeep unique M receives U; tie carries 1-5R or destroys R6'
 elif i in (25,26,27):
  g.r=3 if i==27 else 5 if i==25 else 4;turn(g,'N03');c.B=121;c.S=9;c.O=25
  for n in NAMES:
   if n!='N03':g.p(n).B=5;g.p(n).S=0
  g.refresh();g.U=12;g.U_created=12
  if i!=26:g.occupied['MIL-VICTORY']='N03'
  beforeO=c.O;g.check_win('N03');obs={'ended':g.ended,'O':c.O,'U':g.U,'U_destroyed':g.U_destroyed};ok((i==25 and g.ended=='MILITARY' and c.O==beforeO and g.U_destroyed==12) or (i!=25 and g.ended is None),'military branch');expect='only 4-6R own win-space + M dominance + T125 + O25 auto-ends; U destroys'
 elif i==28:
  turn(g,'N04');d.R=155;d.G=80;g.place('N04','TECH-INNOV');turn(g,'N04');g.approve('N04','TECH-INNOV');obs=state(d)|{'closed':sorted(g.closed)};ok(d.G==0 and d.R==155 and d.VP==d.initial_vp+20 and 'TECH-INNOV' in g.closed,'innovation');expect='4R R155 G-80 VP+20 closed R nonconsumed'
 elif i==29:
  turn(g,'N04');g.r=3;d.R=235;d.G=200;before=g.snap();g.place('N04','TECH-INNOV');obs={'zero_change':g.snap()==before};ok(obs['zero_change'],'early tech special');expect='R3 TECH-INNOV unavailable, zero state change'
 elif i in (31,32):
  status='SKIP';obs={'action_enabled':False,'market_owner':g.market_owner,'executed':False};expect='DEC075 acquisition success and cost deliberately SKIP'
 elif i==33:
  status='BLOCKED';obs={'market_owner':g.market_owner,'injection_executed':False};expect='hypothetical owner injection forbidden by DEC163 A'
 elif i==34:
  match=run_match(seed,mode='normal',game_id='case34');obs={'rounds':match.r,'ended':match.ended,'players':len(match.players),'placements':sum(p.placements for p in match.players.values()),'event_count':len(match.events)}
  ok(match.r==6 and match.ended=='NORMAL' and len(match.players)==4,'6R case34');expect='4N x6R legal finished run, takeover excluded';g=match
 elif i==35:
  turn(g,'N03');c.VP=44;c.B=125;c.O=25;g.occupied['MIL-VICTORY']='N03'
  for n in NAMES:
   if n!='N03':g.p(n).B=5
  g.U=9;g.U_created=9;g.refresh();g.check_win('N03');obs={'VP':c.VP,'ended':g.ended,'U':g.U,'final_events':[e['action'] for e in g.events if e['action']=='FINAL_6R']};ok(g.ended=='MILITARY' and c.VP==44 and g.U==0 and not obs['final_events'],'instant VP conserved');expect='VP44 retained, no final awards, U destroyed'
 elif i==36:
  h=Game(seed,draft=['N03','N01','N04','N02'],objectives={'N03':'NO-07','N01':'NO-01','N04':'NO-08','N02':'NO-02'});obs={n:(h.p(n).draft_order,h.p(n).initial_vp) for n in NAMES};ok(obs=={'N01':(2,12),'N02':(4,16),'N03':(1,0),'N04':(3,4)},'draft');expect='hard:0 + bonus; easy:10 + bonus; no nation-based fixed VP';g=h
 elif i==37:
  a.P=b.P=80;c.P=60;d.P=40;g.r=6;g.phase='between_rounds';g.finalize();obs={n:g.p(n).final_breakdown['POL_FINAL'] for n in NAMES};ok(obs=={'N01':12,'N02':12,'N03':6,'N04':0},'joint rank');expect='tied first receive second rank 12 each'
 elif i==38:
  turn(g,'N02');b.P=90;g.place('N02','NU-03');obs=state(b);ok(b.P==100,'NU03 P cap');expect='P100, not N02 general +4'
 elif i==39:
  turn(g,'N03');c.B=121;c.S=5;c.O=8;g.refresh();g.place('N03','NU-06');obs=state(c)|{'upkeep':g.oil_cost(c.B)};ok((c.S,c.M,g.oil_cost(c.B))==(17,144,25),'NU06 S only');expect='S17 M144 B121 cost25'
 elif i==40:
  turn(g,'N04');d.R=38;d.G=75;d.P=50;g.place('N04','TECH-H',tech_choices={1:'T1-01'});obs={'P':d.P,'R':d.R,'claimed':d.claimed,'events':[e['action'] for e in g.events]};ok(d.P==42 and d.R==73 and d.claimed==['T1-01'] and 'PURCHASE_OIL' not in obs['events'],'tech atom');expect='P-8, research+35 N04, technology chain completes with no interleaved purchase'
 else:raise Blocked('unimplemented case '+str(i))
 return {'case_id':f'S11-163-{i:02d}','expected':expect,'observed':obs,'status':status,'seed':seed,'event_count':len(g.events)},g.events

def run_match(seed=16420261117,mode='normal',game_id='normal-6R'):
 """Scripted four-player agents, fixed deterministic policy; NOT a human game or win-rate sample.
 Economic/science/NU scripts exercise diverse rules; military script attempts lawful war win.
 Every active turn executes exactly one of legal_actions; no pass, no invented resources.
 """
 g=Game(seed,game_id=game_id)
 scripts={
 'N01':['NU-02','ECON-H-PROD','ECON-H-CASH','ECON-U-CASH','ECON-M-PROD','ECON-F','NU-01','ECON-F','ECON-F'],
 'N02':['POL-U','POL-M-FIX','POL-F','NU-03','POL-M-SCALE','POL-F','NU-04','POL-U','POL-F'],
 'N03':['NU-05','NU-06','MIL-M-B1','MIL-M-B2','MIL-U-O','MIL-H-S','MIL-F','MIL-F'],
 'N04':['TECH-H','TECH-U','TECH-M1','TECH-M2','NU-07','TECH-F','TECH-F','TECH-F','NU-08']}
 counters={n:0 for n in NAMES};last_round=0;guard=0
 war_plan={
  1:['REINFORCE-A','REINFORCE-B','NU-05','NU-06','MIL-U-O','ECON-H-CASH','ECON-U-CASH','ECON-F'],
  2:['REINFORCE-A','REINFORCE-B','MIL-U-O','ECON-H-CASH','ECON-U-CASH','ECON-F','POL-F','TECH-F'],
  3:['REINFORCE-A','REINFORCE-B','MIL-M-B1','MIL-M-B2','MIL-F','MIL-F','MIL-U-O','ECON-H-CASH'],
  4:['REINFORCE-A','REINFORCE-B','MIL-M-B1','MIL-M-B2','MIL-F','MIL-F','MIL-U-O','ECON-H-CASH'],
  5:['REINFORCE-A','REINFORCE-B','MIL-M-B1','MIL-M-B2','MIL-F','MIL-F','MIL-U-O','ECON-H-CASH'],
  6:['REINFORCE-A','REINFORCE-B','MIL-M-B1','MIL-M-B2','MIL-F','MIL-U-O','ECON-H-CASH','MIL-VICTORY']}
 for rnd in range(1,7):
  if g.ended:break
  g.start_round();round_actions=collections.Counter()
  while g.current() is not None and not g.ended:
   guard+=1
   if guard>350:raise Blocked('safety guard: >350 actions')
   n=g.current();p=g.p(n);idx=counters[n];counters[n]+=1
   if mode=='military':
     if n=='N03':
       action=war_plan[g.r][round_actions[n]]
       if action not in g.legal_actions(n):raise Blocked('military plan action unavailable '+str((g.r,round_actions[n],action,p.G,p.O)))
       if action=='MIL-VICTORY' and p.O<g.oil_cost(p.B):
         needed=g.oil_cost(p.B)-p.O
         if not g.purchase(n,needed):raise Blocked('oil purchase before military victory refused')
     else:
       action={'N01':'ECON-F','N02':'POL-F','N04':'TECH-F'}[n]
   else:
     candidates=[scripts[n][idx%len(scripts[n])]]
     legal=g.legal_actions(n)
     action=next((x for x in candidates if x in legal),None)
     if action is None:action={'N01':'ECON-F','N02':'POL-F','N03':'MIL-F','N04':'TECH-F'}[n]
   choice={1:'T1-04',2:'T2-04',3:'T3-04',4:'T4-04'} if n=='N04' else None
   g.place(n,action,tech_choices=choice);round_actions[n]+=1
   if g.ended:break
   if action=='ECON-GROWTH' and p.Q>=100 and p.G>=100 and p.O>=3:
     turn(g,n);g.approve(n,'ECON-GROWTH') # same legal boundary; restore turn progression below
   if action=='TECH-INNOV' and p.R>=155 and p.G>=80:
     turn(g,n);g.approve(n,'TECH-INNOV')
  if not g.ended:g.settle_round()
 return g

def main():
 arg=argparse.ArgumentParser();arg.add_argument('--out',default='.');arg.add_argument('--seed',type=int,default=16420261117);args=arg.parse_args();out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
 results=[];event_log=[]
 for i in range(1,41):
  try:
   result,events=run_case(i,args.seed+i);result['error']='';event_log.extend(events)
  except Exception as e:
   result={'case_id':f'S11-163-{i:02d}','expected':'see S11 source oracle','observed':None,'status':'FAIL','seed':args.seed+i,'event_count':0,'error':type(e).__name__+': '+str(e)}
  results.append(result)
 matches={}
 for mode in ('normal','military'):
  try:
   game=run_match(args.seed+100 if mode=='normal' else args.seed+200,mode,game_id=mode+'-game')
   matches[mode]={'status':'COMPLETE' if game.ended else 'NOT_COMPLETE','rounds':game.r,'ended':game.ended,'seed':game.seed,'events':len(game.events),'actions':sum(1 for e in game.events if e['action'] in GENERAL or e['action'] in BASICS or e['action'].startswith('NU-') or e['action'] in SPECIALS),'players':{n:{'VP':p.VP,'G':p.G,'O':p.O,'B':p.B,'S':p.S,'R':p.R,'Q':p.Q,'P':p.P,'M':p.M,'total_placed_ever':sum(1 for e in game.events if e['player']==n and (e['action'] in GENERAL or e['action'] in BASICS or e['action'] in SPECIALS or e['action'].startswith('REINFORCE-') or e['action'].startswith('NU-')) and e['legality']),'final_breakdown':p.final_breakdown} for n,p in game.players.items()},'U_created':game.U_created,'U_paid':game.U_paid,'U_destroyed':game.U_destroyed,'U_outstanding':game.U,'error':None}
   event_log.extend(game.events)
  except Exception as e:matches[mode]={'status':'BLOCKED','error':type(e).__name__+': '+str(e),'trace':traceback.format_exc()}
 with (out/'S12_CASE_RESULTS.csv').open('w',newline='',encoding='utf-8-sig') as f:
  writer=csv.DictWriter(f,fieldnames=['case_id','expected','observed','status','seed','event_count','error']);writer.writeheader()
  for row in results:writer.writerow({**row,'observed':json.dumps(row.get('observed'),ensure_ascii=False,sort_keys=True)})
 with (out/'S12_ACTUAL_EVENT_LOG.jsonl').open('w',encoding='utf8') as f:
  for event in event_log:f.write(json.dumps(event,ensure_ascii=False,sort_keys=True)+'\n')
 (out/'S12_EXECUTION_SUMMARY.json').write_text(json.dumps({'profile_id':PROFILE,'seed':args.seed,'cases':collections.Counter(r['status'] for r in results),'matches':matches,'event_log_lines':len(event_log),'trial_only':True,'human_play_count':0,'monte_carlo_count':0},ensure_ascii=False,indent=2),encoding='utf8')
 print(json.dumps({'cases':dict(collections.Counter(r['status'] for r in results)),'matches':matches,'event_log_lines':len(event_log)},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
