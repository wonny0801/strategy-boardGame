# S16-Q-E27X A — 정치·국가산업 통합 상태 전이 및 독립 오라클 사전 명세

2026-11-19 | **USER-SELECTED DESIGN-ONLY SPECIFICATION / NOT IMPLEMENTED / NOT RUN / PRE-DIRECTOR AUDIT**

## 0. 권위, 단계 및 변경 금지

- 사용자 **S16-Q-E27X A**: S16 통합 명세·독립 원장 오라클·4국6R 정상완주 합격 조건을 **문서로 사전 정리**. 추가 사용자 결정: AG-04로 여러 국가 연구력이 동시에 증가하면 **현재 라운드 행동 순서가 우선인 플레이어부터** 기술 카드를 선택하도록 하며 **안건 카드 내용에 사전 공지**. 이는 사용자 신규 S16 설계 결정이다. 기존 기술의 단계별 1개·공용 선점·낮은 단계 우선·연구력 비소모 원칙은 보존한다.
- S16 설계가 완료되면 **시뮬레이션/실험을 바로 시작하지 않는다**. (1) S16 설계 문서 완성 → (2) 총감독 세션에 제출하여 독립 확인·감사 → (3) 필요한 사용자 수정/승인과 정립된 신규 규칙·메커니즘의 **main 병합 완료 확인** → (4) 총감독으로부터 별도 실험 업무 지시 → (5) 새로운 실무 세션에서 구현/검증/테스트를 수행한다. 감독 검토나 병합을 자동 승인으로 간주하지 않는다. 병합 전후 어떤 구현·실험도 이번 E27X 결정만으로 허용되지 않는다.
- 현 PR #13은 Draft·미병합 설계 제안. **공식 DEC 신설/변경, main, 엔진, 기존 S8~S15 시험 프로필, 역사 실험, 시뮬레이션 실행 금지**. 문서상 수치/상태의 승인만 실제 구현/시험 권한과 구분.
- 역사 초안의 상충 문구(산업 수치 미승인, AG01~06 미승인, 차기R 단독 정책 등)는 최신 결정 이후의 현행 권위가 아니라 당시 후보 기록. 과거 축어 기록은 삭제하지 않는다.

## 1. 승인·보류 매트릭스

| 항목 | 현재 지위 | 효력 |
|---|---|---|
| 정치 P1~P12D, 산업 E1~E24R 누적 선택 | 사용자 선택 S16 설계 | 기존 결정 우선 보존, 공식 DEC 아님 |
| E25A: AG-01~06 FOR | 사용자 승인 **S16 전용 시험 수치** | 공식 카드·엔진 미적용 |
| E26I: CAND-IND-02 G/O/I/VP | 사용자 승인 **S16 전용 시험 수치** | 공식 게임 밸런스 수치 아님 |
| CAND-IND-01 VP 4/8/15/32/90 | 역사 후보 | 별개 보존·S16 현행 시험값으로 적용하지 않음 |
| P10I 정치중간칸 +1I/+1I | 잠정 S16 설계 | E25A/E26I 정량 시험 승인과 혼동 금지 |
| E27X AG-04 행동순서 우선·사전공지 | **사용자 선택 S16 설계** | 공용 기술 분배 순서, 공식 DEC 아님 |
| 실제 4국6R, 오라클 실행, 엔진 변경 | **NOT RUN / NOT AUTHORIZED** | 후속 총감독 감사·병합·별도 실험 지시 필요 |

### 1.1 승인 시험 숫자 — 산업

| 단계 | 기본 G | O | I | 즉시 VP | 누적 VP |
|---|---:|---:|---:|---:|---:|
| 1 | 35 | 1 | 1 | 4 | 4 |
| 2 | 65 | 1 | 1 | 8 | 12 |
| 3 | 110 | 2 | 1 | 21 | 33 |
| 4 | 190 | 3 | 1 | 46 | 79 |
| 5 | 350 | 4 | 1 | 70 | 149 |
| 합계 | 750 | 11 | 5 | 149 | 149 |

기본 G는 단계별 1회 비용. 영향력 부족분은 E9M/E11A에 따라 보유 I 우선 소모 후 **부족 1I당 50G** 실제 지불. 원유 매수비는 별도 G 비용이며 실제 G→O 구매 원자에서만 U 신규 생성. E7Q A 현행: 경제 생산력 Q의 최소 자격 조건도 비용 할인도 없음. 선행 개발 단계와 G/O/I 비용을 충족하면 Q값과 무관하게 개발 가능. 산업 개발은 각 국가 라운드당 최대 1단계 성공, 단계별 한 번만 보상, 개발 실패·패스는 개발 원자 자원/레벨/VP 변화 0. 사전 완료된 원유 매수는 환불하지 않음.

### 1.2 승인 시험 숫자 — 대표 안건 6장

