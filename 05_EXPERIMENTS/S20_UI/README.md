# R2 current scope — user-confirmed UI-2 acceptance contract

R1 audit HEAD 04bc40052cf2026239c717425d59f7bd25bb8329, CI 45323497131 FAILURE. Ubuntu24.04.5/Python3.11.18/Playwright1.51.0/Chromium134.0.6998.35 installation and launch PASS; HTTP and legacy regression PASS. Basic browser prefix assertions reached but suite failed CSP EvalError; scenario suite NOT RUN. Artifact 14888895792 contained menu/setup/board-before screenshots; N04, reinforcement/ultimate and history below fold. Preserve these historical results. R2 replaces wait_for_function with locator/expect without weakening production CSP; separate mandatory regression, HTTP and five browser matrix jobs, fail-fast false, no continue-on-error. Latest HEAD run must be checked before claiming PASS.

## UI-2 mandatory user decision (not game-rule DEC)
- Four fixed seat-based nation panels: top-left, top-right, bottom-left, bottom-right. Never single row/column; no relocation on order or VP changes. Persist across detail menus; active actor identified by text and border as well as color.
- All four panels always display public nation name/ID, color/icon, VP, gold, oil, approval, remaining regular/temporary workers, effective military, research and industry level. Compact icons/numbers, no lengthy text.
- Click any nation for public-only detail: unique ability, fixed and selected objectives and conditions/progress, two ultimates and used status, owned tech/effects, resources/production, base military/modifiers, oil upkeep, approval penalties, industry and public VP provenance. Never expose private data.
- At 1920x1080 viewport no page-level horizontal or vertical scrolling. All panels, round/phase, active actor, navigation, central board, pending decision and confirm/continue controls fit. Use tabs, submenus, pagination, detail popups, tier grouping, history pages, collapsible details; minimize detail scrolling. Hiding overflow or clipping is not acceptance.
- Central shared board: economy/politics/military/technology/reinforcement/special cells and national ultimates access; distinguish available, occupied by another, unmet condition, round-locked, permanently closed, unlimited. Show worker and owner, primary cost/effect, detailed tooltip/popup. Engine authority only; no JS rule duplication or invented legality.
- Fixed navigation: board (placement/occupancy/closure), exchange (oil buy/price/owner/U), military (rank/base/effective/upkeep/instant win), technology (thresholds/tier cards/effects/ownership), politics (approval/influence/chair/revealed agenda/vote), industry (levels/cost/reward), nation (abilities/objectives/ultimates/effects), history (public actions/results), help (rules/terms/controls), settings (display/operations). Nation panels and progress remain visible. Navigation, reading and popup open/close must not mutate engine, resources, workers, VP or ledger.
- Pending technology/vote/industry/atomic choices identify actual decision actor/conditions, persist prompt ID/state across menu navigation, never silently default or omit. Reduce duplicate board/common choice controls; preserve prompt ID and validation.
- Korean-first, compact nation/resource icons, worker pieces, action/tech/agenda cards, clear buttons/tabs and availability states; internal IDs secondary. No commercial art, animation, audio or Steam.
- Acceptance in actual Chromium 1920x1080: four panels in fixed corners, all required core data inside viewport, no page scroll/clipping/overlap, every action cell and all menus accessible, navigation leaves full snap/events unchanged and retains pending choice ID, active actor identifiable without color alone, actual controls clickable, real screenshot. Check seat positions before/after order and VP changes. No screenshot-only mockup acceptance.
- UI-2 priority: shell/corners/board/navigation/nation detail/exchange/military, Korean cost/effect, eliminate duplicate controls. UI-3: setup, technology/politics/industry dedicated decisions, settlement/normal/military outcomes, participant choices/timing/errors, normal/military/aborted JSON, log access control, S20-A observation forms. UI-4: full legal normal 6R and military browser routes with CLI/engine parity, operating PC usability, no-scroll/corner/navigation tests, privacy/log controls, human readiness. G9 NOT RUN.
- R2 does not implement layout; UI-2 cannot start before actual core representative browser verification and director/user approval. No S17/S19/DEC/profiles/history/main/PR17 change; E25A/E26I trial, P10I provisional, E43C deferred. No time limit/AFK/reconnect/process recovery/network/Steam.

## R3 — residual rejection feedback
R2 final audit HEAD b08eb0c81b7ac63ca0eb21c48fc9c258795ded4a, run 45327033598: six jobs SUCCESS, basic browser FAILURE at #notice empty after real ECON-GROWTH rejection. ECON-F 13-input prefix snap 08a175c113cfa7b12e91a78ee017289ffa87ec6ec92a1ac19308729bd6ecd4d3 events a4a706ff9615d0a03840e3848fc27d00a330107fa3e3e936326bf6445b8d0fbf, delayed old GET delivered, duplicate DOM click, HTTP isolation/fault tests passed. Historical R2 viewport body 1920x1588 at 1920x1080; layout debt remains UI-2.
Static diagnosis: legacy Game.approve returns a truthy rejection event dict (legality=False); original Terminal.submit tests literal False and may return True. BrowserTerminal now normalizes only direct matching approval rejection records, checks entire snap unchanged, preserves ledger and safe reason mapping. Operator-only last_rejection trace verifies actual original return and direct rejection in browser test. HTTP receipt and engine notice separate; engine notice derived from accepted revision, also restored on equal revision and navigation. No source engine/CLI change. Adversarial real delayed receipt/GET, equal polls, menu, reload and follow-up tests required. Actual diagnosis and closure require final HEAD execution logs.
R2 representative parity historical evidence (seed / inputs / events / snap SHA / events SHA):
- TECH_CHILD 19351 / 19 / 7 / 49a96f212d99b82c3ddee6d8217a173054bf61515d29fa62f33b33a204c2b292 / fafc14cb1b725cb7f77b171affe782d121316f89ce65908ea073f6cbd45fc5cb
- AG04 19341 / 112 / 94 / 7707a8dc0cfc73ba67e9c9a1a6e74ce98b11ec5374b1ce8ec35820441711544c / 8e6ff399ac4b8adfb17e1da605f786443a40cbef26ec965912b08f4de485a5df
- OIL 19331 / 20 / 9 / 6e73fe55cc23fd3ff9e8e311cd8eb65edb554478c97e922ea1fa2237ccb5da49 / 7a544ca1a029f7b792d3c3643d6039d3fc93cb4601b9e39b65c5c09012d82f36
- APPROVE 19332 / 193 / 162 / 7b4dfb0c8d46bd6f1e4457a7f50bd6edda7ec5fabc8df8582ce9e2027c8432e4 / 42755a026b8fdd68d389bf6296deeea1b5c6842826c0e365b05dd635b96119be
R3 current status: check exact HEAD CI, no assumed success. UI-2 contract above unchanged; G9 NOT RUN; no merge or UI-2 start until independent director audit and explicit user approval.

