"""Independent S14 adapter property checks; sourced approved baseline values unaltered."""
import json,copy,random
from S14_AI_COMPETITION_ENGINE import S14Game
from S14_AGENTS import Agent,POLICIES
from S13B_COMPLETE_RULE_ENGINE import NAMES,Illegal

RESULTS=[]
def check(name,fn):
 try:fn();RESULTS.append({'test':name,'status':'PASS'})
 except Exception as exc:RESULTS.append({'test':name,'status':'FAIL','error':repr(exc)})
def fixture():
 g=S14Game(14342,draft=NAMES,objectives={'N01':'NO-01','N02':'NO-02','N03':'NO-07','N04':'NO-08'});g.start_round();return g

def invalid_placement():
 g=fixture();n=g.current();before=g.snap();old=g._actor
 assert not g.place(n,'NOT-ACTION')
 assert g.snap()==before and g._actor==old
check('ILLEGAL_ACTION_ZERO_CHANGE',invalid_placement)

def private_obs():
 g=fixture();n=g.current();before=g.snap();obs=g.observe(n)
 obs['players'][n]['G']+=999;obs['legal_actions'].clear();obs['occupied']['ECON-U-CASH']='N09'
 assert g.snap()==before
check('IMMUTABLE_PUBLIC_SNAPSHOT',private_obs)

def legal_placement():
 g=fixture();n=g.current();assert g.place(n,'ECON-F') is True
 assert g.turn_phase=='ACTION_AFTER';assert g.p(n).workers==3
check('LEGAL_WORKER_CONSUMPTION',legal_placement)

def after_action_purchase():
 g=fixture();n=g.current();g.place(n,'ECON-F');old=g.U_created
 assert g.purchase(n,1,boundary='action_after') is True and g.U_created==old+3
 assert g.invariant();g.finish_action(n);old_snap=g.snap();assert g.purchase(n,1,boundary='action_after') is False
 assert g.snap()==old_snap
check('AFTER_ACTION_PURCHASE_AND_ADVANCE_GUARD',after_action_purchase)

def out_of_turn():
 g=fixture();n=g.current();other=next(x for x in NAMES if x!=n);before=g.snap()
 # placement raises and changes nothing
 try:g.place(other,'ECON-F')
 except Illegal:pass
 else:raise AssertionError('foreign action allowed')
 assert g.snap()==before
check('FOREIGN_TURN_REJECTED',out_of_turn)

def draft_reject():
 try:S14Game(1,draft=NAMES,objectives={'N01':'NO-01','N02':'NO-01','N03':'NO-07','N04':'NO-08'})
 except Illegal:return
 raise AssertionError('duplicate goal accepted')
check('DUPLICATE_GOAL_REJECTED',draft_reject)

def no_market_cost_U():
 g=fixture();n=g.current();p=g.p(n);p.B=60;p.G=200
 assert g.place(n,'ECON-MARKET-TAKEOVER') is True
 old=g.U_created
 assert g.approve(n,'ECON-MARKET-TAKEOVER') is True
 assert g.U_created==old and g.market_owner==n and p.G==80
check('MARKET_COST_U0',no_market_cost_U)

def tech_external_selection():
 g=fixture();n=g.current();p=g.p(n);p.R=38
 assert g.place(n,'TECH-F',tech_choices={1:'T1-03'}) is True
 assert 'T1-03' in p.claimed and g.tech_owners['T1-03']==n
check('EXTERNAL_TECH_CARD_CHOICE',tech_external_selection)

def seed_determinism():
 a=fixture();b=fixture()
 assert a.snap()==b.snap();assert a.invariant() and b.invariant()
check('SEED_DETERMINISM',seed_determinism)

def seven_policy_legality():
 for policy in POLICIES:
  g=fixture();n=g.current();a=Agent(policy,123);act,_,_=a.select(g.observe(n))
  assert act in g.legal_actions(n)
check('SEVEN_AGENT_LEGAL_SELECTION',seven_policy_legality)
check('HASHSEED_ORDER_SORTED',lambda: (_ for _ in ()).throw(AssertionError('not sorted')) if fixture().legal_actions('N01')!=sorted(fixture().legal_actions('N01')) else None)


if __name__=='__main__':
 from pathlib import Path
 import argparse,tempfile
 parser=argparse.ArgumentParser()
 parser.add_argument('--output',default=None,help='Separate JSON output path; default uses temporary directory')
 opts=parser.parse_args()
 p=Path(opts.output).resolve() if opts.output else Path(tempfile.mkdtemp(prefix='s14-adapter-check-'))/'S14_ADAPTER_REGRESSION_RESULTS.json'
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(RESULTS,indent=2,ensure_ascii=False),encoding='utf-8')
 print(json.dumps({'PASS':sum(x['status']=='PASS' for x in RESULTS),'FAIL':sum(x['status']=='FAIL' for x in RESULTS),'output':str(p)},ensure_ascii=False))
 if any(x['status']=='FAIL' for x in RESULTS):print(json.dumps([x for x in RESULTS if x['status']=='FAIL'],ensure_ascii=False));raise SystemExit(1)
