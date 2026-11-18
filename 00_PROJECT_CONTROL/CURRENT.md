# CURRENT — 단일 정본 진입점

업데이트: 2026-11-18 · 상태: **S13-B 엔진 시험 게이트 완료 / S14 경쟁형 AI 1차 140경기 실측 이관(PARTIAL 밸런스)**

## 우선 확인
1. [GitHub 운영 정책](../docs/GITHUB_WORKFLOW_POLICY.md)
2. [현행 DEC 누적 마스터](MASTER_HANDOFF_CURRENT.md), [현행 GAP](MPR_GAP_AND_TEST_REGISTER_CURRENT.md)
3. [룰북](../01_RULES/RULEBOOK_DRAFT_V0_1.md)
4. [S8 시험 기준](../02_TRIAL_PROFILES/S8/TRIAL_NUMERIC_BASELINE_V0_1.md), [S9 기술](../02_TRIAL_PROFILES/S9/SHARED_TECH_CARD_CATALOG_TRIAL_V0_1.md), [S10 국가/목표](../02_TRIAL_PROFILES/S10/), [S11](../02_TRIAL_PROFILES/S11/S11_TRIAL_OVERLAY_FINAL.md), [DEC165](../02_TRIAL_PROFILES/S13/DEC165_MARKET_TAKEOVER_TRIAL_V0_1.md)
5. [S13-B 승인 시험 엔진](../03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py), [이전 회귀 기록](../04_TESTS/S13B_VERIFICATION_RECORD.json)
6. [S14 실험 계약](../05_EXPERIMENTS/S14/EXPERIMENT_AND_METRICS_SPEC.md), [S14 경쟁형 AI 결과](../05_EXPERIMENTS/S14/S14_AGGREGATE_METRICS.json), [S14 상세 분석](../05_EXPERIMENTS/S14/S14_BALANCE_FINDINGS.md)
7. [S14 정책 엔진 어댑터](../03_ENGINE/S14_AI_COMPETITION_ENGINE.py), [AI 정책](../03_ENGINE/agents/S14_AGENTS.py), [실행기](../03_ENGINE/runners/S14_SIMULATION_RUNNER.py), [S14 검증](../04_TESTS/S14/S14_REGRESSION_REPORT.json), [GitHub 재현 방법](../05_EXPERIMENTS/S14/S14_REPRODUCE_README.md)

## 실측 및 승인 범위
- **S13 역사 기준선:** 95 PASS. S13-B: 77 PASS / 2 SKIP / 1 BLOCKED; S11 역사 37 PASS / 2 SKIP / 1 BLOCKED.
- **S14 이전 실제 실행 기록:** 7종 정책, 140/140 실제 4국6R 정상 종료, 군사 승리0, 시장 인수 성공0, 128개 정책 배치, 드래프트 순열24/24.
- **U 이벤트 회계:** 이벤트36,636건 위반0, U 발행4,878 = 지급4,878 + 소멸0 + 잔액0.
- **TX 소유:** 최종 집계 JSON 기준 **100경기**. 기존 S14 마스터의 '99' 기록과 상충하므로 원본은 보존하고 교차 대조 기록 남김.
- **S14 1차 기록:** 기존 140경기 CSV·집계·시드는 역사적 기준선으로만 유지. `random_legal` 기술 카드 선택 함수가 로그/실행을 위해 두 번 호출된 결함이 있어 원본 기술 선택 결정 로그를 실제 실행의 확정 증거로 사용할 수 없음.
- **S14 RNG-LOG-FIX-v0.2 후속 코드:** 기술 카드 선택 1회 생성·동일 객체를 로그/엔진에 사용. 별도 `S14-RNGFIX-` 경기 ID·출력, 과거 S14 승률과 병합 금지.
- **2026-11-18 PR #3 보완 실측:** GitHub 경로에 맞춘 격리 회귀 S13 95 PASS, S13-B 77 PASS/2 SKIP/1 BLOCKED 및 역사 해시 4종 일치; S14 어댑터 11 PASS; 수정 RNG 로그-실행 일치 8개 경기·195회 random_legal 선택·51개 실제 카드 선점 대조 PASS. 별도 CLI smoke 6 NORMAL. 전체 역사 140경기는 **재실행하지 않음**. 자세한 증거는 [PR #3 감사 기록](../04_TESTS/S14/S14_PR3_AUDIT_VERIFICATION.json) 참조.
- **승인:** 공식 DEC 변경0, 기존 시험 수치 변경0, S14 규칙 수치 패치 NOT RUN. 전략 능력 편향이 있어 수치 밸런스 확정 불가. 인간 플레이/시간 NOT RUN.
- **대형 로그:** 원본 3.8MB S14 아카이브와 이벤트 JSONL gzip은 Git에 중복 등록하지 않음. SHA 및 출처는 [이관 출처](../05_EXPERIMENTS/S14/MIGRATION_PROVENANCE.md)에 보관.
- **다음 우선순위:** S14.1 군사 즉시승리·시장 인수 AI 경로 실현, 통제된 paired-seed 비교 후 별도 사용자 승인 필요성 판단.

## 작업 규약
`main` 직접 수정 금지 → 독립 브랜치 수정 → 회귀 확인 → PR → 총감독 및 사용자 검토 후 병합. 공식 승인·시험 수치 자동 승격 금지. 새 AI 세션 지시 전문은 채팅에서 제공하며 GitHub에 신규 프롬프트 파일을 생성하지 않는다.
