"""PR #3 audit: single technical card selection, logged equals engine-received,
actual unlock card matches choice, and determinism with recorded seed.
Does NOT rewrite/regrade the historical 140 S14 baseline games.
Run from repository root with 03_ENGINE, agents, runners on PYTHONPATH.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import tempfile
from unittest.mock import patch

from S14_AGENTS import Agent
from S14_AI_COMPETITION_ENGINE import S14Game
import S14_SIMULATION_RUNNER as runner
from S13B_COMPLETE_RULE_ENGINE import NAMES


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def check_full_game(index):
    calls=[]
    deliveries=[]
    original_choose=Agent.tech_choices
    original_place=S14Game.place

    def choose(self, observation):
        chosen=original_choose(self, observation)
        calls.append({'actor':observation['actor'], 'policy':self.policy, 'choice':dict(chosen)})
        return chosen

    def place(self, actor, action, tech_choices=None, boundary_hook=None):
        before=set(self.p(actor).claimed)
        delivered=dict(tech_choices or {})
        result=original_place(self,actor,action,tech_choices=tech_choices,boundary_hook=boundary_hook)
        gained=sorted(set(self.p(actor).claimed)-before)
        for card in gained:
            tier=int(card[1])
            assert delivered.get(tier)==card, f'executed card {card} != supplied choice {delivered}'
        deliveries.append({'actor':actor,'action':action,'choice':delivered,'claimed':gained})
        return result

    with patch.object(Agent,'tech_choices',choose),patch.object(S14Game,'place',place):
        match,nations,events,decisions=runner.run_one(index,'engine-audit','agent-audit')
    assert match['status'] in ('NORMAL','MILITARY'), match['errors']
    assert len(calls)==len(deliveries)==len(decisions), (len(calls),len(deliveries),len(decisions))
    for call,passed,logged in zip(calls,deliveries,decisions):
        assert call['actor']==passed['actor']==logged['actor']
        assert call['choice']==passed['choice']==logged['tech_choices'], (call,passed,logged)
    random_entries=sum(v['policy']=='random_legal' for v in calls)
    return {'game_id':match['game_id'],'seed':match['seed'], 'status':match['status'],
            'replay_sha256':match['replay_sha256'],'turns':len(calls),
            'random_policy_choices':random_entries,
            'claimed_cards':sum(len(x['claimed']) for x in deliveries),
            'log_matches_engine':True, 'one_tech_call_per_placement':True,
            'decision_sha256':hashlib.sha256(canonical(decisions).encode()).hexdigest()}


def controlled_random_claim():
    seed=19127
    g=S14Game(seed, draft=list(NAMES), objectives={'N01':'NO-01','N02':'NO-02','N03':'NO-07','N04':'NO-08'})
    g.start_round()
    actor=g.current()
    agent=Agent('random_legal',seed)
    g.p(actor).R=38
    observation=g.observe(actor)
    chosen=agent.tech_choices(observation)
    assert 1 in chosen
    before=set(g.p(actor).claimed)
    assert g.place(actor,'TECH-F',tech_choices=chosen) is True
    claimed=sorted(set(g.p(actor).claimed)-before)
    assert claimed==[chosen[1]],(chosen,claimed)
    return {'seed':seed,'actor':actor,'selected':chosen[1],'executed':claimed[0]}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',default=None)
    args=parser.parse_args()
    # 8 distinct four-nation six-round smoke matches with stable seeds 1400000+7919*i
    runs=[check_full_game(i) for i in range(8)]
    assert sum(r['random_policy_choices'] for r in runs)>0,'random_legal policy not exercised'
    assert sum(r['claimed_cards'] for r in runs)>0,'technical claims not exercised'
    controlled=controlled_random_claim()
    # true full rerun of two fixed-seed games, including decisions and event hashes
    repeated=[check_full_game(i) for i in (0,3)]
    for idx,copy in zip((0,3),repeated):
        a=runs[idx]
        assert a['replay_sha256']==copy['replay_sha256']
        assert a['decision_sha256']==copy['decision_sha256']
    record={'status':'PASS','revision':runner.RUNNER_REVISION,
            'smoke_games':runs,'random_tech_claim':controlled,
            'repeatability_seed_indices':[0,3],
            'checks':{'eight_full_games':8,'logged_equals_delivered_all':True,
                      'one_choice_call_each_placement':True,
                      'selected_card_equals_claimed':True,'controlled_random_claim':True,
                      'replay_sha_and_decision_sha_match':True},
            'historical_140_reexecuted':False}
    path=Path(args.output).resolve() if args.output else Path(tempfile.mkdtemp(prefix='s14-rng-audit-'))/'S14_TECH_LOG_TEST_RESULTS.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'status':'PASS','smoke_games':len(runs),'random_tech_choice_events':sum(r['random_policy_choices'] for r in runs),'technical_claims':sum(r['claimed_cards'] for r in runs),'output':str(path)}))

if __name__=='__main__':main()
