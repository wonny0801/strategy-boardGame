# 03 — 초기 세팅, 최적화 및 작업 수용 기준

상태: 사용자 승인 개발 지침. P00의 구체적 설정/측정 목표 및 작업 분할은 구현 전 확정.

## 프로젝트 기반 세팅

- 현행 전환 기준은 Unity 6.7 LTS 6000.7.0f1 (ea2b73bb28cf)이다. P00-02 당시의 설정은 아래에 기록한다. 실제 설치한 정확한 패치와 패키지 호환 확인 후 ProjectVersion.txt에 고정. 임의 업그레이드 금지. 2D Windows PC, uGUI/TMP, 렌더 파이프라인은 필요한 기능 기준으로 결정; 불필요한 3D/후처리/패키지 추가 금지.
- 기존 저장소에 독립 Unity 프로젝트 폴더(예: UnityProject/)를 두고 기존 Python/문서/과거 검증 원본과 구분. 경로명은 확정 전 후보.
- Assets, Packages(manifest/lock), ProjectSettings, .meta 포함. Library/Temp/Obj/Logs/UserSettings/빌드 산출물/IDE 생성 파일/로컬 비밀은 제외; 실제 프로젝트 .gitignore 검토. Force Text 직렬화/메타 파일 보존. 파일 이동 시 Unity GUID 유지. 대형 바이너리 Git LFS는 필요성과 용량 정책 확인 후 도입.
- 폴더 예: Assets/_Game/{Scenes,Prefabs,Art,Data,Scripts/{Domain,Application,AI,Presentation,Infrastructure,Composition},Editor,Tests/{EditMode,PlayMode}}. 외부 에셋/라이선스 분리. asmdef 의존성/테스트 경계를 실제 파일로 관리.
- 프로젝트 설정, 입력 시스템, 해상도/스케일 정책, 색상/폰트/한국어 가독성, 씬 진입, 로그 경로, 버전 관리, 빌드 절차를 README에 기록. 현재 테스트는 직접 인게임 진입; 국가 선택/시드 등 시작 설정 방식은 UI 범위 확정 시 결정. 외부 서버/SDK는 이번 범위 아님.
- 실제 개발은 사용자 Windows PC의 로컬 Codex 앱으로 진행(사용자 확정). Unity 프로젝트 경로, Editor 버전, 접근 권한 및 로컬 컴파일/테스트 실행 가능 여부 먼저 확인. 일반 ChatGPT 총감독은 실제 로컬 실행을 직접 확인했다고 주장하지 않고 제출된 증거와 GitHub 변경을 독립 감사한다. 접근 불가 시 소스 작성만 PASS로 보고하지 않는다.

## P00-02 — 사용자 확정 초기 설정 (2026-12-08)

상태: SET-01~08 사용자 결정 완료. 구현 및 로컬 실행 검증은 별도. 이 절은 위 초기 세팅 후보보다 우선한다. 룰북 변경 없음.

| ID | 확정 사항 |
|---|---|
| SET-01 | Unity 6000.3.30f1 (2fdaaa454674), 기존 URP 17.3.0 및 Renderer2D 유지. 불필요한 후처리·조명 최소화. 실제 활성 파이프라인 검사. 버전 임의 변경 금지. |
| SET-02 | uGUI 2.0.0 + TextMeshPro. 고정 UI Scene/Prefab 저장, Inspector 직접 편집. 한국어 글꼴 및 향후 다국어 고려. 이미지 규약은 02_SCENE_UI.md 참조. |
| SET-03 | Input System 1.20.1 단독 사용, Active Input Handling=New, EventSystem/InputSystemUIInputModule. 마우스 중심, 레거시 혼용 금지. 모달 뒤 입력 차단, AI 중 상태 변경 입력 금지(정보 조회 허용), 중복 확정 방지. 단축키 후속. |
| SET-04 | 필수 패키지 유지, 불필요한 직접 의존성 선별 제거. 아래 목록 및 검증 조건 적용. |
| SET-05 | Windows Standalone x86-64, Mono를 개발과 정식 출시 모두 사용. .NET Standard 2.1, DirectX 11 우선. 개발 빌드/스크립트 디버깅은 필요한 검증에 사용, 출시용과 구분. IL2CPP 전환·호환성 시험 제외. Editor 코드 빌드 제외, 빌드 산출물 미커밋. |
| SET-06 | Force Text, Visible Meta Files, GUID/.meta 보존, Inspector 직접 참조, Sprite (2D and UI), Prefab 재사용, ScriptableObject 정의/런타임 상태 분리. Addressables 현 단계 미도입, P00-09 및 정식 에셋 적용 시 측정 후 재검토. Git LFS 필요 시 별도 승인. |
| SET-07 | 아래 프로젝트 공통 실행 설정 적용. 구체 UI 배치와 성능 합격 기준은 후속 단계 확정. |
| SET-08 | 루트 AGENTS.md 단일 관리, 상세 규약과 룰북은 기존 정본 참조. 불필요한 문맥/로그 재열람 및 반복 검증 금지, 필수 검증 생략 금지. |

### SET-04 패키지

- 유지: com.unity.render-pipelines.universal 17.3.0, com.unity.2d.sprite 1.0.0, com.unity.ugui 2.0.0(TMP 포함 여부 로컬 확인), com.unity.inputsystem 1.20.1, com.unity.test-framework 1.6.0 및 필수 간접 의존성.
- 제거 대상(실제 참조/의존성 확인 후): com.unity.2d.animation, com.unity.2d.aseprite, com.unity.2d.psdimporter, com.unity.2d.spriteshape, com.unity.2d.tilemap, com.unity.2d.tilemap.extras, com.unity.2d.tooling, com.unity.visualscripting, com.unity.multiplayer.center, com.unity.timeline. 필수 참조 또는 필요한 간접 의존성이 발견되면 유지하고 근거 보고.
- 조건부: com.unity.collab-proxy(실제 Unity Version Control 사용 여부 확인), com.unity.ide.visualstudio, com.unity.ide.rider(실제 IDE 사용 여부 확인). 불명확하면 유지. 기본 내장 모듈 일괄 제거 금지.
- manifest/lock 정합성 및 변경 diff, 패키지 해결, 실제 임포트·컴파일·Play 확인. 유지 패키지 버전 임의 업그레이드 금지. 새 패키지는 별도 검토.

