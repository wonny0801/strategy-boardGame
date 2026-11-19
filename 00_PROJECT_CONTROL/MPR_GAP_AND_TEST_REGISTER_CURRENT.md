# S14.7 실험 GAP — 총감독 감사 전, 2026-11-19

| 우선순위 | 게이트 | 상태 | 증거·미완료 |
|---|---|---|---|
| P0 | S14.7-G1-HISTORY-117 | PASS | S14.5 384경기 원형 재현, 중후반 인수117(4R43/5R73/6R1), 사건 후 소유 U2622G, 주인 승리1/117. 역사/신규 표본 혼합 금지 |
| P0 | S14.7-G2-POLICY-ISOLATION | PASS | 경제 담당 AI 시장 예약 행동만 suppress, B 동일 시장 기본 정책 허용, 군사·상대 정책 및 엔진 원형 유지 |
| P0 | S14.7-G3-COMPETITION | PASS | 신규 96조건×2정책×2군=384 경기, 정상384/군사0, 신규 오라클 오류0 |
| P0 | S14.7-G4-OWNER-FEE | PASS (관측 범위) | 신규 B 인수69·A 인수0, 중후반 소유국 U1,503G, G120/일꾼1/VP20 원자 및 수익권 기계적 차단 독립 검증 |
| P0 | S14.7-G5-MILITARY-CAUSAL | PARTIAL | 군사국 U B−A candidate −12.03G, counter −6.09G. M 변화 서로 다른 방향; 양 군 군사 즉시 종료0, 승률 효과 NOT ESTABLISHED |
| P1 | S14.7-G6-ECONOMY-VALUE | PARTIAL | 경제국 VP B−A +8.00/+5.71, 신규 경제국 우승0; 기회비용·인수 자체 승률 매개효과 입증 미완 |
| P1 | S14.7-G7-ITT-INFERENCE | PARTIAL | 전체 paired 비교, 정상근사 구간 및 역할/상대 층화; 희귀 군사·경제국 승률 0건의 퇴화 CI는 증거 아님. 사후 인수 성공 승률 인과 주장 금지 |
| P0 | S14.7-G8-REPLAY | PASS (실행 범위) | S13 95, S13B 77/2SKIP/1BLOCKED, S14 RNG/8006/엄격CI/13005/15036, 독립 U 사건 검증, source/replay SHA 및 Actions artifact |
| P1 | S14.7-MARKET-OWNER-MIL-END | NOT OBSERVED (신규) | 시장 소유 존재 군사 즉시 종료는 이번 신규 384경기 미관측; 역사 13005는 별도 PASS |
| P1 | S14.7-SUPERIOR-STRATEGY | NOT ESTABLISHED | 4~6R 인수의 수익권 탈취 효과는 분명하나 군사국 승률 하락 및 경제국 승리 우위 미입증. 사용자 승인 전 수치 패치 금지 |

아래의 S14.5 및 이전 증분은 당시 역사 정본으로 수정 없이 유지. 현행 검증 세부: `05_EXPERIMENTS/S14_7/README.md` 및 PR #10. 총감독 감사 전 `main` 직접 병합 금지.

---

# MPR GAP & TEST REGISTER — S14.5 실험 증분 (2026-11-19; 미병합 검토용)