---

## R1 — browser and transport remediation (unverified until exact HEAD CI)
Original audit e093e866252342e590696bfd6be789a7ca32cd73, failed run 45322557162: Playwright 1.51.0 unsupported Ubuntu 26.04, browser NOT RUN; existing regression PASS. R1 pins Ubuntu 24.04, prints Python/Playwright/Chromium versions, compiles new code and executes independent stdlib HTTP before installing browser. No failure suppression.
Revisioned detached snapshots; button-bound prompt ID/index; stale GET rejection; busy lock; HTTP acceptance is receipt only; sanitized engine rejection feedback and fail-closed status. Transport rejections must preserve gameplay state and ledger; engine-level rejected calls may retain original rejection audit event per S19 contract. Local same OS user trusted; token is not participant authentication. BrowserTerminal now collects accepted input and time in memory (browser_unverified), not verified human time. Persistent normal/military/abort JSON, participant/error timing, observation linkage and access restrictions remain mandatory UI-3/4. Browser reload retains live stack; no process recovery.
Tests: stdlib HTTP invalid/stale/token/origin/race, synthetic exception; browser seed19001 setup, ECON-F, prefix parity, rapid click, delayed GET, reload, viewport captures; scenario browser prefixes TECH_CHILD 19351, AG04 19341, OIL 19331, APPROVE 19332, original Terminal same-input snap/events equality, no state injection. Oil fixture omits historical intentional wrong-actor call (not exposed via UI). TX actual claim may not occur in legal AG04 prefix; synthetic TX original S19 regression is separate. Full normal/military browser matches, dedicated menus, persistent observations remain UI-2/3/4. G9 NOT RUN. Check exact final HEAD CI before declaring any R1 pass. No screenshot inspection claimed until actual artifacts reviewed.

---

# S20-UI-1 — local graphical playtest foundation (DRAFT)
Base main: 5900f08290b729dd699478602355e20176259c5a. S20-A PR #17 remains untouched. S17/S19 source, official DEC, historical records and profiles unchanged.

## Run
Python 3.11, standard library only for game server:
```
python 03_ENGINE/S20_WEB_SERVER.py
```
Open http://127.0.0.1:8765 in Chrome/Edge. One local shared screen, four seats; do not expose port externally. Browser reload restores current pending choice in the same server process. Ctrl+C/process death loses session; no reconnect, AFK, timeout, or RNG policy implemented. Seed is an operator reproduction parameter, not sent to browser.

## Architecture
S19 Terminal subclass overrides ask, public and live callbacks to present finite choice lists. One engine thread owns all state and blocks on a Condition until HTTP accepts the exact prompt ID and index. No automatic human choices, no JS rules, no replay of parent action on reload. S19 existing continuation stays intact; voluntary interruption/resume is not a new browser feature. Unexpected exceptions fail closed. HTTP reads detached public snapshots, not running engine objects. Explicit player field list and event header projection only; raw event list stays in server memory. Host/origin/token validation, loopback bind, no arbitrary paths. Same OS user / local process is trusted; no remote-player security claim. No persistent raw log yet.

## Screen plan
1 menu: start; 2 nation draft: explicit unique options; 3 public goals: existing S19 choices; 4 order: explicit number choices; 5 board: action cards grouped by domain, occupied/closed/currently unavailable; 6 nation panels: public resource/worker/goal summary; 7 market: owner/U read-only, purchase via shared choice panel; 8 military: sorted B/M; 9 technology: ownership and live prompt; 10 politics: revealed card and explicit vote prompts; 11 industry: levels and existing choices; 12 settlement: event header only, detailed UI pending; 13 final: termination label, detailed scoring pending; 14 help: basic trial/operation notes; 15 record: last 40 public event headers. Specialized cost/condition descriptions, card UI, numeric selectors, localization, final breakdown, detailed observer tools are UI-2/3 work. Inactive tile reason is generic, not a fabricated engine condition. S19 existing candidate list is authoritative for placement; other commands can still be rejected by engine. Full 1920x1080 layout usability not yet established.

## Evidence
CI workflow s20_ui.yml runs original S19 regression commands plus actual Chromium/HTTP test with setup, a legal ECON-F click, full original S19 event and snap parity against same-input CLI replay, invalid index, duplicate race, reload, public field checks, screenshot artifact. At authoring time all new tests NOT RUN; check exact HEAD Actions logs, not this plan, for outcomes. Browser AG04/atomic/normal/military full-path tests remain UI-2/3. Existing S19 regression does not establish browser-specific coverage. No actual human participant (G9 NOT RUN).
E25A/E26I trial only, P10I provisional, E43C deferred; no official rule change. S20-A observation documents remain for later adaptation.
Rollback: close draft; main unchanged. Independent director audit and explicit user merge authorization required.


