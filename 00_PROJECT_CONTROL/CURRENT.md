# CURRENT — 단일 정본 진입점

업데이트: 2026-11-18 · 상태: **S13-B 엔진 시험 게이트 완료 / S14 전략 AI 테스트 준비**

이 파일의 목적은 최신 진입점을 알려주는 것입니다. 과거 사용자 결정의 축어 원문이나 수치 전체를 복제하지 않습니다.

## 먼저 읽을 파일
1. [GitHub 운영 정책](../docs/GITHUB_WORKFLOW_POLICY.md)
2. [최신 누적 DEC 마스터](MASTER_HANDOFF_CURRENT.md) — DEC-001~165 누적, 과거 원본 포함. 원문 일부 미보유의 한계 확인
3. [현행 GAP 원장](MPR_GAP_AND_TEST_REGISTER_CURRENT.md)
4. [룰북 초안](../01_RULES/RULEBOOK_DRAFT_V0_1.md)
5. [시험 수치 원본](../02_TRIAL_PROFILES/S8/TRIAL_NUMERIC_BASELINE_V0_1.md), [S9 기술](../02_TRIAL_PROFILES/S9/SHARED_TECH_CARD_CATALOG_TRIAL_V0_1.md), [S10 국가](../02_TRIAL_PROFILES/S10/NATION_ASYMMETRY_TRIAL_CATALOG_V0_1.md), [S10 목표·궁극기](../02_TRIAL_PROFILES/S10/OBJECTIVE_AND_ULTIMATE_TRIAL_CATALOG_V0_1.md), [S11](../02_TRIAL_PROFILES/S11/S11_TRIAL_OVERLAY_FINAL.md), [DEC-165](../02_TRIAL_PROFILES/S13/DEC165_MARKET_TAKEOVER_TRIAL_V0_1.md)
6. [최신 실행 엔진](../03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py)
7. [검증 실행기](../04_TESTS/RUN_VERIFIED_REGRESSION.py) 및 [검증 레코드](../04_TESTS/S13B_VERIFICATION_RECORD.json)

## 현재 승인·한계
- 현행 엔진 시험 식별자: `S13B-ENGINE-TRIAL-v0.2`.
- S13 기존 회귀 95 PASS. S13-B 신규 이식·추가 80 중 77 PASS / 2 SKIP / 1 BLOCKED. 기존 역사 #31/32/33의 범위 표시 변경 금지.
- 4국 6라운드 정상 경기에서 N03 거래소 인수 및 수수료 U 원장 검증. 군사 종료 경로도 검증.
- **전체 규칙의 수치가 공식 확정된 것이 아니며, AI 경쟁/장기 승률/인간 재미는 검증되지 않았다.**
- DEC-165 신규 시험값: 인수 성공 `B≥60, G120, 즉시 VP20`, 이후 수수료 U 영구 수령. 역사 DEC-163 제한 시험과 분리.
- S8 원본 최고 기술 VP 계수 `0.10` 불변, S9 시험 오버레이 `0.20`; 모두 공식 승격되지 않음.
- 다음 단계: [S14 실험 지표 계약](../05_EXPERIMENTS/S14/EXPERIMENT_AND_METRICS_SPEC.md)에 따라 국가·정책 교차 AI 경쟁 및 기준선 결과 측정.

## 변경 작업 규칙
`main` 직접 수정 금지 → 별도 브랜치에서 현행 경로 수정 → 테스트 → PR → 검토/승인 후 병합. 파일 추가는 기존 정본이 없을 때만.
PR/채팅에는 브랜치, 기준·결과 커밋, 파일 경로, DEC 영향, 실측 PASS/FAIL/SKIP/BLOCKED/NOT RUN, 롤백 방식을 적는다.
새 세션을 시작하는 **프롬프트 전문은 GitHub 정본에 저장하지 않고 채팅으로 전송**한다.
과거 수집 파일의 목록·선정/제외 사유는 [이관 목록](../docs/MIGRATION_INVENTORY_2026-11-18.md)에 있다.
