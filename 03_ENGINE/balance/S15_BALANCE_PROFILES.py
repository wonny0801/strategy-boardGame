"""S15 explicit experimental numeric overlays; NEVER modify approved baseline on disk.

Patch only the one proven engine GENERAL atom shared by S13B and S14 adapter.
The 9->6 trial is a conservative single-domain probe, not a balance approval.
"""
from contextlib import contextmanager
import S13B_COMPLETE_RULE_ENGINE as engine

PROFILES = {
    "baseline": {"political_fixed_vp": 9, "status": "EXISTING_TRIAL"},
    "politics_fixed_6": {"political_fixed_vp": 6, "status": "EXPERIMENTAL"},
}

@contextmanager
def use_profile(profile):
    if profile not in PROFILES:
        raise ValueError("Unknown S15 profile: "+str(profile))
    original = engine.GENERAL["POL-M-FIX"]
    assert original[1] == "VP" and original[2] == 9, (
        "Baseline numeric drift; do not run candidate over an unknown trial profile"
    )
    candidate = PROFILES[profile]["political_fixed_vp"]
    try:
        engine.GENERAL["POL-M-FIX"] = (original[0],original[1],candidate,original[3])
        yield
    finally:
        engine.GENERAL["POL-M-FIX"] = original

def selftest():
    original = engine.GENERAL["POL-M-FIX"]
    for name,expected in (("baseline",9),("politics_fixed_6",6)):
        with use_profile(name):
            assert engine.GENERAL["POL-M-FIX"][2] == expected
        assert engine.GENERAL["POL-M-FIX"] == original
    try:
        with use_profile("INVALID"): pass
    except ValueError: pass
    else: raise AssertionError("unknown profile accepted")
    print("S15 profile isolation selftest PASS")

if __name__ == "__main__":
    selftest()
