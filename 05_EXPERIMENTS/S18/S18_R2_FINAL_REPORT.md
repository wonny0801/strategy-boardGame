# S18-R2 — final execution record and director audit handoff

**Status:** S18-R2 implemented and actual two fixed-budget cohorts PASS in audited engine scope; **4-way competitive robustness remains INCOMPLETE because military victory is unobserved**. No merge authorization. No S16 numeric approval promotion.

## A. GitHub basis
- main: `baa4c00a9971140a354c9e38175904c29e341532` confirmed before R2; R1 verified PR HEAD `3d4e9ed5b7fb04fd452481c10d6a72f40bc6719b`.
- PR #15 remains Draft. Only S18-specific R2 AI/runner/replay/preregistration/workflow/report were changed. Existing R1 output and historical code remain unchanged.
- v0.2 PASS CI: https://github.com/wonny0801/strategy-boardGame/actions/runs/45102646013 ; artifact `s18-r2-competitive-results` ID `14785968107`.
- v0.3 PASS CI: https://github.com/wonny0801/strategy-boardGame/actions/runs/45102886177 ; artifact `s18-r2-v03-competitive-results` ID `14786565504`.
- S17 source SHA-256 unchanged `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1`.

## B–D. Historical bottleneck and policy correction
R1 candidate seed18001 rotation0 economic N01: periodic Q climbed R1 60→119 and R4 Q188, but P was R4 12 and periodic G rate0, G only96 at R4 ROUND_START and G31 by R5. R1 economic policy overweighted Q, under-protected P and used `oil_request` with full next-stage G reserve, preventing necessary oil purchasing. New R2 policy explicitly plans political support, stage G/O/I and 50G conversion, legal oil purchases, worker reinforcement, and alternative domain opportunities. Industry development invokes **only the S17 phase APIs**, no direct resource edits or forced stage.

R1 candidate military policy called S14 `strategic_bonus` a second time on top of base heuristic; R2 counts it exactly once. R2-v0.2 still fell below military trigger (range M63–86 in the 16 adaptive games) with excessive ECON-F and P-to-zero income collapse. R2-v0.3 added early political P buffer, early affordable military B investments, conditional S/NU consideration; final M range 60–97 in 16 adaptive games, still **below legitimate 125 threshold**. N03 lawful ending from historical S17 is feasibility-only and **not** an S18-R2 competitive success. The absence of win cannot be conflated with a rule defect.

## E–F. Frozen cohorts / independent sample
Preregistration in `S18_R2_PREREGISTRATION.md`, recorded before corresponding execution.
- v0.2 original: seeds 18101–18104, 4 rotations, both candidate/r2, adaptive/stop4: 64/64 PASS, NORMAL64, MILITARY0, BLOCKED0, 44 different action+industry sequences (not 44 independent random seeds).
- v0.3 incremental: **different** seeds 18105–18108, same 4×2×2 design: 64/64 PASS, NORMAL64, MILITARY0, BLOCKED0, 47 different action+industry sequences.
- Each pilot 2 PASS duplicates a main condition; exclude. Replay test 3/3 same-input event-hash PASS (not added to game counts). Total newly executed *main* 128, split by policy version. Only four seed clusters within each cohort; same-seed rotations and scenario pairs are correlated. Do not pool v0.2 and v0.3 as identical policy.
- Nation abilities, objective, ultimate, legal draft/action order preserved. No search conditioned on win; no stage/purchase/resource/winner injection.
- Strategy-specific seat/nation rotations are four assignments, **not full 24 permutations**; action order remains game-rule-generated and explicitly stored.

## G. Four-policy competition by independent cohort, adaptive-only (16 seed×rotation matches per version)
| Cohort | Economic wins | Political wins | Military wins | Research wins |
|---|---:|---:|---:|---:|
| v0.2 R1 candidate | 0 | 9 | 0 | 7 |
| v0.2 R2 | 11 | 3 | 0 | 2 |
| v0.3 R1 candidate | 0 | 7 | 0 | 9 |
| v0.3 R2 | 11 | 3 | 0 | 2 |

| Cohort | Econ mean VP | Politics mean VP | Military mean VP | Tech mean VP |
|---|---:|---:|---:|---:|
| v0.2 R1 candidate | -3.688 | 78.312 | -2.375 | 69.562 |
| v0.2 R2 | 125.375 | 70.438 | -6.875 | 80.875 |
| v0.3 R1 candidate | -10.625 | 79.500 | -2.000 | 73.938 |
| v0.3 R2 | 121.875 | 69.750 | -4.000 | 78.312 |

Numerators are actual terminal VP winners. Only NORMAL results, so NORMAL-only is the same counts. Different own/opponent agents between R1 and R2 preclude direct numeric/rule causal conclusions.

## H. Industry stage4→stage5 actual comparison
- R1 candidate economic industry stage4: 0/16 in either seed cohort.
- R2 economic adaptive stage4: 16/16 in **both** cohorts; stage5 completed legally 5/16 in each. In the matched stop4 policy, economic stage4 16/16 and stage5 0/16. This is **genuine competing legal path activation**, unlike R1 duplicates.
- Stage5 approved S16-only trial: additional G350/O4/I1, with 50G per missing 1I, +70VP when legally developed. In each cohort five adaptive economic games received the real approved +70VP event. All stage5 actions remained normal S17 `INDUSTRY_DEVELOP` events.
- v0.2 adaptive economic winners 11/16 versus stop4 13/16; v0.3 adaptive 11/16 versus stop4 12/16. Stopping at4 can alter subsequent *action decisions*, so final VP/win comparisons are policy-path differences, not an isolated causal +70VP counterfactual.
- v0.2 economic stage4 round distribution: R5 12, R6 4. v0.3: R5 15, R6 1. Late R6 attainment prevents new R7 stage5. Source results retain per-round level, resource deficits, legal oil purchases, action placements, VP and event hash for exact inspection.
- Results do **not** justify changing industry G/O/I/VP numbers.

