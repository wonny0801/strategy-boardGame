#!/usr/bin/env python3
"""S14.5 independent event accounting and strategic counterplay competition.

All games are actual S14Game legal 4-nation matches. No injected state,
historical outcome edits, rule modifications or extra actions. Event-sourced
fee oracle does not invoke engine fee calculation helpers.
"""
import argparse, collections, csv, gzip, hashlib, json, pathlib, statistics, sys
from S13B_COMPLETE_RULE_ENGINE import NAMES
import S14_SIMULATION_RUNNER as runner
from S14_2_COMBINED_COMPETITION import oracle as historical_oracle
from S14_3_SAME_OWNER_SEARCH import independent_termination
import S14_AGENTS as candidate
import S14_4_PLANNING_AGENTS as planning
import S14_5_COUNTERPLAY_AGENTS as counterplay

ROOT={
  'engine':'03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py',
  'adapter':'03_ENGINE/S14_AI_COMPETITION_ENGINE.py',
  'runner':'03_ENGINE/runners/S14_SIMULATION_RUNNER.py',
  'candidate':'03_ENGINE/agents/S14_AGENTS.py',
  'planning':'03_ENGINE/agents/S14_4_PLANNING_AGENTS.py',
  'counterplay':'03_ENGINE/agents/S14_5_COUNTERPLAY_AGENTS.py',
  'oracle':'04_TESTS/S14/S14_5_COUNTERPLAY_COMPETITION.py',
  'historical_oracle':'04_TESTS/S14/S14_2_COMBINED_COMPETITION.py',
  'termination_oracle':'04_TESTS/S14/S14_3_SAME_OWNER_SEARCH.py',
}
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
TEMPLATES=(
  ('military','market','politics','research'),
  ('military','market','economy','random_legal'),
  ('military','market','adaptive','politics'),
  ('military','market','research','economy'),
  ('military','market','military','politics'),
  ('military','market','politics','random_legal'),
)
def mappings(index,start):
    k=index-start
    layout=TEMPLATES[(k//4)%len(TEMPLATES)]
    rotation=k%4
    base={n:layout[(j+rotation)%4] for j,n in enumerate(NAMES)}
    new={n:('military_guard' if p=='military' else 'market_counter' if p=='market' else p)
         for n,p in base.items()}
    # Exactly one market strategist is replaced by the historical planning
    # policy; military country remains military, not market-forced.
    prior={n:('planning' if p=='market' else p) for n,p in base.items()}
    adaptive={n:('adaptive_guard' if p=='market' else 'military_guard' if p=='military' else p)
              for n,p in base.items()}
    return {'candidate':(candidate.Agent,base,'candidate'),
            'planning':(planning.Agent,prior,'planning'),
            'counterplay':(counterplay.Agent,new,'counterplay'),
            'adaptive':(counterplay.Agent,adaptive,'counterplay')}

def fee_oracle(match, events):
    """Independent event-based U transfer, winner and ownership audit.

    U settlement occurs AFTER B upkeep and M refresh. A pre-upkeep
    military leader is not guaranteed payment after upkeep.
    """
    result={'unowned_fee':0,'owned_fee':0,'denial_fee':0,'ties_carried':0,
            'ties_burned':0,'unowned_fee_rounds':0,'owned_fee_rounds':0,
            'leader_changes':0,'ownership_changes':0,
            'military_termination_burn':0,'unowned_payments':[],
            'owned_payments':[],'takeover':None,
            'military_termination':None,'leaders_by_round':[],'upkeep_oil_total':0,
            'upkeep_B_loss':0}
    prior_leader=None
    for e in events:
        pre=e['pre_state'];post=e['post_state'];a=e['action']
        for s in (pre,post):
            assert s['U_created']==s['U_paid']+s['U_destroyed']+s['U'], ('U identity',e['step'])
        assert e['legality'], ('illegal event',e['step'],a)
        if pre['market_owner'] != post['market_owner']:
            assert a=='APPROVE_ECON-MARKET-TAKEOVER', ('unexpected ownership',e['step'])
        if a=='APPROVE_ECON-MARKET-TAKEOVER':
            assert result['takeover'] is None
            owner=e['player'];p=pre['players'][owner];q=post['players'][owner]
            assert pre['market_owner'] is None and post['market_owner']==owner
            assert p['B']>=60 and p['G']>=120 and q['G']==p['G']-120
            assert q['VP']==p['VP']+20 and pre['U']==post['U']
            assert pre['U_created']==post['U_created']
            result['ownership_changes']+=1
            result['takeover']={'owner':owner,'round':e['round'],'step':e['step'],
                                'pre_U':pre['U'],'pre_G':p['G'],'after_G':q['G'],
                                'pre_B':p['B']}
        if a=='ROUND_END':
            before_U=pre['U'];round_no=e['round'];owner=pre['market_owner']
            assert post['market_owner']==owner
            max_M=max(p['M'] for p in post['players'].values())
            leaders=[n for n,p in post['players'].items() if p['M']==max_M]
            sole=leaders[0] if len(leaders)==1 else None
            result['leaders_by_round'].append({'round':round_no,'leaders':leaders,\n                'sole':sole,'market_owner':owner,'U_before':before_U})
            if prior_leader is not None and prior_leader!=sole:
                result['leader_changes']+=1
            prior_leader=sole
            for atom in e['atoms']:
                if len(atom)>=5 and atom[1]=='UPKEEP':
                    result['upkeep_oil_total']+=atom[4]
                    result['upkeep_B_loss']+=max(0,atom[2]-atom[3])
            expected_payee=owner if owner else sole
            fees=[x for x in e['atoms'] if x[0] in ('U_PAID','U_PAID_MARKET_OWNER')]
            carry=[x for x in e['atoms'] if x[0]=='U_CARRIED']
            burn=[x for x in e['atoms'] if x[0]=='U_DESTROY_TIE']
            if before_U and expected_payee:
                assert len(fees)==1 and fees[0][1]==expected_payee and fees[0][2]==before_U
                assert fees[0][0]==('U_PAID_MARKET_OWNER' if owner else 'U_PAID')
                assert not carry and not burn
                assert post['U']==0 and post['U_paid']==pre['U_paid']+before_U
                for n,p in pre['players'].items():
                    delta=post['players'][n]['G']-p['G']
                    assert delta==(before_U if n==expected_payee else 0), ('gold fee',e['step'],n,delta)
                label='owned' if owner else 'unowned'
                record={'round':round_no,'step':e['step'],'winner':expected_payee,
                        'military_leader':sole,'U':before_U,'market_owner':owner,
                        'military_leader_M':max_M}
                result[label+'_payments'].append(record)
                result[label+'_fee']+=before_U
                result[label+'_fee_rounds']+=1
                if owner and sole is not None and sole!=owner:
                    result['denial_fee']+=before_U
            elif before_U:
                assert owner is None and sole is None and not fees
                assert post['U_paid']==pre['U_paid']
                if round_no==6:
                    assert len(burn)==1 and burn[0][1]==before_U
                    assert post['U']==0 and post['U_destroyed']==pre['U_destroyed']+before_U
                    result['ties_burned']+=before_U
                else:
                    assert len(carry)==1 and carry[0][1]==before_U and post['U']==before_U
                    result['ties_carried']+=before_U
            else:
                assert not fees and not carry and not burn
        elif a=='MILITARY_AUTO_END':
            assert result['military_termination'] is None
            assert post['U']==0 and post['U_paid']==pre['U_paid']
            assert post['U_destroyed']==pre['U_destroyed']+pre['U']
            assert post['market_owner']==pre['market_owner']
            result['military_termination_burn']=pre['U']
            result['military_termination']={'winner':e['player'],'U_pre':pre['U'],
                'owner':pre['market_owner'],'step':e['step']}
    # Distinguish no market acquisition from a market owner who merely earned 0 U.
    assert result['ownership_changes']==(1 if match['market_owner'] else 0)
    return result

def fee_to_role_and_followup(events, fee, mapping):
    """Observed fee recipient role and post-receipt spend; NO fungible-G causality claim."""
    cash_actions=('MIL-M-B1','MIL-M-B2','MIL-H-S')
    timeline=[]
    for pay in fee['unowned_payments']+fee['owned_payments']:
        step=pay['step'];recipient=pay['winner']
        next_pay=min((p['step'] for p in fee['unowned_payments']+fee['owned_payments']
                      if p['step']>step and p['winner']==recipient),
                     default=10**9)
        later=[e for e in events if step<e['step']<next_pay and e['player']==recipient]
        # An action following a fee receipt is correlation only; money is fungible.
        purchases=[e for e in later if e['action']=='PURCHASE_OIL' and e['legality']]
        military=[e for e in later if e['action'] in cash_actions and e['legality']]
        military_cost=sum(e['pre_state']['players'][recipient]['G']-
                          e['post_state']['players'][recipient]['G'] for e in military)
        oil_cost=sum(e['pre_state']['players'][recipient]['G']-
                     e['post_state']['players'][recipient]['G'] for e in purchases)
        timeline.append({'round':pay['round'],'owner':pay['market_owner'],
            'source':'owner' if pay['market_owner'] else 'unowned_leader',
            'recipient':recipient,'recipient_policy':mapping[recipient],
            'U_paid':pay['U'],'later_paid_military_actions':len(military),
            'later_military_G_spent':military_cost,
            'later_oil_G_spent':oil_cost})
    return timeline

def run(args):
    out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
    hashes={k:sha(p) for k,p in ROOT.items()}
    rows=[];faults=[];events_digest=[];policy_perf=collections.defaultdict(list)
    detailed=[];winners=collections.Counter()
    with gzip.open(out/'S14_5_EVENTS.jsonl.gz','wt',encoding='utf8') as log:
      for idx in range(args.start,args.start+args.count):
        maps=mappings(idx,args.start)
        paired={}
        for arm,(cls,layout,source) in maps.items():
            m,nations,events,decisions=runner.run_one(idx,hashes['engine'],hashes[source],
                 profile='S14.5-'+arm,agent_class=cls,mapping_override=layout,fixed_orders=True)
            failure=''
            fee=None;termination=None
            if m['status'] in ('NORMAL','MILITARY'):
                try:
                    historical_oracle(m,events)
                    termination=independent_termination(m,events)
                    fee=fee_oracle(m,events)
                except Exception as exc:failure=repr(exc)
            else:failure=m['errors']
            if failure:faults.append({'index':idx,'arm':arm,'status':m['status'],'error':failure})
            if fee:
                followup=fee_to_role_and_followup(events,fee,layout)
                detailed.append({'index':idx,'arm':arm,'seed':m['seed'],'market_owner':m['market_owner'],
                    'takeover':fee['takeover'],
                    'takeover_policy':layout[fee['takeover']['owner']] if fee['takeover'] else None,\n                    'nation_to_policy':layout,'leaders_by_round':fee['leaders_by_round'],
                    'takeover_G_paid':120 if fee['takeover'] else 0,
                    'takeover_workers_spent':1 if fee['takeover'] else 0,
                    'unowned_payments':fee['unowned_payments'],
                    'owned_payments':fee['owned_payments'],
                    'recipient_role_followup':followup,
                    'leader_changes':fee['leader_changes'],
                    'denial_fee_mechanical':fee['denial_fee'],
                    'military_termination':fee['military_termination'],
                    'upkeep_B_loss':fee['upkeep_B_loss'],'upkeep_oil_total':fee['upkeep_oil_total'],
                    'replay_sha256':m['replay_sha256']})
            nation_roles={n['nation']:n for n in nations}
            for n in nations:
                policy_perf[(arm,n['nation'],n['agent'])].append(
                    {'winner':n['win_type']!='NONE','G':n['G_final'],'B':n['B_final'],
                     'M':n['M_final'],'O':n['O_final'],'oil_spent':n['oil_spent']})
            if m['winner']:winners[(arm,m['winner'],m['status'])]+=1
            row={'index':idx,'seed':m['seed'],'arm':arm,'status':m['status'],
                'winner':m['winner'],'owner':m['market_owner'],
                'policy_mapping':m['nation_to_agent'],'draft':m['draft_order'],
                'objectives':m['objectives'],'seat':m['seat_order'],
                'orders':m['action_number_history'],'replay_sha256':m['replay_sha256'],
                'elapsed_s':m['elapsed_s'],'U_created':m['U_created'],'U_paid':m['U_paid'],
                'U_destroyed':m['U_destroyed'],'U_outstanding':m['U_outstanding'],
                'unowned_fee':fee['unowned_fee'] if fee else None,
                'owned_fee':fee['owned_fee'] if fee else None,
                'denial_fee_mechanical':fee['denial_fee'] if fee else None,
                'ties_carried':fee['ties_carried'] if fee else None,
                'ties_burned':fee['ties_burned'] if fee else None,
                'military_termination_U_burn':fee['military_termination_burn'] if fee else None,
                'takeover_round':fee['takeover']['round'] if fee and fee['takeover'] else None,
                'leader_changes':fee['leader_changes'] if fee else None,
                'oracle':'PASS' if not failure else 'FAIL','error':failure}
            rows.append(row);paired[arm]=m
            for event in events:log.write(json.dumps({'index':idx,'arm':arm,'event':event},sort_keys=True,ensure_ascii=False)+'\n')
        for arm,mm in paired.items():
            for k in ('seed','draft_order','seat_order'):
                if mm[k]!=paired['candidate'][k]:faults.append({'index':idx,'arm':arm,'pairing':k})
            for h in json.loads(mm['action_number_history']):
                if h['numbers']!={n:j+1 for j,n in enumerate(NAMES)}:
                    faults.append({'index':idx,'arm':arm,'pairing':'fixed_action_numbers'})
        if (idx-args.start+1)%16==0:
            print('paired_conditions',idx-args.start+1,'/',args.count,flush=True)
    by_arm={}
    for arm in ('candidate','planning','counterplay','adaptive'):
        rr=[r for r in rows if r['arm']==arm]
        by_arm[arm]={
          'attempted':len(rr),'normal':sum(r['status']=='NORMAL' for r in rr),
          'military':sum(r['status']=='MILITARY' for r in rr),
          'market_takeovers':sum(bool(r['owner']) for r in rr),
          'market_early_r1_3':sum(bool(r['owner']) and r['takeover_round']<=3 for r in rr),
          'market_late_r4_6':sum(bool(r['owner']) and r['takeover_round']>=4 for r in rr),
          'unowned_fee_G':sum(r['unowned_fee'] or 0 for r in rr),
          'owned_fee_G':sum(r['owned_fee'] or 0 for r in rr),
          'denial_fee_mechanical_G':sum(r['denial_fee_mechanical'] or 0 for r in rr),
          'tie_U_carried_event_sum':sum(r['ties_carried'] or 0 for r in rr),
          'tie_U_burned':sum(r['ties_burned'] or 0 for r in rr),
          'military_end_U_burned':sum(r['military_termination_U_burn'] or 0 for r in rr),
          'leader_change_rounds':sum(r['leader_changes'] or 0 for r in rr),
          'oracle_pass':sum(r['oracle']=='PASS' for r in rr),
          'mean_elapsed_s':round(statistics.mean(r['elapsed_s'] for r in rr),5) if rr else None}
    role_fee={}
    for arm in ('candidate','planning','counterplay','adaptive'):
        details=[x for x in detailed if x['arm']==arm]
        records=[p for d in details for p in d['recipient_role_followup']]
        guards=[p for p in records if p['recipient_policy']=='military_guard']
        counters=[p for p in records if p['recipient_policy']=='market_counter']
        military_leader_rounds=sum(1 for d in details for p in d['leaders_by_round']\n                if p['market_owner'] is None and p['sole'] is not None\n                and d['nation_to_policy'][p['sole']]=='military_guard')\n        role_fee[arm]={\n          'military_guard_unowned_leader_rounds':military_leader_rounds,
          'military_guard_unowned_fee_G':sum(p['U_paid'] for p in guards if p['source']=='unowned_leader'),
          'military_guard_after_fee_paid_military_actions':sum(p['later_paid_military_actions'] for p in guards),
          'military_guard_after_fee_military_G_spent':sum(p['later_military_G_spent'] for p in guards),
          'military_guard_after_fee_oil_G_spent':sum(p['later_oil_G_spent'] for p in guards),
          'market_counter_takeovers':sum(d['takeover_policy']=='market_counter' for d in details),
          'market_counter_owned_fee_G':sum(p['U_paid'] for p in counters if p['source']=='owner'),
          'total_takeover_G_paid':sum(d['takeover_G_paid'] for d in details),
          'total_takeover_worker_cost':sum(d['takeover_workers_spent'] for d in details)}
    performance={}
    for (arm,nation,role),v in sorted(policy_perf.items()):
        performance['/'.join((arm,nation,role))]={
            'entries':len(v),'wins':sum(x['winner'] for x in v),
            'mean_final_G':round(statistics.mean(x['G'] for x in v),3),
            'mean_final_M':round(statistics.mean(x['M'] for x in v),3),
            'mean_final_O':round(statistics.mean(x['O'] for x in v),3),
            'mean_oil_spent':round(statistics.mean(x['oil_spent'] for x in v),3)}
    conditions={
      'no_takeover':sum(not x['owner'] for x in rows),
      'early_takeover':sum(x['takeover_round'] is not None and x['takeover_round']<=3 for x in rows),
      'late_takeover':sum(x['takeover_round'] is not None and x['takeover_round']>=4 for x in rows),
      'leader_changed':sum((x['leader_changes'] or 0)>0 for x in rows),
      'owner_with_military_end':sum(bool(x['owner']) and x['status']=='MILITARY' for x in rows),
      'owned_fee_denies_military_leader':sum(x['denial_fee_mechanical']>0 for x in rows if x['denial_fee_mechanical'] is not None),
      'military_unowned_U_positive':sum((x['unowned_fee'] or 0)>0 for x in rows)}
    report={'experiment':'S14.5','base_main_sha':args.base_sha,'sources_sha256':hashes,
       'index_start':args.start,'index_end':args.start+args.count-1,
       'seed_formula':'1400000+7919*index','count':len(rows),'by_arm':by_arm,
       'role_by_nation':performance,'fee_by_role':role_fee,'wins_by_arm_nation_type':{'/'.join(k):v for k,v in winners.items()},
       'scenario_coverage':conditions,'faults':faults,
       'interpretation':'Fees denied are mechanically attributable to legal ownership at that round, not causal win-probability effect.',
       'history_not_rerun':True,'fee_followup_noncausal':True}
    (out/'S14_5_METRICS.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    with (out/'S14_5_MATCHES.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else []);writer.writeheader();writer.writerows(rows)
    (out/'S14_5_SCENARIOS.json').write_text(json.dumps(detailed,indent=2,ensure_ascii=False),encoding='utf8')
    print(json.dumps({'by_arm':by_arm,'scenarios':conditions,'role_fee':role_fee,'fault_count':len(faults),
         'errors':faults[:5]},ensure_ascii=False),flush=True)
    if faults:raise SystemExit(1)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--start',type=int,default=17000)
    ap.add_argument('--count',type=int,default=96)
    ap.add_argument('--base-sha',default='77b00e524d67c2478209c0fdadcffef12ab231cd')
    ap.add_argument('--out',required=True)
    run(ap.parse_args())
