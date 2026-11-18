#!/usr/bin/env python3
"""S14.3 actual four-nation paired search and independent same-owner termination oracle.
No state injection, no rule/profile changes; historical match 13005 separately replayed.
"""
import argparse, collections, csv, gzip, hashlib, json, pathlib, sys
from S13B_COMPLETE_RULE_ENGINE import NAMES
import S14_SIMULATION_RUNNER as runner
import S14_AGENTS_S14_BASELINE_V0_2 as baseline
import S14_AGENTS as candidate
import S14_3_AGENTS as enhanced
from S14_2_COMBINED_COMPETITION import oracle as historical_oracle
from S14_2B_COMBINED_SEARCH import test_mapping, original_policy

TEMPLATES=(
 ('market_military','military','economy','politics'),
 ('market_military_oil','research','military','random_legal'),
 ('market_military_fast','economy','politics','military'),
 ('market_military','military','random_legal','research'),
 ('market_military_oil','military','market','economy'),
 ('market_military_fast','research','military','politics'),
 ('market_military','politics','economy','random_legal'),
 ('market_military_oil','military','military','research'),
 ('market_military_fast','adaptive','military','economy'),
 ('market_military','research','market','politics'),
 ('market_military_oil','economy','random_legal','military'),
 ('market_military_fast','politics','military','research'),
)
def maps(i,start):
    template=TEMPLATES[((i-start)//4)%len(TEMPLATES)]
    rotation=(i-start)%4
    exploration={n:template[(j+rotation)%4] for j,n in enumerate(NAMES)}
    paired={n:('market' if p.startswith('market_military') else p) for n,p in exploration.items()}
    return paired,exploration

def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()

def independent_termination(match,events):
    """Second oracle tests endpoints from event pre/post ledger, not engine methods."""
    ending=[e for e in events if e['action']=='MILITARY_AUTO_END']
    takeovers=[e for e in events if e['action']=='APPROVE_ECON-MARKET-TAKEOVER' and e['legality']]
    if match['status']=='MILITARY' and len(ending)!=1:raise AssertionError('missing termination atom')
    if match['status']=='NORMAL' and ending:raise AssertionError('unexpected military termination')
    if len(takeovers)>1:raise AssertionError('double market ownership')
    if takeovers:
        t=takeovers[0]
        if not(t['pre_state']['market_owner'] is None and t['post_state']['market_owner']==t['player']):
            raise AssertionError('ownership transition')
        if t['post_state']['U']!=t['pre_state']['U']:raise AssertionError('pre-takeover U changed')
    if not ending:return {'relation':'none','U_pre':None,'U_burned':None}
    e=ending[0];a=e['pre_state'];b=e['post_state']
    owner=a['market_owner'];winner=e['player']
    if owner:
        if not takeovers or takeovers[0]['step']>=e['step']:raise AssertionError('no prior legal market takeover')
    if b['market_owner']!=owner:raise AssertionError('owner mutated on termination')
    if b['U']!=0 or b['U_paid']!=a['U_paid']:raise AssertionError('fee paid at military exit')
    if b['U_destroyed']-a['U_destroyed']!=a['U']:raise AssertionError('U not fully destroyed')
    if any(z[0]=='U_PAID_MARKET_OWNER' for z in e['atoms']):raise AssertionError('settlement on military exit')
    if b['U_created']!=b['U_paid']+b['U_destroyed']+b['U']:raise AssertionError('ledger imbalance')
    relation='same' if owner==winner else 'different' if owner else 'none'
    return {'relation':relation,'owner':owner,'winner':winner,
            'U_pre':a['U'],'U_burned':b['U_destroyed']-a['U_destroyed'],
            'takeover_step':takeovers[0]['step'] if owner else None,
            'end_step':e['step'],'round':e['round']}

def closest(match,events):
    """Actual observed state closest to military victory *after* legal market acquisition."""
    best=None
    for e in events:
        s=e['post_state'];owner=s['market_owner']
        if not owner or owner not in s['players'] or s['ended']:continue
        p=s['players'][owner]
        rivals=sum(v['M'] for n,v in s['players'].items() if n!=owner)
        gap=max(0,max(125,rivals+1)-p['M'])
        occupied=e.get('post_occupied',{})
        # Some replay revisions don't include occupied; don't infer a reservation.
        candidate={'index':match['seed'],'owner':owner,'round':e['round'],'step':e['step'],
                   'military_gap':gap,'owner_M':p['M'],'rival_M_sum':rivals,
                   'G':p['G'],'O':p['O'],'B':p['B'],'S':p['S'],
                   'P':p['P'],'workers':p.get('workers'),
                   'placements':p.get('placements'),'U':s['U'],
                   'event':e['action']}
        if best is None or (gap,-e['round'],-e['step'])<(best['military_gap'],-best['round'],-best['step']):
            best=candidate
    return best

def run(args):
    out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
    files={'engine':'03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py',
      'adapter':'03_ENGINE/S14_AI_COMPETITION_ENGINE.py',
      'runner':'03_ENGINE/runners/S14_SIMULATION_RUNNER.py',
      'baseline':'03_ENGINE/agents/S14_AGENTS_S14_BASELINE_V0_2.py',
      'candidate':'03_ENGINE/agents/S14_AGENTS.py',
      'enhanced':'03_ENGINE/agents/S14_3_AGENTS.py',
      'oracle':'04_TESTS/S14/S14_3_SAME_OWNER_SEARCH.py',
      'historical_oracle':'04_TESTS/S14/S14_2_COMBINED_COMPETITION.py'}
    hashes={k:sha(v) for k,v in files.items()}
    rows=[];faults=[];matches=[];near=[];pairs=[];cases=[]
    with gzip.open(out/'S14_3_REAL_EVENTS.jsonl.gz','wt',encoding='utf8') as log:
      for idx in list(range(args.start,args.start+args.count))+[13005]:
        is_regression=idx==13005
        if is_regression:
            layout=test_mapping(idx,13000)
            paired={n:original_policy(p) for n,p in layout.items()}
            arms=[('historical_13005',candidate.Agent,paired,'candidate')]
        else:
            paired,layout=maps(idx,args.start)
            arms=[('control',baseline.Agent,paired,'baseline'),
                  ('candidate',candidate.Agent,paired,'candidate'),
                  ('conversion',enhanced.Agent,layout,'enhanced')]
        keys={}
        for arm,agent,mapping,source_key in arms:
            m,nations,events,decisions=runner.run_one(idx,hashes['engine'],hashes[source_key],
               profile='S14.3-new-'+arm,agent_class=agent,mapping_override=mapping,
               fixed_orders=True)
            verified=False;additional=None;error=''
            if m['status'] in ('NORMAL','MILITARY'):
                try:
                    historical_oracle(m,events)
                    additional=independent_termination(m,events)
                    verified=True
                except Exception as ex:error=repr(ex)
            else:error=m['errors']
            if not verified:
                faults.append({'index':idx,'arm':arm,'status':m['status'],
                   'oracle':'BLOCKED' if m['status'] not in ('NORMAL','MILITARY') else 'FAIL','reason':error})
            relation=additional['relation'] if additional else 'unverified'
            closest_state=closest(m,events) if verified else None
            if closest_state:near.append(dict(closest_state,arm=arm,index=idx))
            row={'index':idx,'seed':m['seed'],'arm':arm,'historical_replay':is_regression,
              'policy_mapping':m['nation_to_agent'],'status':m['status'],
              'winner':m['winner'],'owner':m['market_owner'],'relation':relation,
              'U_created':m['U_created'],'U_paid':m['U_paid'],
              'U_destroyed':m['U_destroyed'],'U_outstanding':m['U_outstanding'],
              'U_at_end':additional['U_pre'] if additional else None,
              'replay_sha256':m['replay_sha256'],'draft':m['draft_order'],
              'objectives':m['objectives'],'seat':m['seat_order'],
              'action_numbers':m['action_number_history'],
              'oracle':'PASS' if verified else 'BLOCKED' if m['status'] not in ('NORMAL','MILITARY') else 'FAIL',
              'error':error}
            rows.append(row);matches.append(m)
            if verified and additional['relation'] in ('same','different'):
                cases.append(dict(index=idx,arm=arm,seed=m['seed'],**additional,
                                  mapping=m['nation_to_agent'],replay_sha256=m['replay_sha256']))
            if is_regression:
                if arm=='historical_13005' and not (relation=='different' and m['market_owner']=='N01' and m['winner']=='N03' and additional['U_pre']==12):
                    faults.append({'index':13005,'arm':arm,'status':'FAIL','reason':'historic combined oracle changed'})
            else:
                keys[arm]=m
            for e in events:log.write(json.dumps({'index':idx,'arm':arm,'event':e},ensure_ascii=False,sort_keys=True)+'\n')
        if not is_regression:
            c,t=keys['control'],keys['candidate']
            for field in ('seed','draft_order','objectives','nation_to_agent','seat_order','action_number_history'):
                # The order history contains outcome-dependent priorities; compare
                # fixed number assignments instead of entire histories.
                if field=='action_number_history':
                    for x in (c,t,keys['conversion']):
                        for h in json.loads(x[field]):
                            if h['numbers']!={n:k+1 for k,n in enumerate(NAMES)}:
                                faults.append({'index':idx,'reason':'action numbers were not fixed'})
                elif c[field]!=t[field]:
                    faults.append({'index':idx,'reason':'control-candidate pairing mismatch: '+field})
            for field in ('seed','draft_order','seat_order'):
                if c[field]!=keys['conversion'][field]:
                    faults.append({'index':idx,'reason':'conversion cohort mismatch: '+field})
    group={}
    for arm in ('control','candidate','conversion','historical_13005'):
        a=[z for z in rows if z['arm']==arm]
        c=[z for z in a if z['relation'] in ('same','different')]
        signatures={(
           z['relation'],z['owner'],z['winner'],
           z['policy_mapping'],next((x['round'] for x in cases if x['index']==z['index'] and x['arm']==arm),None)
           ) for z in c}
        group[arm]={'attempted':len(a),'normal':sum(z['status']=='NORMAL' for z in a),
          'military':sum(z['status']=='MILITARY' for z in a),
          'takeovers':sum(bool(z['owner']) for z in a),
          'same_owner_success':sum(z['relation']=='same' for z in a),
          'different_owner_success':sum(z['relation']=='different' for z in a),
          'positive_U_combined':sum(z['relation'] in ('same','different') and (z['U_at_end'] or 0)>0 for z in a),
          'unique_success_types':len(signatures),
          'unique_success_signatures':[str(x) for x in sorted(signatures)],
          'unique_indices':len({z['index'] for z in a}),
          'unique_policy_layouts':len({z['policy_mapping'] for z in a}),
          'pass':sum(z['oracle']=='PASS' for z in a),
          'fail':sum(z['oracle']=='FAIL' for z in a),
          'blocked':sum(z['oracle']=='BLOCKED' for z in a)}
    report={'experiment':'S14.3','baseline_main_sha':args.base_sha,
      'sources_sha256':hashes,'seed_formula':'1400000+7919*index',
      'start':args.start,'count':args.count,'historic_13005_replayed_separately':True,
      'historic_140_128_1344_288_not_rerun':True,
      'policy_templates':TEMPLATES,'by_arm':group,'combined_cases':cases,
      'closest_post_takeover':sorted(near,key=lambda z:(z['military_gap'],-z['round'],-z['step']))[:20],
      'faults':faults,'same_owner_gate':'PASS' if any(z['relation']=='same' for z in cases) else 'NOT OBSERVED'}
    (out/'S14_3_METRICS.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
    with (out/'S14_3_MATCHES.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps({'by_arm':group,'cases':cases,'closest':report['closest_post_takeover'][:3],
       'faults':faults,'same_owner_gate':report['same_owner_gate']},ensure_ascii=False),flush=True)
    if faults:sys.exit(1)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--start',type=int,default=15000)
    p.add_argument('--count',type=int,default=96)
    p.add_argument('--base-sha',default='bf0eebd440a0f5994696ec9abca3c460028589c1')
    p.add_argument('--out',required=True)
    run(p.parse_args())
