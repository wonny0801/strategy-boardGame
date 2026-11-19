# S14.4 — 거래소·군사 결합 계획형 AI (실험용)

## 정본·변경 금지
- 기준 main: `e6da747099eb2b545c916fb4183b59391221bcd2` (S14.3 병합 SHA).
- 작업: `feature/S14-4-market-military-planning`. 공식 DEC-001~165, DEC165 시험 수치, 기존 S8~S13 시험 프로필, S13/S13-B 엔진 및 S14~S14.3 원본 증빙 변경 없음.
- 시장 인수: **B≥60, 120G, 즉시20VP** (사용자 승인 시험값, 공식 수치 아님). 군사 종료 **M≥125, 다른 국가 M 합계보다 높음, 원유 유지비 확보, 4R 이후 MIL-VICTORY 예약**, 실제 자기 원자/턴 경계.
- 과거 S14.3의 신규 288경기와 재현 13005의 결과는 역사적 기록으로 별도 보존하며 이번 신규 표본과 합산하지 않는다.

## 계획형 실험 AI
- `03_ENGINE/agents/S14_4_PLANNING_AGENTS.py`: 기존 Candidate에 별도 opt-in `planning` 정책 제공. 오직 `obs` 공개 관측, `obs['legal_actions']` 및 승인 시험 규칙의 정적 행동 표 `GENERAL`/`BASICS` 사용.
- **시장 미인수 단계:** 기존 검증된 Candidate의 공개 정보 기반 시장 확보 정책을 재사용해 행동 가능 자원을 준비한다. 사전 계획의 보수적인 가능성 제한이 실제 인수를 억제한 반례가 있어 이 단계는 아직 완전한 역산 계획이 아니다.\n- **인수 후 군사 단계:** 현재 차례의 실제 합법 행동 각각에 대해 3층 제한 깊이 / beam width 6의 미래 작업 *근사* 탐색 실행. 각 후보는 골드·원유·기본군사력 B·S·정치·잔여 일꾼·칸 중복·군사 예약·인수 후 자금 소모 및 6R 마감을 평가한다.
- 엔진 전체 상태, 미래 RNG, 비공개 상대 목표, 강제 행위 주입 없이 계산. 미래 단계는 실제 경기 보장이나 완전한 엔진 복제 **아님**. 오라클은 이 예측을 실제 성공이라고 인정하지 않는다.
- 기술/연구·일반 업적의 보상 연쇄는 미래 탐색에서 모두 재현하지 않으며, 상대가 미래 행동 칸을 점유할 확률도 수치 예측하지 않는다. 따라서 `estimate`는 전략 휴리스틱이고 **불가능성 증명이나 최적해 보장은 아니다**.
- 시장이 이미 타국 소유면 군사 전략으로 전환하고, 실제로 유효한 합법 행동만 선택한다.
- 원유 자동 구매는 엔진에 의해 실제 검증되며 시장 인수 또는 군사 투자 비용을 위해 골드 예산을 남긴다.

## 신규 경쟁, 페어링 및 오라클
- 신규 index `16000..16095`, 실제 seed `1400000+7919*index`: 96조건 × 3정책(control, candidate, planning), 총 **288경기 목표**.
- control: S14.1 이전 고정 baseline. candidate: S14.1 정책. planning: S14.4 신규 AI를 시장 담당 국가에만 배정. 같은 index에 같은 시드·드래프트·좌석·목표·고정 행동번호 적용; 다른 행동 정책의 실행 결과, 행동 수와 결과 의존성은 독립이다.
- 행동 허용 여부, 시장 인수 이전/이후 U, 소유권, 정상과 군사 종료는 S14.2 역사 오라클 + S14.3 독립 종료 오라클을 두 번 적용. 동일국 성공은 합법 인수 이벤트가 군사 종료 전 발생하고 인수국=군사 승리국이며 U_paid 추가 없음, U 소멸/원장·소유권 불변일 때만 PASS.
- 동일국 동적 경로 미관측이면 해당 게이트 `NOT OBSERVED`; 새 FAIL/BLOCKED 또는 오라클 오류는 CI 실패.
- `S14_4_METRICS.json`은 집계/인수 시점·자원/병목/예측이 아닌 관측값/해시. 전체 원시 이벤트는 압축 GitHub Actions 아티팩트에 저장하며 저장소 원본에 추가하지 않음.

