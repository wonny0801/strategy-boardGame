# S18 — Four-axis competitive AI experiment preregistration and audit record

**Authority**: S18 exploratory AI policies ONLY; S16 E46R selected design, E25A/E26I S16-only trial, P10I provisional. No official DEC, numeric balance, engine, historic profile, or historical log changes authorized.

## A / B. Baseline and experiment scope
- Confirmed main SHA at branch creation: `baa4c00a9971140a354c9e38175904c29e341532` (same as S17 merge).
- S17 verified HEAD `d0004b04da24afdd8bca35fe0541e93fa6b9df07`; S17-R2 CI #45100555304, isolated engine SHA-256 `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1`.
- S17 baseline policy `S17_R1_FOUR_POLICY_AI.py` calls S14 one-step weighted agents with a default FOR ballot (at most one I) and automatic industry attempt. This is a **legality smoke**, not competitive strategy baseline evidence.
- S18 restricted to `03_ENGINE/agents/S18_COMPETITIVE_AGENTS.py`, `04_TESTS/S18/S18_COMPETITION.py`, this record, and its isolated workflow. Historic source unchanged.

## C. Existing policy audit
| Skill | S17 baseline | S18 treatment |
|---|---|---|
| Long-horizon industry investment | No stage cost-aware decision | Stage cost/remaining rounds, cash/Q/oil reserve |
| G/O/I anticipation | Basic one-step oil management | Industry threshold reserve and legal stage oil purchases |
| Rival observation | Partial S14 military heuristic | Public military + publicly revealed agenda / opposing economic stage |
| Action opportunity costs | Weighted immediate heuristic | Stage-5 and market acquisition not unconditional |
| Ballot behavior | Always FOR, extra votes zero | Card-specific FOR/AGAINST with 50G swing budget |
| Tech competition | Static favored card per tier | Preserve S14 public exclusive choice and R threshold behavior; further improvement needed |
| Military trigger | S14 planner | Preserve lawful own-action trigger; avoid forcing takeover |
| Political stability | S14 P heuristic | Explicit P<=30/20 recovery priorities |
| All actions legal | S17 assertion | New per-placement legal assertions plus independent replay ledger |

## D. Candidate scope and limitations
- New policies are **heuristics**, not optimal adversarial planners. A policy can remain weak while the corresponding rules are viable; do not conflate.
- All observations derive from `S17Game.observe` or already-public round state (industry level, influence, revealed AG card). Hidden future deck/card orders, forced agendas, stage injections and winner overrides forbidden.
- S18 `stop4` is an explicit policy counterfactual, not a stage restriction in the game engine.
- Baseline and candidate performance must not be pooled as a single balance estimate.
- No changes to AG-01..06, industry cost/VP, 50G substitution, DEC109 U, P10I provisional support, technology/TX, military victory or human timer rules.

## E. Frozen pilot and main budget
**Pilot**: seed 18001, rotation 0, policy baseline/candidate × adaptive/stop4 = 4 legal attempts.
**Main**: seeds 18001/18002, rotations 0/1/2/3, both versions, both scenarios = 32 legal attempts.
- Each game contains one policy of each of the four domains; rotations change nation↔policy assignment, but nation-specific achievements, ultimates and objectives remain unchanged.
- Nation N01..N04 seat/action order remains rule-driven; rotation is a policy/nation crossover, **not** complete 24-seat factorial. No forced draft ordering.
- Same game seed, rotation and opponent assignments are held equal between versions/scenarios; diverging actions cause non-identical subsequent RNG/event paths and confound causal inference.
- After this fixed 32-game budget, stop regardless of reported winners. No seed search conditioned on victory.
- Failure/blocked entries are excluded from denominator; if any fails, CI fails, and `failures.json` records game ID, stack and error. No balance inference from partial or mixed-quality results.
- Samples are **exploratory**; insufficient for asserting equal win rates, stable fairness, or human enjoyment/length.
- Experiment A: each candidate adaptive match has four different policies. B: rotations. C: ballot counter-votes and military/industry/tech opponent choices logged, not guaranteed to be witnessed. D: identical policy versions/seeds but economy switch to stop at stage 4; stage 5 never forced.

