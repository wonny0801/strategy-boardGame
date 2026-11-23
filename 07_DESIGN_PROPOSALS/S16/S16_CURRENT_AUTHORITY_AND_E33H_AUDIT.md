# S16 current authority / director interim audit remediation — E33H (2026-11-23)
Status: **DOCUMENT-ONLY; DRAFT; NOT RUN; NOT IMPLEMENTED; NOT MERGED.** This document is a current-authority overlay, not a deletion or rewrite of historical question records. Parent handoff E32G and earlier sections retain historical context. Sources: P1–P12D, E1–E32G, E7Q A, E25A A, E26I A, E27X A, E28T B, E29W A, E30R A, E31C A, S9 technology catalog, S10 objectives/ultimates, S13B reference, DEC109. This overlay does **not** claim full verbatim DEC-001–165 audit.

## 1. Authority key / supersession
| Authority | Present meaning | Scope |
|---|---|---|
| USER-SELECTED S16 DESIGN | P1–P12D, E1–E24R, E27X–E32G current choices | Draft-only design, not official DEC or implementation |
| S16-ONLY TRIAL APPROVED | E25A AG-01..06 FOR effects; E26I CAND-IND-02 G/O/I/VP | S16-only numerical trial approval; actual experiment NOT authorized |
| PROVISIONAL | P10I two political middle spaces +1 I each | No numerical trial promotion |
| UNAPPROVED CANDIDATE | Unselected normal-ending content adjustments, prospective TX tie rule, other unapproved cards/effects | No production use |
| SUPERSEDED HISTORICAL | Old solo chairman policy; early W-based industry drafts; 100G influence-price proposals; CAND-IND-01 VP [4,8,15,32,90]; earlier statements CAND-IND-02 unapproved | Preserve history, do not apply to S16 current calculation |
| NEEDS USER DECISION | E33H-TX temporal tie/claim; normal-ending retained/replaced rewards; industry inter-atomic intervention if canonical rules insufficient | Do not silently decide |
| NEEDS CANONICAL CROSSCHECK | Full DEC-001..165 wording; complete political/economic achievements and phase boundaries; S13B transaction interfaces | No complete canonical certification |
| NOT RUN | S16 AI, engine, 4-country games, independent oracle and feasibility demonstration | No PASS claims |

## 2. Critical E7Q A correction (P0)
Incorrect in the prior integration/handoff: “economic productivity Q is an industry eligibility hard condition”; the old OPEN-03 also implied Q eligibility. **Current E7Q A:** Q has **no minimum eligibility threshold and no discount/VP modifier** in industry development. Validity derives from prior industry level, one-success-per-round rule and adequate base G/O/I (including permitted 50G substitution for missing I); Q may affect funding indirectly only through existing economic production. Q=0 and Q=high with identical other state have identical industry eligibility, payment and VP. The two conflicting current prose occurrences in E27X integrated specification and E32G handoff are corrected in place; superseded early design alternatives in NATIONAL_INDUSTRY_DESIGN.md are historical, not revived.

## 3. AG-04 and S13B/S9 technology semantics (P0)
**Catalog crosscheck:** stages 1..4 at cumulative Rsch 40/90/155/235; T1-04 +10 Rsch, T4-04 +65 Rsch, T2-04 +1 one-use current-round worker, and uniquely owned TX-01 at Rsch>=320. S9 source explicitly says TX-01 ownership is recorded **when the first eligible country reaches threshold** if unowned, with no immediate VP; only owner receives floor(0.20×final Rsch) once at normal 6R final settlement (S9-only multiplier; S8 historical 0.10 preserved). At military immediate ending TX final VP=0.

**Already decided:** AG-04 FOR simultaneously adds +2 cumulative research to all four countries (E25A). Tech choices then follow the published current action order, one whole country batch before next (E28T B); within each batch choose the lowest newly eligible stage, claim one available shared card, **complete its immediate effects**, then re-evaluate eligibility (E30R A/E31C A), including newly unlocked stages in this same batch; each country at most one card per stage. No cross-country round-robin and no postponing card effect. T2-04 grants an actual worker event at agenda, but no action placement after action phase, expires end-of-round with carried=0 (E29W A). Already owned/claimed cards never refresh.

**Distinct unresolved event families**:
- (SIMULTANEOUS-TX) Two or more countries have 318/319 Rsch and AG-04 +2 makes each reach 320 **at the common grant**, before any country batch begins. Literal “first threshold achiever” is not unique. This cannot be resolved simply by general-stage card priority unless explicitly applied to TX.
- (CHAIN-TX) During the first country's batch, a legal T1-04 or T4-04 immediate effect lifts that country to >=320. Its grant is sequential and its atomic timing differs from the prior simultaneous global grant. If TX unowned, the S9 “claim on threshold achievement” supports immediate claim at that effect's completed boundary, **subject to deciding precedence in a preceding simultaneous event**.
- (ALREADY-OWNED) When TX has been claimed on an earlier round or earlier completed event, later eligible countries receive no TX claim or owner reassignment. Research itself remains accumulated.
- (CROSSING) A country moves from 234→236 via AG-04, chooses an available stage-4 T4-04 and goes 301; **not yet TX**. If it started at 253 and stage4 was not previously claimed, T4-04 takes it to 320; eligibility becomes a distinct post-effect crossing. These are static examples, not simulated observations.

**Question E33H-TX: not selected.** A (recommended): at AG-04 grant end, if multiple first reach TX simultaneously and TX unowned, award by already selected current round action order; also handle a *sole* threshold achiever immediately. Otherwise process sequential technology effects and award TX immediately at the first completed threshold crossing, before the next tech selection. This reuses E28T ordering and preserves S9 claim-on-crossing. B: defer all newly caused TX ownership decisions until the end of each country batch; for initial AG-04 multi-grant use action order; breaks S9 instant threshold claim semantics and could let another event overtake a legal claimant. C: defer TX allocation until all country batches complete, then use action-order tie-break; simpler unified list but extends deferment and deviates from S9 first-eligibility timing. None is currently authorized. No AG-04 +2, stage, card, TX multiplier, or batch behavior changes are proposed.

**Trace schema for future implementation** (documentation proposal): `AG04_RESEARCH_GRANT(all,+2,simultaneous)`; `TX_ELIGIBILITY_AT_GRANT`; `TX_CLAIM_PENDING(reason=SIMULTANEOUS_TIE)` if applicable; `BATCH_BEGIN(actor,order)`; `TECH_CLAIM(tier,card,owner)`; `TECH_IMMEDIATE_EFFECT_BEGIN/END`; `RESEARCH_RECHECK`; `NEW_TIER_UNLOCK`; `BATCH_END`; `WORKER_GRANTED` and `WORKER_EXPIRED`; `TX_CLAIM` only after user-approved rule. Until then disputed simultaneous claim remains BLOCKED, no assumed TX owner.

## 4. Agenda, influence and economic ledger (E11A etc.)
Phase order: regular production → action/order/worker placements → agenda (P snapshot BEFORE natural decrease) → industry (round action-number order) → DEC109 normal settlement; military immediate ending in an authorized own action stops later phases and voids unpaid U. Base influence = floor(P_snapshot/30) per country; P10I two middle-space grants +1I each are provisional. Vote I spent is irrevocable; unspent pool can be used in industry; remaining I expires at round end. G50 buys **one additional vote** or substitutes **one missing industry I**, shared rate with E11A; prior G100 is superseded. An additional vote does not create a spendable industry I; voting and development may not double-spend. On industrial success, debit remaining I first, then G50×shortfall plus base G and base O; failed/passed development mutation is exactly zero. Previously complete purchase atoms stay complete and nonrefundable. G→O actual purchase alone mints U; AG-02 O grant, O industry consumption, G industry base/substitution, G vote expenditure do not mint U. Normal DEC109: upkeep O → effective M → owned exchange U recipient or (if unowned) sole effective-M leader; tie carries U, remaining U expires after R6; military immediate ending suppresses agenda/industry/normal settlement and destroys unpaid U. Existing approved atomic boundaries only; any new intervention between agenda-country batches or inside industrial payment needs canonical check/user decision, not inferred permission.

Temporary deck E21C: six representatives, **one automatically drawn whether chair single or tied**, all six AGAINST=NO_EFFECT; results FOR / AGAINST / TIE_VOID distinguish, vote payment refunds=0, AG-06 R6 FOR logs NO_R7 / realized=0 / refund=0 (not AGAINST). Keep original discard, reshuffle, private information, P7T/P7B duration. Restore former solo-chair three-draw choose-one only if verification completed AND card count>=21; 20 alone insufficient. No new cards approved.

## 5. Industry static affordability / reachability (NOT RUN)
| Stage | base G | O | I | VP | cumulative G | cumulative O | cumulative VP |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 35 | 1 | 1 | 4 | 35 | 1 | 4 |
| 2 | 65 | 1 | 1 | 8 | 100 | 2 | 12 |
| 3 | 110 | 2 | 1 | 21 | 210 | 4 | 33 |
| 4 | 190 | 3 | 1 | 46 | 400 | 7 | 79 |
| 5 | 350 | 4 | 1 | 70 | 750 | 11 | 149 |
Successful five-stage path requires successful development in **five distinct rounds**; cannot recover two stages in one later round. Upper bound on saved I substitution=5×50=250G when no available I, so G devoted to industry can range from base 750 to **1000G**, before external O purchases, voting or other actions. If an AG-01 FOR discount applies in a successful stage round, only stage base G is reduced by 20 (minimum zero); number and location of actual AG-01 occurrences are not assumed. For full five stages with no other adjustment, `G_industry = 750 + 50*Σ(I_missing at each stage) - Σ(eligible AG01 per-stage discount)`. This is a cost identity, **not a prediction** that AG-01 or enough income occurs. Actual combined gold condition: opening G + legal regular production (subject to support penalties and valid AG-06) + legal economic actions + valid tech/grants + received U - all other expenditures ≥ industry base/substitution G + actual oil purchase prices, at each payment event, not just at game end. O availability must cover industry O11 **plus** military upkeep and other O expenses across time; AG-02 grants O directly without new U. Vote I spent cannot reduce later G substitution. Q is **not** a gate; production and support determine feasible liquidity. Stage 5 alone consumes 350G/4O/1I for +70VP, but 5-stage +149VP presupposes stages 1..4 (400G/7O/4I). No empirical legal reachability or balance PASS.

## 6. Current-versus-existing content crosscheck (P1)
| Existing feature | Known authority / collision | Current action |
|---|---|---|
| POL-M-FIX, POL-M-SCALE repeat direct VP | S16 P1 replaces these political normal action roles with I; existing S8/S13B behavior remains historical | Replacement in S16 proposed; canonical mapping still verify |
| Political special achievement | Earlier rulebook/S8 political achievement may remain and provide VP even if normal VP spaces removed | **KEEP pending canonical crosscheck**; no automatic repeal |
| Final support ranking VP | Existing normal-6R award; direct political normal-space deletion does not delete final ranking | KEEP until explicit decision; check 6R tie and effect |
| Nation fixed goal and chosen objective | S10: +20 fixed; +10 easy / +25 hard once on normal 6R if achieved; no final award at military ending | KEEP separate; check overlap with industry and new stage rewards |
| NU-04 political ultimate | S10 P>=65, one normal action worker, +12 VP immediately, no P reduction | KEEP pending explicit content decision; not silently turn into I |
| Other NU cards | S10 trial one-use worker-cost zero-resource card effects; S16 political action changes may affect timing | KEEP pending itemwise audit |
| Economic growth achievement | DEC159 candidate trial Q>=100/G100/O3/+24 VP (per older S16 document), requirements potentially alongside industry | **NEEDS CANONICAL CROSSCHECK**; do not delete/stack without verifying distinct atomic triggers |
| Industry stages | E26I S16-only +4/+8/+21/+46/+70=149VP | New success award once per stage, separate from any achievements; count overlapping costs/awards in static ledger |
| TX-01 | S9 normal-ending floor(0.20×final Rsch) only for unique owner; military ending no TX final VP | KEEP; resolve E33H-TX claim tie |
| Military immediate win | Own legal completed-action boundary; terminate without normal 6R score awards | KEEP; avoid phantom industry/agenda/DEC109 |
| Unused G/O/Q direct end VP | Deleted earlier structure in rulebook | DO NOT restore via industry label |

Potential overlap: a political leader's higher snapshot P gives more base I and potentially saves 50G per unspent I used in industry, while simultaneously granting chair/deck/agenda influence. This is opportunity-cost competition, **not** authorization to duplicate I. Industry +149VP and economic achievement +24VP may coexist if independently legal, but whether both awards legitimately trigger is not yet canonical-verified. No replacement/retirement of any historical achievement, fixed/optional goal or NU is decided here.

## 7. H1–H11 audit at E33H
| Gate | Documentation state | Reason/next evidence |
|---|---|---|
| H1 | PARTIAL / NEEDS CANONICAL CROSSCHECK | Overlay separates current/trial/provisional/history; exhaustive full DEC not completed |
| H2 | NEEDS USER DECISION | S9 technology catalog checked; TX simultaneous threshold tie remains |
| H3 | PASS-DOCUMENT / NOT RUN | E29W worker grant and end expiry trace defined; no engine evidence |
| H4 | PASS-DOCUMENT / NOT RUN | Shared 50G, I ledger; +1/+1 is provisional |
| H5 | PASS-DOCUMENT / NOT RUN | Six-card deck, resolution distinctions, ≥21 AND gate preserved |
| H6 | PASS-DOCUMENT / NOT RUN | AG01/03/05/06 durations and event timing mapped; no executable result |
| H7 | PASS-STATIC / NOT RUN | E7Q corrected; 750G+O+I funding check; E20P empirical gate pending |
| H8 | PASS-DOCUMENT / NEEDS CANONICAL CROSSCHECK / NOT RUN | U and DEC109 outlined; detailed legacy original agreement audit needed |
| H9 | NEEDS USER DECISION + CANONICAL CROSSCHECK | Political achievements, goals, NU, growth achievement interactions |
| H10 | NOT RUN | No four-strategy simulations/balance claims |
| H11 | NEEDS CANONICAL CROSSCHECK | Full verbatim DEC-001..165 not done |

**Final independent audit submission readiness: NOT READY.** Priority: (1) explicit E33H-TX user choice; (2) existing political achievement/final VP/objective/ultimate preservation vs replacement decisions, after canonical audit; (3) if actual new atom intervention cannot be derived from prior rules, ask separately; (4) director independent final audit; (5) approved main merge; (6) separately instructed experimental session. E19G/E20P PASS-FEASIBILITY continues to require one **observed legal** four-country six-round normal game reaching stage 5 across five separate rounds with independently matching G/O/I/actions/VP/U/end-state ledger. None run here.


---
## S16-Q-E33H-TX A — latest user-selected S16 design (2026-11-23)
**User explicitly selected A, additional opinion: none. This section supersedes the earlier `NEXT S16-Q-E33H-TX — UNSELECTED` prompt, which remains as historical question text only. This is a USER-SELECTED S16 DESIGN, not an official DEC, S9 modification, engine instruction, or simulation authorization.**

### Deterministic ownership resolution / exact atomic boundary
1. On AG-04 FOR, snapshot current round **action order** (E28T B), prior cumulative research for all four countries, and the unique TX-01 owner (if any). Apply the S16-only approved **research +2 to all countries simultaneously in one grant event**; research is nonconsumable.
2. At the **completed common grant boundary, before opening any country's general-card batch**, check TX-01 eligibility (research >=320) and prior ownership. If TX is already owned, **never transfer or reaward it**. If unowned and exactly one eligible country exists, that country claims immediately. If unowned and multiple countries qualify together, the country earliest in the saved round action order claims immediately. This also covers countries that already had >=320 and were unowned due to a prior unresolved state: treat as a canonical-state anomaly needing audit; do not invent a retroactive claim or silently assert a legitimate prior missed award. The normative ordinary case presumes S9 first-eligible ownership was honored at earlier legal thresholds.
3. Once TX ownership is resolved or is already occupied, process the regular technology choices by **country-complete batches in saved action order** (E28T B). Within the active country's batch choose its **lowest unclaimed eligible tier**, claim exactly one still-available shared technology card, atomically resolve that card's immediate effect in full (E30R A), recheck research and newly opened tiers, and include them in **the same active country batch** before moving to the next (E31C A). Preserve personal one-card-per-tier, exclusive shared-card claims, no repeated claims, and minimum-choice assurance.
4. Whenever T1-04 (+10 research), T4-04 (+65 research), or any already-approved **legitimate** sequential atomic effect newly crosses TX>=320, check immediately **at that effect's completion boundary and before the next ordinary technology selection**. If TX unowned, grant it to that eligible first country then. There is no 'wait until batch end', 'wait until all batches end', retroactive override, or second TX copy. A same-grant multiple qualifier was already resolved at point 2, so a later batch cannot defeat its owner.
5. TX-01 ownership yields **no immediate VP**. Its owner alone receives S9-only trial final `floor(0.20 × cumulative_research_at_normal_6R_end)` once in normal 6R final VP accounting. Earlier S8 0.10 remains historical; military immediate termination suppresses normal final TX VP. This user's TX rule does not change the numeric thresholds 40/90/155/235/320, T1-04/T4-04/T2-04 benefits, permanent/one-use terms or any prior test.
6. If T2-04 is claimed during AG-04 agenda, actually grant one worker and record it, but after the action phase **do not place or use it**; expire at that round end without carry, consistent with E29W A. No reopening action phase or new immediate victory check.
7. Agenda disclosure before voting shall disclose +2 simultaneous effect, round action-order priority including **TX simultaneous tie handling**, country batches, existing lower-tier first / immediate-effect chain handling. No previously hidden deck cards are prematurely exposed; P9D confidentiality maintained.

