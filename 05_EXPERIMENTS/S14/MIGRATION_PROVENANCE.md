# S14 1차 경쟁형 AI 이관 원장 — 2026-11-18

## 권한·상태
- GitHub `main` 기준 부모 SHA: `d49394f57fc0cf0c2e5c6589a651259360229989`; 이관 브랜치 `migration/S14-baseline-results-20261118`.
- S14 1차 과거 산출물 **재사용/이관**, 140경기 전체 신규 재실행 없음. 수치·DEC 변경0. 기존 S13/S13-B 정본/시험 프로필과 원본 회귀 원장 삭제0.
- 원본 ZIP: `S14_AI_STRATEGY_BALANCE_PACKAGE_2026-11-18.zip`, 3,787,911 bytes, SHA256 `fce4486ad35ddb4f957a87c053cafeaf8ffc98cbd494694b0f9d084dc71f25ce`. ZIP은 **Git에 커밋하지 않음**. 기존 ChatGPT 대화 산출물로 접근 가능하며 장기 외부 아카이브/Release 이중화는 아직 미완료.
- ZIP 내부 `S14_OUTPUT_MANIFEST_SHA256.json`의 37개 항목은 실제 바이트/해시 전부 비교해 일치. Git 이관 대상과 아카이브 전용 파일은 구별한다.

## GitHub 이관 파일과 계보
- `03_ENGINE/S14_AI_COMPETITION_ENGINE.py`: 이전 S13-B를 상속하는 S14 행동 공개스냅샷/합법 액션 어댑터.
- `03_ENGINE/agents/S14_AGENTS.py`: 7정책 최종 v2, 소스 SHA256 `c1725178c3ab400d481b09fc9b252a04381d638143135e622ce32bf931836d5a`.
- `03_ENGINE/agents/S14_AGENTS_ABLATION_V1.py`: 동일조건 정책 전후 비교를 위한 이전 휴리스틱.
- `06_ARCHIVE/S14/S14_SIMULATION_RUNNER_BASELINE_V0_1.py`: **S14 140경기 역사적 실행기 원본**. 과거 S14 ZIP의 `S14_DELIVERABLES/S14_SIMULATION_RUNNER.py` 바이트를 변경 없이 보존. SHA256 `7fea1854f6ad7910b9088af4d8a882e6670d201a50eef3cfe353bb63579e1d76`, Git blob SHA-1 `bcaef2dff8e76323f1ecf0dc525ac6107c13244a`, 14,569 bytes. 기술 선택 RNG 중복 호출 결함을 포함한 당시 실행 코드이며 과거 결과의 재현·감사용으로만 사용.
- `03_ENGINE/runners/S14_SIMULATION_RUNNER.py`: 후속 수정판 `S14-RNG-LOG-FIX-v0.2`; 역사적 실행기와 별도 파일이고 현재 내용은 변경하지 않음.
- `04_TESTS/S14/`: 어댑터 회귀 원본/기록, 이전 S13/S13-B 회귀 결과, 크로스 해시시드 8경기 재현성 기록.
- `05_EXPERIMENTS/S14/`: 140경기·560국가·3,360 국가라운드·140쌍 정책 비교 CSV, 정책/국가 합산 JSON, 분석/패치 후보/사례별 소스 매니페스트/완료 요약.
- `00_PROJECT_CONTROL/CURRENT.md`, `MASTER_HANDOFF_CURRENT.md`, `MPR_GAP_AND_TEST_REGISTER_CURRENT.md`: **기존 정본 경로 업데이트**, 역사 원형 본문 및 의도된 상태 구분 보존.
- `05_EXPERIMENTS/S14/EXPERIMENT_AND_METRICS_SPEC.md`: 이미 main에 있는 계약, 중복 신규 생성 없음.

