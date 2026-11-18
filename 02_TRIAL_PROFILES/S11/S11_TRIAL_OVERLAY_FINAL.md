# S11 TRIAL OVERLAY FINAL — DEC-163

> **Version `S11-MPR-TRIAL-v0.6`** · S8 source original is unchanged. S9/S10 inputs remain independent. `official_promoted=false` for all S11 numeric trial values; engine/human tests NOT RUN.

## Latest layered profile

| Layer | Role | TX coefficient | Status |
|---|---|---|---|
| S8-BASE-v0.1 | base numeric input | 0.10 original | untouched trial approved |
| S9-TECH-TRIAL-v0.6 | 16 normal cards + 1 TX | 0.20 trial overlay | no S8 backfill |
| S10-NATION-TRIAL-v1.0 | N01~04/NF4/NO8/NU8 | inherits S9 0.20 | no S8/S9 backfill |
| **S11-MPR-TRIAL-v0.6** | DEC158~163 blockers & test contract | inherits S9 0.20 | additive layer, official numeric promotion false |

## S11 decisions: final compact profile

| DEC | 사용자 선택·추가 의견 | 지위 | 현행 효력 |
|---|---|---|---|
| 157 | A / 없음 | 공식 설계 절차 | 필수 차단을 B≥121→경제 업적→복합 원자→증원 A→기술 특수→인수 SKIP 순으로 개별 승인 |
| 158 | A / **121이상은 무조건 25** | S11 시험용 승인 | `C_oil(B)=25` for **모든 B≥121**. A 원형의 +7 계단은 미채택, 상한 도입 없음 |
| 159 | A / 없음 | S11 시험용 승인 | 경제 성과 `Q≥100`, 성공비 `G100+O3`, 즉시 `VP+24`, 영구 폐쇄 |
| 160 | B / 없음 | 공식 원자 처리 순서 | 기존 선불 → P 감소 먼저 → 경제 G/군사 B/연구 진척 보상; 허용 완료 경계만 끼어들기 |
| 161 | A / 없음 | S11 시험용 승인 | 증원 A 기존 임시 일꾼+2 외 직접 원유+1, U0; B는 일꾼+2만 |
| 162 | A / 없음 | 구조+S11 시험 승인 | 기술 특수 1칸 신설, **4R부터**, 연구≥155, 승인비80G, 즉시20VP·영구 폐쇄. 17개 기술 카드 원형 불변 |
| 163 | A / 없음 | S11 제한 시험 계약 | DEC075 인수 행동 **시험에 한정해 비활성**; 인수국=NULL, U 정상 처리 유지; 인수 성공 SKIP, 인수국 존재 상태 BLOCKED |

## DEC163 A policy (not a new game ability)

`market_takeover_enabled_in_mpr=false`; test `market_owner=null` across all 4 countries; do not provide a legal worker slot for takeover during MPR. `U` accrues and settles exactly as DEC109 rules with no takeover owner. In 1~5R, M tie carries U; in normal 6R unresolved tie destroys U. Military immediate termination destroys outstanding U without standard settlement. Attempt to evaluate takeover success/cost: `NOT RUN/SKIP`; hypothetical acquirer: `NOT RUN/BLOCKED`. Original DEC075 remains `[보류]`, not deleted, not resolved.

## Source integrity

- `MASTER_HANDOFF_DEC156_2026-11-17(2).md`: 387268 bytes; SHA256 `8b3e0ea2f4a99203d1e8e20ed9e6bf238ef62d922c8fde210f57e2dd91b9b7a0`
- `MPR_GAP_AND_TEST_REGISTER_S10_UPDATED(2).md`: 34904 bytes; SHA256 `3517e17490b5383ae68b1d008bde71f88b97bf7a3f28212860a94dbef7a9199e`
- `TRIAL_NUMERIC_BASELINE_V0_1(6).md`: 9880 bytes; SHA256 `4f550f6170297327720144f22289f137e7d233f048836a6c52b719d80272aaa6`
- `SHARED_TECH_CARD_CATALOG_TRIAL_V0_1(3).md`: 11374 bytes; SHA256 `b27300dfaed415c1f0851f08a0bd2df42a3fe79d555c09aaa4c826a0a7dbb270`
- `NATION_ASYMMETRY_TRIAL_CATALOG_V0_1(2).md`: 5982 bytes; SHA256 `ad89c14ba7060e7ec30ef194b5fb63f070b1d8e5ca3439737af8f316ba071bdc`
- `OBJECTIVE_AND_ULTIMATE_TRIAL_CATALOG_V0_1(2).md`: 10460 bytes; SHA256 `df3cd8d1c1a907a909da62aae5cc211270577b8e91e22792900e6ae53c077578`