### Independent documentary oracle contract — NOT RUN
`AG04_FOR` → `RESEARCH_GRANT_ALL_SIMULTANEOUS(+2)` → `TX_ELIGIBILITY_SNAPSHOT` → `TX_OWNER_CHECK` → `TX_CLAIM_IF_AVAILABLE(action_order_first_eligible)` → `COUNTRY_BATCH_START` → `TECH_TIER_CLAIM` → `TECH_IMMEDIATE_EFFECT_COMPLETE` → `RESEARCH_RECHECK` → `TX_CLAIM_IF_NEWLY_CROSSED_AND_UNOWNED` → `NEW_TIER_RECHECK` → `COUNTRY_BATCH_END`.
These names are proposed future ledger labels, not engine event APIs. Required static counterexamples: two 318→320 simultaneously; 318→320 alongside 319→321; singleton 318→320; TX already claimed; an active player's T4-04 increases 255→320; earlier simultaneous winner versus later T4-04; +2 opens lower tiers then T1-04/+10 or T4-04/+65 unlocks another tier; T2-04 grant + end expiry; same-tier shared choice conflicts. None are claimed as executed outcomes. Nonordinary ownerless state already >=320 requires canonical/oracle reconciliation, not an additional user-approved exception.

### Next unresolved question / decision boundary
**NEXT S16-Q-E34P (UNSELECTED):** S8 political special achievement `POL-SPECIAL` (4R+, P>=80, pay G90, instant +24VP, once-only closure) after S16 replacement of political normal direct VP spaces. Decide A retain unchanged as an independent high-threshold achievement (recommended for historical compatibility, but double-VP concentration risk); B keep achievement identity and once-only closure, replace its VP reward with political/agenda-related mechanism **only after separate numeric/effect approval** (major design gap); C disable special achievement **only in S16 proposal**, while preserving S8–S15 historical content, pending explicit conflict review (removes existing political VP route and can distort field competition). Each alternative leaves political final support ranking VP, goals NF/NO, NU-03/04, economic achievement and industry VP untouched until their **own** audit/approval. No numeric invention or actual implementation is permitted. User additional opinion takes precedence.

**Authority/gates unchanged:** P1–P12D, E1–E32G and E33H-TX A; E25A six FOR numerics and E26I industry G/O/I/VP are S16-only trial-approved, P10I +1/+1 provisional; CAND-IND-01 unapproved; shared G50; E7Q no Q gate/no discount; E13T purchases/U and DEC109; E19G/E20P future PASS-FEASIBILITY. Full verbatim DEC crosscheck not complete. No official DEC/main/S13B engine/S8–S15 profile edits, no AI, no simulation, no 4-country actual test, no merge. S16 remains NOT RUN and Draft.

---
## S16-Q-E34P A — 정치 특수 업적 원형 유지 (2026-11-23, USER-SELECTED S16 DESIGN)
**사용자 선택: A안 / 추가 의견 없음.** 이전 `NEXT S16-Q-E34P (UNSELECTED)` 문구는 역사 질문으로만 보존하며, 현재는 **E34P A를 선택 완료**한 상태다. 이 결정은 공식 DEC 개정이나 S8 시험 프로필 수정이 아닌 **S16 설계 선택**이다.

### 정본 출처와 유지 규칙
- S8 `02_TRIAL_PROFILES/S8/TRIAL_NUMERIC_BASELINE_V0_1.md`의 정치 특수 업적 `POL-SPECIAL`: **4라운드부터 개방, 현재 지지율 P≥80%, 골드 90G 지불, 성공 즉시 +24VP, 사용자 수동 승인, 성공 후 1회 영구 폐쇄**. 현행 S16에서도 동일하게 유지한다. 업적에 일꾼 추가 지불, 새로운 영향력 I 요구, 보상 변경, 재사용, 추가 정책 발효 조건을 만들지 않는다.
- S16 `POL-M-FIX`, `POL-M-SCALE` 두 일반칸의 직접 VP→영향력 +1/+1 **잠정 설계**(P10I)는 특수 업적을 삭제하거나 변경하지 않는다. 일반칸 I+1/+1은 여전히 PROVISIONAL이며 E34P A로 정식 승인된 숫자가 되지 않는다.
- 기존 허용된 별도 특수 업적 승인 원자 완료 사이 규칙만 적용한다. **단독 업적 판정·90G 차감·24VP 수령·사용 완료/영구 폐쇄는 단 한 번의 성공 사건으로 기록**하고, 선행 완료된 합법 원유 구매 등 다른 원자를 소급 취소하지 않는다. 업적 자체에 새로운 안건/산업 단계 중 끼어들기 권한을 신설하지 않는다. 정확한 기존 승인 허용 시점은 공식 DEC075/082 및 S13B 정본 대조가 필요하다.
- 지지율 조건은 **승인 사건 당시 유효 P**로 판정한다. 안건 단계 AG-03 지지율 지급을 근거로 이미 끝난 행동 단계 업적 승인을 소급하지 않는다. 정치 자연 감소 후의 지지율도 이전에 성공한 업적 VP를 환수하지 않는다. 정치 패널티가 일반 골드 보상에 적용되어도 이미 수령한 POL-SPECIAL 24VP가 자동 재차감된다고 해석하지 않는다(기존 별도의 라운드 정치 VP 감점은 원형 적용).
- 군사 즉시 종료 **이전에 이미 성공 지급한 +24VP는 역사적 즉시 VP 사건으로 유지**한다. 단, 군사 즉시 승리 후 신규 업적 승인·안건·산업·정상 종료 VP 지급은 없다. 정상 6R 최종 결산 시 POL-SPECIAL을 다시 지급하지 않는다.

### 정상 종료 VP·다른 콘텐츠와의 정적 충돌 점검 (수치 실험 아님)
| 경로 | 정본 출처 | E34P A 관계/충돌 |
|---|---|---|
| 정치 일반칸 POL-M-FIX / POL-M-SCALE | S8 기존 +9VP, floor(P/10)VP; S16 P10I 잠정 +1/+1I | 일반칸 보상만 별도 설계로 변경. 특수 +24VP와 혼합/중복 일반칸 지급 금지 |
| POL-SPECIAL | S8 P≥80/90G/+24VP/1회 | 즉시 지급 1회, 재사용 금지, 최종 중복지급 금지 |
| 최종 정치 지지율 순위 | S8 정상 6R 20/12/6/0VP; 동률 그룹 내 가장 낮은 순위 VP | **이번 결정에서 변경하지 않음**. 특수 +24와 별개 점수 사건, 동일 높은 P가 양쪽 보상에 기여할 수 있으므로 정적 편향 위험 |
| NF-02 | S10 N-02, 최종 P≥70, +20VP | 정상6R에서만 별개 조건·한 번; POL-SPECIAL P≥80 동시 달성 가능하나 중복 부정 지급 아님 |
| NO-02 / NO-06 | S10 쉬움 P≥45 +10VP / N-02 전용 어려움 P≥80 +25VP; 선택한 목표 하나만 | 목표 선택·선점 원형 유지. 특수와 조건 중첩 가능하나 **자동 목표 추가 부여 금지** |
| NU-03 / NU-04 | S10 N-02 P+25%p / P≥65 조건 즉시 +12VP(각 1회, 자기 정상 일꾼 배치) | NU-03로 P80에 도달 가능; NU-04 즉시 VP와 특수 VP는 구별. 둘 다 보상/조건 변경하지 않음 |
| 정치 안건/영향력/산업 | S16 P1..P12D/E1..E32G; E25A/E26I | P≥80이면 기본 I=floor(P/30)=2; 안건의 의장·투표·산업 I 절약과 +24VP 동시 가능. I 소모는 POL-SPECIAL의 90G를 대체하지 못함; 지출은 각각 독립 회계 |
| 경제 성장·기술 TX·군사 | 기존 시험 경계/S9 및 E33H-TX A | 경제 업적·TX 정상 최종 VP 독립, 군사 종료 시 정상 최종정산 생략. 어떠한 다른 업적도 재정의하지 않음 |

**정적 계산:** 정치 특수 업적 +24VP와 정상 최종 정치 순위 1위 +20VP의 **조건부 합계는 44VP**다(서로 다른 시점의 독립 정상 진행 보상이며 동시 달성·1위를 가정한 산술적 상한 예시일 뿐 관측값이 아님). N-02가 NF-02(+20VP) 및 허용된 어려운 NO-06(+25VP) 조건을 정상6R에 달성하고 NU-04(+12VP)까지 적법하게 사용했다면, 이 다섯 **서로 독립적인 점수 항목의 단순 합은 101VP**(24+20+20+25+12). 이는 게임 총 VP·시작 VP·라운드 VP·국가산업·그 외 점수를 포함하지 않으며, 사용 중 골드90·일꾼 행동비용·P 유지·기타 기회비용을 고려한 합법 완주 경로 또는 승리/밸런스 결과를 증명하지 않는다. NO-02와 NO-06은 둘 다 중복 선택해서 더할 수 없으며 선택형 목표 1개만 계산한다. 산업5단계 149VP와의 동시 지급 가능성도 실제 재원·시점 조건 미검증이므로 관측이라고 주장하지 않는다.
**사례별 위험:** AG-03 P+10은 미래 미실행 지지율 사건만 영향; P80 업적 선행 승인에 소급효과 없음. AG-06 미래 정기골드는 허용된 라운드에서만 사용; R6 FOR는 NO_R7. AG-01 산업 골드−20은 POL-SPECIAL 90G 할인에 적용하지 않는다. 투표용/산업 대체용 공유50G는 업적 비용과 별도이며, 이미 소비한 I 재활용 금지. 군사 조기 종료는 최종 순위/NF/NO/TX를 미지급으로 남긴다.

### 독립 감사/실행 경계
**PASS-DOCUMENT (S16 정치 특수 업적 보존 결정의 기록·정적 충돌표만)**; 기존 DEC 원문 전건 감사 `NEEDS CANONICAL CROSSCHECK`; 실제 S16 엔진·AI·4국6R·오라클·밸런스 실험 **NOT RUN**. E33H-TX A, S9 원형, 기존 P1–P12D·E1–E32G, E7Q Q조건/할인 없음, E25A 대표 6장 FOR와 E26I 5단계 G/O/I/VP S16 한정 시험 승인, CAND-IND-01 역사 미승인, P10I 잠정 +1/+1, 공유50G, U/DEC109 및 E20P PASS-FEASIBILITY 미래 게이트 유지. 공식 DEC·main·S13B 엔진·S8~S15 시험 프로필 수정, PR 병합, 시뮬레이션 금지.

### NEXT S16-Q-E35F — 최종 정치 지지율 순위 VP 처리 (미선택)
- **A (추천, 기존 정본 최대 보존):** S8 정상6R 최종 정치 순위 **20/12/6/0VP** 및 동률 그룹 최하위 순위 점수를 S16에서도 그대로 유지한다. 장점 정본·국가 목표·업적 수치 불변; 단점 의장/영향력 우위·특수24VP와 최종20VP 편중 가능.
- **B:** 정치 최종 순위 보상은 유지하되 S16 전용 **재조정 후보**를 나중에 별도 수치 승인한다. 장점 정치와 다른 전문화 경쟁 조정 여지; 단점 아직 새 수치가 없어 현시점 구현값이 결정되지 않고 시험 프로필 단절 위험.
- **C:** S16 설계에서 **최종 지지율 순위 VP만 제거**, 정치 특수 업적 +24VP와 기존 목표/궁극기 등은 유지한다. 장점 지지율 의장·표·산업 I와 최종 순위 VP 이중편중 축소; 단점 기존 정상 종료 정치 전문화 보상 20/12/6/0VP를 제거하므로 총점 구조와 타 전략 균형 별도 감사 필요.
어느 안도 E34P A 정치 특수 업적, S8 원본, NF/NO, NU-03/04, 산업/기술 수치를 자동 변경하지 않는다. 사용자 추가 의견을 선택지보다 최우선 적용하며 이번에는 **미선택**.

---
## S16-Q-E35F — 사용자 A 선택 / 추가 의견 없음 (2026-11-23)
**CURRENT USER-SELECTED S16 DESIGN**. 기존 `NEXT S16-Q-E35F (미선택)` 절은 선택 전 역사 제안으로만 남기며, 현행 결론은 **A: S8 정상 6R 최종 지지율 순위 VP 20/12/6/0과 공동순위 그룹 내 최하위 순위 VP를 변경 없이 유지**한다. 공식 DEC 또는 S8 수치를 새로 승인/수정한 것이 아니다. S8 시험 카탈로그의 보상과 기존 S10 최종 정산 조건을 S16 설계에서 보존한다.

### 시점·원자·동률
- 정상 6R에서 기존 DEC109 순서 `원유 유지비 → 유효 M 재평가 → U 지급/이월·잔여 소멸 → 일꾼 정리 → 지지율 자연 −10%p 및 단계·감점 → 최종 지지율 순위·국가 고정/선택 목표·TX 등 종결 보상`을 보존한다. 지지율 순위는 **6R 정산에서 자연 감소 및 해당 정산 처리 후 최종 P**를 기준으로 판정한다. S16 안건 시작 전 의장/기본 영향력용 P11S 스냅샷은 별개이며, AG-03 FOR로 안건 단계에 P+10%p(상한100)가 발생했다면 이후 미실행 정산에만 반영한다. 이미 끝난 안건 투표/산업 영향력 지출은 소급 갱신하지 않는다.
- 최종 P 내림차순: 단독 1위/2위/3위/4위 각각 **20/12/6/0VP**. 동률 그룹이 순위 k..k+n−1을 차지하면 **그룹 전원에게 k+n−1위 점수**를 한 번 지급한다. 예: 공동 1위 둘은 각 12VP; 공동 2위 둘은 각 6VP; 4국 전체 동률은 모두 0VP. 이 점수는 정상6R 최종 정산 사건에서 한 번만 발생하며 라운드별 반복 지급·군사 조기 종료에서 지급 금지.
- 군사 즉시 승리의 적법한 자기 행동 완료 경계에서 종료되면 **안건/산업/DEC109 정상 정산, 최종 정치 순위 VP, NF/NO 목표 VP, TX 최종 VP는 전부 NOT EXECUTED**이고 미정산 U는 기존 규칙대로 소멸한다. 종료 전 합법 지급된 POL-SPECIAL +24, NU-04 +12, 이미 성공한 산업단계 즉시 VP는 소급 취소하지 않는다.

### 점수 독립성·정적 중복 감사 (NOT RUN)
| 보상 | 정본/상태 | 지급 분리 불변식 |
|---|---|---|
| POL-M-FIX/POL-M-SCALE | S16 P10I 직접 VP 일반칸을 각 I+1로 바꾸는 **PROVISIONAL** | S16 일반칸에 종전 S8 반복 VP와 I 지급 동시 부여 금지; +1/+1 수치 최종 승인 아님 |
| POL-SPECIAL | E34P A, S8 4R+, P≥80, 90G, 즉시24VP, 수동승인/영구폐쇄 | 성공 승인 이벤트 1회만 +24, 6R 최종정산 재지급0 |
| 정치 최종 순위 | E35F A / S8 정상6R 20/12/6/0 | 최종 P 기준 독립 1회, 군사 종료 지급0, 동률 최하위 순위 |
| NF-02 | S10 N-02, 6R 최종 P≥70 → +20VP | 선택국/조건/한 번을 검사; 순위 점수와 별도 |
| NO-02 / NO-06 | S10 선택목표 NO-02 최종 P≥45 +10VP(쉬움 공용 선점) / NO-06 N-02 전용 최종 P≥80 +25VP(어려움) | 선택된 한 장만 최종 판정, 쉬움·어려움 중복 지급 불가 |
| NU-03 / NU-04 | S10 N-02, 자기 정상 배치·게임당 각1회; NU-03 P+25%p(상한100), NU-04 P≥65→즉시12VP | NU-03 지지율은 미래 합법 사건에 영향, NU-04 12VP는 이미 지급되면 정상 최종정산에서 중복0 |
| 산업 단계 | E26I S16-only 성공별 VP 4/8/21/46/70, 총149 | 국가별 단계별 성공 1회, R당1회 제한, 개발실패·패스0; 정치 최종 VP와 다른 ledger; 5개 다른R 성공 도달 증거 NOT RUN |
| 경제 성장 업적 / TX | 기존 S8~S15/ S9 TX 및 E33H-TX A | 서로 독립 트리거·단계·종료 분기; 추가 합산·재지급 규칙 창작 금지 |

