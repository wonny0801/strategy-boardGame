#!/usr/bin/env python3
"""DEC-164 A | S11-MPR-TRIAL-v0.6 | deterministic, source-derived restricted MPR.
No market takeover, no invented official numeric values; scripted choices are disclosed fixtures.
Run: python S12_EXECUTABLE_TEST_HARNESS.py --out ./S12_RUN --seed 16420261117
"""
import argparse,csv,json,random,copy,math,hashlib,collections,pathlib,traceback
from dataclasses import dataclass,field,asdict
PROFILE='S13-ENGINE-TRIAL-v0.1'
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


# S13 additive implementation. The S12 source is retained unchanged.
class S13Game(Game):
    """Approved S8--S11 numeric trial layers plus DEC165 acquisition overlay."""
    def __init__(self, seed=16520261118, game_id='s13', draft=None, objectives=None, historical=False):
        order = list(draft) if draft is not None else NAMES[:] 
        if draft is None: random.Random(seed).shuffle(order)
        self.historical=historical
        self.turn_phase='SETUP'
        self._pending_action=False
        self._actor=None
        self._choosing=False
        self._order_priority=[]
        self._order_remaining=[]
        self._order_choices={}
        self._game_provenance='S13 DEC165 trial, S8/S9/S10/S11 approved layers; no official numeric promotion'
        super().__init__(seed=seed, game_id=game_id, draft=order, objectives=objectives)
        self.draft_roll=order[:]
        self.record(None,'DRAFT',self.snap(),[['draft_order',order],['objectives', {n:self.p(n).objective for n in NAMES}]],boundary='seeded draft; choices are caller inputs')

    def snap(self):
        s=super().snap()
        s['turn_phase']=self.turn_phase
        s['pending_action']=self._pending_action
        s['market_takeover_enabled']=not self.historical
        return s

    def record(self,player,action,before,atoms=None,legality=True,reason='',boundary='',branch=None):
        e=super().record(player,action,before,atoms,legality,reason,boundary,branch)
        e['current_player']=self.current()
        e['turn_phase']=self.turn_phase
        e['decision_provenance']=self._game_provenance
        e['errors']=reason if not legality else None
        return e

    def start_round(self, order_choices=None):
        if self.ended or self.r>=6: raise Illegal('already ended')
        # Preflight all numbered selections before mutating the game or consuming the RNG.
        probe=self.rng.getstate()
        tie_order=NAMES[:];self.rng.shuffle(tie_order)
        self.rng.setstate(probe)
        next_round=self.r+1
        priority=sorted(NAMES,key=lambda n:(self.p(n).VP,-self.p(n).action_order if next_round>1 else tie_order.index(n)))
        requested=order_choices or {}
        if set(requested)-set(NAMES):raise Illegal('unknown action-order chooser')
        remaining=set(range(1,5));selections={}
        for n in priority:
            number=requested.get(n,min(remaining))
            if number not in remaining:raise Illegal('duplicate/unavailable action number '+str(number))
            remaining.remove(number);selections[n]=number
        before=self.snap();self.rng.shuffle(tie_order)
        self.r=next_round;self.phase='income';atoms=[]
        for p in self.players.values():
            payment=self.pay(p.Q,p.rate);p.G+=payment;atoms.append([p.id,'regular_income',payment]);p.workers=4;p.temp=0;p.placements=0
        for n,number in selections.items():self.p(n).action_order=number
        self.order=sorted(NAMES,key=lambda n:selections[n])
        self._order_priority=priority;self._order_choices=selections
        self.occupied={};self.turn_i=0;self.phase='actions';self.turn_phase='ACTION_BEFORE';self._pending_action=False;self._actor=None
        self.record(None,'ROUND_START',before,atoms+[['choice_priority',priority],['action_number_selections',selections],['turn_order',self.order]],boundary='income -> numbered choices -> prepare workers')

    def current(self):
        if self.phase=='actions' and self.turn_phase in ('ACTION_AFTER','BETWEEN_COMPLETED_ATOMS') and self._actor is not None:
            return self._actor
        return Game.current(self)

    def advance(self,n):
        # Called from S12 place() after the action effect atoms; DO NOT advance yet.
        self.turn_phase='ACTION_AFTER'

    def finish_action(self,n):
        self.require_turn(n)
        if not self._pending_action or self.turn_phase!='ACTION_AFTER':raise Illegal('cannot finish an action that is not complete')
        before=self.snap();self.turn_phase='ADVANCE';Game.advance(self,n)
        self._pending_action=False;self._actor=None;self.turn_phase='ACTION_BEFORE'
        self.record(n,'ADVANCE',before,boundary='completed action_after -> next legal player')
        return self.current()

    def place(self,n,action,tech_choices=None,boundary_hook=None):
        self.require_turn(n)
        if self._pending_action or self.turn_phase!='ACTION_BEFORE':raise Illegal('must finish prior action before next placement')
        before=self.snap();self._actor=n
        if action in ('MARKET-TAKEOVER','ECON-MARKET-TAKEOVER'):
            if self.historical:return self.record(n,action,before,legality=False,reason='SKIP historical DEC163 restricted takeover')
            if 'ECON-MARKET-TAKEOVER' in self.occupied or 'ECON-MARKET-TAKEOVER' in self.closed or self.market_owner is not None:
                return self.record(n,action,before,legality=False,reason='occupied/closed or owner exists')
            p=self.p(n);self.consume(p);self.occupied['ECON-MARKET-TAKEOVER']=n
            self.turn_phase='ACTION_AFTER';self._pending_action=True
            self.record(n,'ECON-MARKET-TAKEOVER',before,[['RESERVE','ECON-MARKET-TAKEOVER']],boundary='reserve; approval requires a separate legal self boundary')
            self.check_win(n);return True
        if action=='POL-H' and self.r>=4 and self.p(n).P<0:raise Illegal('impossible P')
        def wrapped(game,actor,position):
            old=self.turn_phase;self.turn_phase='BETWEEN_COMPLETED_ATOMS'
            try:
                if boundary_hook is not None:boundary_hook(game,actor,position)
            finally:self.turn_phase=old
        out=super().place(n,action,tech_choices=tech_choices,boundary_hook=wrapped)
        if out is True and not self.ended:
            self._pending_action=True
            self.turn_phase='ACTION_AFTER'
        return out

    def _boundary_allowed(self,n,boundary):
        if self.ended or self.phase!='actions' or self.current()!=n:return False
        if boundary=='action_before':return not self._pending_action and self.turn_phase=='ACTION_BEFORE'
        if boundary=='action_after':return self._pending_action and self.turn_phase=='ACTION_AFTER'
        if boundary=='between_completed_atoms':return self.atom_window and self.turn_phase=='BETWEEN_COMPLETED_ATOMS'
        return False

    def purchase(self,n,count=1,boundary=None):
        boundary=boundary or ('between_completed_atoms' if self.atom_window else 'action_after' if self._pending_action else 'action_before')
        if not self._boundary_allowed(n,boundary):
            self.record(n,'PURCHASE_OIL',self.snap(),legality=False,reason='illegal time window / foreign player / ended')
            return False
        return Game.purchase(self,n,count,boundary=boundary)

    def discard(self,n,resource,count,boundary=None):
        """DEC050 free discard; permitted only at action_before/action_after, never between atoms."""
        boundary=boundary or ('action_after' if self._pending_action else 'action_before')
        before=self.snap()
        if boundary not in ('action_before','action_after') or not self._boundary_allowed(n,boundary) or resource not in ('G','O') or not isinstance(count,int) or isinstance(count,bool) or count<1 or getattr(self.p(n),resource)<count:
            self.record(n,'DISCARD',before,legality=False,reason='resource/count/time boundary invalid')
            return False
        p=self.p(n);setattr(p,resource,getattr(p,resource)-count);self.refresh()
        self.record(n,'DISCARD',before,[[resource,-count]],boundary=boundary+'; free destruction, U unchanged')
        self.check_win(n)
        return True

    def approve(self,n,action,boundary=None):
        boundary=boundary or ('between_completed_atoms' if self.atom_window else 'action_after' if self._pending_action else 'action_before')
        if not self._boundary_allowed(n,boundary):
            self.record(n,'APPROVE_'+action,self.snap(),legality=False,reason='illegal boundary / foreign player / ended')
            return False
        if action in ('MARKET-TAKEOVER','ECON-MARKET-TAKEOVER'):
            before=self.snap();p=self.p(n)
            if self.historical or self.market_owner is not None or action in self.closed or 'ECON-MARKET-TAKEOVER' in self.closed or self.occupied.get('ECON-MARKET-TAKEOVER')!=n or p.B<60 or p.G<120:
                self.record(n,'APPROVE_ECON-MARKET-TAKEOVER',before,legality=False,reason='historical mode / reservation / B60 / G120 / prior owner')
                return False
            p.G-=120;p.VP+=20;self.market_owner=n;self.closed.add('ECON-MARKET-TAKEOVER')
            self.record(n,'APPROVE_ECON-MARKET-TAKEOVER',before,[['G',-120],['VP',20],['MARKET_OWNER',n]],boundary=boundary+'; atomic success, U unchanged')
            self.check_win(n);return True
        # Legacy approval is otherwise unchanged, but only a validated window can reach it.
        return Game.approve(self,n,action)

    def legal_actions(self,n):
        result=super().legal_actions(n)
        if not self.historical and self.market_owner is None and 'ECON-MARKET-TAKEOVER' not in self.occupied and 'ECON-MARKET-TAKEOVER' not in self.closed:
            result.append('ECON-MARKET-TAKEOVER')
        return result

    def settle_round(self):
        if self._pending_action:raise Illegal('last action_after must be explicitly finished')
        # preserve source DEC109 order, with market-owner priority in U payment
        if not self.market_owner:return Game.settle_round(self)
        if self.ended or self.phase!='actions' or any(self.avail(n)>0 for n in NAMES):raise Illegal('round not ready')
        before=self.snap();atoms=[]
        for p in self.players.values():
            old=p.B;maint=self.oil_cost(old)
            if maint>p.O:
                p.B=max(b for b in [0,20,40,60,80,100,120,old] if b<=old and self.oil_cost(b)<=p.O)
                maint=self.oil_cost(p.B)
            p.O-=maint;p.oil_spent+=maint;atoms.append([p.id,'UPKEEP',old,p.B,maint])
        self.refresh()
        if self.U:
            val=self.U;self.players[self.market_owner].G+=val;self.U_paid+=val;self.U=0;atoms.append(['U_PAID_MARKET_OWNER',self.market_owner,val])
        self.occupied={}
        for p in self.players.values():
            p.temp=0;p.P=max(0,p.P-10)
            if p.P<=15:p.VP-=10;p.rate=0;atoms.append([p.id,'RIOT',-10])
            elif p.P<=30:p.VP-=4;p.rate=50;atoms.append([p.id,'CAUTION',-4])
            else:p.rate=100
        self.phase='between_rounds';self.turn_phase='ROUND_END'
        self.record(None,'ROUND_END',before,atoms,boundary='DEC109 market owner after upkeep')
        if self.r==6:self.finalize()

    def invariant(self):
        if self.U_created != self.U_paid+self.U_destroyed+self.U:return False
        if any(p.O<0 or p.G<0 or not 0<=p.P<=100 for p in self.players.values()):return False
        if self.market_owner is not None and 'ECON-MARKET-TAKEOVER' not in self.closed:return False
        return True

