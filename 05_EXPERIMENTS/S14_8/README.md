# S14.8 — Four-specialization winner and VP provenance audit

Status: **EXPERIMENT / unapproved**. Base `main`: `8afebecea6352ae497332a4a0a3e9f34553a5b5f`.
No changes to DEC-001~165, DEC165 trial B60/G120/+20VP, engine, previous AI, profiles, or historical evidence.

## Historical evidence (not pooled with S14.8)
- S14.5 historical 384 legal matches: NORMAL 369, MILITARY 15, takeovers 117, unowned U paid 22,272G, owner U paid 2,622G. These are historical results, not new S14.8 runs. Historical winner-by-nation and component breakdown is **NOT YET RECONSTRUCTED** from archived raw events.
- S14.7 historical 384 matches: NORMAL 384, MILITARY 0, takeovers 69; economy tracked role winners 0. Economic VP gain with takeover was observed, but change in military/economic win probability was not established.
- Do not pool seed blocks or infer inability to win from zero wins. Historic S11 SKIP/BLOCKED remain untouched.

## Executable design
```sh
export PYTHONPATH=03_ENGINE:03_ENGINE/agents:03_ENGINE/runners:04_TESTS:04_TESTS/S14
python 04_TESTS/S14/S14_8_VP_LEDGER_AUDIT.py
python 04_TESTS/S14/S14_8_STRATEGY_COMPETITION.py --start 21000 --count 4 --out /tmp/s14-8-smoke
python 04_TESTS/S14/S14_8_STRATEGY_COMPETITION.py --start 21000 --count 96 --out /tmp/s14-8-new
python 04_TESTS/RUN_VERIFIED_REGRESSION.py --output /tmp/s14-8-regression
```

96 unique seeds indexed 21000..21095, 24 permutations of (economy, politics, military, research) assigned to N01..N04, four blocks. This controls policy-country pair balance, but does **not** eliminate confounding by objectives: existing policies prefer different objectives, and game-specific draft/order depend on seeded mechanics. No AI weight or rule changes. Each game is a genuine 4-nation 6-round attempt via the historical S14 runner; failed attempts remain in the denominator.

## Independent audit and statistical interpretation
`S14_8_VP_LEDGER_AUDIT.py` independently sums each nation's VP deltas across **all event snapshots**, cross-checks continuity and final runner VP, and independently verifies terminal 6R VP atoms, DEC165 takeover award and political round-end penalty. It retains action/VP component trace, and contains positive plus deliberately corrupted negative self-tests. It does **not** claim semantic independence for all non-final action atoms, nor validate relative balance weights. Market-fee U, legal termination and S14.2 prior oracle run alongside it.

Outputs (GitHub Actions artifacts, not committed): `S14_8_EVENTS.jsonl.gz`, `S14_8_DECISIONS.jsonl.gz`, `S14_8_MATCHES.json`, `S14_8_VP_COMPONENTS.json`, `S14_8_METRICS.json`. Each includes replay hashes and error rows; CI exits nonzero on unfinished or mismatched games. Action artifacts retained 30 days; preserve externally before expiry if necessary.

Metrics include wins by policy, nation, seat and objective; NORMAL end VP and margin, resources, military, research, political support, market/TX owner, decomposed VP attribution. Military terminal VP gap is descriptive only: its victory condition is not VP leadership. This sample is insufficient for strong causal win-rate claims.

## Opportunity-cost and unresolved analyses
- Market takeover consumes one occupied slot, 120G and gives +20VP plus subsequent owner U. Counterfactual value depends on actual competing action availability, remaining rounds, foregone gold, foregone military/oil and resulting match wins: **NOT ESTABLISHED**, do not treat 20VP plus U as standalone net benefit.
- Military U is gold, not automatically military power or win. Oil, upkeep, target M>=125 and >opponents' combined M, and reservation after round 4 must be joined in an event-level causal timeline.
- Political strategy trades P support and gold for action VP/final P rank; research converts workers/G into card claims/TECH/TX.
- Nation-specific starting VP, objective choices, draft and asymmetry must be stratified before any balance patch. A single 96-game cross-over provides an initial conditional comparison, not finished balance proof.

## G1–G8 (until Actions evidence is independently confirmed)
| Gate | State | Reason |
|---|---|---|
| G1 historical winners & VP | PARTIAL | Historic aggregates known, individual event reconstruction pending |
| G2 4-path diagnosis | PARTIAL | Dedicated instrumentation prepared, full path attribution pending |
| G3 new matched competition | NOT RUN | Runner/CI committed; execution result to be verified |
| G4 economy opportunity cost | PARTIAL | Actual VP and U attribution implemented, counterfactual action alternative unverified |
| G5 military U→oil→victory | PARTIAL | Existing U oracle present, complete causal chain not established |
| G6 political & research | PARTIAL | VP and field counters instrumented; interpretation pending |
| G7 VP independent oracle/regression | NOT RUN | Code prepared; execution not yet verified |
| G8 execution evidence retention | NOT RUN | CI artifact upload specified; run confirmation pending |