**조건부 산술 예시:** 정치 POL-SPECIAL 24 + 최종 P 단독1위 20 =44VP. N-02가 고정 NF-02 20, 선택한 어려운 NO-06 25, 이미 사용한 NU-04 12를 모두 적법하게 충족한 **조건부 독립 항목 합계=101VP**. 이 다섯 항목은 중복 행사한 하나의 효과가 아니라 다른 사건이며, 정적 합산은 해당 합법 상태 도달·VP 승리·경제 균형을 증명하지 않는다. NO-02 +10은 NO-06 +25와 동시 합산하지 않는다. 산업 149VP와 101VP를 더하면 **250VP는 가정상 항목 합계일 뿐**, 5개 R 산업 성공과 지지율·골드90·원유11·영향력5·투표G50/표·정기생산 감액·목표·궁극기 일꾼 기회비용 등의 동시 충족은 검증되지 않았으므로 달성 가능 VP라고 주장하지 않는다. 동일 P가 의장 선정/기본영향력 floor(P/30)/산업 I지불 절감/정치 최종 보상/목표 조건으로 여러 차례 참조되는 **집중 혜택 위험**을 별도 후속 실증 GAP으로 남긴다.

### 보존하는 승인 경계와 검증 상태
정치 P1~P12D, 산업 E1~E32G, E33H-TX A, E34P A, E35F A; E25A AG-01~06 FOR 시험 승인, E26I CAND-IND-02 완전한 G/O/I/VP **S16-ONLY TRIAL APPROVED**, CAND-IND-01 미승인 역사 후보, P10I +1/+1 잠정, E7Q Q 하드조건/할인 없음, 공유 영향력 대체 가격50G, E13T 실구매/U 및 DEC109, E19G/E20P PASS-FEASIBILITY 미래 조건 전부 유지. 기존 S8~S15 원본·공식 DEC·main·S13B 엔진 불변; 새로운 구현·AI·오라클·4국6R 시뮬레이션 **NOT RUN**. 문서/정적 검토 PASS-DOCUMENT만 해당, DEC-001~165 전건 축어 대조 **NEEDS CANONICAL CROSSCHECK**, 밸런스 PASS 금지. 최종 독립 감사 제출 준비 **NOT READY**.

### NEXT S16-Q-E36N — 정치 국가 고정·선택 목표의 S16 처리 방식 (미선택)
현재 S10 N-02 세라딘 NF-02 정상6R 최종 P≥70 +20VP, 공용 쉬움 NO-02 P≥45 +10VP, N-02 전용 어려움 NO-06 P≥80 +25VP. 각 국가 고정 목표1개와 선택 목표1개·쉬움 공용 선점/어려움 국가 전용·기존 드래프트·정상 종료만 지급 조건을 유지한다. E35F A로 정치 순위 보상이 유지되었으므로 이 목표와 24VP 업적/NU-04의 조건 중복을 어떻게 다룰지 별도 사용자 결정이 필요하다.
- **A (추천):** 기존 S10 NF-02, NO-02, NO-06의 조건·VP·공용/전용·1회 지급과 국가별 한 장 선택 제약을 **S16에서도 그대로 유지**. 장점 역사/정본 호환, 누락·새 목표 승인 위험 최소; 단점 고P 국가의 정치 다중 보상 집중.
- **B:** 고정 목표는 유지하되, 정치 선택 목표(NO-02/NO-06)를 S16 안건/영향력 메커니즘과 연결하도록 **별도 콘텐츠·수치 승인 이후 재설계**. 장점 구조 개편 반영; 단점 새 조건/VP 미정, 드래프트 공정성·기술/군사 목표 비교 재검증 필요.
- **C:** S16에서 정치 고정·선택 목표의 조건·VP 전반을 재검토 대상으로 보류하고 **새로운 판정/보상은 별도 승인 전 도입하지 않음**. 장점 모든 중첩을 함께 설계 가능; 단점 현행 S10 완전한 목표 경로가 S16 구현 준비상 BLOCKED 상태로 남음.
어느 안도 S10 원형·S8 특수/최종정산·NU·산업149·TX의 수치를 변경하지 않는다. 사용자 추가 의견 최우선, 이번 질문은 미선택.

---
## S16-Q-E36N A — 국가 고정·선택 목표 S10 원형 보존 (2026-11-23)
**USER-SELECTED S16 DESIGN: A / 추가 의견 없음.** 이전 문서의 `NEXT S16-Q-E36N (미선택)`는 당시 역사적 질문일 뿐이며, 이 최신 결정으로 해소한다. **공식 DEC 신규 확정/기존 DEC 변경이나 기존 시험 프로필의 재승인·수정이 아니다.** 이전 S16 P1~P12D, E1~E32G, E33H-TX A, E34P A, E35F A와 모든 승인 경계를 보존한다.

### 정본 근거 — S10 목표 전부 유지
출처: `02_TRIAL_PROFILES/S10/OBJECTIVE_AND_ULTIMATE_TRIAL_CATALOG_V0_1.md` (기존 S10 시험용 승인). 국가별 **고정 목표 1개**(처음부터 공개)와 드래프트에서 **선택한 추가 목표 1개**만 정상 6R에 평가한다. 공용 쉬움 NO-01~04는 소유권 선점 독점, 어려움 NO-05~08은 해당 국가 전용; 기존 선택 순서·선택 적격/시작 VP의 쉬움·어려움 차등은 그대로 유지한다. 쉬움/어려움 두 장을 동시에 획득·지급하지 않는다. 공용 목표 외 별도 공유 보너스 목표나 폐기된 공용 자원 비축 미션을 만들지 않는다. 4개 국가 모두 고정 목표를 가지며 타국이 그 조건을 달성해도 타국 고정 목표 VP를 지급하지 않는다.

| 종류 | 목표 | 보유 대상·정상6R 조건 | 지급 VP |
|---|---|---|---:|
| 고정 | NF-01 | N-01 아우렐, 최종 영구 Q≥100 | 20 |
| 고정 | NF-02 | N-02 세라딘, **최종 정치 P≥70%** | 20 |
| 고정 | NF-03 | N-03 바르카스, 원유 유지비·재평가 후 최종 M≥100 | 20 |
| 고정 | NF-04 | N-04 오르비스, 최종 누적 연구력≥235 | 20 |
| 쉬움 공용 선택 | NO-01 | 최종 Q≥75 | 10 |
| 쉬움 공용 선택 | NO-02 | **최종 P≥45%** | 10 |
| 쉬움 공용 선택 | NO-03 | 최종 M≥55 | 10 |
| 쉬움 공용 선택 | NO-04 | 최종 누적 연구력≥90 | 10 |
| 어려움 전용 선택 | NO-05 | N-01만, 최종 Q≥115 | 25 |
| 어려움 전용 선택 | NO-06 | N-02만, **최종 P≥80%** | 25 |
| 어려움 전용 선택 | NO-07 | N-03만, 최종 M≥115 | 25 |
| 어려움 전용 선택 | NO-08 | N-04만, 최종 누적 연구력≥320 | 25 |

### 기존 보상과의 정적 충돌/중복 감사 (NOT RUN)
1. **독립 조건은 지급 이중화 오류가 아님**: N-02가 POL-SPECIAL을 실제 4R 이후 P≥80·90G 조건에서 성공하여 +24VP(즉시 1회, E34P A), NU-04를 적법한 자기 일꾼 배치로 사용해 +12VP(즉시 1회), 6R 정상 최종 P로 정치 순위 단독1위 +20VP(E35F A), NF-02 +20VP, 선택한 NO-06 +25VP를 각각 충족한 **가정상 다섯 독립 보상 합계는 101VP**. 이는 **달성 가능성을 입증한 실제 경기/상한 VP가 아니라 조건부 산술**이다. NO-02(+10)와 NO-06(+25)은 같은 국가가 동시에 선택·정산할 수 없다. NF-02는 NO-02를 선점하지 않아도 자기 조건으로 정산한다.
2. **최종 지지율의 독립 스냅샷**: P11S 안건 의장/투표 영향력 스냅샷은 자연 감소 전이다. 정상6R 결산에서는 이후 AG-03 등 적법한 효과와 **DEC109의 지지율 자연감소·상태 처리 이후** 최종 P를 기준으로 순위/ NF-02 / 선택한 NO-02 또는 NO-06을 각각 판정한다. 안건 의장/기본 영향력 산정을 최종 목표에 잘못 재사용하지 않는다. NF-02와 NO-06이 높은 P를 공유한다고 하여 한 쪽의 달성·VP를 다른 쪽에서 자동 발생시켜선 안 된다.
3. **정치 보상 집중의 정적 위험**: 높은 P는 `floor(P_agenda_snapshot/30)` 기본 영향력(예: P80→2I), 의장 선정, 미사용 I의 산업 비용 절감(50G/1I), POL-SPECIAL 적격, 정상 종료 P 순위·목표 적격을 모두 뒷받침한다. 동일한 지지율 조건을 여러 시스템이 참조하는 것은 **합법적 보상 중첩 가능성**이나, I를 투표/산업에서 이중 사용하거나 정치 일반칸의 폐기된 직접 VP를 함께 지급하는 것은 불법이다. P10I 두 +1I/+1I는 계속 잠정 설계이며 수치 시험 승인 아님.
4. **산업·경제·연구·군사 목표 상호작용**: E26I S16-only 5단계 산업 성공 VP [4,8,21,46,70] (총149)은 자기 산업 성공당 1회, 라운드당 최대 한 단계이며 NF-01/NO-01/NO-05의 **Q 최소값은 목표 조건에만 해당**, E7Q A에 따라 산업 개발 자체의 Q 하드조건·Q 할인 **없음**. NF-04/NO-04/NO-08은 연구력 조건이지 TX 소유와 같은 조건이 아니며 E33H-TX A의 최고 기술 선점과 별개: NO-08 조건 Rsch≥320을 달성했으나 TX를 선점하지 못해도, 자신이 선택한 NO-08의 별도 조건은 달성할 수 있다. NF-03/NO-03/NO-07은 DEC109 원유 유지비 및 유효 M 재평가 이후 기준이다.
5. **궁극기 NU-01~08는 본 질문에서 변경하지 않음**: S10 기존 자기 정상 일꾼 배치/각 카드 게임당1회 원형, NU-03 P+25%p 및 NU-04 P≥65 시 +12VP, NU-02 Q+18, NU-07 연구력+28, NU-08 연구력≥155 시 +16VP 등은 목표에 대한 독립적 기여/보상이며 목표 선택권을 자동 늘리지 않는다. AG-04에서 얻은 T2-04 일회용 일꾼은 안건 이후 이미 행동 단계가 종료되었으므로 NU 배치 불가·R말 소멸(E29W A).
6. **정상 종료 / 군사 즉시 종료**: 정상6R: 유지비 O→유효 M→U(거래소 소유국 우선, 미소유 단독 군사선두/동률 이월, R6 잔여 소멸)→일꾼 정리→지지율 자연감소·정치상태/감점→분야별 최종 VP, 국가별 고정 NF 1회, **선택한 NO 1회**, TX 소유국 최종 VP 1회. 이미 지급된 정치특수/궁극기/산업 즉시VP는 **재지급하지 않음**. 군사 즉시 승리 발생 시 안건/산업/DEC109 및 **NF/NO/정치 순위/TX 최종 VP 전부 생략**, 이전 적법 즉시VP는 소급 취소하지 않고 미정산 U 소멸. 시작 VP의 쉬움·어려움 차등도 종료 시 다시 지급하지 않는다.
7. **금지할 가공 승리 사례**: (a) NF-02 달성만으로 NO-06 자동 지급, (b) NO-02+NO-06 동시 지급, (c) TX 미소유 Rsch320 국가의 NO-08를 TX 보상과 동일시, (d) 산업 Q 자격 하드락 재도입, (e) 동일 산업 성공 VP를 목표 달성 시 재지급, (f) 군사 종료 시 정상 최종점수 생성, (g) AG-03 후 과거 정치 업적 승인 소급 및 (h) 6R 안건 스냅샷을 최종 P라고 오용: 모두 원장/규칙 위반으로 차후 독립 오라클 확인 필요.

### 현재 승인/실험 경계
- `USER-SELECTED S16 DESIGN`: E36N A + 이전 P1~P12D/E1~E32G/E33H-TX A/E34P A/E35F A. **S10 목표 원형을 S16에서도 그대로 유지**하는 설계 선택.
- `S16-ONLY TRIAL APPROVED`: E25A AG-01~06 FOR 효과, E26I CAND-IND-02 기본 G/O/I/VP. `PROVISIONAL`: P10I 두 정치칸 +1I/+1I. `UNAPPROVED CANDIDATE`: CAND-IND-01 역사 VP 등. `SUPERSEDED HISTORICAL`: 구100G 영향력, 구 Q 산업 하드조건. 공유50G 유지.
- `NEEDS CANONICAL CROSSCHECK`: DEC-001~165 전건 축어, 기존 기술/업적/U/원자 허용 경계 전건 교차감사. `NOT RUN`: S16 엔진, AI, 실제4국6R, 독립원장, 산업5단계 PASS-FEASIBILITY·밸런스. 이것은 **문서 정적 감사**이지 실제 합법 완주 증명/승률 PASS가 아니다.
- **최종 감사 제출 NOT READY**, Draft PR 미병합, main/공식 DEC/S13B 엔진/S8~S15 시험 숫자 변경 금지. 설계 완료→총감독 최종 독립 감사→사용자 정립 규칙 승인 및 main 병합 확인→총감독 별도 실험 지시→새 실무 세션 구현·검증 순서 유지.

### NEXT S16-Q-E37U (미선택) — 기존 국가 궁극기와 S16 정치·산업 단계 호환 방식
**질문:** S10 NU-01~08 궁극기(국가당 각 2장, 카드당 게임당1회, 합법한 자기 일꾼 배치)를 S16에서도 어떻게 다룰 것인가?
- **A (추천):** S10 NU-01~08의 조건·즉시/영구효과·정상 행동 배치·카드당1회와 비용(별도 자원 비용0) **전부 유지**. 안건/산업은 일꾼 행동 단계가 아니므로 추가 사용 불가; E29W A 일꾼 무사용 소멸. 장점 기존 콘텐츠 정본·국가별 비대칭 보존; 위험 NU-03 P+25와 NU-04 +12VP, NU-02 Q+18·NU-07 연구+28 등이 높은 목표/산업 보상과 복합적으로 중첩.
- **B:** NU-01~08의 소유·2장·1회 제한은 유지하고 S16 안건/산업 연계 **신규 효과 후보를 별도 제안·숫자 승인 이후** 재설계. 장점 신설 메커니즘 연계; 위험 숫자·효과 및 타 국가와의 균형 재감사 필요, 미승인 동안 구현 BLOCKED.
- **C:** 기존 NU-01~08의 S16 활성화를 **보류**하고 국별 궁극기·목표·산업 동시 보상 충돌을 먼저 종합 감사, 별도 명시 결정 후 적용. 장점 초기 전면 감사; 단점 국가별 2개 궁극기 체계가 설계상 공백.
각 안은 S10 원본과 S8~S15 이력, E33H-TX·E34P·E35F·E36N, 산업·AG 시험값을 소급 변경하지 않는다. **사용자 추가 의견을 선택지보다 우선**. 이번 질문은 미선택이며 엔진/실험 승인 아님.

---
## S16-Q-E37U A — S10 NU-01~08 궁극기 원형 보존 (2026-11-23)
**USER-SELECTED S16 DESIGN — A안 / 추가 의견 없음.** 이전 기록의 `NEXT S16-Q-E37U (미선택)`은 선택 전 역사 문구이며 **현재는 E37U A 선택 완료**. S8~S10 기존 시험 프로필 변경이나 공식 DEC 확정이 아닌 S16 문서 설계 결정이다.

