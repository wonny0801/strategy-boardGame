# S14 1차 AI 경쟁 기준선 — GitHub 경로 재현 안내

## 계보
- 이전 실제 실험: 2026-11-18 S14. 이 파일은 **기존 S14 결과의 이관 설명**이며 140경기를 이번 이관에 재실행한 결과가 아니다.
- 규칙 엔진: `03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py` (기존 main의 검증 원본, SHA256 `150f58a2fcca4ed817ae60a2059f0e72055fa8901396a4fa625f4ec30f5a0544`).
- S14 엔진 어댑터: `03_ENGINE/S14_AI_COMPETITION_ENGINE.py`.
- 정책: `03_ENGINE/agents/S14_AGENTS.py` (과거 실행 원본 SHA256 `c1725178c3ab400d481b09fc9b252a04381d638143135e622ce32bf931836d5a`).
- 원본 140경기 실행기는 GitHub `06_ARCHIVE/S14/S14_SIMULATION_RUNNER_BASELINE_V0_1.py`에 **수정 전 원본 바이트**로 보존됨 (원본 ZIP 멤버 `S14_DELIVERABLES/S14_SIMULATION_RUNNER.py`; SHA256 `7fea1854f6ad7910b9088af4d8a882e6670d201a50eef3cfe353bb63579e1d76`). 현재 `03_ENGINE/runners/S14_SIMULATION_RUNNER.py`는 **기술 선택 RNG/로그 일치 수정판 `S14-RNG-LOG-FIX-v0.2`**. `--out` 필수이고 `S14_RNGFIX_*` 결과와 `S14-RNGFIX-*` 경기 ID만 생성하므로 역사 S14 140경기와 비교/합산 금지.
- Python 표준 라이브러리만 사용. Python 3.10 이상.

## 저장소 루트에서 실행 (bash)

```bash
export PYTHONPATH="$PWD/03_ENGINE:$PWD/03_ENGINE/agents:$PWD/03_ENGINE/runners:$PWD/04_TESTS"
python 04_TESTS/S14/S14_ADAPTER_REGRESSION.py --output /tmp/s14-adapter-audit.json
python 04_TESTS/RUN_VERIFIED_REGRESSION.py --output /tmp/s14-s13b-audit
python 04_TESTS/S14/S14_TECH_LOG_CONSISTENCY_TEST.py --output /tmp/s14-tech-log-audit.json
# 수정판 소규모 신규 smoke (기존 140경기 재실행 아님)
python 03_ENGINE/runners/S14_SIMULATION_RUNNER.py --out /tmp/s14-rngfix-smoke --count 6
```

PowerShell:
```powershell
$env:PYTHONPATH = "$PWD/03_ENGINE;$PWD/03_ENGINE/agents;$PWD/03_ENGINE/runners;$PWD/04_TESTS"
python 04_TESTS/S14/S14_ADAPTER_REGRESSION.py --output "$env:TEMP/s14-adapter-audit.json"
python 04_TESTS/RUN_VERIFIED_REGRESSION.py --output "$env:TEMP/s14-s13b-audit"
python 04_TESTS/S14/S14_TECH_LOG_CONSISTENCY_TEST.py --output "$env:TEMP/s14-tech-log-audit.json"
```

## 파일 및 검증 범위
- `S14_BASELINE_MATCH_RESULTS.csv`: 140개 실제 정상 종료 경기 (매치당 1행).
- `S14_NATION_RESULTS.csv`: 560개 국가-경기 단위 결과.
- `S14_ROUND_METRICS.csv`: 3,360개 국가-라운드 단위 역사 결과. **현재 runner만으로 이 파일을 직접 재출력하는 코드가 제공된 것은 아니며** 보관된 과거 측정표다.
- `S14_POLICY_PAIRED_COMPARISON.csv`, `S14_PAIRED_COMPARISON.json`: 같은 140 시드의 AI 정책 휴리스틱 v1/v2 전후 비교. **게임 규칙/수치 변경 실험이 아님**. 두 정책 소스는 각각 `S14_AGENTS_ABLATION_V1.py`, `S14_AGENTS.py`에 보존.
- `S14_AGGREGATE_METRICS.json`: 정책·국가 승률 및 U/기술/원유/정치 지표.
- `04_TESTS/S14/S14_REGRESSION_REPORT.json`: 과거 S13/S13B 회귀 사전·사후와 S14 어댑터 검사 기록.
- `04_TESTS/S14/S14_REPLAY_REPRODUCIBILITY.json`: PYTHONHASHSEED 11/997에 대한 이전 8경기 교차검증.
- `S14_OUTPUT_MANIFEST_SHA256.json`: **원본 S14 ZIP 내 37개 파일**의 매니페스트. 그 37개가 전부 Git에 포함됐다는 뜻이 아님. 포함/제외 및 SHA는 `MIGRATION_PROVENANCE.md` 참고.

