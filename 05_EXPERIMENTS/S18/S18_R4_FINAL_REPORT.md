# S18-R4 — military country-dependent competitiveness & legal opponent counterplay

**Audit verdict recommended:** R3 original winning game **INDEPENDENT ORACLE PASS**, R4 executed rules/invariants **PASS**, national military broad competitiveness **INCOMPLETE**. No official DEC or rules change; PR #15 remains Draft and unmerged.

## A. Source integrity and immutable historical evidence
- Starting R3 audit HEAD `1921c45e19e397e654c71e86098bc8547154bc45`; base/main `baa4c00a9971140a354c9e38175904c29e341532`. Only new S18 R4 files committed on PR #15.
- S17 integrated engine SHA-256 `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1` remains untouched and verified in every R4 CI.
- S16 political P1–P12D, industry E1–E45S, E25A/E26I S16-ONLY TRIAL APPROVED, P10I PROVISIONAL preserved. Military 125, opponents-combined, own legal turn, MIL-VICTORY slot, oil upkeep, DEC109 U, national ultimates and abilities not changed. All R1/R2/R3 agents, experimental artifacts and old numeric trials preserved.

## B. Independently validated R3 R5 military victory — raw event oracle
Original R3-v0.2 historical artifact ID14788866666 (downloaded and raw-gzip independently inspected). Original uncompressed event SHA-256:
`948006d5d5ad17888ca4932869f03707f6997be18feeb2fc8d6322fb41014a7d`.
Game `S18-R3V02-r3v02-standard-18210-rot0`, 259 raw events:
- **254** legal N03 `MIL-VICTORY` occupancy at R5, M115, O10, not yet won.
- **258** legal subsequent N03 `MIL-M-B1`; pays G55 (G63→8), B65→75, S44, N03 legal conditional C6 (O≥8), M115→125. All opponents combined M57, O10 vs upkeep9; `MIL-VICTORY` still N03 owned. N03's own legal worker turns, no forced state.
- **259** `MILITARY_AUTO_END` as LAST event, no subsequent final VP/agenda/industry/DEC109. U created21, paid3, destroyed18, outstanding0. No original audit discrepancy.
- Independent R4 CI replay program `04_TESTS/S18/S18_R4_R3_WIN_ORACLE.py` checks all originals directly with unchanged R3-v0.2 runner and exact event hash. Historical oil shortfalls independently replayed: 18207 rot0 N03 M129/O9 vs upkeep14, 18208 rot0 N03 M126/O7 vs upkeep14. Both NORMAL, not wins.

## C. S18 R4 changes, no historical edits
- `03_ENGINE/agents/S18_R4_MILITARY_AGENTS.py`: R4-only military wrapper around *frozen R3-v0.2*: future legal B(+10/18) stepped upkeep, threshold-relative oil target, conditional C6 loss if N03 O<8, oil-vs-G/worker tradeoff, MIL-VICTORY opportunity, immediate vs projected legal affordable oil purchases. `S18R4CounterAgent`: soft rational opponent denial of military premium/4-O/cash/MIL-VICTORY; market approval evaluated only if B≥60 and G≥120, NEVER forced.
- `04_TESTS/S18/S18_R4_COMPETITION.py`: actual 4-country action/ballot/industry S17 loops, per-action legal scores, per-round G/O/P/rate/B/S/C/M/worker/slot/NU and event-derived U, original event SHA, country milestone, all opponent actions. If a legally chosen takeover is feasible, calls original `g.approve` during action-after; **no approved takeover occurred**.
- `04_TESTS/S18/S18_R4_R3_WIN_ORACLE.py` and `S18_R4_INDEPENDENT_AUDIT.py`: independent historical win check, each raw R4 event SHA/validity, military terminal evidence, U and per-round upkeep B-loss reconstruction, outcome sanity; `S18_R4_REPLAY.py` 3 complete deterministic event+decision cases.
- Workflow `.github/workflows/s18_r4_military.yml` independent S17 mutation/oracle + historical regression + SHA check + fail-closed fixed experiment + raw archive; preregistration `S18_R4_PREREGISTRATION.md` committed **before R4 implementation and execution**.

## D. Pre-registered 64 real 4-nation games, seed clusters and cohort separation
| Cohort | Seeds | Assignments | Versions | Actual legal games | NORMAL | MILITARY |
|---|---|---|---|---:|---:|---:|
| Base fixed opponents | 18401..18404 | rotations0–3 | R3-v0.2 / R4 | 32/32 | 28 | 4 |
| Original R3-D3 contest | 18405..18406 | rotations0–3 | R3-v0.2 / R4 | 16/16 | 16 | 0 |
| New legal enhanced D3 contest | 18407..18408 | rotations0–3 | R3-v0.2 / R4 | 16/16 | 16 | 0 |
| **Total** | **8 independent seed clusters** | 4 correlated rotations each | 2 paired military versions | **64/64** | **60** | **4** |