### 1. 정본 교차확인: 사용 조건·효과 8종 전부 유지
출처 `02_TRIAL_PROFILES/S10/OBJECTIVE_AND_ULTIMATE_TRIAL_CATALOG_V0_1.md` / DEC-155 A와 DEC-156 A S10 시험용 승인 기록. 국별 2장, 본인 정상 **행동 단계의 자기 배치 차례에 일꾼 1기 배치**, 각 카드 게임 전체 1회, 별도 자원 지불 비용 **0**. 사용 조건 미달이면 배치는 성립하지 않으며 일꾼·사용권 소모도 없다. **안건 단계와 국가산업 개발 단계는 일꾼 배치 단계가 아니므로 궁극기 추가 사용·행동 단계 재개 금지**. 새 스페셜 권한이나 재사용/카드 발급 금지.

| 국가·카드 | 기존 즉시/영구 효과 | S16 영향·원자 경계 |
|---|---|---|
| 아우렐 NU-01 | 즉시 G+75 | DEC-156 A: 주의/폭동이라도 전체 75G 보호, 다른 골드 원천 보호 확장 불가; 직접지급은 G→O 구매 아님, U발행0; 향후 산업 재원 가능 |
| 아우렐 NU-02 | 영구 Q+18 | 다음 R 정기 생산에만 반영(당R 소급 생산0), 6R 정상 경제 NF/NO 목표의 Q에 반영; E7Q에 따라 산업 개발 **Q 하드조건·Q 할인 없음** |
| 세라딘 NU-03 | 현재 P+25%p (상한100) | 현재R 이미 확정된 골드 감액률 소급 수정0, 정치 무료/일반 회복의 국가별 +4를 궁극기에 중복 적용하지 않음. 나중 안건 P스냅샷·미래 정산/목표 조건에는 적법 반영 |
| 세라딘 NU-04 | 현재 P≥65에 즉시 +12VP | 자기 정상 배치, 조건 미달 시 불성립/일꾼과 사용권 보존, P소모0. E34P A POL-SPECIAL +24 및 E35F A 최종 순위·E36N A 목표 보상과 별개 사건; 정상 최종정산에 재지급0 |
| 바르카스 NU-05 | 즉시 O+6 | 직접 지급이므로 U생성0, O보유 재평가/기존 국가 C 조건은 원형 유지; 산업 O11 중 일부 재원·군사 유지비와 경쟁, 매수원자와 혼동 금지 |
| 바르카스 NU-06 | 영구 S+12 | B 기반 유지비·발동 조건 그대로, M즉시 재평가; 기존 S/조건 C 간 연쇄발동 금지, 군사 즉시 승리는 **자기 적법 완료 경계와 모든 원래 조건**만으로 검사 |
| 오르비스 NU-07 | 누적 연구력 Rsch+28 즉시 | 낮은 단계 먼저 공용 기술 선점, TX ownership at first eligible completed atomic boundary, **E33H-TX A의 AG-04 동시 연구 +2 특별 동률 처리와 충돌 없음**(NU-07은 자기 행동 중 순차 사건). TX VP 즉시0 |
| 오르비스 NU-08 | Rsch≥155에서 즉시 +16VP | 연구력 소비0, 자기 배치/게임당1회; 최종 연구 NF/NO 및 TX 정상6R VP와 독립·재지급 없음 |

### 2. 일꾼·단계·안건/산업·원자 충돌
1. S10 T2-04로 **행동 단계 도중** 받은 일회용 일꾼은 아직 합법 자기 배치 기회가 존재한다면 기존 미사용 NU에 배치 가능하나, S16 AG-04 안건 중 획득한 T2-04 일꾼은 지급 로그를 남기고 행동단계 종료로 배치0, R말 소멸, 다음 R 이월0(E29W A). 안건 뒤 산업 단계도 일꾼 배치로 해석하지 않는다.
2. NU-03/P 스냅샷: 정상 행동 단계의 P변화는 이어지는 당R 안건 의장 선정/기본 영향력 `floor(P_snapshot/30)`에 기여할 수 있다. 다만 먼저 끝난 정치 감액률·과거 생산/투표·이전 업적은 소급 변경 금지. P11S의 안건 전 스냅샷과 DEC109 최종 자연 감소 후 P는 다르다.
3. NU-01 G+75는 이후 실제 산업 G/원유 매수 지출 재원이 될 수 있으나 궁극기 지급 자체는 U0. NU-05 O+6 역시 직접 O로 U0. 산업 G 기본 비용·영향력 부족 골드대체 50G/I·투표 추가표 50G·실매수 원유비를 독립 지출로 계산한다. 이미 완료한 반복 G→O 매수는 산업 개발 실패/패스에도 비환불(E13T), 개발 자체 실패는 E4P 원자 무변화. 궁극기와 산업을 하나의 복합 원자로 소급 통합하지 않는다.
4. NU-02 Q+18은 경제 NF-01/NO-01/NO-05의 Q조건에 영향을 줄 수 있지만 **산업 단계의 E7Q A Q요건 없음**을 뒤집지 않는다. NU-07 Rsch+28은 당 행동에서 적법한 기술 임계·TX 소유권 변화를 발생시키며, AG-04 연구+2의 다국 동시 처리와 섞지 않는다. 이미 누가 TX를 소유했으면 NU-07은 TX 소유권을 변경하지 않는다.
5. NU-06 S+12 및 NU-05 O+6은 군사 즉시승리 가능성에 영향을 미칠 수 있으나 기존 자기 적법 행동 완료 시점·군사 특수칸 점유·기본/유효 M·원유 조건을 모두 만족해야 한다. 정상 안건/산업/DEC109 중 신규 군사 즉시승리 검사 생성 금지.
6. 게임이 **정상6R 종료**하면 이미 지급된 NU-04/NU-08의 즉시 VP 및 산업 성공 VP를 다시 지급하지 않으며, 그때 최종 정치 순위(20/12/6/0), NF/선택한 NO, 소유 TX의 최종 VP를 **원형대로 별도 1회** 평가한다. **군사 즉시 종료**에서는 이전에 합법 지급된 즉시 VP는 소급 취소하지 않지만 미실행 안건/산업/DEC109·정상 최종 정치·NF/NO·TX VP는 실행하지 않으며 미정산 U는 소멸한다.

### 3. 정적 위험·감사 판정
- N-02는 NU-03 P+25, NU-04 즉시12VP, E34P 특수 업적24VP, E35F 최종 지지율 순위, E36N NF-02/NO-06, 의장·영향력·산업 I절약 등 복합 혜택 가능. 앞선 조건부 101VP 사례는 **궁극기 이외의 VP원장 재지급을 뜻하지 않음**, 실제 비용·P 자연감소·좌석·상대 경쟁을 충족한 관측 경로 아님.
- N-01 NU-01 75G와 NU-02 Q+18이 경제 생산·산업 750G/11O/5I에 기여할 수 있으나 단계5 **합법 도달을 증명하지 못함**. N-03 NU-05 O+6/NU-06 S+12의 군사 유지/즉시승리, N-04 NU-07 연구+28/NU-08 즉시16VP의 TX/목표 집중 역시 같은 정적 위험.
- **PASS-DOCUMENT** = S10 NU 카탈로그 8개 보존 결정·원자 경계 명세 정적 완료만 의미. S16 경기/엔진/AI/독립 오라클/밸런스 **NOT RUN**, 전체 DEC-001~165 축어 **NEEDS CANONICAL CROSSCHECK**, 최종 독립 감사 **NOT READY**.
- P1~P12D, E1~E32G, E33H-TX A, E34P A, E35F A, E36N A, E37U A 모두 유지. E25A AG01~06 FOR 및 E26I CAND-IND-02 산업 G/O/I/VP는 **S16-ONLY TRIAL APPROVED**, CAND-IND-01 역사 후보, P10I +1/+1 PROVISIONAL, E7Q Q 자격/할인 없음, 공유50G, E13T/U/DEC109, E19G/E20P 미래 PASS-FEASIBILITY 경계 변경0. 공식 DEC·main·엔진·S8~S15 시험 프로필·PR 병합 및 실제 실행 금지.

### NEXT S16-Q-E38A (미선택) — 국가산업 차례의 원유 구매·개발 원자 사이 개입 권한
**현행 확정 부분:** E5O 각국 행동번호 순, E13T 자기 산업 차례에서 합법적인 G→O 구매 반복 가능하며 **매 구매는 독립 완료 원자**(G차감, O지급, U발행); E4P 개발 실패/패스는 **개발 원자만** 무변화, 선행 완료된 원유 구매는 비환불. DEC075/082 기존 **승인된 개별 효과 사이** 구매·업적 승인만 허용, 원자 내부 끼어들기 금지. 원유 구매 원자와 개발 성공/실패 원자 사이에 기존 특수업적 승인 등 **다른 중간 개입을 새 산업 단계에도 일반화할지**는 기존 정본 전체 대조 없이는 불명확하다. 따라서 추가 사용자 승인 전에 새 개입을 합법이라고 주장하지 않는다.
- **A (추천):** 산업 차례에서는 **승인된 반복 G→O 구매 원자들과 1회 개발/패스 원자만** 처리하며 이외 업적 승인·궁극기/일꾼 행동·기타 선택 중간 개입은 새로 허용하지 않는다. 기존 행동 단계의 DEC075/082 권한은 그대로 유지. 장점 원자 경계 명확·악용 방지·E13T와 호환; 위험 기존 정본이 산업 단계에 적용될 수 있다고 인정한 합법 원자 사이 권한을 좁힐 가능성 있어 정본 대조 필요.
- **B:** 원유구매 원자 완료 후 개발 원자 시작 전 등 **완료 원자 사이에 한해** 기존 DEC075/082에서 이미 허용한 구매/특수 업적 승인만 산업 차례에도 적용한다. 기존 원자 내부 개입 금지와 선행 구매 비환불 유지. 장점 기존 원자 사이 유연성 확대; 위험 업적 성공/자원 변동으로 개발 자격이 달라질 수 있고 기존 허용 단계 확장 여부가 미정이라 별도 명시 승인 필요.
- **C:** 이 문제를 **NEEDS CANONICAL CROSSCHECK / BLOCKED**로 남기고 DEC075/082, S13-B 실제 허용 단계와 S16 E13T를 축어 대조한 뒤 기존 결정으로 정해지는 부분은 문서 정정, 정말 새로운 권한만 후속 선택한다. 장점 의도하지 않은 기존 권한 확대/축소 방지; 위험 산업 단계 원자 명세 완결 지연.
모든 안은 **반복 원유구매 합법성·구매 원자 확정/비환불·개발 실패 무변화·G50/I·U/DEC109 및 NU를 행동에서만 사용**하는 기존 결정은 변경하지 않는다. 사용자 추가 의견이 선택지보다 우선한다. 실제 코딩·시뮬레이션 실행 허가 아님.

---
## S16-Q-E38A C — 기존 DEC·S13-B 경계 정본 대조 후 진짜 미결정만 분리 (2026-11-23)
**사용자 선택: C안 / 추가 의견 없음. USER-SELECTED S16 DESIGN AUDIT WORKFLOW.** 이전 `NEXT S16-Q-E38A (미선택)` 제안은 역사 문맥, 현행은 **E38A C 선택 완료**. 본 선택은 산업 개입을 즉시 A(금지) 또는 B(허용)로 결정하지 않는다. 정본 확인 전 **신규 개입권 자동 승인·자동 금지 모두 금지**. `NEEDS CANONICAL CROSSCHECK` 범위는 기존 축어 원문이 아직 전부 없는 DEC에 남고, 아래 직접 확인된 내용만 `DOCUMENT-CONFIRMED`로 분류한다.

### 1. 확인한 원문·실제 코드 근거 (읽기 전용, 실행 없음)
- `06_ARCHIVE/HISTORICAL_MASTERS/MASTER_HANDOFF_DEC075_2026-11-12.md` §06 및 §07: **DEC-072**는 예약한 일반 특수 칸의 성공을 자기 **행동 차례 전·중·후** 수동 승인, 타인 차례 및 종료 정산 중 불허. **DEC-073/074**는 자기 차례 자원 매수, 필수 배치 비용 선불/선택 비용 선택 시 지급. **DEC-075 A**는 **복합 행동의 완료된 개별 효과와 다음 효과 사이**에 골드→자원 매수 및 예약한 일반 특수 칸 성공 승인을 허용, 각 원자 내부의 자발적 끼어들기 금지. 같은 §07은 무료 자원폐기를 행동 전·후 구간에만 허용(원자 사이 무제한 확장 금지).
- `06_ARCHIVE/HISTORICAL_MASTERS/MASTER_HANDOFF_DEC165_S13_UPDATED.md` DEC-080~083 요약: **DEC-082 A는 '군사 수치 변경 시 군사 정보 탭 즉시 갱신' UI 규칙**이며 개입 창 승인 규칙이 아니다. 문서에 흔히 병기되어 온 'DEC075/082 원자 개입' 표현은 부정확하다. **개입 근거는 DEC-072/073/075 및 S13-B 행위 경계**, DEC-082는 관측/표시 갱신 근거로만 인용해야 한다. 이 정정은 문서 정정이며 새 사용자 DEC 생성 아님.
- `03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py` 실제 정적 코드: `_boundary_allowed`는 `phase=='actions'`와 현재 플레이어가 필수이며 `action_before`, `action_after`, `between_completed_atoms`를 **정상 행동 단계에만** 허용. `purchase()` 및 `approve()`는 `_boundary_allowed`를 호출. `discard()`는 행동 전후만. 이 엔진은 S16의 `ACTIONS→AGENDA→INDUSTRY→DEC109` 산업 단계를 **아직 구현하지 않음**. 따라서 산업 단계에서 S13B API를 그대로 호출하면 불법 구간이 될 수 있으나 **이 사실만으로 S16 E13T 합법 원유구매를 폐기하거나 역사 코드에 새 허용 단계가 있었다고 주장할 수 없다**. S13-B K2 PASS는 구현된 행동 단계 범위의 역사적 검증이며 S16 신설 산업 단계 시험 결과 아님.
- `07_DESIGN_PROPOSALS/S16/NATIONAL_INDUSTRY_DESIGN.md` E13T C **최신 사용자 선택**: R 확정 행동순서로 진행되는 각국 **산업 차례의 개발/패스 확정 전**에 골드→원유 구매를 1회 이상 반복해 구매→잔액확인→추가 구매할 수 있다. **각 구매를 G차감/O지급/U발행의 독립 확정 원자**로 기록하여 실패/패스 이후에도 되돌리지 않음. 개발/패스 확정 뒤 같은 산업 차례 재진입·매수 불가.
- E4P A 및 E9M, E11A: **산업 개발 원자**는 해당 단계 기본G + 부족I×공유 **50G**, O, 잔여I 우선 사용을 전액 사전 검사하고 **성공하면** 한 원자에서 G/O/I 차감→레벨+1→해당 단계 VP 1회. 비용 부족 실패·자발 패스는 **개발 원자의** G/O/I/레벨/VP 무변화, 분할결제/부채 없음. 산업 소비 G/O/I 및 부족I 대체는 **원유 구매가 아니므로 U0**, 구매 원자에서만 U 생성. 거래소 수수료 U는 DEC109 정상 유지비→유효 M→인수국 우선/무소유 단독 M 선두 지급·동률이월/6R잔여소멸. 군사 즉시승리는 자기 합법 행동 완료 경계만 검사, 산업/안건/정상 정산 신규 재진입 불가.

### 2. 결정 없이 정해지는 불변식과 금지 반례
| 사례 | 정본/최신 S16 판정 | 상태 |
|---|---|---|
| 산업 차례에서 원유 2회 이상 반복 구매 | E13T C가 이미 합법화함; 구매별 G−, O+, U+를 독립 기록 | DOCUMENT-CONFIRMED |
| 첫 구매 성공, 산업 개발 자원부족 실패 | 구매 원자와 U는 환불0; 개발 G/O/I/레벨/VP 추가 변화0 | DOCUMENT-CONFIRMED |
| 원유매수 중 G 차감 후 O 주입 전에 자원/특수 승인 | 구매 원자 내부 자발적 개입 금지 | DOCUMENT-CONFIRMED |
| 개발 결제 일부 중단 후 임의 구매로 비용 충당 | 개발 원자 내부 개입 금지; 선검사 실패면 개발 0변화 | DOCUMENT-CONFIRMED |
| 산업 개발 완료/패스 이후 자기 산업 차례 재진입·재구매 | 불가 (E13T) | DOCUMENT-CONFIRMED |
| 본래 행동 단계 원자 사이 완료 후 합법 일반 특수 승인 | DEC072/075 및 S13-B existing boundary 원형 유지 | DOCUMENT-CONFIRMED |
| S13-B `phase=='actions'`를 근거로 S16 산업 매수 금지 | 기존 엔진에 산업 미구현이므로 E13T를 소급 취소할 수 없음 | INVALID INFERENCE |
| DEC082를 산업 업적 승인 허가로 원용 | DEC082는 군사 UI 수치 즉시 갱신만 규정 | INVALID INFERENCE |
| 산업 원유매수 완료와 산업 개발 시도 사이 **일반 특수 업적 수동 승인** | DEC072/075의 '자기 행동 차례'에 **새로운 산업 차례가 포함되는지** 정본에서 확인 불가, E13T의 신규 권한은 **원유 반복구매**만 명시. 자동 허용/금지 모두 미확정 | **NEEDS NEW USER DECISION** |
| 산업 차례 무료 폐기·궁극기 배치·새 행동 단계/군사즉시승리 검사 | E13T 원유 구매 승인만으로 신설 불가, NU 행동 단계 한정(E37U A), 군사 검사 기존 경계 유지 | DOCUMENT-CONFIRMED (확대 불가) |

