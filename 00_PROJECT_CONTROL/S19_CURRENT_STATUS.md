# S19 CURRENT STATUS — project control index (2026-11-24; S19-R3-DOC)

## 현행 병합 상태 — 2026-11-24 (S20-A)

PR #16 **MERGED**; main `5900f08290b729dd699478602355e20176259c5a`, final PR HEAD `d8d0ed639ec289aa85a43c02d9d88b9bd28c3a4d`, matching final CI [45315652267](https://github.com/wonny0801/strategy-boardGame/actions/runs/45315652267) SUCCESS (job 138181745654). 아래 병합 전 상태 및 승인 문구는 당시 기록이며 현행 상태가 아니다. G9 NOT RUN; S20-A 준비 및 리허설은 별도 기록. E25A/E26I 시험 한정, P10I 잠정, E43C 보류 유지.


**Current authority and merge gate:** merged `main=b402bc028aef6fec6c8d9c61cb877b69f8f98646`; S19 remains **Draft PR #16 / OPEN / UNMERGED**. Director 4 reviewed S19-R3 at HEAD `aae8608fbc35c3bbe631b42ecbd19d790d391d98` and ruled **SCOPED IMPLEMENTATION APPROVED / P0 CLOSED IN TESTED PATHS / P1 DOCUMENTATION CHANGES REQUIRED**. This documentation amendment is not a new engine audit or merge authorization. The matching R3 code CI [#45314672322](https://github.com/wonny0801/strategy-boardGame/actions/runs/45314672322) completed **SUCCESS**. Documentation-only commits have their own HEAD/CI and must be checked independently; do not associate an older CI with a later SHA.

Existing `CURRENT.md`, `MASTER_HANDOFF_CURRENT.md`, and `MPR_GAP_AND_TEST_REGISTER_CURRENT.md` top S14 claims are **HISTORICAL**, not the current S19 authority. Preserve their original at-the-time text; do not promote historical successes to new approvals.

| Category | Current status and authority (no automatic DEC promotion) | Evidence |
|---|---|---|
| S16 approved design | E25A AG-01–06 effects and E26I CAND-IND-02 G/O/I/VP numbers are **S16-only trial approved**; P10I political middle-slot +1I/+1I is **PROVISIONAL** (not numeric trial approval) | `07_DESIGN_PROPOSALS/S16/S16_E46R_CURRENT_INTEGRATED_SPEC.md` |
| E43C / E42T timeout design order | **DEFERRED until after actual human playtesting, as the last design phase**: timeout duration/scope/start/reset/reconnect/AFK/RNG detail has no approval or implementation. E42T future lawful auto-pass / lawful random fallback is a contingent result policy, not a live timer | S16 E46R section “E42T / E43C 시간초과 원칙과 상세설계 연기” |
| S17 source | Original integrated trial engine **UNCHANGED**; SHA-256 `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1` | S19-R3 CI source digest step |
| S18 competition | PR #15 merged; four-strategy evidence approved **with limitations**; N03 military success observed, N01/N02/N04 military instant win not established | Historical `05_EXPERIMENTS/S18/S18_R6_FINAL_REPORT.md` |
| S19 implementation | R3 live technical choices, AG-04 in-process continuation, and completed-child parent-action resumption **APPROVED ONLY IN TESTED PATHS**; not merged or canonical | S19 Draft PR #16, audit HEAD above, `04_TESTS/S19/S19_R3_CONTINUATION_PARITY.py` |
| Actual four-human playtest | **G9 NOT RUN**: 4-seat scripted numeric CLI and AI-generated numeric scripts do not constitute four actual human participants | `05_EXPERIMENTS/S19/README.md` |
| Formal DEC and balance | **UNCHANGED**; no S18 balance claims upgraded, no S9 card catalogue/numeric modification | PR diff and S19-R3 CI |

## Current G1–G9 verification gates (as of reviewed R3 HEAD)