No pilot, replay, historical R1–R3 game counted as independent. The 4 nation rotations under same seed and the policy twin are correlated. Fixed nonmilitary opponents in base: R2-v0.3 economy/politics/research exactly unchanged; two separate contest cohorts are NOT added to base win rate. R4 is policy-only, not a modification of national unique powers. No outcome-based seed selection, no forced positive state.

CI original 64/64 SUCCESS https://github.com/wonny0801/strategy-boardGame/actions/runs/45110844164 artifact ID14789452288. CI additional independent historical & R4 raw audit SUCCESS https://github.com/wonny0801/strategy-boardGame/actions/runs/45111064270, artifact ID14789099871 with per-game `r4_independent_audit.json`.

## E. Nation-by-nation actual military outcomes
**Base, 4 games per nation per military policy version**:
| Nation military | R3-v0.2 military END | R4 military END | R4 observed peak M | R4 observed M125 | R4 legal maintenance B-reduction games |
|---|---:|---:|---:|---:|---:|
| N01 | 0/4 | 0/4 | 116 | 0/4 | 1/4 |
| N02 | 0/4 | 0/4 | 111 | 0/4 | 3/4 |
| N03 | 1/4 | **3/4** | 127 | **4/4** | 1/4 |
| N04 | 0/4 | 0/4 | 109 | 0/4 | 3/4 |

No military *normal VP* winner for any national assignment. N03 wins all four observed military end games (three R4 + one R3-v0.2). N03 started with S5 and uniquely has usable NU-05 +6 oil, NU-06 +12S, and conditional C+6 at O≥8. N01 has NU-01 +75G; N02 gets political recovery advantages; N04 has research-oriented NU and no identical military burst. **Do not transplant abilities across nations.**

Bottlenecks under R4 base based on original per-round states:
- **N01:** reaches observed peak116, 9 short of M125. Already converted NU-01 to G; investments dispersed among MIL-H-S, MIL-M-B and G/P/oil actions; one of four lawful upkeep reductions. R6 action budget and premium B/S slot competition leave insufficient increments. Stage125 NOT OBSERVED.
- **N02:** observed peak111, 14 short; three of four games lost previously earned B at round-end upkeep boundary. Political stability alone did not ensure O sufficiency to keep future B. Stage125 NOT OBSERVED.
- **N03:** reaches M125 all four base games but oil and victory timing separate real gates. R4 first three new independent seeds18401/18402/18403 rotation0 legally MILITARY ended (original event SHA below), fourth 18404 N03 exceeded M125 but not a win in R4. R3 baseline won 18404 rot0, demonstrating that even for favored nation the R4 oil policy does not dominate in every seed.
- **N04:** observed peak109, 16 short; three of four cases lose B at upkeep. No N03 +12S/+6O ultimate available, action economy and oil recurring are first observed bottlenecks, not proof of impossible design path.

All three legal R4 wins are real N03 R4-standard:
1. seed18401 rot0 final M127, event final step319, raw hash `6b21a16899b88ebdc5cec183ea8470285e63773f95bbbdc083affe5ac0740fec`, U created45 paid27 destroyed18 remaining0.
2. seed18402 rot0 final M127, event final step311, hash `f645120109a5d7b76b0c2dbc003ef524ac042a3c1cde2e3818db318f34655810`, U created30 paid18 destroyed12 remaining0.
3. seed18403 rot0 final M127, event final step312, hash `12bc3bdef0422e819a517a28a0dea1d0048427e0dbf9b752826794401c277433`, U created57 paid39 destroyed18 remaining0.
Baseline R3-v0.2 won seed18404 rot0 M128, event final step307, original hash `ccec1129879f213d3a1b61bbb2af591b7215fe8f73b4e2df44308f987f1a55fa`, U created18 paid9 destroyed9 remaining0. All military original events end promptly without further rounds/final VP.

## F. Milestone progression and contest
**Basic competition each arm 16 real games**:
| Army measure | R3-v0.2 | R4 |
|---|---:|---:|
| M80 reached ever | 16 | 16 |
| M100 reached ever | 13 | 12 |
| M125 reached ever | 4 | 4 |
| M125 and above opponent M sum | 4 | 4 |
| M125+above enemy + upkeep O sufficient | 1 | 3 |
| Own MIL-VICTORY occupied at least once | 2 | 4 |
| Own legal immediate MILITARY_AUTO_END | 1 | **3** |

R4 cross basic R4 win distribution economy9, politics4, military3, research0; R3 baseline economy10, politics4, military1, research1. Preserve tech TX ownership: research secured TX in all 16 basic games for each military version; economy stage4 remained legal16/16 each, stage5 R3baseline4/16 and R4 6/16. No direct rule or other strategy policy change, so opponent outcome changes are endogenous strategic responses.

**Original D3 8 per arm:** actual R4 opponent `MIL-H-S` placements7, `MIL-U-O` placements6, `MIL-VICTORY`0; R4 M125 0, instant0. R3 comparator opponent MIL-H-S7/MIL-U-O7, M125 0. Critically N03 max observed M120 in R4 D3, below125; no military win. 