## 실제 실행 및 회귀
실행 증거는 GitHub Actions 워크플로 `.github/workflows/s14_4_planning_verification.yml` 에서 생성한다. 결과가 확인되기 전에는 성공 횟수와 G1~G8 통과를 주장하지 않는다.

```bash
export PYTHONHASHSEED=0
export PYTHONPATH="03_ENGINE:03_ENGINE/agents:03_ENGINE/runners:04_TESTS:04_TESTS/S14"
python -m py_compile 03_ENGINE/agents/S14_4_PLANNING_AGENTS.py 04_TESTS/S14/S14_4_PLANNING_COMPETITION.py
python 04_TESTS/S14/S14_4_PLANNING_COMPETITION.py --start 16000 --count 4 --out /tmp/s14-4-smoke
python 04_TESTS/RUN_VERIFIED_REGRESSION.py --output /tmp/s14-4-regression
python 04_TESTS/S14/S14_ADAPTER_REGRESSION.py --output /tmp/s14-4-adapter.json
python 04_TESTS/S14/S14_TECH_LOG_CONSISTENCY_TEST.py --output /tmp/s14-4-tech.json
python 04_TESTS/S14/S14_2B_STRICT_CI_TEST.py
python 04_TESTS/S14/S14_2B_TARGETED_REGRESSION.py
python 04_TESTS/S14/S14_3_SAME_OWNER_SEARCH.py --start 15000 --count 0 --out /tmp/s14-4-13005
python 04_TESTS/S14/S14_4_PLANNING_COMPETITION.py --start 16000 --count 96 --out /tmp/s14-4-competition
```

## 게이트·미완료 및 롤백
- G1 AI 구조·G2 합법성·G3 역사 회귀·G4 신규 경쟁·G5 실제 동일국 승리·G6 U 회계·G7 Candidate 대비 유효 개선·G8 해시와 실행 증거를 각각 독립 평가한다.
- 원유/골드 잔여와 6R 행동 상한이 병목인지, AI 정책 편향인지 수치 밸런스인지 **근거 없이 확정하지 않는다**.
- 미병합 브랜치는 PR 닫기로 본류 보존. 병합 뒤에는 변경 SHA에 대한 별도 revert PR. `main` 직접 쓰기, force push, 역사 기록 소급 수정 금지.

