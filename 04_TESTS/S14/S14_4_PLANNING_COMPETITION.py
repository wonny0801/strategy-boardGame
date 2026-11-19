#!/usr/bin/env python3
"""S14.4 legal four-nation paired cohort and independent same-owner U oracle.
No injected engine state and no private state in the policy; index 16000+ is new.
"""
import argparse, collections, csv, gzip, hashlib, json, pathlib, statistics, sys
import S14_SIMULATION_RUNNER as runner
import S14_AGENTS_S14_BASELINE_V0_2 as baseline
import S14_AGENTS as candidate
import S14_4_PLANNING_AGENTS as planning
from S14_3_SAME_OWNER_SEARCH import maps, independent_termination
from S14_2_COMBINED_COMPETITION import oracle as independent_historical
from S13B_COMPLETE_RULE_ENGINE import NAMES

def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()

FILES={
 'engine':'03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py',
 'adapter':'03_ENGINE/S14_AI_COMPETITION_ENGINE.py',
 'runner':'03_ENGINE/runners/S14_SIMULATION_RUNNER.py',
 'baseline':'03_ENGINE/agents/S14_AGENTS_S14_BASELINE_V0_2.py',
 'candidate':'03_ENGINE/agents/S14_AGENTS.py',
 'planning':'03_ENGINE/agents/S14_4_PLANNING_AGENTS.py',
 'oracle':'04_TESTS/S14/S14_4_PLANNING_COMPETITION.py',
 'historical_oracle':'04_TESTS/S14/S14_2_COMBINED_COMPETITION.py',
 'second_oracle':'04_TESTS/S14/S14_3_SAME_OWNER_SEARCH.py'
}
def map_for(index,start):
    paired,conversion=maps(index,start)
    chosen={n:('planning' if p.startswith('market_military') else p)
            for n,p in conversion.items()}
    return paired,chosen

def diagnose(match,events):
    take=[e for e in events if e['action']=='APPROVE_ECON-MARKET-TAKEOVER' and e['legality']]
    if not take:return None
    e=take[0];n=e['player'];s=e['post_state'];p=s['players'][n]
    post=[x for x in events if x['step']>e['step']]
    finish=next((x for x in reversed(events) if x['action'] in ('FINAL_6R','MILITARY_AUTO_END')),events[-1])
    q=finish['post_state']['players'][n]
    rivals=sum(v['M'] for k,v in finish['post_state']['players'].items() if k!=n)
    last=max(125,rivals+1)
    growth=q['M']-p['M']
    oil_bought=sum(sum(atom[1] for atom in ev['atoms'] if atom[0]=='O' and isinstance(atom[1],int) and atom[1]>0)
                   for ev in post if ev['player']==n and ev['action']=='PURCHASE_OIL')
    reserved=[x for x in post if x['action']=='MIL-VICTORY' and x['player']==n and x['legality']]
    return {'index':match['seed'],'owner':n,'takeover_round':e['round'],'takeover_step':e['step'],
            'takeover_G':p['G'],'takeover_O':p['O'],'takeover_B':p['B'],
            'takeover_M':p['M'],'takeover_P':p['P'],'takeover_workers':p['workers']+p.get('temp',0),
            'post_military_growth':growth,'final_M':q['M'],'target_at_finish':last,
            'final_gap':max(0,last-q['M']),'final_G':q['G'],'final_O':q['O'],
            'oil_bought_post':oil_bought,'reserved_military':bool(reserved),
            'reservation_step':reserved[0]['step'] if reserved else None,
            'remaining_worker_upper_estimate':p['workers']+p.get('temp',0)+4*(6-e['round']),
            'rate_at_takeover':p['rate'],'final_status':match['status']}