---
## S20-UI-2-R2 implementation and acceptance ledger (2026-11-24)

This section records implementation work on existing Draft PR #19, branch `feature/S20-UI-2-table-board`, based on main `018eca0941da6d0c6aee230728cd0e4027d3db1d`. This implementation is NOT an official DEC or trial-numeric approval. Original source engine, S19 adapter/CLI, profiles, historical regression evidence, main and PR #17 are out of scope and must remain unmodified.

### Implementation summary
- `03_ENGINE/S20_WEB_SERVER.py`: read-only structured public projection of nation abilities, fixed/optional objective conditions and progress, both national ultimates and used status, claimed technology effects, production/resources, political impairment, base/effective military, upkeep, current military ranking, military victory checkpoints for display only, market takeover/fee explanation, research thresholds/technology owners, industry costs and event-derived public VP deltas. Game engine retains all authority and is never called to resolve/check a victory from a read-only request. Internal raw event snapshots are never exported.
- `03_ENGINE/s20_ui/app.js`: fixed four-seat panels and 10 persistent menus; grouped nation detail; read-only market/military/tech/industry views; 6 category tabs for common board cells; duplicate place decisions removed from the common choice list only while their primary real board control is available; explicit `data-option-index` and `data-prompt-id`; pagination of remaining engine choices; original decision actor, prompt, busy/stale HTTP guard and rejection feedback preserved. Other menus continue to expose the entire original choice list through page navigation.
- `03_ENGINE/s20_ui/style.css`: legible action tiles, category controls, state labels, scoped scrolling for detailed reading, and nation-detail headings.
- `04_TESTS/S20_UI/S20_UI_HTTP_TEST.py`, `S20_UI_TABLE_BROWSER_TEST.py`, `S20_UI_SCENARIO_BROWSER_TEST.py`, `S20_UI_BROWSER_TEST.py`: structured public projection, per-metric geometry, category reachability, nonmutation across menus/dialogs, original engine option index and placement via real board tiles, scenario parity, actual rejection and subsequent legal decision.

### User contract and acceptance boundaries
- Four seats are bound to nation ID, not current VP, turn order or military rank. Nation overview always shows nine public fields (VP/G/O/P/regular workers/temporary workers/effective military/research/industry level); actor/decider rendered with text and border. Nation detail has grouped public information instead of JSON.
- A shared board contains economy/politics/military/technology/reinforcement/ultimate cells, with accessible category switches rather than hiding cells below the fold. A cell is active only when the original engine prompt contains a matching placement choice; disabled reason stays generic if the engine does not disclose detailed legality. Korean labels/effects are sourced from existing engine tables; no authority is moved to the UI.
- Mandatory technology/politics/industry specialist forms belong to UI-3, not this PR. Actual human four-player validation G9 remains **NOT RUN**. No Steam, online multiplayer, timeout/AFK, reconnect, persistent server restart recovery, RNG rule, production CSP relaxation, or S20-A PR #17 edits.
- Preserve E25A/E26I **TRIAL ONLY**, P10I **PROVISIONAL**, E43C detail design after real human playtest. Main merges only after independent director audit and explicit user approval.

### Verification protocol and results
- Original S20-UI-1 scenario hashes from this README must be compared, not replaced. Historical S13 95 PASS and S13-B 77 PASS / historical SKIP 2 / BLOCKED 1 must not be reclassified.
- G1: 1920×1080 Chromium document scroll extents, four seat bounds and individual stat bounds, action tile bounds and actual buttons. G2: genuine legal VP-changing scenario seat positions, not fixture injection. G3: board placement, occupancy and category navigation. G4: all ten menus and engine-event/prompt snapshot stability. G5: four country dialogs, market, military and public-only information. G6: TECH_CHILD, AG04, OIL, APPROVE, old GET, delayed POST, equal revision polls, reload, engine rejection and legal follow-up. G7: inspect actual artifact ZIP / PNG internal content as well as decoding and dimensions. G8: entire mandatory eight-job matrix at same final HEAD. G9: NOT RUN.
- Historical CI `45337961179` was 8/8 SUCCESS at the original incomplete UI-2 HEAD `41f1712082083eeb1c022e70b90c2f4d5db97c3b`; it is **not** final acceptance evidence. Intermediate new commits can have failed or pending CI; only the ultimate exact HEAD may support a PASS.
- Read-only viewing or opening/closing dialogs must leave full gameplay snapshot SHA, events SHA and prompt ID identical. A successful HTTP receipt does not mean an engine action succeeded.
- Actual run command: `python 03_ENGINE/S20_WEB_SERVER.py` (loopback 127.0.0.1:8765; local four-seat shared display). Run matrix via `.github/workflows/s20_ui.yml` PR-triggered GitHub Actions.
- Final verdict must remain **DIRECTOR AUDIT NOT AUTHORIZED** until all required actual viewport/browser/oracle/artifact evidence is independently verified, recorded against an exact final HEAD, and the user-approved merge gate is satisfied. Draft PR #19 stays unmerged.


