#!/usr/bin/env python3
"""S17-R1 independently stated property and edge tests (synthetic fixtures are NOT E20P evidence)."""
import json
from S17_S16_INTEGRATED_ENGINE import S17Game,CARDS,NAMES
from S17_R2_CANONICAL_ORACLE import S16_INDUSTRY_APPROVED as INDUSTRY, verify_industry_event

REPORT=[]
def check(name,fn):
    try:
        details=fn()
        REPORT.append(dict(name=name,status="PASS",details=details))
    except Exception as ex:
        REPORT.append(dict(name=name,status="FAIL",error=repr(ex)))

def prepared(seed=17501,rounds=0,policy="ECON-F"):
    g=S17Game(seed=seed)
    for k in range(rounds):
        ready(g,policy)
        g.begin_agenda(card=CARDS[k])
        ballot(g,"AGAINST")
        while g.industry_current():g.industry_pass(g.industry_current())
        g.settle_round()
    ready(g,policy)
    return g

def ready(g,policy="ECON-F"):
    g.start_round()
    while g.current() is not None:
        n=g.current()
        assert g.place(n,policy) is True
        g.finish_action(n)
        assert g.invariant()

def ballot(g,mode):
    order=g.vote_order()
    for i,n in enumerate(order):
        side=mode if mode!="TIE_VOID" else ("FOR" if i<2 else "AGAINST")
        base=min(1,g.influence[n])
        assert g.vote(n,side,base=base)
        assert g.invariant()

def test_card_conservation():
    g=prepared()
    assert len(g.deck)==6 and g.invariant()
    g.begin_agenda(card="AG-01")
    assert len(g.deck)==5 and len(g.discard_pile)==0
    assert g.agenda_card=="AG-01" and g.invariant()
    for j,n in enumerate(g.vote_order()):
        assert g.vote(n,"FOR",base=min(1,g.influence[n]))
        assert g.invariant(),("vote",j)
    assert len(g.discard_pile)==1 and g.agenda_card in g.discard_pile
    assert g.invariant()
    return "public card counted once during agenda, discard once after"

def test_closed_and_purchase():
    g=prepared(seed=17502)
    g.begin_agenda(card="AG-02");ballot(g,"FOR")
    n=g.industry_current();pre=g.snap()
    assert g.industry_develop(n)
    e=g.events[-1];post=e["post_state"]
    assert e["action"]=="INDUSTRY_DEVELOP"
    assert n in post["industry_closed"] and post["industry_index"]==1
    assert post["industry_levels"][n]==1 and post["players"][n]["VP"]-pre["players"][n]["VP"]==4
    n=g.industry_current();before=g.snap()
    assert g.industry_pass(n)
    e=g.events[-1]
    assert e["action"]=="INDUSTRY_PASS" and n in e["post_state"]["industry_closed"]
    assert e["post_state"]["industry_index"]==2
    return "success and pass events include CLOSED state"

def test_rejection_open_no_refund():
    g=prepared(seed=17503);g.begin_agenda(card="AG-01");ballot(g,"AGAINST")
    n=g.industry_current()
    p=g.p(n);price=max(8,20-p.D-(2 if n=="N01" else 0))
    count=p.G//price
    assert count>0 and g.industry_purchase(n,count)
    after_purchase=g.snap()
    assert not g.industry_develop(n)
    e=g.events[-1];assert e["action"]=="INDUSTRY_REJECT" and e["legality"] is False
    assert e["pre_state"]==e["post_state"]
    assert e["post_state"]==after_purchase
    assert g.industry_current()==n and n not in g.industry_closed
    assert g.U_created==3*count and g.p(n).O==after_purchase["players"][n]["O"]
    assert g.industry_pass(n)
    assert g.U_created==3*count
    return dict(purchased=count,issued_U=g.U_created,reason=e["skip_reason"])

def test_votes_cost_and_illegal():
    g=prepared(seed=17504);g.begin_agenda(card="AG-03")
    order=g.vote_order();n=order[0];before=g.snap()
    assert not g.vote(order[1],"FOR") and g.snap()==before
    assert not g.vote(n,"FOR",base=99) and g.snap()==before
    assert g.vote(n,"FOR",base=1,extra=2)
    e=g.events[-1]
    assert e["post_state"]["players"][n]["G"]-e["pre_state"]["players"][n]["G"]==-100
    assert e["post_state"]["influence"][n]-e["pre_state"]["influence"][n]==-1
    for other in order[1:]:assert g.vote(other,"AGAINST",base=1)
    assert g.agenda_result=="TIE_VOID" # three FOR vs three AGAINST
    assert g.p(n).G==before["players"][n]["G"]-100
    return "vote cost not refunded on tied 3:3"

