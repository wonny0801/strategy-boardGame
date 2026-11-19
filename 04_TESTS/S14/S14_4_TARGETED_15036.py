#!/usr/bin/env python3
"""S14.4 one-case forensic: preserve S14.3 index 15036 without replaying all 288."""
import hashlib, json, pathlib
import S14_SIMULATION_RUNNER as runner
import S14_AGENTS as candidate
from S14_3_SAME_OWNER_SEARCH import maps, closest, independent_termination
from S14_2_COMBINED_COMPETITION import oracle
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def main():
    index=15036
    mapping,_=maps(index,15000)
    m,_,events,_=runner.run_one(index,sha('03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py'),
        sha('03_ENGINE/agents/S14_AGENTS.py'),profile='S14.4-diagnostic-S14.3-15036',
        agent_class=candidate.Agent,mapping_override=mapping,fixed_orders=True)
    oracle(m,events)
    assert independent_termination(m,events)['relation']=='none'
    state=closest(m,events)
    assert state is not None and state['owner']=='N03', (m['status'],state)
    assert m['status']=='NORMAL' and m['market_owner']=='N03'
    for key,val in {'round':6,'owner_M':83,'G':4,'O':9,'B':72,'S':5,'P':0,'workers':0}.items():
        assert state[key]==val,(key,state[key],val)
    acquisitions=[e for e in events if e['action']=='APPROVE_ECON-MARKET-TAKEOVER' and e['legality']]
    assert len(acquisitions)==1 and acquisitions[0]['player']=='N03'
    p=acquisitions[0]['post_state']['players']['N03']
    old=acquisitions[0]['pre_state']['players']['N03']
    assert p['G']==old['G']-120 and p['VP']==old['VP']+20
    assert acquisitions[0]['post_state']['U']==acquisitions[0]['pre_state']['U']
    # 6R with zero worker and no future worker refresh cannot place another
    # military-growth action. This is snapshot-local, NOT a proof for all paths.
    assert state['round']==6 and state['workers']==0
    report={'status':'PASS','index':index,'seed':m['seed'],'source':'S14.3 observed 15036',
       'market_takeover_round':acquisitions[0]['round'],
       'market_takeover_step':acquisitions[0]['step'],'closest_snapshot':state,
       'military_gap_at_snapshot':max(0,max(125,state['rival_M_sum']+1)-state['owner_M']),
       'local_terminal_infeasibility':'No workers and no round refresh; N03 already has O>=8 C bonus. Only this observed late state is ruled out.',
       'replay_sha256':m['replay_sha256']}
    pathlib.Path('/tmp/s14-4-15036.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
    print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()
