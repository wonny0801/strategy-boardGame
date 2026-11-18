# S14.1 — 군사·거래소 경쟁형 AI 정책 실험 (시험, 비공식 밸런스)

## 권위·보존
- 기준 `main`: `f99ac86c81996dc9663da32e877bebf9aac3d910` (2026-11-18)
- 브랜치: `feature/S14-1-military-market-ai`. **미병합 실무 정책 후보**; 승인 DEC/시험 수치 변경 없음.
- 엔진 SHA-256: `150f58a2fcca4ed817ae60a2059f0e72055fa8901396a4fa625f4ec30f5a0544`.
- 대조 AI SHA-256: `c1725178c3ab400d481b09fc9b252a04381d638143135e622ce32bf931836d5a` (`03_ENGINE/agents/S14_AGENTS_S14_BASELINE_V0_2.py`).
- 개선 AI SHA-256: `6e949316d4f6e423d207042e309e80dc3078ed4c96637a3d8cf4a2f6e205e2be` (`03_ENGINE/agents/S14_AGENTS.py`).
- 양쪽 모두 수정판 `S14-RNG-LOG-FIX-v0.2` 실행기를 사용한다. 과거 140경기/원본 ZIP/역사 로그를 다시 쓰거나 합산하지 않는다.

## 실제 실행 증거 (2026-11-18)
- GitHub Actions: https://github.com/wonny0801/strategy-boardGame/actions/runs/44244970593
- 재현 가능한 원시 경기/국가 표·감사 JSON (GitHub Actions artifact ID `14401501075`): https://github.com/wonny0801/strategy-boardGame/actions/runs/44244970593/artifacts/14401501075
- 아티팩트 ZIP SHA-256: `fd6cc6c648ac8fe1b80ffe79883dd66d985a3ae08ff224180fca4c802b0ef562`.
- Python 3.11.18 GitHub hosted runner, `PYTHONPATH=03_ENGINE:03_ENGINE/agents:03_ENGINE/runners:04_TESTS`.
- 짝지은 시드: `1400000+7919*i`; 집중군 `i=5000..5031` (32쌍), 혼합군 `i=6000..6031` (32쌍). 각각 대조32 + 개선32 = 64경기, 총 **128경기**.
- 동일 쌍 간 시드, 4개 국가, 드래프트, 국가별 목표, 국가별 정책, 좌석이 같음을 실행 중 단언한다. 모든 라운드 행동번호를 국가 N01..N04에 1..4로 고정하여 정책 변화에 따른 동적 우선순위 교란을 차단한다. **서로 다른 경기 결과에 따라 결정되는 실제 행동 내용은 고정하지 않는다.**
- 집중군 상대 배치는 군사/시장/경제/연구 정책을 4국에 순환 할당. 혼합군은 기존 `assignments(i)`로 7개 정책 중 4개 배치. 두 실험군은 별도로 분석한다.

### 경쟁형 결과
| 항목 | 집중 대조32 | 집중 개선32 | 혼합 대조32 | 혼합 개선32 |
|---|---:|---:|---:|---:|
| NORMAL | 32 | 24 | 32 | 32 |
| MILITARY | 0 | **8** | 0 | 0 |
| FAIL/BLOCKED | 0 | 0 | 0 | 0 |
| 거래소 인수 성공 | 0 | **8** | 0 | **6** |
| 인수 시 미지급 U>0의 실제 승계 사례 | 0 | 8 | 0 | 3 |
| 인수 직전 미지급 U 합계 | 0 | 48 | 0 | 12 |
| 인수 이후 원유구매 U 발행 | 0 | 72 | 0 | 87 |
| 인수 소유국 U 정산 지급 | 0 | 120 | 0 | 99 |
| 군사 종료 미지급 U 소멸 | 0 | 144 | 0 | 0 |
| 전체 U 발행 | 840 | 2400 | 978 | 1422 |
| 전체 U 지급 | 840 | 2256 | 978 | 1422 |
| 전체 U 소멸 | 0 | 144 | 0 | 0 |

