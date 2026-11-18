#!/usr/bin/env python3
"""S14.1 paired competition; baseline and candidate both use corrected S14 RNGFIX runner.
No state injection, no game-rule edits, historical 140 untouched.
Run from repository root with PYTHONPATH=03_ENGINE:03_ENGINE/agents:03_ENGINE/runners.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

from S13B_COMPLETE_RULE_ENGINE import NAMES
import S14_AGENTS_S14_BASELINE_V0_2 as baseline
import S14_AGENTS as candidate
import S14_SIMULATION_RUNNER as runner

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def mapping_for(i, focus):
    if focus:
        others=('economy', 'research')
        policies=('military','market',*others)
        return {n:policies[(k+i)%4] for k,n in enumerate(NAMES)}
    return runner.assignments(i)

def validate(row, events):
    assert row['status'] in ('NORMAL','MILITARY'), (row['game_id'],row['status'],row['errors'])
    assert row['illegal_actions']==0
    assert row['U_created']==row['U_paid']+row['U_destroyed']+row['U_outstanding']
    for event in events:
        led=event['U_ledger']
        assert led['issued']==led['paid']+led['destroyed']+led['outstanding']
        if event['action']=='PURCHASE_OIL' and event['legality']:
            bought=sum(x[1] for x in event['atoms'] if len(x)==2 and x[0]=='U')
            assert bought>0 and bought%3==0
            assert event['post_state']['U_created']==event['pre_state']['U_created']+bought
            assert event['post_state']['U']==event['pre_state']['U']+bought
        if event['action']=='APPROVE_ECON-MARKET-TAKEOVER' and event['legality']:
            pre=event['pre_state']; post=event['post_state']
            assert post['market_owner']==event['player']
            assert post['U']==pre['U']
            assert post['U_created']==pre['U_created']
            assert post['U_paid']==pre['U_paid']
            assert post['U_destroyed']==pre['U_destroyed']
            assert post['players'][event['player']]['G']==pre['players'][event['player']]['G']-120
            assert post['players'][event['player']]['VP']==pre['players'][event['player']]['VP']+20
        if event['action']=='ROUND_END':
            for atom in event['atoms']:
                if atom[0]=='U_PAID_MARKET_OWNER':
                    assert event['post_state']['market_owner']==atom[1]
                    assert event['post_state']['U']==0
        if event['action']=='MILITARY_AUTO_END':
            assert event['termination_branch']=='MILITARY'
            assert led['outstanding']==0
            assert event['post_state']['U_destroyed']==event['pre_state']['U_destroyed']+event['pre_state']['U']
            assert event['post_state']['U_paid']==event['pre_state']['U_paid']
    if row['status']=='MILITARY':
        assert row['U_outstanding']==0
    if row['status']=='NORMAL':
        assert row['end_round']==6 and row['U_outstanding']==0

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',required=True)
    p.add_argument('--count',type=int,default=32)
    p.add_argument('--start',type=int,default=5000)
    p.add_argument('--trace-index',type=int,default=None)
    p.add_argument('--focus',action='store_true',help='Rotating four-country military/market/economy/research competitive cohort')
    args=p.parse_args()
    if args.count<1:raise ValueError('count must be positive')
    dest=Path(args.out).resolve();dest.mkdir(parents=True,exist_ok=True)
    engine=sha('03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py')
    control=sha('03_ENGINE/agents/S14_AGENTS_S14_BASELINE_V0_2.py')
    trial=sha('03_ENGINE/agents/S14_AGENTS.py')
    pair_rows=[];raw=[];failures=[]
    for i in range(args.start,args.start+args.count):
        mapping=mapping_for(i,args.focus)
        pair={}
        for arm,cls,source in (('control',baseline.Agent,control),('candidate',candidate.Agent,trial)):
            m,ns,events,decisions=runner.run_one(
                i,engine,source,profile='S14.1-RNGFIX-v0.2-'+arm,
                agent_class=cls,mapping_override=mapping,fixed_orders=True)
            if i==args.trace_index and arm=='candidate':
                n=next(n for n in NAMES if mapping[n]=='military')
                print('MILITARY_TRACE',json.dumps([{'r':e['round'],'a':e['action'],'B':e['post_state']['players'][n]['B'],'S':e['post_state']['players'][n]['S'],'M':e['post_state']['players'][n]['M'],'G':e['post_state']['players'][n]['G'],'O':e['post_state']['players'][n]['O'],'P':e['post_state']['players'][n]['P']} for e in events if e['player']==n and e['action'] not in ('ADVANCE',)],ensure_ascii=False))
            try:validate(m,events)
            except Exception as exc:failures.append({'index':i,'arm':arm,'error':repr(exc),'status':m['status'],'runner_error':m['errors']})
            pair[arm]=(m,ns,events)
            approvals=[e for e in events if e['action']=='APPROVE_ECON-MARKET-TAKEOVER' and e['legality']]
            first_approval=approvals[0]['step'] if approvals else None
            raw.append({'pre_takeover_U':sum(e['pre_state']['U'] for e in approvals),
                'pre_takeover_U_positive':sum(e['pre_state']['U']>0 for e in approvals),
                'post_takeover_U_issued':sum(
                    sum(x[1] for x in e['atoms'] if len(x)==2 and x[0]=='U')
                    for e in events if first_approval is not None and e['step']>first_approval
                    and e['action']=='PURCHASE_OIL' and e['legality']),
                'military_U_destroyed':sum(e['pre_state']['U'] for e in events if e['action']=='MILITARY_AUTO_END'),
                'military_with_market_owner':bool(m['status']=='MILITARY' and m['market_owner']),
                'index':i,'arm':arm,'seed':m['seed'],'status':m['status'],
                'end_round':m['end_round'],'winner':m['winner'],
                'draft':m['draft_order'],'objectives':m['objectives'],
                'mapping':m['nation_to_agent'],'seats':m['seat_order'],
                'action_numbers':m['action_number_history'],'event_sha256':m['replay_sha256'],
                'market_owner':m['market_owner'],'U_created':m['U_created'],
                'U_paid':m['U_paid'],'U_destroyed':m['U_destroyed'],
                'U_outstanding':m['U_outstanding'],
                'market_fee_atoms':sum(
                    x[2] for e in events if e['action']=='ROUND_END'
                    for x in e['atoms'] if len(x)>=3 and x[0]=='U_PAID_MARKET_OWNER'),
                'takeover_approvals':sum(e['action']=='APPROVE_ECON-MARKET-TAKEOVER' and e['legality'] for e in events)})
        control_row,control_n,_=pair['control']
        trial_row,trial_n,_=pair['candidate']
        for attr in ('seed','draft_order','objectives','nation_to_agent','seat_order'):
            assert control_row[attr]==trial_row[attr],(i,attr)
        # Per-round action-number assignments are locked by nation ID.
        a=json.loads(control_row['action_number_history'])
        b=json.loads(trial_row['action_number_history'])
        for history in (a,b):
            for round_entry in history:
                assert round_entry['numbers']=={n:k+1 for k,n in enumerate(NAMES)}
        control_by={n['nation']:n for n in control_n}
        trial_by={n['nation']:n for n in trial_n}
        for n in NAMES:
            c=control_by[n];v=trial_by[n]
            pair_rows.append({'index':i,'seed':control_row['seed'],'nation':n,'policy':mapping[n],
                'control_status':control_row['status'],'candidate_status':trial_row['status'],
                'control_vp':c['final_VP'] if control_row['status']=='NORMAL' else '',
                'candidate_vp':v['final_VP'] if trial_row['status']=='NORMAL' else '',
                'delta_vp':v['final_VP']-c['final_VP'] if control_row['status']==trial_row['status']=='NORMAL' else '',
                'control_B':c['B_final'],'candidate_B':v['B_final'],
                'control_M':c['M_final'],'candidate_M':v['M_final'],
                'control_O':c['O_final'],'candidate_O':v['O_final'],
                'control_G':c['G_final'],'candidate_G':v['G_final'],
                'control_military_gap':max(125,sum(x['M_final'] for k,x in control_by.items() if k!=n)+1)-c['M_final'],
                'candidate_military_gap':max(125,sum(x['M_final'] for k,x in trial_by.items() if k!=n)+1)-v['M_final'],
                'control_win':control_row['winner']==n,'candidate_win':trial_row['winner']==n})
    def military_diagnostics(arm):
        result=[]
        for row in pair_rows:
            if row['policy']!='military':continue
            i=row['index'];n=row['nation']
            # Military national states are collected separately below in a follow-up diagnostic.
            result.append({'index':i,'nation':n,'B_control':row['control_B'],'B_candidate':row['candidate_B'],
               'M_candidate':row['candidate_M'],'O_candidate':row['candidate_O'],
               'G_candidate':row['candidate_G'],'military_gap':row['candidate_military_gap']})
        return result[:16]
    def arm_stats(arm):
        rows=[r for r in raw if r['arm']==arm]
        return {'attempted':len(rows),'normal':sum(r['status']=='NORMAL' for r in rows),
            'military':sum(r['status']=='MILITARY' for r in rows),
            'failed':sum(r['status'] not in ('NORMAL','MILITARY') for r in rows),
            'takeovers':sum(bool(r['market_owner']) for r in rows),
            'takeover_approvals':sum(r['takeover_approvals'] for r in rows),
            'U_market_paid':sum(r['market_fee_atoms'] for r in rows),
            'takeovers_inheriting_positive_U':sum(r['pre_takeover_U_positive'] for r in rows),
            'U_outstanding_at_takeover':sum(r['pre_takeover_U'] for r in rows),
            'U_issued_after_takeover':sum(r['post_takeover_U_issued'] for r in rows),
            'military_U_destroyed':sum(r['military_U_destroyed'] for r in rows),
            'military_with_market_owner':sum(r['military_with_market_owner'] for r in rows),
            'U_created':sum(r['U_created'] for r in rows),
            'U_paid':sum(r['U_paid'] for r in rows),
            'U_destroyed':sum(r['U_destroyed'] for r in rows)}
    result={'experiment':'S14.1','runner':'S14-RNG-LOG-FIX-v0.2',
        'engine_sha256':engine,'control_agent_sha256':control,'candidate_agent_sha256':trial,
        'count':args.count,'start':args.start,'indices':list(range(args.start,args.start+args.count)),
        'focus':args.focus,'control':arm_stats('control'),'candidate':arm_stats('candidate'),
        'failure_count':len(failures),'failures':failures,'military_B_samples':military_diagnostics('candidate'),
        'interpretation':'Policy comparison only; no numerical game-balance attribution.'}
    with (dest/'S14_1_PAIRED_NATIONS.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=pair_rows[0]);w.writeheader();w.writerows(pair_rows)
    (dest/'S14_1_PAIRED_MATCHES.json').write_text(json.dumps(raw,ensure_ascii=False,indent=2),encoding='utf-8')
    (dest/'S14_1_PAIRED_METRICS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
    if failures:sys.exit(1)

if __name__=='__main__':main()
