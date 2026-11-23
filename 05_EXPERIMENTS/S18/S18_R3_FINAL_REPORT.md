# S18-R3 — Military planning, legal competitive instant victory and independent audit

**Disposition: IMPLEMENTATION AND LEGAL MILITARY WIN PATH PASS; FOUR-AXIS STATISTICAL ROBUSTNESS STILL INCOMPLETE.** This report does not authorize PR merge, balance promotion, changes to numeric rules or a human timer.

## 1. Version and pristine-history boundaries
- Starting PR #15 audited R2 HEAD: `b8a2fd499eb6d22941b8e2a803aaf473f437b606`, based on original main `baa4c00a9971140a354c9e38175904c29e341532`. Main was not targeted for any R3 write.
- Entire S17 integrated engine unchanged SHA-256 `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1`, independently checked by all new workflow CI.
- Preserve S16 P1–P12D and E1–E45S, E25A/E26I S16-ONLY TRIAL APPROVED, P10I PROVISIONAL, military original M125/opponent sum/self action/MIL-VICTORY/O upkeep; DEC109 U and all nation fixed powers/ultimates/objectives. No historical AI, official DEC, old numeric profile, or R1/R2 original trace modified.
- New S18-only files: `03_ENGINE/agents/S18_R3_MILITARY_AGENTS.py`, `S18_R3_V02_MILITARY_AGENTS.py`; `04_TESTS/S18/S18_R3_COMPETITION.py`, `S18_R3_REPLAY.py`, `S18_R3_V02_COMPETITION.py`, `S18_R3_V02_REPLAY.py`; `05_EXPERIMENTS/S18/S18_R3_PREREGISTRATION.md`, `S18_R3_FINAL_REPORT.md`; `.github/workflows/s18_r3_military.yml`, `s18_r3_v02.yml`. No old R2 code edited.

## 2. R2 representative failure — original event traces, no reconstructed imaginary turn
`s18-r2-v03-competitive-results` artifact ID 14786565504, game `S18-R2-r2-adaptive-18105-rot2`, military N01: NORMAL VP0, final M80 (B53,S27). Opening G180/O2/P50/Q60, placed BOTH reinforcement spaces, MIL-M-B1/B2, MIL-H-S, NU-01 and twice ECON-F. R1 B actions total -12 P, natural political -10 then R2 opening P28 and gold rate50; at R2 opening G86/O4 and M42. From R2 through R5, repeated REINFORCE-A, MIL-U-O, POL-F, ECON cash; R6 extra reinforced workers and repeated ECON-F **did not buy any military B/S**, leaving M80. The first observable systemic bottleneck is early political-rate impairment after aggressive B investment; a second is the action budget locked into oil and low-rate ECON-F after funds declined. R2 military was not forced to take over the market. These are competing-policy resource constraints; no evidence of an illegal rule state.

## 3. Military-policy mechanisms
R3-v0.1 `S18-R3-military-horizon-v0.1`: finite-horizon public/own-resource forecast: enemy M sum plus projected growth; income lost if current P and 1 B action cause next-round caution/riot; current/future B upkeep oil; affordability and first legal R4–R6 victory-slot; reinforcement marginal worker; distinct B/S/G/P/O opportunity ranking. Own-turn victory only when original engine admits it. D3 contest agents are only used for a separately labeled opponent arm, never D1/D2.

R3-v0.2 `S18-R3-military-income-forecast-v0.2`: after an independently observed v0.1 failure, **newly preregistered** revision on fresh seeds. Forecast *two* planned -6P B actions and next -10 natural loss, strongly prioritize early legal POL-U when this would protect rate100, use POL-F fallback, penalize B if it would sacrifice next-round cash, downweight redundant stockpile O. All coefficient changes are **AI preferences only**; engine and R2-v0.3 comparator immutable. Success was not used to filter a seed.

## 4. Frozen experiment design, statistics and receipts
Detailed preregistration (committed before each run) at `S18_R3_PREREGISTRATION.md`.

| Cohort | New seeds | Rotation | Military arms | Opponent agents | Actual main / PASS | End |
|---|---|---|---|---|---|---|
| D1/D2 v0.1 | 18201–18204 | 0,1,2,3 | R2/R3-v0.1 | fixed S18R2Agent v0.3 economic/political/research | 32/32 | NORMAL32 |
| D3 v0.1 | 18205–18206 | 0,1,2,3 | R2/R3-v0.1 | same legal R3 contest policy in both arms | 16/16 | NORMAL16 |
| D1/D2 v0.2 | 18207–18210 | 0,1,2,3 | R2/R3-v0.2 | fixed S18R2Agent v0.3 economic/political/research | 32/32 | NORMAL31, MILITARY1 |

Total **80 real main 4-country games / 80 PASS / 0 BLOCKED**, across **10 unique RNG seeds** (4+2+4 independent seed clusters). Each cohort's 2-game pilot duplicates main conditions; 3+2 deterministic replay games are checks **not additional independent games**. Every national specialization assigned once per match, four national-policy rotations; this is not complete 24-seat factorial. Paired policy variations under same seed/rotation are deliberately correlated; 80 legal executions `!=` 80 independent RNG sample units. Each version must be reported separately; v0.1 and v0.2 cannot be pooled as one policy.

