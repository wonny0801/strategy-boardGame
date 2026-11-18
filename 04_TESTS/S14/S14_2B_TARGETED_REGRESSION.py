#!/usr/bin/env python3
"""Regression: legal PURCHASE_OIL may end game immediately, without AI select.
S14.2 index 8006 original FAIL remains immutable historical evidence.
"""
import json, pathlib, hashlib
import S14_SIMULATION_RUNNER as runner
import S14_AGENTS as candidate
import S14_2_AGENTS as hybrid
import S14_AGENTS_S14_BASELINE_V0_2 as baseline
from S14_2_COMBINED_COMPETITION import mapping_for, oracle

DEST=pathlib.Path('/tmp/s14-2b-gates');DEST.mkdir(parents=True,exist_ok=True)
results=[]
for i in (8005,8006,8007):
    raw=mapping_for((i-8000)%32)
    paired={n:('market' if p.startswith('hybrid') else p) for n,p in raw.items()}
    for arm,cls,mapping in (('control',baseline.Agent,paired),
                            ('candidate',candidate.Agent,paired),
                            ('exploratory',hybrid.Agent,raw)):
        m,nations,events,decisions=runner.run_one(i,'test-engine','test-agent',
          profile='S14.2-B-REGRESSION',agent_class=cls,mapping_override=mapping,
          fixed_orders=True)
        assert m['status'] in ('NORMAL','MILITARY'),(i,arm,m['status'],m['errors'])
        audited=oracle(m,events)
        if i==8006 and arm!='control':
            assert m['status']=='MILITARY',(i,arm,m)
            military=[e for e in events if e['action']=='MILITARY_AUTO_END']
            assert len(military)==1
            e=military[0]
            assert e['player']=='N03'
            assert e['pre_state']['U']==12 and e['post_state']['U_destroyed']==12
            assert e['post_state']['U_paid']==e['pre_state']['U_paid']
            assert e['pre_state']['market_owner'] is None
            assert e['step']==events[-1]['step']
            assert e['post_state']['ended']=='MILITARY'
            assert not any(x['step']>e['step'] for x in events)
            assert audited['military_end'][0]['destroyed_U']==12
        results.append({'index':i,'arm':arm,'seed':m['seed'],'status':m['status'],
                        'last_event':events[-1]['action'],'end_round':m['end_round'],
                        'market_owner':m['market_owner'],'U_destroyed':m['U_destroyed'],
                        'event_sha256':m['replay_sha256'],'oracle':'PASS'})
(DEST/'S14_2B_TARGETED_8006.json').write_text(json.dumps(results,indent=2))
print(json.dumps({'status':'PASS','cases':len(results),'original_8006_status':'FAIL preserved separately',
                  'fixed_8006':[r for r in results if r['index']==8006]},ensure_ascii=False))