### SET-07 공통 설정

- 기준 UI 1920×1080, 16:9, 최소 1280×720은 지원 후보. 기본 테두리 없는 전체 화면, 창 모드/해상도 변경/창 크기 조절 지원 방향. Canvas Scaler: Scale With Screen Size, Match Width Or Height, 초기 Match 0.5. 실제 Canvas 및 해상도별 가독성 검증은 P00-07. 비표준 비율 지원 범위는 그때 결정.
- 초기 목표 60 FPS, VSync 기본 활성화, Run In Background 활성화. 실제 주사율/VSync와 FPS의 관계를 기록하며 60 FPS를 하드 보장하거나 성능 합격으로 간주하지 않음. FPS 옵션 후속. HDR/후처리/MSAA 기본 비활성화, Linear Color Space, GPU Instancing 필요 시 검토. 실제 URP 및 품질 설정의 적용 범위 확인.
- Company Name/Product Name 기존값 유지, 버전 0.1.0, 기본 언어 한국어. 물리 기본 설정 유지, 규칙 계산은 물리/프레임과 분리.
- 환경 설정은 PlayerPrefs 사용 가능, 게임 상태 저장에는 사용 금지. 개발 로그와 게임 기록 분리. 설정 화면/저장 코드/게임 UI 구현은 P00-02 범위 밖. 사용자 설정 지속 및 화면 변경 시 게임 상태 불변은 후속 구현 수용 조건.
- 성능 합격 수치 및 타깃 사양은 P00-09 실제 측정 후 확정. 

### P00-02 범위 및 완료 증거

로컬 Codex는 승인된 설정만 적용하고 실제 패키지 해결/임포트/컴파일, SampleScene Play 및 렌더링, Windows x64 Mono 최소 독립 실행 빌드 및 실행을 검증한다. 후자는 환경/백엔드 검증을 위한 빈 프로젝트 빌드이며 게임 완성 검증이 아니다. 실행 불가 항목은 BLOCKED/NOT RUN 및 원인 기록. UI/Canvas/설정 화면/게임 규칙/asmdef/데이터 시스템은 후속 단계에서 구현한다. 실제 적용 설정 및 후속 적용 항목을 구분한다. 사용자 작업 및 GUID 보존, Git Ignore, 원격 HEAD/보호 PR 무결성 확인. P00-01 상세 로그가 있다면 함께 제출하고 재실행은 필요한 항목만 한다. 실제 적용 결과 및 독립 감사 후 사용자 승인 병합. 

## P00-03 구조 수용 기준

P00-01/02는 PR #37 병합으로 종결. P00-03 구조 및 수용 조건의 정본은 [01_ARCHITECTURE.md](01_ARCHITECTURE.md#p00-03--구조-확정-2026-12-08-사용자-기술-결정-위임) STR-01~08. G02의 구조 범위 검증을 수행하고 G03~06 전체 종결로 간주하지 않는다. 실제 EditMode/PlayMode 테스트 및 일반 Windows Mono 빌드에서 Editor/Test 제외를 확인한다. 핵심 실행 증거는 보고서에 포함하거나 파일로 제출한다.

## P00-04 아키텍처 설계 수용 기준

[01_ARCHITECTURE.md](01_ARCHITECTURE.md)의 ARC-01~10을 설계 정본으로 검토한다. 룰북 v0.3 전체 및 기존 asmdef와 일치, 모든 필수 선택/자동 전이/Reset/Confirm/공개 정보/명령 원자성 및 종료 경계 추적, 구현 책임과 검증 시나리오 명시. 설계 전용 PR에서는 Unity 실행을 이전 P00-03 증거로 참조하되 신규 실행은 NOT RUN, 코드·설정 변경 금지. P00-05/06 실제 구현 및 테스트 이전 G03/G05/G06 종결 금지. 발견한 기획 불명확점은 사용자 판단 사항으로 분리한다.

## P00-05 데이터 수용 기준

[01_ARCHITECTURE.md](01_ARCHITECTURE.md)의 DAT-01~08 정본 적용. 승인 v0.3 데이터 전수 대조, 구조 검증/기본값 대조 분리, 실제 저장 SO 및 Inspector 편집·재로드, 순수 C# 불변 변환/정규화 해시, 오류 거절, 실제 Unity 테스트 및 Windows Mono 일반 빌드. 사용자 로컬 변경 격리·보호. G03 데이터 부분만 검증하며 전체 규칙 실행/차례/UI/AI 검증은 후속. 코드 및 데이터 실무 검증 증거 확보 후 총감독 감사/사용자 승인.

## P00-06 상태·차례 수용 기준

[01_ARCHITECTURE.md](01_ARCHITECTURE.md)의 STA-01~10 정본 적용. 1R 준비·비특수 발전·연구 선택/연쇄 및 안건 진입 경계까지만 실제 구현·검증. C/B/W 및 명령 원자성, 권한/공개 정보, 공통 RuleSet 참조/효과 실행, Reset/Confirm, 실제 핵심 테스트 검증. 미지원 기능은 명시적 미구현, 전체 게임 플레이/G03/G05/G06 종결 금지. 아래 V2 정책에 따라 체크포인트 A/B/C의 관련 검증과 마지막 전체 EditMode 1회, 일반 Windows 빌드는 기본 후속 이월.

## P00-07 UI 공통 기반 수용 기준