- 개선 AI 합계: **64경기, 정상56, 군사8, 거래소 인수14**. U 전체 3822 발행 = 3678 지급 + 144 소멸 + 0 잔액.
- 실제 경쟁에서 `APPROVE_ECON-MARKET-TAKEOVER` 전후 U 발행/지급/잔액 불변 및 골드120 소모·즉시20VP를 사건별 독립 검증. 인수 후 원유 구매 U 발행, 정상 `ROUND_END` 시장소유국 지급을 사건별로 검증. 군사 `MILITARY_AUTO_END`에서는 U 잔액 전액 소멸, 정상수수료 지급 없는 분기를 검증.
- **인수 소유국이 이미 있는 게임에서 군사 즉시종료는 0회**: 그 결합 분기는 이번 **경쟁형** 표본에서 검사 대상이었으나 발생하지 않았다 (**NOT OBSERVED**, 실측 성공 경로 미충족). S13-B의 기존 독립 회귀와 혼동하지 않는다.
- 정책 비교이지 DEC-165 B60/G120/VP20 또는 원유 가격·유지비의 수치 패치가 아니다. 구 규칙의 밸런스 불공정을 입증하지 않는다. 두 집중군·혼합군의 성공률을 단일 신뢰구간/인과효과로 해석하지 않는다.
- 인간 플레이·시간, 다른 상대집합에서 군사승리 빈도, 새로운 수치 후보 및 수치 전후 대조: **NOT RUN**.

### 회귀
최신 위 Actions 실행에서 S13 **95 PASS**, S13-B **77 PASS / 2 SKIP / 1 BLOCKED** 및 원본 해시 4종 일치, S14 어댑터 **11 PASS**, 수정판 RNG 기술 로그 검사 **PASS (8경기, random 선택188회, 카드실제 선점44건)**. 역사 140경기 원본은 재실행하지 않았다.

## 저장소 루트에서 재현
```bash
export PYTHONPATH="$PWD/03_ENGINE:$PWD/03_ENGINE/agents:$PWD/03_ENGINE/runners:$PWD/04_TESTS"
python 04_TESTS/RUN_VERIFIED_REGRESSION.py --output /tmp/s14-1-regression
python 04_TESTS/S14/S14_ADAPTER_REGRESSION.py --output /tmp/s14-1-adapter.json
python 04_TESTS/S14/S14_TECH_LOG_CONSISTENCY_TEST.py --output /tmp/s14-1-tech.json
python 04_TESTS/S14/S14_1_PAIRED_COMPETITION.py --count 32 --start 5000 --focus --out /tmp/s14-1-focus
python 04_TESTS/S14/S14_1_PAIRED_COMPETITION.py --count 32 --start 6000 --out /tmp/s14-1-mixed
```
각 경기는 `S14_1_PAIRED_MATCHES.json`의 replay SHA-256, `S14_1_PAIRED_NATIONS.csv`, 지표 JSON과 함께 검증. 결과 디렉터리는 Git 이력 외부에서 생성하여 과거 파일을 덮어쓰지 않는다.

## 해석·남은 검증
1. 기준선 0회 대비 거래소 인수 14회는 정책 개선에 따른 실제 실현 가능성을 보여준다.
2. 군사8회는 증원칸 확보와 소유 특수칸 예약 조정을 통한 정책 성취이며, 혼합군 0회 때문에 상대 구성에 따른 안정성은 미확인이다.
3. 거래소 소유 상태 + 군사 즉시 종료, 다른 경쟁 정책/정책 세기, 통계적 불확실성 및 수치 패치 후보는 후속 범위다.
4. 코드 롤백은 PR 미병합 상태에서 브랜치 폐기. 병합된다면 변경 커밋에 대한 revert PR 사용. 역사의 정본·S14 140경기는 변경 금지.