**Enhanced D3 8 per arm:** R4 opponent `MIL-H-S`7, `MIL-U-O`9, rival `MIL-VICTORY` **1 actual placed**; R4 reaches M125 in **one** N03 game (peak127), but oil insufficient and/or victory slot/timing; instant0. R3 comparator MIL-H-S5/MIL-U-O9/rival MIL-VICTORY1, M125 0, instant0. End event/legality shows genuine legal opponent slot selection, not forced state mutation. Rival military might deny open victory space and economic actions. Do not infer numeric causal denial from small correlated opponent cohorts.

**Market takeover:** Neither reserve nor successful `APPROVE_ECON-MARKET-TAKEOVER` observed in any cohort (all 0). Original S17 legal takeover remains historical feasibility proof only. DEC109 U created/paid/destroyed verified, but owner-based U denial is **NOT OBSERVED**; not a reason to force military acquisition or change price.

## G. Recorded resource & action shortfalls
Per-game R4 archival `military_rounds`, `military_decisions` and independent `raw_per_game` document action-number and legal top candidates, G/O/P/rate/B/S/M/Q, occupied slots, workers/reinforcements, purchases, U, nation NU usage, and oil upkeep:
- First R2/R3 N03 two missed victories (18207/18208) independently rechecked as M129 O9 required14, M126 O7 required14.
- In R4 base original N01 one maintenance B reduction, N02 three, N04 three. In D3 contest, N01/N02/N03/N04 all have upkeep reductions; **original event evidence identifies oil scarcity but cannot prove a unique causal first missed action** without independent counterfactual legal planning.
- R4 was explicitly oil-aware and reaches legal N03 instant wins 3/4 base, but a 1/4 R3 baseline success in fresh base also shows context-sensitive timing. Higher O conservatism can displace a needed B/S worker.

## H. CI and reproduction
```bash
PYTHONPATH=03_ENGINE python 04_TESTS/S17/S17_R2_ATOMIC_AND_MUTATION_TESTS.py
python 04_TESTS/RUN_VERIFIED_REGRESSION.py
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R4_R3_WIN_ORACLE.py
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R4_COMPETITION.py --output /tmp/r4_standard --seeds 18401,18402,18403,18404 --rotations 0,1,2,3 --versions r3v02,r4 --mode standard
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R4_COMPETITION.py --output /tmp/r4_original_d3 --seeds 18405,18406 --rotations 0,1,2,3 --versions r3v02,r4 --mode original_d3
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R4_COMPETITION.py --output /tmp/r4_enhanced_d3 --seeds 18407,18408 --rotations 0,1,2,3 --versions r3v02,r4 --mode enhanced_d3
python 04_TESTS/S18/S18_R4_INDEPENDENT_AUDIT.py --directories /tmp/r4_standard /tmp/r4_original_d3 /tmp/r4_enhanced_d3 --output /tmp/r4_audit.json
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R4_REPLAY.py
```
CI pass/fail independent SHA of each game, historical R3 win original event, both oil near misses, legal actions and S17 invariants, industry G/O/I/VP, political rate, AG04/TX and U DEC109, normal/instant branch exact terminal check; reproductions 3/3 (not extra game samples). Failed/blocked matches never counted as valid and fail CI.

## I. Classification and director independent audit request
| Level | Finding | Status |
|---|---|---|
| P0 | Contradiction in S17 original victory ledger/engine | None observed, independently rechecked R3 + all R4 64 raw traces |
| P1 | National non-N03 military competitiveness | N01/N02/N04 M125, normal military win and instant military win NOT OBSERVED in R4 |
| P1 | Opponent robustness | D3 and enhanced D3 military instant win 0/16 each paired 8+8; genuine legal slot/oil/cash contest observed |
| P1 | Statistical independence | Only 8 unique RNG seed clusters, 4 rotations and two versions correlated, different opponent cohorts must remain separate |
| P2 | Oil future-stage/worker planning | N02 and N04 lose B to upkeep in three/four base matches; R4 N03 success not dominance guarantee |
| P2 | Market U foreclosure | Market acquisition and actual military-market U denial NOT OBSERVED |
| P2 | Human play/timer | NOT RUN |

**Formal R4 conclusion:** `PASS-FEASIBILITY` (confirmed N03 original R3 and R4). `PASS-CROSS-NATION OBSERVED` **NO**, not even normal military VP winner outside N03. `PARTIAL-ROBUSTNESS` for N01/N02/N04 reaching M100+ but no required M125 and for N03 M125 blocked by legal D3/other constraints. `FAIL-RULE` not observed. `INCOMPLETE` on broad cross-nation and full counterplay. A=AI opportunity/oil planning supported; B=actual opponent slot competition supported; C=structural rules imbalance **NOT ESTABLISHED**. Any A/B/C rule or numeric change must receive separate user's approval before implementation; none made.

**Request total director independent audit** on newly committed R4 HEAD. Inspect original R3 step254/258/259, all R4 military last event and SHA/U/no-final, R3 vs R4 fixed opponent code, non-N03 failure first true constraint, national NU and C6 preservation, soft opponent market path and why zero actual takeover, uniqueness of seed clusters and all historical bounds. PR #15 must stay DRAFT, unmerged; only after distinct user authorization may main be changed.
