# S14.3 — 동일국 거래소 인수·군사 즉시승리 결합 및 전략 강건성 (2026-11-18)

## 권위·변경 금지
- 작업 기준 병합 완료 `main`: `bf0eebd440a0f5994696ec9abca3c460028589c1`.
- 작업 브랜치 `feature/S14-3-same-owner-robustness`; PR 검토 전 **미병합 실험 정책**.
- 규칙/DEC, S8–S11 시험 수치, DEC165 B≥60·120G·20VP, S13/S13-B 엔진, 기존 S14/S14.1/S14.2/S14.2-B 과거 경기 증거 **변경 0건**.
- 역사 전체 140+128+1344+288경기는 재실행하지 않음. 요청된 13005 한 사례만 별도 회귀로 재현.
- 모든 새 경기 실행은 엔진의 `observe`와 합법 `place/purchase/approve` 인터페이스를 사용. 상태 주입, 강제 성공, 규칙 패치는 없음.

## 실제 GitHub Actions 증거
- [SUCCESS 실행 44253515543](https://github.com/wonny0801/strategy-boardGame/actions/runs/44253515543), Python 3.11.18, `PYTHONHASHSEED=0`.
- [원시 재현 아티팩트 14404817607](https://github.com/wonny0801/strategy-boardGame/actions/runs/44253515543/artifacts/14404817607): 게임별 seed/4국 정책·좌석·목표·드래프트·행동번호, CSV, 이벤트 원장 gzip, 출처 소스 SHA-256, 독립 오라클, 가까운 실제 상태, 회귀.
- ZIP의 GitHub Actions artifact digest SHA256 `b728f2e548a6648ab7e93a715f9db0f7a454572974c3de39aa97b97ef515dbde` (Actions 제공).
- 실행 시 HEAD `14bedf05045b39fd3eef2c79dde5f8ff184d4b1b`; 아래 결과의 소스 SHA-256 목록은 아티팩트 `s14-3-search/S14_3_METRICS.json`에서 확인. 실행 후 문서 추가 커밋은 별도이며 실행 시 코드는 변경하지 않았다.
- 이벤트 단위 replay SHA-256는 `S14_3_MATCHES.csv`에 경기별 보존. 엔진·어댑터·실행기·세 정책·오라클 파일 해시는 `S14_3_METRICS.json`에 보존.

## 실험 설계
- 신규 index `15000..15095` 96개 × 3군 = **288경기**. `seed=1400000+7919*index`.
- 각 군: `control`=S14.1 이전 정책, `candidate`=S14.1 개선 정책, `conversion`=S14.3 시험 정책.
- 12종 정책 상대 템플릿 × 4배치 = **48개 정책 배치/군**. 국가 N01~N04에서 결합 정책의 배치를 회전. 각 군 96개 서로 다른 시드 조건. 중복 정책 패턴/유사 종료는 **독립 성공 유형으로 중복 계산하지 않음**.
- control↔candidate: 동일 시드, 4국별 정책 이름, 드래프트, 국가 목표, 좌석, 고정 행동번호 (N01=1 ... N04=4). conversion: 같은 시드, 드래프트, 좌석, 고정 행동번호; `market`을 결합 실험 정책으로 바꾸므로 **정책 매핑과 목표 선택이 완전히 동일하다고 주장하지 않는다**. 종료 결과 의존적 행동우선순위 목록은 강제 동일하지 않는다.
- 실험 정책 3가지 `market_military` / `market_military_oil` / `market_military_fast`는 모두 시장 선인수, 인수 후 군사 전략 전환. 원유 유지비, 군사력 S, 구매 골드, 지지율 골드 패널티, 증원 일꾼, 6R 남은 행동을 고려하는 우선순위. 명시적 규칙값 수정 없음.
- 결과는 전체 288경기를 분모로 집계. 경기 상태 FAIL/BLOCKED, 독립 오라클 FAIL/BLOCKED는 새 실험에서 CI 실패 처리.

### 신규 경쟁형 실측
| 군 | 시도 | NORMAL | MILITARY | 거래소 인수 | 동일국 결합 | 서로 다른 국가 결합 | 독립 유형 | PASS / FAIL / BLOCKED |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| control | 96 | 96 | 0 | 0 | 0 | 0 | 0 | 96 / 0 / 0 |
| candidate | 96 | 95 | 1 | 44 | 0 | 0 | 0 | 96 / 0 / 0 |
| conversion | 96 | 96 | 0 | 20 | 0 | 0 | 0 | 96 / 0 / 0 |

- **동일국 결합: NOT OBSERVED**. 불가능하다는 증거가 아니다. 실제 동일국 군사 종료 이벤트가 없어 해당 특정 분기의 동적 오라클 게이트는 **BLOCKED BY OBSERVATION**이다. 기존 독립 오라클 코드가 있다는 사실만으로 PASS로 승격하지 않는다.
- conversion의 시장 인수 20회는 군사 즉시종료로 이어지지 않았다. 이 표본에서 candidate보다 성능이 낮으며 우위/강건성 주장은 불가. 세 하위 정책은 상대·국가·행동 기회에 의해 상관되므로 96회가 서로 독립 전략 유형 96개라는 주장은 금지.
- 가장 가까운 관측 상태 (인수국 군사력 부족분 기준의 **탐색용 지표**, 승리까지의 법적 최소 행동거리 아님): candidate index=15036, seed=`120468084` (계산: 1,400,000+7,919×15,036), N03 시장 소유, 6R step246, 인수국 M83 / 경쟁국 군사력 총합100 / 목표125 대비 42 부족, G4, O9, B72, S5, P0, workers0, placements6, U3. 해당 시점에서 남은 일꾼과 골드, 6R 제한 때문에 해당 AI 정책은 군사 승리를 이루지 못했다. 관련 상태들은 아티팩트 `closest_post_takeover`에 보존한다.
- 위 사례의 상대 군사력 합계, 원유, 골드, 일꾼 상태는 엔진 이벤트의 실제 snapshot이며 미승리 원인의 **관찰 기반 설명**이다. 군사승리 불가능성을 수학적으로 증명한 것은 아니다.

### 기존 다른 국가 간 결합 회귀 (신규 표본과 분리)
- index `13005`, seed `104386595` 1경기만 별도 실제 재실행.
- N01 시장 인수 step146 → N03 군사 즉시 종료 step258, 6R.
- 시장 소유권 N01 불변, 종료 직전 U12 → 소멸12, 종료 중 U_paid 변화0, U 잔액0; 소유국 지급 원자0.
- 독립 오라클 `PASS`, replay SHA256 `b275b8be65af5c98d8fa4434fac2696db88adfe321d2d637888a54b90ea5b427`.
- **고유 결합 성공 유형:** 신규 288경기 0개, 별도 역사 회귀 `different owner` 1개. 역사 사례를 신규 탐색 성과로 합산하지 않는다.

## 회귀와 실패 상태의 엄격 구분
- S13 `95 PASS`; S13-B `77 PASS / 2 SKIP / 1 BLOCKED`. 기존 사례 ID·상태 보존 및 역사 원본 해시 4종 일치.
- S14 엔진 어댑터 `11 PASS / 0 FAIL`.
- S14 RNG 기술 로그 `8 smoke 게임 / 188 random 선택 / 44 실제 선점 PASS`.
- S14.2-B 음성 CI gate `8 PASS`; 8005/8006/8007 × control/candidate/exploratory = `9 PASS`. **원본 8006 FAIL 과거 증빙은 변경하지 않음**.
- 신규 S14.3 288경기와 역사 13005 개별 회귀: `289 PASS / 0 FAIL / 0 BLOCKED`.
- 역사적 S11 SKIP 2건·BLOCKED 1건은 의도적 분류로 유지. 동일국 승리 분기 게이트는 NOT OBSERVED / BLOCKED BY OBSERVATION. 인간 플레이·플레이시간·규칙 수치 전후 비교 NOT RUN.

## 재현 방법 (저장소 루트)
```bash
export PYTHONHASHSEED=0
export PYTHONPATH="03_ENGINE:03_ENGINE/agents:03_ENGINE/runners:04_TESTS:04_TESTS/S14"
python 04_TESTS/RUN_VERIFIED_REGRESSION.py --output /tmp/s14-3-regression
python 04_TESTS/S14/S14_ADAPTER_REGRESSION.py --output /tmp/s14-3-adapter.json
python 04_TESTS/S14/S14_TECH_LOG_CONSISTENCY_TEST.py --output /tmp/s14-3-tech.json
python 04_TESTS/S14/S14_2B_STRICT_CI_TEST.py
python 04_TESTS/S14/S14_2B_TARGETED_REGRESSION.py
python 04_TESTS/S14/S14_3_SAME_OWNER_SEARCH.py --start 15000 --count 96 --out /tmp/s14-3-search
```

## 미해결 GAP / 총감독 승인 판단
1. **P0 동일국 합법 경로: NOT OBSERVED / 게이트 미완**. 후속에는 시장 성공 후 부족 군사력·남은 액션·원유·골드에 따른 경로별 단계/반례를 분석하고, 별도의 신규 시드 구간에서 정책 가설별 실험을 한다. 성공하지 않았다는 이유로 규칙이나 DEC165 수치를 완화하지 않는다.
2. **P1 정책 강건성: PARTIAL**. 신규 결합 정책이 candidate보다 저조하다. 상대 구성, 국가 특수능력, 1~3R 시장 인수 타이밍과 4~6R 군사 투자 간의 자원·행동 제약을 분석할 것.
3. 13005 다른 국가 결합 회귀 **PASS**. U 원장의 실제 조건부 동일국 종료는 동적 관측까지 대기.
4. 승인된 규칙·수치의 공식 승격 없음. 본 PR은 실험용 AI와 새 테스트·CI·증거 문서만 포함.

## 롤백
미병합 브랜치는 PR 닫기로 본류를 보존. 병합 후 취소가 필요하다면 별도 revert PR을 만든다. 원본 git history/과거 경기·DEC/시험 프로필을 소급 수정하거나 force push하지 않는다.