def run(args):
    out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
    hashes={k:sha(p) for k,p in FILES.items()}
    rows=[]; near=[];errors=[];cases=[]; times=collections.defaultdict(list)
    with gzip.open(out/'S14_4_EVENTS.jsonl.gz','wt',encoding='utf8') as log:
      for idx in range(args.start,args.start+args.count):
        control_map,planning_map=map_for(idx,args.start)
        layouts=[('control',baseline.Agent,control_map,'baseline'),
                 ('candidate',candidate.Agent,control_map,'candidate'),
                 ('planning',planning.Agent,planning_map,'planning')]
        games={}
        for arm,klass,mapping,source in layouts:
          m,nations,events,decisions=runner.run_one(idx,hashes['engine'],hashes[source],
            profile='S14.4-new-'+arm,agent_class=klass,mapping_override=mapping,fixed_orders=True)
          oracle_result=None;failure=''
          if m['status'] in ('NORMAL','MILITARY'):
            try:
              independent_historical(m,events)
              oracle_result=independent_termination(m,events)
              if m['status']=='MILITARY' and oracle_result['relation']=='same':
                assert any(e['action']=='APPROVE_ECON-MARKET-TAKEOVER' and e['legality'] and
                           e['player']==m['winner'] and e['step']<oracle_result['end_step'] for e in events)
              assert all(e['legality'] for e in events if e['action'] in ('PURCHASE_OIL','MIL-VICTORY','ECON-MARKET-TAKEOVER','APPROVE_ECON-MARKET-TAKEOVER'))
            except Exception as ex: failure=repr(ex)
          else:failure=m['errors']
          if failure:errors.append({'index':idx,'arm':arm,'status':m['status'],'reason':failure})
          relation=oracle_result['relation'] if oracle_result else 'unverified'
          d=diagnose(m,events) if not failure else None
          if d:near.append(dict(d,arm=arm,index=idx))
          if relation in ('same','different'):
            cases.append({'index':idx,'arm':arm,'owner':oracle_result['owner'],
                          'winner':oracle_result['winner'],'U_pre':oracle_result['U_pre'],
                          'U_burned':oracle_result['U_burned'],
                          'takeover_step':oracle_result['takeover_step'],
                          'end_step':oracle_result['end_step'],'replay_sha256':m['replay_sha256']})
          row={'index':idx,'seed':m['seed'],'arm':arm,'status':m['status'],
               'winner':m['winner'],'market_owner':m['market_owner'],
               'relation':relation,'mapping':m['nation_to_agent'],'draft':m['draft_order'],
               'objectives':m['objectives'],'seat':m['seat_order'],
               'action_numbers':m['action_number_history'],'elapsed_s':m['elapsed_s'],
               'replay_sha256':m['replay_sha256'],'U_created':m['U_created'],
               'U_paid':m['U_paid'],'U_destroyed':m['U_destroyed'],
               'U_outstanding':m['U_outstanding'],
               'oracle':'FAIL' if failure else 'PASS','error':failure}
          rows.append(row);games[arm]=m;times[arm].append(m['elapsed_s'])
          for ev in events:
            log.write(json.dumps({'index':idx,'arm':arm,'event':ev},sort_keys=True,ensure_ascii=False)+'\n')
        base=games['control'];cand=games['candidate'];planned=games['planning']
        for field in ('seed','draft_order','objectives','seat_order'):
          if not (base[field]==cand[field]==planned[field]):
            errors.append({'index':idx,'reason':'pairing mismatch: '+field})
        if base['nation_to_agent']!=cand['nation_to_agent']:
          errors.append({'index':idx,'reason':'control/candidate mapping mismatch'})
        for m in games.values():
          for h in json.loads(m['action_number_history']):
            if h['numbers']!={n:k+1 for k,n in enumerate(NAMES)}:
              errors.append({'index':idx,'reason':'fixed action number changed'})
        if (idx-args.start+1)%16==0:
          print('completed conditions:',idx-args.start+1,'/ ',args.count,flush=True)
    by_arm={}
    for arm in ('control','candidate','planning'):
      rr=[x for x in rows if x['arm']==arm]
      succ=[x for x in cases if x['arm']==arm and x['owner']==x['winner']]
      by_arm[arm]={'attempted':len(rr),'normal':sum(x['status']=='NORMAL' for x in rr),
        'military':sum(x['status']=='MILITARY' for x in rr),
        'takeovers':sum(bool(x['market_owner']) for x in rr),
        'same_owner':len(succ),'same_owner_U_positive':sum(x['U_pre']>0 for x in succ),
        'same_owner_U_zero':sum(x['U_pre']==0 for x in succ),
        'distinct_success_signatures':len({(x['owner'],x['winner'],x['takeover_step'],x['end_step']) for x in succ}),
        'oracle_pass':sum(x['oracle']=='PASS' for x in rr),
        'mean_elapsed_s':round(statistics.mean(times[arm]),5)}
    report={'experiment':'S14.4','base_main_sha':args.base_sha,'source_sha256':hashes,
       'index_range':[args.start,args.start+args.count-1],
       'seed_formula':'1400000+7919*index','games_total':len(rows),'by_arm':by_arm,
       'observed_combined':cases,
       'post_takeover_diagnosis':sorted(near,key=lambda x:(x['final_gap'],x['takeover_round']))[:80],
       'same_owner_gate':'PASS' if any(x['owner']==x['winner'] for x in cases) else 'NOT OBSERVED',
       'faults':errors,'historical_samples_rerun':False,
       'interpretation':'Estimated remaining actions are not a mathematical impossibility proof.'}
    (out/'S14_4_METRICS.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    with (out/'S14_4_MATCHES.csv').open('w',newline='',encoding='utf8') as f:
      w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else []);w.writeheader();w.writerows(rows)
    print(json.dumps({'by_arm':by_arm,'same_owner_gate':report['same_owner_gate'],
                       'faults':errors[:5],'fault_count':len(errors)},ensure_ascii=False),flush=True)
    if errors:sys.exit(1)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--start',type=int,default=16000)
    parser.add_argument('--count',type=int,default=96)
    parser.add_argument('--base-sha',default='e6da747099eb2b545c916fb4183b59391221bcd2')
    parser.add_argument('--out',required=True)
    run(parser.parse_args())
