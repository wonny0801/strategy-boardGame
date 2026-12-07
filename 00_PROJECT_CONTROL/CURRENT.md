# CURRENT — 총감독 9 정치 시스템 결정 (2026-12-07)

- 연구 분야 PR #25 사용자 승인 및 병합 완료: main d57bc77c178a115315c9f0814e956236ea375b40. 조기 완주 자체는 기획 결함으로 판단하지 않으며 수치 유지; 실제 경쟁 및 통합 밸런스 미검증.
- 정치 P01~P09 사용자 결정 및 P10 산식 감사: [RULEBOOK DRAFT v0.2 §8](../01_RULES/RULEBOOK_DRAFT_V0_2.md). 정기 골드 생산 30% 이하 중단, 10% 이하 모든 골드 획득 금지(10% 초과 즉시 해제, 소급 없음), 원유 제외. 영향력 지지율 25%당 1개, 자신의 합법적 차례 구매 가능(가격 50G 후보), 의장 즉시 5VP, 6종 안건 비복원 자동 채택, 의장 마지막 공개 찬반 투표(0표 허용, 기권 없음), 동률 무효 및 반환 없음. 차기 확장 20종 이상/의장 후보 선택권은 이번 테스트 미적용.
- 기초 검증: 20,303개 산식 확인 오류 0(0~100 지지율 및 각국 0~4표 한정 투표 조합). 실제 게임/엔진/정식 밸런스 NOT RUN. 폭동 중 공유 적립금 처리, 복합 효과 순서, 영향력 구매 가격 및 통합 수치는 후속 단계에서 결정. 다음 협의: 군사.
- 변경은 룰북/CURRENT 2개 문서만, main 병합 사용자 별도 승인 필요. PR #17 및 과거 기록 보호.

---

# CURRENT — 총감독 9 연구 시스템 결정 (2026-12-07)