| 카드 | FOR 효과 | 정산 및 시점 | AGAINST |
|---|---|---|---|
| AG-01 | 모든 국가 현R 산업 기본 G −20G(최소0) | 안건 결의 후 현R 산업 개발 성공별 최대1회; 부족 I 대체G·실구매O G 할인 없음 | NO_EFFECT |
| AG-02 | 모든 국가 O+1 | 결의 후 즉시 지급, 구매 아님, U+0 | NO_EFFECT |
| AG-03 | 모든 국가 P+10%p(최대100) | 결의 후 즉시; 이후 미실행 자연감소/정치정산만 영향 | NO_EFFECT |
| AG-04 | 모든 국가 누적 연구력+2 | 결의 후 즉시; 기술 단계 낮은순, 행동 순서 우선 선점 | NO_EFFECT |
| AG-05 | 모든 국가 현R 군사 유지비 요구 O−1(최소0) | 해당R DEC109 미실행 원유유지비만 | NO_EFFECT |
| AG-06 | 다음R 정기생산 기본 G+10G | 다음R 생산에서 기존 정치 골드감액·개별 반올림 적용; R6 FOR는 R7없어 지급0 | NO_EFFECT |

**AG-04 카드 사전 공지 필수 텍스트(내용 명세)**: "찬성안 통과 시 모든 국가의 누적 연구력이 2 증가합니다. 이에 따라 여러 국가가 동시에 기술 선택 자격을 얻으면, **현재 라운드 행동 순서가 앞선 국가부터** 기술 카드를 선택합니다. 각 국가는 기존 규칙에 따라 낮은 연구 단계부터 처리하며, 공용 기술 카드는 먼저 선택한 국가가 선점합니다." 이 문구는 카드 공개·표결 전 모든 플레이어에게 보인다. 동일 국가에 복수 단계가 발생할 때 타 국가와의 교차순서/단계 반복 방식은 아래 OPEN-01로 감사 필요; 현재 정본의 기존 기술 처리 규칙과 대조해 임의 추가하지 않는다.

## 2. 통합 라운드 상태 전이(설계 명세, 미구현)

1. 기존 R 시작 정기생산(전 R AG-06 차기R 효과가 예약되어 있으면 생산 원자에서만 반영; 정치 골드 감액 유지) → 행동번호 선택/기본 일꾼 준비의 DEC132/133 순서를 보존.
2. 행동 단계: 4국 합법 교대 행동, 일꾼 칸 선점/기술·군사 및 원자 경계. 자기 적법 행동 중 군사 즉시 승리 조건 충족 시 기존 종료 처리(정상 안건·산업·DEC109 이어 실행 금지, 미정산 U 소멸 규칙 보존).
3. 모든 일꾼 배치/행동 완료 후 **안건 단계**: 정치 P11S 지지율 스냅샷으로 의장 선정(자연감소 이전); 지지율 공동 최고이면 해당R 행동 순서가 더 늦은 국가 의장. P 산정 기본 영향력은 지지율 30%p당1, 정치칸 영향력 포함 해당R 소멸성 자원. 의장 왼쪽부터 시계방향 투표·의장 마지막. 0표 찬/반 선언 허용. 50G/표 추가구매 상한 없음(지불능력 제한); 모든 소모 환불0.
4. 검증용 E21C 오버레이: 대표 6장; 의장 단독/동률 관계없이 **1장 자동 인출 및 전원 공개** 후 표결. 단독 의장 3장 중 1장 선택은 **검증 완료 AND 카드수가 20장 초과(≥21)**일 때만 복귀. P5D/P12D 버림·덱 부족 재셔플 기존 원형, 부족/결제 예외는 결정 원장 참조.
5. 표결 결과: FOR 다수→해당 AG-01~06 FOR 효과 원자, AGAINST 다수→`resolution=AGAINST,effect_kind=NO_EFFECT`, 찬반 동률(0:0 포함)→`resolution=TIE_VOID,effect=0`. 투표/추가표 G는 세 결과 모두 환불0. AG-06 R6 FOR는 `resolution=FOR,effect_scheduled_for=next_round_production,realized_G=0,reason=NO_R7`. 결과 로그를 서로 합치지 않는다.
6. **안건 뒤 산업 개발 단계**: E5O 행동번호 순 국가별 개발/패스; 본인 차례 E13T 합법 G→O 반복 구매 원자는 분리해 매 구매별 G/O/U 확정. 보유 I 먼저 소모, 부족분 50G/1I 대체, 기본 G·O 결제와 선행 단계 등 적격성을 검사해 라운드 최대1단계 개발 성공(+단계VP 1회). 패스/실패는 개발 원자 변화0, 선행 구매는 유지.
7. 이후 기존 **DEC109** 순서: 원유 유지비 처리(AG-05 있으면 요구량만−1 하한0)→유효 M 재평가→미정산 U 회계: 시장 인수국이 있으면 해당 소유국, 없으면 유효M 단독 1위, 무소유 공동 1위면 이월/6R 소멸. 기존 정치 자연감소·주의/폭동·해당R 감점/6R 최종 정산을 원형 보존. 안건 지속 효과는 차기R 안건 시작 직전 종료, R6 최종 종료에 미실현 효과 정리. 과거 보상 소급 변경 금지.
8. R6 정상 종료 시 국가별 공개 목표/기술/정치최종 등 기존 정상 종료 VP 처리. 산업 미달 단계 VP 임의 지급, 자원 직접 VP 환산, R7 생산 발생 금지.

**원자 경계**: 지출 전 검증, 선행 별도 원유 구매는 원자 완료 즉시 확정; 이후 산업 실패라도 복원하지 않는다. 산업 성공 원자는 단 한번 레벨/VP를 증가시킨다. 효과 간 임의 끼어들기 금지; 기존 DEC075/082의 효과 완료 사이 구매/승인만 허용. 신규 안건의 다국적 처리/AG-04 선택에는 공개한 결정 순서를 적용한다.

