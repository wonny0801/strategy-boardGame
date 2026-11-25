# S20-UI-4A/B 검증 및 인계

**브라우저 전체 경기 3경로 완료. 총감독 감사 및 hosted CI 검증 대기.** 승인 main `d18975995c394e07d2941de901b7fcafe6d43a13`. UI-3 승인 HEAD `db233177f06630fcaf2a8704303bd7f1ebf737b6`. 이 보고서와 증거를 포함한 최종 HEAD는 Git에서 확인한다.

Debian 13, CPython 3.11.18, Node 24.22.3, Playwright 1.51.0, 이미지 내 Chromium 156.0.8078.79. 실제 loopback HTTP와 1920×1080 뷰포트를 사용했다. S17 SHA256 `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1`.

## 코드와 결과

`04_TESTS/S20_UI/S20_UI4_FULL_BROWSER_TEST.py`는 승인된 S19 CLI 정책에서 독립 원장을 만든 뒤 새 게임부터 화면의 공통 선택 버튼을 Playwright로 클릭한다. 기존 전용 버튼 경로는 UI-3 회귀에서 검사했다. 각 원본 prompt와 전체 옵션, 클릭 index, 입력 순번, 참가자 연결, snapshot, 원장 전체와 SHA를 대조했다. 원본 엔진, 운영 코드, Workflow와 정본 수치는 변경 범위 밖이다.

| 경로 | 실제 결과 | 입력 | 이벤트 |
|---|---|---:|---:|
| NORMAL 19001 | 정상 6R, N01~N04 최종 VP 22/54/47/28 | 320 | 272 |
| MILITARY 18210 rot0 | 5R N03, 마지막 원본 MILITARY_AUTO_END | 318 | 259 |
| TX 19001 | 정상 6R, N04 단일 소유, #112 TX-01 취득, 최종 R507 및 TX 101 VP | 328 | 274 |

군사 CLI 역사 기준 310은 국가·목표를 인자로 전달한다. 브라우저 풀 경로는 같은 네 국가와 목표를 8회 실제 클릭으로 선택해 318이며 이벤트 SHA는 역사 기준과 동일하다. 정상 종료는 엔진 점수와 출처를 표시하며, 엔진의 권위 있는 최종 순위 필드가 없어 동률 승자 표시는 보류한다. 군사 승자는 엔진 종료 이벤트를 사용한다.

완료된 ROUND_END 6/4/6개를 이벤트 step, G/O/B/P/VP 변화, 생산 효율, 영향력, 임시 일꾼 수 변화, 산업 선택, 안건, U 전후와 공개 원자까지 대조했다. 정상 기준 경로에서는 U 생성·지급·이월·소멸 및 임시 일꾼 만료가 미발생했다. 군사 R4에서 U 생성 1건 및 N03 지급이 관측됐다. R5에서는 N03의 MIL-M-B1 자기 원자 완료 직후 #259에서 MILITARY_AUTO_END가 발생하고 미지급 U 18이 소멸했다. TX 경로의 다른 국가 동시 320 경쟁은 미관측이다.

기록은 임시 비공개 디렉터리에서 파싱했다. 스키마, ID, FULL_END, 익명 attribution, 실제 클릭 receipt와 prompt/index, 상태 및 이벤트 무결성, 추가 선택 UI 없음, 단일 파일 및 중복 중단 거절을 확인했다. 부모·자식 기록과 내부 장애/중단 경합 세부 계약은 기존 TECH_CHILD 및 UI-3 기록 회귀에서 확인했다. 실행 주체는 브라우저 자동화이며 인간 G9는 NOT RUN이다.

## 게이트 및 이슈

| 게이트 | 판정 |
|---|---|
| G01 | PASS 승인 main, S17 SHA |
| G02–G04 | PASS 정상·군사 완주 및 CLI/브라우저 전체 일치 |
| G05 | PASS N04 합법 취득·독점 1건·최종 TX, 동시 경쟁 미관측 |
| G06 | PASS 관측 정산 경로, 미발생 사건은 위에 명시 |
| G07 | PASS 원본 점수·군사 종료 대조, 공식 정상 동률 경로 미실행 |
| G08 | PASS 실제 NORMAL/MILITARY 파일 및 기존 기록 회귀 |
| G09 | PASS 관측 경로의 선택 가능성, 라운드별 좌석·페이지 크기·reload, 전용 카드 경로는 기존 집중 회귀 |
| G10 | PASS 관측 공개 응답 및 기존 HTTP·기록 파일 비공개 회귀 |
| G11 | 로컬 기존 12 Job 상당과 신규 3경로 PASS, hosted PENDING/BLOCKED |
| G12 | 27개 PNG 디코딩·SHA·ZIP CRC 검증, 대표 화면 시각 확인 |
| G13 | NOT RUN / DEFERRED. 실제 운영 Windows PC에서 1920×1080, loopback, 기록 폴더와 JSON ACL 확인 필요 |
| G14 | 총감독 독립 감사 및 사용자 승인 대기 |

