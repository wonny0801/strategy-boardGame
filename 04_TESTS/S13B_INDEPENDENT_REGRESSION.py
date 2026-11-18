#!/usr/bin/env python3
"""S13B executable independent assertions. Historical oracle expectations are transcribed from
S12_CASE_RESULTS_WITH_ORACLES.csv, not by executing the historical turn() helper.
Isolated fixtures are explicitly distinct from four-country legal playthroughs.
"""
import csv,json,hashlib,collections,itertools,pathlib,traceback,random,math
from S13B_COMPLETE_RULE_ENGINE import S13Game,Illegal,Blocked,NAMES,seeded_demo
ROOT=pathlib.Path(__file__).resolve().parent
SEED=16520261318
OUT=ROOT
ROWS=[];EVENTS=[];GAMES={}
FIELDS=['case_id','suite','expected','observed','status','seed','fixture_type','error']
HIST=list(csv.DictReader(open(ROOT/'S12_CASE_RESULTS_WITH_ORACLES.csv',encoding='utf-8-sig')))
assert len(HIST)==40

def fixture(seed,who='N01',rnd=4,historical=True):
    g=S13Game(seed,'unit-'+str(seed),draft=['N01','N02','N03','N04'],objectives={'N01':'NO-01','N02':'NO-02','N03':'NO-07','N04':'NO-08'},historical=historical)
    # Unit state injection disclosed; NEVER a completed four-country match.
    g.r=rnd;g.phase='actions';g.order=[who]+[n for n in NAMES if n!=who];g.turn_i=0;g.turn_phase='ACTION_BEFORE'
    return g

def action(g,n,a,**kw):
    result=g.place(n,a,**kw)
    assert result is True, (n,a,result)
    return result

def circle(g,n):
    """Advance by LEGAL placement/finish from each other actor, not by forcing turn()."""
    g.finish_action(n)
    for _ in range(3):
        who=g.current();assert who is not None and who!=n
        action(g,who,{'N01':'ECON-F','N02':'POL-F','N03':'MIL-F','N04':'TECH-F'}[who]);g.finish_action(who)
    assert g.current()==n

def end_fixture(g,rnd=None):
    if rnd is not None:g.r=rnd
    for p in g.players.values():p.workers=p.temp=0
    g.settle_round()

def verify(cid,expected,fn,seed,kind='isolated-unit',skip=None):
    if skip:
        ROWS.append(dict(case_id=cid,suite='historical-S11-ported',expected=expected,observed={'historical_policy':skip},status=skip,seed=seed,fixture_type='historical-preserved',error=''))
        return
    try:
        val,g=fn(seed)
        good=bool(val.pop('assertion',False))
        ROWS.append(dict(case_id=cid,suite='historical-S11-ported',expected=expected,observed=val,status='PASS' if good else 'FAIL',seed=seed,fixture_type=kind,error='' if good else 'oracle mismatch'))
        EVENTS.extend(g.events)
    except Exception as exc:
        ROWS.append(dict(case_id=cid,suite='historical-S11-ported',expected=expected,observed={},status='FAIL',seed=seed,fixture_type=kind,error=repr(exc)+'\n'+traceback.format_exc(limit=2)))

def result(g,cond,**kw):
    return dict(assertion=bool(cond),**kw),g

