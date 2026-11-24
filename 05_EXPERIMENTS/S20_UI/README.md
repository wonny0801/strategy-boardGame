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
