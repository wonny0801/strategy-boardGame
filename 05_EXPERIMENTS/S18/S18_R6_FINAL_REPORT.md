# S18-R6 FINAL — non-N03 legal military feasibility, competing budgets and structural audit

**Proposed final auditor ruling: R6 IMPLEMENTATION & ORIGINAL-EVENT LEDGER PASS / N03 MILITARY FEASIBILITY PASS / N01–N02–N04 MILITARY FEASIBILITY NOT OBSERVED, LEGAL SEARCH INCOMPLETE / STRUCTURAL RULE DEFECT NOT PROVEN.** R6 closes the S18 expansion stream, preserving PR #15 Draft and unmerged. No gameplay number, DEC, nation power, baseline agent/engine or old test modified.

## I. Exact provenance and approved/unknown boundaries

Original R5 independent audit HEAD `d9119971e6ffd49f8e46a1c7ca7c6c1f28449ed5`; unchanged main `baa4c00a9971140a354c9e38175904c29e341532`. S17 integrated game engine SHA-256 `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1` checked in all R6 CI; S13/S13-B historical and S17-R2 independent original ledger/mutation passed. S16 political P1–P12D and industrial E1–E45S preserved; E25A/E26I **S16-ONLY TRIAL APPROVED**, P10I **PROVISIONAL**. No M125, opponent force sum, O upkeep, own-turn condition, slot, G/O/I/VP, U/DEC109 or nation NU changes.

Original R1–R5 policies and results remain differentiated by *version, seed, original nation rotation and opponent regime*; no retrospective recalibration or aggregate win-rate pooling. Reference R3 original N03 R5 self-turn legal ending `S18-R3V02-r3v02-standard-18210-rot0`, original event SHA `948006d5d5ad17888ca4932869f03707f6997be18feeb2fc8d6322fb41014a7d`, original steps254/258/259 and U21=paid3+destroyed18+balance0 independently revalidated in R6 CI. R4 64/64, R5 64/64 original evidence unchanged. Historical R5 actual 7 non-N03 normal-VP winners independently replayed in R6, NOT included as R6 games.

## II. Pre-registration, original-actions experiment and technical verification

`05_EXPERIMENTS/S18/S18_R6_PREREGISTRATION.md` committed at `97a9bbe78c9bd06beceba37c2d9987562563a980` **before R6 policy/runner and first R6 execution**. Two legal policy variants were specified before results:
- `s_route`: plan toward M125 using up to six unique per-round premium +9S, B1/B2 with fewer higher-B oil steps; afford G/P/O via live action.
- `b_route`: more +10/+8 B purchases and fewer +9S, higher O upkeep and -6P opportunity cost; live action.
Compare vs immutable `r4` pure-military policy. All original nations retain own original NU and property; all actions performed with `S17Game.place(), purchase(), finish_action()`, agenda legal votes, engine industry and DEC109. No seed or player state injection and no stronger nation powers transplanted.

**Fixed, preregistered original 4-nation games:**
| Cohort | Unique seeds | Nation rotations | Military policies | Actual valid | NORMAL | MILITARY | BLOCKED |
|---|---|---|---|---:|---:|---:|---:|
| Standard R2-v0.3 econ/politics/research opponents | 18601–18604 | 0–3 | unchanged R4 / R6 S / R6 B | 48/48 | 46 | 2 | 0 |
| Original legal R3-D3 opponent contest | 18605–18606 | 0–3 | R6 S / R6 B | 16/16 | 16 | 0 | 0 |
| **TOTAL** | **6 independent seed clusters** | correlated within seed | separate arms | **64/64** | **62** | **2** | **0** |

Pilot3 overlaps primary, deterministic replay4 same input and R5 VP replay7 are NOT new sample counts. Policy arms and four rotations for the same RNG seed correlated; do not claim 64 independent samples. Different opponent cohorts never pooled as homogeneous win-rate evidence. No chosen winner-seed search or post-hoc extra outcome-conditioned cohort.

