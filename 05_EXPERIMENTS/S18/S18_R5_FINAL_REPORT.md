# S18-R5 — National specialization fit, military cost envelope and structural design audit

**Proposed director verdict:** SOURCE/ENGINE/LEGAL-COMPETITION **PASS**; actual non-N03 *normal-VP* wins observed through hybrid INDUSTRY/POLITICAL strategy; non-N03 pure military M125 instant wins **NOT OBSERVED**; structural balance **RISK CANDIDATE, NOT CONFIRMED RULE DEFECT**. PR #15 remains Draft/unmerged. No gameplay numeric change.

## 1. Immutable GitHub basis and historical stratification
- Original R4 audit HEAD `06076ecf82f074ee34ac2f0d056c979fb9a7fca7`, original main `baa4c00a9971140a354c9e38175904c29e341532`; work ONLY on existing S18 Draft PR #15. No main writes. SHA256 of unchanged `03_ENGINE/S17_S16_INTEGRATED_ENGINE.py`: `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1`, checked by R5 workflow.
- Unchanged S16 P1–P12D, E1–E45S; E25A/E26I *S16-ONLY TRIAL APPROVED*, P10I *PROVISIONAL*. Unchanged military M125/opponent sum/self legal action/victory slot/O upkeep; U DEC109 (G not VP), nation capabilities, ultimate, objectives, TX, industrial resource costs. No retrospective old data editing.
- Preserve by version/opponent: R1 original 32 attempted with only 16 distinct R1 trajectories; R2 v0.2 64 (4 unique seeds) and v0.3 64 (4 fresh seeds), distinct policies; R3 v0.1 48 (4 base +2 contest seeds), R3 v0.2 32 (4 fresh seeds); R4 64 (4 base+2 original D3+2 enhanced D3 seeds); R5 new 64 (4 base+2 original D3 seeds). **DO NOT pool these into a single military win rate**; the randomized policy, seats, political/industry scenarios and opponents differ.
- R3 original N03 military win at seed18210 rot0 independently audited in R4 original event step254/258/259, SHA `948006d5d5ad17888ca4932869f03707f6997be18feeb2fc8d6322fb41014a7d`; R4 original 64/64 PASS, 4 N03 military wins; N01/N02/N04 M125/win0, R4 base military peaks116/111/109 respectively. N03 original oil-shortfall 18207 M129/O9 vs upkeep14 and 18208 M126/O7 vs14, independently reproduced. R4 independently observed D3 MIL-H-S/MIL-U-O/MIL-VICTORY placement, no market takeover.

## 2. Source-derived country economics (game rule values, not strategy approval)
S13/S17 unchanged source `START`, `GENERAL`, original NU and `refresh()` yield:

| National identity | Start G/O | Start B/S | Military-relevant innate/ultimate | Other specialty |
|---|---:|---:|---|---|
| N01 | 120/2 | 15/0 | NU-01 +75G, 1 worker; oil unit price -2G vs comparable base where D identical | economy gold/Q objective NF20 at Q>=100 |
| N02 | 135/2 | 15/0 | NU-03 +25P (and political gain bonus +4 when political action), NU-04 +12 VP under P>=65 | NF20 when P>=70 |
| N03 | 120/4 | 15/5 | NU-05 +6O, NU-06 +12S, conditional +6 military C *only while O>=8* | NF20 for M>=100; original objectives, oil+S direct synergy |
| N04 | 120/2 | 15/0 | NU-07 +28R, NU-08 +16VP only with R>=155; starting R18 | NF20 for R>=235 |

Source rules: MIL-M-B1 pay55G / gain10B / -6P / worker; MIL-M-B2 45G / +8B / -6P / worker; MIL-H-S 90G / +9S / worker, once per round and jointly occupied; MIL-F +3B worker; MIL-U-O +4O worker. Oil purchase own G at `max(8,20-D-(2 if N01 else 0))`, creates U 3 per O; military upkeep by B plateaus (0/2/5/9/14/20/25). Reinforce takes 1 worker and grants +2 temporary workers (net +1 placement), round-bound. MIL-VICTORY requires own slot placement R>=4 plus *subsequent own completed atom or own legal purchase* when >=125 > combined opponents and O>=upkeep. 6R worker/slot competition and P rate100/50/0 are material constraints.

