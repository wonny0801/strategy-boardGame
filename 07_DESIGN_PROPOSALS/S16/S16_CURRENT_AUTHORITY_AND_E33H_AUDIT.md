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