- v0.1 actual successful CI: https://github.com/wonny0801/strategy-boardGame/actions/runs/45108373743 , artifact `s18-r3-military-competition` ID14788915762. Both D1/D2 and D3 actual game/original raw event hashes; replay3/3.
- v0.2 actual successful CI: https://github.com/wonny0801/strategy-boardGame/actions/runs/45108635346 , artifact `s18-r3-v02-military-followup` ID14788766828. D1/D2 32 actual matches, replay2/2.
- Python3.11, unchanged engine checksum, S17-R2 atomic/mutation oracle, historical regression, per-event P/G/O/B/S/U continuity, industry approved costs, AG04/TX, legal worker placement, normal/abrupt-military final ledger verified. Each batch is fail-closed `set -o pipefail`. Invalid games would appear in failures.json and exit nonzero, excluded from rates.

## 5. Actual military milestone frequencies — independent legal-event observation only

| Campaign (each arm game count) | M80 | M100 | M125 | M125 above all opponent M combined | + oil enough | owns MIL-VICTORY | all win-ready | military auto-end |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D1/D2 R2 comparator 16 | 9 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| D1/D2 R3-v0.1 16 | 16 | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| D3 R2 comparator 8 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| D3 R3-v0.1 8 | 8 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| D1/D2 R2 comparator new 16 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| D1/D2 R3-v0.2 16 | 16 | 13 | 3 | 3 | 1 | 2 | 1 | **1** |

The 3 M125 reaches were **all N03**, the nation with unique oil-sensitive +6 military correction and NU-05/NU-06 abilities. The 3 boundaries included TWO oil-shortfall failures; a stage M125 alone is explicitly NOT military victory. One took MIL-VICTORY and subsequently raised B, but with O9 vs new upkeep14 (seed18207 R6). One reached M126, enemy sum57 but O7 vs upkeep14 (seed18208 R6). Only the third satisfied all.

## 6. One fully legal competitor-triggered military victory — primary R3 finding
**Game** `S18-R3V02-r3v02-standard-18210-rot0`; seed18210 / rotation0; policy R3-v0.2; N03 military. Four countries compete in genuine legal 5-round sequence. **End: MILITARY in R5; winner N03 despite low VP2, no final settlement.**

- N03 owns legal one-use national NU-05 (O+6) and NU-06 (S+12), chooses them legally; political recovery POL-U/POL-F held gold income rate at 100% through round 5.
- R1–R4 military M advances 20→58→71→90→109. At round5 before the final sequence, uses legally earned extra action, free oil and cash, buys 1 then 3 oil with real G and corresponding U creation.
- Engine event **step254**: places `MIL-VICTORY`, occupying the unique military victory slot for N03 at M115 and O10; this does not immediately win.
- **step258**: on N03's later own legal worker action, pays G55 to occupy `MIL-M-B1`: B65→75; N03 M115→**125** (B75+S44+C6); opponent total M **57**; own O10 vs mandatory B75 upkeep **9**. No external state injection.
- **step259**: actual S17 `MILITARY_AUTO_END` for N03. Engine's ending branch MILITARY, original event SHA-256 `948006d5d5ad17888ca4932869f03707f6997be18feeb2fc8d6322fb41014a7d`.
- U ledger across full game: created21, paid3, destroyed18 at instant end, outstanding0. MILITARY_AUTO_END is **last raw event**. No subsequent ROUND_END/DEC109/AGENDA/INDUSTRY/FINAL_6R. All current game fields were legally acquired, no forced M/O/VP.
- Matched **unchanged R2-v0.3 military** under same seed and rotation: NORMAL after six rounds, economy wins VP197, military N03 M86/VP-8. Different opponent outcomes after military decision divergence are expected; matched-path contrast alone does not establish a universal causal win rate.
- R3 winning path specifically uses N03 powers. R3-v0.2 final max military M across other three assigned nations: N01 105, N02 89, N04 105; this national dependence is a core robustness limitation.

## 7. Competitive performance by cohort
| Actual cohort (arm N) | Economic wins | Political wins | Military wins | Research wins | Military mean final M | Military mean final P | Military mean VP |
|---|---:|---:|---:|---:|---:|---:|---:|
| D1/D2 R2 original 16 | 11 | 4 | 0 | 1 | 77.69 | 21.88 | -7.50 |
| D1/D2 R3-v0.1 16 | 12 | 4 | 0 | 0 | 79.94 | 13.00 | -7.75 |
| D3 R2 8 | 5 | 2 | 0 | 1 | 74.75 | 26.00 | -1.00 |
| D3 R3-v0.1 8 | 7 | 1 | 0 | 0 | 75.50 | 12.50 | -7.75 |
| D1/D2 R2 fresh 16 | 9 | 4 | 0 | 3 | 79.50 | 26.50 | -2.50 |
| D1/D2 R3-v0.2 fresh 16 | 6 | 4 | **1** | 5 | 89.44 | 30.63 | 18.19 |