## 3. 독립 오라클 계약 — 향후 실험 세션에 전달하는 명세(코드 미작성)

### 3.1 입력과 로그
- 고정 프로필/원본 커밋 및 S16 메커니즘 병합 커밋, 카드/산업 시험 숫자 버전, 4국·국가/목표/시드, R/행동번호/행동주체, 일꾼·칸 선점.
- 독립 G,O,I,기본P·지지율 스냅샷, Q, 누적 연구력/선점 소유권, 기본M·유효M, VP, 단계별 산업 레벨, 시장 인수국 및 U 원장.
- 모든 원자에 event_id, round, phase, actor, pre_state/post_state, cost/receipt, source_id, duration, vote tally, resolution, U minted/carried/paid/void, sequence and termination reason. 원장 누락은 PASS 금지.

### 3.2 판정 불변식
- 자원 보존: `G_after=G_before+legitimate_G_income−G_payments`, `O_after=O_before+grants+purchases−industry_O−military_upkeep`, `I_after=I_created−I_voted−I_industry−I_expired`; 모든 거래 원자별 비교. 영향력 50G 대체는 I 신규 발행이 아닌 부족분의 실제 G 결제.
- U: **실제 골드→원유 매수**로 인한 승인된 수수료 생성만 증가. 카드 O+1·산업 기본G·영향력 대체G·군사 원유 소모는 U 신규발행0. DEC109 유지비 이후 유효M 재평가와 인수국/단독1위/동률/6R/군사종료 분기를 독립 계산. `opening_U+minted_U=paid_U+carried_U+voided_U` (이전 이월/정산 분리).
- VP: 산업 성공 단계별 `4+8+21+46+70=149` (한 국가가 5단계 전부 성공한 경우에 한함); 개발 실패·패스는 +0; 기존 분야별 수입/최종결산과 별도 ledger. 6R 정상 종료에만 정상 최종점수 원자.
- 연구: AG-04 +2 다국 동시 지급, **행동 순서 우선 선택**; 낮은 단계 우선/독점 카드는 1회 선점, 한 국가 단계별1장, 이미 소유한 카드 중복취득 불가. UI/카드의 우선순위 사전고지 확인.
- 정치: 의장 선정 스냅샷, I 생성/소모/소멸, 시계방향·의장 마지막, 0표, FOR/AGAINST/TIE_VOID 독립 로그 및 소모환불0, AG-06 R6 NO_R7 보상0. 6장 임시와 ≥21장 복귀 조건.
- 군사: 적법 자기 차례/특수칸 조건 외 군사즉시승리 금지, 타국행동·안건 단계에서 임의 즉시승리 금지. 미정산 U 소멸 및 정산 중단.
- 원자 일치: 이벤트 재생 오라클의 각 단계 스냅샷과 엔진 출력 독립 일치. 엔진 내부 함수를 그대로 호출한 재검산은 독립 오라클로 인정하지 않는다.

### 3.3 첫 완주 게이트(E19G A / E20P A)
**PASS-FEASIBILITY (향후에만)** = 정상 종료까지 4국6R 합법 경기 ≥1회에서 경제전문국이 **서로 다른 5개 R에 0→1→2→3→4→5** 개발 성공 + 독립 G/O/I·행동·VP·U/종료 상태 원장 전건 일치. 합법성과 원장 일치 없이는 성공횟수만으로 PASS 금지. 이 1회는 도달 가능성의 존재 증명이지 승률·경쟁균형·전략 강건성 합격이 아니다.

| 상태 | 판정 |
|---|---|
| 실제 정상완주 및 전건 독립 검산 성공, 단계5 도달 | PASS-FEASIBILITY (존재 증명만) |
| 원자/규칙/자원/일꾼/U 불변식 위반 | FAIL-RULE |
| 유효 정상완주를 관찰했으나 5단계 미도달 | NOT OBSERVED (불가능 단정 금지) |
| 적법 군사 즉시종료로 6R 정상 경로 관측 불가능 | CENSORED-MILITARY |
| 규칙 미정·병합/구현 전제 미충족·원장 자료 없음 | BLOCKED / INCOMPLETE |
| 코드·실험 미실행 | **NOT RUN (현재)** |

## 4. 사전 감사 OPEN / BLOCKED 위험 (확정 규칙으로 창작 금지)

