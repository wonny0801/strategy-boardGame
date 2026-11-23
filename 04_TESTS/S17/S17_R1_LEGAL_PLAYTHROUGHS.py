#!/usr/bin/env python3
"""S17-R1 actual legal four-country game runs, economy five-step search and military attempt.
No state assignment/injection. All moves are existing legal actions or approved new phase choices.
Exports every event (including snapshots) to CI artifact for independent review.
"""
import argparse,collections,csv,gzip,hashlib,json,pathlib,random
from S17_S16_INTEGRATED_ENGINE import S17Game,NAMES
from S17_R2_CANONICAL_ORACLE import S16_INDUSTRY_APPROVED as INDUSTRY, verify_industry_event
WAR={
1:['REINFORCE-A','REINFORCE-B','NU-05','NU-06','MIL-U-O','ECON-H-CASH','ECON-U-CASH','ECON-F'],
2:['REINFORCE-A','REINFORCE-B','MIL-U-O','ECON-H-CASH','ECON-U-CASH','ECON-F','POL-F','TECH-F'],
3:['REINFORCE-A','REINFORCE-B','MIL-M-B1','MIL-M-B2','MIL-F','MIL-F','MIL-U-O','ECON-H-CASH'],
4:['REINFORCE-A','REINFORCE-B','MIL-M-B1','MIL-M-B2','MIL-F','MIL-F','MIL-U-O','ECON-H-CASH'],
5:['REINFORCE-A','REINFORCE-B','MIL-M-B1','MIL-M-B2','MIL-F','MIL-F','MIL-U-O','ECON-H-CASH'],
6:['REINFORCE-A','REINFORCE-B','MIL-M-B1','MIL-M-B2','MIL-F','MIL-U-O','ECON-H-CASH','MIL-VICTORY']
}
ECON=['REINFORCE-A','REINFORCE-B','ECON-H-PROD','ECON-H-CASH','ECON-U-CASH','POL-U']
def state_ledger(game):
    changes=[];fail=[]
    # Independent pre/post delta oracle. No use of engine-provided cost fields.
    for ev in game.events:
        pre,post=ev['pre_state'],ev['post_state']
        for n in NAMES:
            for key in ('G','O','R','P','VP','B','S','Q','temp'):
                d=post['players'][n][key]-pre['players'][n][key]
                if d:changes.append((ev['step'],ev['round'],ev['action'],n,key,d))
        assert post['U_created']==post['U_paid']+post['U_destroyed']+post['U'],ev['step']
        if ev['action']=='INDUSTRY_DEVELOP':
            verify_industry_event(ev)
            n=ev['player'];old=pre['industry_levels'][n]
            base_g,o,i,v=INDUSTRY[old]
            need_g=max(0,base_g-(20 if pre['agenda_01'] else 0))
            use_i=min(i,pre['influence'][n])
            gold=need_g+50*(i-use_i)
            for key,expected in [('G',-gold),('O',-o),('VP',v)]:
                actual=post['players'][n][key]-pre['players'][n][key]
                if actual!=expected:fail.append([ev['step'],key,expected,actual])
            assert post['industry_levels'][n]==old+1 and n in post['industry_closed']
        if ev['action']=='INDUSTRY_OIL_PURCHASE':
            n=ev['player'];p=pre['players'][n];price=max(8,20-p['D']-(2 if n=='N01' else 0))
            bought=post['players'][n]['O']-p['O']
            assert bought>=1
            assert post['players'][n]['G']-p['G']==-price*bought
            assert post['U_created']-pre['U_created']==3*bought
        if ev['action']=='INDUSTRY_REJECT':
            assert pre==post and ev['legality'] is False
        if ev['action']=='AG04_RESEARCH_SIMULTANEOUS':
            assert all(post['players'][n]['R']-pre['players'][n]['R']==2 for n in NAMES)
        if ev['action']=='AG04_TX_PRE_BATCH':
            eligible=[n for n in game.order if post['players'][n]['R']>=320]
            if pre['tx_owner'] is None and eligible:assert post['tx_owner']==eligible[0]
        if ev['action']=='FINAL_6R':
            rank=sorted(NAMES,key=lambda n:-pre['players'][n]['P'])
            awards=(20,12,6,0)
            for n in NAMES:
                p=pre['players'][n]
                places=[i for i,x in enumerate(rank) if pre['players'][x]['P']==p['P']]
                pol=awards[max(places)]
                nf={'N01':p['Q']>=100,'N02':p['P']>=70,
                    'N03':p['M']>=100,'N04':p['R']>=235}[n]
                fixed=20 if nf else 0
                obj=p['objective']
                optional={
                    'NO-01':p['Q']>=75,'NO-02':p['P']>=45,
                    'NO-03':p['M']>=55,'NO-04':p['R']>=90,
                    'NO-05':p['Q']>=115 and n=='N01',
                    'NO-06':p['P']>=80 and n=='N02',
                    'NO-07':p['M']>=115 and n=='N03',
                    'NO-08':p['R']>=320 and n=='N04'}[obj]
                goal=(10 if int(obj[-2:])<=4 else 25) if optional else 0
                tx=int(p['R']*.20) if pre['tx_owner']==n else 0
                observed=post['players'][n]['VP']-p['VP']
                assert observed==pol+fixed+goal+tx,(n,observed,pol,fixed,goal,tx)
        if ev['action']=='ROUND_END':
            for n in NAMES:
                p=pre['players'][n];q=post['players'][n]
                reduction=1 if pre['agenda_05'] else 0
                def oil_cost(b):
                    return (0 if b<=20 else 2 if b<=40 else 5 if b<=60
                            else 9 if b<=80 else 14 if b<=100 else 20 if b<=120 else 25)
                old=p['B'];need=max(0,oil_cost(old)-reduction)
                if p['O']<need:
                    old=max(b for b in (0,20,40,60,80,100,120,old)
                            if b<=old and max(0,oil_cost(b)-reduction)<=p['O'])
                    need=max(0,oil_cost(old)-reduction)
                assert q['B']==old and q['O']==p['O']-need,(n,'upkeep')
                support=max(0,p['P']-10)
                assert q['P']==support
                if support<=15:penalty=-10
                elif support<=30:penalty=-4
                else:penalty=0
                assert q['VP']-p['VP']==penalty,(n,'political penalty')
            prior_U=pre['U']
            if prior_U:
                if pre['market_owner'] is not None:
                    payee=pre['market_owner']
                else:
                    top=max(post['players'][n]['M'] for n in NAMES)
                    leaders=[n for n in NAMES if post['players'][n]['M']==top]
                    payee=leaders[0] if len(leaders)==1 else None
                if payee is not None:
                    assert post['U_paid']-pre['U_paid']==prior_U
                    assert post['U']==0
                elif pre['round']==6:
                    assert post['U_destroyed']-pre['U_destroyed']==prior_U
                    assert post['U']==0
                else:
                    assert post['U']==prior_U
    # E20P independent legal-action oracle: N01's six-action economic policy is
    # checked against the approved S8 profile, independently of engine atoms.
    if game.id.startswith('S17-R1-economy'):
        per_round=collections.Counter()
        for ev in game.events:
            if ev['player']!='N01' or ev['action'] not in ECON:continue
            per_round[ev['round']]+=1
            p=ev['pre_state']['players']['N01']
            q=ev['post_state']['players']['N01']
            action=ev['action']
            expected_gold={'ECON-H-PROD':-120,'ECON-H-CASH':(
                100 if p['rate']==100 else 50 if p['rate']==50 else 0),
                'ECON-U-CASH':(60 if p['rate']==100 else 30 if p['rate']==50 else 0)}
            if action in expected_gold:
                assert q['G']-p['G']==expected_gold[action],(ev['step'],action,'G')
            else:
                assert q['G']==p['G'],(ev['step'],action,'no G')
            if action=='ECON-H-PROD':assert q['Q']-p['Q']==28
            if action=='ECON-H-CASH':assert q['P']==max(0,p['P']-8)
            if action=='POL-U':assert q['P']==min(100,p['P']+20)
            if action=='REINFORCE-A':assert q['O']==p['O']+1
            elif action!='REINFORCE-A':assert q['O']==p['O']
        assert per_round==collections.Counter({r:6 for r in range(1,7)}),per_round
        for ev in game.events:
            if ev['action']=='ROUND_START':
                p=ev['pre_state']['players']['N01']
                q=ev['post_state']['players']['N01']
                earned=p['Q'] if p['rate']==100 else (p['Q']+1)//2 if p['rate']==50 else 0
                assert q['G']-p['G']==earned,(ev['step'],'regular G income')
    # Independently reconstruct all issued U from paid oil purchases.
    issued=0
    for ev in game.events:
        if ev['legality'] and ev['action'] in ('PURCHASE_OIL','INDUSTRY_OIL_PURCHASE'):
            n=ev['player']
            issued+=3*(ev['post_state']['players'][n]['O']-
                       ev['pre_state']['players'][n]['O'])
    assert issued==game.U_created,(issued,game.U_created)
    assert not fail,fail
    return changes