All 64 original `.jsonl.gz` game events, full game SHA-256, original action and chosen legal action scores, per-round G/O/P/rate/B/S/C/M and worker, occupied slot, national abilities, oil purchase/upkeep, cash and political action, agenda/AG04/TX and industry G/O/I/VP, U issuance/payout/loss, end branch and independent `r6_independent_audit.json` preserved in the CI artifact. Independent test explicitly requires military end be the LAST original engine event, correct legal own actor and slot, M>=125 above other 3 forces, O>=B upkeep, no after-end agenda/industry/DEC109/final; normal 6R exactly one FINAL_6R. **64/64 PASS, blocked0.** Four same-input event SHA deterministic replays PASS.

S18-R6 independent CI original SUCCESS https://github.com/wonny0801/strategy-boardGame/actions/runs/45116542165 ; artifact **ID14791733289**, name `s18-r6-legal-nonN03-military` including all raw games, original 7 R5 winner audit and replay.

## III. Observed legal military route outcomes — NOT impossibility proof

**Standard group, 4 games per nation per army AI version.** Peak M measured from *any original event*, rather than only final after R6 upkeep.

| Military owner | R4 original peak M | R6 S peak M | R6 B peak M | R4 military auto-end | R6 S/B auto-end | R6 S/B NORMAL military-VP wins |
|---|---:|---:|---:|---:|---:|---:|
| N01 | 114 | 103 | 103 | 0/4 | 0/8 | 0 |
| N02 | 111 | 111 | 111 | 0/4 | 0/8 | 0 |
| N03 | 127 | 123 | 126 | **2/4** | 0/8 | 0 |
| N04 | 116 | 90 | 99 | 0/4 | 0/8 | 0 |

**N01: LEGAL FEASIBILITY NOT OBSERVED; search incomplete.** Source starting G120/O2/B15/S0, original NU01 +75G costs one worker, purchased oil discounted 2G/unit. R6 standard s_route seed18601 rot2: ROUND1 used NU01, MIL-H-S, MIL-M-B1, MIL-U-O but **no reinforcement**, causing only four original placements; ROUND2 P44→20 (next income50%); ROUND3 P20→12 (next income0), ROUND4 used four POL-F to repair; remaining military investments insufficient, peak M101. Original event SHA `e6dd10c367c11cb42191e0fd9bc5365da9a1b9054da14fb790e1cd30602d94ff`. R4 same seed original peak114 but R6 upkeep lowered B78→60 in round6; original `794cbf34443ead3c25002158001e23cbb43ad1873638ed028a590cc72aadfa41`. First observed causal planning constraint: early income/P failure and worker opportunity; counterfactual legal alternatives unproven.

**N02: LEGAL FEASIBILITY NOT OBSERVED; search incomplete.** Source starting G135/O2/B15/S0, political NU03 +25P (+political resilience). R6 s_route seed18601 rot1: early high S and B1 yield M34→53→72 but original round3 P45→21, round4 P21→17; rate50/0 caused cash deterioration and last R6 M100. Original SHA `039827fd62d8e159c50bb43a002192d369ec698f2dd3b7c9a16628ea715a71ad`. R4 same seed had actual round5 B84→60 and round6 B82→80 on original oil upkeep, SHA `2455ea99ab87c5bbc57ee53dfaee0723ce6dacfa104e8967f52026d2d11ea213`. FIRST bottleneck differs by policy: resource/political maintenance, no claim universally impossible.

**N04: LEGAL FEASIBILITY NOT OBSERVED; search incomplete.** Source starting G120/O2/B15/S0 and research R18, national NU07/08 research/VP. S-route seed18601 rot3 actually placed MIL-H-S in all six rounds, so S+54 was physically acquired; however only 2 B1, from B15→35, original last M89, SHA `d4527488a991ec16f823df4fb621d4596b2e9a5fb49313199ea5213b11bd874b`. Original P dropped 36→32 by R2, then24/16/0 by R6; gold/workers/oil diverted; first observed bottleneck is missing B portfolio despite available S premium and impaired P/income. In R4 comparison original round4 B68→60 and round6 B87→60 due O deficits, original SHA `3125b6e0c3deeaaf71ed0329ab7ce56b80e39a7b4967079d7b7c6d4611dae75d`.