P0/P1 신규 확정 결함 없음. 첫 군사 병렬 개발 실행은 마지막 클릭 후 결과 표시 5초 제한을 넘겼고 최종 실행은 동일 제한으로 통과했다. 고부하 시 결과 지연은 P2 관찰 사항이다. 기록 회귀의 첫 실행은 외부 cwd에서 하위 프로세스 경로 해석에 실패했다. 저장소 루트에서 기존 시험을 그대로 다시 실행해 exit 0을 확인했다.

기존 12 Job에 해당하는 20개 명령은 최종 유효 실행 모두 exit 0. S13 95 PASS, S13-B 77 PASS / 역사 SKIP 2 / BLOCKED 1. 이 보고서 끝에 개별 종료 코드와 SHA를 첨부한다.

## 인계

최종 CI VERIFICATION PENDING/BLOCKED. GitHub API의 Forbidden 때문에 Draft 생성과 Job 조회에 접근 제한이 있다. 수동 dispatch/rerun 0. 신규 hosted 검증은 총감독 승인 후 기존 Chromium 준비를 재사용하는 단일 Job에 NORMAL, MILITARY, TX를 순차 실행하는 변경을 권장한다. 클라우드 개발 환경의 병렬 개별 경과 시간은 약 5–6분이며 hosted 순차 성능은 미측정이다. 12 기존 필수 Job은 유지한다.

```bash
git fetch origin feature/S20-UI-4-full-game-integration
git rev-parse FETCH_HEAD
export PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S19:04_TESTS/S17
for mode in NORMAL MILITARY TX; do
  python -u 04_TESTS/S20_UI/S20_UI4_FULL_BROWSER_TEST.py "$mode" --output /tmp/ui4-evidence || exit
done
```

로컬 실제 로그와 시간은 `/workspace/ui4/final/`, 기존 회귀는 `/workspace/ui4/regression/`, 안전한 캡처 아카이브는 `/workspace/ui4/UI4-PNG.zip`에 있다. 원본 PNG SHA는 [PNG_SHA256.txt](PNG_SHA256.txt)에 있다. E25A/E26I TRIAL ONLY, P10I PROVISIONAL, E43C DEFERRED.

## 실제 실행 원장 요약

```text
S19_SCENARIO_INPUT_TESTS 0
S19_R1_LIVE_CHOICE_BOUNDARIES 0
S19_R2_TRANSACTION_SAFETY 0
S19_MILITARY_NUMERIC_PATH 0
S17_R1_INDEPENDENT_TESTS 0
S17_R2_ATOMIC_AND_MUTATION_TESTS 0
RUN_VERIFIED_REGRESSION 0
S19_INPUT_PATH_TESTS 0
S20_UI_HTTP_TEST 0
S20_UI3_RESULT_BROWSER_TEST 0
S20_UI_BROWSER_TEST 0
S19_R3_CONTINUATION_PARITY 0
S20_UI3_INDUSTRY_BROWSER_TEST 0
TECH_CHILD 0
S20_UI_TABLE_BROWSER_TEST 0
OIL 0
S20_UI3_POLITICS_SETTLEMENT_BROWSER_TEST 0
S20_UI3_RECORD_TEST 1
AG04 0
APPROVE 0
S20_UI3_RECORD_TEST repository-root retry 0
NORMAL final 272 FINAL_6R [['N01', 'POL_FINAL', 0], ['N02', 'POL_FINAL', 0], ['N03', 'POL_FINAL', 0], ['N04', 'POL_FINAL', 0], ['N01', 'NF', 0], ['N01', 'NO', 0], ['N01', 'TX', 0], ['N02', 'NF', 20], ['N02', 'NO', 10], ['N02', 'TX', 0], ['N03', 'NF', 0], ['N03', 'NO', 0], ['N03', 'TX', 0], ['N04', 'NF', 0], ['N04', 'NO', 0], ['N04', 'TX', 0]]
MILITARY final 259 MILITARY_AUTO_END [['U_DESTROY', 18]]
prior MIL-M-B1 N03 self completed atom
TX final 274 FINAL_6R [['N01', 'POL_FINAL', 6], ['N02', 'POL_FINAL', 6], ['N03', 'POL_FINAL', 6], ['N04', 'POL_FINAL', 0], ['N01', 'NF', 0], ['N01', 'NO', 0], ['N01', 'TX', 0], ['N02', 'NF', 20], ['N02', 'NO', 10], ['N02', 'TX', 0], ['N03', 'NF', 0], ['N03', 'NO', 0], ['N03', 'TX', 0], ['N04', 'NF', 20], ['N04', 'NO', 10], ['N04', 'TX', 101]]
research {'N01': 0, 'N02': 0, 'N03': 0, 'N04': 507}
```