N03 has a **conditional potential +23 M** from S5 (start) + S12 (NU-06, consumes 1 worker) + C6 (O>=8), compared with baseline N01/N02/N04 start S0/C0 and absent NU-06. NU-05 +6O costs one more worker and helps fund C threshold. This is NOT an always-on free 23M and ignores the other nations' distinct assets.

An independently computed **optimistic** bounded-slot source enumeration `S18_R5_COST_BOUND.py` assumes each premium B1/B2/S can be used at most once per round (max 6 each), considers original F +3B and NU-06 for N03, and ignores opponent occupancy, round budgets, price of oil, upkeep over time, future P impairment and timing. Min worker placements (including 1 MIL-VICTORY but excluding oil/P/economy/reinforce workers) and then lowest G among those minima:
- N01/N02/N04 **13 workers, 690G**, min-work solution B1 six, B2 four, H-S two, B107/S18/M125, 60 P loss, final B107 requires 20O upkeep.
- N03 **11 workers, 600G**, solution B1 six, H-S three, NU-06 once, B75/S44/C6/M125, 36 P loss, final B75 upkeep 9O **plus conditional O>=8**.
The 2 worker/90G/P24 plus end-stage 11O upkeep difference **illustrates source potential only**. Such a combination may be impossible in actual 6R contested game due to workers, income, P thresholds, oil and occupied slots. It is neither a legal 6R witness nor proof of infeasibility elsewhere. The minimum-G solutions using extensive free MIL-F have much higher worker counts and must not be misrepresented as cost-effective feasible paths. This bound does not grant NU or alter rules.

## 3. Critical difference: military instant victory vs NORMAL VP
Original engine `FINAL_6R` gives P ranking 20/12/6/0, national fixed NF20 on nation-specific condition, chosen objective NO10/25 conditional, exclusive TX floor(.2R), plus legally earned early VP (industry stage gains, legal NU/achievements) and starting differential VP. **There is no generic VP for high B/M**, and **U paid to military leader is GOLD, not VP**. Military may fund other sectors using U, but without a source-specific event chain we cannot call industry VP military-earned VP. Military market takeover forbidden to force. Normal VP path relies on industry/P/national goals, not simply M rank.

R5 isolates 3 S18 policy variants for the military-assigned nation only:
- **r4** immutable previous oil-aware direct M125 immediate victory plan;
- **normal_vp** first aims to retain military lead M~55+ (N03 aims NF100), thereafter uses legal P/income/industry and national NU to chase NORMAL final VP, without direct fake military VP; its ability to legally `industry_develop` stage3/4 follows S17 original API, no state injection;
- **hybrid** R4 instant plan first, uses explicitly optimistic remaining M/time estimate to switch to normal_vp legal industry/P/cash when 125 seems out of realistic reach.
All three choose available normal game actions, no national powers swapped and no alteration to the frozen economic/political/research opponent agents. `normal_vp` is a **military-started diversified/industry strategy**, not evidence of self-sufficient military normal VP. All national NUs used only by their legal owners.

## 4. R5 preregistration and actual 64 4-nation executions
Preregistered file `S18_R5_PREREGISTRATION.md` committed BEFORE new policy/runner or any R5 CI. Fixed unique seeds:
- Standard opponents frozen R2-v0.3; seeds **18501–18504**, 4 national/seat rotations × military-only variants r4,normal_vp,hybrid = **48/48 PASS**, NORMAL42, MILITARY6; unique RNG clusters4.
- Original R3 D3 counterplay opponents (frozen); seeds **18505–18506**, 4 rotations × variants r4,hybrid = **16/16 PASS**, NORMAL14, MILITARY2; unique RNG clusters2.
- Total **64/64 legally completed**, **56 NORMAL / 8 MILITARY / 0 BLOCKED**, 6 distinct independent seed clusters; same seed paired arms and national rotations are correlated. Pilot2 overlaps main, same-input replay4/4 NOT extra games. No win conditioned seed search, no altered opponent policies in primary, no synthetic states.

