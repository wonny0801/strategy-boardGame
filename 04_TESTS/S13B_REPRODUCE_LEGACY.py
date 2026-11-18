#!/usr/bin/env python3
"""Deterministically rerun the supplied 95 S13 cases and S13B independent suite.
Use an isolated staging directory so supplied historical files are never overwritten.
Run: python S13B_REPRODUCE.py --output /path/to/output
"""
import argparse,csv,hashlib,json,pathlib,shutil,subprocess,sys,tempfile,collections
SOURCE=pathlib.Path(__file__).resolve().parent
REQUIRED=['S13_COMPLETE_RULE_ENGINE.py','S13_ENGINE_REGRESSION_TESTS.py','S12_EXECUTABLE_TEST_HARNESS.py','S12_CASE_RESULTS_WITH_ORACLES.csv','MASTER_HANDOFF_DEC165_2026-11-18_S13_UPDATED.md','DEC165_MARKET_TAKEOVER_TRIAL_V0_1.md','S13B_COMPLETE_RULE_ENGINE.py','S13B_INDEPENDENT_REGRESSION.py']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(base):
    base.mkdir(parents=True,exist_ok=True)
    for name in REQUIRED:shutil.copy2(SOURCE/name,base/name)
    for src,dst in [('S12_EXECUTABLE_TEST_HARNESS.py','S12_EXECUTABLE_TEST_HARNESS(2).py'),('S12_CASE_RESULTS_WITH_ORACLES.csv','S12_CASE_RESULTS_WITH_ORACLES(2).csv'),('MASTER_HANDOFF_DEC165_2026-11-18_S13_UPDATED.md','MASTER_HANDOFF_DEC165_2026-11-18.md'),('DEC165_MARKET_TAKEOVER_TRIAL_V0_1.md','DEC165_MARKET_TAKEOVER_TRIAL_V0_1(1).md')]:shutil.copy2(base/src,base/dst)
    results={}
    for script in ['S13_ENGINE_REGRESSION_TESTS.py','S13B_INDEPENDENT_REGRESSION.py']:
        r=subprocess.run([sys.executable,script],cwd=base,capture_output=True,text=True)
        results[script]={'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr[-5000:]}
        if r.returncode:raise RuntimeError(script+': '+r.stderr)
    old=list(csv.DictReader(open(base/'S13_CASE_RESULTS.csv',encoding='utf-8-sig')))
    new=list(csv.DictReader(open(base/'S13B_CASE_RESULTS.csv',encoding='utf-8-sig')))
    orig=list(csv.DictReader(open(SOURCE/'S13_CASE_RESULTS.csv',encoding='utf-8-sig')))
    original_match={x['case_id']:x['status'] for x in orig}=={x['case_id']:x['status'] for x in old}
    s13count=dict(collections.Counter(x['status'] for x in old))
    s13bcount=dict(collections.Counter(x['status'] for x in new))
    results['checks']={'s13_original_95_same_id_status':original_match,'s13_statuses':s13count,'s13b_statuses':s13bcount,'historical_migrated':dict(collections.Counter(x['status'] for x in new if x['suite']=='historical-S11-ported')),'s13b_events':sum(1 for _ in open(base/'S13B_EVENT_LOG.jsonl'))}
    assert original_match and len(old)==95 and s13count=={'PASS':95}
    assert s13bcount.get('FAIL',0)==0 and s13bcount.get('PASS',0)>=77
    results['hashes']={n:sha(base/n) for n in ['S13_CASE_RESULTS.csv','S13_ACTUAL_EVENT_LOG.jsonl','S13B_CASE_RESULTS.csv','S13B_EVENT_LOG.jsonl']}
    (base/'S13B_REPRO_RUN.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
    return results
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',default='S13B_REPLAY');args=p.parse_args()
    print(json.dumps(run(pathlib.Path(args.output).resolve())['checks'],ensure_ascii=False,indent=2))