## 재현 시 주의
1. 같은 `seed`뿐 아니라 정책/국가 배정, 엔진 및 AI 소스 SHA256, Python 환경과 행동후보 정렬을 고정한다.
2. S14 로그에는 140경기 36,636개 이벤트 및 결정 근거가 있으나 반복 gzip 로그는 Git 저장소에 이관하지 않았다. 이전 ZIP SHA256으로 무결성을 검증할 수 있다.
3. 외부 환경에서 동일 결과가 나오는지 여부는 **이번 이관에서 전체 재확인하지 않았다**. S14 당시 8개 경기의 교차 해시시드 결과는 기록만 계승한다.
4. PR #3 감사 보완에서는 S13 95 PASS, S13-B 77 PASS/2 SKIP/1 BLOCKED 및 해시4종 일치, S14 어댑터 11 PASS, 기술 로그 일치 8경기/195 무작위 선택/51 카드 선점 PASS, CLI smoke 6 NORMAL을 실제 재실행. **역사 140경기 전체는 NOT RUN**.
5. `S14_ADAPTER_REGRESSION.py`는 기본적으로 임시 디렉터리에 기록하고, `--output`으로 경로를 지정할 수 있다. 저장소에 추적된 역사 `S14_ADAPTER_REGRESSION_RESULTS.json`은 변경하지 않는다.
6. 시장 인수 성공0, 군사 즉시종료0, 규칙 수치 패치 NOT RUN, 인간 플레이시간 NOT RUN.

7. 원본 S14 기술 카드 선택은 이중 RNG 호출에 의해 로그가 실제 실행과 달라질 수 있다. 역사 로그의 기술 선택 필드는 독립 검증 증거가 아니며, 원본 결과와 수정판의 실험 계보는 `MIGRATION_PROVENANCE.md`의 P0 내용을 참고한다.

## 과거 140경기 실행기 원본 재현 용도 (신규 실행을 요청할 때에만)

- 역사적 원본 코드: [`06_ARCHIVE/S14/S14_SIMULATION_RUNNER_BASELINE_V0_1.py`](../../06_ARCHIVE/S14/S14_SIMULATION_RUNNER_BASELINE_V0_1.py)
- 원본 ZIP 내 위치: `S14_DELIVERABLES/S14_SIMULATION_RUNNER.py`
- 바이트 검증 기준: SHA-256 `7fea1854f6ad7910b9088af4d8a882e6670d201a50eef3cfe353bb63579e1d76`, 14,569 bytes. 원본은 **기술 선택 RNG 이중 추첨 오류를 포함한 그대로**이며 감사·역사 재현용으로만 사용한다.
- 현재 수정 실행기 `03_ENGINE/runners/S14_SIMULATION_RUNNER.py`는 기록과 실행에서 한 번 추첨하는 `S14-RNG-LOG-FIX-v0.2`로 계속 유지한다. 두 실행 결과는 다른 실험 계보이므로 결과 합산/소급 재평가 금지.

저장소 루트에서 구분된 빈 출력 디렉터리로만 실행할 수 있다 (아래는 **실행 방법 설명이며 이번 원본 보관 작업에서 실행하지 않았다**).

```bash
export PYTHONPATH="$PWD/03_ENGINE:$PWD/03_ENGINE/agents:$PWD/03_ENGINE/runners"
python 06_ARCHIVE/S14/S14_SIMULATION_RUNNER_BASELINE_V0_1.py --count 1 --out /tmp/s14-historical-replay
# 기록된 기준선 파일을 보호하기 위해 05_EXPERIMENTS/S14/를 --out에 사용하지 않는다.
```

실행기 원본 검증:

```bash
sha256sum 06_ARCHIVE/S14/S14_SIMULATION_RUNNER_BASELINE_V0_1.py
# 기대: 7fea1854f6ad7910b9088af4d8a882e6670d201a50eef3cfe353bb63579e1d76
```

- 실제 140경기 원본 통계 및 CSV는 그대로 보존되어 있다.
- 2차 감사에서 수행한 것은 ZIP 추출·SHA256 검증·기존 Git blob 보존·문서 갱신뿐이다. **원본 140경기 재실행 NOT RUN**.