### 3. 제안 로그/오라클 경계 (실제 엔진 실행 아님)
`INDUSTRY_TURN_START` → zero or more `OIL_PURCHASE_ATTEMPT` → for each valid purchase `G_DEBIT+O_CREDIT+U_MINT (single purchase atom committed)` → optional **[industry middle special approval: BLOCKED / E39I pending]** → `INDUSTRY_DEVELOPMENT_CHECK` → `(G/O/I pay + level+1 + VP once) OR (NO_CHANGE development/pass)` → `INDUSTRY_TURN_CLOSE` → next player fixed action order; after all DEC109. These are **future independent-oracle labels**, no new engine APIs.
Explicit future tests: two successful purchases + failed development; purchases succeeded then voluntary pass; industry failed without prior purchase; purchasing O after stage paid forbidden; purchase minted U but developer never owned market; no U from industrial O expense or NU05 O direct; S13B actions-phase API not misread as S16 implementation; declined or disallowed mid-industry specialty action does not erase earlier purchase; own-turn reservation eligibility at each legal completed boundary; normal R6 U residual extinguish vs military no-end U. **NOT RUN**.

### 4. Authority and next narrow question
**DEC-001~165 축어 전체 미완**, DEC082의 직접 축어 원문은 최신 역사적 정본 요약으로 확인; 이 문서는 DEC082 자체 재확정이 아니다. Existing S16 P1~P12D/E1~E32G/E33H-TX A/E34P A/E35F A/E36N A/E37U A/E38A C; E25A AG-01~06 FOR and E26I CAND-IND-02 industry numbers **S16-ONLY TRIAL APPROVED**, CAND-IND-01 unapproved, P10I +1/+1 provisional, E7Q Q minimum/discount absent, shared G50, E13T repeat buy and E4P pass, U/DEC109, E20P independent legitimate 4-country6R stage5 **future PASS-FEASIBILITY**, all unchanged. Official DEC/main/S13B/S8~S15 profiles/PR merging forbidden; code/test/AI/4-country sim **NOT RUN**; draft audit **NOT READY**.

**NEXT S16-Q-E39I — 원유 구매·산업 개발 완료 원자 사이 특수 업적 승인 창을 S16 산업 차례로 확대할지 (UNSELECTED):**
- **A (추천, 최소 변경):** S16 산업 자기 차례에서 **원유 반복매수만** 독립 신규 구매 권한으로 유지하고, 예약한 일반 특수 업적 수동 성공 승인은 기존 자기 일꾼 **행동 단계의 DEC072/075 합법 창에서만** 허용한다. 장점 기존 S13B/DEC075 행동 범위 유지, 산업 단계 권한 확대 없음; 단점 산업 중 원유 구매 후 조건 충족을 즉시 업적화하지 못함.
- **B:** 자기 산업 차례의 완료된 원유 구매 원자와 아직 시작하지 않은 개발/패스 원자 **사이에 한정**, 기존에 예약한 일반 특수 업적의 수동 성공 승인을 1회 이상 허용한다. 매 승인 독립 자원 차감/VP 원자; 사전 조건/점유·다국 차례 금지·단 한 번 성공 후 폐쇄. 장점 원자 간 유연성; 단점 산업 골드·원유 비용/업적 24VP/거래소 영구 소유권이 달라질 수 있으므로 새 단계 범위 승인 및 감사 필요.
- **C:** 이 단일 권한은 **BLOCKED**로 보류하되 E13T 원유매수·개발/패스 원자만 문서로 유지하고 총감독에게 DEC072/075·엔진 경계의 산업 적용 여부를 별도 법리 판단/사용자 재질문하도록 이관. 장점 임의 결정 방지; 단점 설계 완료 지연.
모든 선택은 기존 DEC072/075의 행동 단계 승인, E13T 반복 구매/비환불, E4P 산업 실패 원자 0변화, E37U 궁극기 행동 단계 한정, DEC082 군사 UI 갱신을 변경하지 않는다. 사용자 추가 의견 최우선. 신규 수치/엔진/실험 승인과 무관.


---
## S16-Q-E39I A — 산업 단계 일반 특수 업적 승인 금지 (2026-11-23)
**최신 USER-SELECTED S16 DESIGN. A안 + 사용자 추가 의견: “산업단계는 라운드 행동단계가 끝난 이후이기 때문에 업적 승인은 불가하다”. 추가 의견을 선택지 문구보다 우선한다.** 따라서 산업 단계에서 구매 원자 사이, 구매 완료→산업 개발 시작 전, 개발 성공/실패 후를 포함하여 **예약된 일반 특수 업적의 수동 성공 승인은 모두 불가**. 산업 차례가 자기 '차례'라고 해서 정상 **일꾼 행동 단계의** DEC072/075 `action_before/after/between_completed_atoms` 승인 창을 산업 단계로 확장하지 않는다. 동일 이유로 궁극기 일꾼 배치·정상 행동 재개도 불가(E37U A). 기존 `NEXT E39I (UNSELECTED)` 및 E38A C 당시 `[industry middle special approval: BLOCKED]` 표기는 이 최신 결정으로 **SUPERSEDED-HISTORICAL**이며, 현재는 `DISALLOWED_BY_E39I_A`다.
### 기존 정본과 최신 S16 교차감사
- **DEC072/075:** 예약 일반 특수칸 업적의 승인/골드→특수자원 구매는 자기 **정상 행동 단계** 적법 경계(일꾼 행동 전후 및 완료된 개별 효과 사이)에서만. 내부 자발적 개입 금지; 조건·골드·예약 점유는 실제 승인 경계에 재확인하고 성공 시 단 한 번 비용 차감/VP·폐쇄. **E39I는 정상 행동 단계 권한을 변경하지 않으며 산업 이후에도 업적을 소급 승인하지 않는다.** 단, E13T는 별도의 S16 산업 단계 원유 구매 허용으로 유지된다.
- **DEC082:** 군사 B/M 변경 시 UI 즉시 갱신하는 규칙으로서 특수업적 개입 허가 근거가 아님. S13-B `_boundary_allowed`는 `phase=='actions'`이고 `purchase`/`approve`의 기존 행동 전·원자 사이·후 허용을 구현; 신규 산업 단계 미구현은 엔진 권한으로 S16 산업 원유 구매(E13T)를 부정하는 이유가 아니다. **S13B/공식 DEC/엔진 코드 변경0.**
- **E13T 독립 예외:** 국가별 확정 행동번호 순서로 진행하는 산업 차례에서는 **개발/패스 확정 전** 반복 골드→원유 구매 가능. 구매마다 원자적 G차감/O지급/시장 U발행, 거래소 수령권은 DEC109 정산에서 평가. 개발 실패·자발적 패스가 뒤따라도 완료된 구매 원자/G/O/U 취소·환불 금지. 산업 개발용 G/O/I 비용이나 골드→I 부족분 대체는 U발행0. E4P 비용 부족 실패/패스 개발 원자에서는 G/O/I/레벨/VP 추가 변화0, 부분 투자/후불0. **산업 단계에서 새로운 특수업적 승인·일꾼/궁극기 사용·무료 폐기·군사 즉시승리 판정 신규 생성 금지.** 무료 폐기는 별도 DEC050 정상 행동 전후 경계 원형 유지.
- **E25A 안건·산업 순서:** ACTIONS→AGENDA→INDUSTRY→DEC109. AG-04 T2-04 일회용 일꾼은 E29W A 지급 로그만 남기고 행동 종료로 R끝 미사용 소멸, 산업에 배치 불가. AG-03/AG-02 등 안건 효과로 산업 자원이 충족되더라도 종료된 행동 단계의 특수 업적 성공을 소급 승인하지 않는다.
- **정상 종료/군사 즉시 종료:** 기존 행동 단계에서 성공한 POL-SPECIAL +24VP, ECON 성장 업적, 예약 특수 업적/궁극기 등의 성공은 즉시 원자·게임당 1회 폐쇄로만 기록. 정상6R 순위/목표/TX 최종정산에서 중복 즉시 VP 재지급 금지. 군사 자기 적법 경계 즉시 종료이면 미진입 안건·산업·정상 DEC109 및 최종 VP 모두 불실행, 미정산 U 소멸; 이미 지급된 즉시 VP는 환수하지 않는다. 산업 원유 구매 자체는 새 군사 즉시 승리 자기 행동 경계를 만들지 않는다.
- **금지 반례:** ① 산업 중 원유 매수 성공 후 POL-SPECIAL P≥80/G90 예약 승인하여 +24VP, ② 산업 단계에서 거래소 인수·경제 성장 업적 승인, ③ 산업 개발 성공 후 자기 산업차례 특수 승인, ④ 이미 종료된 행동 단계 NU-04 재배치, ⑤ 산업 비용 부족에 앞선 원유매수 롤백, ⑥ 산업 원유매수 U즉시 지급, ⑦ DEC082 군사탭 갱신을 업적 승인 근거로 사용 — 전부 금지/기존 회계 위반. 유효 행동 단계 업적 승인에는 E39I로 제한을 추가하지 않는다.
- **미해결 사항 유지:** E4P/E5O/E13T 문서상 산업 **자원 부족 개발 시도 후 같은 산업 차례 재클릭·추가 원유 구매·패스/개발 확정의 정확한 경계 및 시도 실패의 선택권 소진 여부**는 아직 명시 승인 없음. E39I A로 답을 암묵 승인하지 않는다. 다음 E40R에서 묻는다.
- **승인/검증 상태:** E39I A는 S16 문서 설계 결정이지 공식 DEC·엔진 변경·시험 수치 승인 아님. 기존 P1~P12D, E1~E32G, E33H-TX A, E34P A, E35F A, E36N A, E37U A, E38A C 누적 유지; AG-01~06 FOR E25A와 산업 CAND-IND-02 5단계 G/O/I/VP E26I **S16-ONLY TRIAL APPROVED**, CAND-IND-01 미승인, P10I +1I/+1I 잠정, E7Q 산업 Q자격/할인0, 공유 영향력50G, E13T/U/DEC109 및 E20P 합법4국6R 독립원장 PASS-FEASIBILITY 조건 불변. **PASS-DOCUMENT (이 결정과 정적 감사만)**, 전체 DEC-001~165 축어 교차감사 NEEDS CANONICAL CROSSCHECK, 독립 오라클/실제4국6R/AI/밸런스 **NOT RUN**. Draft PR #13 미병합, 공식 DEC·main·엔진·S8~S15 시험 프로필 수정 금지. 설계 완료→총감독 독립 감사→main 병합→별도 총감독 실험 지시→신규 세션 검증 순서 유지.

### NEXT S16-Q-E40R (UNSELECTED) — 산업 비용 부족 개발 시도의 동일 차례 재시도 경계
기존 **E4P A**: 산업 개발 실패/패스 개발 원자 G/O/I/레벨/VP 변화0, 다음 **라운드** 동일 단계 도전 가능. **E5O**: 국가별 해당 R 개발/패스 선택 기회1회/성공 최대1회. **E13T C**: 산업 차례 개발/패스 **확정 전** 반복 원유 매수·확인 가능. 그러나 **비용 부족으로 개발 버튼을 눌렀다가 실패한 경우** 아직 개발/패스가 확정되기 전인지, 바로 차례가 닫히는지는 미선택이다. 현행 산업 업적 승인 불가(E39I A)는 세 옵션 모두 동일하다.
- **A (추천):** **비용 사전검사 실패는 개발/패스 확정이 아닌 입력 거절**로 처리. 해당 차례가 계속 열려 있으므로 E13T 원유 재매수·잔액 확인 후 성공 개발 1회 또는 자발적 패스로 **명시 확정**할 수 있다. 개발 성공·패스 확정 후 차례 닫기, 추가 재시도0. 장점 E13T의 반복 확인·매수 취지/자원 부족 0변화와 자연스럽게 연결, UX 회복 가능; 단점 입력 거절 반복 방지 UI/로그·이중결제 불변식 필요.
- **B:** 비용 불충족 개발 시도 **그 자체를 해당 R의 산업 기회 소비/자동 패스로 확정**하여 추가 매수·재시도 없이 다음 국가 차례로 이동. 장점 처리 단순/턴 길이 제한; 단점 E13T의 구매→확인 반복 전략 및 개발 전에 의도치 않은 실수 복구 제한.
- **C:** 비용 부족 시도 후 **정해진 1회만** 추가 원유 구매/개발 재시도 허용, 다시 실패하면 자동 패스. 장점 무한 UI 입력 통제; 단점 기존 E13T의 반복 매수·확인과 다른 신규 제한 및 특별 횟수 카운터 도입.
어떤 선택도 이미 완료한 원유 구매 G/O/U 환불, 산업 실패 원자 부분 차감, 같은 라운드 2단계 개발 성공, 업적/궁극기 산업 중 승인/배치, 정상/군사 종료 회계 규칙을 바꾸지 않는다. 사용자 추가 의견이 선택지보다 우선한다. 실험/구현 허가 아님.


---
## S16-Q-E40R A — 비용 부족 개발 입력 거절·동일 산업 차례 재시도 허용 (2026-11-23)
**CURRENT USER-SELECTED S16 DESIGN: A안 / 추가 의견 없음.** 위의 `NEXT E40R UNSELECTED` 표기는 역사 질문이며 현재 **E40R A 확정(문서 설계)**. 사용자 최신 지시와 이전 P1~P12D/E1~E32G/E33H-TX A/E34P A/E35F A/E36N A/E37U A/E38A C/E39I A 우선. E25A AG-01~06 FOR·E26I CAND-IND-02 단계 G/O/I/VP는 S16-ONLY TRIAL APPROVED, P10I +1/+1 PROVISIONAL, CAND-IND-01 미승인. 기존 공식 DEC·main·S13B 엔진·S8~S15 시험 프로필 불변.

### 재시도 규범 및 상태
1. E5O에 따라 **확정된 해당 R 행동번호 순서**의 자기 산업 차례를 시작한다. 이 차례는 선택권 확정 전까지 OPEN. 현재 산업 단계가 이미5면 다음 단계 개발 불가(제6단계 없음), 같은단계 VP 재수령 불가.
2. OPEN에서 E13T에 따라 개발/패스 확정 전 **골드→원유 반복 구매** 및 잔액 확인이 합법. 성공한 각 구매는 완결된 별도 원자로 G 차감/O 지급/U 발행을 즉시 원장에 반영한다. 원유 구매·원자 내부 인터럽트 금지; 모든 실구매는 비환불이고 산업 개발 비용/자체 산업 O 소비는 U0.
3. 개발 요청 시 E4P/E9M/E11A/시험 비용표에 따라 다음 한 단계의 **기본 G + 잔여 I 우선 사용 후 부족 I×공유50G, O**를 현재 잔액으로 **전액 사전 검사**한다. 어느 한 비용이라도 부족하면 `INDUSTRY_DEVELOPMENT_REJECTED_INSUFFICIENT` **입력 거절**만 기록한다: 개발 원자의 G/O/I/단계/VP 변화0, **아직 PASS도 SUCCESS도 아니고 산업 기회 소비0**, OPEN 상태 유지. 기존에 성공한 원유 구매·U 사건은 유지.
4. 거절 후에도 그 열린 차례에서 다시 골드→원유를 구매/확인하고 **횟수 제한을 새로 만들지 않고** 개발 요청을 재시도할 수 있다(다른 합법 자원 충족 여부는 각 시도에서 그대로 재판정). 비용 부족 원인에 G 또는 I가 포함될 경우 원유만 구매하여 해결된다고 자동 추정하지 않는다. 게임 내 다른 G/I 획득·업적 승인·궁극기 사용·일꾼 행동 등은 E39I A/E37U A로 산업 단계 신규 허용되지 않으며, 원유 구매는 G 지출로 G 부족을 악화시킬 수 있다.
5. 충분한 자원이 있을 때 **하나의 성공 원자**로 개발 G/O/I 결제·레벨 +1·그 단계 VP 1회 지급 후 `INDUSTRY_TURN_CLOSED_SUCCESS`. 또는 사용자가 명시적으로 자발적 패스를 확정하면 산업 개발 자원/단계/VP 변화0으로 `INDUSTRY_TURN_CLOSED_PASS`. 두 사건 중 하나만 발생할 수 있다. **둘 중 하나 확정 이후 동일 R 산업 차례 재진입·추가 원유 매수·새 개발/패스 요청 불가**. 후속 국가의 산업 선택 순서는 처음 확정된 E5O 그대로, VP 변화로 재배치하지 않는다.
6. 원자 거절 `REJECTED_INSUFFICIENT`와 확정된 `CLOSED_PASS`를 구분하며, 입력 거절을 자동 패스로 바꾸거나 별도의 추가 시도 횟수를 소진시킨 것으로 처리하지 않는다. 반복 요청 이벤트의 원장 재현성은 확보하되 새 UI 타이머/자동패스·횟수 상한을 임의로 신설하지 않는다. 남은 라운드 종료 전 실제 UI가 장기간 열린 경우의 대기/이탈 정책은 **별도 미정**으로 표시한다.