def seeded_demo(seed=16520261118,mode='normal',market=False,game_id=None):
    """Scripted deterministic legal-game demonstration, not strategic AI or human play."""
    g=S13Game(seed,game_id or ('demo-'+mode),objectives={'N01':'NO-05','N02':'NO-02','N03':'NO-07','N04':'NO-08'})
    scripts={
      'N01':['NU-02','ECON-H-PROD','ECON-H-CASH','ECON-U-CASH','ECON-M-PROD','ECON-F','NU-01','ECON-F'],
      'N02':['POL-U','POL-M-FIX','POL-F','NU-03','POL-M-SCALE','POL-F','NU-04','POL-U'],
      'N03':['NU-05','NU-06','MIL-M-B1','MIL-M-B2','MIL-U-O','MIL-H-S','MIL-F','MIL-F'],
      'N04':['TECH-H','TECH-U','TECH-M1','TECH-M2','NU-07','TECH-F','TECH-F','TECH-F','NU-08']
    }
    counters={n:0 for n in NAMES};guard=0
    war_plan={
      1:['REINFORCE-A','REINFORCE-B','NU-05','NU-06','MIL-U-O','ECON-H-CASH','ECON-U-CASH','ECON-F'],
      2:['REINFORCE-A','REINFORCE-B','MIL-U-O','ECON-H-CASH','ECON-U-CASH','ECON-F','POL-F','TECH-F'],
      3:['REINFORCE-A','REINFORCE-B','MIL-M-B1','MIL-M-B2','MIL-F','MIL-F','MIL-U-O','ECON-H-CASH'],
      4:['REINFORCE-A','REINFORCE-B','MIL-M-B1','MIL-M-B2','MIL-F','MIL-F','MIL-U-O','ECON-H-CASH'],
      5:['REINFORCE-A','REINFORCE-B','MIL-M-B1','MIL-M-B2','MIL-F','MIL-F','MIL-U-O','ECON-H-CASH'],
      6:['REINFORCE-A','REINFORCE-B','MIL-M-B1','MIL-M-B2','MIL-F','MIL-U-O','ECON-H-CASH','MIL-VICTORY']
    }
    for rnd in range(1,7):
        if g.ended:break
        g.start_round();placed=collections.Counter()
        while g.current() is not None and not g.ended:
            guard+=1
            if guard>450:raise Blocked('loop safety guard')
            n=g.current();p=g.p(n);legal=g.legal_actions(n)
            if market and n=='N03' and g.market_owner is None and g.r>=3 and p.B>=60 and p.G>=120 and 'ECON-MARKET-TAKEOVER' in legal:
                action='ECON-MARKET-TAKEOVER'
            elif mode=='military' and n=='N03':
                planned=war_plan[g.r];action=planned[placed[n]] if placed[n]<len(planned) else 'MIL-F'
                if action not in legal:raise Blocked('military scripted step unavailable '+str((g.r,placed[n],action,p.G,p.O)))
                if action=='MIL-VICTORY' and p.O<g.oil_cost(p.B):
                    if not g.purchase(n,g.oil_cost(p.B)-p.O):raise Blocked('cannot purchase military upkeep oil')
            elif mode=='military':action={'N01':'ECON-F','N02':'POL-F','N04':'TECH-F'}[n]
            else:
                planned=scripts[n][counters[n]%len(scripts[n])];action=planned if planned in legal else {'N01':'ECON-F','N02':'POL-F','N03':'MIL-F','N04':'TECH-F'}[n]
            counters[n]+=1;placed[n]+=1
            choice={1:'T1-04',2:'T2-04',3:'T3-04',4:'T4-04'} if n=='N04' else None
            result=g.place(n,action,tech_choices=choice)
            if result is not True:raise Blocked('legal action rejected '+str((n,action)))
            if not g.ended:
                if action=='ECON-MARKET-TAKEOVER':
                    if not g.approve(n,action):raise Blocked('market approval failed')
                g.finish_action(n)
            if not g.invariant():raise AssertionError('invariant mismatch')
        if not g.ended:g.settle_round()
    return g

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--seed',type=int,default=16520261118);parser.add_argument('--mode',choices=['normal','military'],default='normal');parser.add_argument('--market',action='store_true')
    args=parser.parse_args();g=seeded_demo(args.seed,args.mode,args.market)
    print(json.dumps({'ended':g.ended,'round':g.r,'market_owner':g.market_owner,'events':len(g.events),'U':g.U,'invariant':g.invariant()},ensure_ascii=False))