- **OPEN-01 AG-04 교차 선택의 세부 순서**: 이번 사용자 결정은 **현재 행동 순서 우선인 플레이어**를 명확히 했다. 동일 국가가 2개 이상 기술 단계를 동시에 해제할 때 국가별 연속 처리 대 단계별 전체국 순회와 같은 세부 교차순서는 기존 낮은단계우선 원형과 대조 필요. 기존 규칙으로도 확정이 불가능한 경우 별도 사용자 선택 전 구현 BLOCKED.
- **OPEN-02 AG-04 카드 공지의 표시 범위**: 카드 공개 이전 숨겨진 후보의 비공개 처리/언제 다른 국가가 원문을 볼 수 있는가를 P9D UI 범위와 대조. 단 실제 투표가 시작되기 전에는 우선권 문구가 모두에게 공개되어야 함.
- **OPEN-03 경제 5단계 Q 비조건 원칙·재원 조달**: Q 직접 적격 심사를 배제한 상태에서 실제 국가별 정기생산·지지율 골드감액·행동 선택·O 시장가격을 정본과 연결해 검토. 임의 골드 생산 추가, 공짜 O나 확률적인 자원 주입 금지.
- **OPEN-04 안건과 기존 기술/정치/원유 원자 간 결합**: AG-03 자연감소 전후·AG-05 요구량−1·AG-06 생산 반올림/6R 공백·AG-01 할인 범위, R6 최종 점수와 정산 순서를 정본 버전 대조.
- **OPEN-05 6장 덱 부족·재셔플/공개 권한 및 전체 카탈로그 목표**: 검증용 카드6장 오버레이 유지. ≥21 복귀는 **검증완료와 카드수 초과 동시** 필요; 이 문서가 새 카드 내용을 승인하지 않음.
- **OPEN-06 추가 독립 원장 오라클 구현·실험 재현 명세**: 지금 문서는 기준 계약일 뿐 구현증명 아님. 세션 전환 시 총감독이 확인할 증거 목록이 필요.
- **OPEN-07 역사 자료 교차검증 한계**: DEC-001~165 원문 전량과 모든 시험 프로필의 기계적 대조를 완료했다고 주장하지 않음. 필요 부분만 확인 후 미확인 GAP으로 표시.

## 5. 총감독에게 제출할 중간 게이트(설계 종료 후)

1. 누적 S16 사용자 선택 P1~P12D, E1~E27X와 원본 이력 간 최신 우선순위, 후보/시험승인/공식DEC 분리 교차감사.
2. AG-04 현재 행동순서 우선·사전 공지, AG-06 R6 `FOR/NO_R7/realized_G=0`, AGAINST/NO_EFFECT와 TIE_VOID 및 소모비용 비환불 검토.
3. E26I 산업 합계750G/11O/5I/149VP, 공유50G, E13T 원유구매/U/DEC109/군사 종료 정산 연계 감사.
4. OPEN 이슈에 필요한 추가 사용자 결정, 카드·원자 UI 공개사항, 산업5단계 1회 PASS-FEASIBILITY와 실험 한계 검토.
5. **총감독 검토 결과를 받은 다음**, 정립된 규칙의 정본 반영/병합은 별도 승인·절차로 처리. 병합 확인 없이 구현·경기 실행 금지. 별도 신설 검증 실무 세션의 작업지시만 이후 수행.

## 6. NEXT S16-Q-E28T (미선택) — AG-04 다국·다단계 기술 선택 인터리빙

A(추천): 공용 기술 **단계가 낮은 순서**로 전체 국가를 순회하고, 같은 단계에서는 **현 라운드 행동순서가 빠른 국가부터** 선택; 그 뒤 다음 단계. 사용자의 행동 순서 우선과 기존 낮은 단계 우선을 동시 보존할 수 있으나 다단계 조합에서 앞순위국의 연속 선택권은 제한.
B: 현 라운드 **행동순서가 빠른 국가부터** 각자의 새로 해제된 단계들을 낮은 순서대로 모두 선택한 다음 다음 국가. 사용자 말의 국가 우선순위를 강하게 해석; 같은 안건으로 여러 단계 선점 시 앞선 국가가 큰 이익 가능.
C: 기존 기술 처리 규칙에 정확히 명시된 순서만 재사용하며 모호한 경우 `BLOCKED`; 새 순서 확정은 총감독 감사 이후. 새 규칙 창작은 방지되나 AG-04 명세 완결 지연.

선택 전 A/B/C 중 어느 것도 신규 공식 DEC/정본 엔진에 적용하지 않는다. 사용자의 자유 의견이 옵션 원형보다 우선한다.