### 정적 검증 케이스 / 예상 불변식 (NOT RUN)
| 케이스 | 정적 기대 |
|---|---|
| 구매0, G/O/I 부족으로 개발 클릭 | 입력거절, G/O/I/VP/레벨/U 변화0, OPEN 유지 |
| 원유 구매 2회 성공→G 부족 개발거절 | 각 구매 G−/O+/U+ 유지, 개발 추가 변화0, OPEN |
| 개발거절→원유 추가 구매→성공적 개발 | 구매별 완결 ledger 유지, 산업 성공 G/O/I−/단계+1/VP 1회, CLOSED |
| 구매 완료→개발거절→명시적 패스 | 선행 구매 비환불, 개발 변화0, CLOSED_PASS |
| 개발 클릭 반복(계속 비용 부족) | 차례 OPEN, 개발 원장 중복 차감/VP 지급0; 영구 UI 대기 문제는 별도 GAP |
| 성공 후 다시 매수·개발 클릭 | 불법 재진입·2번째 VP·개발/구매0 |
| 패스 확정 후 재입장 | 불법, 자원/단계/VP/U 추가 변화0 |
| 산업 중 특수업적 승인 또는 궁극기 배치 | E39I A/E37U A에 따라 불가, 정상 ACTIONS 권한 보존 |
| 산업 성공 후 정상 DEC109 | 유지비 O 차감→유효 M→시장 U지급/동률 R6 소멸; 산업 원유 지출 U0 |
| 군사 즉시 승리 후 산업 재시도 | 산업 단계 미진입 및 정상 정산 미실행; U 소멸 |

전부 **설계 단계의 기대값·반례 목록**이며 실제 게임/시뮬레이션/독립 오라클 실행·PASS가 아니다. E20P의 4국6R 합법 정상완주·독립 G/O/I/VP/U 원장·5개 다른 R 산업성공 게이트는 그대로 미래 필수 사항이다. AG-06 R6 FOR NO_R7·보상0·투표비용환불0, AG-04/TX 연쇄·일회용 일꾼 소멸 및 정치 순위/목표/궁극기 원형 유지. 전체 DEC-001~165 축어 검증은 여전히 NEEDS CANONICAL CROSSCHECK. **PASS-DOCUMENT (E40R 정적 일관성 검토만)**, S16 실행 NOT RUN, 총감독 독립 최종 감사 준비 NOT READY.

### NEXT S16-Q-E41D — 독립 감사 이전 잔여 GAP·상충 전수분류 방식 (미선택)
핵심 목적은 다음의 미세 룰을 무한히 추가하는 대신 **현재 전체 S16 설계의 완료 여부를 객관적으로 판단**하는 것이다. H1~H11 게이트, S16 E7Q 정정, 정치/경제/군사/기술 상호작용, 카드 효과·승인 상태, E20P 미실행 가능성, 기존 DEC 축어 대조 가능/불가, UI 지연·이탈 등의 미승인 정책을 하나의 최신 상태표로 정리한 뒤 **실제 새 결정을 요구하는 GAP만** 질의한다.
- **A (추천):** 기존 S16 문서를 대상으로 **독립 감사 제출 전 종합 정적 GAP/충돌 전수분류를 우선** 수행. 각 항목을 `DOCUMENT-CLOSED / USER-DECISION-NEEDED / CANONICAL-CROSSCHECK-NEEDED / IMPLEMENTATION-OR-EXPERIMENT-GATE / HISTORICAL-ONLY`로 나누고, 실제 결정 필요 하나씩 질문. 기존 초안·미실행을 완료 또는 PASS로 소급 승격하지 않음. 장점 불필요한 반복 질문 최소화·감사 인계 품질 향상; 단점 큰 문서 작업 필요.
- **B:** 아직 미정인 **산업 차례 OPEN 상태의 이탈·시간초과·자동 패스**를 다음 세부 질문으로 먼저 확정한 뒤 통합 감사. 장점 실제 UI 교착 위험부터 해결; 단점 미완 주요 설계 충돌을 뒤늦게 발견할 수 있음.
- **C:** 현재까지 E40R A의 설계를 기반으로 **즉시 총감독 중간/최종 감사 인계 문서 제출**(NOT RUN·미정 GAP·미검증 표기를 포함) 후 감독 판단을 먼저 받음. 장점 빠른 독립 검토; 단점 전체 정본 전건 대조·시뮬레이션 미실행으로 즉시 완결/병합 승인을 요청해서는 안 됨.
어느 선택도 공식 DEC·main·엔진·기존 시험 프로필의 변경, 엔진/AI/실험 실행 또는 PR 병합을 허가하지 않는다. 사용자 추가 의견 우선.


---
## S16-Q-E41D A — 총감독 독립 감사 전 S16 전체 정적 GAP·충돌 전수분류 (2026-11-23)
**USER SELECTED A, 추가 의견 없음. DOCUMENT-ONLY STATIC AUDIT.** 현행 규칙 정본을 제정하거나 시험을 실시한 것이 아니며, 기존 역사 문구 `NEXT E41D UNSELECTED`는 E41D A 선택으로 해소. 이 섹션이 동일 문서의 예전 보류/후보/미승인 문구보다 **최신 권위**다. S16 PR #13 범위만 수정; 공식 DEC·main·기존 S8~S15 시험 프로필·엔진·AI·실험·병합 금지. 개별 시뮬레이션/독립 오라클 **NOT RUN**.

### A. 권위 및 충돌 판별 기준
- **DOCUMENT-CLOSED (DC)**: 사용자가 이미 S16 설계 절차·원자·콘텐츠 보존 방식을 선택해 문서 수준 판정 가능한 사안. 공식 DEC 확정이나 실행 PASS를 뜻하지 않음.
- **USER-DECISION-NEEDED (UD)**: 기존 선택과 정본만으로 규정되지 않은 새 사용자 정책/수치의 선택이 실제로 필요한 사안. 이미 결론 난 사안을 묻지 않음.
- **CANONICAL-CROSSCHECK-NEEDED (CC)**: 기존 정본의 축어 원문 또는 기존 엔진/시험 분기 대조만 필요한 사안. 원문 부족은 미정 규칙과 다르므로 임의 질문/임의 수치로 대체 금지.
- **IMPLEMENTATION-OR-EXPERIMENT-GATE (IE)**: 시뮬레이션·독립원장·CI·실증 밸런스 등 허가된 **미래 새 세션에서만** PASS 가능. 지금은 NOT RUN/BLOCKED 경계.
- **HISTORICAL-ONLY (HO)**: 과거 후보·질문·코드 제한·기준선; 현재 우선 규칙으로 되돌릴 수 없음. 선행 문서 표제가 'UNAPPROVED'라도 뒤의 E25A/E26I 명시 승인이 현재 S16-ONLY TRIAL AUTHORITY.
- 수치 지위: E25A 대표 안건 AG-01~06 FOR 효과·수치 및 E26I CAND-IND-02 산업 단계 전수 G/O/I/VP만 **S16-ONLY TRIAL APPROVED**(시행/실험 허가와 분리). P10I POL-M-FIX/POL-M-SCALE 각+1I는 **PROVISIONAL**이며 사용자가 '일단 초안으로 추후 밸런스 검토'를 명시함; 이 감사를 핑계로 시험/공식 확정하지 않음. CAND-IND-01 VP 4/8/15/32/90, S15 POL+6, 과거 I대체100G, Q 산업개발 최소조건/할인은 **HO**, 현행 S16 값 아님. S8의 +9VP 및 floor(P/10) 정치 반복칸은 S16에서 잠정 I칸으로 대체되지만 S8 원형 소급수정0.

### B. 전영역 정적 충돌/GAP 분류표 (사용자 결정을 새로 묻기 전)
| ID | 점검영역·정본 | 최신 판정 | 상태 및 이유·후속 작업 |
|---|---|---|---|
| G01 | 정치 P1~P12D·의장 선정 P11S/P2R·시계 투표·의장 마지막 | DC | 안건 전 P 스냅샷·동률 행동순서·투표 순서 확정. AG-06 미래 생산 P 감액 및 정보권 포함; 초기 6장은 1장 자동추첨 |
| G02 | 임시 6장/E21C/E22F/E24R/E25A | DC + IE | 6장 FOR 수치 **S16 trial-approved**, AGAINST 6장 NO_EFFECT, TIE_VOID 별도, 지출환불0, R6 AG-06 FOR NO_R7·실현0. 카드20장 초과(≥21) **AND** 검증 완료해야 단독의장 3장중1장 복귀; 7~21번째 카드의 콘텐츠 제작·검증은 **후속 확장 계획**, 6장 임시규칙의 현재 누락 결함 아님 |
| G03 | 정치 일반칸 P10I | DC + UD-FUTURE/IE | 양 칸 +1I/+1I는 현행 **잠정**(사용자 추후 밸런스 판단 지시). 신수치 임의 승인 금지; 향후 시험 승인 또는 조정은 사용자 별도 승인 필요. 지금 당장 미결정으로 재질문하지 않음 |
| G04 | 정치 VP/기존 S8·S10 콘텐츠 | DC | E34P A POL-SPECIAL 4R+ P≥80/90G/+24 1회, E35F A 최종 P순위20/12/6/0·동률 그룹 최하위, E36N A 모든 NF/NO(선택목표1), E37U A NU01~08 자기 **정상 행동 단계** 카드당1회. 합법 개별 사건으로만 지급, 군사 즉시 종료 최종정산0 |
| G05 | 연구·공용 기술 S9/TX/E33H-TX A | DC + CC/IE | AG04 모두 동시에 Rsch+2의 단일 글로벌 원자→미소유 TX >=320 첫 대상이면 현R 행동번호로 단일 선점 판정→국가별 행동순서 완결 batch/각 카드 즉시효과/추가 자격 재검사. TX 기소유자 유지, 군사 종료 TX 최종0. **AG04 이전부터 Rsch>=320인 비소유국과 소유자NULL인 비정상 과거상태**는 정본 기술 진입 불변식 정적 감사·미래 반례 대상으로 남김(무단 소급 소유권 이전 금지) |
| G06 | AG04 일회용 일꾼 E29W A | DC + IE | T2-04 R중 안건에서 신규 일꾼이 지급되면 로그+1, 행동 단계 재개0·배치0·R끝 소멸0이월. NU/산업 배치용 새 권한 없음 |
| G07 | 국가산업 E1~E12M/E26I | DC + IE | 국가별0→5·한R 최대1성공, G/O/I 현재 시험승인 단계 35/65/110/190/350 G; 1/1/2/3/4 O; 단계 I각1; VP4/8/21/46/70(총149), 750G+11O+5I. Q최소값·Q할인0(E7Q); P10I +1I 잠정, 공유 I대체50G·E9M 잔여I우선 |
| G08 | 산업 E4P/E5O/E13T/E39I/E40R | DC + UD | 개발/패스 이전 반복 실매수별 독립 G−O+U발행, 후속 패스/실패에도 구매 비환불. 비용 부족 개발요청=입력 거절/차례 OPEN/개발 변화0·무제한 재시도, 성공 개발 or 명시 패스만 CLOSED, 같은R 재진입 불가. 산업단계 특수업적 승인0(E39I), 궁극기0. **차례 OPEN 중 이탈·시간초과·진행 중단 시 누가/언제/어떻게 명시 패스 대신 닫는가**는 기존 규칙만으로 정해지지 않아 **GAP-UD-01 (차기 단일 질문)** |
| G09 | DEC072/073/075/082·S13B | DC + CC | DEC075 완료 원자 **사이** 구매·일반특수 승인, 내부 개입0은 정상 ACTIONS 경계; E13T INDUSTRY 실매수는 별도 승인 예외. DEC082는 군사 정보 즉시 갱신 UI(업적 허가 근거 아님). S13B `phase=='actions'`로 산업 원유구매/업적 승인을 판정한 것처럼 주장 금지. 전체 DEC축어 검증 여전히 미완 |
| G10 | U/DEC109/군사 | DC + CC/IE | 실매수만 U발행, 산업 O비용/AG02/NU05 직접 O는 U0; 정산 유지비→유효 M→시장소유국 우선/미소유 단독M 선두·동률이월/6R소멸. 군사 즉시승리 자기 적법 완료 경계만, 후속 안건/산업/정산 생략·U소멸. 계정별 독립 원장 미래 필수 |
| G11 | 기술·정치·산업 VP 합산/정상6R | DC + IE | 이미 지급한 업적/NU/산업 단계 VP의 최종 이중지급0; NF1/선택NO1/정치순위/TX 소유최종만 별도. N02 POL-SPECIAL24+정치1위20+NF0220+NO0625+NU0412=**조건부101VP**이지 합법 4국 완주·승률 증거가 아님. 산업149와 임의 더한 250도 **관측/달성가능 PASS 아님** |
| G12 | 역사 후보·이전 인계 E32G와 최신 E33H~E40R | HO + DC | 이전 문서에 E23S 카드미승인, E17N 산업미승인, `NEXT E34..E41 UNSELECTED`가 남아도 **결정 시점의 역사**. 최신 E25A/E26I 승인, E33H~E40R 사용자 선택, E41D A가 뒤덮음. 문서별 오래된 제목·버전의 시점 표시를 근거로 현행 승인을 강등하지 않음 |
| G13 | DEC-001~165 전건 원문/이력 | CC | `01_RULES/RULEBOOK_DRAFT`, `06_ARCHIVE/HISTORICAL_MASTERS/MASTER_HANDOFF_DEC075...`, `MASTER_HANDOFF_DEC165_S13_UPDATED`, S13B 코드·시험 매트릭스 대조 가능한 부분은 확인됨. 하지만 모든 DEC 선택의 축어 원문 GitHub 정본 미보유 구간까지 **전건 PASS 불가**. 총감독 독립 감사에 증거 범위·한계 명시 |
| G14 | 실제 플레이 검증·4대 전략 밸런스 | IE | 산업5단계 PASS-FEASIBILITY=실제 합법4국6R **정상완주≥1**, 경제전문화 국가 5개 다른R 단계 성공, G/O/I/행동/VP/U 독립 원장 완전일치. NOT RUN, 실증 경제/정치/군사/기술 승률·강건성 PASS 금지, 과거 S14.8/S15의 정치 직접 VP 결과를 S16 결과라고 주장 금지 |
| G15 | 게임 UI/턴 타임아웃·AFK | UD + IE | 사용자 E40R A의 OPEN 무제한 비용부족 재시도는 시간 경과/연결 해제 시 종결 정책을 자동 승인하지 않음. 기존 UI 공통 정책의 정본이 존재한다면 먼저 대조하여 재사용, **새 산업 단계에만 필요한 종료 규칙**이 있으면 사용자 승인 필요. E41D에서 시간 수치/자동패스 임의 도입 금지 |