**N03: LEGAL FEASIBILITY PASS positive control, not cross-nation proof.** Original R4 military policy won legitimate 4-country instant games seed18602 rot0 and seed18603 rot0:
- `S18-R6-r4-standard-18602-rot0`, raw SHA `efe8b682554ff644a372d1352b17e4742f8768dd4debdfffe75ddcd30676fa82`; U created30=paid21+destroyed9+balance0.
- `S18-R6-r4-standard-18603-rot0`, raw SHA `993ffef6a764853a5164738f79f466e0567254b0d12c49fb00764800e62a63cd`; U created39=paid24+destroyed15+balance0.
Both final event `MILITARY_AUTO_END` with own occupied MIL-VICTORY, rivals combined below M and adequate oil; no later settlement. R6 S/B v0.1 did not reproduce the N03 victories, corroborating **policy-specific planning weakness** rather than automatic national power guarantee. R6 B in one N03 game briefly reached M125 but O insufficient and no legal own-turn ending.

**D3 opponent cohort:** 16/16 normal complete; R6 S and B direct military wins0/8 each, nonN03 M1250. Rival legal MIL-H-S selected 6 times in S arm vs5 B; rival MIL-U-O selected12 S vs9 B; MIL-VICTORY rival occupancy0 and market takeover approval0. These are *placement counts*, not independent match count and not a quantified causal slot impact. In STANDARD neither military S slot was actually blocked by rivals at the examined military decisions, so primary failure cannot be attributed to observed high-S denial; opportunity economy/worker/P/oil is first identified obstacle. U market denial remains NOT OBSERVED, no forced takeover.

## IV. Source-derived minimum cost vs live verified legal path

Current original `MIL-M-B1`: +10B for55G,-6P,1 worker; B2 +8B/45G,-6P; MIL-H-S +9S/90G/worker and once-per-round globally; MIL-U-O +4O/worker; MIL-F +3B/worker; reinforcements +2 temporary workers per 1 consumed (net +1), A also +1O; G-to-O purchase max(8,20-D-N01discount), creates U3 for each oil. Oil stepped upkeep 0/2/5/9/14/20/25. N03 condition C6 only at O>=8 and ultimate NU06+12S and NU05+6O each independently consume 1 worker.

Existing R5 purely optimistic combinatorial envelope N01/N02/N04 M125 **13 minimum military+victory placements, direct military gold690, -60P, final upkeep O20** vs N03 11 placements/600G/-36P/O9 with NU06/conditional C. It intentionally ignores paid/worker oil, cash income, intermediate upkeep, reinforcement, competing reserved slots and rival force sum. Therefore **no 6R legal witness for N01/N02/N04 is established from the bound**; neither a full state-space impossibility certificate nor new game rule inference. Actual R6 accounts validate the missing economic/turn budget terms.

## V. DEC109 / market / U and NORMAL VP independent replay

Unowned market pays generated U to **the unique highest military M at the round-end DEC109 stage as GOLD** (or carries/destroys at ties according to original engine). U is not direct VP; military end discards outstanding U. Original R6 fixed standard four-game total U paid as gold to military-assigned nation:
| Nation | R4 military control | R6 S | R6 B |
|---|---:|---:|---:|
| N01 | 60G | 30G | 30G |
| N02 | 102G | 54G | 51G |
| N03 | 120G | 78G | 111G |
| N04 | 168G | 12G | 15G |
These totals are cohort-specific aggregate currency *receipts*, not VP or profits or causal benefits (oil purchases also create U). No takeover observed in any R6 cohort; therefore military-lead U interception by market owner NOT OBSERVED, and no military owner forced to acquire the market. Military-only NORMAL VP winner **0** in each R6 army arm.

Seven historic R5 `normal_vp` legal original event SHA games were **re-executed and independently recomputed R6 CI PASS 7/7**, not inserted into R6 cohorts:
| Original winner | Seed/rot | Starting VP | Industry event VP | National ultimate VP | POL_FINAL | NF | NO | TX | Total VP | U received, GOLD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| N01 | 18502/2 | 10 | 79 | 0 | 12 | 0 | 0 | 0 | 101 | 0 |
| N01 | 18503/2 | 10 | 79 | 0 | 12 | 0 | 0 | 0 | 101 | 30 |
| N02 | 18501/1 | 14 | 79 | 12 | 12 | 0 | 10 | 0 | 127 | 9 |
| N02 | 18502/1 | 12 | 79 | 12 | 12 | 0 | 10 | 0 | 125 | 30 |
| N02 | 18503/1 | 16 | 79 | 12 | 12 | 0 | 10 | 0 | 129 | 21 |
| N02 | 18504/1 | 12 | 79 | 12 | 12 | 20 | 10 | 0 | 145 | 21 |
| N04 | 18504/3 | 6 | 79 | 0 | 12 | 0 | 0 | 0 | 97 | 27 |