## F. Execution and independent checks
Run in GitHub Actions on Python 3.11:
```bash
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17 python 04_TESTS/S18/S18_COMPETITION.py --output /tmp/s18_pilot --seeds 18001 --rotations 0 --versions baseline,candidate --scenarios adaptive,stop4
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17 python 04_TESTS/S18/S18_COMPETITION.py --output /tmp/s18_main --seeds 18001,18002 --rotations 0,1,2,3 --versions baseline,candidate --scenarios adaptive,stop4
```
`S17_R1_LEGAL_PLAYTHROUGHS.state_ledger` independently reconstructs industry G/O/I/VP, oil U, DEC109, 6R final VP, and political deductions. S17-R2 canonical oracle checks E26I industry and purchase; events checked for continuity, AG04 grants and batch, unique TX checks inherited from game invariant, ballot 50G increments, normal vs military exit. SHA-256 of raw deterministic JSONL in result per game, corresponding gzip archived as CI artifact. No historical output modified.

## G–L. Current reporting boundary
At file creation, this is a **preregistered experiment contract, not executed evidence**. No new PASS, rates, industry success frequency, victory reachability or causal effects claimed until CI logs/artifact inspected. The final PR report must include:
- executed/valid/blocked counts, game breakdown, VP sources and win rates per specialization and by NORMAL-only;
- industrial levels, stage-4→5 investment opportunity costs, military immediate wins, actual political ballots and TX;
- nation/rotation and action-order effects, explicit missing contention cases;
- P0/P1/P2 **observed** failures, with separate labels for rule defects vs AI immaturity;
- whether an additional user decision is required and director independent replay instructions.
If GitHub Actions fails, record **BLOCKED**, do not promote to PASS or request merge. Human playtime/fun and final balance remain NOT RUN.

**Rollback:** close Draft PR; no writes to main. Before any merge, total director audit + explicit user authorization required.

---

## S18-R1 observed report — CI SUCCESS at b6a4ff924a18f10f60a40b6104b04a7d22eb262a
GitHub Actions: https://github.com/wonny0801/strategy-boardGame/actions/runs/45101778300
S18 artifact: `s18-competitive-experiment` (per-game raw JSONL gzip, results.json, summary.json, failures.json, historic/oracle logs).
Prior exploratory CI had BLOCKED false-positive event continuity tests; corrected to exclude *scheduler-only* `turn`, `turn_phase`, `pending_action` from between-event identity while independently verifying ledger state, per-event resources, industry, U and VP. One intervening aggregate syntax error was corrected. All prior failed runs remain in GitHub history, not reclassified as PASS.

### A / F: scope and execution
- Pilot: 4/4 valid, NORMAL 4; overlaps seed 18001 rotation0 from main, **not** added to independent sample size.
- Main: 32/32 valid, no BLOCKED, NORMAL 32, MILITARY 0. No new game engine rules, historic file writes, or forced stage/cart/win grants.
- **Only 16 unique trajectories** in 32 recorded runs: adaptive/stop4 produced identical outcomes because no game reached industry 4. Hence a duplicated paired scenario is *not* 32 independent balance observations.
- AI versions: 8 baseline/adaptive distinct runs and 8 candidate/adaptive distinct runs. Policy and nation are rotated; both seeds 18001,18002. Nation-specific fixed powers remain unchanged. Neither full seat factorial nor action-order intervention was executed.
- This is a **small exploratory strategy policy experiment**. The baseline and candidate columns have different agents and opponents; cannot estimate causal rule balance from their difference.

### G. Strategy outcomes and main VP statistics (unique adaptive cohort)
| Policy | Baseline wins/8 | Candidate wins/8 | Baseline mean VP | Candidate mean VP |
|---|---:|---:|---:|---:|
| Economy | 0 | 0 | -25.500 | -12.750 |
| Politics | 5 | 2 | 65.750 | 72.375 |
| Military | 0 | 0 | 24.500 | -1.000 |
| Research/technology | 3 | 6 | 62.000 | 72.500 |

Wins are terminal actual VP-ranking winners. No exit-condition stratification beyond NORMAL=all; no genuine military termination in observed cohort. Individual `results.json` contains exact VP per nation, source by event action, placement choices, I/G ballot data, industry investment ledger, tech owners, TX, U and event SHA-256.