---
## S16-Q-E28T — 사용자 선택 B / 추가 의견 없음 (2026-11-19)
**LATEST USER-SELECTED S16 DESIGN; DOCUMENTATION ONLY / NOT IMPLEMENTED / NOT RUN.** AG-04 FOR에 의해 모든 국가의 누적 연구력이 동시에 +2 증가하여 기술 선택 자격을 여럿 얻은 경우 **해당 라운드의 행동 순서가 앞선 국가부터**, **그 국가가 이번 효과로 선택할 자격을 얻은 모든 기술 단계를 낮은 단계 순서로 연속 처리**한 뒤 다음 행동 순서 국가가 자신의 대상 단계들을 낮은 단계부터 연속 처리한다. 이 단계 처리는 여러 국가를 단계별로 번갈아 순회하는 E28T A가 **아니다**. 예: 행동순서 A→B, 양국 모두 2·3단계 신규 선택 가능 시 `A-2 → A-3 → B-2 → B-3`. 각 단계별 개인 선택 제한(1장), 전체 공용 카드 선점, 이미 선점된 카드 재획득 금지, 단계별 최소 1개 선택 가능 원형을 변경하지 않는다. 모든 국가의 연구력 +2는 승인된 AG-04 시험 수치 그대로 유지한다.
**AG-04 표결 전 전원 공개 카드 문구 (E28T B 적용)**: “찬성 다수로 통과하면 모든 국가의 누적 연구력이 2 증가합니다. 이 효과로 여러 국가가 동시에 기술 선택 자격을 얻으면 **현재 라운드 행동 순서가 빠른 국가부터**, 해당 국가의 새로 열린 기술 단계를 **낮은 단계부터 모두 선택한 후 다음 국가**가 선택합니다. 기술은 공용 선점 방식이며 각 국가의 단계별 선택 제한이 유지됩니다.”
**사건 감사 계약**: `research_grant(+2 all)`, `turn_order_snapshot`, `eligible_new_tiers_by_country`, `country_selection_begin/end`, `tier_choice`, `card_claim_owner`를 추적하고 정해진 국가별 연속 처리와 공용 선점 일치 검사. 기존 단계 선택 조건이 충족되지 않거나 선택 가능한 적법 카드가 실제로 부족한 경우 임의 지급/대체 카드 생성 금지, 별도 GAP/BLOCKED 감사. 공용 기술 카드 수량·소유권·기술즉시보상·군사즉시승리 기존 경계 보존.
**승인 경계와 후속 절차**: 정치 P1~P12D·산업 E1~E27X 전체, E25A AG01~06 FOR S16 시험승인, E26I CAND-IND-02 G/O/I/VP S16 시험승인, CAND-IND-01 역사 후보, E21C 6장 자동1장/복귀 AND 카드≥21, AG06 R6 FOR 지급0/환불0·AGAINST/NO_EFFECT·TIE_VOID 구분, 공유 I 50G, E13T 반복 실구매/U와 DEC109, E20P 첫 PASS-FEASIBILITY 불변. 설계 종료 → 총감독 독립 감사 → 규칙 main 병합 완료 확인 → 총감독 별도 실험 지시 → **새 실무 세션** 검증/실험. 본 PR은 Draft 미병합. 공식DEC, main, 엔진, S8~S15 프로필 수정·실험 실행 금지. 현재 **NOT RUN**.
**NEXT S16-Q-E29W (미선택)**: AG-04가 안건 단계에서 '즉시 일꾼 +1' 기술을 선점시켜 지급될 때, 행동 단계가 이미 종료된 상태에서 당R 일꾼을 어떻게 처리할지. A(추천) **기존 라운드 한정 즉시 일꾼 지급·R 종료 소멸 원칙대로 지급하되 새로운 행동 단계는 열지 않아 미사용 소멸**; B 일꾼 기술에 한해 차기R로 1기 이월하는 *신규 예외* 검토(기존 수명/행동 경제 변경); C 안건 뒤 추가 행동 미니단계를 허용하는 *신규 예외* 검토(안건→산업→DEC109 기존 원자와 선점·군사 종료 경계 재설계 필요). 어느 안도 현재 단계에서 구현/실험 또는 자동 규칙 승격을 허용하지 않음.


---
## S16-Q-E29W 사용자 A + 추가 의견 (2026-11-19) — 안건 단계의 일회용 일꾼 지급·미사용 소멸

**최신 사용자 선택 S16 설계 / 추가 의견 우선 / OFFICIAL DEC 아님 / 문서 전용 / NOT IMPLEMENTED / NOT RUN.**

- AG-04 FOR 결의 시 **모든 국가 누적 연구력 +2**(E25A S16 시험값)를 먼저 동시에 반영하고, E27X·E28T B에 따라 **현 라운드 행동 순서가 빠른 국가부터 국가별 새 기술 단계의 낮은 단계→높은 단계 선택을 모두 마친 뒤 다음 국가**로 진행한다. 각 카드의 기존 기술 소유권·단계당1개·공용 선점·저단계 우선 제약 유지. 우선순위는 AG-04 안건 카드에 **표결 전 전원 공개**.
- 그 과정에서 기존 **1회용 일꾼 1기 즉시 지급 기술**을 취득하면 **실제로 지급 원자를 기록**한다(지급을 아예 생략하거나 카드 보상을 다른 효과로 교환하지 않음). 다만 이미 **일꾼 놓기/행동 단계가 끝난 안건 단계**이므로 그 일꾼을 배치·행동에 사용할 수 없다. **같은 라운드 종료 시 미사용 일꾼이 소멸**하며 사실상 효용0. 다음R 이월0, 행동 단계 재개0, 추가 행동0, 대체 보상0.
- 기술 카드는 원형의 적법한 조건과 선점·소유 기록대로 획득한다. 일꾼의 무사용 소멸은 **기술 취득 취소/재선택·새 기술 카드 생성·연구력 환급**의 사유가 아니다. 기존 기술의 게임당 1회 즉시 지급 취급 역시 유지한다.
- **검증용 독립 사건원장**: `TECH_CLAIM` → `WORKER_GRANTED(source=technology,amount=1,phase=AGENDA)` → `WORKER_UNPLACED_ACTION_PHASE_CLOSED` → `WORKER_EXPIRED(round_end,amount=1,carried=0)`. 이벤트 이름은 **문서상 제안 로그 계약**이며 엔진 이벤트/API의 구현·승인이 아님. 지급·만료 두 사건을 모두 남겨 '아예 지급되지 않음'과 구분한다.
- 동 라운드 안건 뒤의 **산업 개발 단계는 별도의 일꾼 배치 단계가 아님**. 새 일꾼으로 산업 추가 개발·배치·군사 즉시승리 자기턴 검사 등을 만들어내지 않는다. 기타 기술 즉시 보상은 각 해당 카드의 기존 원형·기존 원자 경계에 따르며, 이를 바꾸는 신규 규칙은 별도 승인 필요.
- S16 정치 P1~P12D, 산업 E1~E28T 사용자 결정·E25A 대표6장 FOR 수치 S16 시험승인·E26I CAND-IND-02 G/O/I/VP S16 시험승인·CAND-IND-01 역사 미승인 후보를 보존한다. 6장 임시 단일 자동 추첨/전부 AGAINST NO_EFFECT, FOR vs TIE_VOID vs AGAINST 별개, AG-06 R6 FOR/NO_R7/실현0/투표비용 환불0, `검증 완료 AND 카드수≥21` 시 단독의장3장중1장 선택 복귀, 공유 영향력50G, E13T 원유 반복 구매의 구매별 U 발행 및 DEC109 유지비→유효M→U 정산·군사즉시종료 U소멸, E20P 실제4국6R 정상완주 경제 산업5단계 1회+독립원장 PASS-FEASIBILITY만 존재증명, 모두 불변.
- **변경·검증 금지**: 이 결정은 S16 Draft PR #13 제안 문서에만 기록한다. 공식 DEC 발행/수정, main 병합, 코드/엔진, 기존 S8~S15 시험 프로필, AI/시뮬레이션/실험 실행 **없음**. 설계 종료 → 총감독 독립 감사 → 정립된 규칙의 main 병합 완료 확인 → 총감독 별도 실험 업무 지시 → 새 세션 실험/검증이라는 사용자 순서 유지. 실험 상태 **NOT RUN**.

