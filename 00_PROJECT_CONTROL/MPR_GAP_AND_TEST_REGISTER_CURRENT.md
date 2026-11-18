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
