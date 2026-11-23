# S16-Q-E32G C — 총감독 중간 감사 요청서 / S16 설계 인계
작성일: 2026-11-23
대상 저장소: `wonny0801/strategy-boardGame`
대상: Draft PR #13 `design/S16-politics-industry-rework`
기준: S16-Q-E31C A까지의 사용자 선택, E32G **C(추가 의견 없음)**
**지위: 총감독 검토를 요청하는 중간 인계서. 총감독이 실제로 독립 감사를 끝냈다는 의미가 아님.**
**금지: PR 병합, 공식 DEC 제정·수정, main 변경, 엔진·AI·기존 S8~S15 시험 프로필 변경, 신규 실제 테스트·시뮬레이션.**
**실험 상태: S16 NOT RUN.**

## A. 감사 요청 배경
S14.8~S15에서 정치 일반칸의 반복 직접 VP 수급 우위와 경제 전문화의 승리 경쟁력 문제가 확인되어, 단순 숫자 재조정보다 경제·정치 **메커니즘 구조**의 개편을 S16 설계 제안으로 진행했다. 개편 대상은 (1) 지지율/의장/안건/영향력 투표라는 정치 운영, (2) 5단계 국가산업 개발과 비용·VP, (3) AG-04 동시 기술 선택과 기존 연구·기술 시스템, (4) 산업 원유 구매/U/DEC109와 군사 정상·즉시 종료 경계이다.
사용자 E32G **C**는 전체 누락 결정을 임의 완료하거나 즉시 실험하는 대신 **총감독 중간 감사에 먼저 회부**하는 선택이다. 이 문서는 **설계 완료 선언/병합 승인 요청이 아니다**. 독립 감독의 확인 후 발견된 부족 사항은 S16 설계로 돌아와 사용자 승인을 받는다.

## B. 감사 범위와 근거 문서
- `07_DESIGN_PROPOSALS/S16/UNAPPROVED_DECISION_REGISTER.md` — P1~P12D, E1~E31C 사용자 선택의 누적 기록. 구 제안/초안과 최신 권위는 구분.
- `POLITICAL_LEADERSHIP_DESIGN.md`, `POLITICAL_AGENDA_SIX_CARD_TEMPORARY_OVERLAY_E21C.md`, `POLITICAL_AGENDA_SIX_FOR_NUMERIC_CANDIDATE_E23S.md` — 정치, 덱, 안건 효과.
- `NATIONAL_INDUSTRY_DESIGN.md`, `NATIONAL_INDUSTRY_NUMERIC_CANDIDATE_V0_1.md`, `NATIONAL_INDUSTRY_NUMERIC_CANDIDATE_V0_2.md`, `S16_INTEGRATED_TRIAL_NUMERICS_APPROVAL_E26I.md` — 산업 경계/수치 권위.
- `S16_INTEGRATED_TRANSITION_ORACLE_SPEC_E27X.md`, `INDUSTRY_REACHABILITY_FIRST_GATE_E19G.md`, `PROTOTYPE_TEST_PLAN.md`, `DEC_IMPACT_AUDIT.md`, `FOUR_STRATEGY_VICTORY_PATHS.md` — 사전 상태전이·독립 오라클·전문 전략 영향.
- 과거 S8~S15 기록과 `main`의 공식 DEC는 별도 정본이며, 현재 인계서가 DEC-001~165 전체 축어 텍스트를 독립 검토했다는 주장은 하지 않는다. **총감독이 최신 정본과 추후 교차감사해야 할 사항**.

## C. 최신 결정/승인 상태 (중요: 설계 선택 ≠ 공식 DEC / 수치 시험승인 ≠ 구현 권한)
| 범위 | 현재 현행 상태 | 경계 |
|---|---|---|
| 정치 S16-Q-P1~P12D | 사용자 선택 S16 설계 | 아직 공식 DEC/코드 아님; 역사 초안 중 단독 정책 방식은 superseded |
| 경제 S16-Q-E1~E24R | 사용자 선택 S16 설계 | 산업 단계, U, 안건 경계 등 누적 |
| E25A A | AG-01~06 FOR **S16 전용 수치 시험승인** | 공식 카드/엔진 프로필 미적용 |
| E26I A | CAND-IND-02 **기본 G/O/I/VP 전단계 S16 전용 시험승인** | 공식 밸런스 승인 아님 |
| CAND-IND-01 | 역사상 미승인 후보 | VP 4/8/15/32/90 보존·현행 S16 시험 프로필 아님 |
| 정치 P10I 두 중간 정치칸 +1I/+1I | 잠정 설계값 | E25A·E26I처럼 명시 승인된 시험 수치와 구별 |
| E27X A | 문서 통합 명세 및 **감사→정본화/병합→별도 실험 세션** 의존관계 | 구현/실행 승인 아님 |
| E28T B / E29W A / E30R A / E31C A | 사용자 선택 AG-04 경계 | 공용선점·실제 기술 카탈로그 정본 대조 필요 |
| E32G C | **총감독 중간 감사 인계** 선택 | 설계 완료 선언 아님, PR Draft 유지 |

### C1. AG-01~06 FOR 수치 (S16 시험 전용)
| 카드 | FOR 효과/시점 | 원장 경계 |
|---|---|---|
| AG-01 국가산업 진흥안 | 해당 R 모든 국가 산업 **기본 G−20G(하한0)** | 영향력 부족 G대체 및 원유 실제 구매비는 감액 대상 아님; U 신규0 |
| AG-02 에너지 공급 안정안 | 모든 국가 원유 +1 | 직접 보상, 구매 아님, U 신규0 |
| AG-03 민생 안정 지원안 | 모든 국가 지지율 +10%p(상한100) | 이후 아직 미실행 정산만 영향, 과거 생산/정산 소급0 |
| AG-04 국가 연구 지원안 | 모든 국가 누적 연구력 +2 | E27X~E31C의 공개 우선순위/기술 선택/즉시효과 기준 |
| AG-05 국방 예산 조정안 | 해당 R 군사 원유 유지비 요구량 −1(하한0) | DEC109 원유 유지비 단계 한정 |
| AG-06 국제 무역 협력안 | **다음** R 정기생산 기본 G+10G | 기존 정치 골드 감액/반올림; R6 FOR→NO_R7→지급0·환불0 |

AG-06의 R6 FOR는 정상 의결/미실현 `reason=NO_R7`; `TIE_VOID` 또는 `AGAINST/NO_EFFECT`로 기록하지 않는다. **6장 모두 AGAINST=NO_EFFECT**, 투표 소모 I/G50 환불0, 동률(0:0 포함)은 별도 `TIE_VOID`.
임시 E21C 검증 카드 6장, 의장 단독/동률 모두 카드 1장 자동추첨 후 전원 공개·투표. **검증 완료 AND 카드수>20(≥21)** 두 조건 충족 시에만 기존 단독의장 3장 중1장 선택으로 복귀; 정확히20장 또는 검증 미완료는 복귀하지 않는다.

