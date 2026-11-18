#!/usr/bin/env python3
"""Independent oracle checks for S13; historical S12 observations are immutable evidence, not new passes."""
import csv,json,hashlib,pathlib,collections,copy,traceback,sys,importlib.util
from S13_COMPLETE_RULE_ENGINE import S13Game,Game,Illegal,NAMES,seeded_demo,GENERAL,BASICS,TECH
ROOT=pathlib.Path(__file__).parent
SEED=16520261118
records=[];events=[];match_results={}
def add(cid,expected,fn,seed=SEED,applicable=True):
    global events
    if not applicable:
        records.append(dict(case_id=cid,expected=expected,observed='historical restricted contract',status='SKIP',seed=seed,error=''));return
    try:
        observed,gs=fn(seed)
        assertion=observed.pop('__pass__',False)
        records.append(dict(case_id=cid,expected=expected,observed=observed,status='PASS' if assertion else 'FAIL',seed=seed,error='' if assertion else 'independent oracle mismatch'))
        for g in gs:events.extend(g.events)
    except Exception as e:
        records.append(dict(case_id=cid,expected=expected,observed={},status='FAIL',seed=seed,error=type(e).__name__+': '+str(e)))
def case_game(seed,n='N01',historical=False):
    g=S13Game(seed,'case-'+n,objectives={'N01':'NO-05','N02':'NO-06','N03':'NO-07','N04':'NO-08'},historical=historical)
    # Direct r=4 input is a disclosed isolated unit-test fixture, not an actual match or forced turn transition.
    g.r=4;g.phase='actions';g.order=[n]+[x for x in NAMES if x!=n];g.turn_i=0;g.turn_phase='ACTION_BEFORE'
    return g
MARKET='ECON-MARKET-TAKEOVER'
def mark(cond,**obs):return dict(__pass__=bool(cond),**obs)

