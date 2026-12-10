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


---

## VERIFIED CI RESULTS — 2026-11-19 (supersedes provisional NOT RUN table)

- [Actions #44455280822](https://github.com/wonny0801/strategy-boardGame/actions/runs/44455280822) **SUCCESS**, head SHA `7012aad0227fd12f7cd556608bbe4fda6cd01fdc`. Artifact `s15-balance-verification` ID `14496504060`; size 739,008 bytes; expires 2026-12-19; SHA-256 `5383bffd5b54efb6fa4f07ea16a3362aa676de3b1d8fe1c78e11d95147a659fd`.
- **384/384 legal audited games**, zero experimental errors; arms A/B/C/D 96 games each with indices `31000..31095`, 24 policy/nation permutations repeated four times. No rule-engine state injection.
- Arm A: 91 NORMAL, 5 MILITARY; winners politics 91/military5/economy0/research0.
- Arm B: 96 NORMAL, 0 MILITARY; winners politics94/research2/economy0/military0.
- Arm C: 91 NORMAL, 5 MILITARY; winners politics91/military5/economy0/research0.
- Arm D: 96 NORMAL, 0 MILITARY; winners politics82/research14/economy0/military0.

| Trial metric | A old AI + baseline | B defense + baseline | C old AI + VP6 | D defense + VP6 |
|---|---:|---:|---:|---:|
| Politics wins | 91 | 94 | 91 | 82 |
| Research wins | 0 | 2 | 0 | 14 |
| Economy wins | 0 | 0 | 0 | 0 |
| Military immediate wins | 5 | 0 | 5 | 0 |
| Politics normal mean VP | 155.45 | 170.92 | 143.10 | 151.34 |
| Research normal mean VP | 65.88 | 121.11 | 65.96 | 122.16 |
| Economy normal mean VP | 9.62 | 32.50 | 4.15 | 34.86 |
| Research mean political penalty | −48.98 | −8.50 | −48.98 | −8.00 |
| Economy mean political penalty | −47.77 | −11.50 | −47.77 | −11.52 |
| Research ending P mean | 0 | 33.67 | 0 | 34.27 |
| Economy ending P mean | 0 | 28.89 | 0 | 29.76 |
| Research defense actions per match | 0 | 4.61 | 0 | 4.59 |
| Economy defense actions per match | 0 | 5.08 | 0 | 5.08 |

**Interpretation, bounded to these seeded conditions:**
1. The defense policy B reduces research political penalties by ~40.48 VP/match and economy penalties by ~36.27 VP/match. End support zero count changes from 96/96 to 0/96 for both research and economy, but economy still wins **zero** games. The research policy gains substantial final VP, indicating AI management is a major part of its previous gap, not the sole root cause.
2. Numeric-only C yields political VP reduction (155.45→143.10 normal mean) but **does not change any winner versus A** in this cohort. Single political fixed action nerf is insufficient.
3. Combined D gains **14 research wins** versus 2 in B. This is conditional interaction evidence; it does **not** prove the candidate is balanced or independently strong.
4. Military immediate wins 5 in A/C and 0 in B/D despite military numeric rules frozen. Strong opponent-side/AI-policy indirect interactions require further examination; never say military instant victory is impossible.
5. Politics still wins 82/96 in D. Economy never wins despite ending P improving and large G/Q reserves (D economy mean G336.39, Q280.22). This supports investigating economic VP conversion under existing rules before inventing new conversion rules.
6. Mean normal VP values use only normal-ending matches (91 for A/C, 96 for B/D), so comparisons involving A/C versus B/D are **not strictly identical normal-game paired sets**. Report match-level differences separately before calling these causal conditional VP effects.
7. The numeric candidate is still **EXPERIMENTAL / NOT APPROVED**. Small sample, fixed opponent mix, nation-linked seat, adaptive action sequences, and policy-linked objectives limit generalization.

**Audit evidence:** S15 profile restore/replay regression PASS, S15 384 match VP/U/terminal oracles PASS, S13 95 PASS, S13B 77 PASS / 2 historical SKIP / 1 historical BLOCKED; original replay SHA-256 values matched. Workflow job and raw per-game metrics are retained in the artifact.

### S15 G1–G8 evidence-adjusted gate states

| Gate | Status | Scope |
|---|---|---|
| G1 | PARTIAL | Major current numeric values sourced, full DEC001~165 verbatim cross-audit not possible |
| G2 | PARTIAL | VP components extracted and penalties quantified; foregone action/resource counterfactuals incomplete |
| G3 | PASS (tested policy) | Support defense AI actually 96 matched-condition games vs baseline; economic wins still 0 |
| G4 | PASS (single candidate) | Experimental overlay, baseline replay restoration/oracle regression executed |
| G5 | PASS (96 conditions per arm) | Four arms all 96 audited, input mapping/seed/objective assertions |
| G6 | PARTIAL | Four role results established for tested 2x2; no balanced 4-path competitiveness or independent seats |
| G7 | PASS (executed scope) | VP/U/termination independent oracles, S13/S13B baseline and historical exceptions preserved |
| G8 | PARTIAL | Candidate provenance/CI/replay hashes and measured side effects saved; no multiple political penalty/economy/research candidates yet |

**Review priority:** do not merge as a balance approval. Assess nation N04/research concentration and how defense AI displaced military wins. Plan separate penalty, economy-conversion, technology-return candidates only after the original 2x2 evidence is independently audited.