**Observed 16-match standard cohort each military strategy**:
| Military policy | Economic wins | Political wins | Military NORMAL wins | Military immediate wins | Research wins | End conditions |
|---|---:|---:|---:|---:|---:|---|
| original R4 | 8 | 3 | 0 | **4** | 1 | NORMAL12 / MILITARY4 |
| normal_vp | 7 | 0 | **7** | 0 | 2 | NORMAL16 |
| hybrid | 7 | 1 | **3** | **2** | 3 | NORMAL14 / MILITARY2 |

Country cross standard (4 matched seed rotations per national assignment per policy):
| Military-assigned nation | R4 immediate | normal_vp NORMAL winner | hybrid NORMAL winner | hybrid immediate |
|---|---:|---:|---:|---:|
| N01 | 0/4 | **2/4** | 0/4 | 0/4 |
| N02 | 0/4 | **4/4** | **3/4** | 0/4 |
| N03 | **4/4** | 0/4 | 0/4 | **2/4** |
| N04 | 0/4 | **1/4** | 0/4 | 0/4 |

NO evidence non-N03 reaches M125: R4 base 4 M125 all N03, normal_vp M125 0 (by explicit conservative policy), hybrid M125 2 both N03. Do not state normal VP national wins prove military path itself; rather they prove these national identities possess alternative legal winning specialization paths against frozen opponents.

**Base VP provenance examples independently checked against raw event ledger:**
- N02 normal_vp 4/4 wins VP127/125/129/145. In sample seed18501 rot1 VP127: `INDUSTRY_DEVELOP` +79VP (stages1–4), legal N02 NU-04 +12VP, `FINAL_6R` +22VP (POL_FINAL12+NO10; NF0), plus initial VP; final M65, industry4. **Stage4 industry—not military strength—is the dominant VP source.**
- N01 normal_vp wins seed18502 and 18503 rot2 with VP101; stage4 industry +79VP, POL_FINAL +12VP, initial VP10, final M61/58, no purely military VP awarded.
- N04 normal_vp wins seed18504 rot3 with VP97; stage4 industry +79VP, POL_FINAL +12VP, starting VP6, final M57. N04 research/national ultimate could diversify differently in future; this trial did not prove military-value contribution to that normal win.
- Hybrid N02 actual normal wins 3/4 (e.g. seed18501 rot1 VP101 stage3 industry +33, NU-04 +12, FINAL_6R +42 including NF20+NO10+POL_FINAL12 plus initial). This is multi-domain conversion of early military into VP, **not immediate military victory**.
- Overall normal_vp military-assigned mean industry event VP **67.5** across 16, final VP mean **95.5**; research still claims TX16/16, economic opponent reaches stage4 16/16 (stage5 4/16), political opponent chair active. No modifications to other policy code.

**D3 counterplay 8 matches per military policy, kept separate:** R4 military immediate1/8 (N03 only), NORMAL military wins0; hybrid military immediate1/8 (N03), normal military wins2/8 (N02), other economies win5/8 vs4/8 respectively. Rival legal MIL-H-S occupied 8 (R4 arm) versus 4 (hybrid) across 8 games; rival MIL-U-O 7 vs4. Different strategy trajectory affects opponent threat and hence opportunistic slot pressure. No confirmed market takeover in either arm, so DEC109 market U foreclosure is NOT OBSERVED. These D3 results do not imply direct causal estimate of slot denial or D3 robustness generally.