[02_SCENE_UI.md](02_SCENE_UI.md)의 UI-01~08을 적용한다. 실제 저장 Scene/Prefab·Inspector 편집 유지, 일반20/특수3 및 모달/입력 차단, P00-06 지원 명령 바인딩, 관찰자 권한 경계. V2 Codex 실제 컴파일·관련 PlayMode 및 최종 전체 EditMode 1회, 총감독 작성 지시서로 사용자 직접 Editor Play/Inspector·UI 편집 검증. 필수 사용자 결과 수용 후 종결. Windows 빌드/전수 해시/상세 ZIP 기본 이월. G04 기반 범위만, 전체 G05/G06 미종결.

## P00-08 — 로컬 테스트·디버깅 자동화 (2026-12-09)

총감독 기술 결정 VAL-01~06. 사용자 지시: 이번 작업 한 번만 사용자 직접 검증 없이 Codex 구현 및 필수 실행 검증으로 진행. 이후 사용자 직접 검증 원칙 복귀. V2 등급, Sol Medium/Standard, 독립 감사 및 별도 사용자 병합 승인 유지.

- VAL-01: `08_UnityProject/Tools/Validation/Invoke-UnityTests.ps1` 단일 재사용 PowerShell 진입점 및 같은 폴더 README. 필요할 경우 작은 XML 집계/자체 검사 helper만 분리. Windows PowerShell 5.1 호환 우선, 별도 패키지/설치/CI 불필요. 기본 프로젝트 경로는 스크립트 위치에서 결정, 승인된 예외 작업 경로 및 Unity.exe 명시 가능, UPG-03에서 지정한 승인 Editor 6000.7.0f1 확인, 잘못된 경로/버전/플랫폼/인자 명시적 거절. 한글·공백 경로 지원. 기존 사용자 Editor/프로젝트 강제 종료/초기화 금지. 열린 프로젝트 또는 다른 실행과 충돌 시 안전하게 차단 또는 Unity의 실제 실패 보고. 검증 기본 경로와 Editor 잠금 처리는 P00-08U-R1 단일 작업 공간 정책을 따른다.
- VAL-02: Quick(지정 EditMode 또는 PlayMode, 필터 선택 가능), Regression(EditMode 전체 후 PlayMode 전체 순차) 두 모드면 충분. Unity CLI batchmode 및 기존 검증된 Test Framework 명령 재사용. 테스트 완료 전 종료 유발 옵션 금지. 각 실행 고유 출력 디렉터리(기본 프로젝트의 gitignored TestResults/ 하위), XML·Editor 로그 분리, 이전 XML 재사용 금지. stdout은 간결한 결과 중심. 실제 process exit code를 보존하고 정해진 정상 완료를 확인; 타임아웃 등 실패 시 자기가 시작한 프로세스만 안전 종료 가능, 기존 프로세스 영향 금지. 외부 Windows 빌드 자동화/프로파일 수집은 P00-09/10 실제 필요 시 추가, 이번 범위 제외.
- VAL-03: 실제 NUnit XML 집계(실행/통과/실패/스킵/기타), 종료 코드 및 로그 경로. 성공은 exit0 + 새 유효 XML + 1개 이상 실제 실행 + 실패/스킵/기타 미통과 0 + 성공 결과 및 카운트 일관성. 0개·누락·손상·비정상 종료·실패·스킵·미완료 결과를 PASS 금지. XML 파싱의 외부 엔티티/네트워크 조회 금지. 실패 시 실패 테스트명·짧은 메시지/관련 로그 일부만 표시, 전체 로그 자동 재출력 금지. 실패 원인 불명 시 원본 경로와 BLOCKED/FAIL 상태 제공. 전체 스크립트는 모든 요청 검증이 통과했을 때만 exit0.
- VAL-04: 최소 구조화 결과 summary.json 또는 동등한 간단한 파일, 실행 일시, 프로젝트/Editor 버전, Git HEAD(가능한 경우)와 dirty 여부, 실행 명령/플랫폼/필터, 실제 결과 수/종료 코드, XML/로그 경로, 오류 요약. Git HEAD만으로 dirty 상태의 실제 입력 동일성 주장 금지. 생성물은 기존 TestResults ignore 활용, 외부 출력 경로 사용 시 미커밋 안내. 실패 원본 로그는 로컬 보존. 실제 명령 재현 방법과 진단 방법 README에 한 번 정리. 런타임 상태/숨은 덱/미확정 명령 등 외부 로그 노출, 공개 디버그 상태 변경 API, 새로운 런타임 로깅 프레임워크 금지. 디버깅은 현재 단계에서 테스트 실패 요약과 기존 Unity 로그/스택 추적 활용으로 제한.
- VAL-05: 집계/실패 판정은 작은 격리 fixture로 정상, 0개, 실패/스킵, 누락/손상 XML, 비정상 exit 등을 대표 검사. 실제 작성한 도구로 Quick 1회(예: ProgressTracksTests) 및 Regression 1회(기존 EditMode 59 + PlayMode 2 예상, 실제 수 확인) 실행. 중복 전체 회귀/빌드/GUI/화면 캡처/전수 해시/ZIP 금지. 기존 테스트 삭제/약화 금지. 핵심 결과와 실행 명령/최종 SHA/실패 원인만 짧게 보고. 실제 실패 판정 테스트는 가짜 결과를 실제 Unity 통과 증거로 사용하지 않음. 사용량/PC 종료로 중단 시 구현 단위별 commit/push, WIP 및 미완료 검증 기록.
- VAL-06: 변경 범위는 위 Tools/Validation 및 필요 최소 ignore/개발 문서/CURRENT. 게임 코드/Scene/Prefab/SO/asmdef/ProjectSettings/Packages/룰북/Python·S20 보존. 이번 작업에는 수동 GUI 검증 자체가 필요하지 않으므로 사용자 검증 대기 없음. Codex의 실제 자동 실행 결과 및 총감독 정적 감사로 수용 판단, 전체 G06 종결 아님. P00-09 선행 및 main 병합 금지.