def historical(i,seed):
    n='N03' if i in (6,7,8,17,25,26,27,35,39) else 'N04' if i in (9,10,11,28,29,38 if False else 40) else 'N02' if i in (3,38) else 'N01'
    g=fixture(seed,n,rnd=3 if i in (27,29) else 4);p=g.p(n);a=g.p('N01');b=g.p('N02');c=g.p('N03');d=g.p('N04')
    if i in (1,2,3,4):
        if i==1:a.G=18;a.O=0
        if i==2:a.G=8;a.D=20
        if i==3:b.G=40;b.O=0
        if i==4:a.G=7;a.D=20
        before=g.snap();ok=g.purchase(n,2 if i==3 else 1)
        wanted={1:(0,1,3),2:(0,3,3),3:(0,2,6)}
        return result(g, (not ok and before==g.snap()) if i==4 else ok and (p.G,p.O,g.U)==wanted[i],G=p.G,O=p.O,U=g.U,accepted=ok)
    if i in (5,6):
        if i==6:c.O=7;g.refresh()
        old=p.O;action(g,n,'REINFORCE-A')
        return result(g,p.O==old+1 and p.temp==2 and p.workers==3 and g.U==0 and (i!=6 or p.C==6),O=p.O,C=p.C,temp=p.temp)
    if i==7:
        c.O=8;g.refresh();action(g,n,'NU-05');return result(g,(c.O,c.C,g.U)==(14,6,0),O=c.O,C=c.C,U=g.U)
    if i in (8,30):
        p.Q=100;p.G=100;p.O=8 if i==8 else 3;g.refresh();action(g,n,'ECON-GROWTH');ok=g.approve(n,'ECON-GROWTH')
        return result(g,ok is True and (p.G,p.O,p.VP,g.U)==(0,5 if i==8 else 0,p.initial_vp+24,0) and 'ECON-GROWTH' in g.closed,owner=n,G=p.G,O=p.O,VP=p.VP,C=p.C)
    if i in (9,10):
        d.R=18 if i==9 else 37;action(g,n,'TECH-F',tech_choices={1:'T1-01'})
        return result(g,d.R==(28 if i==9 else 47) and len(d.claimed)==(0 if i==9 else 1),R=d.R,claimed=d.claimed)
    if i==11:
        d.R=292;action(g,n,'NU-07',tech_choices={1:'T1-01',2:'T2-01',3:'T3-01',4:'T4-01'})
        return result(g,d.R==320 and g.tx_owner=='N04' and d.claimed==['T1-01','T2-01','T3-01','T4-01'],R=d.R,claimed=d.claimed,tx=g.tx_owner)
    if i==12:
        g.tx_owner='N04';d.R=320;g.r=6;g.phase='between_rounds';g.finalize()
        return result(g,d.final_breakdown['TX']==64 and all(g.p(x).final_breakdown['TX']==0 for x in NAMES[:3]),TX=d.final_breakdown['TX'])
    if i==13:
        action(g,'N01','REINFORCE-A');circle(g,'N01');action(g,'N01','REINFORCE-B')
        return result(g,a.placements==2 and a.workers+a.temp==6 and a.O==3,placements=a.placements,remaining=a.workers+a.temp)
    if i==14:
        a.R=90;a.claimed=['T1-01'];g.tech_owners['T1-01']='N01';action(g,n,'TECH-F',tech_choices={2:'T2-04'})
        return result(g,a.temp==1 and 'T2-04' in a.claimed and g.current()=='N01' and g.turn_phase=='ACTION_AFTER',temp=a.temp,phase=g.turn_phase)
    if i==15:
        a.rate=0;a.G=0;b.rate=0;b.G=0;action(g,n,'NU-01')
        return result(g,a.G==75 and b.G==0 and 'NU-01' not in g.legal_actions('N02'),G=a.G)
    if i==16:
        a.rate=50;a.G=0;a.P=31;action(g,n,'ECON-H-CASH');return result(g,(a.P,a.G,a.rate)==(23,50,50),P=a.P,G=a.G,rate=a.rate)
    if i==17:
        c.B=115;c.G=55;c.O=25;g.refresh();action(g,n,'MIL-M-B1');return result(g,(c.B,c.G,c.O,g.oil_cost(c.B))==(125,0,25,25),B=c.B,G=c.G,upkeep=g.oil_cost(c.B))
    if i in (18,19,20):
        c.B={18:200,19:121,20:140}[i];c.O={18:19,19:24,20:25}[i];g.refresh();end_fixture(g)
        return result(g,(c.B,c.O)=={18:(100,5),19:(120,4),20:(140,0)}[i],B=c.B,O=c.O)
    if i in (21,22,23,24):
        for q in g.players.values():q.B=15;q.O=2;q.S=0
        a.B=30 if i==24 else 15;b.B=25 if i==24 else 21 if i==21 else 15
        if i==24:a.O=0;b.O=2
        if i==21:b.S=10
        g.U=3 if i==21 else 12;g.U_created=g.U;g.refresh();end_fixture(g,6 if i in (23,24) else 5)
        cond={21:g.U_paid==3 and g.U==0,22:g.U==12 and g.U_paid==0,23:g.U_destroyed==12 and g.U==0,24:g.U_paid==12 and b.M>a.M}[i]
        return result(g,cond and g.invariant(),U=g.U,paid=g.U_paid,destroyed=g.U_destroyed,A_M=a.M,B_M=b.M)
    if i in (25,26,27):
        g.r=3 if i==27 else 5 if i==25 else 4;c.B=121;c.S=9;c.O=25
        for x in NAMES:
            if x!='N03':g.p(x).B=5;g.p(x).S=0
        g.refresh();g.U=12;g.U_created=12
        if i!=26:
            # Authorised isolated state fixture: reserved MIL-VICTORY; not a full match.
            g.occupied['MIL-VICTORY']='N03'
        before=c.O;g.check_win('N03')
        cond=(g.ended=='MILITARY' and c.O==before and g.U_destroyed==12) if i==25 else g.ended is None
        return result(g,cond,ended=g.ended,U=g.U,destroyed=g.U_destroyed)
    if i==28:
        d.R=155;d.G=80;action(g,n,'TECH-INNOV');ok=g.approve(n,'TECH-INNOV')
        return result(g,ok is True and d.G==0 and d.R==155 and d.VP==d.initial_vp+20 and 'TECH-INNOV' in g.closed,G=d.G,VP=d.VP)
    if i==29:
        d.R=235;d.G=200;before=g.snap();ret=g.place(n,'TECH-INNOV')
        return result(g,ret is not True and before==g.snap(),rejected=ret is not True)
    if i==34:
        h=seeded_demo(seed,mode='normal',market=False,game_id='hist34')
        return result(h,h.ended=='NORMAL' and h.r==6 and len(h.players)==4 and h.market_owner is None and all(e['action']!='ADVANCE' or e['legality'] for e in h.events),ended=h.ended,rounds=h.r,events=len(h.events))
    if i==35:
        c.VP=44;c.B=125;c.O=25;g.occupied['MIL-VICTORY']='N03'
        for x in NAMES:
            if x!='N03':g.p(x).B=5
        g.U=9;g.U_created=9;g.refresh();g.check_win('N03')
        return result(g,c.VP==44 and g.ended=='MILITARY' and g.U==0 and not any(e['action']=='FINAL_6R' for e in g.events),VP=c.VP,ended=g.ended)
    if i==36:
        h=S13Game(seed,draft=['N03','N01','N04','N02'],objectives={'N03':'NO-07','N01':'NO-01','N04':'NO-08','N02':'NO-02'})
        return result(h,{x:(h.p(x).draft_order,h.p(x).initial_vp) for x in NAMES}=={'N01':(2,12),'N02':(4,16),'N03':(1,0),'N04':(3,4)},draft=h.draft_roll)
    if i==37:
        a.P=b.P=80;c.P=60;d.P=40;g.r=6;g.phase='between_rounds';g.finalize()
        return result(g,{x:g.p(x).final_breakdown['POL_FINAL'] for x in NAMES}=={'N01':12,'N02':12,'N03':6,'N04':0},awards={x:g.p(x).final_breakdown['POL_FINAL'] for x in NAMES})
    if i==38:
        b.P=90;action(g,'N02','NU-03');return result(g,b.P==100,P=b.P)
    if i==39:
        c.B=121;c.S=5;c.O=8;g.refresh();action(g,'N03','NU-06')
        return result(g,(c.S,c.M,g.oil_cost(c.B))==(17,144,25),S=c.S,M=c.M)
    if i==40:
        d.R=38;d.G=75;d.P=50;action(g,'N04','TECH-H',tech_choices={1:'T1-01'})
        return result(g,d.P==42 and d.R==73 and d.claimed==['T1-01'] and not any(e['action']=='PURCHASE_OIL' for e in g.events),P=d.P,R=d.R,claimed=d.claimed)
    raise RuntimeError('not ported '+str(i))