### C. 중간 감사 H1~H11에 대한 현재 증거 기반 처리
| Gate | 상태 | 이유 |
|---|---|---|
| H1 권위·변경 이력 | DC + CC | E25A/E26I 시험승인 및 E33H~E41D 최신·HO 원형 분리, DEC 전건 미완 |
| H2 AG04 S9 기술/TX | DC + CC/IE | E28T/E30R/E31C/E33H-TX 우선순위 설계, 비정상 과거 TX 상태·실제 결과 확인 필요 |
| H3 AG04 T2-04 일꾼 | DC + IE | E29W 결론 문서완료, 실제 만료/사용0 테스트 미실행 |
| H4 P스냅샷·I | DC + UD-FUTURE/IE | 기본 floor(P/30), +1/+1잠정, 공유50G·잔액/만료 원장 미실험 |
| H5 임시 덱·정보권 | DC + IE | 6장 자동1장·21+AND 복귀 조건 완료, 21장 확장은 별도 콘텐츠 단계 |
| H6 FOR 지속/정산 | DC + IE | AG01~06 사건 정의 완료, 원자/지급·NO_R7 실험미실행 |
| H7 산업5단계 도달 | DC + IE | 명세·수치 승인 범위 완료, 실제 합법 정상경기 증거 전무 |
| H8 U/DEC109/군사 | DC + CC/IE | 기존 정본 메커니즘 보존, 새 S16 산업 원유 실매수 동작 미실행 |
| H9 최종 점수/NU/NF/NO | DC + IE | E34P/E35F/E36N/E37U 결론, 중복 회계 실제 확인 필요 |
| H10 4분야 전문화 승리 경쟁 | IE | S14.8/S15 이전 관측과 S16 무실행을 분리, 승률/밸런스 판단 BLOCKED |
| H11 DEC001~165 교차감사 | CC | 전체 축어 원본 미보유, 총감독 독립 대조 필요 |

### D. 결론 / 실제 후속 질문 1개
**현시점 신규 사용자 정책 결정이 필요한 선행 GAP: `GAP-UD-01 / S16-Q-E42T`: 산업 개발 차례 OPEN에서 플레이어 이탈·시간 초과·입력 중단 시 턴을 누가 언제 어떻게 닫는가.** 산업 개발 비용부족은 E40R에 의해 자동패스가 아니므로 이탈이 장기화될 수 있다. 기존 게임 공용 턴 제한 정본이 발견되면 그 동일 규칙을 재사용하고 **새 정책이 진짜 필요한 부분만** 후속 선택한다. P10I는 **사용자가 추후 밸런스 판단을 지시한 잠정 설계**이므로 지금 숫자 확정 재질문 금지. 실험 게이트(E20P)와 정본 전건대조(H11)도 일반 신규 수치 결정으로 환원 금지.

**NEXT S16-Q-E42T (UNSELECTED) — 산업 OPEN 이탈·시간초과의 기본 처리 원칙**
- **A (추천):** 향후 서버/게임의 **기존 공용 차례 시간제한·이탈 처리 정책을 우선 재사용**하고, 동일한 정책이 없거나 산업 OPEN 종료를 처리할 수 없을 때만 산업 차례 시간 초과 시 **명시적 패스와 동등한 CLOSED_PASS** 처리를 후속 독립승인된 정책 후보로 설정. 이번 선택 자체로 분·초·카운트다운·자동 패스 시행을 허가하지 않음.
- **B:** 산업 전용 별도 타이머/시간초과 자동패스 정책을 **새로 설계**. 구체 시한·복귀/재접속·서버 판정 원자는 별도 승인 없이는 미정. 정상 ACTIONS/AG/DEC109 시간 규칙 변경0.
- **C:** 산업 OPEN의 연결 이탈/시간초과 종료 정책을 **보류/감사 GAP 유지**, 지금은 E40R 성공·수동패스에 의해서만 닫히며 다음 총감독 단계에 위임. 게임 진행 교착 위험을 독립감사에 BLOCKED로 명시.
어떤 안도 E40R '비용 부족 거절은 자동패스 아님', E13T '매수 확정 비환불', E39I '산업 업적 불가'를 뒤집지 않음. 승인 범위 외 구현·실험 허가 아님.

**워크플로:** 현재 S16은 문서 정적 분류까지만 PASS-DOCUMENT, 설계 전체 완료·감독 독립 최종 감사 PASS·합법 경기 PASS를 주장하지 않는다. 총감독 독립 감사 → 승인된 문서/규칙 main 병합 → 총감독 별도 실험 지시 → 새로운 실험 세션에서 코드/오라클 검증 순서 보존.


---
## S16-Q-E42T A + 사용자 추가 의견 우선 — 게임 전 단계 공통 시간초과 처리 원칙 (2026-11-23)
**최신 사용자 선택: A안. 추가 의견 원문: “모든 게임 진행에 관련된 시간 제한은 시간 제한이 넘어가면 패스를 한다. 패스가 불가능한 일꾼놓기같은 행동 단계에서의 시간초과는 그냥 자동 진행으로 가능한 행동 1가지를 무작위로 실행시킨다.”** 추가 의견을 A 선택지의 '나중에 승인' 후보보다 **최우선 직접 반영**한다. 이것은 S16에 제안된 **게임 전체 공통 타임아웃 원칙**이며 산업에만 적용되는 예외가 아니다. 다만 정식 글로벌 DEC 제정·기존 S13B 코드/시험 프로필 갱신이 아닌 S16 문서 설계 상태다.
### 1. 정본 대조 및 이미 해결된 것
- `01_RULES/RULEBOOK_DRAFT_V0_1.md`, `00_PROJECT_CONTROL/MASTER_HANDOFF_CURRENT.md`, `06_ARCHIVE/HISTORICAL_MASTERS/MASTER_HANDOFF_DEC165_S13_UPDATED.md`, `03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py` 읽기 전용 정적 대조: **적용 가능한 게임 전체 시간초과 '패스 가능→패스, 패스 불가→무작위 합법 1행동' 정책의 명시적인 기존 정본 근거는 확인되지 않음.** 그러므로 사용자의 이번 명시적 추가 의견으로 S16 설계 공통 정책을 정의한다. S13B는 정상 행동 단계의 합법성·원자 처리 역사 구현 증거일 뿐 타이머/무작위 실행 구현 또는 실측 증거가 아니다.
- 기존 `GAP-UD-01/E42T`의 '산업 OPEN 이탈/시간초과 시 종료 방법 미정'은 **시간초과가 이미 발생했다고 가정한 이후의 처리 결과**에 한해 `DOCUMENT-CLOSED / E42T A`로 해소한다. 물리적 시간 길이·타이머 범위·시작/재시작·복귀/일시중단 정책은 별도 `USER-DECISION-NEEDED`, 구현/타임아웃 실측은 `NOT RUN`. 이탈 자체를 시간초과와 자동 동의어로 해석하거나 연결이 끊긴 순간 즉시 패스를 신설하지 않는다.
### 2. 상태 분기 — 모든 게임 진행 단계에 일관되게 적용
1. **서버가 별도로 승인된 시간제한 초과를 확인한 상황에만** 해당 현재 단계의 합법적인 **패스 선택 가능 여부**를 검사한다. 이 분기에서 패스가 실제로 합법이면 **자동 패스**를 결정하고 정상 패스와 동등한 자원/효과/소유권 결과로 단계·차례를 완료한다. 자동 패스는 사용자가 자발적 패스를 누르지 않았다는 이벤트 원인만 로그에 구분한다. 게임의 이미 종료된 상태에서는 추가 자동 동작 금지.
2. **패스가 불가능한 필수 진행 단계(대표: 일꾼 놓기)**에서는 현재 규칙/실제 상태/남은 일꾼/점유/골드·원유/선공 번호 등을 반영해 생성한 **합법 실행 가능 행동만** 후보로 삼고, 그중 **한 가지를 무작위로 선택해서 정상 행동 원자 처리**를 수행한다. 무작위 배치라도 필수 선불, 카드 사용 횟수, 예약/칸 선점, 기술 선점, 성립한 원자 완료, 군사 즉시 승리 검사, 구매/U, 정치 패널티 등 기존 규칙의 예외를 만들지 않는다. 합법 후보 수=1이면 유일한 1개 행동을 수행. 샘플 확률분포·난수 생성기·시드 저장 방식·선택에 붙는 추가 사용자 선택/조건부 결제의 위임 범위는 **현재 미승인**이며 '무작위'를 특정 확률/전략 AI 우선으로 소급 확정하지 않는다.
3. 패스할 수 없는 **다른** 필수 선택 단계도 동일한 원칙으로 '실제로 성립 가능한 선택 1개 무작위 진행'을 적용한다. 이미 결정된 단독 의장 카드 자동 추첨(E21C)이나 국가별 기술 선점 행동번호 우선(E33H)은 타임아웃 때문에 다시 추첨/재정렬하지 않는다. 투표는 현재 P8V 투표 구조상 별도의 '패스'가 이미 합법인지 정본/미래 엔진에서 확인하기 전까지 패스 선택을 발명하지 않는다. 단순 찬성·반대가 각각 유효 선택인 경우에만 적법한 필수 선택을 무작위로 정한다; 타임아웃 후 투표 G50/I 지출이 사용자의 별도 재화 사용을 자동 허락하는가 등 수동 추가 지출은 **추가 승인 필요**.
4. **합법 행동 후보가 0개이고 패스 또한 불가**한 비정상·차단 상태는 어떤 불법 행동도 강행하지 않는다. `TIMEOUT_NO_LEGAL_ACTION_BLOCKED`를 로그로 남기고 정본/시스템 안전 복구 또는 후속 사용자 결정을 요청한다. 자동 무료 자원 부여, 공용 기본칸의 점유 규칙 위반, 강제 턴 이동, 점수 조작을 창작하지 않는다. 정상적으로 각 분야 무제한 기본칸이 존재하더라도 모든 현재 상태에 적법 후보가 하나 이상 있다는 형식증명은 하지 않는다.
5. **E40R A 산업 OPEN**: 일반적인 개발 비용 부족 버튼 입력은 `REJECTED_INSUFFICIENT`로 OPEN 유지, 선행 매수 G/O/U 불변. 승인된 산업 차례 시간 제한 초과 시에만 E4P 수동 패스와 동등한 `INDUSTRY_TURN_CLOSED_PASS`를 실행한다. 이전에 완료된 E13T 원유 반복구매 G차감/O획득/U발행은 절대 환불/소멸하지 않는다(기존 DEC109 정산/종료 분기만). 산업 단계 E39I 특수 업적 승인 불가, E37U 궁극기 사용 불가를 그대로 유지한다. 산업 개발 성공 후/정상 종료 후 시간초과 이벤트로 이중 PASS를 추가하지 않는다.
6. 라운드별 `ACTIONS→AGENDA→INDUSTRY→DEC109` 원형 유지. 군사 즉시 종료 시 남은 단계·타임아웃 자동선택/정상 정산 전부 생략하고 기존 U 소멸, 이미 적법 지급된 VP 재지급/환수0. R6 AG06 FOR NO_R7 지급0·투표환불0 및 TX 소유/기술선점 등 기존 우선순위를 타임아웃 예외로 변경하지 않는다.
### 3. 정적 반례/수용 조건 (미실행)
| Case | Expected design outcome |
|---|---|
| INDUSTRY OPEN + 비용 부족 개발 요청(시간초과 전) | 거절·OPEN 유지·추가 E13T 원유매수/재시도 가능, 자동패스0 |
| INDUSTRY OPEN + 두 차례 성공 매수 이후 시간초과 | `TIMEOUT_AUTO_PASS` / `CLOSED_PASS`, 개발 G/O/I/레벨/VP 변화0, 선행 매수별 U 유지 |
| ACTIONS 일꾼1기 남음 + 시간초과 + 패스 불가 | 현재 적법한 행동 1개 자동 무작위 처리, 일꾼 차감/점유/효과 원형 |
| ACTIONS 시간초과 + 합법한 후보 1개만 | 적법한 유일 후보 처리, 새 RNG 재선정·추가 골드 생성0 |
| ACTIONS/AGENDA 시간초과 + 합법한 패스 존재 | 자동 패스; 상태 원형 처리, 새 선택지 발명0 |
| 패스 불가 + 합법 후보 0 | BLOCKED 이벤트/불법 상태 변화0, 향후 안전 복구 결정 필요 |
| TIMEOUT 후 이미 완료된 산업 차례/군사 종료 | 중복 자동 패스·자동 행동0 |
| 산업 시간초과 + 예약한 POL-SPECIAL 업적 승인 시도 | E39I A에 따라 승인 금지, 기존 ACTIONS 승인권 유지 |
| 기술·투표 단계의 무작위 처리 | 카드 소유·투표 가능범위·자원지출 승인·기존 순서 불변, 신규 결제/카드 임의 창작0 |

### 4. 최신 권위·GAP 수정
- `G15/GAP-UD-01`의 산업 OPEN 시간초과의 **결과 정책만 DOCUMENT-CLOSED**. 공통 게임 진행 시간제한 실수치(초/분), 각 단계의 측정·리셋/재접속, 의무 투표와 추가 유료표 자동구매, 자동 행동 선택의 RNG·로그 계약 및 후보0 처리 방식은 **미승인 / CANONICAL CROSSCHECK 또는 USER-DECISION-NEEDED**로 분리. 시간제한 수치는 생성하지 않는다.
- **S16 최신 보존:** 정치 P1~P12D, 산업 E1~E32G, E33H-TX A, E34P A, E35F A, E36N A, E37U A, E38A C, E39I A, E40R A, E41D A, E42T A. E25A AG-01~06 FOR / E26I CAND-IND-02 G/O/I/VP 수치 **S16-ONLY TRIAL APPROVED**, CAND-IND-01 HO, P10I +1/+1 I PROVISIONAL, E7Q Q 하드요건·할인0, 공유50G, E13T 구매별 U·DEC109, E20P 4국6R 실제 합법완주/독립 원장 미래 게이트 모두 불변.
- **PASS-DOCUMENT ONLY** = E42T A 사용자 선택의 정확한 기록·정적 원자 감사. 게임 타임아웃 코드/AI/독립 오라클/실제 4국6R **NOT RUN**, 전체 DEC-001~165 축어 대조 **NEEDS CANONICAL CROSSCHECK**, 최종 독립 감사 아직 NOT READY. official DEC/main/engine/S8-S15 trial files/PR merge prohibited. 설계 완료→총감독 독립 감사→main 병합→총감독 별도 실험 지시→새 검증 세션 유지.

### NEXT S16-Q-E43C (UNSELECTED) — 공통 시간제한의 타이머 구간·재설정 기준
E42T A가 **시간초과 이후 어떤 행동을 하는지**는 결정했지만, **어느 단위를 하나의 제한 시간으로 측정하는지**는 아직 정본/사용자 승인 없음. 초/분 수치, 기술/안건 중간 카드 선택, 이탈 시 실제 경과, 타이머 재시작 시점을 임의 생성하지 않기 위해 다음 한 가지를 결정한다.
- **A (추천):** **각 플레이어에게 입력을 요구하는 개별 결정 창마다** 공통 타이머를 시작/종료·새 선택 창에서 리셋한다. 산업 OPEN의 반복 원유매수·실패 재시도 요청은 **동일한 산업 결정 창으로 취급해 시간이 무한 리셋되지 않도록** 하고, 정상 행동/투표/기술 등 다음 독립 결정권으로 넘어갈 때만 새 타이머. 구체 시간 수치·일시정지/재접속은 후속 승인. 장점 우회/무한턴 방지, 단점 UI 선택창 정의·복합 기술 배치 경계 추가 감사.
- **B:** **한 국가의 연속 자기 차례 전체**(여러 결정·매수 포함)에 공통 타이머 하나, 단계/국가 차례 변경 때만 리셋. 장점 시간 예산 예측·간결, 단점 연쇄 기술·복합 결정이 있는 국가에 불균형/짧은 유효 입력 가능.
- **C:** 아직 타이머 구간을 결정하지 않고, E42T A의 결과 정책만 유지한 채 **시간 실수치·타이머 범위·이탈/복귀 전건**을 총감독 감사 GAP으로 묶어 처리. 장점 불필요한 수치/예외 창작 방지, 단점 구현 준비시 타임아웃 발생 조건 BLOCKED.
선택지보다 사용자 추가 의견을 우선하며 어느 안도 E42T '패스 가능 시 패스 / 불가 시 합법 1개 무작위', E40R 재시도, E13T 매수/U, E39I 업적불가를 변경하지 않는다. 이번 답변만으로 특정 초/분, 균등분포, RNG 시드, 독립 시뮬레이션 승인을 만들지 않는다.