## P00-08U — Unity 6.7 LTS 전환 (2026-12-10)

사용자 Unity 6.7 LTS 업그레이드 결정. 공식 2026-12-09 출시 6000.7.0f1을 전환 대상으로 지정. 기존 6000.3.30f1 기준의 종결 기록과 현재 main은 보존하고 별도 PR에서 전환한다. 독립 감사/사용자 직접 검증/사용자 명시적 병합 승인 후 새 버전을 정식 기준으로 확정. P00-09 선행 금지. V3 환경 변경의 필수 호환성 검증을 수행하되 성능 측정은 P00-09에서 수행. Sol Medium/Standard 기본.

- UPG-01 보호 및 기준: 실제 로컬 clone 경로를 확인하고 사용자 미커밋/미추적 변경·카메라·기존 Editor 설치를 보존. main 10b64e580350e2d242c7797ee425fb1583b0027b에서 만든 기존 전환 브랜치를 사용, clean worktree 등 격리. 임의 stash/reset/force push/프로세스 종료 금지. 설치된 6000.7.0f1 Unity.exe 및 실제 revision 확인. 미설치/라이선스 차단은 BLOCKED로 보고. 기존 6.3 설치 삭제 금지. 공식 릴리스 https://unity.com/kr/releases/editor/whats-new/6000.7.0f1 및 업그레이드 가이드 https://docs.unity.com/en-us/engine/6000.7/manual/upgrade-guides 를 참조. 6.4→6.5→6.6→6.7 가이드의 관련 변경 검토, 중간 Editor 설치·실행은 직접 전환이 실패하거나 공식 요구가 있을 때만.
- UPG-02 실제 전환: 대상 Editor를 사용한 실제 import/API updater(필요시) 및 compile, Unity가 작성한 ProjectVersion.txt/정확 revision과 호환 패키지 manifest/lock 반영. 파일 버전 문자열만 변경하여 전환 완료 선언 금지. 기존 URP 2D, Renderer2D, uGUI/TMP, Input System, Windows x64 Mono, API compatibility 및 승인 설정 유지. CoreCLR/IL2CPP/새 렌더 기술/Addressables/새 기능 도입 금지. 호환 가능한 최소 패키지 변경, Unity가 요구한 변경과 선택 변경 구분. 엔진 API 변경 대응만 허용, 규칙/수치/UX 변경 금지. 씬/프리팹/SO 및 GUID 보존, 필요 자동 직렬화 변경만 검토, 기존 에셋/사용자 변경 덮어쓰기 금지.
- UPG-03 실행 도구 및 문서: VAL 실행기의 기존 승인 버전/기본 Unity.exe 경로를 대상 버전에 맞추고 기존 엄격한 버전 검사 유지. README 및 현행 AGENTS/개발 지침의 활성 버전 기준을 일치시킨다. 종결된 이전 실행 기록을 소급 수정하지 않는다. 필요한 Unity/패키지 자동 변경만 포함하며 관련 없는 정리 작업 금지.
- UPG-04 필수 실행: 6000.7.0f1에서 실제 import/compile, 기존 Invoke-UnityTests.ps1 Regression 1회(EditMode 59/PlayMode 2 기준, 삭제·약화 금지), 실제 Windows x64 Mono 빌드 1회(Game.unity 명시, SampleScene 빈 빌드 대체 불가). 기존 Build Profile/씬 목록은 불필요한 영구 변경 금지, 필요시 격리된 임시 빌드 진입점 사용. 실제 빌드 산출물/로그 및 Runtime/Editor/Test 경계 확인. 빌드/로그 미커밋. 기존 테스트 실패 시 관련 원인만 수정 후 필요한 재실행. 현재 QA 수동 좌석 교대는 Editor 전용, Player에 자동으로 활성화하지 않으며 정상 플레이어의 현재 기능 제한 명시. 성능 개선·전체 게임 완성 검증은 범위 밖.
- UPG-05 사용자 검증 및 감사: Codex는 수동 GUI 검증/캡처/상세 체크리스트 작성하지 않는다. 실제 실행 가능한 빌드 경로, 검증 프로젝트 경로, Editor와 빌드 버전, 검증 대상 HEAD 및 실제 자동화 요약/실패 경고를 제공한다. 총감독이 소스/설정/패키지/씬/에셋 무결성 감사 후 사용자에게 6.7 Editor Game 씬의 초기 진입·팝업·배치·초기화·확정·트랙/Inspector 대표 확인 및 실제 Windows Player 실행 검증을 안내. 사용자 결과 수용 전 종결/병합 추천 금지. 최종 테스트/빌드 대상의 실제 추적 입력 SHA-256 또는 동등한 바이트 일치 증거 자동 수집, 상세 정상 로그 분석 반복 금지. 관련 핵심 증거/summary 및 빌드 로그 발췌 제공, 원본 로컬 보관. 미실시 항목 NOT RUN/BLOCKED, 기존 6.3 증거를 6.7 실제 실행 증거로 사용 금지.
- UPG-06 작업 경계: 의미 있는 단위별 commit/push(실제 전환 직후 중간 저장), 기존 Draft PR 갱신, 사용자 승인 전 main 병합 금지. 롤백은 6.3 승인 main/기존 설치 및 별도 clone을 사용, 6.7 변환 프로젝트를 6.3으로 덮어 열지 않음. 보호 PR #17, 룰북 v0.3, Python/S20 보존. 신규 Actions/패키지 무분별한 갱신/다른 기능 선행 금지.

## P00-08U-R1 — 단일 개발 작업 공간 (2026-12-10)