- 연구 R01~R11 사용자 결정 및 R12 독립 경로 감사: [RULEBOOK DRAFT v0.2 §6](../01_RULES/RULEBOOK_DRAFT_V0_2.md#6-연구-및-기술--r01r11-사용자-결정-2026-12-07). 20칸, 기술 위치 4/8/13/20, 4/4/4/1종, 기본 최종 위치×2 VP, 최종 독점 즉시 30VP, 중간 보상 B안(완주 60G/O4), 발동·획득·연쇄·동시·취소 규칙 확정. 이름 가칭, 시작 위치 0 후보는 공통 시작 조건에서 종결.
- 독립 경로 계산 수행: 가속 기술 3종 선점 시 2R 완주 가능(일꾼 10기 예시), 6R 최소 연구 일꾼 8기(경쟁/비용 제약 제외). 통합 수치 단계 및 테스트에서 조기 독점·기술 선택률 검증 필요. 엔진·실제 플레이테스트·정식 밸런스 NOT RUN.
- 기준 main 25330ad79cd16c4d0f44ce5dc04d0562d7fcd1bf. 연구 문서 변경만 제안; main 병합은 사용자 별도 승인. 다음 협의: 정치·안건. 과거 기록 원형 보존.

---

# CURRENT — 차기 대칭형 테스트 기획 개편 (2026-12-07)

- 차기 기획 기준: [RULEBOOK DRAFT v0.2](../01_RULES/RULEBOOK_DRAFT_V0_2.md). 사용자 확정 구조와 첨부 기획서 수치 후보, 미정 사항을 분리했다. 연구소 제외, 기본 일꾼 5기, 행동당 1~2기, 무제한 골드칸 1개, 군사 1·2위 매 R VP, 연구 트랙 및 안건/산업 단계.
- 문서 변경 전 승인 실행 기준 main: `cffd6e133b5aa040f330e97992e14522c389ac6f` (PR #23). 과거 엔진·시험 프로필·패키지의 권위 및 검증 상태는 변경하지 않음. PR #17 보호 유지.
- 새 설계는 **문서 개편 / 구현 NOT RUN / 밸런스 NOT RUN**. 미정 항목 §11 확정 후 별도 개발 작업; main 병합은 사용자 승인 후. 아래 과거 CURRENT 기록은 원문 보존.

---

# CURRENT — S14.7 중후반 시장 인수 경제 견제 실측 증분 (2026-11-19, PR #10 총감독 감사 전)

- **권위:** 병합된 `main=a95e60e729c1922304be6d3f78575c3a2bb9cd08`이 정본이며 본 S14.7 증분은 브랜치 `feature/S14-7-midgame-counterplay-value`의 미승인 실험 증거. 아래 S14.5 및 이전 본문은 과거 당시 기준의 역사적 기록으로 원형 보존한다.
- S14.6 총감독 교정: 1~3R 인수 강제 탐색 중단, 4~6R 인수의 경제적 전략 가치·군사 수수료 차단 및 전체 정책 효과를 구분해 실험. 군사 전문 AI의 직접 시장 인수 강제 없음.
- S14.5 역사 384경기 재현: 인수 **117**(4R 43, 5R 73, 6R 1), 소유국 U 2,622G, 실제 소유국 승리 1회. 원본 기록과 별도 재현, 합산 금지.
- S14.7 신규 96 고유 시드×2 정책군(candidate/counter)×2 통제군(A 억제/B 허용) = **384 실제 4국 경기**. 신규 거래소 인수 **69건(42+27)**, A 인수0, B 소유국 U 수령 1,503G. 정상384, 군사 즉시 종료0, 경제 담당국 최종 우승0. 모든 신규 오라클 오류0.
- 군사국 U 평균 B−A: candidate −12.03G, counter −6.09G. 군사국 보정 M: candidate −1.27, counter +0.34. 경제국 VP: candidate +8.00, counter +5.71. **군사·경제국 승률에 대한 견제 인과효과 NOT ESTABLISHED**; 군사 승리 관측0이 불가능성·변화0의 증거는 아님.
- 세부 상태·회귀·원시 이벤트·실험 재현·해시: `05_EXPERIMENTS/S14_7/README.md`, `.github/workflows/s14_7_counterplay_verification.yml`. DEC165 시험 B60/G120/+20VP, 승인 원형/과거 S14~S14.6 원본 수정0.
- G1 PASS, G2 PASS, G3 PASS, G4 PASS(관측 범위), G5 PARTIAL, G6 PARTIAL, G7 PARTIAL, G8 PASS(관측 범위). 미해결은 경제국 최종 승률·군사 즉시 승리 인과효과/희귀 분기·인수 대안 행동 기회비용 완전 분해.
- **병합 정책:** `main` 직접 수정·합병 금지. PR #10 총감독 독립 감사 후 승인 범위만 병합 검토.

---

# CURRENT — S14.5 전략 견제 실험 현행 상태 증분 (2026-11-19, PR 검토 전)

> 아래 기존 CURRENT 전문은 이 신규 절 다음에 **원형 보존**한다. 정본은 병합된 main, 이 브랜치는 아직 실험 증거이다.

- 최신 병합 `main` 기준 SHA: `77b00e524d67c2478209c0fdadcffef12ab231cd`; S14.4 총감독 감사 후 전략 목적 교정. **군사 AI에 시장 인수를 강제하지 않는다.**
- S14.1: 군사·시장 AI 전략 가능성 실험(역사 기준선과 분리). S14.2/S14.2-B: 결합·U 종료·8006 경계/엄격 CI 보완, 역사 기록 분리. S14.3: 신규 288경기, 동일국 결합 NOT OBSERVED, `13005` 타국 결합 회귀. S14.4: 신규 288경기(정상279/군사9), 동일국 결합 NOT OBSERVED, G1/G7 PARTIAL, 15036 재현·총감독 범위 한정 감사. 각 세션 원본 실험은 `05_EXPERIMENTS/S14_1..S14_4` 참조.
- S14.5 목적: 미소유 시장 수수료 U → 군사력 단독 선두국; 거래소 인수 뒤 U → 영구 소유국. 군사국 경제 우위와 경제국 견제를 4국 경쟁에서 각각 관찰. 소유권 변경=군사국 승률 하락 **인과적 주장 금지**.
- S14.5 신규 실험 브랜치 `feature/S14-5-strategic-counterplay`: `03_ENGINE/agents/S14_5_COUNTERPLAY_AGENTS.py`, `04_TESTS/S14/S14_5_COUNTERPLAY_COMPETITION.py`, `05_EXPERIMENTS/S14_5/README.md`, Actions 워크플로. 신규 시드 17000..17095, 96조건×4정책=384경기; 병합 정본 수치와 합산 금지.
- 최종 CI 실측 384경기: 정상369, 군사15, 거래소 인수117, 정상 미인수 군사 단독 선두 U 지급 22,272G, 인수국 U 지급 2,622G, 독립 이벤트 오라클 신규 위반0. S14.5 세부 정책별 결과·원시 해시는 `05_EXPERIMENTS/S14_5/README.md`와 Actions [44431791898](https://github.com/wonny0801/strategy-boardGame/actions/runs/44431791898) 아티팩트에서 확인. 1~3R 조기 인수, 신규 시장 소유 상태 군사 즉시 종료는 **NOT OBSERVED**.
- 공식 DEC-001~165, 시험 승인 숫자(S8~S13·DEC165 B60/G120/+20VP), 과거 실행기/엔진/원본 증빙 모두 변경 금지. S11 역사 SKIP/BLOCKED 유지. 본 증분은 **기존 정본 문서 내용을 소급 수정하지 않음**.

---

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
