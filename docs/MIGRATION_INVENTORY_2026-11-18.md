# 초기 GitHub 파일 이관 목록 및 선정 근거 — 2026-11-18

상태: **이관 작업 브랜치에서 작성 / PR 병합 전**. 폴더 초기화 README는 변경하지 않았고, `docs/GITHUB_WORKFLOW_POLICY.md`는 선행 PR #1에서 `main`에 병합했다.

기준 브랜치: `main`; 이관 브랜치: `migration/2026-11-18-legacy-to-s13b`.

## 선정 기준
1. **현행 정본:** 최근 승인 상태·사용자 DEC·보류/폐기·실제 GAP를 확인하는데 필요한 자료. 누적 마스터 한 개를 `CURRENT`로 두고 매 세션 최신 문서 복제 금지.
2. **프로필 원형:** S8 k0.10, S9 k0.20, S10 국가/목표/궁극기, S11 시험 추가, DEC165 시험 인수를 별도 보존. 후보를 공식 수치로 승격하지 않음.
3. **실제 실행 및 독립 검증:** 최신 엔진과 기준선(95+80) 재현에 필수인 코드·CSV·검증 JSON. 파일명 두 가지가 필요한 과거 import 호환에 한해 S13 엔진 원본도 보존.
4. **필요한 원문 증빙:** 최초 구조 전환 DEC075, 수치 시험 승인 DEC136, 재현 해시용 S13 업데이트 마스터. 중간 시점 마스터 다수는 최신 누적 마스터 하단에 포함되므로 별도 중복 추가 최소화.
5. **중복·대용량 제외:** 세션 시작 프롬프트, ZIP 중첩 패키지, 재다운로드 복제본, 임시 요약/공지, 여러 번 반복 생성된 로그 원본을 정본 위치에 저장하지 않음.

## 실제 이관 브랜치 파일 29개

### 현행 상태·결정·룰북 (4)

- `00_PROJECT_CONTROL/CURRENT.md`
- `00_PROJECT_CONTROL/MASTER_HANDOFF_CURRENT.md`
- `00_PROJECT_CONTROL/MPR_GAP_AND_TEST_REGISTER_CURRENT.md`
- `01_RULES/RULEBOOK_DRAFT_V0_1.md`

### 시험 승인값과 콘텐츠 (7)

- `02_TRIAL_PROFILES/S8/TRIAL_NUMERIC_BASELINE_V0_1.md`
- `02_TRIAL_PROFILES/S9/SHARED_TECH_CARD_CATALOG_TRIAL_V0_1.md`
- `02_TRIAL_PROFILES/S10/NATION_ASYMMETRY_TRIAL_CATALOG_V0_1.md`
- `02_TRIAL_PROFILES/S10/OBJECTIVE_AND_ULTIMATE_TRIAL_CATALOG_V0_1.md`
- `02_TRIAL_PROFILES/S11/S11_TRIAL_OVERLAY_FINAL.md`
- `02_TRIAL_PROFILES/S13/DEC165_MARKET_TAKEOVER_TRIAL_V0_1.md`
- `02_TRIAL_PROFILES/NUMERIC_DEPENDENCY_AND_TEST_MATRIX.md`

### 실행 엔진 (2)

- `03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py`
- `03_ENGINE/S13_COMPLETE_RULE_ENGINE.py`

### 회귀·독립 오라클·재현 기록 (11)

- `04_TESTS/S13B_INDEPENDENT_REGRESSION.py`
- `04_TESTS/S13B_REPRODUCE_LEGACY.py`
- `04_TESTS/S13B_VERIFICATION_RECORD.json`
- `04_TESTS/S13_ENGINE_REGRESSION_TESTS.py`
- `04_TESTS/S12_EXECUTABLE_TEST_HARNESS.py`
- `04_TESTS/S12_CASE_RESULTS_WITH_ORACLES.csv`
- `04_TESTS/S13_CASE_RESULTS.csv`
- `04_TESTS/S13B_ENGINE_COMPLETENESS_MATRIX.md`
- `04_TESTS/S13_VERIFICATION_RECORD.json`
- `04_TESTS/S13B_CASE_RESULTS.csv`
- `04_TESTS/RUN_VERIFIED_REGRESSION.py`

### 세션별 실험 기준·완료 판정 (2)