- 개발과 Unity 검증은 기존 GitHub 클론 `C:\Users\User\Documents\GitHub\strategy-boardGame`의 `08_UnityProject`에서 수행한다. 사용자와 Codex가 같은 프로젝트를 사용하며 작업별 브랜치와 PR을 유지한다. 작업 시작 전에 기존 git 변경을 확인하고 보호한다. 충돌 가능성이 있는 작업이나 자동 검증 전에는 실행 중인 Editor를 사용자가 저장하고 정상 종료하도록 요청한다.
- 기존 단계의 격리 checkout·프로젝트 복사본 지침은 당시 기록이다. 현행 작업에서 별도 Worktree 또는 프로젝트 복사본을 만드는 경우에는 사용자의 별도 승인이 필요하다.
- 실행 검증 입력이 앞서 검증한 입력과 동일하면 기존 결과를 재사용한다. 차이가 있는 경우 변경 영향에 해당하는 검증만 수행하고 대조 결과를 기록한다.

## Unity 검증 효율화 정책 — 사용자 승인 (2026-12-09)

P00-06 재개부터 적용. 과거 종결 증거/기획/기술 구조는 유지한다. 이 절은 이전 작업 지시·STA-10 등에서 요구한 검증의 빈도, 증거 형식, 반복 빌드 조건보다 우선한다. 실제 실행이 필요한 핵심 규칙의 합격 기준은 낮추지 않는다. 후속 총감독이 작업마다 위험 등급 및 예외를 지정한다.

| 등급 | 대상 | Codex 필수 실행 |
|---|---|---|
| V0 | 문서/비실행 변경 | 신규 Unity 실행 없음 |
| V1 | 국소 구현/수정 | 실제 컴파일 및 관련 위험 회귀 테스트 |
| V2 | 핵심 시스템/통합 | 실제 컴파일, 핵심 시나리오 신규/관련 테스트, 최종 전체 EditMode 회귀 1회; PlayMode는 실제 영향이 있을 때 |
| V3 | 마일스톤/배포/환경 변경 | 적용 가능한 전체 자동화 테스트, 실제 Windows 빌드/플레이어, UI/성능/입력 무결성 등 해당 게이트 증거 |

- 역할: 로컬 Codex는 구현, 실행 환경에서만 가능한 필수 검증, 실패 원인 수정에 집중. ChatGPT 총감독은 설계, 룰북/코드 정합성, 참조/의존성, Git diff/보호 대상, 논리적 위험, 원격 파일/데이터 비교 및 최종 독립 감사를 담당. 동일 정적 감사를 실무에서 반복하지 않는다. 로컬 사전 상태/변경 보호/커밋·push 확인은 실무의 필수 작업. 총감독은 로컬 실행을 직접 했다고 주장하지 않는다.
- 테스트는 위험/불변식/공통 처리 경로 중심. 서로 중복되는 시나리오는 대표 또는 매개변수화 테스트로 통합. 모든 순열/모든 필드/유사 사례의 기계적 조합을 신규 테스트로 만들지 않는다. 권한, 원자성, 비용·보상, 초기화·확정, 공유 소유권/공개 정보, 필수 선택·연쇄 및 진행 불능 방지 등 핵심 위험은 실제 테스트한다. 기존 테스트를 사용량 절약 이유로 삭제/약화하지 않는다. 테스트 개수 자체가 목표가 아니다.
- V2는 체크포인트별 변경 관련 테스트만, 최종 통합 시 전체 EditMode 회귀 1회. 변경 영향이 없는 PlayMode, 일반 Windows 빌드/실행, Inspector 화면 재검증은 다음 적합한 통합/V3 단계로 이월하여 NOT RUN과 사유 기록. 설정/패키지/asmdef/빌드 대상 변경 또는 Player 고유 위험은 영향에 맞게 등급 상향. 실패/불일치/새 위험이면 필요한 범위만 추가 실행. V3의 이미 검증된 동일 입력 증거는 재사용 가능.
- 실행 도구: 기존 Unity CLI/테스트 명령 재사용. 반복되는 명령/XML 집계는 단순 PowerShell 등으로 자동화하고 성공 시 집계만 확인, 실패 시 관련 로그만 읽는다. 실제 도구의 exit code, XML 결과·실행 개수/실패/스킵 및 파일 존재를 확인(0개 발견/미생성 결과를 PASS 금지). 신규 자동화 프레임워크 과잉 구현 금지. P00-08에서 재사용 검증 도구를 정리하며, 현재 P00-06을 위해 별도 대규모 도구 작업을 선행하지 않는다.
- 증거: 실제 실행 명령(재현 가능), 검증 대상 커밋 또는 코드 변경 상태, 테스트 수/실패·스킵, 오류 요약, 최종 HEAD/PR, 미실시/미결 사항을 짧게 보고. 원본 XML/로그는 로컬 보관. 총감독 검토에 필요한 최소 XML/핵심 로그는 첨부하거나 본문에 제공하며 로컬 링크만을 독립 열람 증거로 간주하지 않는다. V0~V2에서 상세 ZIP/전체 입력 SHA-256 전수 검사/스크린샷 기본 요구 폐지. 필요 시 총감독이 특정 증거만 요청. V3는 해당 게이트의 증거 제출 및 입력 무결성 검증. 비밀/사용자 자료/생성물 미커밋.
- 중간 저장: 의미 있는 작동 단위마다 기존 Draft PR 브랜치에 논리적 commit/push, 최소 진행 기록(CURRENT 또는 PR 본문에 완료 범위·실제 테스트·다음 작업). 긴 체크포인트 끝까지 기다리지 않는다. 한도 임박/중단 시 자기 작업만 WIP로 보존하고 검증 미완료 명시. 사용자 변경/다른 세션 변경/비밀 포함 금지. 원격 변경이 있으면 fetch 및 이력/충돌 확인 후 비파괴 통합, 강제 push/reset 금지. push 실패 시 로컬 커밋과 실패 이유 보고. main은 독립 감사와 별도 사용자 승인 전 금지.
- P00-06/07/08 V2(07 실제 UI 검증 필수), P00-09/10 V3, P00-11 V3 증거 재사용 중심. 각 작업 위험도에 따라 조정. P00-06은 C/B/W·명령 원자성·연구 연쇄/선택·공개 정보 등 STA 핵심 검증 유지, 최종 일반 Windows 빌드/플레이어·전체 해시·상세 ZIP은 기본 NOT RUN. 기존 승인 빌드는 현재 코드 실행 증거가 아님. 이후 통합 게이트에서 누락 실행 보완.
- 모델 운영: 정형 작업 낮은/중간 추론, 일반 구현 중간, 복잡한 상태/설계/실패 원인에만 높은 추론. 실무 지시의 변경 범위·현재 체크포인트 중심 읽기, 관련 없는 전체 룰북/역사/정상 로그 반복 열람 금지. 단 변경 규칙의 정본 확인 필수. 실제 기획 충돌 및 사용자 승인 사항은 기존 절차 유지.