| 우선순위 | ID | 상태 | 증거/제약 |
|---|---|---|---|
| P0 | S14.5-UNOWNED-MILITARY-U | PASS (관측 범위) | 신규 384경기 미인수 군사 단독 선두 수령 U 22,272G; 원유 유지비 이후 군사 순위로 독립 확인 |
| P0 | S14.5-MARKET-U-TRANSFER | PASS (관측 범위) | 신규 인수117·소유국 정산 U 2,622G. 소유권 영구, 인수 전 U 승계, 종료시 소멸 오라클 |
| P0 | S14.5-ROLE-AGENTS | PASS (개발/실행) | 군사 비인수·시장 견제·적응형 AI opt-in 정책, 규칙·수치 변경0 |
| P0 | S14.5-FOUR-NATION | PASS (최종 실행 범위) | 96 고유 조건×4군=384경기, 정상369·군사15, 신규 오류0, 최종 Actions 44431791898 원시 이벤트 보관 |
| P0 | S14.5-EARLY-TAKEOVER | NOT OBSERVED | 신규 1~3R 거래소 인수0. 조기 인수 전략의 효과 판단 불가 |
| P0 | S14.5-MARKET-OWNER-MIL-END | NOT OBSERVED (신규) | 신규 소유국 존재 군사 종료0. 역사 `13005` 타국 결합 회귀 PASS는 별도로 유지 |
| P1 | S14.5-COUNTERPLAY-CAUSALITY | PARTIAL | 인수국이 비소유 군사 선두의 기계적 U 수익권을 차단한 실제 회계 증거 있음. 군사국 승률에 대한 인과적 결론 없음 |
| P1 | S14.5-ROLE-ROBUSTNESS | PARTIAL | 국가·배치별 역할 승률, 행동 기회비용, U 수령 이후 군사투자 사건 분리 기록. 군사국 직접 인수의 승률상 우위 미검증 |
| P0 | S14.4-STRATEGY-INTENT | CORRECTED | 총감독 감사에 따라 S14.4 Planning을 기본 군사 최적전략으로 채택하지 않음. 정상279/군사9, 동일국 NOT OBSERVED 유지 |
| P2 | S14-DEC-ORIGINALS | VERIFICATION NEEDED | 일부 DEC 축어 원문 미보유, 자동 복원/승격 금지 |

기존 S13/S13B·S11 SKIP/BLOCKED·S14~S14.4 역사 원장, 테스트/수치 기록을 아래에 원형 보존한다. S14.5 CI 최종 증거·G1~G8 정량 판정은 `05_EXPERIMENTS/S14_5/README.md`에 기록하며 총감독 감사 전 병합 불가.

---

# MPR GAP & TEST REGISTER — CURRENT (S14 이관 증분)

> 기존 S13-B 역사 회귀/경계 제외 상태는 수정하지 않는다. S14 역사 140경기 통계는 실측 그대로 보존하되, 기술 선택 로그의 알려진 한계는 별도로 명시한다.

# MPR GAP & TEST REGISTER — S14 2026-11-18

| 우선순위 | ID | 상태 | 관측/다음 단계 |
|---|---|---|---|
| P0 | S14-INPUT-INTEGRITY | PASS | 24첨부, 매니페스트 23/23 크기·SHA 일치; 매니페스트 자체 별도 |
| P0 | S14-REGRESSION | PASS (역사 + PR3 재실행 범위 구분) | 역사 S14 사전/사후 S13 95, S13B 77/2 SKIP/1 BLOCKED; PR #3 보완 중 S13 95, S13B 77/2/1 별도 재실행, 4개 이벤트/CSV SHA 일치 |
| P0 | S14-INTERNAL-ACTOR | PATCHED S14 ONLY | 불법 배치 후 `_actor` 누수 사전 거부. 원본 불변, 독립 11 PASS + 해시시드 교차 8/8 |
| P0 | S14-COMPETITIVE-COMPLETE | PASS scoped | AI 이질 정책 4국6R 140/140, 128배치, 24 드래프트. 난수·경기 이벤트 보존 |
| P0 | S14-TECH-LOG-P0 | FIXED FOR FUTURE / HISTORICAL LIMIT | 원본 기술 선택 함수가 기록·실행에서 2회 호출되어 random_legal RNG 중복 소비; 기존 140경기·결정 로그 소급 변경 금지. S14-RNG-LOG-FIX-v0.2의 8개 실제 경기 195회 random_legal 선택·51기술 선점 대조 PASS, 별도 CLI 6경기 NORMAL; 이전 승률과 합산 금지 |
| P0 | S14-PR3-AUDIT | PASS scoped | S13 95 PASS, S13B 77 PASS/2 SKIP/1 BLOCKED, S14 어댑터 11 PASS; 입력 SHA와 역사 재생 해시4종 일치. 증거 `04_TESTS/S14/S14_PR3_AUDIT_VERIFICATION.json` |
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