### C2. 국가산업 CAND-IND-02 S16 시험 전용
| 단계 | 기본G | O | I | 지급 VP |
|---|---:|---:|---:|---:|
| 1 | 35 | 1 | 1 | 4 |
| 2 | 65 | 1 | 1 | 8 |
| 3 | 110 | 2 | 1 | 21 |
| 4 | 190 | 3 | 1 | 46 |
| 5 | 350 | 4 | 1 | 70 |
| **합계** | **750** | **11** | **5** | **149** |
각 국가는 라운드당 최대1단계 성공, 5개 서로 다른 R에 5단계 달성 가능성 검증. 산업 기본G 이외 실제 원유 구매 G, 부족 영향력 50G/1I의 대체지불을 별도 계산해야 한다. 보유 I 우선소모 후 부족분50G 대체; 투표용 추가표도 공유50G. 실제 G→O 구매 원자에서만 U를 신규 발행하며 구매를 여러 번 했으면 매번 G/O/U 독립 확정. 선행 구매는 나중 산업 개발 실패/패스에도 환불하지 않음. E7Q A에 따라 생산력 Q 최소 자격 조건과 Q 비용 할인은 모두 없다. 선행 산업 단계와 G/O/I 충족이 개발 요건이다.

## D. 현재 통합 상태 전이 (문서 설계)
1. 라운드 시작: 기존 생산/정치 감액과 유효한 AG-06 다음 R 생산 예약 적용 → 행동번호 선택 → 일꾼 준비. 기존 DEC132·133과 대조.
2. 4국 일꾼 행동 단계: 배치 선점/허용 원자 사이 거래/군사 자기 적법 행동 즉시승리 검사를 기존 규칙으로 처리. 군사 즉시승리 시 안건/산업/정상 DEC109 강행 금지, 미정산 U 소멸.
3. 안건 단계: 자연 지지율 감소 **이전** P 스냅샷으로 의장 판정, P 공동최고 시 해당R **행동순서 더 늦은 국가** 우선. 안건 공개 후 의장의 왼쪽부터 시계방향, 의장 마지막 투표. 0표 찬/반 유효, 지지율 30%p당 기본 I, 정치칸 보유 I와 골드50/표 추가행사, 표 소모 전액 비환불/라운드말 소멸. E21C 임시 안건 1장 자동추첨. 찬반 결과별 원장 기록.
4. 안건 효과: FOR만 AG 시험 카드 효과를 해당 이벤트에서 적용. AG-04는 E28T B/E30R A/E31C A에 따라 한 국가의 기술 단계 처리 batch를 **먼저 완결**하고 다음 행동순서 국가로 진행; 기술 1장 선점→즉시 효과 완료→연구 단계 재판정, 새 단계가 합법 해제되면 현재 국가 batch에 포함. 선택 순서 문구는 카드/표결 전 공개.
5. E29W: 안건에서 일회용 일꾼 지급 기술을 선택하면 일꾼 +1 지급 사건 기록. 행동단계 이미 종료했으므로 배치0·R 종료 소멸·다음R 이월0.
6. 산업 단계: E5O 현 R 행동번호 순, 자기 차례의 합법 반복 원유 구매별 G/O/U 확정 → 조건/산업 G/O/I 검증 → 성공시 개발1단계/VP1회. 실패·패스 개발 원자는 변동0, 선행 독립 구매 원자는 복구 안 함.
7. DEC109 기존 정산: 원유 유지비(AG-05 −1 가능) → 유효 M 재평가 → 거래소 인수국 우선 U 수령, 없으면 유효군사력 단독1위 수령, 공동1위 이월, 6R 잔여 U 소멸 → 기존 정치 자연감소/주의·폭동/VP·종료 원형. 안건 지속효과는 다음R 안건 시작 전에 만료하며 R6 미래 지급 신설 금지.

## E. 총감독에게 요청할 독립 감사 및 위험 분류
아래는 **감사 요청 항목**이며 '이미 불일치로 판정'한 결과가 아니다.

| 우선 | 검토 주제 | 현재 위험·필요 증거 | 제안 분류 |
|---|---|---|---|
| H1 | 공식 DEC/시험 승인/과거 후보 분리 | P1~P12D·E1~E31C 최신 선택과 역사형 문서의 구 문구, 공식 정본 교차감사 | 정본 대조 필요 |
| H2 | AG-04 기술 카탈로그 | 다국 동시 +2, 행동순서 우선 국가 batch, 단계별 1개/공용 선점, E30R 즉시처리와 E31C 연쇄 자격의 기존 기술 규칙 호환성 | 정본 대조 필요 / 불명확하면 설계 환류 |
| H3 | AG-04 1회용 일꾼 | 지급 이력은 남고 행동 종료로 배치0·R말 소멸; 기술 소유/사용 횟수 유지 | 오라클 필요(현재 NOT RUN) |
| H4 | 정치 영향력 수치·생성 스냅샷 | 30%p당 기본 영향력, 정치중간칸 +1I/+1I 잠정 상태와 50G 공유, 소모/이월/라운드말 만료 원장 | 승인 상태/정본 대조 |
| H5 | 안건 덱·정보권 | 6장 단독 의장 포함 1장 자동추첨, 6장 AGAINST NO_EFFECT, 버림/재셔플, 복귀 AND 카드≥21. 잠정/정식 카드 구분 | 설계 누락/정본 대조 |
| H6 | 안건 지속·정산 | AG-01 현R 산업 감액, AG-03 P 변화 및 DEC109 지지율 자연감소 전후, AG-05 O 유지비, AG-06 R6 공백 | 이벤트별 시점 대조 |
| H7 | 산업5단계 합법 경로 | 750G+실구매O+부족I대체G, 5개 서로 다른R, 경제Q 직접 자격 배제(E7Q), 경제·군사 경쟁/정치 감액 | 향후 도달 증거 필요 |
| H8 | U/DEC109/군사 종료 | 실매수만 U발행, 유지비 후 M 재평가, 인수자 우선, 무소유 단독/동률/6R잔여 소멸, 군사 자기 적법 턴 즉시종료 U소멸 | 정본 대조/독립원장 |
| H9 | 정상 점수·목표/궁극기 | 산업 VP와 기존 경제/정치/군사/연구 VP, 목표·업적 중복 지급, 6R 최종/군사 즉시종료 점수 경계 | 정본 대조 및 설계 충돌 확인 |
| H10 | 4분야 경쟁 목적 | S14.8/S15의 역사적 관측과 S16 신설 프로필 결과를 단순 가산/비교하지 않기 | 추후 실험 계획 |
| H11 | DEC-001~165 전체 이력 | 축어 원문 전건 대조를 본 인계서에서 완료하지 않았음 | 총감독 공식 교차감사 요청 |