## Actual experimental status

`engine_test=NOT RUN`, `manual_full_4country_6round=NOT RUN`, `monte_carlo=NOT RUN`, `human_playtest=NOT RUN`. No invented PASS metrics.

## Full prior S11 v0.5 overlay preserved below

---

[BEGIN S11 v0.5 ORIGINAL BYTES]
# S11 TRIAL OVERLAY — DEC-162 v0.5 (누적)

> 누적 시험 프로필: `S8-BASE-v0.1` (원본·TX k0.10) + `S9-TECH-TRIAL-v0.6` (TX k0.20) + `S10-NATION-TRIAL-v1.0` (N/NF/NO/NU) + `S11-MPR-TRIAL-v0.5` (DEC158~162). 원본에 덮어쓰지 않고 별도 추가하는 시험 승인 값. official_promoted=false; code_run=NOT RUN; human_play=NOT RUN.

## DEC-158 — 유지비 상위 구간
- 선택 A + 사용자 수정 `121이상은 무조건 25` (사용자 추가 의견 최우선): `B>=121 => C_oil(B)=25O`, 무조건 동일. B0~120 S8 계단표 원형 보존; B상한 없음. 원형 A +7/20B는 미채택.

## DEC-159 — 경제 성장 성과 (GAP-08)
- 사용자 선택 A, 추가 의견 없음. `ECON-SPECIAL-GROWTH`: **Q>=100**, 비용 **G100 + O3**, 성공 시 **즉시 VP+24**. 세 항목 전부 [S11 시험용 승인]으로, 공식 룰 숫자는 아님.
- 기존 공식 구조: 거래소 인수와 별개 공용 경제 특수칸1개. 정상 적법 자기 배치 때 일꾼1기를 놓아 선예약(미충족 허용), 해당 R 독점 점유. 적법한 **본인** 행동 전/후 또는 이미 승인된 원자 완료 사이에 예약국이 명시적 성공 승인 가능. 효과 도중 원자 내부/상대 차례/라운드 종료 정산에서는 승인 불가.
- 성공 원자: `verify(owned_reservation && !closed && Q>=100 && G>=100 && O>=3 && legal_self_boundary) -> debit G100,O3 exactly once -> VP+=24 exactly once -> mark closed_permanently`. 비용은 예약 배치 시점이 아닌 **성공 승인 시점**. 승인과 차감/지급/폐쇄는 나눌 수 없는 단일 성공 트랜잭션. `cost_gold_to_U=0`: 이 골드 소비는 골드→원유 구매가 아니므로 U 수수료 없음.
- 조건 미달·타국 차례·중복 신청·미예약국·폐쇄 후 시도는 성공 트랜잭션 **0변화**. 다만 이미 합법 배치된 예약 일꾼은 이 실패로 환불되거나 즉시 회수되지 않음. 미성공/미승인 예약은 **정상 R 종료** 점유정리 시 해제. 성공 업적은 이후 재개방 불가.
- 원유 3개는 현재 보유 O에서 차감. 이후 구매는 별도 구매 원자로, 국가 N01 할인/하한8, `U+=3 per purchased O`는 그 구매에만 적용. Q 임계는 **현재 영구 생산력**만 검사하며 기존 정기 생산을 소급하지 않음. 성공VP는 최종 목표(NF/NO)나 3R 중간VP를 대신하지 않고 정상 6R에 반복 정산되지 않음.
- 군사 자동 승리 조건이 먼저 충족되어 게임이 종료되면 이후 미승인 성장 업적을 강제 승인하거나 VP를 소급 지급하지 않음. 이미 합법적 원자 승인으로 받은 VP는 유지. U 미정산은 소멸하며 정상 종료와 정상6R 최종 NF/NO/TX 지급 없음.
- 완전히 새로운 원자 처리 순서를 설정하지 않는다. ECON-H-CASH G/P, MIL-M-B B/P, TECH-H G/P/Rsch의 **내부 순서는 별도 DEC로 미정**. 기술 특수칸 및 증원A 부가 보상 미정; DEC075 인수 조건 의도적 보류.