### NEXT S16-Q-E30R (미선택) — AG-04 다중 기술 획득 중 카드의 즉시 효과 적용 경계

이미 E28T B에 따라 먼저 선택권을 얻은 국가는 기술을 낮은 단계부터 연속 획득한다. **기술의 각 즉시 효과를 언제 원자 완료하고 다음 카드를 선택할지**를 명확히 할 필요가 있다.

- **A(추천)**: 기술 1장 선택 → 그 카드의 기존 즉시 효과를 적법 원자에서 완결 → 다음 기술 선택. E29W의 일꾼은 지급 기록되지만 안건 시점의 추가 배치는 없고 R 종료 소멸. 기존 '즉시 효과'와 가장 일관적이지만 보상에 따라 뒤따르는 선택 자격·자원 상태가 달라질 수 있어 오라클 감사 필요.
- **B**: 해당 국가가 자격을 가진 기술 카드를 모두 **먼저 선택·선점**한 다음, 선택한 카드의 즉시 효과를 단계 순서대로 일괄 완료. 중간 효과가 후속 선택에 개입하지 않아 단순하나 기존 기술 즉시효과 타이밍의 *신규 예외*가 되어 충돌 감사 필요.
- **C**: 모든 국가의 기술 카드 **선택/선점**이 끝난 뒤 카드별 즉시 효과를 처리. 선택과 보상 분리로 다국 공정성은 높일 수 있으나 기존 '즉시' 규칙을 더 넓게 변경하므로 강한 변경 승인·감사 필요.

**사용자 추가 의견이 선택지 원형보다 우선**. 이 질문은 기존 기술 원형의 상세 처리 순서와 충돌 여부를 감사하기 위한 것이며, 어느 안도 공식 DEC·엔진·실험의 자동 승인으로 간주하지 않는다.


---
## S16-Q-E30R — 사용자 A / 추가 의견 없음 (2026-11-23)

**최신 사용자 선택: 기술 1장 선택 → 그 카드의 기존 즉시 효과 완결 → 다음 기술 1장 선택.** AG-04는 E25A 시험승인 연구력 +2를 모든 국가에 적용한 뒤 E27X 행동순서 및 E28T B 국가별 연속 선택을 따른다. 현재 차례 국가에서 새로 열린 기술 단계를 낮은 순서로 처리하되, 각각 `ELIGIBILITY_CHECK → TECH_CARD_SELECTED_AND_CLAIMED → CARD_IMMEDIATE_EFFECT_RESOLVED → STATE_COMMIT → NEXT_TIER_CHECK` 경계로 순차 처리한다. 즉시 효과를 뒤로 모으는 E30R B/C는 채택하지 않는다. 선택·선점과 효과의 원자 완료 이전에 후속 카드 선택, 타국 개입이나 구매를 임의로 허용하지 않는다. 기존에 허용된 **완료된 개별 효과 사이**의 원자 경계 원형만 보존한다.

**E29W 그대로**: 안건 단계에서 일꾼 지급 기술을 취득하면 실제 +1 지급 사건을 기록하지만 행동 단계는 재개되지 않고 배치0·동R 종료 소멸·차기R 이월0. 기술 선택 자체는 유효하며 임의 보상 교환·환급 금지.

**독립 오라클 항목**: `round_action_order_snapshot`, `country_batch_sequence`, `tier_ascending`, `tech_owner_before_after`, `effect_before_next_choice`, `immediate_resource_and_VP_delta`, `unplaced_worker_expiry`, `shared_card_uniqueness`를 분리 재생·검산할 것. 기술 단계별 선택 1개, 낮은 단계 우선, 공용 선점 및 기존 효과 타이밍을 위반하면 FAIL-RULE(향후 실행 시); 현재 NOT RUN. 카드 즉시 효과가 새로운 선택 자격을 추가로 열거나 보상 기준을 바꾸는 경우는 별도 결정을 요구하는 **OPEN-08**이며 자동 재귀 선택 규칙을 발명하지 않는다.