**미확정 항목에 임의 수치를 넣거나, 설계 옵션을 자동 결정하지 말 것.** 총감독은 항목별 `PASS-DOCUMENT / NEEDS-USER-DECISION / NEEDS-CANONICAL-CROSSCHECK / BLOCKED / NOT RUN` 등 근거 있는 판정을 권고. 특히 설계 선택에 대한 '승인'과 실제 동작/밸런스의 실증 PASS를 혼동하면 안 된다.

## F. 추후 검증의 완료조건 (지금은 NOT RUN)
E19G A / E20P A 첫 시험 게이트는 **실제 합법 4국6R 정상 완주 ≥1경기**에서 **경제 전문 국가가 서로 다른 5개R에서 단계1→5를 성공**하고 독립 G/O/I·행동·VP·U 원장 및 종료 상태가 전건 일치하면 `PASS-FEASIBILITY`라는 **존재 증명만** 가능하다. 이것으로 승률/경제 밸런스 PASS 주장 금지.
`NOT OBSERVED`(유효 정상경기에서 단계5 미관측), `FAIL-RULE`(불변식 위반), `CENSORED-MILITARY`(즉시종료), `BLOCKED`(미정·미구현), `NOT RUN`을 정확히 구분한다. AG-06 R6 FOR/NO_R7은 설계상 의도된 미실현이며 자동 FAIL 처리하지 않는다.

## G. 필수 작업 순서 및 이번 E32G 한계
1. 이번 보고서로 **총감독 중간 감사 요청**. 감독 판단과 수정/보완 지시를 기다리는 **인계 상태**이며 'S16 설계 완료' 선언 아님.
2. 총감독이 미해결 항목을 제시하면 **S16 설계 세션으로 환류**해 질문별 사용자 결정을 받아 문서 갱신. 이전 사용자 선택과 충돌 시 최신 명시적 사용자 결정 우선.
3. 설계가 충분히 정립되었다고 별도 확인한 후 **총감독의 독립 최종 감사**, 필요한 사용자 승인 및 규칙 정본화 완료.
4. 변경 권한·절차에 따라 **새 규칙·메커니즘을 main에 병합 완료했음을 확인**. 이 Draft PR을 이번 선택만으로 바로 병합하지 않음.
5. **총감독이 신규 실험 업무 범위·PASS 게이트를 별도 지시**, 그 후 **새로운 실험 세션**에서 구현·재현·테스트. 이번 S16 설계 세션에서 엔진 구현/시뮬레이션 금지.

## H. 총감독에게 요청할 답변 형식
- A. S16 최신 사용자 결정·시험 승인 경계 및 문서 정본 교차감사 결과
- B. H1~H11 각 항목의 근거/문서 경로, PASS/NEEDS-USER-DECISION/NEEDS-CANONICAL-CROSSCHECK/BLOCKED 판정
- C. 우선 수정이 필요한 충돌/누락과 사용자에게 물어야 할 결정 목록(우선순위, 권고안 및 위험)
- D. `S16 설계 재개` 또는 `추가 설계 보완 불필요`에 대한 중간 감사 판단; **이것을 자동 병합/실험 허가로 취급하지 않음**
- E. S16 다음 세션의 단일 핵심 과제와 사용자용 시작 프롬프트

## I. 다음 질문 (미선택) — S16-Q-E33H
**총감독의 중간 감사 결과를 받은 뒤 누락·충돌 사항을 처리하는 우선 방식**을 선택한다.
- A(추천): **총감독이 증거와 함께 제시한 미해결 설계 항목을 위험 순으로 S16에 환류**, 사용자 결정별로 하나씩 처리. 단순 정본 문서 링크/표기 오류는 별도 사용자 결정 없이 증거에 맞게 정정하되 기존 사용자 승인 수치는 변경하지 않음.
- B: 총감독 회신 뒤 **AG-04와 산업 5단계의 교차영향부터** 집중 보완하고 나머지 GAP 순차 처리. 작업 집중에는 유리하나 다른 고위험 충돌을 뒤로 미룰 수 있음.
- C: 총감독 지적 내용을 바로 수정하지 않고, **전체 충돌 표와 변경 전/후 영향부터 문서화**해 사용자가 보완 우선순위를 고른 다음 설계 재개.
이 질문은 감사 결과가 아직 없는 **후속 절차 결정**일 뿐, 감독 판정이나 새 설계 내용 승인·main 병합·실험 허가가 아니다.


---
# S16-Q-E44H A — 총감독 독립 최종 감사 제출용 최신 인계 패키지 (2026-11-23)
**문서 준비 상태: HANDOFF DOCUMENT READY FOR INDEPENDENT DIRECTOR REVIEW.**
**독립 감사 수행 상태: NOT REVIEWED / NOT APPROVED.** 이는 위의 E32G **중간** 감사 요청서와 구별되는 **최신 추가 섹션**이다. E32G의 당시 기록(기준 E31C까지)을 역사 원형으로 남기되 그 뒤 E33H-TX A~E43C C가 현재 권위이며, **E44H A는 인계서 작성 승인만** 의미한다. 공식 DEC 승격, 정식 룰북 확정, 타이머 설계, PR 병합, 엔진 변경, 시뮬레이션, 사람 플레이테스트 승인 아님.