# Distinct historical scope: original SKIPs and BLOCKED preserved; 37 now genuinely tested in S13 runtime.
for i,entry in enumerate(HIST,1):
    verify(entry['case_id'],entry['machine_expected']+' | '+entry['source_expected'],lambda s,i=i:historical(i,s),16420261117+i,'legal-actions-unit-or-integrated' if i==34 else 'isolated-unit', {31:'SKIP',32:'SKIP',33:'BLOCKED'}.get(i))

def extra(cid,expect,fn,kind='isolated-unit'):
    seed=SEED+len(ROWS)
    try:
        observed,g=fn(seed)
        valid=bool(observed.pop('assertion',False))
        ROWS.append(dict(case_id=cid,suite='S13B-coverage',expected=expect,observed=observed,status='PASS' if valid else 'FAIL',seed=seed,fixture_type=kind,error='' if valid else 'oracle mismatch'))
        if isinstance(g,list):
            for item in g:EVENTS.extend(item.events)
        else:EVENTS.extend(g.events)
    except Exception as exc:
        ROWS.append(dict(case_id=cid,suite='S13B-coverage',expected=expect,observed={},status='FAIL',seed=seed,fixture_type=kind,error=repr(exc)+'\n'+traceback.format_exc(limit=2)))

# All 24 actual draft permutations with independent VP computation and owner-exclusive hard goals.
for j,perm in enumerate(itertools.permutations(NAMES)):
    def draft_test(seed,perm=perm):
        h=S13Game(seed,draft=list(perm),objectives={'N01':'NO-01','N02':'NO-02','N03':'NO-07','N04':'NO-08'})
        expected={n: (10 if n in ('N01','N02') else 0)+2*perm.index(n) for n in NAMES}
        return result(h,h.draft_roll==list(perm) and {n:h.p(n).initial_vp for n in NAMES}==expected,order=h.draft_roll,initialVP=expected)
    extra('DRAFT-PERM-%02d'%(j+1),'one of 24 unique draft orders; difficulty VP + 2*(position-1)',draft_test)

