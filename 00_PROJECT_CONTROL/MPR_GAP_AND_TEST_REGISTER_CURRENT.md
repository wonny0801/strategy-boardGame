# MPR GAP & TEST REGISTER — CURRENT (S14 이관 증분)

> S14 결과는 이관 브랜치에서 검토 중이며, 병합 전까지 main의 S13-B 정본은 유지한다. 과거 상태 행을 삭제하거나 자동 PASS 처리하지 않는다.

# MPR GAP & TEST REGISTER — S14 2026-11-18

| 우선순위 | ID | 상태 | 관측/다음 단계 |
|---|---|---|---|
| P0 | S14-INPUT-INTEGRITY | PASS | 24첨부, 매니페스트 23/23 크기·SHA 일치; 매니페스트 자체 별도 |
| P0 | S14-REGRESSION | PASS | 사전/사후 S13 95 PASS, S13B 77 PASS/2 SKIP/1 BLOCKED, SHA 4종 일치 |
| P0 | S14-INTERNAL-ACTOR | PATCHED S14 ONLY | 불법 배치 후 `_actor` 누수 사전 거부. 원본 불변, 독립 11 PASS + 해시시드 교차 8/8 |
| P0 | S14-COMPETITIVE-COMPLETE | PASS scoped | AI 이질 정책 4국6R 140/140, 128배치, 24 드래프트. 난수·경기 이벤트 보존 |
| P0 | S14-U-LEDGER | PASS scoped | 36,636 이벤트 전건 불변, U발행=4878 지급=4878 소멸=0 |
| P0 | S14-MARKET-STRATEGY | OPEN / NOT OBSERVED | 시장 예약327, 성공0. S13B 단독 정상 소유국 검증과 구분 |
| P0 | S14-MILITARY-STRATEGY | OPEN / NOT OBSERVED | 전투 AI 정상 완주하지만 군사 즉시 승리0; 경로 탐색 개선 필요 |
| P1 | S14-STRATEGY-BALANCE | PARTIAL | 정책 vs 국가 교차 통계와 paired 정책 개선 있음; 정책 강도 편향으로 게임 수치 불균형 확정 금지 |
| P1 | S14-NUMERIC-PATCH-PAIR | NOT RUN | 충분한 인과/전략 성능 근거 없어 원본 수치 변경0·후보 없음 |
| P1 | S14-TIER-EXHAUSTIVE | NOT RUN | T2~T4 전체 경합·모든 선택조합 전수 미실시 |
| P1 | S15-HUMAN | NOT RUN | 인간 플레이·재미·60~120분 실제 시간 미실시 |
| P2 | S14-DEC-TRANSCRIPTS | VERIFICATION NEEDED | DEC001~165 일부 축어 원문 미첨부, 기존 한계 상속 |

**역사 보존:** S11 #31,32 SKIP, #33 BLOCKED 유지. DEC165은 신규 S13 시험층 한정 인수 활성. S8 TX0.10 / S9 TX0.20 계층 분리, S10/S11 원형/DEC 결정 변경 없음.

---

# 이전 S13-B GAP 원장 (원형 보존)

# MPR GAP & TEST REGISTER — S13B 2026-11-18

| Priority | ID | 상태 | 실측 증거/후속 |
|---|---|---|---|
| P0 | S13B-K4-HISTORY | RESOLVED within historical contract | S13B 원본 오라클 37 실행 PASS; 원본 #31/#32 SKIP, #33 BLOCKED **유지**. S13B 엔진에 40건 ID 전부 대응. turn(g,n) 함수 우회 금지 |
| P0 | S13B-K5-DRAFT | RESOLVED tested coverage | 24/24 순열 PASS, 목표 선택 거부, 첫/후속 행동번호 동률 및 중복거부 PASS |
| P0 | S13B-K7-CONTENT | RESOLVED tested coverage | S13 95 PASS + S13B 40 신규 PASS; T1 4국 합법 경합; 기존 기술16/TX/NU8/업적3 실측 |
| P0 | S13B-MARKET-NORMAL | RESOLVED actual match | 시장 소유 N03 정상 4국6R 96회 행동 정상 종료, U27 발행=U27 지급, 사후 B 하락 보유권 유지 |
| P0 | S13B-U-LEDGER | RESOLVED tested paths | 891 이벤트 원장 불변, 인수전 U3 승계, 인수비용 U0, 이후 구매 U3, 매 라운드 소유주 정산 |
| P1 | S13B-EXHAUSTIVE | NOT RUN | 전체 기술 단계 2~4의 다국 경합 조합/전체 가능한 상태공간 탐색은 하지 않음. 추가 검증 권고 |
| P1 | S14-STRATEGY | NOT RUN | 경쟁형 전략 AI 다수 시드, 악용 우세 정책, 승률/시간 측정 |
| P1 | S15-HUMAN | NOT RUN | 사람 플레이·UX·실제 소요시간 |
| P2 | S13B-DEC-TRANSCRIPTS | VERIFICATION NEEDED | DEC-001~165 일부 축어 원문 미첨부. 제공된 16개 입력을 무손실 보존하나 모든 DEC 문구 원문 동등성 감사 불가능 |

**규칙 상태:** 공식 구조/시험용 승인/보류/폐기 분리는 S13 전본 유지. DEC165 신규 시험 프로필에서만 DEC075 인수 조건 시험 활성. 이전 S11 DEC163 인수 제외 및 S12 역사 테스트의 SKIP/BLOCKED 데이터 불변. S8 원본 TX k0.10, S9 오버레이 TX k0.20, 공식수치화 false. 테스트 범위 밖 항목은 PASS로 보지 않는다.