An Actions result may supersede the provisional execution statuses, but **only after inspection**. Unknown or failed CI is never PASS. Main stays unchanged.

## Reproduction, review and rollback
Workflow: `.github/workflows/s14_8_strategy_verification.yml`. Record the precise S14.8 branch head SHA and Actions run ID when executing. Inspect raw events and component totals before claiming G1/G2 causal completeness. Review via Draft PR; no direct `main` merge. To roll back before merge, close PR and delete only `feature/S14-8-strategy-vp-audit`. After authorized merge, use a revert PR, not force-push.

## Confirmed GitHub Actions execution — 2026-11-19

- Successful workflow run on final analysis-code branch state: [Actions #44447702276](https://github.com/wonny0801/strategy-boardGame/actions/runs/44447702276), head SHA `7cf2e093fb0aada61939e679b3041d3fb2b55e2c`. Earlier complete successful workflow [#44447586009](https://github.com/wonny0801/strategy-boardGame/actions/runs/44447586009), SHA `3ab5a38ad6a3ee8d31c61dfb5059e2f3bacf8a9`; its [artifact 14493513155](https://github.com/wonny0801/strategy-boardGame/actions/runs/44447586009) is confirmed present, 2,883,226 bytes, not expired when inspected.
- 96 attempts / 96 valid games / 96 audited; 0 new oracle failures; 92 NORMAL + 4 MILITARY. Military winners were N03; all political winners were NORMAL. Total policy winners: economics 0, politics 92, military 4, research 0.
- Policy stats (normal-only VP means; all 96 participants per policy): economy 7.5217, politics 157.4239, military 15.5870, research 66.1848. Military immediate wins excluded from the normal-only VP mean. Mean VP gap (normal-only): economy 149.9022, politics 0, military 141.8370, research 91.2391.
- Political VP source means across 96 entries: political actions +76.2708, political achievement +24, final P ranking +19.1667, ultimate +3, initial +13.4167, final NF +9.375, final NO +9.5833. This is the observed dominance mechanism, **not a proven numeric balance defect**.
- Economy observed political penalty mean −47.9792 and final P mean 0. Research political penalty mean −49.0833 and final P mean 0; research earned final TX mean +80.2604, claimed TX ownership 96/96, final R mean 420.4479, still did not win. Military penalty mean −22.2917, M mean 108.8333, 4 military instant wins.
- Takeovers 0 across all policies. The standalone economy baseline policy is **not** a market-acquisition policy; economic acquisition opportunity-cost question remains untested for this new 96-game block.
- Policy-country cross-over: N01 wins 24, N02 wins 23, N03 wins 28 (includes four military), N04 wins 21. These are aggregate assignments, not isolated nation causal effects.
- VP oracle self-tests PASS, 96/96 successful event reconciliations; prior independent U and termination oracles PASS. S13 95 PASS; S13-B 77 PASS/2 historical SKIP/1 historical BLOCKED; S14 adapter 11 PASS; technology log 8 smoke PASS/188 choice events/44 claims; negative CI 2x4 PASS; 8006 fix 9 cases PASS; 13005 and 15036 targeted PASS.
- **Important identification limits:** exported `seat` equals fixed nation index in the runner, so the output's `by_seat` is a restatement of nation, NOT an independent seat randomization. Policy-dependent objective selection likewise remains a confounder. Do not call nation/seat/objective bias controlled causally. A 96-seed tournament where all games have one of each policy does not test other opponent mixes or Adaptive/Candidate comparative strategies.

### Updated G1–G8 after observation
| Gate | State | Evidence / remaining qualification |
|---|---|---|
| G1 | PARTIAL | 96 new VP source audits PASS; old S14.5–14.7 individual winner reconstruction NOT RUN |
| G2 | PARTIAL | 96 policy results + source components; representative four-role losses not exhaustively traced |
| G3 | PARTIAL | 96 genuine completed and crossed policy-country; independent seat/objective/opponent-mix controls not done |
| G4 | NOT OBSERVED | Zero acquisitions in new cohort; market alternatives not compared |
| G5 | PARTIAL | Four real military instant wins; U→oil→military causality not isolated |
| G6 | PARTIAL | Political dominance and research TX vs political penalty described; rule-vs-agent causal isolation pending |
| G7 | PASS | VP transition reconciliation, negative controls, all tested core regressions and preserved historical SKIP/BLOCKED |
| G8 | PASS | CI run, raw gzipped event/decision artifact, 96 replay hashes, reproducible CLI and commit SHA |

The earlier provisional gate table above reflects pre-execution status; this **later** table supersedes it. No game-wide balance completion claim is authorized.
