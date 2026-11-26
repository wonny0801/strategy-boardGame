# S20-WIN-1 — Windows package verification (initial implementation)

## 1. 종합 판정
**PARTIAL IMPLEMENTATION / PACKAGE COMPLETION REQUIRED / ACTUAL WINDOWS OPERATION NOT RUN / DIRECTOR AUDIT REQUIRED**

스크립트 초안과 무결성 기반 ZIP 빌더를 브랜치에 작성하였다. GitHub 커넥터로 소스 파일을 생성한 사실과 실제 로컬 실행·운영 검증을 구분한다. 본 세션에서 ZIP 파일을 **생성하거나 실행하지 않았다**. 실제 패키지 생성, ZIP CRC/SHA, 실행 성공, Windows 검증을 PASS로 주장하지 않는다.

## 2. 기준 및 보호
- Repository: `wonny0801/strategy-boardGame`
- 승인 기준 main: `6df632398aaae7b1a520670a1766b681bc682c8e`
- 감사 AI HEAD: `b7e7d854bb7e45a374154e2da870487c73ec3fd1`
- 기존 PR #22 병합 기준 commit 메시지 조회 완료.
- PR #17 보호: `ef5fc6e82e4caf77f7ec6b659738279f50e5a708`; 수정·병합·종료 조작 없음.
- S17 승인 SHA256: `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1`; 로컬 파일 바이트 재해시 NOT RUN.
- 신규 브랜치: `feature/S20-WIN-test-package`; 승인 main 직접 수정 없음.

## 3. 구현 파일
- `06_RELEASES/S20_WIN/tools/win_package.py`: Windows 진단, 파일 해시, 정상 실행 seed, 고정 재현 seed, loopback 포트 선택 및 준비 확인, 원본 서버 실행, ZIP 패키징 및 검사.
- `06_RELEASES/S20_WIN/START_GAME.bat`: Python 3.11 게임 시작.
- `06_RELEASES/S20_WIN/START_REPLAY.bat`: 기본 `19001`로 재현 실행.
- `06_RELEASES/S20_WIN/CHECK_ENVIRONMENT.bat`: 환경 검사.
- `06_RELEASES/S20_WIN/STOP_GAME.bat`: 강제 종료 대신 원본 게임 창 Ctrl+C 절차.
- `06_RELEASES/S20_WIN/README_KO.md`: 실행·기록 보관 안내.
- `04_TESTS/S20_WIN/S20_WIN_PACKAGE_TEST.py`: 파일 누락/변조/경로 이탈 및 ZIP 구조 시험 코드.

기존 엔진/정책/웹 서버와 GitHub Actions workflow는 변경하지 않았다.

## 4. 실행/빌드 계약
Windows 사용자: `START_GAME.bat` → Python 3.11 → 선행 환경 및 manifest 검사 → `127.0.0.1` 사용 가능 포트 탐색(8765~8794) → 기존 `S20_WEB_SERVER.py --port ... --seed ... --record-dir ...` → GET `/` 200 응답 후 브라우저 열기. 기본 일반 플레이 seed는 `secrets.randbits(63)`. 재현 모드는 명시 seed를 보낸다. 서버 원본 CLI의 기본 seed 19001은 변경하지 않는다.

기록 경로: `%LOCALAPPDATA%\\StrategyBoardGame\\private-records`. ZIP은 생성 시 `PACKAGE_MANIFEST.json`에 파일 SHA256, source commit, 승인 base main, 필요 Python 버전 등을 남기도록 구성. CRC와 ZIP 내부 파일 SHA 검사 코드를 포함한다. 실제 실행 및 검증 로그, exit code는 **NOT RUN / 없음**.

빌드 명령 (완전한 승인 원본을 포함하는 checkout에서):
```bash
python 06_RELEASES/S20_WIN/tools/win_package.py build --output S20-WIN-1.zip
python 04_TESTS/S20_WIN/S20_WIN_PACKAGE_TEST.py
```
Git 메타데이터가 있는 경우 승인 main이 빌드 HEAD의 조상인지 검사한다. Git 메타데이터가 없을 경우 `source_commit: unverified-source-copy`로 표시되므로 공식 배포 승인 근거가 될 수 없다.

## 5. 종료·보안 경계
현행 원본 서버의 `Session.abort()`와 Ctrl+C 핸들러 사용을 가정했다. 신규 비인증 종료 endpoint, 다른 프로세스 강제 종료, 외부 업로드, 권한 상승을 추가하지 않았다. **Windows에서 런처 자식 프로세스에 Ctrl+C가 전파되는지와 실제 ABORTED readback은 검증되지 않았다.** 해당 문제가 확인되면 엔진 보안 경계를 보존한 중단 메커니즘을 별도 승인 후 구현해야 한다. 포트 탐색→자식 bind 사이 TOCTOU 가능성이 있으므로 충돌 시 서버 오류 보고 경로를 확인해야 한다.