## 1. 감사 범위와 보존할 절대 경계
- 저장소 `wonny0801/strategy-boardGame`, **Draft PR #13**, 브랜치 `design/S16-politics-industry-rework`의 `07_DESIGN_PROPOSALS/S16/` 문서. 독립 감사자는 자신의 작업 시 최신 PR HEAD와 main·정본 커밋을 새로 조회해야 하며 **본 문서를 만들었다는 이유로 합병/승인하면 안 된다**.
- 정치 P1~P12D 전부, 산업 E1~E32G 전부, E33H-TX **A**, E34P **A**, E35F **A**, E36N **A**, E37U **A**, E38A **C**, E39I **A**(+산업은 행동 종료 후이므로 업적 승인 불가), E40R **A**, E41D **A**, E42T **A**(+전체 게임시간초과 패스가능→패스/불가→적법 행동 1종 무작위), E43C **C**(+타이머 세부설계는 **사람 플레이테스트 완료 이후 가장 마지막**). E44H **A**는 최종 감사 자료 작성. 이후 선택이 이전 후보보다 우선하고 각 사용자 추가 의견이 기본 선택지보다 우선.
- 기존 공식 DEC 및 S8/S9/S10/S11~S15 시험 정본 보존, 새 정치/산업 제안은 **S16 설계**이며 `main` 기준 프로필로 소급 승격 금지. E25A의 6장 AG FOR 효과/수치 및 E26I의 산업 CAND-IND-02 전단계 비용/VP만 **S16-ONLY TRIAL APPROVED**, 실제 엔진 적용/시험 실행 **별도 총감독 지시 전 불허**. CAND-IND-01의 이전 VP [4,8,15,32,90], 과거 영향력100G/표, 폐기된 산업 Q강제 자격·Q할인은 **HISTORICAL**, P10I 정치중간칸 +1I/+1I는 **PROVISIONAL**로만 유지. S15 정치 반복칸9→6 VP 변경은 별도 미승인 시험 후보로 유지.
- 시작점수/국가/목표/궁극기/군사/기술·TX/거래소/원유 유지비·DEC109는 기존 정본의 **적용 범위 내** 원형 유지. DEC-001~165 개별 선택 축어 원본 전체에 대한 교차 대조는 **완료되지 않았으므로 H11 PASS 금지**.

## 2. 게임 통합 상태 전이 및 반드시 지킬 불변식
`ROUND_START (정기생산/기존 정치감액 → 행동번호 선택 → 기본 일꾼 준비) → ACTIONS (4국 합법 일꾼 배치, 거래/일반 특수업적 승인 및 NU 정상 행동 창, 군사 자기 적법 완료 경계에서만 즉시 승리 검사) → AGENDA (지지율 자연감소 전 P스냅샷, 의장, 단일 카드 공개·찬반투표/영향력소비, FOR/TIE_VOID/AGAINST 분기, AG04 기술/일회용일꾼 처리) → INDUSTRY (확정 행동번호 순 각국 한 번 개발/패스, 개발 확정 전 반복 원유 실구매, 산업 업적/NU 배치 불가) → DEC109 (원유 유지비→유효 M 재평가→U 수령권 지급/이월/6R 소멸→정치 자연감소 및 정산/상태/VP) → (6R NORMAL_FINAL: 각 목표/정치순위/TX 최종 VP 한 번씩)`.
기존 DEC109 세부 원자 순서는 정본 대조가 우선이며 위 요약을 정본의 빈 세부 우선순위를 창작하는 명령으로 해석하지 않는다. 군사 즉시 승리가 자기 적법 행동 완료 시점에 발생하면 이후 안건/산업/정상 DEC109/최종VP는 **NOT EXECUTED**, 미정산U 소멸. 이미 합법 지급된 즉시 VP 소급취소 없음.

### 정치 임시 덱·투표
- P11S 안건 진입 시 P스냅샷/기본 영향력 `floor(P/30)`, 지지율 동률 시 현R 행동번호 기준 의장 우선순위, 의장 왼쪽 시계 투표 후 의장 마지막; 정치 중간칸 POL-M-FIX/POL-M-SCALE의 +1/+1I는 **잠정**, 종전 직접 반복 VP 동시지급 금지.
- 카드 카탈로그 현재 대표6장 AG-01~06; 단독/공동 의장 관계없이 **1장 임의 추첨·전원 공개**(통과 자동확정 아님). 6장 모두 `AGAINST=NO_EFFECT`, 득표 동률(0:0 포함) `TIE_VOID`, 찬성 `FOR`, I 및 50G/추가표 지출 환불0. 카드20장 **초과(최소21)** AND 해당 검증 **완료** 시에만 원래 단독의장 3장 중1장 선택, 미채택 카드 정보/버림·재셔플 원형 복귀. 20장 정확히는 불가.

| AG 카드 | FOR 시 시험용 효과 (E25A 승인) | 원자 경계 |
|---|---|---|
| AG-01 | 모든 국가 당R 산업 단계 기본 G 비용 −20G(최소0) | 영향력 부족G50·실매수 O가격·정치 업적비용은 감면 없음 |
| AG-02 | 전원 원유 +1 | 직접 지급: U0 |
| AG-03 | 전원 지지율 +10%p, 상한100 | 미실행 정산에만 반영, 이미 확정된 생산·지출 소급0 |
| AG-04 | 전원 누적 연구력 +2 | 전원 동시 증분 완료 → E33H-TX 미소유 최고기술 선점 경계 → 각국 기술 선택/즉시효과 합법 batch |
| AG-05 | 해당 R 원유 유지비 요구 −1O, 하한0 | DEC109 유지비만, B/M/승리 조건 자체 변경0 |
| AG-06 | 다음 R 정기생산 기본 G +10G | 기존 정치감액 적용. R6 FOR=NO_R7, 실현0·표지출환불0 (TIE_VOID/AGAINST와 구분) |

### E33H-TX / AG04 분쟁·기술
- AG04의 **전국 연구력 +2는 동시 단일 사건**. 최고 기술 TX-01은 미소유이고 새 자격>=320이 동시에 생기면 현R 행동번호 우선국 1명에게 소유권을 먼저 확정; 이미 소유자가 있다면 이전 유지. 다음 국가별 batch는 행동번호 빠른 국가부터 각자 낮은 단계→높은 단계. 각 카드는 **선택·선점→해당 즉시 효과 완료→연구력/새 단계 재검사** 뒤 다음 카드/다음 국가. T1-04 +10, T4-04 +65 등 효과로 TX 자격 도달하면 기존 합법 자기 완료 원자 시점 소유권 검사, 국가간 원자 중간 횡단 금지.
- T2-04 1회용 일꾼이 **안건 후 이미 ACTIONS 종료 상태에서** 발생하면 지급 로그는 유지하되 배치0, 해당R 종료 시 소멸. NU/산업 사용·새 일꾼 라운드 생성 금지.
- TX 보상은 정상6R **소유국의 최종 연구력×0.20 내림** 등 S9 시험정본 판정을 보존하며 군사 즉시 종료 최종 TX VP0. 과거 S8 0.10 기록 소급 수정0.

### 국가산업 E26I 및 경제/원자
| 단계 | 기본 G | O | I | 성공 즉시 VP |
|---|---:|---:|---:|---:|
| 1 | 35 | 1 | 1 | 4 |
| 2 | 65 | 1 | 1 | 8 |
| 3 | 110 | 2 | 1 | 21 |
| 4 | 190 | 3 | 1 | 46 |
| 5 | 350 | 4 | 1 | 70 |
| **합계** | **750** | **11** | **5** | **149** |

