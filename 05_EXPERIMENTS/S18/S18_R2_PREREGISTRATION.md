# S18-R2 preregistered comparative protocol (before R2 CI)

Base PR #15, main `baa4c00a9971140a354c9e38175904c29e341532`, R1 HEAD `3d4e9ed5b7fb04fd452481c10d6a72f40bc6719b`. S17 rules, official DEC, S16-only E25A/E26I, provisional P10I, old test profiles and historic records unchanged.

## R1 diagnosis (real R1 artifacts, not R2 results)
R1 candidate seed18001 rotation0 economy N01: R1 ROUND_START G180/O2/P50/Q60, later ROUND_START R4 G96/O1/P12/Q188, R5 G31/O2/P12/Q201; after R3 chronic P<=15, periodic gold production rate0. Industry reached level1. Much investment Q failed to pay back under political G suppression; R1 `oil_request` reserved full industry G before buying oil. R1 military `S18Agent.select` invokes `super().score` (S14 weighted immediate) plus `super().strategic_bonus`, while its base policy's select already adds `strategic_bonus`; this is a differential-vs-S14 double weight bug, not a rule bug. R2 uses exactly one S14 strategic bonus and a lawful own-turn military trigger.

## Frozen R2 tests
- **Pilot**: one seed 18101, rotation0, version candidate/r2, scenario adaptive => 2 attempts. Pilot data overlaps main and cannot increase unique samples.
- **Main**: fresh, chosen without winner search, seeds **18101,18102,18103,18104** × rotations **0,1,2,3** × policies **candidate,r2** × scenarios **adaptive,stop4** = **64 attempted games**. Upper execution budget fixed 64, stop if all attempted, or on CI failure; do not search replacement winning seeds.
- Controlled same seed, same national policy rotation, same S17 game engine rules; R1 candidate and R2 replace ALL four policy agents, so policy difference is not isolated economy/military causal improvement (opponent changes may matter). R2 research and politics inherit R1 decision path, but opponent actions alter their experience.
- Nation/seat assignment: N01..N04 assigned each of the four policies exactly once by rotation; actual shuffled draft/action order is preserved and recorded, never forcibly overridden. Four rotations per seed share the game RNG seed and are **correlated**, not independent runs; only four seed clusters for uncertainty.
- Scenario stop4 decision is relevant only where an economy AI attains industry stage4. If none reaches4, scenarios are duplicate trajectories: exclude duplicates from independent denominators.
- Pilot first, main only after pilot 100% lawful; fail-closed `set -o pipefail`. R1 data never touched and never counted as R2.
- Event-derived per-round raw G/O/Q/P/rate, industry stage/required G/O/I/50G substitutes, pre-development shortfall, action choices, legal purchases, ballots, U, TX, final VP sources. Fixed provenance includes RNG seed/policy/rotation/source commit and raw event hash.
- Rule checks: S17 source checksum, S17-R2 atomic/mutation oracles, historic regression, R2 full event/industry/vote/U/normal/military ledger via original S17 independent oracle, replay identity on same inputs, fatal failure exclusion.
- Conclusions: A=R1 candidate vs R2 policies (exploratory); B=four axis competition; C/D=natural worker occupancy, political voting and military threat response; E=adaptive vs stop4 only if first stage4 observed; F=nation cross. No forced level/winner/agent resource changes; no conditional pre-search of seeds. Even if one observed military or level5 victory, do not assert statistical balance or universal accessibility.
- No human fun, time or timer claims.

### Independence, risk and classification
R2 original code uses public observation for action-phase decisions and revealed public agenda in agenda phase. Industrial phase sees own resources and public ledger. No peek at future deck. Model cannot itself control all opponent quality/seat/order factors. P1 absence of industrial stage4 or military end remains a **coverage gap** and is NOT automatically a rule defect. P2 extra vote/takeover rarity remains NOT OBSERVED if zero. PR must remain Draft, unmerged until total director audit and express user authorization.

## Frozen R2-v0.3 follow-up (pre-execution)
R2-v0.2 CI https://github.com/wonny0801/strategy-boardGame/actions/runs/45102646013 succeeded, artifact ID 14785968107. R2-v0.2 candidate/adaptive 16 games: military zero wins; representative N03 R1 P50 -> R3 P12/0 income, final M86 vs nominal 125 trigger, despite enemy sum57. The base military planner overweights cash/basic fallback after gold depletion and fails to protect P before threshold. This is a **policy failure**, not justification to alter rule thresholds.

A new **R2-v0.3 secondary exploratory hypothesis** is frozen before code/CI: stronger early P buffer, ensure legal gold spending for B/S and one-time country NU; keep one S14 strategic bonus; no military market acquisition mandate. Fresh seeds 18105,18106,18107,18108 x rotations0..3 x versions candidate/r2 x scenarios adaptive/stop4 =64 attempts. Distinct from original R2-v0.2 64; **do not pool** into claimed independent evidence for a stable policy version. Same pass/fail gates and original R2 artifact unchanged. This post-hoc revision tests a documented mechanism, not a search for winning RNG seeds.
