#!/usr/bin/env python3
"""S14.2-B new-only controlled market-owner/military-ending search.
Real four-country S14 competition. No fabricated state, DEC changes, or reused S14.2 indices.
"""
import argparse, collections, csv, gzip, hashlib, json, pathlib, sys
from S13B_COMPLETE_RULE_ENGINE import NAMES
import S14_SIMULATION_RUNNER as runner
import S14_AGENTS_S14_BASELINE_V0_2 as baseline
import S14_AGENTS as candidate
import S14_2_AGENTS as exploratory
from S14_2_COMBINED_COMPETITION import oracle, digest

# N03 military starter C is a genuine approved nation ability; others vary.
# After four templates, vary the nation receiving the special plan.
TEMPLATES=(
 ('market_rush','politics','military','random_legal'),
 ('market_rush','random_legal','military','economy'),
 ('market_rush','research','military','random_legal'),
 ('market_rush','random_legal','military','politics'),
 ('random_legal','market_rush','military','research'),
 ('economy','market_rush','military','random_legal'),
 ('random_legal','research','military','market_rush'),
 ('politics','random_legal','military','market_rush'),
 ('politics','random_legal','hybrid_fast','economy'),
 ('research','market_rush','military','market'),
 ('military','market_rush','random_legal','politics'),
 ('market_rush','military','random_legal','research'),
)
def test_mapping(i,start):
    # Vary policy opponent lineups without disguising repeated templates.
    return dict(zip(NAMES,TEMPLATES[((i-start)//4)%len(TEMPLATES)]))
def original_policy(p):
    return 'market' if p in ('market_rush','hybrid_fast') else p
def source(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',required=True)
    ap.add_argument('--start',type=int,default=13000)
    ap.add_argument('--count',type=int,default=96)
    args=ap.parse_args()
    assert args.count>0
    dest=pathlib.Path(args.out);dest.mkdir(parents=True,exist_ok=True)
    sources={name:source(path) for name,path in {
      'engine':'03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py',
      'runner':'03_ENGINE/runners/S14_SIMULATION_RUNNER.py',
      'adapter':'03_ENGINE/S14_AI_COMPETITION_ENGINE.py',
      'baseline':'03_ENGINE/agents/S14_AGENTS_S14_BASELINE_V0_2.py',
      'candidate':'03_ENGINE/agents/S14_AGENTS.py',
      'exploratory':'03_ENGINE/agents/S14_2_AGENTS.py',
      'harness':'04_TESTS/S14/S14_2B_COMBINED_SEARCH.py'}.items()}
    rows=[];failures=[];paired_mismatch=[];winning_cases=[]
    with gzip.open(dest/'S14_2B_COMBINED_EVENT_REPLAYS.jsonl.gz','wt',encoding='utf8') as raw:
      for i in range(args.start,args.start+args.count):
        exp=test_mapping(i,args.start)
        paired={n:original_policy(p) for n,p in exp.items()}
        arm_runs={}
        for arm,cls,mapping in (
           ('control',baseline.Agent,paired),
           ('candidate',candidate.Agent,paired),
           ('exploratory',exploratory.Agent,exp)):
          m,ns,events,decisions=runner.run_one(i,sources['engine'],sources['baseline' if arm=='control' else arm],
                profile='S14.2-B-RNGFIX-new-'+arm,agent_class=cls,
                mapping_override=mapping,fixed_orders=True)
          if m['status'] not in ('NORMAL','MILITARY'):
            failures.append({'index':i,'arm':arm,'status':m['status'],'error':m['errors']})
            audit=None
          else:
            try:audit=oracle(m,events)
            except Exception as exc:
                failures.append({'index':i,'arm':arm,'status':'ORACLE_FAIL','error':repr(exc)})
                audit=None
          takeovers=audit['takeovers'] if audit else []
          ends=audit['military_end'] if audit else []
          owner=takeovers[0]['owner'] if takeovers else ''
          winner=m['winner'] if ends else ''
          overlap=bool(owner and winner)
          relation='same' if owner==winner and overlap else 'different' if overlap else 'none'
          if overlap:
            e=next(e for e in events if e['action']=='MILITARY_AUTO_END')
            assert e['pre_state']['market_owner']==owner==e['post_state']['market_owner']
            assert e['post_state']['U_paid']==e['pre_state']['U_paid']
            assert e['post_state']['U_destroyed']-e['pre_state']['U_destroyed']==e['pre_state']['U']
            assert not any(a[0]=='U_PAID_MARKET_OWNER' for a in e['atoms'])
            assert takeovers[0]['step']<e['step']
            assert e['post_state']['U_destroyed']-e['pre_state']['U_destroyed']==e['pre_state']['U']
            winning_cases.append({'index':i,'arm':arm,'owner':owner,'winner':winner,
                                  'relation':relation,'U_before_end':e['pre_state']['U'],
                                  'U_destroyed':e['post_state']['U_destroyed']-e['pre_state']['U_destroyed'],
                                  'takeover_step':takeovers[0]['step'],
                                  'end_step':e['step'],'round':e['round']})
          row={'index':i,'seed':m['seed'],'arm':arm,'policy_mapping':m['nation_to_agent'],
               'cohort_template':((i-args.start)//4)%len(TEMPLATES),
               'status':m['status'],'last_round':m['end_round'],
               'owner':owner,'winner':winner,'owner_winner_relation':relation,
               'takeover_round':takeovers[0]['round'] if takeovers else None,
               'military_end_round':ends[0]['round'] if ends else None,
               'U_before_military_end':ends[0]['destroyed_U'] if ends else None,
               'U_market_paid':sum(e['amount'] for e in audit['normal_fee_atoms']) if audit else None,
               'U_created':m['U_created'],'U_paid':m['U_paid'],
               'U_destroyed':m['U_destroyed'],'U_outstanding':m['U_outstanding'],
               'replay_sha256':m['replay_sha256'],'draft':m['draft_order'],
               'objectives':m['objectives'],'action_history':m['action_number_history'],
               'oracle':'PASS' if audit else 'FAIL'}
          rows.append(row);arm_runs[arm]=m
          for e in events:raw.write(json.dumps({'index':i,'arm':arm,'event':e},sort_keys=True,ensure_ascii=False)+'\n')
        a,b=arm_runs['control'],arm_runs['candidate']
        for k in ('seed','draft_order','objectives','nation_to_agent','seat_order'):
          if a[k]!=b[k]:paired_mismatch.append({'index':i,'key':k})
        for arm,m in arm_runs.items():
          for h in json.loads(m['action_number_history']):
            if h['numbers']!={n:j+1 for j,n in enumerate(NAMES)}:
              paired_mismatch.append({'index':i,'arm':arm,'key':'fixed_action_numbers'})
    by_arm={}
    for arm in ('control','candidate','exploratory'):
      rr=[r for r in rows if r['arm']==arm]
      combined=[r for r in rr if r['owner_winner_relation']!='none']
      success_types={(r['policy_mapping'],r['owner'],r['winner'],r['owner_winner_relation'],r['military_end_round']) for r in combined}
      by_arm[arm]={'attempted':len(rr),'normal':sum(r['status']=='NORMAL' for r in rr),
         'military':sum(r['status']=='MILITARY' for r in rr),
         'market_takeovers':sum(bool(r['owner']) for r in rr),
         'combined':len(combined),
         'combined_same':sum(r['owner_winner_relation']=='same' for r in rr),
         'combined_different':sum(r['owner_winner_relation']=='different' for r in rr),
         'combined_positive_U':sum((r['U_before_military_end'] or 0)>0 and bool(r['owner']) for r in rr),
         'distinct_success_types':len(success_types),
         'distinct_success_type_keys':sorted(str(x) for x in success_types),
         'distinct_policy_layouts':len({r['policy_mapping'] for r in rr}),
         'distinct_draft_orders':len({r['draft'] for r in rr}),
         'unique_conditions':len({(r['seed'],r['policy_mapping'],r['draft'],r['objectives']) for r in rr}),
         'status_fail_or_blocked':sum(r['status'] not in ('NORMAL','MILITARY') for r in rr)}
    report={'experiment':'S14.2-B','source_sha256':sources,
       'indices':{'start':args.start,'count':args.count,'seed_formula':'1400000+7919*index'},
       'historical_1344_reexecuted':False,'historic_s14_s14_1_unchanged':True,
       'policy_templates':TEMPLATES,'by_arm':by_arm,
       'combined_cases':winning_cases,'failures':failures,'paired_mismatch':paired_mismatch,
       'P0_combined_positive_U':'PASS' if any(z['U_before_end']>0 for z in winning_cases) else 'NOT OBSERVED',
       'P0_same_owner':'PASS' if any(z['relation']=='same' for z in winning_cases) else 'NOT OBSERVED',
       'P0_different_owner':'PASS' if any(z['relation']=='different' for z in winning_cases) else 'NOT OBSERVED'}
    (dest/'S14_2B_METRICS.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
    with (dest/'S14_2B_MATCHES.csv').open('w',newline='',encoding='utf8') as f:
      writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
    print(json.dumps({'by_arm':by_arm,'combined_cases':winning_cases,
                      'failures':failures,'paired_mismatch':paired_mismatch,
                      'P0_positive_U':report['P0_combined_positive_U']},ensure_ascii=False),flush=True)
    if failures or paired_mismatch:sys.exit(1)
if __name__=='__main__':main()
