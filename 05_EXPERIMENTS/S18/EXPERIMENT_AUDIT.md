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
