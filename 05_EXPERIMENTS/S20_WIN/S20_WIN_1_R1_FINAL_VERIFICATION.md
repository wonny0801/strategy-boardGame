# S20-WIN-1-R1 최종 검증

**WINDOWS TEST PACKAGE COMPLETE / AVAILABLE EXECUTION VERIFICATION PASS / ACTUAL WINDOWS OPERATION NOT RUN / DIRECTOR FINAL AUDIT REQUIRED**

2026년 11월 26일 한국 시간 기준. PR #23은 Draft 상태로 유지하며 총감독 7의 독립 감사와 사용자 승인까지 병합을 보류한다.

## 소스와 빌드

| 항목 | 값 |
|---|---|
| 승인 main | `6df632398aaae7b1a520670a1766b681bc682c8e` |
| 승인 main 및 AI-1 감사 공통 tree | `238353437867fb3c191aa32a6e606d1feee751e7` |
| 인수한 PR #23 감사 HEAD | `96eda925124ea8098590c57a3bd61f79fdaa9ef0` |
| 패키지 제작 commit | `551017293e779c26fac98cb4a7f85414d6b2edca` |
| 패키지 제작 tree | `835c6880286ae5ec62b603672b5571f42a9316c8` |
| 최종 PR HEAD | [Draft PR #23 원격 HEAD](https://github.com/wonny0801/strategy-boardGame/pull/23/commits). 보고서 및 증거 커밋 이후에도 패키지 런타임과 빌더의 Git blob은 제작 commit과 같다. 정확한 원격 SHA는 제출 메시지에 기재한다. |
| 보호 PR #17 HEAD | `ef5fc6e82e4caf77f7ec6b659738279f50e5a708` |
| S17 SHA256 | `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1` |
| Codex 환경 | Debian GNU/Linux 13 x86_64, CPython 3.11.18, Chromium 156.0.8078.79, Playwright 1.65.2, Pillow 13.0.0 |

원격 브랜치와 PR의 HEAD를 확인한 뒤 기존 브랜치를 깨끗한 checkout으로 인수했다. 승인 main은 인수 HEAD와 제작 commit의 조상이다. 최초 차이는 10개 커밋, 신규 8개 파일, 405줄이었다. 실제 승인 런타임, 게임 규칙, AI, 웹 UI, S13B/S17/S18/S19, 회귀 오라클 및 workflow의 변경 경로는 0개다. 초기 검증 문서는 보존했다.

변경 파일은 `06_RELEASES/S20_WIN/`의 `START_GAME.bat`, `START_REPLAY.bat`, `STOP_GAME.bat`, `CHECK_ENVIRONMENT.bat`, `VERIFY_RECORD.bat`, `README_KO.md`, `tools/win_package.py`, `tools/verify_record.py`와 `04_TESTS/S20_WIN/`의 패키지 및 Chromium 시험 2개다. `05_EXPERIMENTS/S20_WIN/`에 이 보고서, S20-WIN-2 이관 문서, 실제 패키지 ZIP, manifest 사본, 검증 증거를 보존했다.

```console
python3.11 -B 06_RELEASES/S20_WIN/tools/win_package.py build --source 551017293e779c26fac98cb4a7f85414d6b2edca --output StrategyBoardGame_S20-WIN-1-R1_Test.zip
python3.11 -B 04_TESTS/S20_WIN/S20_WIN_PACKAGE_TEST.py
python3.11 -B 04_TESTS/S20_WIN/S20_WIN_PACKAGE_BROWSER_TEST.py StrategyBoardGame_S20-WIN-1-R1_Test.zip normal --output evidence --chromium /usr/bin/chromium
python3.11 -B 04_TESTS/S20_WIN/S20_WIN_PACKAGE_BROWSER_TEST.py StrategyBoardGame_S20-WIN-1-R1_Test.zip military --output evidence --chromium /usr/bin/chromium
```

- ZIP 크기 **115,798바이트**, 항목 **30개**. 고정 inventory의 파일 29개와 manifest 1개를 포함한다. SHA256은 `1b1f5b7415d0bead7f736845c9070f5299fe9301d26fefee30bca19d14590e2b`.
- ZIP CRC, 경로·목록, 승인 blob과의 바이트 일치 및 모든 파일의 SHA256을 확인했다. 같은 Python/zlib 환경에서 두 번 빌드한 ZIP의 전체 SHA256이 일치했다.
- 제품은 Python 3.11 표준 라이브러리와 브라우저를 사용한다. Git은 빌드에, Playwright와 Pillow는 검증에 사용했다. 시험용 checkout 및 의존성을 ZIP에 포함하지 않았다.
- 산출물 경로가 Linux 환경에 마운트되지 않아 접근 권한을 받은 뒤에도 읽기 전용 오류가 지속됐다. GitHub의 기존 비공개 Draft PR 경로에 115KB 규모의 실제 ZIP을 보존했다. 접근 권한이 있는 계정에서 내려받을 수 있다. [테스트 ZIP](artifacts/StrategyBoardGame_S20-WIN-1-R1_Test.zip) · [PACKAGE_MANIFEST.json](artifacts/PACKAGE_MANIFEST.json) · [검증 로그와 PNG](artifacts/S20-WIN-1-R1_Verification.zip)

## P0/P1/P2 판정

| ID | 작업 환경 판정 | 근거 |
|---|---|---|
| P0-01 | PASS | 승인 blob에서 실제 전체 게임 ZIP 생성, 청정 디렉터리 압축 해제, CRC와 파일별 SHA256 검사 |
| P0-02 | PASS | 별도 작업 디렉터리와 격리된 Python 자식에서 메뉴·정적 UI·합법 입력·AI·SIGINT 종료·JSON 확인 |
| P0-03 | PASS | 시작 실패, 실제 준비 타임아웃, 브라우저 실행 실패 후 자식 재수거. 기록 저장이 확인되지 않으면 성공 코드를 내지 않는다. |
| P1-01 | PASS | 기존 두 기록 스키마 지원. 상태·이벤트·AI 결정 canonical digest, 종료 이벤트·체크포인트, 입력 순서, 컨트롤러와 부모 입력, 자동 산업 패스 원장을 검사했다. JSON 손상, 해시 변조, 누락 필드, 참여자 불일치를 거절했다. |
| P1-02 | PASS | 실제 `build()`로 만든 ZIP을 입력으로 쓰는 패키지 시험 8개 실행. 추적 파일의 작업 트리 변경과 미추적 파일은 ZIP에 반영되지 않고, 보호 런타임을 바꾼 커밋은 거절했다. |
| P1-03 | PASS | 명시 commit/tree, Git blob allowlist 및 보호 S17 SHA. 필수 파일 누락, 항목 삭제, 절대경로·이탈·중복·대소문자 변형·심볼릭 링크·손상 거절. manifest는 파일 무결성과 원본 대조 자료다. |
| P1-04 | PASS | 자식이 loopback에 포트 0으로 직접 bind하고, 상속 stdout 파이프에 실제 포트를 보고한 뒤 메뉴 본문을 확인한다. 선점 가능한 probe 단계가 없다. 기존 30개 후보 포트 사용 중 및 별도 HTTP 200, 동시 실행, 시작 실패와 제한 시간 경계를 시험했다. |
| P1-05 | Linux PASS, Windows NOT RUN | 부모가 전용 stdin 파이프를 닫으면 승인 `Session.abort()`를 호출한다. STOP BAT는 종료 안내다. 진행 중 SIGINT, 정해진 대기 한도, ABORTED 단일 저장, 정상·군사 기록 재저장 및 덮어쓰기 방지를 시험했다. |
| P2-01 | 정적 PASS, Windows NOT RUN | ZIP 루트의 BAT, Python 3.11 미설치 안내, 한국어 사용 및 기록 진단. Linux에서는 한글·공백 경로에서 풀어 실행했다. |

## 실제 게임과 회귀

- 정상 1H/3AI Chromium 경기에서 국가·목표·시작 VP, AI 진행과 인간 차례, 6R 종료 및 `FINAL_6R` 1회를 확인했다. 입력 385개 중 AI 306개, 인간 역할 `TEST_AUTOMATION` 79개, 엔진 이벤트 323개다. State `751d49ec61726d25cb903e7f4e68154c95af30ef8d4af1d25b6e27223bd42ccb`, Event `ee601a3c47d9ca236d8fa6a926210d80d2aedc07910e39f149c29f80600a08b9`, AI decision `9470f1d0ed9c5295d92c28cd3768e30c28df6ce1643538b35e2d6e8ddc28344e`가 승인값과 일치했다.
- 군사 시험은 257개 엔진 이벤트의 실제 합법 선행 구간을 재생한 뒤 N03 실제 AI의 마지막 2개 입력을 실행했다. R5, 이벤트 259개, U 18 소멸, `FINAL_6R` 0개다. Chromium 결과와 아래 군사 SHA가 일치했다. 검증기가 선행 구간의 범위를 표시하며 해당 구간의 해시를 검사한다. 입력 귀속 검사의 대상은 실제 혼합 세션 구간이다.
- 독립된 실제 런처 시험에서 진행 중 합법 HTTP 입력과 새 대기 프롬프트를 확인한 뒤 SIGINT를 보냈다. 생성된 혼합 및 수동 `ABORTED`의 JSON과 SHA를 검증하고 재실행 후에도 저장된 기록이 유지됨을 확인했다. 브라우저 경기 자동화는 승인 시험용 HTTP 모드로 분류했다. 별도 런처 전송 시험은 제품 HTTP 수신 경로의 `HUMAN_UI` 분류를 확인했다. 실제 사람의 테스트 결과는 없다.
- 정책 예외와 엔진 `start_round` 예외를 각각 주입한 시험에서 실제 `BLOCKED` JSON과 검증기 PASS를 확보했다. 승인 AI 통합 시험 15/15가 통과했고, 같은 고정 입력의 반복 재현, 드래프트·정책·엔진 RNG 분리, 2H/2AI, 기술·의안·석유·승인 및 자동 산업 패스 경계를 재검증했다. 두 일반 실행의 운영자 기록 시드가 독립적이었고 명시 재현 시드 전달도 확인했다.
- Linux Chromium에서 메뉴 이동·reload, 메뉴 버튼 10개, 네 모서리 패널, 1920×1080에서 전체 페이지 스크롤 없음, 정상·군사 결과 UI를 확인했다. 증거 ZIP의 PNG 7개를 전체 디코딩하고 해상도 및 SHA256을 확인했다. 운영 기록 ID는 캡처에서 마스킹했다. HTTP Host/Origin/token, loopback, CSP, 운영자 원시 JSON 비공개 경계는 기존 시험과 압축 해제본에서 확인했다.
- S13 **95 PASS**, S13-B **77 PASS / 역사적 SKIP 2 / BLOCKED 1**. 승인 S19 입력·트랜잭션·continuation 및 S17 집중 시험, HTTP·기록·결과 검증도 로컬 재실행했다. 승인 오라클과 다음 16개 해시를 대조했다.

| 시나리오 | State SHA256 | Event SHA256 |
|---|---|---|
| TECH_CHILD | `49a96f212d99b82c3ddee6d8217a173054bf61515d29fa62f33b33a204c2b292` | `fafc14cb1b725cb7f77b171affe782d121316f89ce65908ea073f6cbd45fc5cb` |
| AG04 | `7707a8dc0cfc73ba67e9c9a1a6e74ce98b11ec5374b1ce8ec35820441711544c` | `8e6ff399ac4b8adfb17e1da605f786443a40cbef26ec965912b08f4de485a5df` |
| OIL | `6e73fe55cc23fd3ff9e8e311cd8eb65edb554478c97e922ea1fa2237ccb5da49` | `7a544ca1a029f7b792d3c3643d6039d3fc93cb4601b9e39b65c5c09012d82f36` |
| APPROVE | `7b4dfb0c8d46bd6f1e4457a7f50bd6edda7ec5fabc8df8582ce9e2027c8432e4` | `42755a026b8fdd68d389bf6296deeea1b5c6842826c0e365b05dd635b96119be` |
| ECON-F | `08a175c113cfa7b12e91a78ee017289ffa87ec6ec92a1ac19308729bd6ecd4d3` | `a4a706ff9615d0a03840e3848fc27d00a330107fa3e3e936326bf6445b8d0fbf` |
| NORMAL | `f93a3d88fc8274aa74110eeb13c3b9ea476d3f082fb80ac42b9ac2b9e9dd2eaf` | `494dad0a9bf35e81feb993c438ae64801670e38cd5ebac10c8b72cf580ac7778` |
| MILITARY | `b083775f9738c2b70915e644d34450b9d3c08b903c7172b8b967acfaf1b39b7d` | `edd4c02cbd7bc5d7907b3f7418bfce73954718ea280efef8f5920a60a27f1b2a` |
| TX | `d1e04c4aa4cb2950ccb4eca6615488d7e31a900d8af07459155fa63a2310263b` | `7e10d3e7c5bb4ec15ed73d9a93ca261fa1ce73af07a4b7b236f5eb622c58fe09` |

## WIN-G01~14 및 AI-WIN-01~04

| 게이트 | 현재 환경 | 실제 Windows |
|---|---|---|
| WIN-G01 | PASS · 원본 Git blob, ZIP CRC, manifest와 29 SHA256 | NOT RUN |
| WIN-G02 | PASS · Linux Python 3.11.18 | NOT RUN · 사용자 Python과 Launcher |
| WIN-G03 | PASS · 실제 loopback, 커널이 선택한 포트, 자식 준비 확인 | NOT RUN |
| WIN-G04 | PASS · Linux Chromium 실제 페이지 | NOT RUN |
| WIN-G05 | PASS · 합법 실제 HTTP 선택과 AI 정책 | NOT RUN |
| WIN-G06 | PASS · 1920×1080, 네 모서리 패널, 전체 페이지 스크롤 없음 | NOT RUN |
| WIN-G07 | PASS · 메뉴 및 reload, 10개 탭 | NOT RUN |
| WIN-G08 | PASS · SIGINT, 준비/브라우저 실패 종료, 자식 수거 | NOT RUN · BAT와 콘솔 Ctrl+C |
| WIN-G09 | PASS · 실제 혼합 및 레거시 ABORTED, 단일 저장 | NOT RUN |
| WIN-G10 | PASS · 승인 SHA, 정상/군사/중단/BLOCKED 및 변조 거절 | NOT RUN |
| WIN-G11 | PASS · Linux 운영자 파일의 POSIX 권한 기존 시험 | NOT RUN · Windows 파일·폴더 ACL |
| WIN-G12 | PASS · loopback, Host/Origin/token/CSP, 운영 정보 경계 | NOT RUN |
| WIN-G13 | PASS · 동일 패키지 재실행 및 기존 기록 보존 | NOT RUN |
| WIN-G14 | PASS · 동일 환경 ZIP 재생성, 고정/일반 시드, 축약 진단 | NOT RUN |
| AI-WIN-01 | PASS · 국가 선택, HUMAN 1/AI 3 배정 | NOT RUN |
| AI-WIN-02 | PASS · AI 진행, 인간 차례, 실제 특수 입력 회귀 | NOT RUN |
| AI-WIN-03 | PASS · 정상, 군사, ABORTED, BLOCKED와 기록 | NOT RUN |
| AI-WIN-04 | PASS · 독립 일반 시드, 고정 시드, 재실행, 4H 및 2H/2AI | NOT RUN |

## 원격 반영과 S20-WIN-2

기존 PR #23의 브랜치에 한 번 반영한다. 제출 경로는 현재 workflow의 실행 경로에 해당하지 않는다. Workflow 변경, 신규 hosted Windows runner, dispatch 또는 rerun은 없다. 기존 CI 13개 job 결과는 AI-1의 역사 검증으로 보존한다. 이번 작업의 hosted CI 판정은 NOT RUN이다.

남은 P0/P1 운영 게이트는 실제 Windows에서 BAT, 콘솔 Ctrl+C, 브라우저, 기록 저장 및 Windows ACL을 확인하는 것이다. 실제 인간 4인 검증은 별도 단계다. [S20-WIN-2 이관](S20_WIN_2_HANDOFF.md)

총감독 7에게 같은 제작 commit에서 재빌드한 ZIP SHA, 패키지 runtime diff, 기록 검증, Windows 운영 게이트 인계 및 Draft 유지 여부의 독립 감사를 요청한다. [Draft PR #23](https://github.com/wonny0801/strategy-boardGame/pull/23)
