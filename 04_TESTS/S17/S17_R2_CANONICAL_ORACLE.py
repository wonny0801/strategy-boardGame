#!/usr/bin/env python3
"""S17-R2 source-independent numerical oracle, NOT imported from the engine.

Authority: main fc16b1233ffbb1c1887272b4283a115217873ef7
  07_DESIGN_PROPOSALS/S16/S16_E46R_CURRENT_INTEGRATED_SPEC.md
  INDUSTRY E26I CAND-IND-02 S16-ONLY TRIAL APPROVED.
This fixture deliberately repeats approved literal values rather than using
S17_S16_INTEGRATED_ENGINE.INDUSTRY or gameplay-produced event atoms.
P10I +1I/+1I remains PROVISIONAL, never promoted by this module.
"""
from dataclasses import dataclass

# Immutable independent source fixture; four columns = G, O, I, immediate VP.
S16_INDUSTRY_APPROVED = (
    (35, 1, 1, 4),
    (65, 1, 1, 8),
    (110, 2, 1, 21),
    (190, 3, 1, 46),
    (350, 4, 1, 70),
)
assert tuple(map(sum, zip(*S16_INDUSTRY_APPROVED))) == (750, 11, 5, 149)
S16_AG01_BASIC_G_DISCOUNT = 20
S16_INFLUENCE_REPLACEMENT_G = 50
S16_OIL_PURCHASE_U_PER_O = 3  # S13-B inherited trial fee; NOT on direct grants

@dataclass(frozen=True)
class IndustryExpectation:
    level: int
    base_g: int
    paid_g: int
    paid_o: int
    paid_i: int
    replaced_i: int
    awarded_vp: int

def expected_industry(level, influence_available, ag01=False):
    """Pure canonical calculator using only level, available I and AG-01."""
    if type(level) is not int or not (1 <= level <= 5):
        raise ValueError("invalid level")
    if type(influence_available) is not int or influence_available < 0:
        raise ValueError("invalid I")
    basic, oil, influence, vp = S16_INDUSTRY_APPROVED[level - 1]
    basic_after_discount = max(0, basic - (S16_AG01_BASIC_G_DISCOUNT if ag01 else 0))
    use_i = min(influence, influence_available)
    missing = influence - use_i
    return IndustryExpectation(level, basic, basic_after_discount + missing * S16_INFLUENCE_REPLACEMENT_G,
                               oil, use_i, missing, vp)

def verify_industry_event(event):
    """Expected debit/level/VP derived exclusively from PRE state and E26I literals."""
    assert event["action"] == "INDUSTRY_DEVELOP"
    n = event["player"]
    pre, post = event["pre_state"], event["post_state"]
    level = pre["industry_levels"][n] + 1
    x = expected_industry(level, pre["influence"][n], pre["agenda_01"])
    p, q = pre["players"][n], post["players"][n]
    observed = (p["G"] - q["G"], p["O"] - q["O"],
                pre["influence"][n] - post["influence"][n], q["VP"] - p["VP"])
    expected = (x.paid_g, x.paid_o, x.paid_i, x.awarded_vp)
    assert observed == expected, (f"CANONICAL_MISMATCH_{n}_L{level}", expected, observed)
    assert post["industry_levels"][n] == level
    assert n in post["industry_closed"]
    assert post["industry_rounds"][n] == pre["industry_rounds"][n] + [pre["round"]]
    # Industry base expenditure and I->G substitution never issue U.
    assert post["U_created"] == pre["U_created"]
    assert post["U"] == pre["U"]
    return {"round":pre["round"],"nation":n,"level":level,
            "expected_G_O_I_VP":list(expected), "actual_G_O_I_VP":list(observed),
            "status":"PASS"}

def verify_purchase_event(event):
    assert event["action"] == "INDUSTRY_OIL_PURCHASE"
    n = event["player"]
    pre, post = event["pre_state"], event["post_state"]
    p, q = pre["players"][n], post["players"][n]
    count = q["O"] - p["O"]
    assert type(count) is int and count >= 1
    old_price = max(8, 20 - p["D"] - (2 if n == "N01" else 0))
    assert p["G"] - q["G"] == count * old_price
    assert post["U_created"] - pre["U_created"] == count * S16_OIL_PURCHASE_U_PER_O
    return {"nation":n,"oil":count,"G":count*old_price,"U":count*3}
