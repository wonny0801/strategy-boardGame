# S15 — first numerical balance design and political VP isolation

**Status: EXPERIMENTAL / NOT OFFICIALLY APPROVED.** Base `main`: `2ec1b96e0795f84bf883d26a306fb2e5b0034e27`. The original S14.8 96-match tournament, engine, DEC-001~165, S8~S13 trial baselines, old AI and all historical evidence remain unchanged.

## Delivered scope

- `02_TRIAL_PROFILES/S15/BALANCE_BASELINE_V0_1.md`: numerical extraction with source/approval/risk/observability/experimental candidate per row. Distinguishes S8 baseline from later S9/S10/S11/S13 overlays.
- `02_TRIAL_PROFILES/S15/BALANCE_CANDIDATES_V0_1.md`: **one** candidate: political fixed action 9→6 VP (**EXPERIMENTAL**, not official). No other fields changed.
- `03_ENGINE/balance/S15_BALANCE_PROFILES.py`: temporary fail-closed numeric overlay that restores the original imported `GENERAL` constant even on exception.
- `04_TESTS/S15/S15_BALANCE_EXPERIMENT.py`: A original AI/original numbers; B support defence AI/original numbers; C original AI/new numeric; D support defence AI/new numeric. Improved AI scores POL-U/POL-F at low P for economy and research policies; old policy remains byte-for-byte original.
- `04_TESTS/S15/S15_BALANCE_REGRESSION.py`: candidate isolation, no baseline replay change after candidate, and independent VP/U/termination oracles.
- `.github/workflows/s15_balance_verification.yml`: pull_request/optional dispatch, four-arm 96 unique conditions by default, verified core regression, artifact upload. Workflow failure on unexpected FAIL/BLOCKED.

## Reproduction

From repository root:

```sh
export PYTHONPATH=03_ENGINE:03_ENGINE/agents:03_ENGINE/runners:03_ENGINE/balance:04_TESTS:04_TESTS/S14:04_TESTS/S15
export PYTHONHASHSEED=0
python 04_TESTS/S15/S15_BALANCE_REGRESSION.py
python 04_TESTS/S15/S15_BALANCE_EXPERIMENT.py --start 31000 --count 4 --out /tmp/s15-smoke
python 04_TESTS/S15/S15_BALANCE_EXPERIMENT.py --start 31000 --count 96 --out /tmp/s15-full
python 04_TESTS/RUN_VERIFIED_REGRESSION.py --output /tmp/s15-core
```

Expected file artifacts: `S15_METRICS.json`, `S15_MATCHES.json`, `S15_COMPONENTS.json`; raw per-game event export optional `--events`. Each match has seed, replay hash, selected trial profile, drafted goals, country/policy assignment and U ledger. Metrics include per-role normal VP, mean margin, support-zero incidence, political penalty, gold/production/research, military terminations, and political defence actions.

## Identification & limitations

- **Before any S15 Actions results are inspected**: only S14.8 historical 96 match results are observed. S15 A–D comparison and full CI are **NOT RUN / UNVERIFIED**. Never label code existence as an executed PASS.
- A/B/C/D reuse the same initial stochastic condition and policy-country assignment; no artificial state injection. Objective selection is unchanged across arms, although changes in AI RNG and game progression can change later action ordering. The 'seat' exported in S14 runner is still fixed to the nation ID and **not an independently randomized seat**. Opponent mix is fixed to one per role; attribution to nation/objectives requires further stratification.
- S15 numeric candidate is narrow: only one fixed political VP source. A more ambitious political penalty, economic VP conversion, or research TX tuning is explicitly deferred rather than invented as extra rule changes.
- The S14.8 political +76.2708 action VP, +24 special, +19.1667 final politics, economy/research penalties −47.9792/−49.0833 and research TX +80.2604 are **historical observational averages**, not the causal effects of a proposed patch.
- The existing engine consumes trial numeric globals; the temporary overlay is scoped to a single process and restored. Avoid parallel threads that mutate the same module global; the CI runs arms sequentially.
- User must explicitly approve any official numeric upgrade. A PR merge, if authorized, only archives the experimental code/profile, never promotes the rules.

## S15 gate tracker (at initial PR submission; update only after observing Actions)

| Gate | Status | Evidence / gap |
|---|---|---|
| G1 numeric extraction | PARTIAL | Source-derived major numeric values inventoried; full DEC-001~165 verbatim provenance incomplete |
| G2 political VP decomposition | PARTIAL | S14.8 component means known; complete alternative-action opportunity cost not established |
| G3 defensive AI actual comparison | NOT RUN | B–A implementation prepared; no S15 execution evidence yet |
| G4 experimental profile isolation | PARTIAL | Overlay and self-test coded; execution pending |
| G5 matched 2x2 | NOT RUN | 4×96 configured; results pending |
| G6 4 role competition | NOT RUN | Metrics instrumented; pending runs |
| G7 VP/U/military oracles & regressions | NOT RUN | Tests configured; execution pending |
| G8 candidates and reproduction evidence | PARTIAL | Single candidate provenance and scripts ready; empirical side effects pending |

## Rollback

Close unmerged S15 draft PR (main unchanged), or revert the resulting merge commit through an independent PR if subsequently merged. Remove only S15 additions; **never** rewrite previous S14.8 evidence. If the initial test unexpectedly fails, **do not merge**; preserve error rows and exact replay seed.