- `05_EXPERIMENTS/S14/EXPERIMENT_AND_METRICS_SPEC.md`
- `05_EXPERIMENTS/S13B/SESSION_COMPLETION_SUMMARY.md`

### 역사 원본 보관 (3)

- `06_ARCHIVE/HISTORICAL_MASTERS/MASTER_HANDOFF_DEC075_2026-11-12.md`
- `06_ARCHIVE/HISTORICAL_MASTERS/MASTER_HANDOFF_DEC136_2026-11-17.md`
- `06_ARCHIVE/HISTORICAL_MASTERS/MASTER_HANDOFF_DEC165_S13_UPDATED.md`

## 별도 보관 또는 미이관 자료

- **세션 시작/다음 작업 프롬프트:** `NEXT_SESSION_*.md`, `STANDARD_DEC_RESPONSE_CONTRACT.md`, 세션 복사용 문구. GitHub 파일로 쌓지 않고 사용자 채팅으로 전달.
- **전달 ZIP:** `BOARDGAME_NEXT_SESSION_*.zip`, `S13B_ENGINE_GATE_COMPLETION_PACKAGE_*.zip`, `S14_AI_STRATEGY_BALANCE_HANDOFF_*.zip` 등. 내용 중 정본만 추출하여 저장, ZIP 중복 업로드 제외.
- **대형 원시 이벤트:** `S13_ACTUAL_EVENT_LOG.jsonl` 약 5.9MB, `S13B_EVENT_LOG.jsonl` 약 3.8MB 및 S12 이벤트. Git 기록에는 로그 본문 대신 해시, 테스트 코드, 시드, 재현 명령, 핵심 CSV를 저장. 기존 원본 파일은 기존 첨부/보관 자료에서 유지하며 영구 보관 수단(GitHub Release/외부 저장소)은 추후 결정.
- **중복 마스터:** DEC086/096/109/116/123/130/134/145/156/163/164 등 개별 `MASTER_HANDOFF_*`는 이관 시점별 정본이 아니라 누적 역사 기록. 최신 `MASTER_HANDOFF_CURRENT.md` 안의 역사 부록을 먼저 확인. 필요한 원문이 누락된 사례는 별도 증빙 원본으로 복원할 것.
- **기타 시험 사례 파일:** 최신 GAP/실측 결론에 포함된 오래된 임시 후보 및 세션별 상세 기록은 필요시 관련 작업 PR로 별도 추가. 이번 초기 이관에 포함되지 않았다고 삭제되거나 무효화된 것은 아님.

## 이관 무결성 확인

- GitHub에서 업로드된 `MASTER_HANDOFF_CURRENT.md`, S13/S13B Python, S12/S13/S13B 주요 CSV 등에 대해 **원본 Git blob SHA = 업로드된 blob SHA**를 대조했다.
- 마운트된 원본 파일 조합을 독립 staging 디렉터리에서 재실행하여 S13: 95 PASS, S13B: 77 PASS / 2 SKIP / 1 BLOCKED를 확인했다.
- S13/S13B 재생산 CSV 2개와 JSONL 2개의 SHA-256이 `S13B_VERIFICATION_RECORD.json`의 기존 기대 해시와 전부 일치했다.
- GitHub 폴더 경로 변경 이후에도 실행 가능하게 새 `04_TESTS/RUN_VERIFIED_REGRESSION.py`가 원본을 임시 디렉터리에 복사하여 검증한다. 추후 실제 저장소 체크아웃으로 이 실행기를 재실행하여 저장소 경로 통합을 최종 확인해야 한다.
- **제한:** 인간 플레이·경쟁형 AI·밸런스는 NOT RUN. 원본 DEC001~165 일부 직접 발언 축어 원문은 아직 확인되지 않음.

## 롤백

- 병합 전: 이관 PR을 닫으면 `main` 불변.
- 병합 후: 이관 PR의 병합 커밋을 revert하는 별도 PR 생성. 원본 이전 버전·로그·DEC 기록을 삭제하지 않음.

## 다음 작업

1. PR의 파일 diff/용량/구조를 검토한다.
2. 통합 재현 명령 `python 04_TESTS/RUN_VERIFIED_REGRESSION.py`으로 테스트한다.
3. 승인 후 이관 PR을 `main`에 병합한다.
4. S14 AI 경쟁은 병합된 `main`의 `CURRENT`에서 시작하고 `feature/S14-...` 브랜치에서 수행한다.