def test_agendas():
    tested=[]
    for card in CARDS:
        for outcome in ("FOR","AGAINST","TIE_VOID"):
            g=prepared(seed=17510+int(card[-2:]))
            g.begin_agenda(card=card)
            prior=g.snap()
            ballot(g,outcome)
            assert g.agenda_result==outcome
            assert g.agenda_card in g.discard_pile
            assert g.invariant()
            if outcome!="FOR":
                assert not g.agenda_01 and not g.agenda_05
                assert all(v==0 for v in g.next_income_bonus.values())
                assert all(g.p(n).O==prior["players"][n]["O"] for n in NAMES)
                assert all(g.p(n).R==prior["players"][n]["R"] for n in NAMES)
            elif card=="AG-01":assert g.agenda_01
            elif card=="AG-02":assert all(g.p(n).O==prior["players"][n]["O"]+1 for n in NAMES)
            elif card=="AG-03":assert all(g.p(n).P==min(100,prior["players"][n]["P"]+10) for n in NAMES)
            elif card=="AG-04":
                assert all(g.p(n).R>=prior["players"][n]["R"]+2 for n in NAMES)
                es=[e["action"] for e in g.events]
                assert es.index("AG04_RESEARCH_SIMULTANEOUS")<es.index("AG04_TX_PRE_BATCH")<es.index("AG04_TECH_BATCH")
            elif card=="AG-05":assert g.agenda_05
            elif card=="AG-06":assert all(v==10 for v in g.next_income_bonus.values())
            tested.append(card+":"+outcome)
    return dict(cases=len(tested),outcomes=tested)

def test_tx_simultaneous():
    # Explicit SYNTHETIC tech threshold edge fixture; never counted as an actual game.
    g=prepared(seed=17530)
    for n in ("N01","N02"):g.p(n).R=318
    g.begin_agenda(card="AG-04")
    ballot(g,"FOR")
    e=next(e for e in g.events if e["action"]=="AG04_RESEARCH_SIMULTANEOUS")
    assert all(e["post_state"]["players"][n]["R"]-e["pre_state"]["players"][n]["R"]==2 for n in NAMES)
    pre=next(e for e in g.events if e["action"]=="AG04_TX_PRE_BATCH")
    assert pre["post_state"]["tx_owner"]==next(n for n in g.order if n in ("N01","N02"))
    assert g.tx_owner==pre["post_state"]["tx_owner"]
    return dict(owner=g.tx_owner,fixture="SYNTHETIC")

def test_tx_single_existing():
    for already in (False,True):
        g=prepared(seed=17531+already)
        g.p("N04").R=318
        if already:g.tx_owner="N02"
        g.begin_agenda(card="AG-04");ballot(g,"FOR")
        assert g.tx_owner==("N02" if already else "N04")
    return "single eligible and existing owner remain deterministic (synthetic)"

def test_t1_t4_and_worker():
    g=prepared(seed=17540)
    g.p("N01").R=38
    g.p("N02").R=88
    g.p("N03").R=255
    g.begin_agenda(card="AG-04",tech_choices={
        "N01":{1:"T1-04"},"N02":{2:"T2-04"},"N03":{4:"T4-04"}})
    ballot(g,"FOR")
    assert "T1-04" in g.p("N01").claimed
    assert g.p("N01").R==50
    assert "T2-04" in g.p("N02").claimed
    assert g.p("N02").temp==1
    assert "T4-04" in g.p("N03").claimed and g.p("N03").R==322
    assert g.tx_owner=="N03"
    for n in NAMES:assert g.industry_pass(g.industry_current())
    assert g.p("N02").temp==1
    g.settle_round()
    assert g.p("N02").temp==0
    return "T1-04 +10R, T4-04 +65R->TX, T2-04 agenda worker expires (synthetic)"

def test_ag06_no_r7():
    g=prepared(seed=17550,rounds=5,policy="POL-F")
    assert g.r==6 and "AG-06" in g.deck
    g.begin_agenda(card="AG-06");ballot(g,"FOR")
    assert g.agenda_result=="FOR"
    assert all(v==0 for v in g.next_income_bonus.values())
    assert ["NO_R7",0] in g.events[-1]["atoms"]
    while g.industry_current():g.industry_pass(g.industry_current())
    g.settle_round()
    assert g.ended=="NORMAL"
    return "R6 FOR/NO_R7, payment=0"

def test_industry_oracle():
    g=prepared(seed=17560);g.begin_agenda(card="AG-01");ballot(g,"FOR")
    n=g.industry_current();p=g.p(n)
    before=g.snap();assert g.industry_develop(n)
    ev=g.events[-1]
    expectedG=max(0,INDUSTRY[0][0]-20)+50*max(0,1-before["influence"][n])
    assert ev["post_state"]["players"][n]["G"]==before["players"][n]["G"]-expectedG
    assert ev["post_state"]["players"][n]["O"]==before["players"][n]["O"]-1
    assert ev["post_state"]["players"][n]["VP"]==before["players"][n]["VP"]+4
    assert ev["post_state"]["industry_levels"][n]==1
    return dict(expected_g=expectedG,observed_g=before["players"][n]["G"]-p.G)