def rejection(seed,mode):
    kwargs=dict(draft=NAMES[:],objectives={'N01':'NO-01','N02':'NO-01','N03':'NO-07','N04':'NO-08'} if mode=='dup' else {'N01':'NO-08','N02':'NO-02','N03':'NO-07','N04':'NO-04'})
    try:S13Game(seed,**kwargs);x=False
    except Illegal:x=True
    h=S13Game(seed);return result(h,x,rejected=x)
for k in ['dup','hard']:
    extra('DRAFT-REJECT-'+k,'duplicate easy goal or foreign hard goal forbidden',lambda s,k=k:rejection(s,k))

def order_check(seed,which):
    g=S13Game(seed,draft=NAMES[:],objectives={'N01':'NO-05','N02':'NO-06','N03':'NO-07','N04':'NO-08'})
    if which=='tie1':
        g.start_round(order_choices={'N01':4,'N02':3,'N03':2,'N04':1});v=g._order_priority
        return result(g,g.order==['N04','N03','N02','N01'] and len(v)==4 and len(set(v))==4,priority=v,selected=g._order_choices)
    if which=='tie2':
        g.start_round(order_choices={'N01':4,'N02':3,'N03':2,'N04':1});old={n:g.p(n).action_order for n in NAMES}
        for p in g.players.values():p.workers=0;p.temp=0
        g.settle_round();g.start_round()
        return result(g,g._order_priority==['N01','N02','N03','N04'] and all(g.p(n).action_order in (1,2,3,4) for n in NAMES),priority=g._order_priority,previous=old)
    if which=='illegal':
        before=g.snap()
        try:g.start_round(order_choices={'N01':1,'N02':1});ok=False
        except Illegal:ok=before==g.snap()
        return result(g,ok,no_mutation=ok)
    if which=='seed':
        a=S13Game(seed);b=S13Game(seed);c=S13Game(seed+1)
        a.start_round();b.start_round();c.start_round()
        obs,_=result(a,a.draft_roll==b.draft_roll and a._order_priority==b._order_priority and (a.draft_roll!=c.draft_roll or a._order_priority!=c._order_priority),a=a.draft_roll,b=b.draft_roll,c=c.draft_roll);return obs,[a,b,c]
for kind in ['tie1','tie2','illegal','seed']:extra('ACTION-ORDER-'+kind,'choice API, tie priority, atomic rejection, PRNG replay',lambda s,k=kind:order_check(s,k))

# Genuine 4-national first-claim card conflict using legal turns (no injected phase/order).
def competition(seed):
    g=S13Game(seed,objectives={'N01':'NO-01','N02':'NO-02','N03':'NO-07','N04':'NO-08'})
    steps=[]
    for rnd in range(1,4):
        g.start_round()
        while g.current() is not None:
            who=g.current();assert who
            action(g,who,'TECH-F');g.finish_action(who)
            steps.append((rnd,who))
            if len(steps)>70:raise AssertionError('four-country contest did not terminate')
        if all(any(c.startswith('T1-') for c in g.p(n).claimed) for n in NAMES):break
        g.settle_round()
    owners={k:v for k,v in g.tech_owners.items() if k.startswith('T1-')}
    return result(g,len(owners)==4 and len(set(owners.values()))==4 and set(owners)=={'T1-01','T1-02','T1-03','T1-04'},owners=owners,sequence=steps)
extra('TECH-FOUR-COUNTRY-LEGAL','4 players compete for unique tier-1 cards through ordinary turns',competition,'legal-four-player-partial')

