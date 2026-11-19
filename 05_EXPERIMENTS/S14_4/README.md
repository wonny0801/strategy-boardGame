# S14.4 — 거래소·군사 결합 계획형 AI (실험용)

## 정본·변경 금지
- 기준 main: `e6da747099eb2b545c916fb4183b59391221bcd2` (S14.3 병합 SHA).
- 작업: `feature/S14-4-market-military-planning`. 공식 DEC-001~165, DEC165 시험 수치, 기존 S8~S13 시험 프로필, S13/S13-B 엔진 및 S14~S14.3 원본 증빙 변경 없음.
- 시장 인수: **B≥60, 120G, 즉시20VP** (사용자 승인 시험값, 공식 수치 아님). 군사 종료 **M≥125, 다른 국가 M 합계보다 높음, 원유 유지비 확보, 4R 이후 MIL-VICTORY 예약**, 실제 자기 원자/턴 경계.
- 과거 S14.3의 신규 288경기와 재현 13005의 결과는 역사적 기록으로 별도 보존하며 이번 신규 표본과 합산하지 않는다.

## 계획형 실험 AI
- `03_ENGINE/agents/S14_4_PLANNING_AGENTS.py`: 기존 Candidate에 별도 opt-in `planning` 정책 제공. 오직 `obs` 공개 관측, `obs['legal_actions']` 및 승인 시험 규칙의 정적 행동 표 `GENERAL`/`BASICS` 사용.
- 현재 차례의 실제 합법 행동 각각에 대해 3층 제한 깊이 / beam width 6의 미래 작업 *근사* 탐색 실행. 각 후보는 골드·원유·기본군사력 B·S·정치·잔여 일꾼·칸 중복·군사 예약·인수 후 자금 소모 및 6R 마감을 평가한다.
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