def test_reshuffle_synthetic():
    # Synthetic deck exhaustion to exercise the rule not naturally reached in a six-round game.
    g=prepared(seed=17571)
    g.deck=[];g.discard_pile=list(CARDS)
    assert g.invariant()
    drawn=g.begin_agenda()
    assert drawn in CARDS and len(g.deck)==5 and len(g.discard_pile)==0
    assert g.invariant()
    ballot(g,"AGAINST")
    assert len(g.discard_pile)==1 and len(g.deck)==5 and g.invariant()
    return "reshuffle synthetic deck-only boundary, 6 cards conserved"

def test_invalid_draw_unchanged():
    g=prepared(seed=17572)
    before=g.snap()
    try:g.begin_agenda(card="AG-99")
    except Exception:pass
    else:raise AssertionError("invalid card accepted")
    assert before==g.snap()
    return "unknown card leaves phase and resources untouched"

def test_industry_i_substitution():
    g=prepared(seed=17573)
    g.begin_agenda(card="AG-01")
    ballot(g,"AGAINST")
    n=g.industry_current()
    # Spend the one issued influence in a legal vote before industry.
    # The existing ballot spent one I; deficit is therefore purchased directly for 50G.
    assert g.influence[n]==0
    before=g.snap()
    assert g.industry_develop(n)
    after=g.snap()
    base=INDUSTRY[0][0]
    assert before["players"][n]["G"]-after["players"][n]["G"]==base+50
    assert after["players"][n]["O"]==before["players"][n]["O"]-1
    assert after["players"][n]["VP"]==before["players"][n]["VP"]+4
    assert g.U_created==0
    return "voting consumed I; industry replaces missing I for 50G without U"

def test_ag05_reduced_upkeep():
    g=prepared(seed=17574)
    # Synthetic DEC109 boundary: isolated military B/O configuration, not E20P match.
    g.p("N03").B=40;g.p("N03").O=2;g.refresh()
    g.begin_agenda(card="AG-05");ballot(g,"FOR")
    while g.industry_current():g.industry_pass(g.industry_current())
    before=g.snap();g.settle_round()
    assert g.p("N03").O==before["players"]["N03"]["O"]-1
    assert g.p("N03").B==40
    return "synthetic AG05 reduces cost from 2O to 1O, not B/M"

def test_ag06_next_round_impairment():
    g=prepared(seed=17575)
    g.begin_agenda(card="AG-06");ballot(g,"FOR")
    while g.industry_current():g.industry_pass(g.industry_current())
    g.settle_round()
    # Synthetic political impairment at start of next R; do not label actual game.
    g.p("N01").rate=50
    old=g.p("N01").G
    g.start_round()
    assert g.p("N01").G-old==g.pay(g.p("N01").Q,50)+5
    assert all(v==0 for v in g.next_income_bonus.values())
    return "synthetic AG06 next-R 10G reduced to 5G by 50% impairment"

for name,fn in [
    ("G3_CARD_INVARIANT",test_card_conservation),
    ("G5_CLOSED_EVENT_STATES",test_closed_and_purchase),
    ("G5_REJECT_NO_REFUND",test_rejection_open_no_refund),
    ("G3_VOTE_COST_INVALID",test_votes_cost_and_illegal),
    ("G3_ALL_18_OUTCOMES",test_agendas),
    ("G4_TX_SIMULTANEOUS",test_tx_simultaneous),
    ("G4_TX_SINGLE_EXISTING",test_tx_single_existing),
    ("G4_TECH_CHAIN_WORKER",test_t1_t4_and_worker),
    ("G3_AG06_NO_R7",test_ag06_no_r7),
    ("G5_AG01_INDUSTRY_ORACLE",test_industry_oracle),
    ("G3_RESHUFFLE_SYNTHETIC",test_reshuffle_synthetic),
    ("G3_INVALID_CARD_UNCHANGED",test_invalid_draw_unchanged),
    ("G5_I_50G_SUBSTITUTION",test_industry_i_substitution),
    ("G3_AG05_UPKEEP_SYNTHETIC",test_ag05_reduced_upkeep),
    ("G3_AG06_INCOME_IMPAIRMENT_SYNTHETIC",test_ag06_next_round_impairment),
]:check(name,fn)

if __name__=="__main__":
    print(json.dumps(REPORT,ensure_ascii=False,indent=2))
    assert not [x for x in REPORT if x["status"]!="PASS"]