### H. Industry and military robustness
- Economy policy max industry stage = **2** in both baseline and candidate; other policies never reached stage 4 (politics max 3). **Industry stage 4 vs 5 opportunity cost is NOT OBSERVED / not estimable**, not a zero effect.
- S17-R2's separate legal 5-stage path and military legal own-turn termination remain historical S17 feasibility evidence, **not competitive S18 wins**.
- All 32 S18 runs completed NORMAL; MILITARY=0. Military candidate mean VP -1 vs baseline 24.5, and wins0. This is a **policy competitiveness issue requiring further analysis**, not a demonstrated military rule defect.
- No observed market takeover in cohort. Do not infer market takeover is valueless or forbidden; U owner/leader accounting still independently checked via existing oracle.
- No industry stage injections and no forcing economic AI to attempt stage5.

### I. Political votes and shared technology
- Candidate/adaptive policy total across 8 matches: economy FOR26/AGAINST22, politics FOR19/AGAINST29, military FOR32/AGAINST16, research FOR23/AGAINST25 (all 48 rounds' ballots for each role). Baseline/adaptive each policy FOR48/AGAINST0. Thus **oppositional voting is operational**, though policy value has not been independently established.
- Political policy held chair 48/48 round opportunities in candidate cohort; 46/48 in baseline. This is observed under current nation rotations, **not** evidence of a universal political advantage.
- 50G additional ballot spend: **0 observed** in both policy versions. Swing-vote willingness/benefit NOT ESTABLISHED.
- TX owned by research policy in **8/8 candidate** and **8/8 baseline** unique matches; TX was not forced by this runner. Tech exclusivity and AG04 boundaries are subject to inherited S17 R2 checks.
- No statement about actual FOR passed vs failed card portfolio or causal VP impact is established until result-level card tallies receive independent secondary audit.

### J. Defects / weaknesses and severity
| Severity | Classification | Finding | Interpretation |
|---|---|---|---|
| P1 | AI policy / test coverage | Economy never reached stage4; stage4-vs-stage5 comparison absent | Improve future-horizon planning and action opportunity-cost audit *before* considering industry number patches |
| P1 | AI policy / test coverage | Military wins0; no immediate termination observed | Audit resource planning and opponent response; historical S17 military feasibility remains |
| P1 | Experimental confound | stop4 and adaptive duplicate trajectories; 2 seeds insufficient | No independently estimated stage5 choice effect, no final win-rate equivalence |
| P2 | AI policy | Candidate military VP fell, while politics/research win division changed | Distinguish policy regressions from structural rules and opponent interaction |
| P2 | AI policy/coverage | Extra votes bought 0; market takeovers 0 | Voting 50G and U takeover counterplay not competitively measured |
| P2 | Provenance | Original S17-R2 full DEC verbatim audit incomplete | No claim of canonical DEC-001..165 full crosscheck |
| P0 | Confirmed engine defect | **NONE OBSERVED in audited scope** | Absence in small sample does not prove absence globally |

### K. User approval boundary
No new gameplay rule choices recommended as **confirmed required**. Improve policies/coverage and preregister another distinct comparison before proposing A/B/C numeric changes. E25A/E26I remain S16-only trial approval; P10I stays provisional. Timer detailed design and human playtests NOT RUN.

### L. Director review request / replay
**Director verdict sought: CHANGES REQUIRED for S18 competitive-robustness claims**, while implementation and 32-match experimental execution are PASS within this limited scope.
Repeat the frozen baseline at the recorded HEAD SHA; compare individual seed/rotation rows and their raw SHA-256 with CI artifact, verify oracle exception list and that no AI accesses hidden future deck:
```bash
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17 python 04_TESTS/S18/S18_COMPETITION.py --output /tmp/s18_reaudit --seeds 18001,18002 --rotations 0,1,2,3 --versions baseline,candidate --scenarios adaptive,stop4
```
**DO NOT MERGE** pending director independent audit and explicit user authorization. S18 R1 remains exploratory, incomplete for four-way competitive equivalence.