- NORMAL exit 0, real	5m30.301s user	1m34.667s sys	0m11.468s. {"mode": "NORMAL", "seed": 19001, "inputs": 320, "events": 272, "state_sha256": "f93a3d88fc8274aa74110eeb13c3b9ea476d3f082fb80ac42b9ac2b9e9dd2eaf", "event_sha256": "494dad0a9bf35e81feb993c438ae64801670e38cd5ebac10c8b72cf580ac7778"}
  - ROUND_END 1 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 2, 'N02': 2, 'N03': 2, 'N04': 2}]] industry ['INDUSTRY_DEVELOP', 'INDUSTRY_DEVELOP', 'INDUSTRY_DEVELOP', 'INDUSTRY_DEVELOP'] U creation 0 temporary worker expiration 0
  - ROUND_END 2 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 2, 'N02': 2, 'N03': 2, 'N04': 2}]] industry ['INDUSTRY_DEVELOP', 'INDUSTRY_DEVELOP', 'INDUSTRY_DEVELOP', 'INDUSTRY_DEVELOP'] U creation 0 temporary worker expiration 0
  - ROUND_END 3 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 3, 'N02': 3, 'N03': 2, 'N04': 3}]] industry ['INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_DEVELOP', 'INDUSTRY_PASS'] U creation 0 temporary worker expiration 0
  - ROUND_END 4 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 3, 'N02': 3, 'N03': 3, 'N04': 3}]] industry ['INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_PASS'] U creation 0 temporary worker expiration 0
  - ROUND_END 5 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 3, 'N02': 3, 'N03': 3, 'N04': 3}]] industry ['INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_PASS'] U creation 0 temporary worker expiration 0
  - ROUND_END 6 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 3, 'N02': 3, 'N03': 3, 'N04': 3}]] industry ['INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_PASS'] U creation 0 temporary worker expiration 0
- MILITARY exit 0, real	5m17.842s user	1m31.437s sys	0m10.690s. {"mode": "MILITARY", "seed": 18210, "inputs": 318, "events": 259, "state_sha256": "b083775f9738c2b70915e644d34450b9d3c08b903c7172b8b967acfaf1b39b7d", "event_sha256": "edd4c02cbd7bc5d7907b3f7418bfce73954718ea280efef8f5920a60a27f1b2a"}
  - ROUND_END 1 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 0, 'N02': 1, 'N03': 0, 'N04': 0}], ['N04', 'CAUTION']] industry ['INDUSTRY_PASS', 'INDUSTRY_DEVELOP', 'INDUSTRY_PASS', 'INDUSTRY_DEVELOP'] U creation 0 temporary worker expiration 0
  - ROUND_END 2 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 0, 'N02': 2, 'N03': 0, 'N04': 0}], ['N01', 'CAUTION'], ['N04', 'RIOT']] industry ['INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_DEVELOP', 'INDUSTRY_DEVELOP'] U creation 0 temporary worker expiration 0
  - ROUND_END 3 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 0, 'N02': 3, 'N03': 0, 'N04': 0}], ['N04', 'RIOT']] industry ['INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_DEVELOP', 'INDUSTRY_PASS'] U creation 0 temporary worker expiration 0
  - ROUND_END 4 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['U_PAID', 'N03'], ['I_EXPIRE', {'N01': 0, 'N02': 3, 'N03': 0, 'N04': 0}], ['N04', 'RIOT']] industry ['INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_DEVELOP', 'INDUSTRY_PASS'] U creation 1 temporary worker expiration 0
