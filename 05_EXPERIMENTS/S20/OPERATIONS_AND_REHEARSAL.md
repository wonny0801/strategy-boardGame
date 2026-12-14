# S20-A 운영 매뉴얼 및 사전 검증 기록
2026-11-24 | 기준 main 5900f08290b729dd699478602355e20176259c5a | DRAFT / 감독 감사 전 / G9 NOT RUN

## 권위 및 준비
S16 E46R 정본(07_DESIGN_PROPOSALS/S16/S16_E46R_CURRENT_INTEGRATED_SPEC.md), UNAPPROVED_DECISION_REGISTER, S19 현재 상태/README를 함께 사용. E25A/E26I S16 시험 한정, P10I 잠정. E43C 타이머/AFK/재접속/RNG 상세는 실제 인간 테스트 이후 마지막 단계. 공식 DEC 및 S17/S18/역사 기록 불변. 이 매뉴얼은 신규 게임 규칙이 아니다.

## 진행자 체크리스트
- 독립 감사 및 사용자 승인 후 테스트 실시. 진행자 1명과 실제 참가자 4명; 한 로컬 PC, 키보드, 공용 화면, 참가자별 기록지. OS 계정은 진행자 전용; 참가자에게 파일 탐색/터미널 명령 권한을 주지 않는다. 인터넷은 초기 저장소 확보에만 필요. Python 3.11 표준 라이브러리, Git, UTF-8 터미널.
- 저장소 접근 권한 확보 후 아래 명령. 테스트 전용 경로에 clone; 기존 작업 디렉터리를 덮어쓰지 않는다. main 고정 기준 재현용이며 S20 문서는 승인 후 별도 확인. SHA가 다르면 검증을 중지.
```bash
git clone https://github.com/wonny0801/strategy-boardGame.git
cd strategy-boardGame
git checkout --detach 5900f08290b729dd699478602355e20176259c5a
git rev-parse HEAD
python --version
python 03_ENGINE/S19_HUMAN_CLI.py --help
```
Windows는 python 대신 py -3.11 사용 가능. PowerShell: Get-FileHash 03_ENGINE/S17_S16_INTEGRATED_ENGINE.py -Algorithm SHA256. Linux/macOS: sha256sum 또는 shasum -a 256. 예상 56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1.
- 로그는 저장소 외부 진행자 전용 폴더의 새 파일명 사용. 예: Windows PowerShell에서 New-Item -ItemType Directory -Force "$HOME/S20-private"; 이어서 아래 명령(기존 동일 파일 있으면 실행 금지).
```powershell
py -3.11 03_ENGINE/S19_HUMAN_CLI.py --seed 19001 --log "$HOME/S20-private/B001.json"
```
다른 OS에서는 python3.11 및 개인 전용 폴더 사용. 실제 게임 시드는 참가자 전략과 무관하게 사전 기록하고 시드/원시 로그는 종료 전 참가자에게 공개하지 않는다(시드로 숨은 추첨 예측 가능). 19001은 알려진 리허설 시드 예시이며 실제 시험에는 사전에 별도 선정한 시드를 사용.
- 좌석 P1~P4를 사전 배정. Draft next nation 메뉴를 P1부터 순차 양도, 선택된 국가 매핑 기록. 이후 화면 국가 ID가 해당 참가자를 지정. 목표는 해당 국가 본인 선택. 시작 전 시험용 수치/잠정 규칙, 공개 정보, 중단 자유, 기록 범위, 전략 조언 금지, 시간 측정은 제한시간이 아님을 안내. 개인정보 동의 및 철회 처리 별도 로컬.
- 모든 메뉴에서 현재 국가를 확인하고 표시된 번호를 입력 후 Enter. 수량 메뉴도 표시된 인덱스이며 숫자 자체와 다를 수 있다(0이 1번). 잘못된 입력은 재시도. 행동 전 구매/승인, 배치, 원자 완료 후 허용된 구매/승인 또는 continue, 행동 후 구매/폐기/승인/finish. 기술/투표/산업 프롬프트에서 명시된 국가로 입력권 넘김. 최종 산업 5단계 국가는 자동 pass. 투표는 의장 다음부터 의장 마지막, 공개 진행. 승인 메뉴는 조건 미충족 시 거절 가능.
- 진행자는 용어/기존 규칙/번호 입력 방법만 설명. 중립적인 동일 설명을 전원에게 제공하고 질문·답변·시각 기록. 국가/목표/순서/행동/수량/승인/기술/투표/산업은 참가자 결정. 참가자의 숙고 시간을 임의로 제한하지 않는다. 진행자 대신 입력은 참가자 명시 결정 전달에만 한정하고 기록.
- 화면 정보는 VP/G/O/P/rate/B/M/R/Q/I/산업/일꾼/목표/궁극기/기술 및 점유·시장·TX·U. 별도 탭 없이 공용 상태 출력. 숨은 덱, RNG, 원시 스냅샷, continuation 상태 및 원시 로그 탐색 금지. 공용 화면 스크롤백은 공개 정보만; 실제 화면 유출 여부는 리허설에서 확인. 개인 심리/설문은 별도 비공개.
- 일반 숫자 오류/빈 입력: 안내 후 재입력, 엔진 REJECTED: 현재 상태 확인 후 합법 선택. 잘못 선택하여 확정된 행동의 undo 없음. 휴식은 입력 프롬프트에서 멈추고 별도 시간 기록, 프로세스 유지. EOF/Ctrl+C를 취소나 휴식 키로 사용하지 않는다.
- **프로세스 종료 후 continuation 복구 미지원.** 어댑터 resume_place/resume_agenda는 같은 객체/프로세스에서 검증된 경로만 복구한다. 일반 CLI submit()은 pending continuation에서 Blocked를 전파하고 main()은 종료 코드 2로 종료하므로 Ctrl+C/EOF 이후 자동 재개를 약속하지 않는다. 예상치 못한 예외는 fail-closed. CLI를 재시작하거나 투표/행동을 재제출하지 않는다. 진행자가 상태 주입하지 않는다. 중단 시 ABORTED/BLOCKED(원인 기록), 새 경기 ID로만 재시작. 중단 경기 PASS 금지. 로그가 종료 때만 저장되므로 중단 시 JSON이 없을 수 있음; 관찰 기록, 오류 문구, 마지막 공개 step, 시각만 확보. 기존 파일을 중단 경기 로그로 오인 금지.
- 종료 화면 NORMAL/MILITARY, 최종 라운드, VP/최종 breakdown을 기록. 군사 종료는 정상 최종 정산 없음. 승자/동률 근거는 원래 엔진 이벤트와 대조; 화면 표시만으로 불명확하면 UNKNOWN으로 남겨 분석자가 판정. 로그와 관찰지의 게임 ID/시드/종료 유형 대조. 파일 SHA256과 JSON의 canonical input/event SHA256 별도 기록. 설문은 토론 전에 독립 작성.
- 원시 로그는 접근 제한(Unix 0600 시도, Windows ACL 별도 확인; 동일 OS 계정 간 격리 없음). 파일 경로 및 백업 권한 확인. GitHub에는 익명 집계, 시드/해시/재현 명령 및 비식별 증거만. 이름/연락처/개인 원문/개인 식별 가능한 시간 정보 업로드 금지. 보존 기간과 삭제일은 사전 동의서에 명시; 동의 철회 시 연결 가능한 자료 삭제, 원시 데이터는 분석 종료 후 합의한 기한 내 안전 삭제. 보존/삭제 실행 기록은 진행자 로컬. 원시 로그를 Git 작업 폴더에 두지 않는다.

