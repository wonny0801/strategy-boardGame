# S14.2 — 군사·거래소 결합 경로 및 경쟁 AI 강건성 (2026-11-18)

## 정본과 실행 증거
- 기준 최신 main: `05982ffd5159d3383381192108ee3edfcaf67249`
- 작업 브랜치: `feature/S14-2-combined-path-robustness`; PR 전용, main 직접 수정 없음.
- 실행: GitHub Actions [44247304426](https://github.com/wonny0801/strategy-boardGame/actions/runs/44247304426) — **SUCCESS**, Python 3.11.18, PYTHONHASHSEED=0.
- 원시 사례별 이벤트 요약/시드/조건/국가 결과/소스 SHA256/회귀 출력: [artifact 14402237496](https://github.com/wonny0801/strategy-boardGame/actions/runs/44247304426/artifacts/14402237496).
- artifact ZIP SHA-256: `a6f55703adcc503019f68ffb1adcc16433d211a55f3a8d286fb9d566d3e68a40`. 대형 원시 결과는 Git 이력에 커밋하지 않음.
- 이전 S14 140경기, S14.1 128경기는 **역사적 독립 집계**. 이 보고서의 수치와 합산·소급 수정 금지.
- DEC, S8/S9/S10/S11, DEC165 B60/G120/20VP, 승인 수치 및 엔진은 변경 **0건**.
- `03_ENGINE/agents/S14_2_AGENTS.py`는 **실험 전용 정책**. 추가 정책은 엔진의 공개 관측·합법 행동만 사용하며 규칙을 수정하지 않는다.

## 실험 설계와 표본

1. `04_TESTS/S14/S14_2_COMBINED_COMPETITION.py --count 64 --start 8000`: 64 조건 × control / S14.1 candidate / hybrid exploratory = 192경기.
2. 동일 코드 `--count 128 --start 9000`: **별도 시드** 128 조건 × 3정책 = 384경기.
3. `04_TESTS/S14/S14_2_DELAYED_RESERVATION.py --count 256 --start 11000`: 256 조건 × control / candidate / delayed-reservation exploration = 768경기.

각 실험 조건에는 네 국가, 8가지 상대 정책 템플릿, 4가지 국가 배치 회전, 고정된 국가별 행동번호 N01..N04=1..4, 동일 시드·드래프트·목표를 사용했다. Control↔candidate는 완전히 동일 정책 라벨을 짝지었고, exploratory의 hybrid / military_wait 변경은 **별도 전략 실험군**이므로 candidate와 동일 정책 비교로 간주하지 않는다. 국가/좌석/정책 교호작용이 있으므로 비독립 관측을 단일 신뢰구간으로 과대 해석하지 않는다. 모든 시도는 분모에 포함한다. `8000..8063`, `9000..9127`, `11000..11255`; 실제 게임 난수 시드는 `1400000+7919*index`.

### 실제 관측 (서로 다른 실험군을 별도 표기)

| 조건 / AI | 시도 | 정상 6R | 군사 종료 | 시장 인수 | 시장 소유+군사 종료 | 정상 시장 U 지급 합계 | 군사 U 소멸 합계 | 미완/차단 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 8000..8063 control | 64 | 64 | 0 | 0 | 0 | 0 | 0 | 0 |
| 8000..8063 candidate | 64 | 59 | 4 | 34 | 0 | 741 | 66 | **1 FAIL** |
| 8000..8063 exploratory | 64 | 59 | 4 | 34 | 0 | 729 | 66 | **1 FAIL** |
| 9000..9127 control | 128 | 128 | 0 | 0 | 0 | 0 | 0 | 0 |
| 9000..9127 candidate | 128 | 118 | 10 | 58 | 0 | 1212 | 156 | 0 |
| 9000..9127 exploratory | 128 | 118 | 10 | 58 | 0 | 1230 | 156 | 0 |
| 11000..11255 control | 256 | 256 | 0 | 0 | 0 | 0 | 0 | 0 |
| 11000..11255 candidate | 256 | 232 | 24 | 130 | 0 | 3354 | 372 | 0 |
| 11000..11255 delayed | 256 | 256 | 0 | 131 | 0 | 3288 | 0 | 0 |

**주의:** 첫 실험 인덱스 8006에서 candidate와 exploratory가 모두 `Agent.select` 중 빈 `legal_actions`를 만나 `AssertionError`로 종료됨. 실행기의 상태 `FAIL`이며, 오라클 검증은 `BLOCKED` 처리했다. 표의 FAIL은 실제 게임 완주나 PASS가 아니다. 실패 사례는 두 AI 각각 분모에 포함하고 재현 시드/원인을 아티팩트에 보존했다. 별도 후속 엔진-턴 경계 결함 조사 필요. `status=FAIL`인 게임의 U 잔액·분기 정보를 정상 완주 통계로 해석하지 말 것.

- 정상 6R + 소유국 U 지급: **PASS (관측)**. 시장 획득시 소유권, 골드120 차감·즉시20VP, 이전 미지급 U 보존, 이후 U 지급 원자를 사건별 검증.
- 군사 즉시 종료 + U 소멸 (소유국 없는 분기): **PASS (관측)**. 군사 종료 원자에서 `U_destroyed += U_pre`, `U_paid` 불변, 소유권 불변, 소멸 후 잔액0.
- **시장 소유국 존재 + 군사 즉시 종료:** 총 1344경기 중 **0건 관측, NOT OBSERVED**. 소유권 존재와 군사 U 소멸이 같은 실제 경쟁 경기에서 발생했다는 주장은 금지. 독립 오라클은 조건부로 작성되었지만 해당 조합에 대한 동적 실행 증거가 없으므로 **결합 게이트 미완료**.
- delayed-reservation 전략은 시장 인수가 131건이지만 군사 승리가 0건이어서, 결합 전략에 효과적이라는 가설을 지지하지 못함. 해당 탐색 결과를 선택 편향 없이 보존.
- 시험 프로필이나 군사 한계를 수정해 성공을 인위적으로 만들어내지 않음.

## 회귀와 독립 검증

GitHub Actions 최종 실행:
- S13 **95 PASS**.
- S13-B **77 PASS / 2 SKIP / 1 BLOCKED**. 기존 역사 증빙 해시 및 보존 게이트 재검사.
- S14 어댑터 **11 PASS / 0 FAIL**.
- RNGFIX 기술 선택/실제 카드 선점 재현 **PASS**, 8게임 / random 선택188회 / 카드 선점44건.
- 신규 이벤트 오라클: 완료된 게임의 U 발행·지급·소멸·잔액 원장, MARKET TAKEOVER 전후 상태, 정상 시장 소유국 U 지급, 군사 종료 시 U 소멸을 독립 구현. **완주 게임 오라클 오류 0건**, 인덱스8006 미완주 게임 별도 기록.
- S14 역사 140경기와 S14.1 역사 128경기 **재실행하지 않음**. 수치 밸런스/인간 플레이/실전 플레이타임 NOT RUN.

## 남은 GAP / 총감독 병합 판단

1. **GAP-S14.2-COMBINED (BLOCKED by observation):** 거래소 인수 소유국이 있는 경쟁형 4국 게임에서 군사 즉시 종료+미지급 U 양수 소멸 경로가 실제로 발생하지 않았다. 독립 오라클의 분기 코드 존재만으로 완료 판정하지 말 것. 엔진 상태 주입/가짜 경기로 대체하지 말 것.
2. **GAP-S14.2-8006 (FAIL):** RNGFIX `index=8006` / seed=`1400000+7919*8006`, candidate와 exploratory에서 `select()`에 빈 합법 행동 목록. 기존 실행기·엔진 원인 별도 디버그 필요. 현 세션에서 게임 규칙/실행기 변경 없음.
3. **GAP-S14.2-ROBUSTNESS (PARTIAL):** 국가·정책 템플릿별 성공률은 아티팩트 `by_template`에 보존했지만 시장 인수 후 군사 종료에 대한 확률적 강건성 추정은 불가능. 무작위화된 다양한 상대 정책·전략 혼합 추가 분석 필요.
4. 인간 플레이, 사용성, 시간, 실제 밸런스 공식 확정: NOT RUN. 기존 규칙/승인 상태 유지.

## 재현 명령

```bash
export PYTHONPATH="03_ENGINE:03_ENGINE/agents:03_ENGINE/runners:04_TESTS"
export PYTHONHASHSEED=0
python 04_TESTS/RUN_VERIFIED_REGRESSION.py --output /tmp/s14-2-regression
python 04_TESTS/S14/S14_ADAPTER_REGRESSION.py --output /tmp/s14-2-adapter.json
python 04_TESTS/S14/S14_TECH_LOG_CONSISTENCY_TEST.py --output /tmp/s14-2-tech.json
python 04_TESTS/S14/S14_2_COMBINED_COMPETITION.py --count 64 --start 8000 --out /tmp/s14-2-results
python 04_TESTS/S14/S14_2_COMBINED_COMPETITION.py --count 128 --start 9000 --out /tmp/s14-2-expanded
python 04_TESTS/S14/S14_2_DELAYED_RESERVATION.py --count 256 --start 11000 --out /tmp/s14-2-delayed
```

## 롤백
작업 브랜치 PR을 닫고 필요 시 작업 브랜치를 삭제하면 `main`은 그대로 유지된다. 병합 후에는 해당 PR 도입 커밋을 revert하는 새 PR을 만든다. `reset --hard` / force-push / 역사 기록 재작성 금지.