- TX exit 0, real	1m55.775s user	1m2.401s sys	0m7.394s. {"mode": "TX", "seed": 19001, "inputs": 328, "events": 274, "state_sha256": "d1e04c4aa4cb2950ccb4eca6615488d7e31a900d8af07459155fa63a2310263b", "event_sha256": "7e10d3e7c5bb4ec15ed73d9a93ca261fa1ce73af07a4b7b236f5eb622c58fe09"}
  - ROUND_END 1 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 2, 'N02': 2, 'N03': 2, 'N04': 0}]] industry ['INDUSTRY_DEVELOP', 'INDUSTRY_DEVELOP', 'INDUSTRY_DEVELOP', 'INDUSTRY_DEVELOP'] U creation 0 temporary worker expiration 0
  - ROUND_END 2 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 2, 'N02': 2, 'N03': 2, 'N04': 0}], ['N04', 'RIOT']] industry ['INDUSTRY_DEVELOP', 'INDUSTRY_DEVELOP', 'INDUSTRY_DEVELOP', 'INDUSTRY_PASS'] U creation 0 temporary worker expiration 0
  - ROUND_END 3 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 3, 'N02': 3, 'N03': 2, 'N04': 0}], ['N04', 'RIOT']] industry ['INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_DEVELOP'] U creation 0 temporary worker expiration 0
  - ROUND_END 4 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 3, 'N02': 3, 'N03': 3, 'N04': 0}], ['N04', 'RIOT']] industry ['INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_PASS'] U creation 0 temporary worker expiration 0
  - ROUND_END 5 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 3, 'N02': 3, 'N03': 3, 'N04': 0}], ['N04', 'RIOT']] industry ['INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_PASS'] U creation 0 temporary worker expiration 0
  - ROUND_END 6 atoms [['N01', 'UPKEEP'], ['N02', 'UPKEEP'], ['N03', 'UPKEEP'], ['N04', 'UPKEEP'], ['I_EXPIRE', {'N01': 3, 'N02': 3, 'N03': 3, 'N04': 0}], ['N04', 'RIOT']] industry ['INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_PASS', 'INDUSTRY_PASS'] U creation 0 temporary worker expiration 0
  - TX 112 {'N01': 0, 'N02': 0, 'N03': 0, 'N04': 101}

| 기존 경로 | Snapshot SHA256 | Events SHA256 |
|---|---|---|
| TECH_CHILD | 49a96f212d99b82c3ddee6d8217a173054bf61515d29fa62f33b33a204c2b292 | fafc14cb1b725cb7f77b171affe782d121316f89ce65908ea073f6cbd45fc5cb |
| AG04 | 7707a8dc0cfc73ba67e9c9a1a6e74ce98b11ec5374b1ce8ec35820441711544c | 8e6ff399ac4b8adfb17e1da605f786443a40cbef26ec965912b08f4de485a5df |
| OIL | 6e73fe55cc23fd3ff9e8e311cd8eb65edb554478c97e922ea1fa2237ccb5da49 | 7a544ca1a029f7b792d3c3643d6039d3fc93cb4601b9e39b65c5c09012d82f36 |
| APPROVE | 7b4dfb0c8d46bd6f1e4457a7f50bd6edda7ec5fabc8df8582ce9e2027c8432e4 | 42755a026b8fdd68d389bf6296deeea1b5c6842826c0e365b05dd635b96119be |
| ECON-F | 08a175c113cfa7b12e91a78ee017289ffa87ec6ec92a1ac19308729bd6ecd4d3 | a4a706ff9615d0a03840e3848fc27d00a330107fa3e3e936326bf6445b8d0fbf |

27 decoded PNGs with ZIP CRC 70686d8663aa5b508a656e7ae4104cbf20c1963ca2bb8595dc3a9eb540f96627

검증 소스 커밋 `4169ec896d504d62112b7b816cf448e866bb02d1`. 이후 증거 커밋은 Markdown, PNG, 해시 목록을 추가한다. 원격 push 1회로 제출한다.