# Proprietary S13 original 95 already separately rerun. Generate a legitimate normal 4-country match with owner.
def owner_normal(seed):
    g=S13Game(seed,'S13B-OWNER-NORMAL',objectives={'N01':'NO-01','N02':'NO-02','N03':'NO-07','N04':'NO-08'})
    acquisition=None;pre_u=None;post_u=None;owner_awards=[];owner_before_b=None;post_b_drop=False;post_purchase=False;prior_payout=0
    actions=0
    for rnd in range(1,7):
        g.start_round();steps=collections.Counter()
        while g.current() is not None and not g.ended:
            actions+=1
            if actions>240:raise Blocked('normal match loop guard')
            n=g.current();p=g.p(n)
            # N03 intentionally builds B via legal basic placements. Maintain oil with legal purchases.
            if n=='N03':
                choice='ECON-MARKET-TAKEOVER' if g.market_owner is None and p.B>=60 else 'MIL-F'
                if g.market_owner is not None:choice='MIL-F'
                # Before acquisition, create unpaid fees in this current action boundary.
                if choice=='ECON-MARKET-TAKEOVER':
                    if p.G<140:raise Blocked('not enough G for 1O and G120 takeover')
                    assert g.purchase(n,1);pre_u=g.U;prior_payout=g.U_paid
                # replenish oil on N03 last turn when gold available; no invented resource.
                if steps[n]>=3 and choice!='ECON-MARKET-TAKEOVER':
                    required=max(0,g.oil_cost(p.B+3)-p.O)
                    affordable=min(required,p.G//20)
                    if affordable:assert g.purchase(n,affordable)
            elif n=='N02':
                choice='POL-F'
                if g.market_owner is not None and not post_purchase:
                    before=g.U
                    assert g.purchase(n,1)
                    post_u=g.U-before;post_purchase=True
            elif n=='N01':choice='ECON-F'
            else:choice='TECH-F'
            if choice not in g.legal_actions(n):raise Blocked('not legal '+str((rnd,n,choice)))
            action(g,n,choice)
            steps[n]+=1
            if choice=='ECON-MARKET-TAKEOVER':
                before=(p.G,p.VP,g.U_created,g.U,g.U_paid)
                assert g.approve(n,choice)
                acquisition={'round':rnd,'player':n,'before':before,'after':(p.G,p.VP,g.U_created,g.U,g.U_paid),'outstanding_accepted':pre_u}
                owner_before_b=p.B
            g.finish_action(n)
            assert g.invariant(),(rnd,n,'after action')
        owner_g=g.p('N03').G
        u_before=g.U
        g.settle_round()
        if g.market_owner and u_before:
            owner_awards.append({'round':rnd,'U_before':u_before,'G_delta_at_settlement':g.p('N03').G-owner_g})
        if g.market_owner and g.p('N03').B<owner_before_b:post_b_drop=True
        assert g.invariant(),('round-end',rnd)
    passed=g.ended=='NORMAL' and g.r==6 and g.market_owner=='N03' and acquisition is not None and pre_u and acquisition['before'][2]==acquisition['after'][2] and acquisition['before'][3]==acquisition['after'][3] and acquisition['before'][4]==acquisition['after'][4] and acquisition['before'][0]-acquisition['after'][0]==120 and acquisition['after'][1]-acquisition['before'][1]==20 and post_u==3 and post_purchase and bool(owner_awards) and all(x['U_before']==x['G_delta_at_settlement'] for x in owner_awards) and g.U_created==g.U_paid+g.U_destroyed+g.U and g.invariant()
    GAMES['S13B-OWNER-NORMAL']={'ended':g.ended,'r':g.r,'owner':g.market_owner,'acquisition':acquisition,'owner_awards':owner_awards,'B_at_acquire':owner_before_b,'B_at_end':g.p('N03').B,'owner_survived_B_fall':post_b_drop,'U_created':g.U_created,'U_paid':g.U_paid,'U_destroyed':g.U_destroyed,'U_outstanding':g.U,'post_takeover_purchase_U':post_u,'actions':actions,'events':len(g.events),'seed':seed}
    return result(g,passed,**GAMES['S13B-OWNER-NORMAL'])
extra('OWNER-NORMAL-6R','legal 4-nation 6R normal termination with pre-U, U0 takeover, post-U, full ledger',owner_normal,'actual-four-player-six-round')

# Existing military owner branch retained by executing actual 4-player script, not injected.
def military_owner(seed):
    g=seeded_demo(seed,'military',True,'S13B-owner-military')
    ok=g.ended=='MILITARY' and g.market_owner=='N03' and g.U_created==g.U_destroyed+g.U_paid+g.U and not any(e['action']=='FINAL_6R' for e in g.events)
    return result(g,ok,ended=g.ended,owner=g.market_owner,U_created=g.U_created,U_destroyed=g.U_destroyed,events=len(g.events))
extra('OWNER-MILITARY','4-country actual military instant ending, no final VP, U destroyed',military_owner,'actual-four-player-six-round')

# Separate legal boundary and isolated property probes with explicit expected values.
def property_check(seed,mode):
    g=fixture(seed,'N01',historical=False);a=g.p('N01');a.G=400;a.B=60;a.O=10;a.Q=120
    if mode=='market-U-zero':
        g.U=9;g.U_created=9;action(g,'N01','ECON-MARKET-TAKEOVER');old=(g.U,g.U_created,g.U_paid);assert g.approve('N01','ECON-MARKET-TAKEOVER')
        return result(g,old==(g.U,g.U_created,g.U_paid) and 'ECON-MARKET-TAKEOVER' in g.closed,U=g.U,ledger=[g.U_created,g.U_paid,g.U_destroyed])
    if mode=='foreign':
        old=g.snap();no=g.purchase('N02',1);return result(g,no is False and old==g.snap(),zero_mutation=old==g.snap())
    if mode=='hook':
        observed=[]
        def hook(h,n,atom):observed.append(h.purchase(n,1,'between_completed_atoms'))
        action(g,'N01','ECON-H-CASH',boundary_hook=hook)
        return result(g,observed==[True] and g.U==3 and g.invariant(),observed=observed,U=g.U)
    if mode=='after':
        action(g,'N01','ECON-F');first=g.purchase('N01',1);g.finish_action('N01');before=g.snap();last=g.purchase('N01',1)
        return result(g,first and not last and before==g.snap(),before_advance=first,after_advance=last)
    if mode=='repeat':
        action(g,'N01','NU-01');circle(g,'N01');old=g.snap();second=g.place('N01','NU-01')
        return result(g,second is not True and old==g.snap(),second=second is True)
    if mode=='C':
        c=g.p('N03');c.O=7;g.refresh();m1=c.M;c.O=8;g.refresh();m2=c.M;c.O=7;g.refresh()
        return result(g,m2==m1+6 and c.M==m1,m7=m1,m8=m2,final=c.M)
    if mode=='TX':
        g.tx_owner='N04';g.p('N04').R=400;g.phase='between_rounds';g.r=6;g.finalize()
        return result(g,g.p('N04').final_breakdown['TX']==80 and all(g.p(n).final_breakdown['TX']==0 for n in NAMES[:-1]),TX=g.p('N04').final_breakdown['TX'])
for k in ['market-U-zero','foreign','hook','after','repeat','C','TX']:
    extra('PROPERTY-'+k,'independent invariants for U/turn/atom/country/one-shot/TX',lambda s,k=k:property_check(s,k))

# Build machine-readable evidence; the CSV status is only PASS for invoked, asserted cases.
with open(ROOT/'S13B_CASE_RESULTS.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,FIELDS);w.writeheader()
    for r in ROWS:w.writerow({**r,'observed':json.dumps(r['observed'],ensure_ascii=False,sort_keys=True)})
with open(ROOT/'S13B_EVENT_LOG.jsonl','w',encoding='utf-8') as f:
    for x in EVENTS:f.write(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n')
counts=dict(collections.Counter(r['status'] for r in ROWS))
history=dict(collections.Counter(r['status'] for r in ROWS if r['suite']=='historical-S11-ported'))
extra_counts=dict(collections.Counter(r['status'] for r in ROWS if r['suite']=='S13B-coverage'))
all_events_ledger=all(e['U_ledger']['issued']==e['U_ledger']['paid']+e['U_ledger']['destroyed']+e['U_ledger']['outstanding'] for e in EVENTS)
summary=dict(seed=SEED,profile='S13B-ENGINE-TRIAL-v0.2',counts=counts,history=history,additional=extra_counts,total=len(ROWS),events=len(EVENTS),ledger_event_invariant=all_events_ledger,matches=GAMES,official_promoted=False,source_historical_status=['PASS']*30+['SKIP','SKIP','BLOCKED']+['PASS']*7,claims='isolated fixtures not actual matches')
(ROOT/'S13B_INDEPENDENT_RECORD.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({k:summary[k] for k in ('counts','history','additional','events','ledger_event_invariant','matches')},ensure_ascii=False,indent=2))