### R2 verified implementation baseline and CI evidence (2026-11-24)
- Verified code HEAD (before this evidence-only documentation commit): `19766d74965d92e746e8e76df3380d1b08c6514a`.
- Full actual run for that HEAD: https://github.com/wonny0801/strategy-boardGame/actions/runs/45341388062 — **8/8 SUCCESS**.
- Job IDs: s20-ui `138265619299`; http `138265618907`; TECH_CHILD `138265619158`; AG04 `138265619417`; OIL `138265619324`; APPROVE `138265619154`; table `138265619337`; basic `138265619274`.
- Exact oracle results: TECH_CHILD 19351/19 inputs/7 events `49a96f212d99b82c3ddee6d8217a173054bf61515d29fa62f33b33a204c2b292` / `fafc14cb1b725cb7f77b171affe782d121316f89ce65908ea073f6cbd45fc5cb`; AG04 19341/112/94 `7707a8dc0cfc73ba67e9c9a1a6e74ce98b11ec5374b1ce8ec35820441711544c` / `8e6ff399ac4b8adfb17e1da605f786443a40cbef26ec965912b08f4de485a5df`; OIL 19331/20/9 `6e73fe55cc23fd3ff9e8e311cd8eb65edb554478c97e922ea1fa2237ccb5da49` / `7a544ca1a029f7b792d3c3643d6039d3fc93cb4601b9e39b65c5c09012d82f36`; APPROVE 19332/193/162 `7b4dfb0c8d46bd6f1e4457a7f50bd6edda7ec5fabc8df8582ce9e2027c8432e4` / `42755a026b8fdd68d389bf6296deeea1b5c6842826c0e365b05dd635b96119be`. ECON-F 13 inputs `08a175c113cfa7b12e91a78ee017289ffa87ec6ec92a1ac19308729bd6ecd4d3` / `a4a706ff9615d0a03840e3848fc27d00a330107fa3e3e936326bf6445b8d0fbf`.
- Actual direct rejection: legacy Terminal returned truthy, direct rejection true, `threshold/cost unmet`; full snapshot unchanged `3ce4fbb8fdcda2e0d638c47ca141619d7e1bb3dd92b0ec0bb1aaf39a975fa6bc`; exactly one rejection audit event, DOM/server feedback equal, actual delayed GET and POST receipt, equal revision, menu transition, reload, legal ADVANCE and feedback cleared.
- TABLE geometry in 1920×1080: N01 (10,110,260,217), N02 (1650,110,260,221), N03 (10,847,260,217), N04 (1650,847,260,217); actual nation metrics and board tile bounding boxes and document scroll dimensions asserted. Separate legal APPROVE scenario changed VP while all four nations stayed anchored to their corner (bottom panels checked by bottom edges).
- Actual TABLE artifact https://github.com/wonny0801/strategy-boardGame/actions/runs/45341388062/artifacts/14895429951: ZIP downloaded, 16 PNGs decoded at **1920×1080** (board, ten menus, four details, occupied), visually reviewed including military two-column cards and no visible overlap of key controls. Basic browser artifact https://github.com/wonny0801/strategy-boardGame/actions/runs/45341388062/artifacts/14896012722: six PNGs decoded including actual `rejection.png`, whose engine rejection message, action tiles, prompt controls and fixed corner panels were visually reviewed.
- G1–G8: PASS on the exact verified implementation HEAD, within the tested browser paths. G9: **NOT RUN** (real four-person human playtest was not conducted). UI-3/UI-4 remain future scope.
- This documentation update creates a subsequent commit HEAD; it must not be confused with the preceding fully verified code HEAD above. Recheck the resulting documentation-only HEAD CI before final director submission. PR #19 stays Draft and unmerged; independent director audit and user merge approval required.