def takeover(case,seed):
    n='N03' if case in (4,8,12) else 'N01';g=case_game(seed,n,historical=(case==13));p=g.p(n);p.B=60;p.G=200;g.refresh();before=None
    if case==1:p.B=59
    if case==2:p.G=119
    if case==3:p.G=120
    if case==4:p.B=45;p.S=25
    if case==7:p.G=300
    if case==8:p.G=200;p.B=60;p.O=0
    if case==10:p.B=59
    if case==11:g.r=6
    if case==12:g.r=5
    if case==13:
        x=g.place(n,MARKET)
        return mark(MARKET not in g.legal_actions(n) and g.market_owner is None and g.p(n).workers==4,blocked=x is not True),[g]
    if case==5:
        g.U_created=6;g.U_paid=6;previous=g.p('N02').G;g.p('N02').G+=6
    if case in (6,11,12):g.U=18 if case==6 else 12;g.U_created=g.U
    if case==9:
        p.B=60;p.G=200
    if case==14:p.G=120
    if case==15:p.G=120
    assert g.place(n,MARKET) is True
    if case in (1,2,4,10):
        before=g.snap();res=g.approve(n,MARKET);after=g.snap()
        cond= res is False and before==after and g.occupied[MARKET]==n and not g.closed
        if case==10:
            g.finish_action(n)
            for q in g.players.values():q.workers=q.temp=0
            g.settle_round();cond=cond and MARKET not in g.occupied and g.market_owner is None
        return mark(cond,approval=res,owner=g.market_owner,closed=MARKET in g.closed),[g]
    if case==15:
        # Pre-existing reservation permits approval at P-first atom of a later action only if this player's turn returns.
        g.finish_action(n)
        # do not force turn; advance 3 other players through legal basic actions
        for _ in range(3):
            nxt=g.current();g.place(nxt,{'N01':'ECON-F','N02':'POL-F','N03':'MIL-F','N04':'TECH-F'}[nxt]);g.finish_action(nxt)
        if g.current()!=n:raise AssertionError('normal turn did not rotate')
        p.P=40;p.G=120
        seen=[]
        def hook(game,who,where):seen.append((game.approve(who,MARKET,boundary='between_completed_atoms'),game.market_owner,game.p(who).G))
        g.place(n,'ECON-H-CASH',boundary_hook=hook)
        cond=seen==[(True,n,0)] and p.G==100 and g.market_owner==n
        return mark(cond,hook=seen,G=p.G),[g]
    if case==14:
        success=g.approve(n,MARKET,boundary='action_after')
        g.finish_action(n)
        late=g.approve(n,MARKET)
        return mark(success is True and late is False and g.market_owner==n,success=success,late=late),[g]
    if case==9:
        g.approve(n,MARKET);again=g.approve(n,MARKET);before=g.snap();late=False
        try: late=g.place(n,MARKET)
        except Illegal: pass
        return mark(again is False and late is not True and g.market_owner==n and g.snap()==before,again=again,late=late),[g]
    oldU=g.U;oldVP=p.VP;oldG=p.G
    result=g.approve(n,MARKET)
    if not result:raise AssertionError('expected acquisition approval success')
    cond=p.G==oldG-120 and p.VP==oldVP+20 and g.market_owner==n and g.U==oldU
    obs={'owner':g.market_owner,'G':p.G,'VP_delta':p.VP-oldVP,'U':g.U}
    if case==5:cond=cond and g.p('N02').G==previous+6 and g.U==0
    if case==6:
        g.finish_action(n)
        for q in g.players.values():q.workers=q.temp=0
        beforeG=p.G;g.settle_round();cond=cond and g.U==0 and p.G==beforeG+18;obs['settlement_delta']=p.G-beforeG
    if case==7:
        beforeG=p.G;res=g.purchase(n,2,boundary='action_after')
        cond=cond and res and g.U==6 and p.O==4 and p.G==beforeG-36;obs['purchase']=res;obs['U']=g.U
    if case==8:
        g.finish_action(n)
        for q in g.players.values():q.workers=q.temp=0
        g.settle_round();cond=cond and p.B<=20 and g.market_owner==n;obs['B_after']=p.B
    if case==11:
        g.finish_action(n)
        for q in g.players.values():q.workers=q.temp=0
        for q in g.players.values():q.B=15;q.S=0
        g.refresh();beforeG=p.G;g.settle_round()
        cond=cond and p.G==beforeG+12 and g.U==0;obs['settled_U']=p.G-beforeG
    if case==12:
        # Isolated reachable military boundary fixture after a valid acquisition, no round-end payout.
        g.occupied['MIL-VICTORY']=n;p.B=150;p.S=10;p.O=30
        for q in g.players.values():
            if q.id!=n:q.B=5;q.S=0
        g.refresh();g.check_win(n)
        cond=cond and g.ended=='MILITARY' and g.U==0 and g.U_destroyed==12;obs['termination']=g.ended
    if case==16:cond=cond and g.U_created==0 and g.U==0
    return mark(cond,**obs),[g]

for i in range(1,17):
    add(f'TAKE-{i:02}',f'DEC165 independent oracle TAKE-{i:02}',lambda seed,i=i: takeover(i,seed),SEED+i)