## DEC-159 상태 및 변경 이력
| ID | 선택 | 사용자 추가의견 | 승인 범위 | 버전 | 실측 |
|---|---|---|---|---|---|
| DEC-157 | A | 없음 | 단계별 결손 해결 절차 [공식] | S11 policy | NOT RUN |
| DEC-158 | A (원형 대체) | 121이상 무조건25 | B>=121 유지비25O [시험] | v0.1 | NOT RUN |
| DEC-159 | A | 없음 | 성장 업적 Q100/G100+O3/24VP [시험] | v0.2 | NOT RUN |


## DEC-160 — 복합 행동 원자 순서 [공식 처리 순서 확정, S8 시험 숫자 유지]
- 사용자 선택: **B**, 추가 의견 없음. 복합행동의 **추가 P 감소를 먼저**, 주요 보상을 뒤에 처리한다. S8 경제/군사/연구 수치를 변경하거나 신규 수치를 승인한 것은 아니다.
- 공통 사전 검사: `legal_self_turn`, 행동칸 미점유·개방, 일꾼1기 사용가능, 선불 G 충분, 기타 기존 조건. 미달시 **배치·비용·상태 모두 0변화**. 선지불은 합법적 배치를 확정할 때 처리하고 일꾼1기 배치/소비. 이후 필수 원자들은 임의로 취소·패스 불가(군사 즉시종료가 먼저 발생하면 후속 미처리 원자를 수행하지 않음).
- `ECON-H-CASH`: 무비용/배치 → `P=max(0,P-8)` → [원자 완료 경계] → `G+=pay_rate_locked_for_round(100)` → [원자 완료 경계]. 지급률은 정상100/주의50/폭동0, **해당 R 이미 고정된 지급률**이며 첫 P감소에 의해 소급 수정하지 않음. N01 할인이나 NU01 보호의 원천과 혼합하지 않는다.
- `MIL-M-B1`: `G-=55`, 일꾼 배치 → `P=max(0,P-6)` → [경계] → `B+=10; recompute C(original),M` → [경계]. `MIL-M-B2`: 동일하나 `G-=45,B+=8`. B증가 순간 원유 자동 소비 없음. 군사 승리 검사는 각 **적법 자기 원자 완료 경계**에서 기존 조건(4~6R 본인 승리칸 점유/본인 M>상대 합/본인 M≥T/본인 O≥C_oil(B))으로 실시. DEC158 시험 상위 B≥121 비용25O. 원자 사이 별도 합법 원유 구매/성장 업적 승인도 각각 단일 원자 및 완료 경계 처리.
- `TECH-H`: `G-=75`, 일꾼 배치 → `P=max(0,P-8)` → [경계] → `Rsch+=32` (오르비스 N04-P인 **연구 행동판 일반칸**이면 연구 획득 총량 `32+3=35`을 **해당 연구 획득 원자**로 처리) → `process_all_pending_unlocks_lowest_tier_first` (기술 선점/카드 효과/후속 해금 완료) → [경계]. 기술 단계 선택·선점 중간에는 독립 구매/업적 승인으로 끼어들지 않음. 기술 직접 G 보상은 정치 감액 면제, 기술 직접 O는 U=0, T2-04 추가 일꾼은 다음 자기 정상 배치차례부터.
- 허용 경계: 이미 적법하게 발생한 각각의 원자 **완료 직후 및 다음 원자 전**의 본인 합법 차례에서만 구매 및 기존 허용 수동 업적 승인. 타인 차례, 한 원자 내부, DEC109 종료 단계는 불허. 일반 폐기는 기존 행동 전/후만(원자 사이 폐기 허용으로 확대하지 않음). 수동 승인 비용/조건이 없으면 원자 0변화, 기존 점유 일꾼 미반환. 군사 자동승리는 수동 승인 아님.
- 군사 즉시종료가 중간 경계에서 발동하면 게임 상태 `ENDED_MILITARY`, 미처리 행동원자/후속 R끝/U/정상6R NF/NO/TX 최종 정산 불실행; 이미 지급한 VP 등은 보존. 평상시에는 합법적으로 시작한 복합행동의 나머지 필수원자를 완료함.
- DEC159 경제 성장 Q≥100, 성공비용 G100+O3, VP+24 승인 원자는 결합하지 않고 기존 자기 적법 경계에서 **별도 1회성 거래**로 실행. 성공비용은 구매가 아니므로 U0; 원유변동 이후 원본 C/M 재평가.
- NOT RUN: 모든 검산은 입력/기대값 문서, 실제 엔진/수기 4국 완주/사람 플레이 실행 0. DEC075 거래소 인수 성공 보류, 증원A 추가 자원 및 기술 특수칸은 미정/BLOCKED.