- 국가별 단계 0→5 순차, 동일R 다음 한 단계 성공 최대1회, 6단계/동일단계 중복 VP0. **산업개발 자체에 경제 생산력 Q 최소조건/할인 없음 (E7Q A)**. 안건 AG01 기본G만 할인, 남은 영향력 I 먼저 소비, 부족I 1당 골드50 추가소비(투표 추가표도 공유 50G), 영향력 투표/산업 **이중 사용 불가**.
- E13T: 본인 산업 차례 개발/패스 확정 전에는 **G→O 여러 번 반복 실구매** 가능, 각 매수 G차감/O증가/시장U 신규 발행이 별도 확정 원자, 후속 실패·패스 비환불. 개발 자체 G/O/I지출 및 직접 O 보상 U0.
- E4P/E40R: 비용부족 개발 버튼은 **입력 거절 / OPEN 유지 / 개발 원자 G/O/I/VP/레벨0**, 잔액 확인/추가 원유매수/재시도 무제한(새 횟수 상한 신설0). 충분한 자원 시 결제→레벨+1/VP 즉시1회 → `CLOSED_SUCCESS`; 자발적 패스 확정 시 개발 변경0 → `CLOSED_PASS`. 확정 이후 당R 추가 매수·개발 재진입 불가. 산업은 ACTIONS 종료 후이므로 업적 수동승인 불가(E39I), 궁극기 배치 불가(E37U).
- U/DEC109: O 실구매마다 U신규발행, 정상정산의 유지비 후 유효M 기준 거래소 영구 인수국 있으면 소유국, 없으면 유효M 단독1위에게 지급, 동률 이월·6R 잔여 소멸; 자기 적법 군사 즉시 승리 시 미정산U 소멸. 수수료를 매수/산업 즉시 재투자 금지. 시장 소유권·B/M/원유 유지비 및 기술선점은 기존 조건을 복구 없이 유지.

### 정치/국가목표/궁극기 보존
- E34P A: S8 정치 POL-SPECIAL은 R4+, P>=80%, G90 지불·수동 성공 승인 1회 +24 즉시 VP, 영구 폐쇄. E35F A: 정상6R 최종 지지율 순위 **20/12/6/0VP**, 동률 그룹 전원 점유순위 중 가장 낮은 순위 VP; 군사 즉시 종료0.
- E36N A: S10 국가별 NF 고정1, 추가 NO 공용 쉬움 또는 국별 어려움 **선택1**, 정상6R에만 자격별 지급, 선택한 NO 한 장만; N02 NF02 최종P>=70 +20, NO02 공용 P>=45 +10 또는 NO06 전용 P>=80 +25는 동시 선택/지급0.
- E37U A: S10 NU-01~08 국별2장, 자기 ACTIONS 정상 일꾼 배치/각 카드 게임당1회/별도 자원비용0. NU01 보호받는 G+75, NU02 영구 Q+18, NU03 P+25%p, NU04 P>=65 즉시12VP, NU05 O+6(U0), NU06 S+12, NU07 연구력+28과 기술/소유권 처리, NU08 Rsch>=155 즉시16VP를 그대로 보존. 최종 VP 반복지급 없음.
- 독립 조건부 비교: N02 POL-SPECIAL24 + 단독 지지율1위20 + NF02 20 + 선택한 NO06 25 + NU04 12 = **조건부 101VP**, 산업 최대단계 성공 VP149와 수치상 더한250은 **합법 동시경로/경쟁력 증거가 아니다**. 골드·원유·영향력·일꾼·업적 조건·타국 선점/행동의 실제 검증 필요.

## 3. E42T/E43C — 시간제한 정책과 실시 시기 엄격 분리
- E42T A + 사용자 추가 의견: **게임에서 승인된 시간제한을 넘은 경우** 패스 합법이면 자동 패스, 패스 불가능한 일꾼 놓기 등 필수 차례에서는 현재 합법 행동 1개를 무작위 자동 실행. 불법 비용/점유/선점 예외 없음; 후보0개 복구 등은 미정.
- E43C C + 사용자 최우선 추가 의견: **시간제한 숫자·범위·타이머 시작/리셋/재접속·RNG 세부는 실제 사람 플레이테스트 이후 맨 마지막에 설계**. 이 항목을 지금 S16 설계 완료·총감독 감사에 대한 선행 차단이나 추가 질문으로 올리지 말 것. 실제 타임아웃 기능은 NOT IMPLEMENTED/NOT RUN, 후속 사람 플레이테스트도 NOT RUN.

## 4. 최신 E41D 감사 원장 G01~G15 / 상태별 독립 감독 업무
| G | 분야 | 현행 상태 | 총감독 요청 증거/작업 |
|---|---|---|---|
| G01 | P1~P12D 의장/투표 | DOCUMENT-CLOSED | P스냅샷·동률·의장 마지막 표·I50G 이중지출/선후 검토 |
| G02 | 6장 FOR/AGAINST | S16-ONLY TRIAL APPROVED + NOT RUN | AG01~06 최신 E25A와 이전 E23S 후보 구별, TIE_VOID/AGAINST/AG06 R6 로그 확인 |
| G03 | P10I 정치 중간칸+1/+1 | PROVISIONAL | 추가 승인 없이 숫자 승격 금지. 향후 경쟁 밸런스 단계 재판단 |
| G04 | 업적/정치 순위·목표/NU | DOCUMENT-CLOSED + IE | E34P~E37U의 원자·6R정상/군사 종료 중복 VP 감사 |
| G05 | AG04·S9 TX | DOCUMENT-CLOSED + CC/IE | E28T/E30R/E31C/E33H-TX, 동률/연쇄 기술/TX 선점 정본·오라클 |
| G06 | 일회용 일꾼 E29W | DOCUMENT-CLOSED + IE | 안건 후 지급 1회 및 미사용 소멸 불변식 |
| G07 | 산업5단계 E26I | S16-ONLY TRIAL APPROVED + IE | 단계별 G/O/I/VP 표·E7Q Q배제/공유50G 확인 |
| G08 | 산업 E4P/E13T/E39I/E40R | DOCUMENT-CLOSED + IE | 구매 비환불, OPEN 실패 재시도, CLOSED 이후 불법 재진입 |
| G09 | DEC072/075 vs DEC082/S13B | DOCUMENT-CLOSED + CC | 구매/예약 승인 정상행동 경계 vs 군사 정보탭 UI. 산업 업적 승인 절대 금지 |
| G10 | U/DEC109/군사 | DOCUMENT-CLOSED + CC/IE | 유지비 후M/소유권/U 이월·소멸/군사 자기 적법 종료 |
| G11 | VP 분리·선택 NO·TX | DOCUMENT-CLOSED + IE | 정상6R에만 최종VP·단계/업적 즉시VP 재지급 금지 |
| G12 | 과거 E23S·CAND01·S15 | HISTORICAL-ONLY | 오래된 '미승인' 텍스트로 신규 E25A/E26I 승인 취소 금지 |
| G13 | DEC001~165 전체 축어 | CANONICAL-CROSSCHECK-NEEDED | 현 저장소 일부 원문/요약 대조 가능, 전건 PASS 금지 |
| G14 | 실제 4국6R·균형 | IMPLEMENTATION-OR-EXPERIMENT-GATE / NOT RUN | E20P 존재증명과 전략 균형 검증을 각각 별도 집계 |
| G15 | 시간초과 정책 | E42T 결과 DOC-CLOSED / E43C DEFERRED | 사람 플레이테스트 이후 마지막 작업, 현재 차단/새 질문 금지 |