## 원본 증거 및 아카이브 전용 SHA256
- 사건 gzip: `S14_BASELINE_EVENT_REPLAYS.jsonl.gz`, 2,333,327 bytes, SHA256 `3579efd8a47fcdcf7bdf7914297f8ee85404272f28d559880d0caa27a2443841` — 36,636 이벤트; Git 제외.
- 결정근거 gzip: `S14_AGENT_DECISIONS.jsonl.gz`, 1,039,792 bytes, SHA256 `73e71e946729c4dda97093cdf93829d52c343e526cbd31ae69e9c9e734c9580d` — Git 제외.
- `S14_REPRO_INPUTS/` S13/S13-B 원본 소스·과거 매니페스트 등은 이미 main에 있는 파일들과 중복되거나 과거 리플레이 의존 자료이므로 Git에 중복 복제하지 않음.
- `__pycache__/*.pyc` 및 임시 출력물: Git 제외.
- 과거 ZIP 내부 마스터 `MASTER_HANDOFF_DEC165_S14_UPDATED.md`: 기존 `00_PROJECT_CONTROL/MASTER_HANDOFF_CURRENT.md`에 S14 최신 실측 증분만 반영, S13-B 누적 원문은 보존; 별도 복제 파일 없음.
- ZIP 원본의 `S14_REPRODUCE_README.md`는 절대경로를 사용하는 이전 환경 기준이므로 동일 GitHub 경로의 이관판 설명으로 대체; 이전 원문은 ZIP에 그대로 남음.

## 원본 표 무결성 (원본 ZIP)
| 파일 | 행 (헤더 제외) | bytes | SHA256 |
|---|---:|---:|---|
| `S14_BASELINE_MATCH_RESULTS.csv` | 140 | 213270 | `cbfac3c4d605bcc3a03683f17c33ba88f5006e8b68617a420701347595b1391a` |
| `S14_NATION_RESULTS.csv` | 560 | 55228 | `fb4fa20032ca2c5f4f11e2db58939d1865280a6f3d7bd87fad73ff7d7f5448e4` |
| `S14_POLICY_PAIRED_COMPARISON.csv` | 560 | 33712 | `1567c85dfca664d4075ee35f80567ed08ce9fd0d0675dc15c8cf8f9a8542c603` |
| `S14_ROUND_METRICS.csv` | 3360 | 176089 | `342644224f13df30f08aa48779fe594d191c1ee00a776305673c1bf33cd75748` |

CSV 전부 원본처럼 UTF-8 BOM과 CRLF을 보존해 Git 이관; Git blob SHA1은 원본 ZIP의 Git blob 규약에서 계산한 값과 별도로 비교한다.

## 실측 판정 및 상충 기록
- **140/140 NORMAL**, 0 MILITARY/FAIL. 정책7, 서로 다른 정책 배정128, 드래프트24 순열. U 원장 이벤트36,636/위반0; 발행4,878=지급4,878+소멸0+잔액0. 거래소 예약327, 인수승인0. TX 100경기.
- S14 전송 누적 마스터 상단에는 TX `99`로 적혀 있으나 최종 집계 JSON의 `TX_claims=100`, 상세 분석/세션 완료 요약 모두 100으로 일치. **기존 원문을 묵시적으로 변경하지 않고** `MASTER_HANDOFF_CURRENT.md`에 출처 충돌과 정정 근거 명시.
- 과거 회귀 기록: S13 95 PASS; S13B 77 PASS/2 SKIP/1 BLOCKED; S11 역사 37 PASS/2 SKIP/1 BLOCKED; S14 어댑터 11 PASS; 별도 재현성 8/8 PASS.
- **이번 이관에서 실제 재실행:** S14 어댑터 11 PASS/0 FAIL (원본 S13B 모듈 경로 구성 후). S13 전체 회귀, S13B 전체 회귀, S14 140경기, 군사/시장 AI 성립성 실험, 인간 플레이 **NOT RUN**.
- 규칙 패치: 없음. 동일조건 v1/v2 `140쌍`은 **AI 휴리스틱** 비교이며 게임 수치 변경과 무관.
- 정책상 제외: S11 역사 #31/#32 SKIP, #33 BLOCKED 유지.

## 총감독 PR 승인 전 확인
1. 원본 ZIP을 ChatGPT 외 독립 보관소(GitHub Release 또는 개인 백업)에 별도 보관할지 결정. 이관 작업은 기존 ZIP 자체를 새로 만들거나 main에 쌓지 않음.
2. 군사0 / 인수0을 규칙상 불가능이나 밸런스 결함으로 단정하지 않을 것. S14.1 정책 탐색 필요.
3. 이 PR 병합 전까지 main은 S13-B 정본. 공식 DEC·S8/9/10/11/DEC165 시험 수치 변경 없음.

## 총감독 PR #3 코드 감사로 확인된 역사 원본의 제한 (P0)

