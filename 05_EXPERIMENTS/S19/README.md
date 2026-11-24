# S19 — audited implementation and playtest evidence register

## 현행 병합 상태 — 2026-11-24 (S20-A)

PR #16 **MERGED**; main `5900f08290b729dd699478602355e20176259c5a`, final PR HEAD `d8d0ed639ec289aa85a43c02d9d88b9bd28c3a4d`, matching final CI [45315652267](https://github.com/wonny0801/strategy-boardGame/actions/runs/45315652267) SUCCESS (job 138181745654). 아래 병합 전 상태 및 승인 문구는 당시 기록이며 현행 상태가 아니다. G9 NOT RUN; S20-A 준비 및 리허설은 별도 기록. E25A/E26I 시험 한정, P10I 잠정, E43C 보류 유지.


## CURRENT — S19-R3-DOC / Director 4 pre-merge documentation review (2026-11-24)

**Latest independently audited implementation:** S19-R3 code HEAD `aae8608fbc35c3bbe631b42ecbd19d790d391d98`. GitHub Actions **SUCCESS**: [#45314672322](https://github.com/wonny0801/strategy-boardGame/actions/runs/45314672322). Director 4 decision: **SCOPED IMPLEMENTATION APPROVED / P0 CLOSED IN TESTED PATHS / P1 DOCUMENTATION CHANGES REQUIRED**. Existing [Draft PR #16](https://github.com/wonny0801/strategy-boardGame/pull/16) remains **OPEN / UNMERGED**. Base `main=b402bc028aef6fec6c8d9c61cb877b69f8f98646` is unchanged.

**Provenance rule:** The R3 audit HEAD and Actions result above describe the **code checkpoint**, not the later documentation-only HEAD. Re-check the final documentation commit SHA and its own Actions status before claiming the document version is verified. No source engine, CLI, original DEC, historical tests, CI workflow or numeric rules are changed by S19-R3-DOC.

### Current implementation status: P0 closed within tested scope

The earlier R1/R2 **technology upfront-precommit, stale AG-04 choices, after-P-atom intervention and child-atom parent-replay gaps are NOT currently open P0s**. S19-R3 implements a live card callback, private **in-process AG-04 continuation** (last vote committed once; simultaneous four-country R+2 once; pre-batch TX; each nation's fresh eligible/unowned tier menu and claim/effect/TX check; batch-end; parent AG04 summary once), and a **completed-child parent-action continuation** that does not repeat worker expenditure, prepay, P-first, previous oil purchase or POL-SPECIAL approval. Both require explicit operator resume. Invalid/stale card and duplicate vote/resume attempts cannot silently claim/reissue rewards. An unexpected programming error is not treated as ordinary voluntary input interruption.

**Independent exercised evidence and parity** from `04_TESTS/S19/S19_R3_CONTINUATION_PARITY.py` and [R3 CI #45314672322](https://github.com/wonny0801/strategy-boardGame/actions/runs/45314672322):

| Path and independent test category | Current result | Execution evidence |
|---|---|---|
| Real legal 4-country AG-04 random draw, seed19341 | **PASS** | Paused before first choice; after first claim; invalid card and renewed choice; after last card; at pre/post TX safe boundaries. All match **exact uninterrupted final `snap()` and full event list**. Original event ledger 94 events, two AG04 claims, one R+2 grant, one AG04 result; SHA `de0a36bc0fb3a5aa2974dd0a55aae43b9d2ff40ec0378a20c320fc4aafe940bd` |
| R2 committed AG04 child, then second selection interrupted | **PASS (resumed)** | seed19341: original grant at step86, first card at step89, repeated last vote blocked, resumed via existing continuation without duplicate rewards |
| Real legal completed oil child followed by parent interruption | **PASS** | Uninterrupted/resumed full event equality; ledger SHA `29328ffb86fa8cd8db26b59dfa614570a81dcbcf6541e1c49ade2c54ff2e21bf`; exactly one purchase |
| Real legal completed POL-SPECIAL achievement followed by parent interruption | **PASS** | Uninterrupted/resumed full event equality; ledger SHA `8624c5be733e576ebf6dece914aa367dbd32dd1cc9fadfbe23ac54bfd11b0764`; exactly one approval |
| Real legal completed oil child, then failed live technology menu | **PASS** | Parent tail resumed without re-running prior atoms; SHA `7a6da7c98c218700098e511d553ea35f415551cee6c2b1720a7c8504889d010b`; extra atom window absent |
| Synthetic single-nation T1→T2 selection interruption | **PASS — SYNTHETIC ONLY** | Tier prompts [1,2,2]; fixture artificially starts R80 with T1 unclaimed; **NOT a legal-match claim** |
| Synthetic TX first eligible before batch / after card | **PASS — SYNTHETIC ONLY** | TX owner/checkpoint event at `AG04_TX_PRE_BATCH` vs `AG04_TX_AFTER_CARD` preserved with original event parity; artificially seeded research/ownership state is **NOT legal match evidence** |

S9 currently specifies T1 threshold 40, T2 threshold 90, and T1-04 +10 R. The observed first-crossing action cannot produce a legal single-action T1→T2 cascade. No card, threshold or unapproved game number was altered to force this outcome.

### G1–G9 latest gate status (R3 code audit, not four-person acceptance)

| Gate | Current status | Qualification |
|---|---|---|
| G1 source/DEC approval mapping | **PASS — scoped** | E25A/E26I S16-only trial, P10I provisional, original S17 SHA verified; older complete DEC provenance still limited |
| G2 explicit human choice and atomic coverage | **PASS — tested paths** | Live tier re-choice, AG04 sequential claim, original between-completed-atoms oil/approval and parent continuation; broader actual-human UX not established |
| G3 illegal input/reentry safety | **PASS — tested paths** | R2 rollback and R3 continuation; stale/invalid ID refusal and duplicate original vote/resume with no event duplication; unexpected programmer errors remain fail-closed |
| G4 scripted 4-seat normal six-round path | **PASS — scripted** | seed19001, twice-identical 6R NORMAL, **272 engine events / 320 numbered inputs**, input SHA `8dfc125e64a105eaaefcb7d67c76339ea3aa4280eec6a7d22ff0b87e5361d231`, event SHA `494dad0a9bf35e81feb993c438ae64801670e38cd5ebac10c8b72cf580ac7778` |
| G5 scripted military instant termination | **PASS — scripted** | seed18210 rotation0, N03 R5 MILITARY, no 6R final; U balance PASS, input SHA `388be8831c32bca90744ef44af43f90ddd1cb0fd31a06ec4743e8216960bb53d`, event SHA `edd4c02cbd7bc5d7907b3f7418bfce73954718ea280efef8f5920a60a27f1b2a` |
| G6 independent engine and state ledger | **PASS — covered paths** | S17 R1/R2 oracle and new R3 entire `snap()` / event-list equality; no universal exception proof |
| G7 observation and logging | **PARTIAL** | CLI JSON timing/input/error source, postgame 0600 mode; no actual human observation; shared OS-account confidentiality/retention unproven |
| G8 regression and source preservation | **PASS — covered set** | S17 SHA-256 `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1` PASS; S17 R1/R2 PASS; S13 95 PASS; S13-B 77 PASS / **historic SKIP2 / BLOCKED1** unchanged; no full S18 re-run |
| G9 real four-human playtest | **NOT RUN** | No actual human participants or measured rule comprehension, strategy choice, usability, session length, enjoyment or replay interest |

### Current open issues and explicit exclusions

| Priority | Current status | Scope |
|---|---|---|
| P0 | **CLOSED IN TESTED PATHS** | R3 AG04 + committed-child action continuation and R1/R2 input atomicity as described above; no claim of exhaustive safety outside covered paths |
| P1 | **OPEN** | Continuation only lives in the current Python process; **process exit/crash recovery NOT IMPLEMENTED**. Unexpected programming error after committed atoms is fail-closed and not generally resumable. Broader fault-injection matrix, same-account postgame log access/retention and human privacy, complete tie/VP audit presentation, real-user observation/logging remain under review |
| P2 | **OPEN** | Local CLI long/English prompts, pass-and-play private handoff and display polish/localization, extended observer UX |
| Human gameplay (G9) | **NOT RUN** | Automated four-seat scripts, even where a strategy policy supplies numeric choices, are NOT four genuine people |
| E43C / E42T | **DEFERRED / NO IMPLEMENTATION** | S16 E43C C explicitly postpones timer length, scope, start/reset, reconnect/AFK and RNG design **until after real human playtest, as the final design phase**. E42T future game-wide timeout result policy is lawful auto-pass, otherwise lawful random candidate; it is not active and must not cause illegal moves or hidden new timing behavior |
| Rule/numeric authorization | **UNCHANGED** | E25A AG-01–06 effects and E26I CAND-IND-02 G/O/I/VP are **S16-only trial approved**, not formal DEC; P10I middle-slot influence +1/+1 is **PROVISIONAL**, not trial numeric approval; six representative agenda cards are not a finalized 21+ card catalog |

### Audit and deployment control

R3 code parity tests reside in `04_TESTS/S19/S19_R3_CONTINUATION_PARITY.py`, R2 rollback tests in `04_TESTS/S19/S19_R2_TRANSACTION_SAFETY.py`, boundary and public visibility tests in `04_TESTS/S19/S19_R1_LIVE_CHOICE_BOUNDARIES.py`. The S19 workflow enforces failure propagation through bash pipefail and runs the original S17/S13/S13-B regression commands. R3 verified the original S17 file digest without modifying it.

**Director 4 follow-up:** review the documentation-only diff separately; distinguish historic R1/R2 test results below from this current R3-approved code scope, acknowledge P1 limitations, and keep Draft PR #16 **UNMERGED** until an independent director re-audit and **explicit user merge authorization**. Timer/AFK, networking, Steam, official DEC, engines, profiles and current CI code are out of scope.

---

## HISTORICAL RECORDS — retain original 2026-11-23 R1/R2-era text verbatim below

The sections below are **time-stamped historical snapshots**, including their then-open P0 labels and older CI/input hashes. They were valid only within their respective earlier HEADs. **Do not interpret “current”, “known GAP”, or “next director audit” inside those historical sections as the current S19-R3 state.** They are preserved for provenance rather than overwritten, and some pre-R1 items were later resolved.

# S19 — human choice coverage / operator safety / verification status (HISTORICAL, 2026-11-23)

## S19 executed verification addendum — 2026-11-23

**Current verified run through HEAD `fe99de0a3c362fb0d0571d7e06dc3e7f37e906f7`: [Actions #45119236972](https://github.com/wonny0801/strategy-boardGame/actions/runs/45119236972) — SUCCESS.** Later commits require a fresh HEAD-specific run.

- S17 original SHA-256 equality PASS; S19 CLI compile PASS.
- S19 normal numeric-input route: seed19001, 6R NORMAL, 272 original engine events, 416 actual numbered input decisions. Two independent runs with identical input SHA `0d70be05d7d6b3c1b1d79b7899671fcd8e7a093e5892cfac0db4550b6feb8a4f` and original-event SHA `fdee965846c434a5085c3292507d0f5c6469099041251d1140718ddf0349cc8e`.
- S19 numeric-menu N03 military path: seed18210/rotation0, 5R MILITARY, 378 numbered input decisions, `MILITARY_AUTO_END=1`, `FINAL_6R=0`, U balance PASS. Input SHA `8b925a80b52ee04f13f577cb645f13d839bef95e4d116e59b836a111475eb7a9`; event SHA `33f4297a2ba178ab36942a5e5e0bdee2fa1af64c6d007dff85a69b8622cca5b6`.
- S19 scenario paths: FOR/AGAINST/TIE_VOID, 50G extra vote, industry development, technology first-claim and national NU07 all PASS. Reject invalid numeric and invalid engine commands with unchanged game snapshot PASS.
- Existing S17 independent original-event `state_ledger` now called on **both S19 numeric routes** in test, in addition to historical S17 R1/R2 tests; CI SUCCESS confirms sampled G/O/P/VP/industry/upkeep/U/normal-final invariants.
- S13 historical 95 PASS; S13-B 77 PASS / historical SKIP2 / BLOCKED1; four original hashes preserved. No S18 64-game rerun.
- **Caveat:** original S18 AI policy helps generate scripted *numbers* in the military reproduction, but all S19 calls go through the numbered CLI and original legal APIs. This proves an interface path and not independent human decision-making or broad military win frequency.
- **HUMAN PLAYTEST G9 = NOT RUN**. There is no observed human session duration, comprehension, satisfaction, or fun.

### Current gate evaluation, evidence limited to above

| Gate | Status | Qualification |
|---|---|---|
| G1 | PASS (mapped approval scope) | S16-only trial/provisional distinct from official DEC; exact full early historical DEC crosscheck remains limited |
| G2 | PARTIAL | Detailed human decision matrix exists; live intra-atom interrupt and technology mid-batch stepper still gaps |
| G3 | PASS (covered cases) | invalid numeric and engine-rejected choices do not alter snapshot; untested pathways remain |
| G4 | PASS (one scripted numeric seed) | 4 seats, 6R NORMAL through CLI, input/event replay PASS; not 4 real people |
| G5 | PASS (one scripted numeric N03 route) | MILITARY at R5, original event and no normal final |
| G6 | PASS (covered S19 game paths) | Original S17 independent oracle directly applied to both S19 routes; not an exhaustive rule proof |
| G7 | PARTIAL | JSON input time/error records, observer sheet prepared; full human interviews/data NOT RUN |
| G8 | PASS (covered regression and source) | Original source digest, S13/S13B, S17 R1/R2; not all historical/edge cases re-run |
| G9 | NOT RUN | No actual 4-person human playtest |

The next director audit must particularly focus on S19 P0 technology precommit and P1 between-atom legal intervention. Full human-choice coverage **must not** be approved from G4/G5 alone.

---


Date: 2026-11-23. Base main: `b402bc028aef6fec6c8d9c61cb877b69f8f98646`.
S17 immutable source SHA-256: `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1`.

## Authority

- Merged S16 design is the current S16 selection layer, **not** an official DEC revision.
- S17 is the original S16 integrated trial engine; S19 imports it unchanged.
- S18 R6 competitive evidence is approved with limitations. N03 military legal route observed; N01/N02/N04 NOT OBSERVED / INCOMPLETE. No human participants tested.
- AG-01 through AG-06 E25A effects and E26I industry values are **S16-only trial approved**.
- P10I influence on political middle cells remains **provisional**.
- Six representative agendas, not 21+ finished cards; no clock, disconnect or timeout mechanism.
- CURRENT / MASTER_HANDOFF_CURRENT / MPR current top historical S14 sections are not latest authority; keep them as HISTORICAL. Latest current base main and S16/S17/S18 merged HEAD should be read alongside this S19 addendum. Exact original historical master wording was not rewritten.

## Human selection audit

Legend: H = human explicit CLI; E = engine automatic (no extra human discretion); G = GAP/partial. Engine status derived from S13B → S14 → S17. All state and event fields listed are read through `snap` and the original engine event stream.

| # | Decision / engine API | Actor, visibility / legality | Actual event and interface | Status |
|---|---|---|---|---|
| 1 | draft / `S17Game(...,draft=...)` | Four operators select one of four unselected public nations; all visible; duplicates rejected | `DRAFT`, CLI unique choices | H |
| 2 | objectives / `draft(order,objs)` | Nation-specific public one of currently valid NO-01..04 plus its NO-05..08; duplicate not allowed | `DRAFT`, CLI selection | H |
| 3 | `start_round(order_choices)` | Lowest VP priority, tie by action order or seeded R1 tie; select unclaimed action numbers; original RNG state preserved | `ROUND_START`, explicit number menu | H |
| 4 | `legal_actions` / `place` | Current actor only, occupied/closed cells excluded; public G/O/VP/P/B/M/R, workers, public goals displayed | placement event, numbered legal list with costs | H |
| 5 | `purchase` / `discard` | Actor at ACTION_BEFORE/ACTION_AFTER only; no other player; requires G/O and positive counts; boundary windows enforced | `PURCHASE_OIL` / `DISCARD`; no interrupt in an uncompleted atom | H; atom-window G |
| 6 | `approve` | Reserver, open special, self-action boundary, threshold & cost; engine rejects otherwise | `APPROVE_*` engine events; CLI displayed for reserved specials | H |
| 7 | `place(NU-*)` | Nation owner; once per ultimate; precondition P/R where required; slot selected only if legal | NU event, 'used' display | H |
| 8 | `tech_unlock` within `place` | Current actor only; stage thresholds and exclusive remaining cards; engine defaults first card if missing map | `CLAIM`, preauthorized tier mapping from interactive CLI | H/PARTIAL; later same-atom availability/recursive claim G |
| 9 | `begin_agenda` | Engine selects highest P snapshot chair, action-order tie. Chair selection is NOT a player decision | `AGENDA_BEGIN`, public snapshot/chair/card | E |
| 10 | `begin_agenda` draw | Public six-card representative trial deck; random draw is not player selection | `CARD_REVEAL`; CLI displays card/effects | E |
| 11 | `vote_order`, `vote` | Four voters, cyclic order after chair with chair last; FOR/AGAINST | `AGENDA_VOTE`, CLI side menu | H |
| 12 | `vote(base,extra)` | Vote owner only; 0..available I base and 0..G//50 extras; exactly 50G per purchased vote | `AGENDA_VOTE`, paid G and I engine event | H |
| 13 | `resolve_agenda` | Engine tallies FOR/AGAINST/TIE_VOID, AGAINST NO_EFFECT; effect automatic per card | `AGENDA_RESOLVE`, AG04 child events; no voting refunds | E |
| 14 | `industry_purchase/develop/pass` | `industry_current` only; available level max5, one successful step per round, costs G/O/I; 50G substitutes missing I | `INDUSTRY_*` events, costs/deficits/rewards shown | H |
| 15 | `settle_round` | After all four industry slots closed; automatic upkeep, U & political; no extra player choice | `ROUND_END`; raw ledger on screen | E |
| 16 | `finalize` | Normal R6 only; engine NF/NO/POL/TX final VP and tie logic; breakdown displayed | `FINAL_6R` | E |
| 17 | `check_win` | Own legal atom, R>=4, MIL-VICTORY reserved by same nation, M>=125, > opponents' sum, O>=upkeep | `MILITARY_AUTO_END`, no post-end turn | E; new CLI path proof G |

## Known constraints / GAPs

- **P0/HUMAN-TECH-ATOMIC:** Engine requires future tier/card selections passed as an upfront map to `place`, and AG04 upfront `tech_choices` on `begin_agenda`. CLI asks explicitly but cannot pause mid-engine transaction for dynamically newly available cards, conflict resolution, or contextual sequential redecision. No silent default is desired. Must design separate engine-supported callback/stepper in a **future approved separate engine adapter**, not rewrite S17 source.
- **P0/G5-MILITARY-PATH:** Existing S18 N03 military end is an *engine path*, not proof that S19 CLI can execute it. An end-to-end scripted numeric input route through S19 must be produced and replayed before G5=PASS.
- **P1/ATOMIC-INTERRUPT:** Existing after-P-atom callback can allow between_completed_atoms purchase/approval, but S19 CLI deliberately does not expose a fake midpoint; full hook-based interactive session remains GAP. This can change available high-stakes legal decisions.
- **P1/REJECT-EVENT:** Some original engine invalid operations append a rejection audit event; `snap()` gameplay state stays unchanged but event stream/step counter advances. UI rejects invalid *numeric input* before calling engine.
- **P1/FINAL-DISPLAY:** Current CLI shows per-country final breakdown dictionary and final VP, but separate interactive tie-break exposition and VP provenance for every immediate event require another report.
- **P1/AG04-PRECOMMIT:** Pre-selecting cards for all nations even when AG04 may not be drawn causes unnecessary input. Precommit can become stale if earlier nation acquires selected card in same batch; classify run BLOCKED, do not silently replace.
- **P2/UX:** Menus are English and long; no privacy-screen handoff (public-only state shown), interface is operational but not streamlined.
- **P2/OBSERVATION:** JSON includes per-input wall timing (scripted vs human) and overall elapsed duration; results from scripted runs must never be reported as human time, engagement, enjoyment or rule comprehension.

## Runbook and evidence gates

Requirements: Python 3.11, standard library, repository checkout.
```bash
python 03_ENGINE/S19_HUMAN_CLI.py --seed 19001 --log s19-session.json
PYTHONPATH=03_ENGINE python 04_TESTS/S19/S19_INPUT_PATH_TESTS.py
python 04_TESTS/RUN_VERIFIED_REGRESSION.py
PYTHONPATH=03_ENGINE python 04_TESTS/S17/S17_R1_INDEPENDENT_TESTS.py
PYTHONPATH=03_ENGINE python 04_TESTS/S17/S17_R2_ATOMIC_AND_MUTATION_TESTS.py
sha256sum 03_ENGINE/S17_S16_INTEGRATED_ENGINE.py
```
All automated evidence must be read from the S19 GitHub CI job, not inferred from writing test files. Existing S18 R1–R6 experiments remain historical. Reproduction input SHA and output event SHA are logged by S19 and must be checked under fixed seed.

### Original pre-CI gate snapshot (historical; superseded by executed addendum above)

| Gate | Provisional status / why |
|---|---|
| G1 authority | PARTIAL — required documents checked; no official DEC comparison complete |
| G2 choices | PARTIAL — enumerated; atomic/card precommit gaps |
| G3 invalid input | NOT RUN — new test exists but has not yet been independently executed |
| G4 numeric UI normal | NOT RUN — scripted numeric path test must execute |
| G5 numeric UI military | NOT RUN — no S19 end-to-end numeric input military script |
| G6 independent ledger | PARTIAL — inherited S17 oracle; S19 distinct independent crosscheck pending |
| G7 observability | PARTIAL — log/timestamps, questionnaire not yet verified |
| G8 source/regression | NOT RUN — CI must check original SHA and historical regression |
| G9 actual human test | NOT RUN — no human participants |

### Observer sheet for real session (blank; not collected)

Record participant IDs P1–P4 without personally identifying information; session start/end; round open/close; input start/decision; agenda/industry/technology selection durations; error/re-entry count; help requests; idle periods; oil/upkeep misunderstandings; strategy switches and reasons; diplomacy; score/knowledge review; subjective 1–5 ratings for clarity, tension, enjoyment and desire to replay, plus free-text examples. Always separate `human` clocks from `scripted` timing and engine event sequence indexes. These are *observations*, never action timeouts.

## Independent director review request

Audit exact S17 source SHA, whether the CLI leaks hidden information, whether choices from S13B/S17 are skipped or silently defaulted, vote/industry accounting, AG04 precommit conflict, same-input replay, normal/military end distinction, and refusal immutability. No merge until actual CI and director review followed by user authorization.
