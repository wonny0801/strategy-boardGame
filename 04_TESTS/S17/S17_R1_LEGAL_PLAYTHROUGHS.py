#!/usr/bin/env python3
"""S17-R1 actual legal four-country game runs, economy five-step search and military attempt.
No state assignment/injection. All moves are existing legal actions or approved new phase choices.
Exports every event (including snapshots) to CI artifact for independent review.
"""
import argparse,collections,csv,gzip,hashlib,json,pathlib,random
from S17_S16_INTEGRATED_ENGINE import S17Game,INDUSTRY,NAMES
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
