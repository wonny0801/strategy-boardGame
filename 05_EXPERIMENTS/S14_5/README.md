# S14.5 — 군사 수수료 우위와 거래소 경제 견제 검증

## 승인·전략 목적
- 기준 병합 `main=77b00e524d67c2478209c0fdadcffef12ab231cd`. 신규 S14.5는 **실험용 AI/오라클/보고**이며 DEC-001~165, S8~S13 숫자 시험, S13-B 엔진/어댑터/원본 S14~S14.4 기록을 변경하지 않는다.
- 총감독 S14.4 감사 반영: S14.4 Planning은 동일국 인수→군사 즉시 종료 특수 경로의 opt-in 탐색이었고 군사 전용 경쟁 AI의 우월 전략이 **아니다**. S14.4 정상 종료 **279**, 군사 종료 **9**, 동일국 **0**이 역사 정본이다.
- **의도:** 미인수 거래소의 군사력 단독 1위는 정기 U를 획득한다. 별도 경제국은 DEC165 B≥60/G120/즉시20VP의 시험 인수로 그 권리를 영구 이전받을 수 있다. 군사국에 인수를 강제하지 않는다. 군사 즉시 종료 미정산 U는 전액 소멸.

## 정책 구현
- `military_guard`: 군사력·군사 특수칸·유지비·지지율·수수료 선두 유지에 가중치를 주되, **직접 시장 인수 행동을 선택하지 않는다**. 현 판은 그 가치의 경쟁 증거가 부족하므로 예외적 직접 인수 판단은 별도 후속 연구.
- `market_counter`: 현재 공개 M 선두와 미지급 U, 남은 라운드, 비용 B60/G120, 경제적 순효용 및 20VP의 기회를 비교한다. 인수 가능함만으로 선택하지 않는다. U의 미래 유입은 미확정이므로 예상값은 승인 수치가 아닌 휴리스틱.
- `adaptive_guard`: 공개 VP/군사·시장/골드·원유·정치·연구 상태에 따라 경제·정치·군사·연구를 전환한다. 국가별 고유 목표는 기존 공개 목표 선택 API를 따른다.
- 모든 정책의 `select` 결과는 **엔진 제공 합법 행동** 중 하나. 입력은 공개 `obs` 만 사용. 조정한 행동 가중치는 새로운 게임 규칙이나 숫자 패치가 아니다.

## 신규 실험 설계
- index `17000..17095` → `seed=1400000+7919*index`. 96개 신규 조건 × 4군 = **384경기 목표**. 초기 smoke는 새 실험의 앞 4조건을 재사용하므로 신규 표본에 중복 합산하지 않는다.
- 군: `candidate`=S14.1, `planning`=S14.4 opt-in 시장 담당 정책, `counterplay`=신규 military_guard+market_counter, `adaptive`=military_guard+adaptive_guard. 각 군은 4국. 6종 상대 정책 템플릿과 국가별 4회 회전.
- 각 index의 시드/드래프트/좌석 및 국가별 행동번호를 고정. 정책 이름과 `objective()` 선택이 달라질 수 있어 **같은 목표·동일 행동 이력**은 보장하거나 강제하지 않는다. 정책-국가-상대 구성 편차를 통제하기 위한 교차배치이나, 완전한 통계적 인과 실험은 아니다.
- `04_TESTS/S14/S14_5_COUNTERPLAY_COMPETITION.py`: 기록 이벤트의 `ROUND_END` 전후 원장을 별도 평가. **원유 유지비 이후** 군사 선두를 판단하여 U를 실제 수령했는지, 동률 시 이월/6R 소멸, 소유권 인수 전 U 승계, 소유국 U 지급, 소유국이 군사 선두가 아닌 경우의 기계적 수익권 차단, 종료 미지급 U 소멸 검증. 엔진의 계산 함수를 오라클로 호출하지 않는다.
- 기계적 차단금액 = 실제 소유국으로 지급된 U 중, 같은 종료 상태에서 시장 미소유였다면 군사 단독 선두국이 받았을 금액. **승률 변화의 인과적 효과가 아니다.**
- `S14_5_METRICS.json` 집계, `S14_5_MATCHES.csv` 결과, `S14_5_SCENARIOS.json` 사건, `S14_5_EVENTS.jsonl.gz` 원본(대형)은 CI 아티팩트. 소스 해시/시드/원시 이벤트 replay 해시를 보존.

## 재현 (저장소 루트)
```bash
export PYTHONHASHSEED=0
export PYTHONPATH="03_ENGINE:03_ENGINE/agents:03_ENGINE/runners:04_TESTS:04_TESTS/S14"
python -m py_compile 03_ENGINE/agents/S14_5_COUNTERPLAY_AGENTS.py 04_TESTS/S14/S14_5_COUNTERPLAY_COMPETITION.py
python 04_TESTS/S14/S14_5_COUNTERPLAY_COMPETITION.py --start 17000 --count 4 --out /tmp/s14-5-smoke
python 04_TESTS/RUN_VERIFIED_REGRESSION.py --output /tmp/s14-5-regression
python 04_TESTS/S14/S14_ADAPTER_REGRESSION.py --output /tmp/s14-5-adapter.json
python 04_TESTS/S14/S14_TECH_LOG_CONSISTENCY_TEST.py --output /tmp/s14-5-tech.json
python 04_TESTS/S14/S14_2B_STRICT_CI_TEST.py
python 04_TESTS/S14/S14_2B_TARGETED_REGRESSION.py
python 04_TESTS/S14/S14_3_SAME_OWNER_SEARCH.py --start 15000 --count 0 --out /tmp/s14-5-13005
python 04_TESTS/S14/S14_4_TARGETED_15036.py
python 04_TESTS/S14/S14_5_COUNTERPLAY_COMPETITION.py --start 17000 --count 96 --out /tmp/s14-5-competition
```

## 과거 증거·롤백
- S13 95 PASS, S13B 77 PASS/2 SKIP/1 BLOCKED, S14 기술/어댑터/8006/13005 및 S14.3/4 과거 미관측 기록은 별도 역사 정본. **본 신규 테스트 이전에 새 PASS로 표기하지 않는다.**
- 과거 S14/S14.1/S14.2/S14.3/S14.4 전체 원본 표본을 무작정 재실행하지 않는다. index13005 및 15036 단건 회귀만 별도 수행.
- 미병합 PR 닫기 → `main` 보존. 병합 후에는 별도 revert PR. force push/reset/history rewrite 금지.

## 실행 결과
최종 Actions 결과와 실제 G1~G8 판정은 CI 완료 후 이 절에 기록한다. 단위 오라클 구현은 동적 관측을 대체하지 않는다.