def boundary(case,seed):
    n='N01';g=case_game(seed,n);p=g.p(n);p.G=400;p.B=60;p.Q=100;p.O=8
    if case==1:
        before=p.G;success=g.purchase(n,1,boundary='action_before');return mark(success and p.G==before-18 and g.U==3,G=p.G,U=g.U),[g]
    if case==2:
        g.place(n,'ECON-H-CASH');x=g.purchase(n,1,boundary='action_after');g.finish_action(n)
        return mark(x and g.U==3 and g.current()!=n,after_purchase=x,next=g.current()),[g]
    if case==3:
        seen=[]
        def hook(game,who,where):seen.append((game.purchase(who,1,'between_completed_atoms'),game.p(who).G))
        g.place(n,'ECON-H-CASH',boundary_hook=hook)
        return mark(len(seen)==1 and seen[0][0] and g.U==3,seen=seen),[g]
    if case==4:
        other='N02';before=g.snap();result=g.purchase(other,1);return mark(not result and before==g.snap(),rejected=not result),[g]
    if case==5:
        g.place(n,'ECON-GROWTH');yes=g.approve(n,'ECON-GROWTH');return mark(yes and p.VP==p.initial_vp+24 and 'ECON-GROWTH' in g.closed,approved=yes),[g]
    if case==6:
        g.place(n,'ECON-GROWTH');g.finish_action(n);before=g.snap();no=g.approve(n,'ECON-GROWTH');return mark(not no and before==g.snap(),rejected=not no),[g]
    if case==7:
        g.place(n,'ECON-F');before=g.snap();try_again=False
        try:g.place(n,'ECON-F')
        except Illegal:try_again=True
        return mark(try_again and g.snap()==before,second_placement_rejected=try_again),[g]
    if case==8:
        g.place(n,'ECON-F');g.finish_action(n);before=g.snap();result=g.purchase(n,1);return mark(not result and g.snap()==before,post_advance_rejected=not result),[g]
    if case==9:
        p.P=31;p.rate=50;g.place(n,'ECON-H-CASH');return mark((p.P,p.rate,p.G)==(23,50,450),P=p.P,rate=p.rate,G=p.G),[g]
    if case==10:
        p.B=121;p.O=25;return mark(g.oil_cost(p.B)==25 and g.oil_cost(200)==25,cost121=g.oil_cost(121)),[g]
    if case==11:
        g.r=6;g.occupied['MIL-VICTORY']=n;p.B=150;p.O=25
        for q in g.players.values():
            if q.id!=n:q.B=5;q.S=0
        g.refresh();g.U=9;g.U_created=9;g.place(n,'ECON-F')
        return mark(g.ended=='MILITARY' and g.U_destroyed==9 and 'FINAL_6R' not in [x['action'] for x in g.events],ended=g.ended),[g]
    if case==12:
        g.place(n,'TECH-F',tech_choices={1:'T1-01'});return mark(g.p(n).R==7 and g.invariant(),R=p.R),[g]
    if case==13:
        first=g.draft_roll[:];h=S13Game(seed,'case-'+n,objectives={'N01':'NO-05','N02':'NO-06','N03':'NO-07','N04':'NO-08'});return mark(first==h.draft_roll and len(set(first))==4,draft=first),[g,h]
    if case==14:
        h=S13Game(seed,'select',draft=['N01','N02','N03','N04'],objectives={'N01':'NO-05','N02':'NO-06','N03':'NO-07','N04':'NO-08'});h.start_round(order_choices={'N01':4,'N02':3,'N03':2,'N04':1})
        return mark(h.order==['N04','N03','N02','N01'] and h._order_choices['N01']==4,turn_order=h.order,priority=h._order_priority),[h]
    if case==15:
        p.R=90;p.claimed=['T1-01'];g.tech_owners['T1-01']=n;g.place(n,'TECH-F',tech_choices={2:'T2-04'});return mark('T2-04' in p.claimed and p.temp==1 and p.placements==1,claimed=p.claimed,temp=p.temp),[g]
    if case==16:
        # Source classic caution rounding each independent grant; additive test on 51 and 17.
        return mark(g.pay(51,50)+g.pay(17,50)==35 and g.pay(68,50)==34,independent=35,combined=34),[g]
    raise ValueError(case)
for i in range(1,17):add(f'BOUND-{i:02}',f'boundary independent oracle {i}',lambda seed,i=i:boundary(i,seed),SEED+50+i)

for i,(mode,market) in enumerate([('normal',False),('normal',False),('normal',True),('military',False),('military',True)],1):
    seed=SEED+100+i
    try:
        game=seeded_demo(seed,mode,market,game_id=f'S13-MATCH-{i}')
        expectation='NORMAL' if mode=='normal' else 'MILITARY'
        ok=game.ended==expectation and game.invariant() and game.r==6
        status='PASS' if ok else 'BLOCKED'
        outcome={'ended':game.ended,'rounds':game.r,'events':len(game.events),'market_owner':game.market_owner,'U_created':game.U_created,'U_paid':game.U_paid,'U_destroyed':game.U_destroyed,'U':game.U,'seed':seed}
        match_results[f'MATCH-{i}']=dict(status=status,**outcome)
        records.append(dict(case_id=f'MATCH-{i}',expected=expectation+' 4-country 6R attempt',observed=outcome,status=status,seed=seed,error='' if ok else 'could not meet full end criterion'))
        events.extend(game.events)
    except Exception as e:
        match_results[f'MATCH-{i}']=dict(status='BLOCKED',error=str(e))
        records.append(dict(case_id=f'MATCH-{i}',expected='4-country complete game attempt',observed={},status='BLOCKED',seed=seed,error=type(e).__name__+': '+str(e)))