| Gate | Latest status | Evidence boundary |
|---|---|---|
| G1 authority | PASS — mapped scope; full older DEC text provenance still limited | S16 trial/provisional distinctions preserved; S17 original hash verified |
| G2 explicit human decision coverage | PASS — R3 **tested choices and atomic boundaries**; not exhaustive UI coverage | Live per-tier choices, AG-04 correct re-entry, completed P-atom oil/achievement; no silent card precommit |
| G3 invalid inputs / transaction safety | PASS — tested paths | Invalid/stale card, blank selection and interrupted callbacks; original state/ledger conserved or exact continuation; unforeseen programmer faults fail-closed |
| G4 normal 4-seat 6R | PASS — scripted only | Seed 19001, deterministic 2/2, 272 events / 320 numbered inputs |
| G5 military terminal | PASS — scripted only | N03 R5 MILITARY, terminal branch exactly once, no 6R final, U ledger balanced |
| G6 independent ledger | PASS — covered paths | S17 R1/R2 oracles plus S19-R3 interrupted vs uninterrupted full `snap()` and event-list parity |
| G7 observation/logging | PARTIAL | Timing/error counters, scripted-vs-human labeling; real-human study data **NOT RUN**, same-OS-account log separation not guaranteed |
| G8 source/history regression | PASS — tested set | S17 unchanged digest; S13 95 PASS; S13-B 77 PASS / historical SKIP 2 / BLOCKED 1; S17 R1/R2 PASS |
| G9 actual four-person human playtest | **NOT RUN** | No real participants, usability or fun evidence |

## Current P0/P1/P2 boundary

- **P0 — CLOSED IN TESTED PATHS, not a universal safety proof.** S19-R3 legal AG-04 seed19341 pause/re-entry, fresh choice after prior claim, grant/TX/card/batch ordering, duplicate submission rejection, and exact event parity **PASS**. A completed oil purchase or POL-SPECIAL approval followed by parent interruption resumes without refund/double work; oil→technology-input interruption also preserves exactly one purchase and no extra open atom window. R2 pre-commit rollback/fail-closed evidence remains valid. No currently open P0 should be asserted for these resolved cases.
- **P1 — OPEN, next review scope.** Process-lifetime only: continuation state is **in-memory**, no persistence/restart after process exit or crash; unexpected programming errors after committed atoms are **fail-closed**, not universally resumable; broader exception/atomic fault matrix and independent complete rule oracle beyond verified paths are unproven; raw private logs are OS-user-only mode 0600 but **not isolated between people sharing the same OS account**, so access control and retention need review; observer/decision-error/tie display and actual logging privacy need human validation.
- **P2 — OPEN.** English and lengthy menu UX, pass-and-play privacy handoff, interface polish, localization and broader observation/QA design.
- **NOT RUN / not authorized.** Real 4-human playtest G9, process restart recovery, online multiplayer, timers, AFK/reconnect and Steam features. A synthetic T1→T2 chain and synthetic TX pre/post claim tests prove mechanism only: **NOT legal-match evidence**. Actual S9 thresholds T1=40/T2=90 and T1-04 +10 do not establish a legal single-action first-crossing T1→T2 route.

## Audit history vs current

- **R1/R2 historical PASS and limitations:** preserve the original dated records in `05_EXPERIMENTS/S19/README.md` and PR history. Their then-open P0 choices were resolved by the R3 audited implementation **within tested paths**. Do not overwrite old hashes/counts or relabel historical SKIPs.
- **R3 approved evidence:** [Actions #45314672322](https://github.com/wonny0801/strategy-boardGame/actions/runs/45314672322), code HEAD `aae8608fbc35c3bbe631b42ecbd19d790d391d98`; AG04 seed19341 uninterrupted/resumed original event ledger SHA `de0a36bc0fb3a5aa2974dd0a55aae43b9d2ff40ec0378a20c320fc4aafe940bd`. Normal 6R event SHA `494dad0a9bf35e81feb993c438ae64801670e38cd5ebac10c8b72cf580ac7778`; military R5 event SHA `edd4c02cbd7bc5d7907b3f7418bfce73954718ea280efef8f5920a60a27f1b2a`.
- **S19-R3-DOC:** this amendment changes **only documentation**; it is not a new R3 engine build. Always cite the **matching** SHA when reporting GitHub CI.

**Merge control:** PR #16 remains **DRAFT / UNMERGED**; separate director 4 independent document audit and explicit user merge authorization required. Do not edit or merge `main`, source engines, formal DEC, existing historical test profiles or CI configuration.