## 5. Structural diagnosis (A/B/C), user decision and merge
**A — AI plan issue: supported.** Original R4 military direct policy N01/N02/N04 spends limited late actions chasing M125, with P/oil and premium-slot opportunity costs and several maintenance-induced B reductions. R5 normal_vp demonstrates legal alternative complete 4-nation matches where those nation/policy pairings win by redirecting cash/workers to industry/P. This does not prove direct military instant win legal path exists for each nation.

**B — intended national specialization: supported as an explanation, not final fairness approval.** N03 has massive *conditional* one-use S/O/C synergy which source-rule optimistic lower bound confirms materially reduces investment burden. Other nations have economic/political/research alternative options, and N01/N02/N04 have *normal VP victories* with industry/P strategy. Their victory mix differs by power and opportunity costs. Specialization difference is not automatically a game balance bug.

**C — structural balance risk candidate, NOT established defect.** Military instant victory currently observed only N03 across R1–R5 actual competition; the non-N03 'military' NORMAL winners primarily win with **industry VP79**, not an independent high-M/U normal scoring lane. Thus the intended four-specialty victory diversity under all national assignments remains unproven. True structural defect would require stronger independent evidence that rational legal non-N03 military routes are dominated or infeasible, not just these AI failures and six seed clusters. No national military powers, M125, U/DEC109, VP or oil rules changed.

**Potential director options ONLY IF future design decision required:** (A) preserve rules, improve per-nation military optimized action+oil planning and independent legal path search; (B) accept deliberately asymmetric nation→specialty matchups and communicate strategic tradeoffs to users; (C) propose a separate test-only non-mandatory military NORMAL scoring design after objective proof of structural imbalance, requiring explicit user approval first. **Recommend A evidence collection, not implementing C.** No immediate DEC/user numeric rule approval necessary from R5 results. Human trials still absent.

## 6. Independent oracles, reproducibility, boundary
The new R5 workflow `.github/workflows/s18_r5_structural.yml` runs Python 3.11 compile, unchanged S17 SHA, S13/S13B historical original regression, S17 atomic/mutation oracle, original R3 legal R5 self-turn ending replay, source-derived optimistic cost bound, 48+16 fixed-budget actual 4-player games, original 64 raw uncompressed event SHA & post-states/invariants, U created/paid/destroyed ledger, industrial approved cost, AG04/TX, legal/worker/slot, normal FINAL_6R exactly once, military terminated immediately and **no** post-action political/industry/DEC109/final, replay4 exact original-event hashes.

```bash
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17 python 04_TESTS/S18/S18_R5_COST_BOUND.py
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R5_COMPETITION.py --output /tmp/r5_normal --seeds 18501,18502,18503,18504 --rotations 0,1,2,3 --versions r4,normal_vp,hybrid --mode standard
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R5_COMPETITION.py --output /tmp/r5_d3 --seeds 18505,18506 --rotations 0,1,2,3 --versions r4,hybrid --mode original_d3
python 04_TESTS/S18/S18_R5_INDEPENDENT_AUDIT.py --directories /tmp/r5_normal /tmp/r5_d3 --output /tmp/r5_audit.json
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R5_REPLAY.py
```

Artifacts include summary/results/failures, original `.jsonl.gz` per game, complete decision legal action and top scores, military_rounds plus every original U/VP event, independent `r5_independent_audit.json`, source bound, historical and replay results. Scores and Monte Carlo cohorts are evidence of specific AI behavior, not an empirical proof of all human optimal strategies.

**Suggested independent director ruling:** R5 structural implementation/execution PASS if new HEAD CI + artifact verified; national-victory *diversification* PASS for legal NORMAL VP paths, pure military immediate cross-nation INCOMPLETE, structural-balance risk OPEN (not P0 or unilateral rule change), PR #15 DRAFT/UNMERGED. Independent auditor should check that N01/N02/N04 winning VP events are predominantly INDUSTRY_DEVELOP rather than mislabeled MILITARY U/VP, R5 optimistic cost bound is not claimed as legal witness, all sample/seed cohorts remain separate, and S17/DEC/trial numeric boundaries stay untouched.