## 사용자 직접 실행 검증 — 역할 분리 추가 확정 (2026-12-09)

전략 보드게임 Unity 구현 전 단계에 적용하며 P00-07부터 시행한다. 기존 V0~V3 검증의 위험도와 합격 기준은 유지하고, 실제 GUI 검증의 수행 주체 및 제출 흐름을 변경한다. 이전 문서·프롬프트가 Codex에게 수동 Editor/Player 조작·Inspector 시험·화면 캡처를 요구하면 이 정책이 우선한다.

- Codex: 승인 범위 구현, 실제 컴파일, 필수 위험 자동화 테스트(관련 EditMode/PlayMode 및 등급별 최종 회귀), 실패 원인 수정, 필요한 경우 등급별 CLI 빌드. 수동 Unity GUI 조작/Inspector 변경·저장 시험/해상도 확인/실제 플레이/화면 캡처/사용자용 상세 검증 지시서 작성은 기본 금지(총감독이 특별한 이유로 지정할 때만). 자동화된 PlayMode 테스트는 필요한 위험 검증으로 유지하고 수동 GUI 검증을 자동화하기 위한 대규모 도구 제작은 하지 않는다. 실행 미실시 항목은 NOT RUN 또는 USER VALIDATION PENDING으로 기록.
- 총감독(ChatGPT): 구현 완료 PR의 실제 소스·씬·프리팹·정의·참조를 정적 감사. 위험 기반으로 사용자가 직접 실행할 항목을 선정하고, 해당 최종 HEAD의 실제 경로/Hierarchy/버튼/입력값/시작 상태를 확인하여 사용자용 상세 순서와 기대 결과를 작성. 사용자는 Unity 학습 약 6개월로 기본 Editor 사용·코드 수정 가능 수준이며, 불필요한 기초 설명 없이 정확한 메뉴·경로·조작 순서·예상값·실패 시 수집 증거·안전한 복원 방법을 제공한다. Codex는 이를 대신 작성하지 않는다.
- 사용자: 동일 검증 대상 HEAD의 안전한 격리 복사본 또는 변경 보호된 프로젝트에서 직접 Play/Inspector/GUI/해상도/플레이테스트/필요 시 빌드 플레이어와 성능 측정 실행. 변경 전 원본 보존, 검증용 변경만 복원(사용자 파일 전체 초기화 금지). 결과는 항목별 PASS/FAIL/BLOCKED/NOT RUN, 관측값 및 문제 화면/Console 오류 중심으로 총감독에게 전달. 정상 동작의 상세 영상/전수 로그는 기본 불필요. Inspector 저장 지속성 등 실제 편집 증거가 필요한 항목은 대표 화면 또는 구체적 관측값만 수집. 총감독은 직접 관측하지 않은 사용자 보고와 독립 검증을 구분한다.
- 흐름: Codex 구현·필수 자동화→기존 Draft PR에 commit/push 및 최소 보고→총감독 정적 감사·사용자 검증 지시서→사용자 실행 결과 제출→총감독 판정 및 필요한 경우 Codex 국소 수정→변경 영향에 해당하는 재검증→총감독 최종 감사→사용자 명시적 병합 승인. Codex 구현 완료는 수동 검증 완료/병합 준비 완료가 아니다. 필수 수동 검증이 미실시/실패/차단이면 해당 게이트 종결과 병합 추천을 보류. 수정 없이 검증 대상 코드/에셋이 동일하면 이전 증거 재사용.
- V3의 실제 성능/빌드/통합 게이트는 생략하지 않고 필요한 수행 주체를 총감독이 정한다. CLI 자동화 테스트는 사용자 수동 검증으로 대체하지 않는다. 필요하면 사용자에게 자동화 실행 명령을 안내하되 실제 결과 제출 필수. 별도 사용자 승인 없이 룰/밸런스/UX/에셋 변경 금지.
- 실무 완료 보고에 검증 대상 HEAD 및 실제 로컬 작업 복사본 경로, Unity 버전, 씬 경로·QA 진입 조건/설정 필드와 알려진 제한을 간략히 제공(사용자 검증 지시서는 총감독이 실제 PR 확인 후 작성). 사용자에게 기존 사용자 파일을 삭제/초기화/덮어쓰도록 요구하지 않는다.

## P00-09 — 성능 측정 기반 및 관리 (2026-12-10)

총감독 기술 결정 PERF-01~07. V3, Unity 6000.7.0f1 (ea2b73bb28cf), 공유 로컬 clone, 반응형 UI 및 Mono/URP2D 유지. 목적은 현재 최소 기능의 재현 가능한 기준선 확보 및 측정 근거가 있는 개선이며 최종 게임 성능 보장 아님. P00-10 선행 금지.