**상태 구분 주의:** DOCUMENT-CLOSED는 설계문서 상 선택이 있다는 뜻이지 공식 DEC 승인/코드 정상 동작 증명은 아님. H1~H11 전체 PASS가 하나라도 추론되어서는 안 된다.

## 5. 독립 감독 H1~H11 수용판정 제출표 (아직 감독 판정 전)
| Gate | 인계 근거 | 현행 미완·권고 감독 판정 |
|---|---|---|
| H1 권위 | E25A/E26I/E33H~E44H + S8/S9/S10 | DOCUMENT READY, 전건 DEC 축어 CC |
| H2 AG04 기술·TX | E27X/E28T/E30R/E31C/E33H-TX | 설계 경계 정리, S9 코드·반례 독립감사 필요 |
| H3 AG04 T2-04 | E29W A | 지급/미사용 소멸 오라클 NOT RUN |
| H4 지지율/기본I/정치2칸 | P10I/P11S/E11A | +1/+1 잠정, I 이중지출/감액·만료 검증미실행 |
| H5 카드/정보권 | E21C/E22F/E24R/E25A | 6장 임시덱·복귀AND 21장, 실측 NOT RUN |
| H6 안건 원자/지속 | AG01~06 | AG06 R6 NO_R7 포함, 실제 이벤트 검사 NOT RUN |
| H7 산업 5단계 | E26I/E4P/E5O/E9M/E13T/E40R | E20P 실제 합법4국6R 5단계 PASS-FEASIBILITY 아직 없음 |
| H8 원유/U·군사 | DEC109, S13B, E13T/E39I | 정상 소유국/미소유국/동률/군사즉시 종료 독립원장 NOT RUN |
| H9 정치/목표/NU/VP | S8/S10,E34P~E37U | 중복/스냅샷/정상종료·군사종료 코드 미검증 |
| H10 경제·정치·군사·기술 경쟁 | S14.8/S15 역사, S16 후보 | S16 실험0, 역사와 신규 승률 혼합 금지 |
| H11 DEC001~165 | 마스터 인계 및 원본 참조 | 전건 축어 미보유·미감사; CC 필수 |

## 6. 향후 검증의 최초 승인된 게이트 — E19G/E20P
**PASS-FEASIBILITY**는 총감독의 별도 새 업무 지시가 있는 미래 실험에서만, 실제 적법한 **4국·6라운드 정상 완주** 1경기 이상에서 경제 전문 국가가 **서로 다른 최소 5라운드에 산업1→5 각 1회 성공**, 단계 보상 4/8/21/46/70VP, G/O/I·골드 부족I대체50·합법 일꾼·행동순서·투표 소모·원유구매별U·DEC109·종료 VP를 독립 오라클로 전건 일치 판정했을 때에만 부여한다. 이는 **도달 가능성 존재 증명**이며 경제 우승·전문화 승률·메타균형 PASS 아님.
서로 구분: `PASS-FEASIBILITY` / `NOT OBSERVED`(유효 정상경기에서 산업5 미관측·불가능 증명 아님) / `FAIL-RULE`(독립 불변식 위반) / `CENSORED-MILITARY`(적법 군사 즉시 종료로 정상 비교 불가) / `BLOCKED`(정본/실행 조건 부족) / `NOT RUN`(이번 작업). S16 본 PR에서 엔진/AI/실제 실험을 하지 않는다.

## 7. 총감독에게 요청할 독립 결과 및 명시적 금지
1. S16 최신 사용자 선택·원본 S8/S9/S10·실제 S13B·DEC109에 대해 **문서별 증거와 변경 영향 표**, 시점별 후보/승인/보류/폐기를 교차 검증하고, 원문 미보유를 구별한다.
2. H1~H11 각 `PASS-DOCUMENT / NEEDS-USER-DECISION / NEEDS-CANONICAL-CROSSCHECK / BLOCKED / NOT RUN` 판정, 충돌 재현 근거, 필수 사용자 질문을 **이미 결정된 내용은 제외**하고 위험 순으로 제시한다.
3. S16 설계 보완이 필요한지, 이미 명시된 시험 승인 숫자를 바꾸지 않고 독립 감사 종료 가능한지 검토한다. **감사 제출 패키지 준비 완료 ≠ 감독 감사 PASS ≠ 프로젝트 공식 승인 ≠ PR 병합 허가 ≠ 신규 실험 허가.**
4. 서면 감독 결론 이후에만 사용자 결정 보완→독립 최종 감사 확인→별도 명시적 병합 승인 및 `main` 반영→총감독의 후속 실험 지시→**새 실무 세션**에서 구현/실험. 장래 **사람 플레이테스트 완료 후**에만 타이머/시간제한 세부 정책을 마지막으로 결정한다.
5. 인계 자료: `S16_CURRENT_AUTHORITY_AND_E33H_AUDIT.md`, `UNAPPROVED_DECISION_REGISTER.md`, `DEC_IMPACT_AUDIT.md`, `S16_INTEGRATED_TRIAL_NUMERICS_APPROVAL_E26I.md`, `S16_INTEGRATED_TRANSITION_ORACLE_SPEC_E27X.md`, `PROTOTYPE_TEST_PLAN.md`, `POLITICAL_LEADERSHIP_DESIGN.md`, `NATIONAL_INDUSTRY_DESIGN.md`; 정본 S8/S9/S10/S13B와 E32G 이전 인계는 read-only.
**본 문서가 생성되었다는 사실을 감독에게 실제로 전달했거나 독립 감사를 마쳤다고 주장하지 않는다.**


---
## S16-Q-E45S A — 총감독에게 실제로 전달할 최종 독립 감사 요청 프롬프트 (2026-11-23)