## S11 결정 로그 추가
| DEC | 선택/의견 | 승인 범위 | 버전 | 공식 수치 승격 | 테스트 |
|---|---|---|---|---|---|
| 160 | B/없음 | 복합효과 P 선감소 후 보상 순서·원자 경계 **처리 규칙** 확정, 기존 S8 값 그대로 | S11-MPR-TRIAL-v0.3 | false | NOT RUN |


## DEC-161 — 증원 A 부가 원유 1 [S11 신규 시험용 승인]
- 사용자 직접 결정: **A안**, 추가 의견 **없음**. 증원 A에 일꾼 1기 배치 → 해당 라운드 임시 일꾼 2기 지급(기존 공식 구조) **및 원유 O+=1 직접 지급**(신규 S11 시험용 승인). 증원 B는 기존 임시 일꾼 +2만, 신규 부가 보상 없음.
- 원유 +1은 골드로 구매한 것이 아니므로 G 지출=0, U 신규 발행=0. 정기/경제 일반 골드 지급이 아니므로 정치 지급률 적용 대상 아님. 미채택 B안(+20G), C안(+10G+1O)에 대한 골드 감액 귀속은 새로운 전역 규칙을 만들지 않는 한 현행 결정에서 확정하지 않음.
- 시험 이벤트 명세: 합법 자기 배치·A 비점유·일꾼 1기 소지 검사 → 해당 일꾼 1기 배치/소모·A 점유 → 기존 W_temp +=2 → 신규 O+=1 → 원본 O 조건의 C 및 최종 M 재평가 → 해당 완결 경계에서 군사 즉시승리 조건 검사. 두 효과를 같은 배치의 필수 결과로 보고 임의로 원유 수령 거부/별도 증원 선택 불가. +2 일꾼을 즉시 연속 배치하지 않음; 정상적인 다음 자기 배치 차례부터 사용. **W/O 세부 효과 사이의 구매·수동 업적 승인 허용 여부는 DEC-075/082의 기존 합법 원자 완료 경계 원칙에서만 판단하며, 승인되지 않은 새 끼어들기 슬롯을 만들지 않는다.**
- 실패(선점된 A, 자기 차례 아님, 일꾼 없음 등): **전체 상태 0변화**. 이미 적법하게 성공한 배치 후 임의 취소/회수/재보상 없음. A/B 각 R 1회 점유, 동일 플레이어 두 칸 점유 가능; A와 B 모두 이용하면 기본 일꾼4에서 총 임시 +4, 배치 2개 소비 → **총 배치8회**(타 추가 일꾼 제외), A의 원유+1은 1회만 지급. R 종료 미사용 임시 일꾼 소멸·칸 점유 해제, 지급한 원유 자체는 통상의 보유 자원으로 유지(유지비 지출 시 차감). 다음 R A 재개방 때 새 적법 선점하면 해당 R +1O 새로 지급 가능; R초 자동 지급 아님.
- T2-04의 유일 기술 일꾼 1기 역시 다음 자기 적법 차례에 A/B 또는 미사용 NU에 배치 가능. NU는 국가당 2장·각 게임1회·일꾼1 소비·자원비용0. 기술 일꾼/증원 일꾼 어느 쪽도 행동 순서 우회·기술 반복 생성 없음.
- N03-C: 원본 O가 7→8이면 C+6 활성, 8→9이면 유지; 원유 구매 U와 구별. B>=121 시험 유지비25O 고정(DEC-158), ECON-SPECIAL-GROWTH Q>=100 / 지불 G100+O3 / 성공 VP+24 (DEC-159), DEC-160 복합 P 선감소→보상 규칙 모두 불변.
- 해당 신규 수치 및 이벤트는 **[시험용 승인]**. 기존 공식 구조와 구분하며 공식 수치 승격 false. 기술 특수칸 미정, 거래소 인수 성공요건 DEC075 의도적 보류, 코드/실게임/인간 플레이 NOT RUN.

