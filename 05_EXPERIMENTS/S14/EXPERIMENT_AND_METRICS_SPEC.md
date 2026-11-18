# S14 실험·지표 계약 — 총감독 검증용

## 실험 데이터 스키마 (게임 단위)
- `game_id`, `trial_profile`, `patch_profile`, `engine_sha256`, `agent_sha256`, `seed`, `draft_order`, `objectives`, `action_number_history`, `nation_to_agent`, `seat_order`, `status`(NORMAL/MILITARY/FAIL/BLOCKED), `end_round`, `winner`, `tie_group`, `replay_sha256`, `errors`
- 국가별 4행: `nation`, `agent`, `initial_VP`, `final_VP`, `rounds_played`, `placements`, `free_basics`, `reinforcement_claims`, `ultimate_used`, `specials_approved`, `tech_claims`, `tx_owned`, `market_owned`, `market_U_earned`, `oil_purchased`, `oil_spent`, `B_lost_to_upkeep`, `P_final`, `Q_final`, `R_final`, `M_final`, `G_final`, `O_final`, `win_type`.
- 이벤트별 모든 자원/점수 변동, 기술 선택 전후, U_created/U_paid/U_destroyed/U_outstanding, 누적 원자 완료경계·player-turn 법적 여부, 정책 의사결정 점수·선택 이유.

## 기준선 실험의 샘플 설계
1. 4국과 7종 정책을 교차 배치. 모든 정책을 유리한 국가 한 곳에만 고정하지 않는다. 좌석·행동 번호·드래프트·상대 정책의 효과를 분리한다.
2. 되도록 균형 잡힌 동일구성 paired-seed 실행; 결과에는 **실제 서로 다른 국가/정책 조합** 수를 기재한다. N=100은 최소 목표이지 검증 통과 보장이 아니다.
3. 상태주입 fixture, scripted_demo, AI 완주 경기는 서로 다른 통계로 집계한다.
4. 동일 정책 대칭경기, 무작위 정책, 전용 전문 정책과 적응형 전략을 섞어 구성효과를 측정한다.
5. 회귀 오류/무한루프/모든 행동이 무료칸으로 고착되거나 합법 선택이 없는 상태는 성공률 분모에 포함.

## 해석 규칙
- 정상 VP와 군사 즉시 승리는 동일 VP 표본에 합치지 않는다. 승률은 공동 우승 처리방식 명시.
- 국가 고유 강점과 AI 정책 품질을 혼동하지 않는다. 국가와 정책은 독립 교차할당.
- 변화 원인의 독립 식별을 위해 1회 시험 패치는 가능한 한 하나의 원인만 수정한다.
- 승률과 분포의 신뢰구간/표본 제약, 국가/정책별 최소 N을 표시한다. 보이는 차이만으로 공식 수치 자동 변경 금지.
- 게임 전체 설계의 재미·가독성·소요시간은 사람 관측 전까지 미검증.
- 결과 파일에 미실시 시험은 NOT RUN, 승인 불가 과거 케이스는 역사 SKIP/BLOCKED 유지.

## 위협·악용 체크리스트
- B≥121 유지비 25O 고정의 군사 집중, 극단적 초과 B를 정상적으로 감당하는지
- 거래소 인수 직전 자기 원유 구매로 U를 늘려 장기 이득을 창출하는 루프
- 4국 기술 선점: T1~T4 공급, 누적연구력이 임계 도달할 때 선택 거부/소프트락
- 정당한 행동 끝 구매 및 업적 승인/원자 경계 군사 조기종료
- 지지율 폭동 방치, 정치 전문화의 VP/경제 효율
- 추가 일꾼으로 얻는 유효 선택보다 무료 기본칸 반복이 많은지
- 우선권 선택/국가 임의 선택 목표, 고유 목표, 최고 연구 TX 점수의 비대칭