기존 Host/Origin/token/CSP 로직은 수정하지 않았다. manifest는 우발적/임의 변조 탐지용이며 디지털 서명이 아니다. 실제 Windows ACL 보안은 별도 실측 전까지 미검증.

## 6. 게이트 상태
| 게이트 | 상태 | 근거 |
|---|---|---|
| WIN-G01 | PARTIAL | 검사 코드 작성, 실제 ZIP 미생성/실측 해시 없음 |
| WIN-G02 | NOT RUN | Windows Python 검증 없음 |
| WIN-G03 | NOT RUN | 실제 loopback 서버 시작 없음 |
| WIN-G04 | NOT RUN | Windows 브라우저 연결 없음 |
| WIN-G05 | NOT RUN | 실제 합법 행동 없음 |
| WIN-G06 | NOT RUN | Windows 1920×1080 화면 없음 |
| WIN-G07 | NOT RUN | 실제 메뉴/reload 없음 |
| WIN-G08 | NOT RUN | 실제 Ctrl+C/종료 없음 |
| WIN-G09 | NOT RUN | 실제 ABORTED 기록 없음 |
| WIN-G10 | NOT RUN | 실제 원장/해시 readback 없음 |
| WIN-G11 | NOT RUN | Windows ACL 검사 없음 |
| WIN-G12 | PARTIAL | 기존 보안 코드 보존 확인, Windows 보안 실측 없음 |
| WIN-G13 | NOT RUN | 종료 후 재실행 없음 |
| WIN-G14 | PARTIAL | 진단/실행 스크립트 작성, 실행 미검증 |
| AI-WIN-01 | NOT RUN | UI 국가 선택 Windows 실측 없음 |
| AI-WIN-02 | NOT RUN | AI 턴/특수 입력 Windows 실측 없음 |
| AI-WIN-03 | NOT RUN | NORMAL/MILITARY/ABORTED 실측 없음 |
| AI-WIN-04 | PARTIAL | 일반/고정 seed 스크립트 작성, 재현 실행 미실시 |

## 7. 회귀/변경 영향
기존 서버 `S20_WEB_SERVER.py`의 실제 CLI, GET `/`, loopback bind, Session.abort 경계 정적 확인. 이전 R4 CI 13/13 SUCCESS는 역사적 승인 사실로 보존하되 이번 브랜치의 신규 CI나 Windows PASS로 승격하지 않는다. 기존 canonical 16 SHA 및 S13 95, S13-B 77 등 재실행 **NOT RUN**. 기존 4H, 2H/2AI, 1H/3AI는 소스 변경이 없으나 새 ZIP에서 동작 확인 필요.

## 8. 개발 환경·Actions·증거
GitHub 연동 API로 브랜치·파일 생성. 로컬 `git ls-remote` 시 DNS 오류 `Could not resolve host: github.com`를 실제 관측하여 clone 중단. 로컬 독립 소스 확보/실행 안 됨. Codex 사용 0, 신규 Windows runner 0, workflow 변경 0, 강제 Actions 재실행 0. ZIP 및 로컬 게임 로그 생성 0.

## 9. 미해결 P0/P1/P2
- **P0**: 실제 소스 checkout에서 ZIP을 빌드하고 SHA/CRC/manifest 검사 및 import/서버 시작 smoke 실행.
- **P0**: Windows에서 Ctrl+C 전파, ABORTED atomic 기록, 정상/군사 종료 기록 손상 여부 검사.
- **P1**: 운영자 기록 읽기/검증을 자동화한 안전한 진단 보고서 구현. 현재 `verify`는 환경·manifest 검사를 재실행할 뿐 게임 기록 SHA oracle 검사는 하지 않음.
- **P1**: 실제 Windows 환경/브라우저/1920×1080/국가 선택 및 1H/3AI 플레이/재시작·포트 충돌 시험.
- **P2**: 기존 UI 결과를 사용자에게 명확히 노출하는 기록 ID·보관 안내 개선, Windows 코드서명 및 배포 안내 검토.

## 10. S20-WIN-2 인계
S20-WIN-1의 P0가 모두 종료되고 총감독 독립 감사가 끝난 후 실제 Windows 패키지로 WIN-G02~13, AI-WIN-01~04와 기록 ACL·중단 안전성을 검증한다. 현재 사용자 PC에 GitHub Desktop 설치·clone·PowerShell 명령을 요청하지 않는다. 사용자 플레이테스트와 실제 인간 4인 G9는 계속 **NOT RUN**. 총감독 7 검토 및 사용자 승인 전 PR 병합·Release 발행 금지.
