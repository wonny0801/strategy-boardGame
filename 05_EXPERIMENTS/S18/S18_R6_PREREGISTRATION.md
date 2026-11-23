# S18-R6 — PRE-REGISTERED NATIONAL LEGAL MILITARY FEASIBILITY FINAL GATE

**Before new R6 policy/runner/CI implementation.** Starting PR #15 HEAD `d9119971e6ffd49f8e46a1c7ca7c6c1f28449ed5`, immutable main `baa4c00a9971140a354c9e38175904c29e341532`. Frozen S17 engine SHA256 `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1`. R1–R5 results and all baseline/trial statuses preserved; E25A/E26I S16-only approved, P10I provisional. **Never edit S17 engine, national NU, 125/competitor sum, upkeep, VP, original DEC, trial profile or historical files.**

## Pre-existing failure diagnosis
Source/event-based R5 fixed standard R4 representative non-N03:
- N01 seed18501 military M88, 10 MIL-F / 6 MIL-U-O / only 1 MIL-H-S / 5 B1 / 1 B2; late P and O pressure.
- N02 seed18501 M78, 7 MIL-F / 6 MIL-U-O / only 2 MIL-H-S / 4 B1 / 2 B2, G low in late rounds.
- N04 seed18501 M89, **16 MIL-F** / 6 MIL-U-O / 1 MIL-H-S / 3 B1 / 1 B2; opportunistic +3B consumes workers. Original engine M=B+S+C. N03 begins S5, has NU06+12S, conditional C6 and NU05+6O (worker each). Other nations no such NU. Independent optimistic R5 13 worker/690G/P−60/O20 vs N03 11/600G/P−36/O9 is NOT legal six-round path: it ignores recurring maintenance, gold/political actions, paid oil, premium slot and each own turn.

## Explicit R6 policy hypotheses
**R6-S-only military A:** prioritize one legal MIL-H-S each round (+9S for90G, low B upkeep), add five B1(+10B for55G) and one B2(+8B for45G) if available. Non-N03 target M125=15+S54+B58=127, end B73/oil upkeep9. Fund ~860 G via honest ECON-H-CASH/ECON-U-CASH, start G, natural income and actually earned U; preserve P>30 using POL-U or eligible nation's NU03, reinforce A/B where net worker opportunity positive. Use legal oil via MIL-U-O, reinforcement A direct O, or action-before G-to-O purchase; never assign oil or G directly. This is a *target portfolio*, NOT a scripted illegal slot reservation or guaranteed achievement.
**R6-B-heavy military B:** seek e.g. B1 six(+60), B2 two(+16), MIL-H-S four(+36): baseline M127, paid G 6*55+2*45+4*90=780, B91 requires O14, P−48; use only legal actions, P and oil forecasts. Compare S efficiency vs B/political/upkeep cost.
**R4 control:** exact frozen S18R4Agent. Compare same nation-seat mapping + same seed vs above policies; other 3 R2-v0.3 policies held unchanged for standard. Optional missed stage milestones and legality problems explicitly retained. If no M125, verdict is NOT OBSERVED, never impossible.

## Fixed seeds and stopping, no cherry-picking
Primary **18601,18602,18603,18604**, rotations0,1,2,3 (N03 positive control included); `r4,s_route,b_route` as military policies, frozen R2-v0.3 economy/politics/research opponents: **4×4×3=48 full real four-nation attempts**, four distinct independent RNG seed clusters.
Original D3 legal active opponent contest **18605,18606**, rotations0,1,2,3, military `s_route,b_route`: **2×4×2=16 attempts**, two new independent seed clusters; original D3 competitor policies unchanged. Total budget **64 planned real four-country matches / 6 independent seed clusters**. Match pairs/seat rotations correlated, not independent outcomes. Pilot 3 games on seed18601 rotation0 are subset of main. Same-input original SHA replay4 excludes sample. No replacement success seed search or forced opponent inaction. All game rule decisions via original `S17Game` methods.

## Distinguish technical legal possibility vs competition
- **LEGAL FEASIBILITY PASS** for nation only on actual last original event `MILITARY_AUTO_END` after legal own completed action/purchase, holding MIL-VICTORY, M>=125, M>sum of other 3 M, O>=oil_cost(B); U created=paid+destroyed+outstanding. Preserve ordered original events SHA, pre/post states, legal worker, oil, support rate, turn/slot and no post-military final.
- **M125_ONLY** when reached in live original game but lacks oil/slot/own-turn or sum, not feasibility of instant victory.
- **NOT OBSERVED** no actual end in valid attempts.
- **BLOCKED** on original illegal game or invariant failure; preserve raw and fail CI, no pretending a win.
- **INCOMPLETE** any inability to infer global legal search/exhaustiveness from 6 distinct seeds.
Report N03 positive control separately, national NU and draft order distinct. Do not mix any win-frequency from R1–R5, policy versions or D3 vs standard cohorts. No structural impossibility inference from policy failure.

## Causal VP/U independent validation
Independently replay exact 7 actual R5 normal_vp military-assignee NORMAL wins with frozen R5 runner and verify fixed original raw SHA (computed from GitHub R5 artifact 14790748054), start initial VP, every event VP delta (not just final aggregate), industry stage VP and G/O/I, legal national NU, POL_FINAL/NF/NO/TX final breakdown and political penalties. Enumerate U payments by recipient from DEC109 original settlement, reconcile U created+paid+destroyed, distinguish gold U received from VP; U-funded VP only a hypothesized indirect route unless legal purchased resource/industry event chain actually proved. R5 certified winners: N01 seed18502rot2 SHA c88b1d64d18bef398d494944ec72b21a998245381df7465b572a9523779527fe, N01 seed18503rot2 eedfa7a9fb2537c1456f927d1227eb5d850602f003781fd52669fb4225b9e9ba; N02 seed18501rot1 8953e04e6627867e3d87eb5e4e8f15fb14a19a61520dba3a2102b5ed906ea561, N02 seed18502rot1 8f772da65768d916e04f3a522386eb99079122f7ea41493d4e537cf030a1628d, N02 seed18503rot1 7d6726cf5c3ee1cdab5d9c3a3ad8614756361b4c5c928a7815ecac11286190f3, N02 seed18504rot1 282f0e35a589fa187be7331c5ac324944f414d3c1da0a1412078a3ba7f2b5e59; N04 seed18504rot3 971ea17e8eeb5c228c6aa82917e54d2168d32a9074973aac347fb6a26aa9ffaf. All use version normal_vp, mode standard.

## CI gates
Frozen SHA, unchanged 95+ historical S13/S13B via verified regression, S17-R2 independent atomic/mutation tests, R3 actual winner original SHA oracle, 7 independent R5 VP event recomputations, original event continuity/legality, DEC109 U, industry G/O/I/VP, AG04/TX, each military ending NO post-result events, original deterministic SHA4/4, distinct nation+policy+seed summaries and artifact original gz + decisions + per-round B/S/P/G/O/rate/worker, rival slot and market actions, bottleneck first event.
**Stop after above budget** even if zero nonN03 wins, classify honestly and recommend one of: accept asymmetric specializations / narrow per-nation further proof / submit separately approved balance proposal ONLY on sound evidence. **PR #15 DRAFT/UNMERGED**. No rule values or AI history edited.