**권위 보존**: P1~P12D, E1~E29W 전 결정과 E25A AG-01~06 FOR 수치 S16 시험승인, E26I CAND-IND-02 5단계 G/O/I/VP S16 시험승인, CAND-IND-01 역사 후보; E21C 6장 1장 자동추첨 및 검증 완료 AND 카드≥21 때만 3장중1장 복귀; AGAINST/NO_EFFECT·TIE_VOID·R6 AG06 FOR/NO_R7/지급0/환불0의 구별; 공유50G, E13T 실구매 U, DEC109, E20P 독립원장 4국6R PASS-FEASIBILITY 모두 보존한다. 공식 DEC·main·엔진·기존 시험프로필 변경/실험 없음. 설계 완료 → 총감독 감사 → 규칙 main 병합 → 총감독 별도 지시 → 신규 실험 세션 순서 유지.

### NEXT S16-Q-E31C (미선택) — AG-04 처리 도중 추가 기술 단계 자격 발생 시 처리 범위

AG-04로 기술을 선택하고 그 기술의 즉시 효과를 완결했더니 **처음 AG-04 +2 직후에는 열리지 않았던 기술 단계**의 자격까지 새로 발생하는 경우에 한해, 이 신규 자격을 기존 국가별 배치 안에 포함할지 정한다. 실제 기술 카드가 이런 효과를 갖는지/기존 기술 정본에 별도 의무 순서가 있는지는 감사 대상으로 남기며, 카드/수치를 만들어 사실로 가정하지 않는다.

- **A안(추천, 기존 규칙 허용 범위 조건부)**: 각 기술 효과 완결 후 현재 연구력으로 자격을 재판정하여 **현재 국가의 배치에서** 새로 열린 높은 단계까지 낮은 순서로 이어 선택; 단계당1개·선점 규칙 유지. 기존 즉시 단계 보상 트리거와 대조 필요.
- **B안**: AG-04 최초 +2 직후 생긴 선택 대상만 현재 배치에서 처리하고, 연쇄 즉시 효과로 새로 생긴 단계는 기존 통상 기술 트리거가 처리하는 시점으로 넘긴다. 시점 분리로 순서가 복잡해질 수 있음.
- **C안**: 기존 기술 정본에 명시된 연쇄 처리 경계만 적용하고 미명시 상황은 BLOCKED로 총감독 감사에 이관. 신규 확정은 미룸.

선택 전 신규 연쇄 기술 선택 또는 시점 예외가 승인된 것이 아니다.


---
## S16-Q-E31C 사용자 A / 추가 의견 없음 (2026-11-23) — AG-04 연쇄 기술 단계 자격

**현행 최신 S16 설계 결정. 공식 DEC 또는 엔진 승인 아님.**
- AG-04 찬성 시 **모든 국가 누적 연구력 +2**를 적용한 다음, E28T B에 따라 이번 R의 **행동 순서가 앞선 국가의 기술 처리 배치(batch)를 먼저 완료**한다. 그 국가 안에서는 현재 적법하게 해제된 기술 단계 중 아직 선택하지 않은 **가장 낮은 단계부터** 진행한다.
- E30R A: **기술 카드 1장 선택/선점 → 해당 카드 즉시 효과 완결 → 상태 확정 → 현재 누적 연구력 및 모든 기존 선택 조건 재평가**. 즉시 효과로 AG-04 최초 +2 직후에는 열리지 않았던 **더 높은 연구 단계**가 새롭게 적법하게 열렸다면, **같은 국가의 현재 batch에서 그 단계까지 연속 선택**하고 나서야 다음 행동순서 국가로 넘어간다. 각 단계당 그 국가 선택1개, 카드 공용 선점, 기존 단계별 최소1개 선택 보장 및 낮은 단계부터 처리 규칙은 그대로다. 이미 처리한 단계 재선택 불가.
- **범위 제한**: 실제 카드에 연구력을 추가 증가시키는 효과가 있는지 확인하지 않았으므로 위 내용은 **해당 사건이 실제로 발생하는 경우에만 적용되는 조건부 규칙**이다. 가상의 카드 효과/연구력 수치를 새로 생성하거나, 즉시 효과가 연구력 이외의 새 자격을 창출하는 임의 연쇄를 자동 승인하지 않는다. 기존 기술 정본의 단계별 임계/발동/선점과 충돌하는지 총감독 감사 GAP으로 유지한다.
- **예시 (설명용, 콘텐츠 아님)**: 현R 행동순서 A→B. AG-04로 A가 2단계를 얻고 A의 해당 카드 **실제 적법 즉시 효과**로 3단계가 새로 열렸다면, A 2단계 카드 즉시 효과 완결 → A 3단계 선점/즉시 효과 완결 → B의 적법 기술 선택. 다만 B가 먼저 공용 카드를 선점했거나 단계 제약이 있는 경우 기존 소유권·선점 조건을 우선해 임의 중복 지급하지 않는다.
- **감사용 사건 원장**: `agenda_resolution=FOR`, `research_grant=+2_each`, `round_action_order_snapshot`, `country_batch_begin`, `tier_eligibility_before`, `tech_claim`, `immediate_effect_commit`, `research_after`, `tier_eligibility_after`, `new_tier_enqueued_if_legal`, `country_batch_end`. 오라클은 매 기술 선택 직전 자격·기존 선택 이력·공용 소유권을 독립 재평가하며 같은 단계/카드 중복, 무한 반복, 효과 미완료 후 다음 선택을 허용하지 않는다. 이벤트 이름은 미래 검증 명세이지 코드/API 생성이 아니다.
- **E29W 불변**: 안건 단계의 일회용 일꾼은 실제 지급 기록 후 일꾼놓기 단계 종료로 사용0, 같은 R 끝에 소멸, 이월·추가 행동·대체지급0.
- **권위·보존**: 정치 P1~P12D, 산업 E1~E30R 사용자 선택과 E25A AG01~06 FOR 시험승인·E26I CAND-IND-02 G/O/I/VP S16 시험승인, CAND-IND-01 역사 후보 모두 보존. AG06 R6 FOR/NO_R7/실현0/투표비용환불0, AGAINST/NO_EFFECT/TIE_VOID 분리, 임시6장 자동1장/검증 완료 AND 카드≥21일 때만 의장3장 중1장 복귀, 공유50G 영향력, E13T 합법 원유 반복구매 U/DEC109, E20P 4국6R 독립원장 정상완주 PASS-FEASIBILITY 게이트 불변.
- **변경 금지 및 작업 순서**: 문서 전용·Draft PR #13 미병합, 공식 DEC·main·엔진·기존 S8~S15 시험프로필·실험 변경0 / S16 신규 테스트 NOT RUN. 설계 완료 → 총감독 독립 감사 → 사용자 정립 규칙 main 병합 완료 확인 → 총감독 별도 실험 지시 → **새 실험 세션** 원칙 유지.

