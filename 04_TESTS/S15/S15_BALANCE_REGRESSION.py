#!/usr/bin/env python3
"""S15 isolation/negative test: baseline runner unchanged by numeric overlay."""
import hashlib,json
from S13B_COMPLETE_RULE_ENGINE import NAMES, GENERAL
from S14_AGENTS import Agent
from S15_BALANCE_PROFILES import use_profile,selftest
import S14_SIMULATION_RUNNER as runner
from S14_8_VP_LEDGER_AUDIT import audit,negative_tests
from S14_2_COMBINED_COMPETITION import oracle as u_oracle
from S14_3_SAME_OWNER_SEARCH import independent_termination
from S14_5_COUNTERPLAY_COMPETITION import fee_oracle

def check():
    selftest();negative_tests()
    mapping=dict(zip(NAMES,("economy","politics","military","research")))
    original=tuple(GENERAL["POL-M-FIX"])
    with use_profile("baseline"):
        a=runner.run_one(30999,"regression-engine","regression-agent",
                         mapping_override=mapping,agent_class=Agent)
    with use_profile("politics_fixed_6"):
        c=runner.run_one(30999,"regression-engine","regression-agent",
                         mapping_override=mapping,agent_class=Agent)
    assert tuple(GENERAL["POL-M-FIX"])==original,"profile left a mutated global"
    with use_profile("baseline"):
        again=runner.run_one(30999,"regression-engine","regression-agent",
                             mapping_override=mapping,agent_class=Agent)
    assert a[0]["replay_sha256"]==again[0]["replay_sha256"],"baseline replay drift"
    assert a[0]["status"] in ("NORMAL","MILITARY")
    assert again[0]["status"] in ("NORMAL","MILITARY")
    for game in (a,c,again):
        match,nations,events,decisions=game
        assert match["status"] in ("NORMAL","MILITARY"),match["errors"]
        audit(match,nations,events)
        u_oracle(match,events)
        independent_termination(match,events)
        fee_oracle(match,events)
    print(json.dumps({"baseline_replayed":True,
      "baseline_sha256":a[0]["replay_sha256"],
      "candidate_sha256":c[0]["replay_sha256"],
      "candidate_status":c[0]["status"],
      "profile_restored":True,
      "vp_u_termination_oracles":"PASS"}))
if __name__=="__main__":check()