## 실제 GitHub Actions 최종 검증 (2026-11-19)
- [최종 SUCCESS 실행 44428546996](https://github.com/wonny0801/strategy-boardGame/actions/runs/44428546996), HEAD `1735dc7949212e1e1552ffc441b249a0c02b46da`. Actions [원시 아티팩트 14485616437](https://github.com/wonny0801/strategy-boardGame/actions/runs/44428546996/artifacts/14485616437), ZIP SHA256 `ba0e9c47f7fd85637708b8f5d8c44964710d4aa517ffac9a8891e8731f81755f`.
- 신규 `16000..16095` 조건×3군 **288경기**, 정상 279, 군사 즉시 종료 9, FAIL/BLOCKED 0. 대조군 96회 모두 정상, Candidate 93 NORMAL/3 MILITARY/43 시장 인수, Planning 90 NORMAL/6 MILITARY/43 시장 인수. 전체 **동일국 성공 0**, U 양수/영인 동일국 사례 모두 관측0.
- **동일국 G5: NOT OBSERVED.** 군사 승리 총 6회는 시장 인수국의 군사 승리가 아니라 다른 국가의 승리로, 시장 결합 개선의 증거가 아니다. 시장 인수만 늘어난 것도 아니며, 군사 승리 3→6회는 서로 다른 역할 정책의 4국 경쟁 결과이므로 결합 경로 개선으로 과장 불가.
- 완주 288/288 독립 2중 오라클 PASS, U 발행/지급/소멸/잔액 불변식 PASS, 정상·군사 종료 구분 정상. 실제 동일국 군사 종료 분기 U 소멸 검증은 **미관측**. 서로 다른 국가 결합 index13005는 별도 역사 회귀 1/1 PASS, 미지급 U=12 소멸12, 지급 증가0, 소유권 유지.
- S13 95 PASS, S13-B 77 PASS/2 SKIP/1 BLOCKED 원형 상태·4개 역사 SHA 일치, S14 어댑터 11 PASS, RNG 기술 8경기/188선택/44선점 PASS, 8006 전후 9 PASS, 엄격 CI 음성 신호 8 PASS.
- S14.3 핵심 실패 `index=15036` **실제 단일 재현 PASS**: seed `120470084`, N03 거래소 인수 5R step167, 6R step246에서 M83·G4·O9·B72·S5·P0·남은 일꾼0, 필요 M125까지 42 부족, U3. 이 관측 시점은 마지막 라운드/일꾼0으로 추가 B/S 일꾼 배치 불가능. **그 상태로부터의 제한된 불가**이지 초기 게임에서 모든 다른 합법 경로가 불가라는 의미 아님. 재현 replay SHA256 `5683dcc4d4995977e31be1e92cd38f45919a246effc0cd4092ba5ea3b904a0d2`.
- 군사·시장 정책이 서로 영향을 미치는 경제적 역효과가 있음: 인수 직전 원유 구매가 120G 확보를 방해하자 회복 조정. 앞선 3개 탐색 실행은 [44427470862](https://github.com/wonny0801/strategy-boardGame/actions/runs/44427470862) (초기 market2/military7), [44427839628](https://github.com/wonny0801/strategy-boardGame/actions/runs/44427839628) (market4/military6), [44428138166](https://github.com/wonny0801/strategy-boardGame/actions/runs/44428138166) (market2/military4), [44428395985](https://github.com/wonny0801/strategy-boardGame/actions/runs/44428395985) (시장 예산 수정 후 market43/military6)으로 각각 독립 Actions 아티팩트가 존재. **동일 조건을 코드 리비전별로 재사용한 통제 개발 실험이지 신규 독립 표본을 늘린 것은 아님**.
- 최종 1게임 평균 실행시간(엔진+4국 정책+오라클 반환 전): Control 0.14453s, Candidate 0.14669s, Planning 0.17130s. Actions 실행 환경 편차가 있어 인과적 마이크로벤치마크로 해석하지 않는다.

## G1~G8 정직한 게이트
| Gate | 판정 | 근거·제한 |
|---|---|---|
| G1 계획형 AI | PARTIAL | 현재 라운드 한정 3층 빔 탐색 및 관측 비용 계산. 여러 미래 라운드·기술 연쇄·상대 선점을 완전히 탐색하지 않음 |
| G2 합법성 | PASS (실행 범위) | 실제 합법 후보만 반환, 엔진 원자 검증, 288/288 불법 행동0 |
| G3 회귀 | PASS (요구 범위) | S13/S13B/S14 어댑터/RNG/8006/13005/15036 |
| G4 경쟁 실측 | PASS | 새로운 96조건×3군 288 완주 |
| G5 동일국 | NOT OBSERVED | 0회. 0U/양수U 모두 동적 증거 없음 |
| G6 U 회계 | PASS (관측된 분기) / 동일국 미관측 | 이벤트 독립 회계 + 다른 국가 결합 회귀. 동일국 조건부 분기는 NOT OBSERVED |
| G7 개선 | PARTIAL | 군사승리 3→6, 시장43→43, 동일국0→0. 결합 목표 개선의 증거 없음 |
| G8 증거 보존 | PASS (범위 한정) | 워크플로 URL/아티팩트/소스 SHA·시드·출력/재현·롤백 |

### 추가 분석·GAP
- S14.3과 최종 S14.4에서 모두 시장 인수 상당수가 4~5R에 집중됐다. 시장 확보 이후 부족한 군사력·유효 골드·원유·노동력·지지율 회복을 위해 남은 행동이 충분치 않은 사례가 많다. 엔진 수치 자체가 부적절하다고 확정할 근거는 없다.
- **우선 후속 작업:** 시장 인수 **이전부터** 군사 승리에 필요한 잔여 투자비, 원유 유지비, 정치 골드 패널티, 6R 행동 예산을 동시에 역산하는 *다중 라운드* 계획기로 교체하고, 실제 행동비용 상한/하한 및 상대 예약 경쟁 위험을 예측한다.
- 탐색 노드 수/국가별 정책 상세, 인수 시점의 전수 분포와 골드 부족으로 포기한 합법 행동은 현 버전에서 충분히 구조화되지 않았다. 원시 이벤트는 증거 아티팩트에 보존; 추가 연구 GAP으로 유지한다.
- 인수 후 실측 결합 승리0의 원인은 AI 계획 능력 또는 상대 조합, 시장 인수 시점, 경제·유지비 제약이 혼합되어 있어 현재 표본만으로 단정 불가. 변경할 시험 수치는 별도 후보로 제기해야 하며 자동 변경 금지.


## 총감독 S14.4 범위 한정 감사 및 전략 목적 교정 (2026-11-19)

- **이 코드는 경쟁용 군사 특화 최적 전략이 아니라 동일국 인수→군사 종료 경로를 시험하는 opt-in 탐색 정책**이다. `S14_4_PLANNING_AGENTS.py`의 시장 미소유 상태는 기존 market 정책으로 선인수를 우선하고, 실제 다중 라운드 역산을 수행하지 않는다. 게임의 군사 특화 AI에 이 정책을 기본값으로 채택하거나 성능 우위를 주장하지 않는다.
- **의도된 경제·군사 견제 구조:** 거래소 미인수 상태에서 정상 라운드 정산 U는 군사력 단독 1위에게 지급되고, 인수 성공 이후에는 영구 시장 소유국에게 지급된다. 따라서 군사 전문화 국가는 보통 거래소를 직접 인수할 필요 없이 군사력 우위를 통해 수수료를 확보할 수 있다. 거래소 인수는 다른 국가가 그 수익권을 탈취·견제하는 전략적 선택지다. 직접 인수가 유리한지는 추가 비용·기회비용·승률 증거가 필요하다.
- **관측 실적의 정확한 합계:** Control 정상96/군사0, Candidate 정상93/군사3, Planning 정상90/군사6 → 신규 정상 **279**, 군사 **9**, 총 **288**. 기존의 정상276 표기는 산술 오기이며 실제 실행 수치나 로그를 변경한 것이 아니다.
- **후속 필수 GAP:** 전략 검증 목표를 (A) `군사 특화: 미인수 거래소 U 수령 + 군사 즉시 승리`, (B) `경제·견제 특화: 거래소 인수 + U 수령권 이전`, (C) `동일국 소유+군사 종료의 규칙 검증용 드문 결합 경로`로 분리한다. C를 일반 경쟁 AI의 주목적으로 강제하지 않는다. 각 전략의 조건부 효용, 수수료 획득/상실, 기회비용, 승률을 별도 통제 실험한다.
- **G1 PARTIAL, G5 NOT OBSERVED, G7 PARTIAL 유지.** 규칙·DEC·시험 수치의 수정/승격은 승인하지 않는다. 기존 Actions 재실행 결과는 그대로 보존하고 문서 해석만 보완한다.