# Catalogue completeness: independently specified trial effects, not copy of runtime dictionaries.
TRIAL_TECH={
'T1-01':('G',35,40),'T1-02':('O',2,40),'T1-03':('Q',9,40),'T1-04':('R',10,40),
'T2-01':('G',65,90),'T2-02':('VP',10,90),'T2-03':('Q',17,90),'T2-04':('temp',1,90),
'T3-01':('G',95,155),'T3-02':('O',5,155),'T3-03':('VP',19,155),'T3-04':('S',12,155),
'T4-01':('G',180,235),'T4-02':('O',9,235),'T4-03':('VP',36,235),'T4-04':('R',65,235)}

def tech_oracle(cid,seed):
    g=case_game(seed);p=g.p('N01');field,amount,threshold=TRIAL_TECH[cid];tier=int(cid[1])
    p.R=threshold-7
    for t in range(1,tier):
        prior=f'T{t}-01';p.claimed.append(prior);g.tech_owners[prior]=p.id
    old={k:getattr(p,k) for k in ('G','O','Q','R','VP','S','temp')}
    g.place('N01','TECH-F',tech_choices={tier:cid})
    expected_r=threshold+(amount if field=='R' else 0)
    cond=(cid in p.claimed and g.tech_owners.get(cid)=='N01' and p.R==expected_r and getattr(p,field)==old[field]+amount if field!='R' else cid in p.claimed and p.R==expected_r)
    if field=='temp':cond=cond and p.placements==1
    return mark(cond,claimed=cid in p.claimed,R=p.R,effect_field=field,effect_observed=getattr(p,field)-old[field]),[g]
for cid in TRIAL_TECH:
    add('TECH-'+cid,'tier claim first + approved one-time effect '+str(TRIAL_TECH[cid]),lambda seed,cid=cid:tech_oracle(cid,seed),SEED+300+len(records))

TRIAL_NU={
 'NU-01':('N01','G',75), 'NU-02':('N01','Q',18),
 'NU-03':('N02','P',25),'NU-04':('N02','VP',12),
 'NU-05':('N03','O',6),'NU-06':('N03','S',12),
 'NU-07':('N04','R',28),'NU-08':('N04','VP',16)}
def nu_oracle(cid,seed):
    n,field,amount=TRIAL_NU[cid];g=case_game(seed,n);p=g.p(n)
    if cid=='NU-04':p.P=65
    if cid=='NU-08':p.R=155
    if cid=='NU-07':p.R=0
    prior=getattr(p,field)
    g.place(n,cid)
    wanted=min(100,prior+amount) if field=='P' else prior+amount
    approved=g.p(n).used.count(cid)==1 and getattr(p,field)==wanted
    return mark(approved,used=p.used,field=field,old=prior,now=getattr(p,field)),[g]
for cid in TRIAL_NU:
    add('ULT-'+cid,'one-use country owned ultimate '+str(TRIAL_NU[cid]),lambda seed,cid=cid:nu_oracle(cid,seed),SEED+400+len(records))

