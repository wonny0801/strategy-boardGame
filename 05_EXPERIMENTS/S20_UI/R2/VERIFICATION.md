# S20-UI-3-R2 검증 및 인계

기준 main `5e90daa4b429bb23831c3c22f30a63409dacbdfd`. PR #20 감사 HEAD `fe291db345fddbc7421f196132ab70ffb9370b28`. 로컬 검증 소스 커밋 `433a4625af486609e2f783aeda2877983531e177`. 이후 증거 커밋은 이 보고서와 PNG만 추가한다.

R1은 총감독 6 감사에서 12/12 SUCCESS, ZIP CRC 12개, 1920×1080 PNG 60개, 기존 SHA 10/10으로 확인되었다. [R1 CI](https://github.com/wonny0801/strategy-boardGame/actions/runs/45566730948) · [감사](https://github.com/wonny0801/strategy-boardGame/pull/20#issuecomment-7156103328)

## 변경 및 결과

- P1-07. S20_WEB_SERVER.py의 예외 처리에서 stop 요청 기록과 내부 장애 결과를 함께 확정한다. S20_UI3_RECORD_TEST.py의 합성 스레드 시험은 원본에서 blocked assertion exit 1, 수정 후 exit 0. 보호된 checkpoint 상태·이벤트 SHA, 단일 파일, 중복 중단 거부, 공개 snapshot을 확인했다. 기존 정상 중단 및 NORMAL/MILITARY 선행 완료 경합 검사도 통과했다.
- P1-08. S20_PLAYTEST_RECORDS.py는 같은 국가·참가자에 대해 나중에 입력된 ENGINE_ACCEPTED만 미연결 거절에 귀속한다. 합성 기록 검사에서 원본은 중간 선택을 연결해 exit 1, 수정 후 exit 0. 서로 다른 두 국가의 미해결 거절, 중간 선택, 중복 귀속, 기존 부모·자식 시퀀스 검사를 실행했다. 실제 ECON-GROWTH 거절 후 ADVANCE와 TECH_CHILD JSON 연결도 통과했다.
- P1-09. S20_UI3_INDUSTRY_BROWSER_TEST.py에서 실제 N02 발전 후 다음 prompt와 렌더링을 기다렸다. 화면 산업 0→1, 골드·원유·VP와 엔진 수치, INDUSTRY_DEVELOP 원장을 대조했다. 첫 라운드 합법 경로다. [발전 완료 PNG](ui3-industry-developed.png)
- P1-10. 상위 README에 R1 실제 감사 결과와 R2 계약을 추가했다.

## 자체 실행

Debian 13, CPython 3.11.18, Playwright 1.51.0, 이미지 내 Chromium 156.0.8078.79. 스크립트별 실제 exit code는 아래와 같다. Python 컴파일, JS 구문, S17 엔진 해시도 확인했다. S17 SHA256은 `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1`이다.

```text
S19_SCENARIO_INPUT_TESTS 0
S19_MILITARY_NUMERIC_PATH 0
S19_R2_TRANSACTION_SAFETY 0
S19_R1_LIVE_CHOICE_BOUNDARIES 0
S17_R1_INDEPENDENT_TESTS 0
S17_R2_ATOMIC_AND_MUTATION_TESTS 0
RUN_VERIFIED_REGRESSION 0
S20_UI_HTTP_TEST 0
S19_INPUT_PATH_TESTS 0
S19_R3_CONTINUATION_PARITY 0
S20_UI3_RESULT_BROWSER_TEST 0
S20_UI_BROWSER_TEST 0
S20_UI3_INDUSTRY_BROWSER_TEST 0
TECH_CHILD 0
S20_UI_TABLE_BROWSER_TEST 0
OIL 0
S20_UI3_POLITICS_SETTLEMENT_BROWSER_TEST 0
S20_UI3_RECORD_TEST 0
AG04 0
APPROVE 0
 ```

| 경로 | state SHA256 | events SHA256 |
|---|---|---|
| TECH_CHILD | 49a96f212d99b82c3ddee6d8217a173054bf61515d29fa62f33b33a204c2b292 | fafc14cb1b725cb7f77b171affe782d121316f89ce65908ea073f6cbd45fc5cb |
| AG04 | 7707a8dc0cfc73ba67e9c9a1a6e74ce98b11ec5374b1ce8ec35820441711544c | 8e6ff399ac4b8adfb17e1da605f786443a40cbef26ec965912b08f4de485a5df |
| OIL | 6e73fe55cc23fd3ff9e8e311cd8eb65edb554478c97e922ea1fa2237ccb5da49 | 7a544ca1a029f7b792d3c3643d6039d3fc93cb4601b9e39b65c5c09012d82f36 |
| APPROVE | 7b4dfb0c8d46bd6f1e4457a7f50bd6edda7ec5fabc8df8582ce9e2027c8432e4 | 42755a026b8fdd68d389bf6296deeea1b5c6842826c0e365b05dd635b96119be |
| ECON-F | 08a175c113cfa7b12e91a78ee017289ffa87ec6ec92a1ac19308729bd6ecd4d3 | a4a706ff9615d0a03840e3848fc27d00a330107fa3e3e936326bf6445b8d0fbf |

위 10개 값을 기존 기록과 대조했다. 새 PNG는 실제 디코딩한 1920×1080 RGB이며 SHA256은 `721c479b5fdbb1d879173b6747711ee44e5123c48a24223a18a99a766a79eb44`이다. 해당 실행의 로컬 로그는 /workspace/r2/<검사명>.log, 종료 코드는 exits.txt에 있다. 공개용 증거는 이 보고서와 발전 완료 이미지다.

## 감사 범위와 재개

G01 설정, G02 기술, G03 정치 3종, G04 산업, G06 입력 기록, G07 저장, G08 loopback/POSIX, G09 화면·엔진 회귀는 해당 실행 경로에서 확인했다. G05 종료 UI는 fixture 범위이며 정치·정산은 실제 첫 라운드다. G10은 로컬 증거 확보, 최종 CI artifact 감사 대기. G11 최종 HEAD GitHub CI 검증 대기. G12 독립 감사 및 사용자 병합 승인 대기. G9 실제 인간 NOT RUN, Windows ACL NOT RUN. E25A/E26I TRIAL ONLY, P10I PROVISIONAL, E43C DEFERRED.

수동 dispatch/rerun 0회. 최종 HEAD 자동 실행 횟수·run 링크는 GitHub 확인 필요. 동일 SHA에 대해 중복 실행하지 않는다. [PR #20 검사](https://github.com/wonny0801/strategy-boardGame/pull/20/checks)

```bash
git fetch origin feature/S20-UI-3-specialized-interaction
git rev-parse FETCH_HEAD
gh pr checks 20 --repo wonny0801/strategy-boardGame
gh run list --repo wonny0801/strategy-boardGame --workflow s20_ui.yml --commit "$(git rev-parse FETCH_HEAD)"
```