Mean final VP is descriptive, and the R5 early military-ending game has no normal final VP settlement, so averaging VP does **not** equate the terminal VP scoring mechanics. Economic R2 opponents still lawfully reach stage4 in 15/16 v0.2 arms and stage5 4/16; research TX remains S17 contested and is acquired by research agent in these cohort results. No code or policy change to economy/politics/research in D1/D2.

## 8. Normal vs military and first bottleneck audit
R3-v0.1: higher initial M milestones, but final P mean13 indicates political-support underbudgeting; often used too many free MIL-F/O moves once income impaired, and a transient M103 can revert after insufficient upkeep. That is AI planning (A), not automatically a rule imbalance (C). Original full per-decision trace captures all legal actions, selected top5 and full new policy score table, slot occupancy and oil purchase. The first loss is the R1–R2 political breakpoint, with subsequent missing cash and B/S actions.
R3-v0.2: predicted 2-B natural P loss brought R4 military rate100 in 16/16 games, compared with R2 comparator 10/16; stronger +20 POL-U early or POL-F backup, keeping legal funds for premium investment. M125 then reached 3/16, but oil at end was still insufficient in 2/3 and victory slot timing is also binding. These 2 are NOT wins. Opponent total M was 57 in each demonstrated N03 threshold case; constraint not opponent military buildup but lawfully paid O / reserve M timing. Other countries did not reach M125, so country-specific ultimate efficiency may materially contribute.
D3 opponent soft contest policy: R3-v0.1 under contested arm saw 25 actor decision snapshots with MIL-H-S occupied by a rival, baseline R2 arm saw zero such snapshots; endogenous threat changes alter contest incentives. This is **legal observed slot denial**, but no successful opponent market takeover in D3; U capture/denial by market owner remains NOT OBSERVED. No D3 test of v0.2, so v0.2's resilience to this opponent policy remains NOT RUN. No market acquisition compelled on military side.

## 9. Invariants, commands, independent audit requirements
```bash
# Original R3-v0.1 frozen run:
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R3_COMPETITION.py --output /tmp/r3_original --seeds 18201,18202,18203,18204 --rotations 0,1,2,3 --versions r2,r3 --mode standard
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R3_COMPETITION.py --output /tmp/r3_contested --seeds 18205,18206 --rotations 0,1,2,3 --versions r2,r3 --mode contested
# Revised R3-v0.2 frozen new seeds:
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R3_V02_COMPETITION.py --output /tmp/r3_v02 --seeds 18207,18208,18209,18210 --rotations 0,1,2,3 --versions r2,r3v02 --mode standard
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R3_V02_REPLAY.py
PYTHONPATH=03_ENGINE python 04_TESTS/S17/S17_R2_ATOMIC_AND_MUTATION_TESTS.py
python 04_TESTS/RUN_VERIFIED_REGRESSION.py
```
The supplied zip artifacts have `results.json`, `summary.json`, `failures.json`, complete `jsonl.gz` original engine event trace, R3 decision/legal top candidates/full scores and per-round ledger. Check raw event `step258` and `step259` for game18210 rotation0 against SHA before trusting the aggregated claim.

## 10. P0/P1/P2, interpretation and director review
| Level | Classification | Finding |
|---|---|---|
| P0 | engine rule defect | **None discovered** under independent observed tests |
| P1 | competitiveness | **One authentic military instant win** establishes possibility vs live economic/political/research agents, but only N03/one of four independent seeds and one of sixteen correlated rotations; cross-national strength and opponent policy robustness still INCOMPLETE |
| P1 | experiment | 10 distinct seed clusters split over 3 *different* policy/opponent setups; no grounds to pool versions, seats or D3 contest to claim win-rate precision |
| P2 | AI | Other three military-assigned nations could not reach 125; R3-v0.2 other oil-boundary cases lost because O below upkeep despite M125 |
| P2 | D3/market | opponent military/slot competition observed but market U foreclosure not observed; R3-v0.2 against D3 not run |
| P2 | gameplay timing | human playtest and turn timer policy outside scope |

**A (AI planning): supported** by R2/v0.1 deficits and R3-v0.2 successful repair. **B (legal competition): observed** from high-efficiency-space contest, no proof of general denial. **C (structural balance defect): NOT ESTABLISHED** from small controlled samples or N03-specific success. No A/B/C gameplay rule modification submitted; R3 change only new S18 AI/test files.

**Independent director conclusion requested:** legal R3-v0.2 military victory path verification **PASS if raw event evidence independently corroborates**, but full four-national military competitiveness **INCOMPLETE** pending broader seeded national and opponent-policy tests; PR #15 remains **Draft/unmerged**, no promotion of trial/provisional status, no new numeric rules and no human timer implementation. User's separate explicit approval is required before any merge.