---
## S16-Q-E43C C — 타이머 세부설계는 사람 플레이테스트 이후 최종 단계로 명시 이관 (2026-11-23)
**CURRENT USER-SELECTED S16 DESIGN / C안. 추가 의견 원문: "시간제한은 추후에 가장 마지막에 사람플레이 테스트 이후에 진행한다".** 이 문장은 C안의 일반적인 '총감독 감사 GAP으로 이관'보다 우선한다. 앞선 `NEXT E43C (UNSELECTED)`는 역사 제안이며 **E43C C 선택 완료**. 시간제한 상세설계는 **사람 플레이테스트가 실제로 끝난 이후, 게임 설계·구현/플레이테스트 흐름의 마지막 작업 단계**로 연기한다. 지금 타이머 측정 범위·시간(초/분)·각 결정창/차례 단위·리셋·재접속·일시정지·서버 타이밍·AFK 감지·RNG 분포/시드·무행동 예외를 결정하지 않는다. 사람 플레이테스트를 이번 S16에서 실행하거나 이미 완료했다고 주장하지 않는다.

### 1. E42T와 권위 분리
- **E42T A + 사용자 추가 의견은 보존·DOCUMENT-CLOSED(정책 원칙만)**: 실제로 승인된 제한 시간이 초과된 경우 **합법 패스 가능한 선택은 자동 패스**, 패스가 불가능한 필수 일꾼 놓기 등은 현재 합법 행동 후보 중 **1개 무작위 실행**. 무작위라고 해서 불법 칸 점유·자원 선불 생략·새 행동권·업적 승인·기술 중복 선점을 허가하지 않는다. 합법 후보 0개·난수/RNG·추가 유료선택 권한은 별도 미정.
- **E43C C는 타임아웃 처리 내용 변경이 아니라 구현·상세설계 일정 변경**. 이번 설계/정적 감사 및 향후 총감독 최종 감사의 **선행 필수 사용자 질문·숫자 승인 게이트에서 제외**하고 `DEFERRED-POST-HUMAN-PLAYTEST / USER-DECISION-LATER`로 분류한다. 개발 초기엔 시간 초과 이벤트 자체가 구현/발생했다고 전제할 수 없으므로, 미래 원자 기대값 로그는 '정책 조건부 / NOT RUN'으로만 유지한다.
- 기존 `G15 / GAP-UD-01`: 산업 OPEN 시간초과 **결과**는 E42T에 의해 문서상 확정. `GAP-UD-02`: 타이머 상세 및 연결 이탈 처리 **POST-HUMAN-PLAYTEST DEFERRED**, S16 설계 종료 차단 사유로 올리지 않음. `H1~H11` 중 현재 실행 미검증·정본 미대조 게이트는 각자의 상태를 유지한다. 향후 사람 플레이테스트의 착수/승인, 테스트 결과 및 실제 타이머 설계는 해당 단계의 독립 결정 필요. 과거 E40R 작성 시 '타이머 임의 신설 금지'와 모순 없음: 이번에 수치/시작조건/자동 패스를 엔진에 넣지 않는다.
- **산업 OPEN E40R A**: 비용 부족 거절=OPEN 계속·당R 합법 재시도. E13T 본인 산업 차례 반복 원유구매는 성공 매수별 G−/O+/U발행 비환불; E4P 성공개발 또는 명시 패스에서 CLOSED, 개발 원자 실패 G/O/I/레벨/VP0. E39I 산업 특수업적 승인0, E37U 궁극기 배치0. **향후 실시간 타이머가 승인되고 만료된 경우에만** E42T 결과 자동패스 정책 적용할 예정; 지금 자동 만료 시점이나 구현은 없다.
- **행동 단계**: DEC072/075 행동 전·완료 원자 사이·후 기존 일반 특수 성공 승인, S13B 행동 단계 합법성은 유지. E42T 무작위 자동 일꾼 배치 결과정의만 별도 보존하고 실제 RNG/강제 턴 생성·시뮬레이션은 하지 않는다.
- **정치/안건/산업/정산**: ACTIONS→AGENDA→INDUSTRY→DEC109, E25A AG01~06 FOR 수치 및 E26I 산업5단계 G/O/I/VP **S16-ONLY TRIAL APPROVED**, CAND-IND-01 역사 미승인, P10I +1I/+1I PROVISIONAL, E7Q 산업 Q조건/할인0, 공유50G, AG06 R6 NO_R7, AG04/TX·기술·U/군사 즉시 승리 및 정상 종결 규칙 불변.

### 2. 상태 및 검증 한계
| 항목 | E43C 이후 상태 | 이 단계에 필요한 조치 |
|---|---|---|
| E42T 시간초과 시 패스/무작위합법행동 분기 | `DOCUMENT-CLOSED` | 기본 규칙 보존, 재질문 금지 |
| E43C 타이머 구간·리셋·제한 시간·재접속 | `DEFERRED-POST-HUMAN-PLAYTEST` | 사람 플레이테스트 **이후 마지막 단계**에서만 사용자와 협의 |
| 실제 인간 플레이테스트 | `NOT RUN / FUTURE APPROVAL` | S16 문서 전용 동안 시작 금지 |
| S16 실제 4국6R·산업5단계 E20P | `NOT RUN / SEPARATE DIRECTOR ORDER` | 총감독 최종 감사·main 병합·별도 업무 지시 이후 새 세션으로 이관 |
| P10I 두 정치 일반칸 +1I/+1I | `PROVISIONAL` | 향후 밸런스 결과 전 임의 정식 승인 금지 |
| DEC-001~165 전건 원문·H1~H11 | `CANONICAL-CROSSCHECK-NEEDED` / 개별 분야 문서설계 일부 CLOSED | 총감독 독립감사 자료로 현행·역사·미정 분리 |
| PR #13 | `DRAFT / DOCUMENT ONLY / UNMERGED` | 공식 DEC·main·엔진·AI·S8~S15 시험 프로필 변경0 |

**S16 전체 권위 보존:** 정치 P1~P12D, 산업 E1~E32G, E33H-TX A, E34P A, E35F A, E36N A, E37U A, E38A C, E39I A, E40R A, E41D A, E42T A, E43C C; E25A/E26I 숫자는 S16 한정 시험승인만. 전체 DEC 축어 감사 PASS 또는 4국6R/오라클/밸런스 PASS 주장 금지. 총감독 독립 감사→승인 후 main 병합→총감독 별도 실험 지시→새 검증 세션→향후 사람 플레이테스트→그 **이후 마지막 단계 타이머 상세설계** 순서의 권한·시기 경계로 남긴다. 이 전 과정은 현재 수행하지 않음.

### NEXT S16-Q-E44H (UNSELECTED) — 최신 설계의 총감독 독립 감사 인계 자료 준비 수준
시간제한 세부 질문은 E43C C에 의해 사람 플레이테스트 이후로 연기되었으므로 E44H는 타이머 수치·RNG가 아닌 **현재 S16 문서의 총감독 독립 감사 인계 준비** 중 한 가지를 고른다.
- **A (추천):** E32G 오래된 중간감사 인계서를 **E43C 최신 전체 결정·H1~H11·G01~G15/지연GAP·E25A/E26I 시험권위·S9/S10 정본 충돌표·NOT RUN·E20P PASS-FEASIBILITY**로 최신화하는 **문서 전용 최종 독립 감사 제출 패키지** 준비. '감사 제출 준비'와 '감사 PASS/설계 완료/병합 가능'은 명백히 다름. 신규 사용자 결정이나 실험 없이 재현 가능한 경로와 위험을 감독에게 전달.
- **B:** 인계 전에 GitHub 제공 DEC 원문/S8~S13B 정본을 대상으로 **축어 대조 가능 항목 우선 확장**, 원문 미보유는 별도 `NOT VERIFIED` 후 인계서 구성. 장점 정본 추적 강화, 단점 원문 부재 부분은 완전 PASS 불가·실행 준비 연기.
- **C:** 현재 E41D 정적 GAP 상태표를 보존하고 **총감독 중간 감사 결과를 먼저 요청하는 간략 문서**를 갱신한 뒤, 독립 감사 지적에 따라 S16 보완. 장점 빨리 피드백 가능, 단점 이미 존재하는 E32G 중간 문서와 최신 E43C 간 통합 관리 필요.
어느 안도 공식 DEC·main·엔진·기존 시험 프로필 변경/실험 실행/PR 병합/사람 플레이테스트/타이머 상세 정책 선행 결정을 허가하지 않는다. 사용자 추가 의견 우선.


---
## S16-Q-E44H A — 최신 총감독 독립감사 인계 패키지 문서 준비 (2026-11-23)
**사용자 선택 A, 추가 의견 없음. DOCUMENT-ONLY / NOT RUN / NOT MERGED.** E43C까지의 최신 선택과 E25A/E26I S16-ONLY TRIAL APPROVAL을 유지하며 `S16_DIRECTOR_INTERIM_AUDIT_HANDOFF_E32G.md`에 **E44H 최신 독립감사 제출용 부록**을 추가했다. 기존 E32G 인계는 역사적 중간 스냅샷으로 남아 있고 새 E44H 부록만 현재 범위에 대한 인계 권위다.
- **인계 패키지 문서 준비 완료 ≠ 독립감사 접수/실행 ≠ 감사PASS ≠ 최종 설계 승인 ≠ merge 허가**. 이 작업에서 총감독을 실제 호출/대신 승인하지 않았음.
- 사용자 전체 선택 정치 P1~P12D·산업 E1~E32G·E33H-TX A·E34P A·E35F A·E36N A·E37U A·E38A C·E39I A·E40R A·E41D A·E42T A·E43C C·E44H A 보존. 기존 AG-01~06 FOR E25A 시험 승인, CAND-IND-02 G/O/I/VP E26I 시험 승인과 역사 미승인 CAND-IND-01, 정치 P10I 두 칸 +1I/+1I **잠정**의 상태를 섞지 않는다.
- H1~H11 독립 감독 감사표, G01~G15 정적 감사 분류, S8/S9/S10 원형 보존·정치 최종 VP/목표/NU/산업149/TX 및 군사 종료 회계, AG04/TX 동시 자격·AG06 R6 NO_R7, E13T 구매 U/산업 E40R 재시도, 기존 DEC072/075 업적과 DEC082 군사UI의 구분을 인계 부록에 기재. DEC-001~165 전건 축어 교차감사 **NOT COMPLETE**. 현재 S16 신규 실측 **NOT RUN**, E20P 적법4국6R 경제국 산업5단계 PASS-FEASIBILITY **NOT RUN**. S14.8/S15 역사 실험을 S16 균형 PASS로 환산 금지.
- E42T 시간초과 결과(합법 패스면 패스, 불가 시 적법 행동 1개 무작위)는 유지. E43C 사용자 추가 의견대로 **타이머 수치·단위·리셋·이탈/복귀 상세는 사람 플레이테스트 이후 최종 단계**로 연기하며 본 독립감사 준비/제출 게이트에서 새 타이머 질문 금지.
- 이번 작업: S16 문서·결정등록부 편집만 수행. 공식 DEC 발급·main·엔진·S8~S15 시험 프로필 변경, 실제 시뮬레이션/사람 플레이테스트/PR 병합 금지.
### NEXT S16-Q-E45S (미선택) — 작성된 독립 감사 패키지의 전달·후속 절차
- **A (추천):** 최신 인계 부록을 **총감독 독립 감사의 제출 자료로 확정**하고, 사용자에게 총감독 세션에 전달할 완성된 **감사 요청 프롬프트**를 S16 문서에 추가. 본 설계 세션은 총감독의 실제 독립 결과가 돌아오기 전까지 **새 룰·숫자·코드·실험을 진행하지 않음**. 감사 프롬프트 준비/전달과 감사 자체를 구분.
- **B:** 감사 요청 이전에 **S8/S9/S10/DEC 기존 정본의 확인 가능한 축어 대비표만 별도 작성**하여 인계 근거를 강화한 뒤 감독에게 요청. 원문 미확보 항목은 NOT VERIFIED.
- **C:** 이미 작성된 E44H 인계 부록을 그대로 보존하고, **독립 감사 요청은 사용자 후속 지시 때까지 보류**, 새로운 세부 규칙도 임의로 추가하지 않음.
어느 안도 총감독 독립 감사 PASS/공식 DEC/main 병합/엔진/기존 시험 프로필·시뮬레이션 실행 또는 시간제한 상세 설계를 승인하지 않는다. 사용자 추가 의견 최우선.


---
## S16-Q-E45S A — 총감독 독립 감사 요청 프롬프트 문서 준비 완료 (2026-11-23)
**USER-SELECTED A / 추가 의견 없음.** `S16_DIRECTOR_INTERIM_AUDIT_HANDOFF_E32G.md`의 **E45S 제출용 완성 감사 요청 프롬프트**가 최신 사용자 범위와 E44H 독립 감사 패키지를 연결한다. 기존 E32G/E33H 중간 기록과 오래된 `NEXT E45S`는 역사 스냅샷, 현행은 **E45S A 결정 완료**.
- `HANDOFF_PROMPT_READY / DIRECTOR_AUDIT_PENDING`이고 **DIRECTOR AUDIT NOT PERFORMED**, 감독의 PASS·병합 허가·실험 허가 없음. 이 설계 세션에서 사용자를 대신해 다른 총감독 대화 세션에 메시지를 실제 전송하지 않음.
- S16 P1~P12D, E1~E32G, E33H-TX A, E34P A, E35F A, E36N A, E37U A, E38A C, E39I A, E40R A, E41D A, E42T A, E43C C, E44H A, **E45S A** 보존. E25A AG-01~06 FOR 효과, E26I 산업 CAND-IND-02 단계 G/O/I/VP만 **S16-ONLY TRIAL APPROVED**. P10I +1/+1 PROVISIONAL, CAND-IND-01/구후보 HISTORICAL. S9/S10·DEC109 기존 권위, DEC001~165 축어감사 미완, E20P 4국6R PASS-FEASIBILITY **NOT RUN**.
- E42T 전체게임 시간초과 결과 패스/합법 행동 무작위 실행 원칙 보존. **E43C C의 사람 플레이테스트 이후 마지막에 타이머 상세설계** 지시 우선; 이 감사로 수치/측정 단위를 앞당겨 결정하지 않는다.
- 공식 DEC·main·엔진·기존 시험 프로필 변경/실험·사람 플레이테스트 실행/PR 병합 모두 없음.
- **NEXT S16-Q-E46R (조건부 미선택):** *총감독의 실제 독립감사 결과에서 발견된 P0/P1 충돌 또는 사용자 결정이 필요한 최우선 한 건은 무엇인가?* 감독 감사 회신을 받은 **후에만** 실증 근거로 결정 질문 하나를 만들며, 회신 전 새 설계 질문을 창작하거나 타이머 상세를 진행하지 않음. 감독이 구조적 미결정0이라고 판정하면 그 상태와 남은 CC/IE만 보고하고 별도 가상 질문 금지.


---
## E46R CURRENT AUTHORITY — AG-04 / E33H-TX A (2026-11-23)
**CURRENT USER-SELECTED S16 DESIGN.** Earlier AG-04 BLOCKED, undefined TX priority, and obsolete candidate wording in this file are **SUPERSEDED HISTORICAL**, retained for provenance, not active rules. E25A +2 is S16-ONLY TRIAL APPROVED, not implemented.

**AG-04 pre-vote public card text:** “국가 연구 지원안 — FOR: 모든 국가의 누적 연구력 동시 +2. 공통 지급 원자 완료 직후 기존 TX-01 소유권 유지; TX 미소유이고 복수 국가가 동시에 최초 적격이라면 이번 라운드 행동 순서가 앞선 국가가 TX를 먼저 단독 선점합니다. 다음으로 행동 순서가 빠른 국가부터 해당 국가의 새 기술 단계를 낮은 단계부터 모두 연속 선택합니다. 기술 1장 공용 선점 후 즉시 효과를 완결하고 연구력·상위 단계·TX 적격 여부를 재검사한 다음, 현재 국가의 합법 기술 batch가 끝나면 다음 국가로 진행합니다. 단계당 1장 및 공용 선점 제한은 유지합니다.”

**Atomic precedence:** (1) all countries research +2 simultaneously; (2) after shared grant, check TX unowned/eligible; (3) multiple first-time eligible countries: current-round action-order leader claims TX, never reassign already owned TX; (4) countries in action order, each lower eligible tier first; (5) claim exactly one legal shared card and complete its immediate effect; (6) recheck research, newly open higher tiers, TX eligibility; (7) finish current country batch before the next country. Newly unlocked higher tiers after an immediate effect remain in current country batch. Existing research and legal ownership constraints still apply.

**T2-04:** if an agenda technology grants its one-use worker, record actual +1 grant; ACTIONS already ended so no placement or use, no industry/NU placement, expire at current R end without carry. No new action phase. Military immediate victory in lawful own action ends game before AGENDA.

**Cross-reference:** S16_E46R_CURRENT_INTEGRATED_SPEC.md / S16_E46R_CANONICAL_SOURCE_AUDIT.md. Prior passages are historical and not current BLOCKED reasons. DEC-001~165 verbatim audit NOT COMPLETE; S16 implementation and experiment NOT RUN.