def run(mode,seed):
    g=S17Game(seed=seed,game_id=f'S17-R1-{mode}-{seed}')
    actions=[];industrial=[];issues=[]
    for rnd in range(1,7):
        if g.ended:break
        g.start_round()
        placed=collections.Counter()
        while g.current() is not None and not g.ended:
            n=g.current()
            legal=g.legal_actions(n)
            if mode=='economy' and n=='N01':
                choices=ECON; action=choices[placed[n]] if placed[n]<len(choices) else 'ECON-F'
            elif mode=='military' and n=='N03':
                choices=WAR[rnd];action=choices[placed[n]] if placed[n]<len(choices) else 'MIL-F'
                if action=='MIL-VICTORY' and g.p(n).O<g.oil_cost(g.p(n).B):
                    need=g.oil_cost(g.p(n).B)-g.p(n).O
                    ok=g.purchase(n,need)
                    if not ok:raise AssertionError(('war oil purchase failed',rnd,need,g.p(n).G))
            else:
                action={'N01':'ECON-F','N02':'POL-F','N03':'MIL-F','N04':'TECH-F'}[n]
            assert action in legal,('planned illegal',mode,rnd,n,action,legal,g.p(n).G)
            before=g.snap()
            assert g.place(n,action) is True
            actions.append(dict(round=rnd,actor=n,number=g.p(n).action_order,placement=placed[n]+1,
                                action=action,G_before=before['players'][n]['G'],
                                G_after=g.p(n).G,O_after=g.p(n).O))
            placed[n]+=1
            if not g.ended:g.finish_action(n)
            assert g.invariant()
        if g.ended:break
        card=g.begin_agenda() # Genuine deterministic RNG draw, not a test-forced card.
        for n in g.vote_order():
            assert g.vote(n,'FOR',base=min(1,g.influence[n]))
        assert g.invariant()
        while g.industry_current() is not None:
            n=g.industry_current()
            if mode=='economy' and n=='N01' and g.industry_levels[n]<5:
                level=g.industry_levels[n];needO=INDUSTRY[level][1]
                while g.p(n).O<needO:
                    if not g.industry_purchase(n,1):break
                pre=g.snap()
                if g.industry_develop(n):
                    ev=g.events[-1]
                    industrial.append(dict(round=rnd,nation=n,level=g.industry_levels[n],
                        G_cost=pre['players'][n]['G']-g.p(n).G,
                        O_cost=pre['players'][n]['O']-g.p(n).O,
                        I_cost=pre['influence'][n]-g.influence[n],
                        VP_gain=g.p(n).VP-pre['players'][n]['VP'],
                        step=ev['step']))
                else:
                    issues.append(dict(round=rnd,level_wanted=level+1,G_have=g.p(n).G,
                        O_have=g.p(n).O,I_have=g.influence[n],
                        G_need=max(0,INDUSTRY[level][0]-(20 if g.agenda_01 else 0))+
                            (50 if g.influence[n]<1 else 0),O_need=needO))
                    assert g.industry_pass(n)
            else:assert g.industry_pass(n)
        g.settle_round()
        assert g.invariant()
    ledger=state_ledger(g)
    if g.ended=='NORMAL':
        ranking=sorted(NAMES,key=lambda n:(-g.p(n).VP,g.p(n).initial_vp,
                                         -g.p(n).action_order))
        winner=ranking[0]
        assert g.p(winner).VP==max(g.p(n).VP for n in NAMES)
        assert g.r==6
        assert len([e for e in g.events if e['action']=='FINAL_6R'])==1
    if g.ended=='MILITARY':
        stop=next(i for i,e in enumerate(g.events) if e['action']=='MILITARY_AUTO_END')
        assert all(e['action'] not in ('AGENDA_BEGIN','INDUSTRY_DEVELOP','ROUND_END','FINAL_6R')
                   for e in g.events[stop+1:])
        assert g.U==0
    return g,actions,industrial,issues,ledger

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True)
    args=p.parse_args();out=pathlib.Path(args.output);out.mkdir(parents=True,exist_ok=True)
    summary=[]
    for mode,seed in [('economy',17601),('military',17602)]:
        try:
            g,actions,industrial,issues,ledger=run(mode,seed)
            path=out/f'{mode}_events.jsonl.gz'
            with gzip.open(path,'wt',encoding='utf8') as f:
                for e in g.events:f.write(json.dumps(e,sort_keys=True,ensure_ascii=False)+'\n')
            for name,rows in [('actions',actions),('industry',industrial),('ledger_changes',ledger)]:
                (out/f'{mode}_{name}.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
            entry=dict(mode=mode,seed=seed,status=g.ended,round=g.r,industrial=industrial,
                       industry_levels=g.industry_levels,issues=issues,
                       VP={n:g.p(n).VP for n in NAMES},U_created=g.U_created,U_paid=g.U_paid,
                       U_destroyed=g.U_destroyed,U_outstanding=g.U,events=len(g.events),
                       actions=len(actions),event_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            entry['E20P']=("PASS_FEASIBILITY" if mode=='economy' and g.ended=='NORMAL'
                           and g.industry_levels['N01']==5
                           and len({a['round'] for a in industrial})==5 and not issues else "NOT_OBSERVED")
            summary.append(entry)
        except Exception as exc:
            summary.append(dict(mode=mode,seed=seed,status="BLOCKED",error=repr(exc),E20P="BLOCKED"))
    (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    if any(x['status']=='BLOCKED' for x in summary):raise SystemExit(1)
if __name__=='__main__':main()
