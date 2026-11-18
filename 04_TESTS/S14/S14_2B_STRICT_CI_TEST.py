#!/usr/bin/env python3
"""Fail-closed CI gate regression (synthetic statuses, NOT simulated matches)."""
import S14_2_COMBINED_COMPETITION as combined
import S14_2_DELAYED_RESERVATION as delayed

for module in (combined,delayed):
    healthy=[{'status':'NORMAL','oracle':'PASS'},{'status':'MILITARY','oracle':'PASS'}]
    module.enforce_clean(healthy,[])
    for bad_rows,bad_faults in (
      ([{'status':'FAIL','oracle':'BLOCKED'}], []),
      ([{'status':'BLOCKED','oracle':'BLOCKED'}], []),
      ([{'status':'NORMAL','oracle':'FAIL'}], []),
      (healthy,[{'index':8006,'arm':'candidate','oracle_status':'BLOCKED'}])):
        try:
            module.enforce_clean(bad_rows,bad_faults)
        except SystemExit as exc:
            assert exc.code==1,(module.__name__,exc.code)
        else:
            raise AssertionError((module.__name__,'unexpected CI PASS for failure'))
print('PASS: 2 harnesses x 4 negative CI signals; historical regression SKIP/BLOCKED unaffected')