| 결정 | 사용자 | 상태 | 프로필 | 실측 |
|---|---|---|---|---|
| DEC-161 | A/추가 의견 없음 | 증원 A 추가 O+1 시험용 승인; 기존 A/B Wtemp+2 공식 불변 | `S11-MPR-TRIAL-v0.4` | NOT RUN |


## DEC-162 — 기술 특수 성과 1칸 [구조·시험 수치 구분]
- 사용자 선택 **A**, 추가 의견 **없음**. `TECH-SPECIAL-INNOVATION` 별도의 **공용 기술 특수 업적칸 1개 도입** 및 일반 특수칸의 자기 배치 예약·자기 적법 경계 수동 승인·게임 전체 첫 성공 후 영구 폐쇄 구조를 승인. **S11 시험용 수치**: **4R부터 개방**, `Rsch >= 155`, 성공 시 **G 80 지불**, 즉시 **VP +20**. 정식 수치로 승격하지 않는다.
- 적법한 자기 배치 차례(4R~6R), 사용 가능 일꾼1 및 개방·미점유·미폐쇄 조건 검사→일꾼1 배치 및 점유. `Rsch<155`여도 선예약 가능. `Rsch`는 누적 비소모이며 성공 조건 검사에서 소모하지 않는다.
- 수동 성공 원자: 예약 소유국, 현재 자기 적법한 행동 전·후 또는 허용된 개별 원자 **완료 경계**, 현재 `Rsch>=155`, `G>=80`, 미폐쇄이면 → **G-=80 → VP+=20 → 영구폐쇄**를 단일 성공 트랜잭션으로 기록. 비용은 예약 시가 아니라 **성공 승인 시** 차감, 정치 골드 감액 대상 지급원천이 아니라 **지출**이며 구매가 아니므로 **U+=0**. 실패 시 해당 승인 원자는 0변화, 기존 성공한 예약 배치는 환불되지 않음.
- `Rsch=155` 달성만으로 자동 성공 또는 즉시 업적 VP 지급 없음. 업적 성공 자체로 새 연구력·새 기술 카드를 생성하지 않음. 일반 기술 16장+TX 1장은 그대로, 선점·해금은 연구력 증가의 기존 처리와 독립.
- 정상 라운드 종료 시 미성공 예약 해제, 다음 허용 R에 칸 재예약 가능(성공 영구폐쇄는 예외). `R<4`의 배치는 부적법·0변화. 이미 획득한 업적 VP는 군사 즉시 종료 시 유지, 미승인 예약은 0VP; 정상 6R 최종 NF/NO/TX와 별개로 즉시 1회 지급하고 중복 최종 지급 금지.
- 군사 승리 원래 조건 4~6R 자기 군사특수 점유·M엄격합계초과·T 충족·`O>=C_oil(B)` 검사. Rsch나 본 업적은 그 조건의 대체가 아니며 군사 자동종료면 아직 미처리 업적 승인·정상R끝/6R 최종VP 없음.
- 누적 시험 승인: DEC158 B>=121 원유유지비25O(상한 아님); DEC159 경제 성장 Q>=100, 비용 G100+O3, 즉시24VP; DEC161 증원A 임시일꾼+2와 O+1(U0), B는 임시일꾼+2만. DEC160 복합 P선감소→보상 원자순서 **공식**. S8 k0.10 원본 보존, S9 TX 시험 k0.20, S10 N4/NF4/NO8/NU8 보존.
- DEC075 거래소 영구 인수 요건 및 비용 의도적 보류; 기술 특수 업적은 거래소 인수와 무관. 실제 엔진/4국6R/인간 플레이 및 아래 기대 상태 테스트 모두 **NOT RUN**. `official_numeric_promotion=false`.

| 결정 | 선택 및 의견 | 승인 구분 | 프로필 | 실제 시험 |
|---|---|---|---|---|
| DEC-162 | A / 없음 | 기술 특수 1칸 도입의 구조 승인 + 4R/Rsch155/G80/VP20 **S11 시험 승인** | `S11-MPR-TRIAL-v0.5` | NOT RUN |

[END S11 v0.5 ORIGINAL BYTES]