## I. Military competitive reachability and U
- Military instant termination: 0/64 in either cohort, NONE of 128 main attempts. Own-action military victory remains a legitimate S17 engine feature but did not occur in this particular multi-policy competition.
- Military final M in v0.2 R2 adaptive ranged 63–86; in v0.3 R2 60–97 (16 matches each), none met the minimum M125 trigger. Military AI still ran out of economically productive turns, often took ECON-F, and did not simultaneously close B/S, political rate, and worker opportunity costs. **P1 policy competitiveness gap** remains.
- Neither v0.2 nor v0.3 tested a successful market takeover in the recorded competitive cohorts. Military policy was not forced to take over. DEC109 U accounting was independently checked in both CI jobs, but trade-off against an owner’s U interception is NOT OBSERVED.

## J. Politics/technology source-of-VP audit
From **v0.3 R2/adaptive** 16-game event ledger:
- Economy VP source totals: INDUSTRY_DEVELOP +1614, political ROUND_END penalties -80, NORMAL FINAL +276, country ultimate NU-04 +12. Final VP components from FINAL_6R: NF80 / optional objective40 / final P rank156 / TX0.
- Politics: INDUSTRY_DEVELOP +360, NU-04 +48, TECH-H +20, NORMAL FINAL +560. Final components NF160 / optional objective80 / final P rank320 / TX0. Chair 96/96 rounds (six per game); **chairmanship is not direct VP income**. This is mainly legal final P rank, partial industry and fixed/optional goals.
- Research: INDUSTRY_DEVELOP +160, NU-08 +64, ROUND_END -556, NORMAL FINAL +1457. Final components NF80 / optional objective110 / political final48 / TX1219. Research AI claimed TX in 16/16 R2 adaptive games, not a forced claim.
- Military: INDUSTRY_DEVELOP +56, ROUND_END -326, NORMAL FINAL +78. Final components NF0 / optional objective0 / final P rank78 / TX0.
- These are totals across 16 games, **not** per-game scores; see `results.json` and raw `FINAL_6R` final_breakdown for exact per-country values. Country capabilities/mission effects cannot be equated with AI specialization.

## K. Ballots and market
- R2-v0.2 adaptive political policy spent 50G on one additional ballot across 16 matches. R2-v0.3 adaptive political policy spent 100G on two additional ballots across 16 matches; exact public FOR/AGAINST votes, base I, extra vote and outcome are in raw event logs.
- This proves legal discretionary extra-vote use, NOT that paying 50G has positive expected payoff or that it dominates 50G industrial I substitution.
- No legal competitive market takeovers were observed, so U strategic foreclosure remains unproven. Historical lawful market tests are separate feasibility evidence.

## L. Problem classification
| Severity | Type | Finding |
|---|---|---|
| P1 | AI planning / competitive coverage | Military cannot reach lawful 125+ and own-action victory under tested strategic opponents |
| P1 | Experimental inference | Only four unique seeds per cohort; 4 rotations correlated, two adaptive/stop4 trajectories sometimes identical; no full seat factorial |
| P2 | Strategy/counterplay | Market takeover never seen; no competitive U foreclosure value estimation |
| P2 | Strategy/counterplay | Extra vote purchase seen but true marginal outcome/VP gain not causally isolated |
| P2 | Canonical proof | DEC full verbatim crosscheck and human playtest outside scope |
| P0 | Confirmed game-rule defect | **None observed** in executed audits |

Policy weakness is not proof of game-rule structural imbalance. Neither proposed rule edits nor numerical patches are applied. S16 E25A/E26I stay S16-ONLY TRIAL APPROVED and P10I remains PROVISIONAL.

## M. Reproduction and guards
```bash
PYTHONPATH=03_ENGINE python 04_TESTS/S17/S17_R2_ATOMIC_AND_MUTATION_TESTS.py
python 04_TESTS/RUN_VERIFIED_REGRESSION.py
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17 python 04_TESTS/S18/S18_R2_COMPETITION.py --output /tmp/s18_r2_v03 --seeds 18105,18106,18107,18108 --rotations 0,1,2,3 --versions candidate,r2 --scenarios adaptive,stop4
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R2_REPLAY.py
```
The workflow checks source checksum before applying any agent. The runner checks legal actions, purchases, worker placements, independent G/O/I/VP/U costs, per-event state continuity (scheduler-only exclusions), AG04/TX, normal-vs-military termination, final VP, and records raw gzip event SHA. Invalid/blocked games are excluded and force CI failure. Earlier v0.3 compilation attempt failed due literal escape characters in Python; fixed in a new commit; past failure remains preserved, latest CI above is SUCCESS.

## N. Director independent audit request
**Verdict requested:** APPROVE R2 code/experimental execution in limited scope; **CHANGES REQUIRED / INCOMPLETE for four-way competitive military robustness**. Do not merge Draft PR #15 without a new explicit user authorization following independent director diff, source, event and replay audit. Suggest focusing next isolated inquiry on economic/political upkeep versus military buildup and the actual 125+ lawful own-action gate, **not** patching military numerical thresholds or mandating exchange takeover. Human playtime/timer final design NOT RUN.