- PERF-01: AGENTS 및 단일 작업 공간 정책 우선. 기존 clone에서 사용자 변경 보호, Editor 정상 종료 요청, 별도 Worktree/프로젝트 복사본은 사용자 승인 없이는 금지. 실제 검증 대상 HEAD/dirty/Editor/OS/CPU/GPU/RAM/해상도/주사율/품질/VSync/그래픽 API/빌드 종류/Profiler 조건 기록. 개인식별 정보 불필요. 사용자 GUI 검증은 총감독 지시서로 사용자가 수행.
- PERF-02: 기존 GameScreen.Refresh/ProgressTracks.Render 및 GameSession.Active/Check의 합법성 계산/상태 복제, 텍스트/Canvas rebuild/레이캐스트/이벤트 구독/에셋 수명을 관련 범위에서 검토. 매 프레임 규칙 계산 여부와 유휴 갱신 확인. 측정 없는 리팩터링 금지, 기존 LateUpdate 플래그 확인 자체를 문제로 간주하지 않음. 순수 C# 계층 Unity 의존성 추가 금지. 필요한 경우 Presentation/Composition에만 소수의 ProfilerMarker(Refresh/명령 경로 등), 실제 구간 측정, 매 프레임 로그/새 런타임 관리 시스템 금지. 기존 Unity Profiler 기본 기능 우선, 새 패키지 불필요.
- PERF-03: 현행 Game.unity의 Windows x64 Mono Development Build 1회(Profiler 연결 가능, Deep Profiling/Script Debugging 기본 off). 기존 일반 Windows 빌드는 입력 동일 시 재사용, 신규 일반 빌드 반복 금지. Game.unity 명시, 기존 씬 목록/설정 영구 변경 금지, 기존 임시 빌드 방식 재사용 가능. 사용자에게 실제 실행파일 경로/Profiler 연결 조건 제공. Editor Manual Seats는 Editor 전용 유지; Player에서 타국 차례 대기 시 유휴/첫 진입/화면 측정만 수행. 플레이어에서 AI/전 국가 행동/6R/재시작 등 미구현 기능을 가짜 진행시키지 않음. 실제 동적 기능은 Editor QA 수동 좌석 교대로 측정하고 Editor와 Player 성능 구분.
- PERF-04: 사용자 직접 측정 시나리오: Player 첫 진입/안정 유휴/해상도·창 변경, Editor Game 씬 첫 진입/안정 유휴, 행동순서 확정→발전→구매 팝업 열기·닫기 반복→A02 또는 R01 배치/Reset 반복→Confirm 및 국가 교대→필수 기술 선택 팝업(가능한 범위). 동일 해상도·조건(기준 1920×1080, 1280×720 대표), 안정화 이후 유휴 10초 이상, 상호작용 5~10회 대표 관측. Unity Profiler CPU/GPU(지원 시) frame time, GC Alloc/GC 발생, 메모리 사용량과 반복 전후 추세, UI/Canvas rebuild 및 batches/draw calls, 명령 처리 지연/refresh 호출 구간 확인. FPS 및 ms, 측정 프레임 수/대표값과 가능한 p95·최대값 또는 관측 범위 기록(미측정 통계 생성 금지), VSync/Editor·Development overhead 명시. GPU/특정 카운터 미지원은 NOT RUN/BLOCKED, 이유 기록; 가능한 CPU/메모리 측정 대체. 사용자용 상세 조작 체크리스트는 총감독 담당. 60FPS/16.7ms는 참고 목표, 최종 최소 사양/전체 게임 성능 기준 아님.
- PERF-05: 측정 결과 확인 전 Addressables·Sprite Atlas·풀링·Canvas 추가 분할·전역 캐시·대규모 상태 모델 변경 도입 금지. 현재 직접 참조 유지 권고, 실제 정식 에셋 수명/용량/로딩 문제 발생 시 재검토. 병목 발견 시 총감독이 결과를 검토해 같은 PR의 국소 보완을 지시하고 변경 전후 동일 조건 비교. 근거 없는 절감률/성능 PASS 금지. 코드 수정 없는 경우 성능 기준선/관리 지침만 남겨도 단계 범위 충족(실제 측정 필수). AI/6R/정식 아트 포함 성능은 후속 단계 이월.
- PERF-06: 기존 VAL 도구 우선. 런타임/테스트/씬 입력 변경 시 실제 compile 및 관련 테스트, 최종 Regression 1회(59 EditMode+3 PlayMode 이상), 실제 변경 영향에 맞는 Windows 빌드/실행. 코드 미변경 및 기존 실행 입력 동일성 근거 확인 시 이전 PR44의 Regression/일반 빌드 재사용. 신규 Development Build는 실제 1회, 관련 소스 입력 및 전체 빌드 파일 목록/크기/SHA256 매니페스트 생성(실행파일 단독 해시로 전체 빌드 동일 주장 금지), 기존 입력 대조와 실제 종료 코드/빌드 요약 기록. 큰 로그/Profiler 캡처/빌드/비밀 미커밋, TestResults/ProfilerCaptures/Builds 활용. 원본 로컬 보관 및 최소 증거 제출. 실행하지 않은 성능 결과는 USER VALIDATION PENDING. 전체 G06 종결 아님.
- PERF-07: 측정 조건/기준선 및 개선 우선순위는 관련 개발 문서에 기록하고, 필요 최소 코드/테스트/문서만 변경. 기존 게임 룰/데이터/Scene/Prefab/배치/asmdef/패키지/설정 보존 원칙. 기술적 성능 변경도 규칙·공개 정보 경계·Inspector 편집 계약 유지. 의미 있는 단위 commit/push, 기존 Draft PR, 총감독 감사·사용자 실제 측정 결과 검토·별도 사용자 병합 승인. 보호 PR #17/룰북/Python·S20 보존, 신규 Actions 금지.

## 측정 중심의 성능 원칙

4인 턴제 게임에 필요한 정도의 구조를 선택한다. 메모리 절약과 프레임 성능은 구별하고, 처음부터 복잡한 최적화 시스템을 추가하지 않는다.