- **발견:** 원본 역사 `S14_SIMULATION_RUNNER.py`는 행동 의사결정 로그 작성 시 `agent.tech_choices(obs)`를 한 번 호출하고, 실제 `g.place(...,tech_choices=...)` 직전에 같은 함수를 **다시 호출**했다. `random_legal` 정책은 매번 `self.rng.choice(avail)`을 사용하므로, 로그의 `tech_choices`와 실제 엔진이 받은 선택이 달라질 수 있다. 단순 로깅으로도 RNG 상태가 소비된다.
- **역사 데이터 해석:** 원본 140경기 결과, 통계 CSV/JSON, 시드, 이전 37항목 매니페스트는 **변경하지 않는다**. 과거 결정 JSONL에 기록된 `tech_choices` 값은 **실제 카드 선택 실행의 독립 확정 증거가 아니다**. 원본의 이벤트/엔진 상태는 별도 검증 가능한 범위에서만 근거로 삼는다. 당시 선택이 몇 번 불일치했는지는 신규 전수 대조를 하지 않았으므로 **NOT RUN**이다.
- **후속 코드의 별도 식별:** `03_ENGINE/runners/S14_SIMULATION_RUNNER.py`는 `S14-RNG-LOG-FIX-v0.2`로 수정돼 동일 `tech` 객체를 기록과 실행에 재사용한다. 경기 ID는 `S14-RNGFIX-####`, 출력 파일은 `S14_RNGFIX_*`, `trial_profile`에 버전 접미사를 명시한다. 같은 seed라도 에이전트 RNG 경로가 달라 경기·이벤트·승률이 달라질 수 있으므로 과거 140경기와 합산/소급 재평가를 금지한다.
- **2026-11-18 P0 보완 검증:** 별도 4국6R 8경기 행동 964회에서 `tech_choices` 정확히 1회/행동, 기록·엔진 전달 일치, 무작위 정책 선택 195회, 실제 선점 51건 대조; 2경기 반복 event/decision SHA 일치. 추가 CLI 6경기 모두 NORMAL. 격리된 S13 95 PASS, S13B 77 PASS/2 SKIP/1 BLOCKED, 역사 해시4종 일치; 어댑터 11 PASS. `04_TESTS/S14/S14_PR3_AUDIT_VERIFICATION.json` 참조. 원본 140경기는 재실행하지 않았다.
- PR 병합 여부는 GitHub PR 상태에서만 확인한다. 문서에 특정 시점 '병합 전'을 현행 영구 상태로 고정하지 않는다.

## 2차 감사: 역사 실행기 원본 GitHub 보존

- 근거 아카이브: `S14_AI_STRATEGY_BALANCE_PACKAGE_2026-11-18.zip`의 정확한 멤버 `S14_DELIVERABLES/S14_SIMULATION_RUNNER.py`.
- **원본 검증 PASS:** ZIP 멤버 14,569 bytes, SHA256 `7fea1854f6ad7910b9088af4d8a882e6670d201a50eef3cfe353bb63579e1d76` (총감독 제공 기대값과 일치). Git blob SHA-1 `bcaef2dff8e76323f1ecf0dc525ac6107c13244a`는 이관 당시 기존 Git 객체와 동일. 새 `06_ARCHIVE/S14/S14_SIMULATION_RUNNER_BASELINE_V0_1.py` 경로에 **그 Git 객체를 직접 재사용**하므로 원본 내용의 인코딩·줄바꿈·공백이 수정되지 않음.
- 사용 방법: 저장소 루트에서 S13B 엔진과 S14 정책 및 어댑터 모듈을 `PYTHONPATH`로 지정한 후 `python 06_ARCHIVE/S14/S14_SIMULATION_RUNNER_BASELINE_V0_1.py --count 1 --out /tmp/s14-historical-audit` (Windows는 별도 경로 사용). **원본 재현은 격리된 출력 디렉터리에서만 수행하고, 기록된 140경기 CSV/JSON이나 원본 ZIP을 덮어쓰지 않는다.**
- 역사 실행기의 `agent.tech_choices(obs)` 2회 호출 결함은 의도적으로 보존한다. 해당 결함을 고치면 역사 버전이 아니며, 수정판은 `03_ENGINE/runners/S14_SIMULATION_RUNNER.py`에 별도로 존재한다.
- 이 GitHub 아카이브 보존 작업에서는 **경기 실행 NOT RUN**. 과거 140경기 원본 결과·승률·시드·통계 변경0, DEC 및 S8~S13 시험 승인값 변경0.