### R2 post-stream-resume verification (2026-11-24)
- The previous interrupted test enhancement `949c3847aa39818cc5f9510095cad1e5e387f5db` introduced an invalid assumption: the APPROVE prefix was already past the initial action-order choice, so observing only the `actions` phase could not demonstrate a second order. Actual CI `45344103919` found that discrepancy (APPROVE failure). The source gameplay remained unchanged; this was a test oracle scope error.
- Corrected existing browser oracle in `77707b0049106ba6c8319a2df6679997504b4a81`: capture the authentic round-0 pre-selection `order` and nation seat bounds, then compare against the genuine first-round selected action order, unchanged corner anchors and independently changed VP from the legal APPROVE path. Actual output: `('N01','N02','N03','N04')` -> `('N03','N04','N01','N02')`, fixed positions after the VP change.
- **Verified code + tests HEAD** `77707b0049106ba6c8319a2df6679997504b4a81`, [actual eight-job PASS run 45344409186](https://github.com/wonny0801/strategy-boardGame/actions/runs/45344409186). Job IDs: AG04 `138275405646`, HTTP `138275405873`, OIL `138275405912`, S19/engine regression `138275405983`, APPROVE `138275406024`, TABLE `138275406049`, basic `138275406052`, TECH_CHILD `138275406152`. All completed SUCCESS.
- The same historical TECH_CHILD/AG04/OIL/APPROVE + ECON-F snapshot/event hashes and actual rejection before/after snapshot remain identical to the verified values recorded above. No new game engine or DEC modification.
- Exact-run TABLE [artifact 14897970555](https://github.com/wonny0801/strategy-boardGame/actions/runs/45344409186/artifacts/14897970555) downloaded: ZIP contents 16 PNG (1920×1080) plus stdout text. Basic [artifact 14897696149](https://github.com/wonny0801/strategy-boardGame/actions/runs/45344409186/artifacts/14897696149) downloaded: 6 PNG (1920×1080) plus stdout text, including genuine `rejection.png`. Internal images decoded and inspected: corner panels, readable military ranking and public conditions, ten menus, four nation dialogs, occupied cell and rejection text. Previous intermediate failed test is historical, not hidden or retroactively passed.
- P1-01..P1-06 addressed in the bounded UI-2 implementation. G1..G8 passed for actual tested legal Chromium paths, G9 remains **NOT RUN**. No genuine four-person human usability test, UI-3/UI-4 completion, 6-round full browser route or Steam integration is claimed.
- Any later documentation-only commit changes the PR HEAD; run the full exact-HEAD CI again and record its run in the final director handoff. Keep Draft PR #19 open, unmerged.


### S20-UI-2-R3 director audit follow-up — scoped public information completion (2026-11-25)
- Request: P1-07 TX-01 information, P1-08 initial VP and deduplicated event sources, P1-09 real deciding nation, P2-01 duplicate country name and Korean explanation cleanup. Baseline director audit: `87c149ab95f98e7a85f5a8eadab2dd11a6bcaf5c`; historic verified run `45344787107` (8/8 success). All earlier tests, their accepted snapshot/event SHA and historical records above remain immutable references.
- P1-07: TX-01 is separate from normal 4-tier `TECH` cards; owner is solely read from engine `snap()["tx_owner"]`. The engine `_claim_tx` checks R >= 320, with eligible priority from `game.order`; engine `finalize` awards `floor(.20 * R)` VP only to its owner at **normal 6R final settlement**. UI technology menu and nation details state the owner, separate category, threshold and final effect. Projection tests include an explicitly marked **synthetic fixture** setting TX owner: a legal full-game TX claim is *not* inferred from that fixture.
- P1-08: `initial_vp` comes directly from the engine player record and is displayed separately from subsequent VP changes. Child/parent summary events can carry an old `pre_state`: the projection iterates chronologically and books the difference from the **last observed post-event VP**, thus not booking the identical child VP again in the parent. It exposes `vp_event_sum` and independent `vp_reconciled` (true/false), never invents balancing entries, and never publishes raw `pre_state/post_state`, RNG, seed or private log objects. A synthetic duplicate-event fixture is separated from real match assertions.
- P1-09: existing TECH_CHILD and AG04 legal browser prefix tests assert prompt caption nation = HTTP `choice.actor` = visible header deciding nation = owning card `data-decider` and dashed outline; other nation cards lack the focus. They navigate between technical/menu and board with the same prompt, engine snapshot and event ledger, and inspect the case screenshot. AG04 checks a genuine deciding nation different from the current action turn.
- P2-01: unapproved nation names are not generated; each nation card and detail uses its single ID only. TX-01 and VP source labels and Korean effect explanations have been added without UI-3 work.
- Source engine, S19 CLI/adapter, official DEC, trial profile, main, PR #17 are unchanged by R3; E25A/E26I TRIAL ONLY, P10I PROVISIONAL, E43C DEFERRED and G9 NOT RUN remain binding. R3 tests and screenshot results must be checked against the **final PR HEAD** before requesting Director 5 final independent audit. Do not merge PR #19 or commence UI-3/UI-4.

---

## S20-UI-3 — independent Draft PR #20 (implementation in progress, 2026-11-25)

- Approved starting main: `5e90daa4b429bb23831c3c22f30a63409dacbdfd`. UI-2 PR #19 was merged; its final audit and historical R1/R2/R3 records above are preserved.
- Branch: `feature/S20-UI-3-specialized-interaction`. Draft PR: https://github.com/wonny0801/strategy-boardGame/pull/20 . No merge authorized.
- Specialized technology/politics/industry cards derive *only* from the currently pending engine `choice.options`. Cards submit the original `choice.id` and zero-based option index. Public catalog values are display metadata, not legality rules. Non-specialist engine options remain accessible in the common panel. Game setup still uses its original shared choice controls for regression compatibility.
- Read-only terminal view distinguishes engine-provided NORMAL/MILITARY from operational abort/block; shows final public VP provenance and operator JSON save confirmation. Displayed VP order is expressly not an authoritative tiebreak winner algorithm.
- `S20_PLAYTEST_RECORDS.py` writes versioned operator-only JSON under `S20_RECORD_DIR` (default `s20-private-records/` relative to server launch directory) using a random session ID and same-directory temporary file / replace / readback. POSIX mode 0600 is enforced where supported, not a Windows ACL guarantee. Do not serve this folder or upload its raw contents to public CI artifacts.
- The recorded data contain a seed, full engine snap/events and hashes **for the local operator only**. Participant HTTP state exposes only a generated record ID and saved/failed flags; there is no HTTP download route. No real participant identity is verified. `input_mode=browser_unverified` and timestamps represent server-side prompt exposure to accepted HTTP input, not validated human deliberation duration.
- `Session.abort()` is an operator-side server method; Ctrl+C or supported normal console shutdown uses it to save an ABORTED record when a game is running. No forced game move, AFK policy, network authentication or process-restart recovery.
- `04_TESTS/S20_UI/S20_UI3_RECORD_TEST.py` tests **fixture** NORMAL/MILITARY/ABORTED/BLOCKED writer outcomes, JSON readback, idempotent finalize and save failure; also real loopback HTTP private-path denial and operator abort. The fixture tests do not prove full normal/military browser matches. `.github/workflows/s20_ui.yml` adds `ui3-recording` without removing existing eight jobs.
- Scenario browser tests exercise actual technology and political specialized cards while comparing full engine event and snapshot parity against original S19 traces; screenshots are CI artifacts and must be downloaded and inspected before the UI-3 director submission.
- Preserve E25A and E26I as **TRIAL ONLY**, P10I as **PROVISIONAL**, E43C time-limit design **after actual human playtest**, G9 **NOT RUN**. PR #17 remains untouched. S17/S19 original engines, official DEC, numeric trials, and main are immutable.
- Open limitations and U3 gates: full settlement breakdown and round-by-round history, complete specialized industry browser-path verification, participant operator alias UI, comprehensive abnormal server persistence, full PNG inspection, and U3-G01–G12 final independent acceptance remain in progress. UI-4 full match paths and S20-B 4-person playtest remain explicitly out of scope. **Do not claim S20-UI-3 implementation PASS from this intermediate commit.**

### UI-3 operator commands and evidence boundaries (current development state)

Run the shared-screen server from repository root with Python 3.11:
```bash
python 03_ENGINE/S20_WEB_SERVER.py --port 8765 --seed 19001 --record-dir s20-private-records --alias N01=tester_01 --alias N02=tester_02
```
Open `http://127.0.0.1:8765/` on the same computer. Anonymous aliases are optional, local operator inputs only, per nation seat N01–N04. Omitted aliases become `anonymous-01` through `anonymous-04`. Alias strings are not verified identities. Do not use real names or contact information. End a running session with Ctrl+C on the operator console; normal SIGTERM on POSIX triggers graceful shutdown and an ABORTED JSON where an active game exists. Force kill/power loss is not guaranteed recoverable.

`s20-private-records/<random-session-id>.json` is an **operator-only raw** record. Keep it out of Git, CI public artifacts, static hosting and untrusted users' filesystem reach. The default relative directory is ignored in `.gitignore`. `S20_RECORD_DIR` sets the default if `--record-dir` is not passed. POSIX 0600 is implemented where supported; Windows ACL and operating-PC integration require later validation. The server intentionally has no record download API, and no process restart recovery.

JSON fields include schema_version, game_id, profile/trial policy, participant seats, created/finished timestamp, outcome, error list, input entries (original prompt ID and zero-based index, actor, round/phase, HTTP receipt, engine outcome, monotonically measured decision period, unverified source), raw engine snapshot/events and SHA, operator-only seed, integrity and completion indicators. Only `record_status.id/saved/save_failed` is projected to local participant HTTP, not raw logs or OS paths. HTTP receipt is **not** engine success, and measurements are not verified human decision time.

Test commands:
```bash
PYTHONPATH=03_ENGINE python 04_TESTS/S20_UI/S20_UI3_RECORD_TEST.py
PYTHONPATH=03_ENGINE python 04_TESTS/S20_UI/S20_UI3_INDUSTRY_BROWSER_TEST.py
PYTHONPATH=03_ENGINE python 04_TESTS/S20_UI/S20_UI3_RESULT_BROWSER_TEST.py
node --check 03_ENGINE/s20_ui/app.js
```
Chromium test commands require Playwright 1.51.0 with Chromium. The isolated NORMAL/MILITARY/ABORTED/BLOCKED *result screen fixtures* and writer outcome fixtures must never be described as completed legal browser games. Live scenario TECH_CHILD/AG04/industry browser paths are separate actual-engine input checks. Screenshots are evidence of rendering only and must be inspected at original resolution. Existing S17/S19 baseline, game rules and scenario SHA standards remain immutable.

UI-3 public projections display only the revealed agenda (E25A trial) and completed ROUND_END events, with industrial cost information derived from the existing E26I trial tuple. Selecting a card always submits the original pending engine prompt/index; rendering never settles a round or runs an independent victory decision.

### UI-3 completion-gate reconciliation (pre-final-audit, do not infer PASS)

| Gate | Current evidence scope | Decision pending |
|---|---|---|
| U3-G01 | Actual Chromium setup steps in specialized industry prefix; public descriptions available | Full final-head screenshot audit |
| U3-G02 | TECH_CHILD/AG04 actual browser choices with original S19 parity | Recheck latest final HEAD |
| U3-G03 | Real vote prompts in AG04 path, separate outcome UI presentation | Full FOR/AGAINST/TIE_VOID explicit coverage |
| U3-G04 | Actual engine industry prompt and index click | Develop/purchase/error/retry edge coverage |
| U3-G05 | Read-only round projection and four outcome *fixture* browser screens | Real full-match UI-4 boundaries, final fixtures |
| U3-G06 | Browser prompt/input/timing capture; alias option | Engine rejection semantics and human-vs-script validity review |
| U3-G07 | Fixture JSON writer outcomes plus actual operator SIGTERM ABORTED | Final-head idempotence and failure evidence |
| U3-G08 | Host/Origin/token/CSP original suite; raw log path denial | Final-head Windows ACL deferred |
| U3-G09 | Fixed-seat, 10-menu, engine parity and rejection legacy checks | Latest SHA/viewport check |
| U3-G10 | Archived CI PNG geometry and fixture image decoding | Download and inspect latest HEAD images |
| U3-G11 | Original 8 jobs retained; UI3 recording + industry/results browser cases | All **11** final HEAD jobs SUCCESS required |
| U3-G12 | G9 NOT RUN; UI-4/S20-B not started | Independent director audit and user approval pending |

**Current overall classification: PARTIAL / DIRECTOR AUDIT NOT READY**, until all mandatory evidence is established. Existing UI-2 SHA reference values must not be changed to accommodate implementation. S20-A PR #17 stays read-only, no S17/S19/DEC/profile/main edits and no UI-4 work.

### 2026-11-25 UI-3 code HEAD independent pre-submission evidence

- Tested code HEAD: `5660c30de883d29d2cc5d6d08b3a5a67d359ef0f`.
- GitHub Actions: https://github.com/wonny0801/strategy-boardGame/actions/runs/45518497987 — **11/11 SUCCESS**, including the 8 original jobs and 3 UI-3 additions, with no historical test or assertion removed.
- Original historical scenario SHA: **10/10 equal** for TECH_CHILD, AG04, OIL, APPROVE and ECON-F (snapshot + events); actual rejection unchanged before/after snapshot `3ce4fbb8fdcda2e0d638c47ca141619d7e1bb3dd92b0ec0bb1aaf39a975fa6bc`, followed by accepted legal input and feedback clearing.
- Actual Chromium industrial path: seed 19001, real prompt purchase oil 1, resource delta and original `INDUSTRY_OIL_PURCHASE` event, then genuine `INDUSTRY_DEVELOP` and one-stage progression. Source option indexes, prompt IDs and pre-click ledger invariant checked.
- Actual Chromium technology child/AG04/APPROVE/OIL tests retained full CLI parity and meaningful legal input UI; valid current technology tier threshold displayed after correcting a JS regex.
- Result screen evidence: NORMAL/MILITARY/ABORTED/BLOCKED and FOR/AGAINST/TIE_VOID screenshots are **rendered fixtures**, not entire browser games. Military victor is read only from `MILITARY_AUTO_END` and its event step; normal tie winner is deliberately not invented.
- Record evidence: four JSON writer outcomes via independent fixture with SHA and reload parsing, plus **real server SIGTERM** ABORTED JSON; HTTP private-log path denial, error classification, stale/double input rejection, optional anonymous aliases and POSIX 0700 dir / 0600 file checks. Windows ACL NOT RUN.
- Final code HEAD ZIP artifacts for basic, TECH_CHILD, AG04, APPROVE, industry and result fixtures were downloaded and decoded. All inspected PNG dimensions are 1920×1080; representative image internals verified for current live option cards, U/industry preview, fixed seating and terminal military victor. Raw operating logs are not publicly downloadable.
- Known scope limits: **U3-G03 PARTIAL** because all FOR/AGAINST/TIE_VOID UI modes are fixture-rendered although actual political prompts are clicked in legal paths. **U3-G04 PARTIAL** because actual purchase/develop and existing pass route are tested but an independently reproduced, real-browser insufficient-resource failure→retry is not proved. **U3-G05 PARTIAL** because separate terminal fixtures and actual engine final score projection are tested but no complete UI-3 browser NORMAL/MILITARY match; full games are expressly UI-4. **U3-G10 PARTIAL** for the absent actual failure/retry PNG; all obtained PNGs passed internal image decoding and viewport checks. **U3-G06/G07 limitations:** human identification is unverified, NORMAL/MILITARY file writer outcomes use fixture whereas ABORTED is generated by a live server. **U3-G08 limitation:** actual Windows ACL NOT RUN.
- **U3-G01, G02, G06, G07, G08 (loopback/POSIX only), G09, G11 and G12** are validated within explicit test-path scope. G9 **NOT RUN**, S20-B actual human 4-player testing **NOT RUN**, complete browser end-to-end reserved for UI-4. E25A/E26I TRIAL ONLY, P10I PROVISIONAL, E43C post-human-test limit design unchanged.
- Current honest assessment: **IMPLEMENTED AND CI VERIFIED IN TESTED PATHS / SCOPED P1 COVERAGE GAPS / DIRECTOR AUDIT REQUESTED, NOT A FULL UNQUALIFIED UI-3 PASS**. No merging without new independent director approval and user's explicit merge decision.
- This documentation commit must itself receive final-head CI SUCCESS; code-head evidence alone does not satisfy the full latest-HEAD condition.

---

## S20-UI-3-R1 — Director 5 six-item P1 remediation (2026-11-25)

### Scope / immutable boundaries

Reuses existing Draft PR #20 and `feature/S20-UI-3-specialized-interaction`, starting at director-audited `38691d6ff85837c5f6c859bc5e2b62ea368d682b`. Baseline main `5e90daa4b429bb23831c3c22f30a63409dacbdfd` remains unchanged. No original S17/S19 engine, official DEC, numeric trial profile, historical baseline SHA, PR #17, UI-4 or human game changes.

### P1-01 / P1-03 authoritative actor and response ledger

`prompt_actor(game,caption)` first uses an explicit N01–N04 caption prefix. If absent in industry it uses the **real `game.industry_current()`**, including `industry oil buy G{price} each` quantity prompts. On actions it uses `game.current()` for `oil count`, `resource to discard`, `discard G/O`, and action continuation. `Draft next nation` is `SETUP_COMMON`, actor/participant **null**. Unresolved agenda continuation is `COMMON_UNKNOWN` actor/participant **null**, never fabricated. Source and actor role are on HTTP choice and per-input JSON. The active decision actor is the same one highlighted in the fixed nation panel.

Operator schema changed to **`s20-ui-3-record-v2`** (v1 prior file semantics retained historically, no rewriting old records). `input_receipt` is HTTP admission, not engine success. `engine_outcome` distinguishes RECEIVED_NOT_YET_RESOLVED, INTERMEDIATE_SELECTION, ENGINE_ACCEPTED, ENGINE_REJECTED, ENGINE_RETURNED_NO_EVENT, OPERATOR_ABORTED, ENGINE_BLOCKED and ENGINE_COMPLETED. Each input retains its original index, prompt ID, actor, participant, elapsed server-choice time and actual engine event step/action when resolved. Parent action `submitted_sequence` is captured before nested technology prompts; child inputs cannot steal its result. A completed input outcome cannot be overwritten by a duplicate callback. Direct engine actions without `submit` use event-step progression at the next safe prompt checkpoint; no next prompt alone is treated as successful engine action.

Actual engine rejection from `BrowserTerminal.submit` creates a separate structured `ENGINE_REJECTED` error with exact source prompt, input sequence, actor, participant, mapped public reason, rejected event action/step and subsequent accepted legal input sequence (if any). HTTP 400/403/409 classes stay distinct. The preexisting actual ECON-GROWTH rejected-approval Chromium test has independent operator-only JSON assertions; raw JSON never uploaded to Actions artifacts.

### P1-02 cooperative abort and immutable engine boundary

`Session.abort()` only requests stop and invalidates input; it **never reads or serializes a mutating engine object**. The engine worker checks cancellation before publishing any new prompt and while waiting; it owns complete deep-copied `game.snap()/events` checkpoints after completed actions and prompt boundaries. An accepted input racing with stop may finish a legitimate already-running action, which is preserved in the last consistent checkpoint; the worker then closes as ABORTED rather than mislabeling this cooperative abort as ENGINE_BLOCKED. A legitimate already-finalized NORMAL or MILITARY engine result takes precedence over late stop. Terminal status, record file and error ownership are finalized exactly once on the engine thread. The HTTP status `stopping` means a stop was **requested**, not yet persisted. If a bounded wait cannot complete, the process cannot claim saved JSON; forced kill/power recovery stays out of scope.

New tests: first prompt stop, post-legal-action stop, synchronized accepted-choice race (test-only gate), late natural-end arbitration (synthetic), local disk-save failure and actual POSIX SIGTERM process abort. Synthetic tests are not presented as real game-end completions. ABORTED/BLOCKED file `record_completeness=PARTIAL_TERMINATION` and `checkpoint_kind` identify the actual stable coverage.

### P1-04 / P1-05 / P1-06 focused actual Chromium paths

`S20_UI3_POLITICS_SETTLEMENT_BROWSER_TEST.py` plays three independent **real legal first-round** browser paths using original choices and votes: FOR (first voter 1 extra paid vote), AGAINST (first voter 1 extra paid vote), TIE_VOID (all 0). It compares actual AGENDA_RESOLVE, public agenda result, rendered political label, the genuine subsequent ROUND_END event, 4-country G/O/B/P/VP/rate/influence deltas, maintenance, U state, I expiration, industrial pass events, and ledger immutability while switching UI tabs. This is not a six-round full browser match. Raw vote/deck/RNG and original events are not projected to participants.

`S20_UI3_INDUSTRY_BROWSER_TEST.py` uses a **legal ACTION_AFTER discard** to exhaust N02 oil in an actual first-round game (no engine injection), then confirms the authoritative missing `develop` option, visible oil shortage and lack of a clickable `develop` card. The same player performs genuine original oil purchase quantity 1, confirms actor/anonymous alias/timing and purchase event in saved private JSON, sees `develop` become legal, clicks it and reconciles G/O/I/VP/U and industry stage with engine events. Actual PNGs distinguish shortage, quantity, and development; no intentionally illegal UI button is created. All four nation setup cards, eight public goal cards, and four order cards are actually clickable using the original prompt/index; unavailable entries are disabled. Common choice fallback is kept for existing UI-2 browser input contracts. The Chromium test checks document overflow, card visibility, bounds, non-overlap, actor display and fixed nation positions at 1920×1080.

Round projection additionally includes S17 temporary-worker expiry **events before** ROUND_END. UI does not execute rules or invent game outcomes.

### Independent verification commands and status

```bash
PYTHONPATH=03_ENGINE python -u 04_TESTS/S20_UI/S20_UI3_RECORD_TEST.py
PYTHONPATH=03_ENGINE python -u 04_TESTS/S20_UI/S20_UI3_INDUSTRY_BROWSER_TEST.py
PYTHONPATH=03_ENGINE python -u 04_TESTS/S20_UI/S20_UI3_POLITICS_SETTLEMENT_BROWSER_TEST.py
PYTHONPATH=03_ENGINE python -u 04_TESTS/S20_UI/S20_UI_BROWSER_TEST.py
node --check 03_ENGINE/s20_ui/app.js
```

The CI matrix retains the preceding 11 Jobs and adds a 12th Chromium `ui3_politics` job. **Do not declare the R1 tests PASS until a same-HEAD GitHub-runner invocation completes and the actual final artifacts are inspected.** On 2026-11-25, the first R1 Actions runs returned `failure` on *all* jobs before checkout: `runner_id=0`, empty `steps`, no job logs. This is **CI runner allocation/Actions service or account blocker, not an executed code assertion failure**. Direct root cause remains unconfirmed and must not be guessed. The last completed successful run `45519070473` is for the pre-R1 audit HEAD only, **not** evidence for R1. Recheck runner provisioning/billing/service outside the code and rerun the complete 12-Job matrix without changing immutable SHA criteria. If the runner issue persists, report R1 as **IMPLEMENTATION PARTIAL / TEST EXECUTION BLOCKED**, not `S20-UI-3-R1 PASS`.

G9 = **NOT RUN**. E25A/E26I **TRIAL ONLY**, P10I **PROVISIONAL**, E43C **DEFERRED**. UI-4 full normal/military browser games, Windows ACL, actual 4-person playtest, full-game scoring and TX legit-route validation remain explicitly out of scope.

## S20-UI-3-R2 audit update

Director 6 verified R1 commit `fe291db345fddbc7421f196132ab70ffb9370b28` in [Actions run 45566730948](https://github.com/wonny0801/strategy-boardGame/actions/runs/45566730948). All 12 jobs succeeded. The audit covered 12 ZIP CRCs, 60 decoded 1920×1080 images and 10 historical state/event hashes. The [independent decision](https://github.com/wonny0801/strategy-boardGame/pull/20#issuecomment-7156103328) accepted the tested paths and required R2 before merge approval.

R2 records an internal exception as BLOCKED even if the operator also requested stop. Both facts are retained with the last completed checkpoint. Cooperative OperatorAbort still produces ABORTED. The followup_legal_input_sequence field now identifies the first subsequently resolved ENGINE_ACCEPTED input with a later sequence for the same actor and participant. It indicates resumed legal input by that seat and does not establish a retry of the same action or human identity. Earlier saved records retain their original semantics.

The new recording tests use synthetic synchronization and input interleavings. The industry browser test uses actual first-round actions and captures ui3-industry-developed.png after the next prompt renders and the actor's industry stage, gold, oil and VP agree with engine state. The existing pre-click evidence remains part of the suite. R2 local execution and final GitHub verification are recorded separately in the handoff report. Full browser matches and human G9 remain outside these results.