**USER SELECTED: A / 추가 의견 없음.** 아래 요청서는 **사용자가 총감독 별도 세션에 전달할 수 있는 전용 프롬프트**이며, 문서 준비가 곧 감사 요청 전송·감사 실행·승인·병합을 뜻하지 않는다. E44H 인계 부록은 원본을 보존하고 이 섹션은 최신 제출 인터페이스다.

### COPY TO DIRECTOR — 사용자 제출용 (완성본)

> GitHub 저장소 `wonny0801/strategy-boardGame`의 **S16 Draft PR #13** `design/S16-politics-industry-rework`를 **독립 감사**해줘.
>
> PR: https://github.com/wonny0801/strategy-boardGame/pull/13
>
> 최신 인계 문서: `07_DESIGN_PROPOSALS/S16/S16_DIRECTOR_INTERIM_AUDIT_HANDOFF_E32G.md`의 **E44H 최신 인계 부록 + E45S 제출 프롬프트**. 해당 문서의 예전 E32G 중간 인계 섹션은 역사 스냅샷이므로 최신 선택으로 오독하지 마.
>
> **작업 전** PR의 최신 HEAD/변경 파일 목록, `main`과 `docs/GITHUB_WORKFLOW_POLICY.md`, `00_PROJECT_CONTROL/CURRENT.md`, `MASTER_HANDOFF_CURRENT.md`, `01_RULES/RULEBOOK_DRAFT_V0_1.md`, 기존 S8/S9/S10 시험 카탈로그, S13-B 정본·테스트 증거 및 S16 제안 문서 전체를 읽고 감사 기준 시점을 기록해줘. 정본 축어 원문이 없는 DEC는 `NOT VERIFIED`로 남기고 추정으로 PASS를 만들지 마.
>
> **보존할 사용자 최신 결정:** 정치 P1~P12D, 국가산업 E1~E32G 전체, E33H-TX **A**, E34P **A**, E35F **A**, E36N **A**, E37U **A**, E38A **C**, E39I **A**(산업은 일꾼 행동 이후이므로 업적 승인 불가), E40R **A**(비용부족 입력거절 OPEN/반복 구매 비환불), E41D **A**(전수 GAP 감사), E42T **A**와 사용자 추가 의견(시간초과 시 패스 합법이면 패스, 불가한 일꾼 배치는 적법 행동 1개 무작위), E43C **C**와 사용자 추가 의견(**모든 타이머 세부 수치·범위·리셋·이탈/복귀는 실제 사람 플레이테스트 이후 가장 마지막에 설계**), E44H **A** 및 E45S **A**. **최신 사용자 추가 의견이 오래된 선택지보다 우선**.
>
> **수치/권위 분리:** E25A 대표 안건 6장 AG-01~06 FOR 효과와 E26I CAND-IND-02 국가산업 5단계 G/O/I/VP는 **S16-ONLY TRIAL APPROVED**, 정식 DEC·엔진·현행 S8~S15 프로필에 채택된 것이 아님. 산업 비용 G[35,65,110,190,350], O[1,1,2,3,4], I[1,1,1,1,1], VP[4,8,21,46,70](합계149); P10I 정치 일반칸 +1I/+1I는 **PROVISIONAL**이며 현재 수치 승격 금지. CAND-IND-01 및 과거 S15 +6VP 후보, 이전 영향력100G·산업 Q 자격/할인은 **HISTORICAL-ONLY**.
>
> **정치/기술 감사:** 6장 임시덱은 단독 의장도 1장 자동 추첨·전체 공개 후 투표; 전부 AGAINST=NO_EFFECT, TIE_VOID 별도, 표 소모 환불0, 21장 이상 AND 검증완료 때만 원래 단독의장 3장중1장 선택으로 복귀. AG-01 산업 기본G−20, AG-02 O+1 U0, AG-03 P+10%p, AG-04 모든 국가 연구+2 후 행동순서 기반 기술/TX 독점 및 즉시효과 연쇄, AG-05 당R 유지비 O−1, AG-06 다음R 정기생산 G+10; AG-06 R6 FOR은 NO_R7/실지급0/환불0. AG-04로 안건 단계에 지급된 T2-04 임시 일꾼은 행동 단계 재개 없이 R말 소멸. E33H-TX A의 소유권 선점·기존 소유 보호·TX 최종 VP와 S9 기술 정본을 교차검증해줘.
>
> **산업/회계 감사:** E7Q에 따라 Q 하드조건·할인 없음. 잔여I 먼저 사용, 부족I/투표 추가표 골드50 공유 가격, 이중 지출 금지. 산업은 확정 행동번호 순, 각국 각R 단계 성공 최대1회/최대5단계. E13T의 G→O 반복 구매는 각 실구매마다 별도 원자 G차감/O지급/U발행, 이후 산업 패스·실패에도 비환불. E40R 비용 부족 개발 클릭은 입력 거절·원자 무변화·산업 OPEN/재매수·재시도 허용, 성공 개발 또는 명시적 패스 후 CLOSE. 산업 단계는 행동 종료 이후이므로 E39I 일반 특수 업적 승인/NU 배치 불가. 정상 DEC109의 원유 유지비→유효M→거래소 소유국 우선 U/무소유 단독 군사선두·동률/6R 잔여 소멸과 자기 적법 행동 완료 경계에서만 군사 즉시승리 시 정상 정산 생략을 검증해줘. DEC082는 개입권이 아니라 군사 정보 탭 즉시 갱신 규칙임을 구분해줘.
>
> **기존 보상 보호:** S8 정치 POL-SPECIAL 4R+ P≥80/G90/즉시24VP 1회, 정상6R 최종 지지율 순위 20/12/6/0 VP 및 동률 그룹 최하위순위 기준, S10 NF 고정1·NO 선택1·NU 국가당2장/각1회, 정상 6R 최종 TX/목표/정치순위 VP와 기존 즉시 업적/궁극기/산업 VP를 중복 지급하지 않는 규칙을 대조해줘. 군사 즉시 종료 시 정상 최종 보상은 지급하지 않음.
>
> **H1~H11 독립 감사:** H1 승인 상태/원본, H2 AG04/S9/TX, H3 T2-04 소멸, H4 지지율/I 스냅샷·잠정칸, H5 6장 덱·정보권·21장 복귀, H6 안건 효과/지속·AG06, H7 산업5단계 합법 가능성, H8 G/O/U·DEC109·군사, H9 정치/목표/NU/VP, H10 4전략 승리 경쟁, H11 DEC001~165 축어 대조. E41D G01~G15의 `DOCUMENT-CLOSED / USER-DECISION-NEEDED / CANONICAL-CROSSCHECK-NEEDED / IMPLEMENTATION-OR-EXPERIMENT-GATE / HISTORICAL-ONLY` 분류를 근거로 재판정하고 진짜 충돌만 지적해줘.
>
> **E20P 합법 검증 기준은 현재 NOT RUN:** 향후 별도 총감독 실험 지시가 있을 경우에만, 실제 적법한 4국6R **정상 완주** 1경기 이상에서 경제전문화 국가가 서로 다른 5개 라운드에 산업 단계1→5 성공, G/O/I/행동/VP/U 독립 원장 완전일치면 **PASS-FEASIBILITY(존재증명)**. 그 한 경기로 승률·경제 밸런스 PASS 불가. NOT OBSERVED, FAIL-RULE, CENSORED-MILITARY, BLOCKED, NOT RUN을 명확히 구별해줘. 이번 감사에서는 실험 실행 금지.
>
> **응답 형식:** (1) 검사한 HEAD와 정본 경로·검증 한계, (2) 공식/시험 승인/잠정/후보/역사 상태 표, (3) H1~H11 항목별 근거·PASS-DOCUMENT/NEEDS-USER-DECISION/NEEDS-CANONICAL-CROSSCHECK/BLOCKED/NOT RUN 판정, (4) 심각도 P0/P1/P2 충돌·반례·미정과 정본으로 해결되는 문제 구분, (5) 병합 전 필수 수정 유무와 설계 세션에 환류할 사용자 질문 **한 개**, (6) 감사 후 후속업무 순서 및 실험 가능/불가 명시. **감독의 실제 감사 결과 없이는 추가 설계 완료·PR 병합 승인/실험 승인 금지**.
>
> **금지:** PR 병합·main·공식 DEC·엔진·AI·기존 시험 프로필 변경, 신규 시뮬레이션/실제 4국 경기/사람 플레이테스트 실행, 타이머 세부 정책의 선행 승인. 가능한 한 읽기 전용 감사만 수행하고 문서 수정이 필요하면 별도 승인을 요청해줘.
>
> 총감독의 독립 판단에 따라 필요한 보완을 먼저 사용자 승인·S16 설계 문서에 반영하고, 최종 감독 확인과 명시적 main 병합 이후에만 **총감독의 별도 실험 지시→신규 실무 세션 구현/검증** 단계로 진행해줘. E43C 타이머 상세설계는 실제 사람 플레이테스트 **이후 마지막**으로 미뤄줘.