| 영역 | 기준 |
|---|---|
| UI 갱신 | 상태/이벤트 기반, 변경된 필드만 갱신. 모든 슬롯의 매 프레임 재계산/텍스트 재설정 금지 |
| Canvas | 정적/동적/팝업 등 실제 갱신 빈도 기준 분할 검토. 무조건 개별 Canvas를 만들지 않음 |
| Raycast | 장식 이미지/비상호작용 요소의 Raycast Target 제거, 불필요 GraphicRaycaster 제거 |
| Layout | Anchor/RectTransform 기반, 깊은 Layout Group·ContentSizeFitter 반복 갱신 방지 |
| 에셋 | 적절한 해상도/압축, 불필요 Read/Write·mipmap 등 용도별 검토, 중복 방지, 공용 Sprite Atlas/폰트/머티리얼 활용 |
| 동적 객체 | 빈번하게 생성/폐기되는 요소만 프로파일링 후 재사용/풀링. 고정 23칸은 두 행동판 패널(20+3)에 씬 저장, 메뉴 전환 시 표시 상태만 변경 |
| GC | 매 프레임 LINQ/문자열/할당 등 핫패스 점검. 단발성 턴 계산은 가독성 우선 |
| 상태/기록 | 스냅샷과 이벤트 로그의 크기/수명 관리. 턴 초기화에 필요한 상태 보존, 확정 로그를 매 프레임 복사하지 않음 |
| AI | 실제 필요한 경우 시간 예산/취소/작업 분리. Unity API는 메인 스레드. 독립 계산 결과는 현재 차례/리비전 재검증 후 반영 |
| 에셋 수명 | 씬/팝업 및 구독/비동기 자원 정리. Addressables 등은 규모/측정 필요성에 따라 도입 |

Unity Profiler, Memory Profiler, Frame Debugger로 실제 Windows 빌드 또는 적절한 개발 빌드에서 CPU/GPU 프레임 시간, GC 할당, 메모리(관리/네이티브/텍스처), UI rebuild, 배치/드로우콜, AI 응답을 측정. 씬 첫 진입, 유휴, 액션 확정, 팝업 열기/닫기 반복, 초기화 반복, AI 차례, 6R 종료 및 재시작을 대표 시나리오로 삼는다. 테스트 PC 사양과 해상도 기록. 목표 FPS/메모리/응답 지연은 측정 및 타깃 사양 확정 후 수치화; 근거 없는 목표치나 최적화 완료 선언 금지.

## 기반 단계 게이트 (P00 제안)

| 게이트 | 확인 산출물/완료 증거 |
|---|---|
| G01 | 승인 룰북 SHA, 승인 개발 원칙, 범위/제외, 정확한 Unity 버전, 실행 환경 |
| G02 | 저장소 폴더·Git 설정·패키지·asmdef 의존성, 깨끗한 프로젝트 import/compile |
| G03 | 순수 C# 샘플 상태/명령/데이터 바인딩, EditMode 테스트, 데이터 오류 검출 |
| G04 | 실제 저장된 씬/프리팹, Inspector 참조, UI 수동 수정 후 저장·재실행 시험 |
| G05 | 임시 상태 초기화/확정 및 공개 상태 경계의 최소 수직 슬라이스; UI/AI 입력 동일 규칙 경로 |
| G06 | 실제 플레이 진입/화면 캡처/로그, 초기 프로파일 측정, 변경 추적 및 독립 감사 |

P00은 완성 게임을 구현하는 단계가 아니라 구조가 올바른지 작은 수직 슬라이스로 검증하는 단계다. G03~05의 샘플은 확정 룰북에 있는 실제 간단 행동을 사용하고 임시 규칙을 정본으로 승격하지 않는다.

## 후속 구현 및 검증

P01 규칙 엔진 및 데이터 → P02 AI 정책 → P03 인게임 UX 상세 설계/프리팹 (UI 설계는 P00부터 병행) → P04 통합 → P05 Windows 빌드 및 독립 감사 → P06 인간 플레이테스트. 구체적인 단계 번호/범위는 다음 개발 총감독 인수인계에서 확정한다.

EditMode: 비용/보상/합법성/연쇄/특수 조건/안건/정산/순위/초기화·중복 지급. PlayMode: 버튼/선택/모달/바인딩/화면 갱신/실제 턴 전환/재시작, 일반·특수 행동 메뉴 전환 시 게임 상태 불변 및 미표시 패널 입력 차단/특수 조건 유지. 독립 실행: 실제 입력, 전체 6R 및 군사 승리, AI 자동 진행, 화면 해상도, 프로파일, 로그. 실제 실행 결과/커밋/환경/룰셋 버전/시드/기대·관측값 기록. 기존 Python 과거 규칙 테스트를 신규 C# 합격 근거로 대신하지 않는다.

각 작업은 별도 브랜치/제한된 변경, 위 V0~V3 정책에 따른 필수 실행 검증 및 UI 변경 증거, 독립 검토, 사용자 승인 후 main 병합. Actions는 사용량을 고려하여 로컬 검사 우선, 필요한 경우만 실행. 보호 PR #17 및 이전 원본 유지. PR #34는 병합 완료. 개발 원칙의 main 반영과 P00 작업 지시·환경 검증 후에만 신규 구현 착수. P00 기반 감사 이전 전체 게임 구현 착수 금지.

참고: [Unity UI 최적화](https://unity.com/how-to/unity-ui-optimization-tips), [Anchor 설정](https://learn.unity.com/tutorial/manage-screen-size-and-anchors), [Test Framework](https://docs.unity3d.com/kr/current/Manual/com.unity.test-framework.html), [Asset GUID](https://docs.unity3d.com/kr/current/Manual/assets-direct-reference.html), [Assembly Definitions](https://docs.unity3d.com/es/current/Manual/ScriptCompilationAssemblyDefinitionFiles.html).