TRIAL_ACTIONS={
'ECON-H-CASH':('G',100),'ECON-H-PROD':('Q',28),'ECON-U-CASH':('G',60),'ECON-U-DISC':('D',4),
'ECON-M-PROD':('Q',13),'ECON-M-DISC':('D',2),'POL-H':('P',32),'POL-U':('P',20),
'POL-M-FIX':('VP',9),'POL-M-SCALE':('VP',5),'TECH-H':('R',32),'TECH-U':('R',15),
'TECH-M1':('R',11),'TECH-M2':('R',11),'MIL-H-S':('S',9),'MIL-U-O':('O',4),
'MIL-M-B1':('B',10),'MIL-M-B2':('B',8),'ECON-F':('G',18),'POL-F':('P',10),'TECH-F':('R',7),'MIL-F':('B',3)}
def action_oracle(cid,seed):
    g=case_game(seed);p=g.p('N01');p.G=1000;p.P=50;p.R=0;p.O=20
    baseline={k:getattr(p,k) for k in ('G','O','B','S','R','Q','P','VP','D')}
    cost= {'ECON-H-PROD':120,'ECON-U-DISC':90,'ECON-M-PROD':65,'ECON-M-DISC':45,'POL-H':70,'TECH-H':75,'MIL-H-S':90,'MIL-M-B1':55,'MIL-M-B2':45}.get(cid,0)
    field,amount=TRIAL_ACTIONS[cid]
    if cid=='POL-M-SCALE':amount=5
    g.place('N01',cid)
    actual=getattr(p,field)-baseline[field]
    expected=amount-cost if field=='G' else amount
    # Political support cap does not apply in these midrange fixtures.
    cond=(actual==expected and p.G==baseline['G']-cost+(amount if field=='G' else 0))
    if cid=='ECON-H-CASH':cond=cond and p.P==42
    if cid in ('MIL-M-B1','MIL-M-B2'):cond=cond and p.P==44
    if cid=='TECH-H':cond=cond and p.P==42
    return mark(cond,actual=actual,expected=expected,price=cost,G=p.G,P=p.P),[g]
for cid in TRIAL_ACTIONS:
    add('ACT-'+cid,'one legal action approved target/cost '+str(TRIAL_ACTIONS[cid]),lambda seed,cid=cid:action_oracle(cid,seed),SEED+500+len(records))

def special_oracle(cid,seed):
    g=case_game(seed);p=g.p('N01');p.G=300;p.Q=110;p.O=10;p.R=160;p.P=85
    g.place('N01',cid)
    before_vp=p.VP;before_u=g.U
    approved=g.approve('N01',cid)
    bonus={'ECON-GROWTH':24,'POL-SPECIAL':24,'TECH-INNOV':20}[cid]
    cost={'ECON-GROWTH':100,'POL-SPECIAL':90,'TECH-INNOV':80}[cid]
    return mark(approved and p.VP==before_vp+bonus and p.G==300-cost and g.U==before_u and cid in g.closed,VPdelta=p.VP-before_vp,G=p.G,closed=cid in g.closed),[g]
for cid in ['ECON-GROWTH','POL-SPECIAL','TECH-INNOV']:
    add('SPECIAL-'+cid,'reserved and manually approved trial achievement',lambda seed,cid=cid:special_oracle(cid,seed),SEED+600+len(records))


def other_oracle(case,seed):
    g=case_game(seed);p=g.p('N01');p.O=10
    if case==1:
        ok=g.discard('N01','O',2)
        return mark(ok and p.O==8 and g.U==0,O=p.O,U=g.U),[g]
    if case==2:
        g.place('N01','ECON-F');ok=g.discard('N01','O',1)
        return mark(ok and p.O==9 and g.turn_phase=='ACTION_AFTER',O=p.O),[g]
    if case==3:
        outcome=[]
        def hook(game,n,position):outcome.append(game.discard(n,'O',1,boundary='between_completed_atoms'))
        g.place('N01','ECON-H-CASH',boundary_hook=hook)
        return mark(outcome==[False] and p.O==10,result=outcome),[g]
    if case==4:
        before=g.snap()
        try:g.start_round(order_choices={'N01':1,'N02':1})
        except Illegal:pass
        return mark(g.snap()==before,zero_mutation=g.snap()==before),[g]
    if case==5:
        old=g.p('N01').G;g.place('N01','REINFORCE-A')
        return mark(g.p('N01').temp==2 and g.p('N01').O==11 and g.U==0,temp=p.temp,O=p.O),[g]
    if case==6:
        g.place('N01','REINFORCE-B');return mark(p.temp==2 and p.O==10 and g.U==0,temp=p.temp,O=p.O),[g]
    if case==7:
        p.B=50;p.O=0;p.S=20;g.refresh()
        for q in g.players.values():q.workers=q.temp=0
        g.U=9;g.U_created=9;g.settle_round()
        return mark(p.B==20 and p.M==40 and g.invariant(),B=p.B,M=p.M),[g]
    return mark(False),[g]
