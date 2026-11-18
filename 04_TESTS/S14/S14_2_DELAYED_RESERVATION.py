#!/usr/bin/env python3
"""S14.2 delayed-reservation competition experiment; never mutates rules/profiles.
Artifacts stay outside Git. Every row is a real engine run via RNGFIX-v0.2.
"""
import argparse, collections, csv, hashlib, json, pathlib, sys
import S14_SIMULATION_RUNNER as runner
import S14_AGENTS_S14_BASELINE_V0_2 as control
import S14_AGENTS as candidate
import S14_2_AGENTS as hybrid
from S13B_COMPLETE_RULE_ENGINE import NAMES

TEMPLATES=(
 ('military_wait','market','economy','research'),
 ('military_wait','market','politics','random_legal'),
 ('military_wait','market','adaptive','economy'),
 ('military_wait','market','research','random_legal'),
 ('military_wait','military','market','economy'),
 ('market','market','military_wait','politics'),
 ('hybrid','military_wait','market','random_legal'),
 ('hybrid_late','military_wait','market','adaptive'),
)
# Two-way paired comparison always uses the same policy mapping. A third,
# explicitly separate exploration arm changes only the strategy algorithm.
def mapping_for(index):
    template=TEMPLATES[(index//4)%len(TEMPLATES)]
    rotation=index%4
    return {n:template[(k+rotation)%4] for k,n in enumerate(NAMES)}

def digest(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()

def oracle(match, events):
    assert match['status'] in ('NORMAL','MILITARY'), (match['game_id'],match['errors'])
    assert match['illegal_actions']==0
    assert match['U_created']==match['U_paid']+match['U_destroyed']+match['U_outstanding']
    takeovers=[]; normal_fees=[]; military_ends=[]; issuances=0
    for ev in events:
        before,after=ev['pre_state'],ev['post_state']
        led=ev['U_ledger']
        assert led['issued']==led['paid']+led['destroyed']+led['outstanding']
        assert after['U_created']==after['U_paid']+after['U_destroyed']+after['U']
        if ev['action']=='PURCHASE_OIL' and ev['legality']:
            issued=sum(atom[1] for atom in ev['atoms'] if len(atom)==2 and atom[0]=='U')
            assert issued>0 and issued%3==0
            assert after['U_created']-before['U_created']==issued
            assert after['U']==before['U']+issued
            issuances+=issued
        if ev['action']=='APPROVE_ECON-MARKET-TAKEOVER' and ev['legality']:
            assert before['market_owner'] is None
            assert after['market_owner']==ev['player']
            assert after['U']==before['U']
            assert after['U_created']==before['U_created']
            assert after['U_paid']==before['U_paid']
            assert after['U_destroyed']==before['U_destroyed']
            assert after['players'][ev['player']]['G']==before['players'][ev['player']]['G']-120
            assert after['players'][ev['player']]['VP']==before['players'][ev['player']]['VP']+20
            takeovers.append({'step':ev['step'],'round':ev['round'],'owner':ev['player'],
                              'inherited_U':before['U']})
        if ev['action']=='ROUND_END':
            for atom in ev['atoms']:
                if atom[0]=='U_PAID_MARKET_OWNER':
                    assert after['market_owner']==atom[1]
                    assert after['U']==0
                    normal_fees.append({'step':ev['step'],'round':ev['round'],
                                        'owner':atom[1],'amount':atom[2]})
        if ev['action']=='MILITARY_AUTO_END':
            assert ev['termination_branch']=='MILITARY'
            assert before['U']==after['U_destroyed']-before['U_destroyed']
            assert after['U']==0 and after['U_paid']==before['U_paid']
            assert after['market_owner']==before['market_owner']
            assert not any(atom[0]=='U_PAID_MARKET_OWNER' for atom in ev['atoms'])
            military_ends.append({'step':ev['step'],'round':ev['round'],
                                  'owner':before['market_owner'],
                                  'destroyed_U':before['U'],
                                  'winner':ev['player']})
    assert len(military_ends)==int(match['status']=='MILITARY')
    assert len(takeovers)<=1
    assert bool(takeovers)==bool(match['market_owner'])
    if match['status']=='NORMAL':
        assert match['end_round']==6 and match['U_outstanding']==0
    else:
        assert match['U_outstanding']==0
    if takeovers:
        assert match['market_owner']==takeovers[0]['owner']
        if military_ends:
            assert military_ends[0]['step']>takeovers[0]['step']
    return {'takeovers':takeovers,'normal_fee_atoms':normal_fees,
            'military_end':military_ends,'purchase_U_issued':issuances,
            'combined':bool(takeovers and military_ends),
            'combined_positive_U':bool(takeovers and military_ends and military_ends[0]['destroyed_U']>0)}

def enforce_clean(rows, faults):
    # Only completed, oracle-verified new games pass. Historic SKIP/BLOCKED is
    # assessed by its separate regression suite and never exempted here.
    if faults or any(r['status'] not in ('NORMAL','MILITARY') or r['oracle']!='PASS' for r in rows):
        raise SystemExit(1)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',required=True)
    ap.add_argument('--start',type=int,default=8000)
    ap.add_argument('--count',type=int,default=64)
    args=ap.parse_args()
    assert args.count>0
    dest=pathlib.Path(args.out);dest.mkdir(parents=True,exist_ok=True)
    sources={
      'engine':digest('03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py'),
      'adapter':digest('03_ENGINE/S14_AI_COMPETITION_ENGINE.py'),
      'runner':digest('03_ENGINE/runners/S14_SIMULATION_RUNNER.py'),
      'baseline':digest('03_ENGINE/agents/S14_AGENTS_S14_BASELINE_V0_2.py'),
      'candidate':digest('03_ENGINE/agents/S14_AGENTS.py'),
      'hybrid':digest('03_ENGINE/agents/S14_2_AGENTS.py'),
      'harness':digest('04_TESTS/S14/S14_2_DELAYED_RESERVATION.py')
    }
    # The control cannot accept hybrid labels: pair baseline/current only
    # on canonical existing policy lineups; exploratory arm sees all templates.
    rows=[];faults=[];per_nation=[];identities=set()
    for i in range(args.start,args.start+args.count):
        cohort=(i-args.start)%32
        original=mapping_for(cohort)
        # Pairing uses native policies, replacing hybrid with market for both
        # baseline and candidate (thus no hidden unmatched-policy comparisons).
        paired={n:('market' if p.startswith('hybrid') else 'military' if p=='military_wait' else p) for n,p in original.items()}
        per_arm={}
        for arm,cls,mapping,agent_hash in (
            ('control',control.Agent,paired,sources['baseline']),
            ('candidate',candidate.Agent,paired,sources['candidate']),
            ('exploratory',hybrid.Agent,original,sources['hybrid'])):
            m,ns,events,_=runner.run_one(i,sources['engine'],agent_hash,
                 profile='S14.2-RNGFIX-v0.2-'+arm,
                 agent_class=cls,mapping_override=mapping,fixed_orders=True)
            try: audit=oracle(m,events);outcome='PASS';reason=''
            except Exception as e:
                outcome='BLOCKED' if m['status'] not in ('NORMAL','MILITARY') else 'FAIL'
                reason=repr(e);faults.append({'index':i,'arm':arm,'oracle_status':outcome,'error':reason})
                audit={'takeovers':[],'normal_fee_atoms':[],'military_end':[],
                       'purchase_U_issued':0,'combined':False,'combined_positive_U':False}
            row={'index':i,'seed':m['seed'],'cohort':cohort,'template':cohort//4,
                'rotation':cohort%4,'arm':arm,'mapping':m['nation_to_agent'],
                'draft':m['draft_order'],'objectives':m['objectives'],
                'action_numbers':m['action_number_history'],'seats':m['seat_order'],
                'status':m['status'],'round':m['end_round'],'winner':m['winner'],
                'market_owner':m['market_owner'],'U_created':m['U_created'],
                'U_paid':m['U_paid'],'U_destroyed':m['U_destroyed'],
                'U_outstanding':m['U_outstanding'],'illegal_actions':m['illegal_actions'],
                'replay_sha256':m['replay_sha256'],'oracle':outcome,'error':reason,
                **audit}
            rows.append(row);per_arm[arm]=(m,ns)
            for nation in ns:
                per_nation.append({'index':i,'arm':arm,'nation':nation['nation'],
                    'policy':mapping[nation['nation']],'winner':m['winner']==nation['nation'],
                    'military_win':m['status']=='MILITARY' and m['winner']==nation['nation'],
                    'B_final':nation['B_final'],'M_final':nation['M_final'],
                    'market_owned':nation['market_owned'],'market_U_earned':nation['market_U_earned']})
        a,b=per_arm['control'][0],per_arm['candidate'][0]
        for key in ('seed','draft_order','objectives','nation_to_agent','seat_order'):
            assert a[key]==b[key],(i,key)
        for arm in ('control','candidate','exploratory'):
            for round_entry in json.loads(per_arm[arm][0]['action_number_history']):
                assert round_entry['numbers']=={n:k+1 for k,n in enumerate(NAMES)}
        identity=(cohort,json.dumps(paired,sort_keys=True))
        identities.add(identity)
    by_arm={}
    for arm in ('control','candidate','exploratory'):
        subset=[r for r in rows if r['arm']==arm]
        by_arm[arm]={'attempted':len(subset),
          'normal':sum(r['status']=='NORMAL' for r in subset),
          'military':sum(r['status']=='MILITARY' for r in subset),
          'takeovers':sum(bool(r['takeovers']) for r in subset),
          'military_with_market_owner':sum(r['combined'] for r in subset),
          'military_with_market_owner_positive_U':sum(r['combined_positive_U'] for r in subset),
          'normal_with_market_owner':sum(r['status']=='NORMAL' and bool(r['takeovers']) for r in subset),
          'U_paid_market':sum(sum(a['amount'] for a in r['normal_fee_atoms']) for r in subset),
          'U_destroyed_military':sum(sum(a['destroyed_U'] for a in r['military_end']) for r in subset),
          'U_created':sum(r['U_created'] for r in subset),
          'U_paid':sum(r['U_paid'] for r in subset),
          'U_destroyed':sum(r['U_destroyed'] for r in subset),
          'U_outstanding':sum(r['U_outstanding'] for r in subset),
          'oracle_fail':sum(r['oracle']!='PASS' for r in subset),
          'by_template':{str(t):{'attempted':len(z:=[r for r in subset if r['template']==t]),
                      'military':sum(r['status']=='MILITARY' for r in z),
                      'takeovers':sum(bool(r['takeovers']) for r in z),
                      'combined':sum(r['combined'] for r in z)} for t in range(len(TEMPLATES))},
          'military_wins_by_policy':dict(collections.Counter(next((n['policy'] for n in per_nation
                              if n['index']==r['index'] and n['arm']==arm and n['nation']==r['winner']), 'unknown')
                              for r in subset if r['status']=='MILITARY'))}
    metrics={'experiment':'S14.2-delayed-reservation','historical_s14_and_s14_1_excluded':True,
       'source_sha256':sources,'start':args.start,'count':args.count,
       'cohorts':len(identities),'templates':TEMPLATES,
       'paired_controls':['seed','draft','objectives','mapping','seat','action_numbers'],
       'arms':by_arm,'failures':faults,
       'combined_positive_U_condition_observed':any(r['combined_positive_U'] for r in rows),
       'normal_takeover_fee_condition_observed':any(r['status']=='NORMAL' and r['normal_fee_atoms'] for r in rows if r['takeovers'])}
    (dest/'S14_2_METRICS.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2))
    (dest/'S14_2_CASE_EVENTS.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    with (dest/'S14_2_NATIONS.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(per_nation[0]));w.writeheader();w.writerows(per_nation)
    print(json.dumps({'arms':by_arm,'failures':faults,'combined_positive_U_condition_observed':metrics['combined_positive_U_condition_observed']},ensure_ascii=False),flush=True)
    # Strict CI: runner FAIL/BLOCKED and oracle mismatch are all fatal for NEW games.
    # Historic S14.2 index 8006 evidence is immutable; no retroactive exemptions.
    enforce_clean(rows, faults)
if __name__=='__main__':main()