Every original uncompressed event SHA matched GitHub R5 source artifact, and initial VP + each original per-event VP delta = final VP. `INDUSTRY_DEVELOP` event grant independently validated original stage VP (sum79), national NU04 grant12 only if owner N02, `FINAL_6R` separate POL_FINAL/NF/NO/TX original ledger. Political penalties/other VP audited as part of all action/event deltas; **none contributes an omitted positive VP in these seven specific games**. U GOLD is not added to total VP; indirect industrial funding cannot be declared mechanically causal merely because a nation collected U. Explicit seven original source SHA and replay commands in `04_TESTS/S18/S18_R6_R5_VP_RECALC.py`.

## VI. Final A/B/C findings and closure recommendation

**A, AI policy / resource opportunity failures: supported.** Actual R6-v0.1 S/B routes had too few reinforcement actions, often lost P next-round rate, incurred unfunded G/S and insufficient own actions, and were worse than frozen R4 even for N03. They do NOT certify globally optimal legal choice spaces. R4 already showed N03 stronger under its own income/oil planner. NonN03 failure under weak policy is no proof of engine impossibility.

**B, intended asymmetric national fit: supported.** N03 source +23 conditional M and NU oil/special synergy lowers a plausible investment portfolio's worker/P/maintenance burden while N01 gold, N02 political, N04 technology can better enable other user-approved strategies. R5 independent 7/7 original NORMAL wins for N01/N02/N04 were predominantly 79 industry VP. Four axes still have competing strategies by nation, though pure military across any nation remains unproven.

**C, structural imbalance: risk open, not proved.** Repeated nonN03 instant win NOT OBSERVED through R3–R6 while N03 reaches legal ends. Insofar as the user *demands* military instant wins viable from every nationality, designers should evaluate a **separate narrow** exhaustive legal reachability or stronger planning certificate; only such approved evidence could justify changing rules. No present demonstration that nonN03 M125 impossible under original legal action space, or that human players will have equal/bad win rates.

**Final recommendation to director:** **Accept asymmetric nation–specialty fit while preserving current approved rules (first stated option), close S18 further expansion**, classify nonN03 pure-military legal feasibility **NOT OBSERVED / INCOMPLETE**, rather than invent a new score or adjust M125/oil. If universal all-country military parity becomes an explicit product requirement, open one separately scoped proof task (the second option), not an automatic R7. Third option (new scoring/balance) lacks sufficient verified structural evidence and is NOT recommended. No fresh numerical DEC decision needed. Ask director for independent re-audit and later explicit user merge approval; PR #15 DRAFT / UNMERGED.

## VII. Source reproduction and director audit checklist

```bash
python 04_TESTS/RUN_VERIFIED_REGRESSION.py
PYTHONPATH=03_ENGINE python 04_TESTS/S17/S17_R2_ATOMIC_AND_MUTATION_TESTS.py
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R4_R3_WIN_ORACLE.py
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R6_R5_VP_RECALC.py
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R6_COMPETITION.py --output /tmp/r6_standard --seeds 18601,18602,18603,18604 --rotations 0,1,2,3 --versions r4,s_route,b_route --mode standard
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R6_COMPETITION.py --output /tmp/r6_original_d3 --seeds 18605,18606 --rotations 0,1,2,3 --versions s_route,b_route --mode original_d3
python 04_TESTS/S18/S18_R6_INDEPENDENT_AUDIT.py --directories /tmp/r6_standard /tmp/r6_original_d3 --output /tmp/r6_audit.json
PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S17:04_TESTS/S18 python 04_TESTS/S18/S18_R6_REPLAY.py
```

Independently inspect all 64 raw original event hashes, four controlled full replays, seven independently recomputed historical VP winners, country military history and opponents' legal slots. Only R6 new prereg+agents+runner+audit+replay+VP tool+workflow+report files appended after R5 HEAD. Check this report's original source, actual SHA and trial statuses, and S17 engine checksum; do not merge or elevate trial numerical rules without separate user authorization.