### E45S 수행 범위 및 다음 관문
- **E45S 사용자 A**는 이 완성 프롬프트를 인계 문서/결정등록부에 보존하라는 지시이며, 이 채팅에서 별도 총감독 세션에 전달했다고 주장하지 않는다. 사용자는 위 프롬프트와 PR 링크를 자신의 총감독 세션에 전달할 수 있다.
- S16 설계 세션은 감독 회신 전 새로운 설계/숫자/코드/실험 승인으로 확대하지 않는다. 감사자의 읽기전용 검토와 사용자의 전달은 구별한다. `HANDOFF_PROMPT_READY / DIRECTOR_AUDIT_PENDING`.
- **NEXT S16-Q-E46R (조건부·현재 미선택)**: *총감독이 실제 독립 감사에서 P0/P1 충돌 또는 결정을 요구하는 GAP을 발견했는가?* 감사 회신에서 증거가 있는 **가장 우선인 한 건**만 S16 사용자 질문으로 환류하되, `NO BLOCKING DESIGN GAP`이면 질문을 창작하지 않고 기존 보류/실험 게이트를 명시해 종료 판단을 요청한다. **총감독 회신 전에 E46R 선택·신규 규칙 질문 금지**. 증거 없이 가상의 P0 문제를 만들지 않는다.


---
## S16-Q-E46R — FINAL DIRECTOR RE-AUDIT SUBMISSION ADDENDUM (2026-11-23)
**This addendum is newer than E32G interim, E44H package, and E45S handoff. CURRENT REVIEW SUBMISSION — NOT DIRECTOR APPROVED.**
- Independent director feedback on baseline HEAD 9262015ad015a55f4210708645c991045e97bfd3: CHANGES REQUIRED — DOCUMENTATION / CANONICAL AUDIT, with no identified new P0 gameplay contradiction. All user choices P1–P12D and E1–E45S A as individually recorded are retained; E46R changed documentation only.
- Revised docs: POLITICAL_AGENDA_SIX_CARD_TEMPORARY_OVERLAY_E21C.md; POLITICAL_AGENDA_SIX_FOR_NUMERIC_CANDIDATE_E23S.md; POLITICAL_LEADERSHIP_DESIGN.md; S16_INTEGRATED_TRANSITION_ORACLE_SPEC_E27X.md; S16_CURRENT_AUTHORITY_AND_E33H_AUDIT.md. Their new bottom E46R CURRENT AUTHORITY section explicitly supersedes historical AG-04 BLOCKED/pending treatment. No historical original removed.
- New authoritative S16 *proposal* synthesis: **S16_E46R_CURRENT_INTEGRATED_SPEC.md**, covers ACTIONS→AGENDA→INDUSTRY→DEC109→6R normal final, military termination, P/votes, all six AG effects, E33H-TX sequence/T2-04, five industry costs, E39I industry achievement exclusion, U upkeep and existing normal VP.
- New DEC-001..165 itemized evidence and H1–H11 statuses: **S16_E46R_CANONICAL_SOURCE_AUDIT.md**. 4 targeted DEC072/075/082/109 have PARTIAL CROSSCHECK only, remaining 161 item rows ORIGINAL NOT AVAILABLE / NOT VERIFIED for their *individual authenticated verbatim originals*; this is an evidence limitation, not a claim of absent repository history. Original official DEC master/archives and S8–S13B engine/profile still need director independent canonical authentication; H11 cannot PASS.
- E25A/E26I numbers **S16-ONLY TRIAL APPROVED**, P10I +1I/+1I **PROVISIONAL**, historic CAND-IND-01 unapproved. E20P legal four-country six-round normal complete with economy five industry levels and independent G/O/I/action/VP/U ledger **NOT RUN**; no balance result.
- E42T result policy preserved; E43C timer detail is **DEFERRED UNTIL AFTER HUMAN PLAYTEST AS LAST DESIGN STEP**, and not precondition of S16 documentation completion. No fabricated new user question without demonstrated unresolved conflict.
**Director requested action:** independently confirm original DEC/provenance and H1–H11; report PASS-DOCUMENT vs NEEDS CANONICAL CROSSCHECK vs implementation NOT RUN; do not infer merge authorization. Required order: director re-audit → explicit user merge approval → merge into main by authorized separate step → director separate experiment order → new implementation and real 4-country test session. No code/engine/profile/official DEC/main modification, simulator or human test, or PR merge in E46R.
