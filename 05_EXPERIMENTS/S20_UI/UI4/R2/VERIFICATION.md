# S20-UI-4-R2 — 구현 및 hosted CI 검증 대기

기준 main d18975995c394e07d2941de901b7fcafe6d43a13; 작업 기준 bd9716461fd141081f210a84538578e7e4611d49.

## 구현
- U4-P1-01: ROUND_END 및 산업 효과에서 중첩 객체/배열을 textContent 경로로 출력한다. 정치·정산 DOM에 실제 I_EXPIRE 및 [object Object] 부재 검증 추가.
- U4-P1-02: S20_RESULT_RESOLVER.py 읽기 전용 최종 판정. 원본 FINAL_6R·snapshot 일치, 4국, 정수 필드, 행동 번호 1~4의 중복 부재, 규칙 DEC-057 (VP 내림·초기 VP 오름·6R 행동 번호 내림). 불완전 정보 시 UNRESOLVED. 서버 표시와 비공개 운영자 JSON의 official_result가 동일 함수 사용. 원본 상태·이벤트에 삽입하지 않음.
- U4-P1-03: 기존 12개 Job 유지, ui3-recording bash pipefail 보완, 신규 1개 순차 전체 경기 Job(30분), 원본 비공개 JSON 업로드 제외.

## 역사적 보고 기준 (이번 구현 이후 재검증 결과 아님)
NORMAL seed19001: 6R, 320 inputs, 272 events, 22/54/47/28VP.
MILITARY seed18210 rotation0: 5R, N03, 318 inputs, 259 events.
TX seed19001: 6R, 328 inputs, 274 events, N04 step112, R507, TX 101VP.
NORMAL state f93a3d88fc8274aa74110eeb13c3b9ea476d3f082fb80ac42b9ac2b9e9dd2eaf; events 494dad0a9bf35e81feb993c438ae64801670e38cd5ebac10c8b72cf580ac7778
MILITARY state b083775f9738c2b70915e644d34450b9d3c08b903c7172b8b967acfaf1b39b7d; events edd4c02cbd7bc5d7907b3f7418bfce73954718ea280efef8f5920a60a27f1b2a
TX state d1e04c4aa4cb2950ccb4eca6615488d7e31a900d8af07459155fa63a2310263b; events 7e10d3e7c5bb4ec15ed73d9a93ca261fa1ce73af07a4b7b236f5eb622c58fe09
S17 immutable sha256 56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1.

## 게이트
과거 12개 Job 상당 회귀 및 SHA 10/10은 기존 보고 이력이다. 신규 HEAD의 실 CI 성공 결과로 대체할 수 없다. 별도 합성 동률 판정 시험은 실제 동률 경기 테스트가 아니다.
U4-G01~G14: G01 SHA 보존 목표; G02~G12 hosted independent NOT RUN/PENDING; G13 Windows NOT RUN/DEFERRED; G14 director review PENDING.
R2-G01~G10: 소스 구현 및 assertion 구성, 실제 hosted NOT RUN/PENDING.
인간 G9 NOT RUN, Windows/ACL NOT RUN, 실제 법적 동률 경기 NOT RUN.
E25A/E26I TRIAL ONLY, P10I PROVISIONAL, E43C DEFERRED.
GitHub PR, CI 실제 URL/상태는 원격 작업 후 실제 정보로 기록. 수동 dispatch/rerun 0 계획. 추가 Codex 사용 없음.