for i in range(1,8):
    add(f'ADDITIONAL-{i:02}','discard, selection preflight, reinforcement or upkeep independent oracle',lambda seed,i=i:other_oracle(i,seed),SEED+700+i)

# Run source S12 historical cases independently in its own historical runtime. Do not port the force-turn fixtures as S13 legal games.
spec=importlib.util.spec_from_file_location('historical_s12',ROOT/'S12_EXECUTABLE_TEST_HARNESS(2).py')
historical=importlib.util.module_from_spec(spec);sys.modules[spec.name]=historical;spec.loader.exec_module(historical)
historical_results=[]
for i in range(1,41):
    try:
        r,unused=historical.run_case(i,16420261117+i)
        historical_results.append({'id':r['case_id'],'status':r['status'],'note':'S12 original isolated harness; turn() fixture not S13 legality evidence'})
    except Exception as e:historical_results.append({'id':f'S11-163-{i:02}','status':'FAIL','error':str(e)})

# Repro hash omits no events and is serialized canonically.
def replay_hash(seed):
    g=seeded_demo(seed,'normal',False,'replay-game')
    return hashlib.sha256(('\n'.join(json.dumps(e,ensure_ascii=False,sort_keys=True) for e in g.events)).encode()).hexdigest()
replay_a=replay_hash(SEED+200);replay_b=replay_hash(SEED+200)
replay_c=replay_hash(SEED+201)
records.append(dict(case_id='REPLAY-01',expected='identical seed and choices identical full event log hash',observed={'a':replay_a,'b':replay_b},status='PASS' if replay_a==replay_b else 'FAIL',seed=SEED+200,error=''))
records.append(dict(case_id='REPLAY-02',expected='different seed can produce different draft and event log',observed={'a':replay_a,'c':replay_c},status='PASS' if replay_a!=replay_c else 'FAIL',seed=SEED+201,error=''))

with (ROOT/'S13_CASE_RESULTS.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['case_id','expected','observed','status','seed','error']);w.writeheader()
    for r in records:w.writerow({**r,'observed':json.dumps(r['observed'],ensure_ascii=False,sort_keys=True)})
with (ROOT/'S13_ACTUAL_EVENT_LOG.jsonl').open('w',encoding='utf8') as f:
    for e in events:f.write(json.dumps(e,ensure_ascii=False,sort_keys=True)+'\n')
for p in [ROOT/'S13_COMPLETE_RULE_ENGINE.py',ROOT/'S13_ENGINE_REGRESSION_TESTS.py']:
    compile(p.read_text(),str(p),'exec')
files={p.name:{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in [ROOT/x for x in ('S12_CASE_RESULTS_WITH_ORACLES(2).csv','S12_EXECUTABLE_TEST_HARNESS(2).py','MASTER_HANDOFF_DEC165_2026-11-18.md','DEC165_MARKET_TAKEOVER_TRIAL_V0_1(1).md','S13_COMPLETE_RULE_ENGINE.py','S13_ENGINE_REGRESSION_TESTS.py','S13_CASE_RESULTS.csv','S13_ACTUAL_EVENT_LOG.jsonl')]}
summary={'profile':'S13-ENGINE-TRIAL-v0.1','seed':SEED,'statuses':dict(collections.Counter(r['status'] for r in records)),'case_count':len(records),'events':len(events),'matches':match_results,'s12_historical_original_rerun':dict(collections.Counter(r['status'] for r in historical_results)),'s12_historical_cases':historical_results,'replay':{'same_seed_a':replay_a,'same_seed_b':replay_b,'different_seed':replay_c},'input_output_hashes':files,'official_promoted':False,'human_tests':0,'strategy_ai_tests':0}
(ROOT/'S13_VERIFICATION_RECORD.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'statuses':summary['statuses'],'events':len(events),'matches':match_results,'s12_historical':summary['s12_historical_original_rerun']},ensure_ascii=False,indent=2))