## 정적 검토 및 기존 실행 증거
S19 최종 HEAD d8d0ed639ec289aa85a43c02d9d88b9bd28c3a4d, Actions 45315652267 / job 138181745654 SUCCESS. 실제 job 로그 확인. 기존 결과를 신규 S20 실행으로 오인 금지.
| 검토 | 코드/기존 실행 | S20 신규 |
|---|---|---|
| draft/목표/순서/행동/구매/정산 | Terminal.run/order_choices/actions/post_action, 정상 6R 272 events/320 inputs, replay PASS | NOT RUN |
| 기술/AG04/원자개입 | live_tech_choice, atomic_boundary, R1~R3 PASS, seed19341 법적 경로 | NOT RUN |
| 산업/투표/궁극기 | scenario FOR/AGAINST/TIE_VOID/50G/tech ultimate PASS | NOT RUN |
| 군사 종료 | seed18210 R5, MILITARY_AUTO_END 1, FINAL_6R 0, U balance true | NOT RUN |
| 오류/재개 | R2/R3 adapter parity PASS; 일반 CLI 중단 종료는 별도 검증 필요 | NOT RUN |
| 공개정보 | R1 whitelist PASS; 화면/OS 경계는 추가 검증 | NOT RUN |
| 실제 로그 파일/시간/권한 | 코드상 정상종료 JSON, input_mode interactive/scripted; 실제 인간 여부 NOT VERIFIED | NOT RUN |
| 회귀 | S17 SHA/독립 R1/R2 PASS; S13 95, S13B 77/SKIP2/BLOCKED1 | NOT RUN |

## 리허설 실행 절차 (REHEARSAL / SCRIPTED)
기존 .github/workflows/s19_human_cli.yml 재사용. Ubuntu bash/Python3.11, set -euo pipefail. 정상 입력, 시나리오, 군사, R1/R2/R3, S17 R1/R2, S13 회귀를 workflow 명령 그대로 실행. 추가 로컬 점검: --help; 실제 stdin에 잘못된 번호/빈 줄 후 정상 번호, EOF 및 Ctrl+C 별도 테스트(종료2, 기존 로그 없음 확인); 정상 스크립트 로그 생성/해시/시간/권한 확인; 별도 계정/공용 화면에서 덱 미공개 확인. 실행하지 않은 것은 NOT RUN. 사람이 입력한 리허설도 실제 4인 독립 경기 증거가 아님.

## GAP / 감독 감사
P0: S19 검증 경로 CLOSED; 새로운 전체 경로 안전성 보장 없음. P1: 일반 CLI interruption은 프로세스 종료, 로그 소실 위험, 승자/동률/VP 원천 표시 부족, 동일계정 개인정보, 실제 운영 환경 검증. 최소 수정 후보(별도 승인): 같은 프로세스 내 명시적인 안전 재개 경로, 중단 증거 제한 저장(개인정보 보호 전제), 종료 결과 표시. 현재 코드 수정 없음. P2: 영어 메뉴/수량 인덱스/길이, 도움말 및 현장 편의. S20-B 시작 조건: 신규 회귀 및 현장 stdin/로그 검증, 운영자/4인/동의/권한 준비, 감독 독립 승인 및 사용자 승인. G9 NOT RUN.