### NEXT S16-Q-E32G (미선택) — 총감독 인계 이전 설계 GAP 점검의 우선 범위

- **A(추천)**: S16 정치·산업·AG01~06·연구·군사·U의 **남은 미결정/충돌을 전수 정적 감사**하여 `해결 필요 / 정본대조 필요 / 총감독 감사로 이관 가능`으로 분류하고, 실질적 설계 누락만 다음 질문으로 연속 해결. 시뮬레이션/코드 없음.
- **B**: AG-04 기술 카탈로그 및 선점/연쇄 사례만 먼저 집중 감사한 뒤 타 분야 GAP 감사. 정밀하나 전체 설계 종결 판단 지연.
- **C**: 현재 문서 그대로 우선 총감독에게 중간 감사 요청할 인계명세 작성. 설계 누락이 확인되면 후속 S16 설계 재개, 병합/실험 금지 유지.

E32G의 어느 안도 실제 설계 완결, 총감독 승인, PR 병합 또는 실험 권한을 의미하지 않는다.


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
## E46R CURRENT AUTHORITY — AG-04 / E33H-TX A (2026-11-23)
**CURRENT USER-SELECTED S16 DESIGN.** Earlier AG-04 BLOCKED, undefined TX priority, and obsolete candidate wording in this file are **SUPERSEDED HISTORICAL**, retained for provenance, not active rules. E25A +2 is S16-ONLY TRIAL APPROVED, not implemented.

**AG-04 pre-vote public card text:** “국가 연구 지원안 — FOR: 모든 국가의 누적 연구력 동시 +2. 공통 지급 원자 완료 직후 기존 TX-01 소유권 유지; TX 미소유이고 복수 국가가 동시에 최초 적격이라면 이번 라운드 행동 순서가 앞선 국가가 TX를 먼저 단독 선점합니다. 다음으로 행동 순서가 빠른 국가부터 해당 국가의 새 기술 단계를 낮은 단계부터 모두 연속 선택합니다. 기술 1장 공용 선점 후 즉시 효과를 완결하고 연구력·상위 단계·TX 적격 여부를 재검사한 다음, 현재 국가의 합법 기술 batch가 끝나면 다음 국가로 진행합니다. 단계당 1장 및 공용 선점 제한은 유지합니다.”

**Atomic precedence:** (1) all countries research +2 simultaneously; (2) after shared grant, check TX unowned/eligible; (3) multiple first-time eligible countries: current-round action-order leader claims TX, never reassign already owned TX; (4) countries in action order, each lower eligible tier first; (5) claim exactly one legal shared card and complete its immediate effect; (6) recheck research, newly open higher tiers, TX eligibility; (7) finish current country batch before the next country. Newly unlocked higher tiers after an immediate effect remain in current country batch. Existing research and legal ownership constraints still apply.

**T2-04:** if an agenda technology grants its one-use worker, record actual +1 grant; ACTIONS already ended so no placement or use, no industry/NU placement, expire at current R end without carry. No new action phase. Military immediate victory in lawful own action ends game before AGENDA.

**Cross-reference:** S16_E46R_CURRENT_INTEGRATED_SPEC.md / S16_E46R_CANONICAL_SOURCE_AUDIT.md. Prior passages are historical and not current BLOCKED reasons. DEC-001~165 verbatim audit NOT COMPLETE; S16 implementation and experiment NOT RUN.
