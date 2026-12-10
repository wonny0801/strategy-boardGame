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
| SET-06 | Force Text, Visible Meta Files, GUID/.meta 보존, Inspector 직접 참조, Sprite (2D and UI), Prefab 재사용, ScriptableObject 정의/런타임 상태 분리. Addressables는 핵심 기능 통합 실측과 정식 에셋 적용 결과에 따라 재검토. Git LFS 필요 시 별도 승인. |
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
- 성능 합격 수치 및 타깃 사양은 기능 구현 완료 후 통합 실측을 근거로 확정. P00-09는 구조 설계에 한정한다. 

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
- VAL-02: Quick(지정 EditMode 또는 PlayMode, 필터 선택 가능), Regression(EditMode 전체 후 PlayMode 전체 순차) 두 모드면 충분. Unity CLI batchmode 및 기존 검증된 Test Framework 명령 재사용. 테스트 완료 전 종료 유발 옵션 금지. 각 실행 고유 출력 디렉터리(기본 프로젝트의 gitignored TestResults/ 하위), XML·Editor 로그 분리, 이전 XML 재사용 금지. stdout은 간결한 결과 중심. 실제 process exit code를 보존하고 정해진 정상 완료를 확인; 타임아웃 등 실패 시 자기가 시작한 프로세스만 안전 종료 가능, 기존 프로세스 영향 금지. Windows 기능 빌드 자동화는 기능 검증 필요에 따라 검토하고, 성능 프로파일 수집은 핵심 기능 구현 후 통합 검증으로 이월.
- VAL-03: 실제 NUnit XML 집계(실행/통과/실패/스킵/기타), 종료 코드 및 로그 경로. 성공은 exit0 + 새 유효 XML + 1개 이상 실제 실행 + 실패/스킵/기타 미통과 0 + 성공 결과 및 카운트 일관성. 0개·누락·손상·비정상 종료·실패·스킵·미완료 결과를 PASS 금지. XML 파싱의 외부 엔티티/네트워크 조회 금지. 실패 시 실패 테스트명·짧은 메시지/관련 로그 일부만 표시, 전체 로그 자동 재출력 금지. 실패 원인 불명 시 원본 경로와 BLOCKED/FAIL 상태 제공. 전체 스크립트는 모든 요청 검증이 통과했을 때만 exit0.
- VAL-04: 최소 구조화 결과 summary.json 또는 동등한 간단한 파일, 실행 일시, 프로젝트/Editor 버전, Git HEAD(가능한 경우)와 dirty 여부, 실행 명령/플랫폼/필터, 실제 결과 수/종료 코드, XML/로그 경로, 오류 요약. Git HEAD만으로 dirty 상태의 실제 입력 동일성 주장 금지. 생성물은 기존 TestResults ignore 활용, 외부 출력 경로 사용 시 미커밋 안내. 실패 원본 로그는 로컬 보존. 실제 명령 재현 방법과 진단 방법 README에 한 번 정리. 런타임 상태/숨은 덱/미확정 명령 등 외부 로그 노출, 공개 디버그 상태 변경 API, 새로운 런타임 로깅 프레임워크 금지. 디버깅은 현재 단계에서 테스트 실패 요약과 기존 Unity 로그/스택 추적 활용으로 제한.
- VAL-05: 집계/실패 판정은 작은 격리 fixture로 정상, 0개, 실패/스킵, 누락/손상 XML, 비정상 exit 등을 대표 검사. 실제 작성한 도구로 Quick 1회(예: ProgressTracksTests) 및 Regression 1회(기존 EditMode 59 + PlayMode 2 예상, 실제 수 확인) 실행. 중복 전체 회귀/빌드/GUI/화면 캡처/전수 해시/ZIP 금지. 기존 테스트 삭제/약화 금지. 핵심 결과와 실행 명령/최종 SHA/실패 원인만 짧게 보고. 실제 실패 판정 테스트는 가짜 결과를 실제 Unity 통과 증거로 사용하지 않음. 사용량/PC 종료로 중단 시 구현 단위별 commit/push, WIP 및 미완료 검증 기록.
- VAL-06: 변경 범위는 위 Tools/Validation 및 필요 최소 ignore/개발 문서/CURRENT. 게임 코드/Scene/Prefab/SO/asmdef/ProjectSettings/Packages/룰북/Python·S20 보존. 이번 작업에는 수동 GUI 검증 자체가 필요하지 않으므로 사용자 검증 대기 없음. Codex의 실제 자동 실행 결과 및 총감독 정적 감사로 수용 판단, 전체 G06 종결 아님. P00-09 선행 및 main 병합 금지.

## P00-08U — Unity 6.7 LTS 전환 (2026-12-10)

사용자 Unity 6.7 LTS 업그레이드 결정. 공식 2026-12-09 출시 6000.7.0f1을 전환 대상으로 지정. 기존 6000.3.30f1 기준의 종결 기록과 현재 main은 보존하고 별도 PR에서 전환한다. 독립 감사/사용자 직접 검증/사용자 명시적 병합 승인 후 새 버전을 정식 기준으로 확정. P00-09 선행 금지. V3 환경 변경의 필수 호환성 검증을 수행한다. 성능 측정은 개정 PERF-06에 따라 핵심 기능 구현 후 통합 검증으로 이월한다. Sol Medium/Standard 기본.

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
- P00-06/07/08 V2(07 실제 UI 검증 필수), P00-09 V0 기본(코드 변경 시 V1/V2 위험별), P00-10 V2 Editor 통합(사용자 승인 빌드 이월), P00-11 증거 재사용 중심(신규 빌드 요구 없음). 각 작업 위험도에 따라 조정. P00-06은 C/B/W·명령 원자성·연구 연쇄/선택·공개 정보 등 STA 핵심 검증 유지, 최종 일반 Windows 빌드/플레이어·전체 해시·상세 ZIP은 기본 NOT RUN. 기존 승인 빌드는 현재 코드 실행 증거가 아님. 이후 통합 게이트에서 누락 실행 보완.
- 모델 운영: 정형 작업 낮은/중간 추론, 일반 구현 중간, 복잡한 상태/설계/실패 원인에만 높은 추론. 실무 지시의 변경 범위·현재 체크포인트 중심 읽기, 관련 없는 전체 룰북/역사/정상 로그 반복 열람 금지. 단 변경 규칙의 정본 확인 필수. 실제 기획 충돌 및 사용자 승인 사항은 기존 절차 유지.

## 사용자 직접 실행 검증 — 역할 분리 추가 확정 (2026-12-09)

전략 보드게임 Unity 구현 전 단계에 적용하며 P00-07부터 시행한다. 기존 V0~V3 검증의 위험도와 합격 기준은 유지하고, 실제 GUI 검증의 수행 주체 및 제출 흐름을 변경한다. 이전 문서·프롬프트가 Codex에게 수동 Editor/Player 조작·Inspector 시험·화면 캡처를 요구하면 이 정책이 우선한다.

- Codex: 승인 범위 구현, 실제 컴파일, 필수 위험 자동화 테스트(관련 EditMode/PlayMode 및 등급별 최종 회귀), 실패 원인 수정, 필요한 경우 등급별 CLI 빌드. 수동 Unity GUI 조작/Inspector 변경·저장 시험/해상도 확인/실제 플레이/화면 캡처/사용자용 상세 검증 지시서 작성은 기본 금지(총감독이 특별한 이유로 지정할 때만). 자동화된 PlayMode 테스트는 필요한 위험 검증으로 유지하고 수동 GUI 검증을 자동화하기 위한 대규모 도구 제작은 하지 않는다. 실행 미실시 항목은 NOT RUN 또는 USER VALIDATION PENDING으로 기록.
- 총감독(ChatGPT): 구현 완료 PR의 실제 소스·씬·프리팹·정의·참조를 정적 감사. 위험 기반으로 사용자가 직접 실행할 항목을 선정하고, 해당 최종 HEAD의 실제 경로/Hierarchy/버튼/입력값/시작 상태를 확인하여 사용자용 상세 순서와 기대 결과를 작성. 사용자는 Unity 학습 약 6개월로 기본 Editor 사용·코드 수정 가능 수준이며, 불필요한 기초 설명 없이 정확한 메뉴·경로·조작 순서·예상값·실패 시 수집 증거·안전한 복원 방법을 제공한다. Codex는 이를 대신 작성하지 않는다.
- 사용자: 동일 검증 대상 HEAD의 안전한 격리 복사본 또는 변경 보호된 프로젝트에서 직접 Play/Inspector/GUI/해상도/플레이테스트/필요 시 빌드 플레이어와 성능 측정 실행. 변경 전 원본 보존, 검증용 변경만 복원(사용자 파일 전체 초기화 금지). 결과는 항목별 PASS/FAIL/BLOCKED/NOT RUN, 관측값 및 문제 화면/Console 오류 중심으로 총감독에게 전달. 정상 동작의 상세 영상/전수 로그는 기본 불필요. Inspector 저장 지속성 등 실제 편집 증거가 필요한 항목은 대표 화면 또는 구체적 관측값만 수집. 총감독은 직접 관측하지 않은 사용자 보고와 독립 검증을 구분한다.
- 흐름: Codex 구현·필수 자동화→기존 Draft PR에 commit/push 및 최소 보고→총감독 정적 감사·사용자 검증 지시서→사용자 실행 결과 제출→총감독 판정 및 필요한 경우 Codex 국소 수정→변경 영향에 해당하는 재검증→총감독 최종 감사→사용자 명시적 병합 승인. Codex 구현 완료는 수동 검증 완료/병합 준비 완료가 아니다. 필수 수동 검증이 미실시/실패/차단이면 해당 게이트 종결과 병합 추천을 보류. 수정 없이 검증 대상 코드/에셋이 동일하면 이전 증거 재사용.
- V3의 해당 단계 필수 빌드/통합 및 승인된 성능 게이트는 생략하지 않고 필요한 수행 주체를 총감독이 정한다. CLI 자동화 테스트는 사용자 수동 검증으로 대체하지 않는다. 필요하면 사용자에게 자동화 실행 명령을 안내하되 실제 결과 제출 필수. 별도 사용자 승인 없이 룰/밸런스/UX/에셋 변경 금지.
- 실무 완료 보고에 검증 대상 HEAD 및 실제 로컬 작업 복사본 경로, Unity 버전, 씬 경로·QA 진입 조건/설정 필드와 알려진 제한을 간략히 제공(사용자 검증 지시서는 총감독이 실제 PR 확인 후 작성). 사용자에게 기존 사용자 파일을 삭제/초기화/덮어쓰도록 요구하지 않는다.

## P00-09 — 성능 고려 구조 설계 (2026-12-10, 사용자 범위 축소 승인)

기존 PERF-01~07의 V3 성능 측정 준비 요구를 아래 개정 기준으로 대체한다. 현재는 프레임워크 구축 단계로, 성능을 고려한 구조와 개발 규약을 확정한다. 실제 성능 측정/최적화/최소 사양 확정은 핵심 기능 구현 완료 후 통합 검증으로 이월하고 정식 에셋 적용/출시 준비에서 필요한 재검증을 수행한다. 현재 성능 측정은 NOT RUN — DEFERRED BY USER. 규칙/기능의 필수 정확성 검증은 기존 정책을 유지한다.

- PERF-01: Unity 6000.7.0f1, 공유 clone, 기존 브랜치/PR 및 사용자 변경 보호. 별도 Worktree/프로젝트 복사본 금지(사용자 승인 예외). 문서만 수정하면 V0, 실제 코드 변경은 위험에 따라 V1/V2. 기본은 정적 점검과 설계 문서화.
- PERF-02: GameScreen.Refresh/ProgressTracks.Render, GameSession.Active/Check의 상태 복제와 합법성 검사, 매 프레임 연산, UI 갱신, Raycast, 구독 해제, 상태/에셋 수명과 참조 보유를 코드 기반으로 검토한다. 확인한 파일/구간, 현재 구조, 잠재 위험 및 후속 측정 후보를 짧게 기록. 측정 없이 병목/누수 발생 단정 금지. 단순 LateUpdate 플래그 검사 유지 가능.
- PERF-03: 이벤트 기반 갱신, 변경된 정보 중심 UI 업데이트, 순수 C# 계층의 Unity 독립성, 명령/턴 단위 상태 계산, 명시적 구독과 자원 수명, Inspector 기반 UI 배치, 에셋의 합리적 임포트/직접 참조를 유지한다. 기존 설계가 적절하면 코드 수정 불필요. 명백한 구조 결함 발견 시 총감독에게 보고하며 규칙/정보 경계/UX 변경 금지.
- PERF-04: 현재 단계에서 ProfilerMarker, 측정 전용 런타임 코드, Development Build, 상세 Profiler/Memory Profiler/Frame Debugger 실행, 사용자 성능 측정, 해상도별 성능 비교, 전체 빌드 해시 수집을 요구하지 않는다. 기존 코드/입력이 그대로면 Unity 실행/회귀 테스트/빌드 재실행 없음. 명백한 결함 수정이 별도 승인되면 해당 변경의 필수 compile/관련 테스트 및 위험 등급에 맞는 검증만 실행.
- PERF-05: Addressables, 풀링, 전역 캐시, Sprite Atlas, Canvas 추가 분할, 새 패키지, 대규모 재설계는 필요성이 확인될 때까지 도입하지 않는다. 현재 직접 참조 유지. 추후 실제 성능 병목과 자원 규모를 근거로 결정.
- PERF-06: 핵심 기능/AI/전체 라운드/정식 UI와 에셋의 구현 상태에 맞춰 후속 통합 성능 검증 계획을 기록한다. 대표 항목은 실제 Windows Player CPU/GPU 프레임 시간, GC/메모리, UI rebuild/드로우콜, AI 응답, 상태 복제 비용, 팝업 반복 및 전체 게임 종료/재시작. 실제 환경/해상도/빌드 조건을 기록하고 측정 후 목표 수치·최소 사양을 확정한다. 60FPS는 참고 목표. 구현 중 명백한 성능 문제가 발생하면 전체 기능 완료 전에도 해당 문제를 선별 검증할 수 있다. P00-10/11의 기능 통합 검증 자체는 유지하되 이월된 상세 성능 측정을 완료 조건으로 재도입하지 않는다.
- PERF-07: 현행 개발 문서에 구조 점검 결과와 향후 성능 관리 원칙, 이월 항목을 남긴다. 기존 런타임/Scene/Prefab/SO/asmdef/패키지/설정/룰북/Python·S20/보호 PR #17 보존. 문서만 변경해도 범위 충족. 기존 PR #45에 commit/push, 정적 감사·별도 사용자 병합 승인. 신규 Actions 및 P00-10 선행 금지. 실제 성능 합격이나 G06 전체 종결 선언 금지.

### P00-09 정적 구조 점검

검토 입력은 `2a092b39f76cd532f71d2a250b095c60c33bf8c2`다. 현 구조를 유지하며 다음 비용과 수명 경계를 핵심 기능 통합 후 검증한다.

| 영역 | 확인한 구조 | 후속 확인 후보 |
|---|---|---|
| UI 갱신과 프레임 | `GameScreen.Bind`가 좌석 포트의 공개·비공개 이벤트를 구독한다. 이벤트는 `refreshPending`만 설정하고, 명령 처리 후 또는 `LateUpdate`에서 갱신한다. 게임 스크립트의 유휴 프레임 처리는 이 플래그 검사에 한정된다. [GameScreen](../../08_UnityProject/Assets/_Game/Scripts/Presentation/GameScreen.cs) | 갱신마다 HUD·거래소·프로필·전체 슬롯을 다시 구성한다. `ProgressTracks.Render`도 각 칸에서 좌석을 다시 필터링해 문자열을 만든다. 변경 빈도가 높은 흐름에서 문자열 할당과 TMP/Canvas rebuild를 대조한다. [ProgressTracks](../../08_UnityProject/Assets/_Game/Scripts/Presentation/ProgressTracks.cs) |
| 상태 복제와 합법성 | `GameState.Copy`는 플레이어와 가변 배열·컬렉션을 분리한다. `GameSession.Process`의 Check/Submit은 같은 검증·명령 경로를 호출하며, Check 결과는 확정 상태로 발행하지 않는다. Reset은 기준 상태 복제, Confirm은 공개 스냅샷 발행을 사용한다. [GameState](../../08_UnityProject/Assets/_Game/Scripts/Domain/GameState.cs) · [GameSession](../../08_UnityProject/Assets/_Game/Scripts/Application/GameSession.cs) | `ActiveTurnView`의 행동 및 순서 후보마다 상태를 복제해 실행 가능성을 확인한다. 해당 단계에서 불가능한 후보도 복제 후 예외로 판정할 수 있다. 순서 팝업이 보일 때는 한 번의 UI 갱신에서 Confirm 합법성 조회가 두 번 발생한다. 단계별 후보 수, 복제 횟수·할당, 중복 조회를 측정한다. [MatchViews](../../08_UnityProject/Assets/_Game/Scripts/Application/MatchViews.cs) · [GameScreen](../../08_UnityProject/Assets/_Game/Scripts/Presentation/GameScreen.cs) |
| 객체·이벤트 수명 | `GameScreen`은 포트를 바꾸거나 파괴될 때 구독을 해제하고, `GameScreenBootstrap`도 파괴될 때 공개 이벤트 구독을 해제한다. 버튼 리스너는 씬 초기화 때 씬 소유 버튼에 연결한다. [GameScreen](../../08_UnityProject/Assets/_Game/Scripts/Presentation/GameScreen.cs) · [GameScreenBootstrap](../../08_UnityProject/Assets/_Game/Scripts/Composition/GameScreenBootstrap.cs) | 세션은 수락 ID와 확정 명령 이력을 보유한다. 장시간 세션과 경기 재시작에서 증가량 및 세션 해제를 확인한다. 화면 재초기화나 장수 객체를 도입하면 리스너 중복 등록과 해제 경로를 함께 검증한다. [GameSession](../../08_UnityProject/Assets/_Game/Scripts/Application/GameSession.cs) |
| Canvas·Raycast | MainCanvas와 상위 정렬의 PopupCanvas에 GraphicRaycaster가 하나씩 있고, 입력 모듈은 하나다. 모달 차단 배경과 MainInput CanvasGroup이 모달 뒤 입력을 잠근다. 행동판·팝업의 Hierarchy와 Anchor는 씬에 저장한다. [Game 씬](../../08_UnityProject/Assets/_Game/Scenes/Game.unity) · [GameScreen](../../08_UnityProject/Assets/_Game/Scripts/Presentation/GameScreen.cs) | 유휴와 갱신, 행동판 전환, 모달 반복을 나눠 raycast 대상 수와 UI rebuild를 확인한다. 장식은 실제 입력 검증으로 확인해 Raycast Target을 정하고 모달 차단 경계는 유지한다. |
| 에셋·리소스 | 씬의 Bootstrap은 Inspector의 룰셋을 직접 참조한다. `RulesetDefinition.CreateRuleSet`은 ScriptableObject 정의에서 순수 C# 룰셋을 생성한다. 고정 UI는 씬·프리팹 참조를 사용한다. [GameScreenBootstrap](../../08_UnityProject/Assets/_Game/Scripts/Composition/GameScreenBootstrap.cs) · [RulesetDefinition](../../08_UnityProject/Assets/_Game/Scripts/Infrastructure/RulesetDefinition.cs) | 정식 아트·폰트 도입 후 텍스처·폰트 아틀라스 크기, 중복 참조, 씬 재진입 후 리소스 수명을 확인한다. |
| AI 확장 | Domain·Application·AI asmdef는 Unity 엔진 참조를 차단한다. 현 AI는 어셈블리 표식 단계이고, 명령 처리에는 세션 생성 스레드 검사와 차례·토큰 검증이 있다. [Domain](../../08_UnityProject/Assets/_Game/Scripts/Domain/StrategyBoardGame.Domain.asmdef) · [Application](../../08_UnityProject/Assets/_Game/Scripts/Application/StrategyBoardGame.Application.asmdef) · [AI](../../08_UnityProject/Assets/_Game/Scripts/AI/AssemblyMarker.cs) · [GameSession](../../08_UnityProject/Assets/_Game/Scripts/Application/GameSession.cs) | AI 후보 평가가 늘면 탐색 시간과 상태 복제 비용을 확인한다. 비동기 계산이 필요해지면 소유 스레드에서 허용된 불변 입력을 만들고, 취소·시간 예산을 적용한다. 결과는 같은 명령 경로로 제출하고 현재 경기·행위자·차례·토큰을 재검증한다. |

## 측정 중심의 성능 원칙

4인 턴제 게임에 필요한 정도의 구조를 선택한다. 메모리 절약과 프레임 성능은 구별하고, 처음부터 복잡한 최적화 시스템을 추가하지 않는다.

| 영역 | 기준 |
|---|---|
| UI 갱신 | 상태/이벤트 기반, 변경된 필드만 갱신. 모든 슬롯의 매 프레임 재계산/텍스트 재설정 금지 |
| Canvas | 정적/동적/팝업 등 실제 갱신 빈도 기준 분할 검토. 무조건 개별 Canvas를 만들지 않음 |
| Raycast | 장식 이미지/비상호작용 요소의 Raycast Target 제거, 불필요 GraphicRaycaster 제거 |
| Layout | Anchor/RectTransform 기반, 깊은 Layout Group·ContentSizeFitter 반복 갱신 방지 |
| 에셋 | 적절한 해상도/압축, 불필요 Read/Write·mipmap 등 용도별 검토, 중복 방지, 공용 폰트·머티리얼과 직접 참조 유지. Sprite Atlas 도입은 실측 근거가 생기면 검토 |
| 동적 객체 | 빈번하게 생성/폐기되는 요소만 프로파일링 후 재사용/풀링. 고정 23칸은 두 행동판 패널(20+3)에 씬 저장, 메뉴 전환 시 표시 상태만 변경 |
| GC | 매 프레임 LINQ/문자열/할당 등 핫패스 점검. 단발성 턴 계산은 가독성 우선 |
| 상태/기록 | 스냅샷과 이벤트 로그의 크기/수명 관리. 턴 초기화에 필요한 상태 보존, 확정 로그를 매 프레임 복사하지 않음 |
| AI | 실제 필요한 경우 시간 예산/취소/작업 분리. Unity API는 메인 스레드. 독립 계산 결과는 현재 차례/리비전 재검증 후 반영 |
| 에셋 수명 | 씬·세션별 구독과 비동기 작업의 소유자와 해제 시점 명시. 직접 참조를 기본으로 사용하며 Addressables·전역 캐시·신규 패키지는 실측과 규모를 근거로 검토 |

P00-09에서는 아래 실측을 수행하지 않으며 핵심 기능 구현 완료 이후 통합 검증에 적용한다. Unity Profiler, Memory Profiler, Frame Debugger로 실제 Windows 빌드 또는 적절한 개발 빌드에서 CPU/GPU 프레임 시간, GC 할당, 메모리(관리/네이티브/텍스처), UI rebuild, 배치/드로우콜, AI 응답을 측정. 씬 첫 진입, 유휴, 액션 확정, 팝업 열기/닫기 반복, 초기화 반복, AI 차례, 6R 종료 및 재시작을 대표 시나리오로 삼는다. 테스트 PC 사양, Unity·플레이어 빌드 설정, 해상도, 품질·프레임 제한 조건과 재현 시나리오를 기록한다. 목표 FPS/메모리/응답 지연은 측정 및 타깃 사양 확정 후 수치화; 근거 없는 목표치나 최적화 완료 선언 금지.

## P00-10 — 최소 수직 슬라이스 통합 (2026-12-10)

총감독 기술 결정 SLICE-01~07 (사용자 범위 축소 2026-12-10). V2 Editor 기능 통합 검증, Windows 빌드/Player 신규 검증 및 상세 성능 측정은 실제 핵심 기능 구현 후 적절한 통합 단계로 이월한다. P00-11에서도 이월한 빌드를 강제하지 않는다. 기존 승인 구현 및 실행 증거 재사용, 신규 시스템 선행 구현 금지. P00-11 전 전체 게임 구현 금지.

- SLICE-01: Unity 6000.7.0f1 (ea2b73bb28cf), 기존 공유 clone/브랜치/PR, 사용자 변경 보호, 별도 Worktree 금지(승인 예외), 정상 Editor 종료 요청. 승인 룰북 v0.3, STR/ARC/DAT/STA/UI 및 R2 반응형 계약 유지. 현재 지원 범위는 1R 행동순서→준비→일반 발전(20+A04)→안건 진입 경계. 미지원 S01/S02/안건 처리/산업/정산/다음 R/승리/정식 AI/국가 선택/멀티/저장/정식 아트는 후속, 임시 규칙 및 가짜 진행 금지.
- SLICE-02: 기존 데이터→GameSession→ActorPort→GameScreen/ProgressTracks/Bootstrap→실제 UI 연결을 확인. 48 SO/정본 해시 및 기존 규칙 경로 유지. 기존 P00-06/07/R2 테스트 및 사용자 증거 중 동일 입력/경로 재사용. 새 통합 테스트는 누락된 경계만 대표 사례로 추가한다. 입력·합법성·비용·Reset/Confirm·공개/본인 임시 상태·필수 기술 선택·마지막 발전 차례 및 안건 경계 확인. 기존 테스트 삭제/약화 금지.
- SLICE-03: UI/AI 동등성은 기존 ResearchBoundaryTests의 BoundControllersUseSameRulesAndSubscriberFailureCannotRepeatACommit 및 같은 ActorPort/Check/Submit 계약을 활용한다. 필요할 때만 테스트 어셈블리의 결정론적 입력 어댑터로 추가 검증(같은 actor/seed/명령 입력, 결과 비교, 비공개/타인/오래된 명령 거절). 실제 AI 전략/AI 런타임 드라이버/자동 국가 진행/새 엔진 API 선행 금지. P02에서 정식 AI 구현.
- SLICE-04: 실제 저장 Game.unity의 씬 종료 후 재진입에서 새 세션/초기 자원/행동순서/미확정 상태/구독/버튼 동작이 초기화되는지 대표 PlayMode 사례를 추가하거나 기존 증거로 충족 여부 확인. 새 재시작 버튼/메뉴/서비스 금지. 실제 화면 조작은 사용자 담당. 기본 빌드 씬을 Game.unity로 설정(기존 SampleScene 파일/GUID 보존, 비활성 또는 빌드 제외)하는 설정 정리만 유지한다. 빌드 검증용 localSeat C 변경은 취소하고 기존 localSeat0/seed19 및 Editor Manual Seats를 유지한다. Player 첫 입력 대기는 현재 미구현 국가 선택/AI에 따른 알려진 제한이며 실제 Player 입력 검증과 함께 후속 이월한다. UI 배치 변경 금지.
- SLICE-05: VAL 도구 Regression 1회(기존 EditMode59+PlayMode3 유지, 필요한 새 사례만), 실제 Unity compile 및 Game 씬 Editor PlayMode 통합 검증. 새 Windows 일반/Development 빌드, Player 실행, 전체 빌드 해시/ZIP, 성능 측정 모두 NOT RUN — DEFERRED BY USER. PR44의 승인 빌드/Runtime6 및 Editor-Test0 증거는 당시 입력에 대한 기존 증거로 참조하되 새 입력의 Player 검증으로 간주하지 않는다. 이전 UI/Inspector/7해상도 증거는 배치 불변이면 재사용. 검증 대상 HEAD/dirty 및 변경 범위 기록. Codex 수동 GUI 금지, 총감독이 필요한 대표 Editor 검증만 안내.
- SLICE-06: 정적 검토 및 실행 중 기존 명백한 결함이 발견되면 좁은 수정 범위와 원인을 보고하고 필요한 관련 테스트만 수행. 기획 충돌은 총감독/사용자 판단. 현재 구현 범위의 G03/G04/G05 기능 경계와 G06 Editor 진입 및 이전 승인 Player 증거를 구분하여 정리하되 전체 게임 기능/AI/성능 합격 선언 금지. 미실시 사유 명시, 신규 빌드/Player 및 상세 성능 NOT RUN — DEFERRED BY USER.
- SLICE-07: 허용 변경은 필요한 테스트, EditorBuildSettings와 문서/메타, 발견된 필수 결함의 최소 수정. 기존 Game scene localSeat/seed 및 Composition 유지. 룰북/데이터/패키지/asmdef/기존 UI 배치/과거 Python·S20/보호 PR17 보존. 기존 Draft PR에 논리적 commit/push, 변경/실행 요약/사용자 검증 경로 제공. Actions 금지, 독립 감사·사용자 직접 검증·별도 병합 승인 전 main 병합 금지, P00-11 선행 금지.

### P00-10 통합 확인 결과

- 기본 활성 빌드 씬은 `Game.unity`다. SampleScene은 빌드 목록에서 비활성으로 유지하며 원본과 GUID를 보존한다. Game 씬의 Local Seat 0, Seed 19, Editor Manual Seats 활성 및 기존 UI 배치·Inspector 참조를 유지했다.
- 기존 RuleDataTests와 `GameScreenFlowTests.SavedSceneRunsOrderPurchasePlacementAndTechnologyReset`으로 ScriptableObject → RuleSet → Bootstrap → GameSession/ActorPort → UI 경로를 확인했다. TransactionTests는 행동 합법성, 임시 상태, Reset/Confirm, 공개 상태 경계 및 마지막 발전 확정 후 안건 경계를 검증한다. ResearchBoundaryTests는 기술 선택, 본인 미확정 정보와 인간·AI 역할의 공통 명령 계약을 검증한다.
- `GameScreenFlowTests.ReenteringBuiltInGameSceneStartsFreshSession`에서 빌드 인덱스 0의 Game 씬을 로드하고 행동순서를 확정한 뒤 미확정 구매를 남겼다. 씬 언로드와 이전 화면 파괴를 확인했다. 재진입 후 초기 자원·행동순서와 모달 상태가 복원되고 순서 선택·Reset·Confirm이 동작했다.
- V2 Unity `6000.7.0f1 (ea2b73bb28cf)` 임포트·컴파일과 `Invoke-UnityTests.ps1 -Mode Regression` 1회 통과. EditMode 59/59, PlayMode 4/4, 실패·스킵·미완료 0. 실행 시작 HEAD는 `5d1a7af3ad527d37157f56ae10d8ce0f4641e0b5`이며 작업 트리에 빌드 씬 설정, 새 PlayMode 테스트 및 기존 사용자 변경이 있었다.
- 지원 범위는 1라운드 행동순서·준비·일반 발전에서 안건 진입 경계까지다. S01/S02, 안건 처리, 산업·정산, 다음 라운드·승리, 정식 AI·국가 선택·멀티·저장·정식 아트는 후속 범위다. Windows 빌드·Player 실행 및 성능 검증은 **NOT RUN — DEFERRED BY USER**. 사용자 대표 Editor 직접 검증과 총감독 독립 감사 대기.

## 기반 단계 게이트 (P00 제안)

| 게이트 | 확인 산출물/완료 증거 |
|---|---|
| G01 | 승인 룰북 SHA, 승인 개발 원칙, 범위/제외, 정확한 Unity 버전, 실행 환경 |
| G02 | 저장소 폴더·Git 설정·패키지·asmdef 의존성, 깨끗한 프로젝트 import/compile |
| G03 | 순수 C# 샘플 상태/명령/데이터 바인딩, EditMode 테스트, 데이터 오류 검출 |
| G04 | 실제 저장된 씬/프리팹, Inspector 참조, UI 수동 수정 후 저장·재실행 시험 |
| G05 | 임시 상태 초기화/확정 및 공개 상태 경계의 최소 수직 슬라이스; UI/AI 입력 동일 규칙 경로 |
| G06 | 실제 Editor 플레이 진입/필요 최소 화면·로그, 변경 추적 및 독립 감사. 기존 승인 Player 증거 참조, 신규 빌드/Player 및 상세 성능 측정은 사용자 승인에 따라 후속 이월 |

P00은 완성 게임을 구현하는 단계가 아니라 구조가 올바른지 작은 수직 슬라이스로 검증하는 단계다. G03~05의 샘플은 확정 룰북에 있는 실제 간단 행동을 사용하고 임시 규칙을 정본으로 승격하지 않는다.

## P00-11 — 최종 감사 및 인계 (2026-12-10)

[기반 감사 및 후속 구현 로드맵](../../00_PROJECT_CONTROL/UNITY_FOUNDATION_AUDIT_CURRENT.md)에 G01~06의 P00 범위 판정과 실제 구현/미구현/이월 원장, P01~P06 기술적 작업 순서를 정리했다. V0 문서 전용, P00-10까지 승인 증거 재사용. 이번 신규 Unity 실행/회귀/빌드/성능/사용자 GUI 검증은 NOT RUN. P00-11 사용자 병합 승인 전 P01 착수 금지. 승인 후 기반 11/11 종결(완성 게임 합격 아님).

## 후속 구현 및 검증

P01 규칙 엔진 및 데이터 → P02 AI 정책 → P03 인게임 UX 상세 설계/프리팹 (필요한 기능 UI는 병행) → P04 통합 → P05 Windows 빌드 및 독립 감사 → P06 인간 플레이테스트. 기술 순서는 기반 감사 문서 §5를 따른다. 각 단계의 세부 설계는 실제 정본 대조 후 확정하고 룰/UX 변경은 사용자 승인.

EditMode: 비용/보상/합법성/연쇄/특수 조건/안건/정산/순위/초기화·중복 지급. PlayMode: 버튼/선택/모달/바인딩/화면 갱신/실제 턴 전환/재시작, 일반·특수 행동 메뉴 전환 시 게임 상태 불변 및 미표시 패널 입력 차단/특수 조건 유지. 독립 실행: 실제 입력, 전체 6R 및 군사 승리, AI 자동 진행, 화면 해상도, 프로파일, 로그. 실제 실행 결과/커밋/환경/룰셋 버전/시드/기대·관측값 기록. 기존 Python 과거 규칙 테스트를 신규 C# 합격 근거로 대신하지 않는다.

각 작업은 별도 브랜치/제한된 변경, 위 V0~V3 정책에 따른 필수 실행 검증 및 UI 변경 증거, 독립 검토, 사용자 승인 후 main 병합. Actions는 사용량을 고려하여 로컬 검사 우선, 필요한 경우만 실행. 보호 PR #17 및 이전 원본 유지. PR #34는 병합 완료. 개발 원칙의 main 반영과 P00 작업 지시·환경 검증 후에만 신규 구현 착수. P00 기반 감사 이전 전체 게임 구현 착수 금지.

참고: [Unity UI 최적화](https://unity.com/how-to/unity-ui-optimization-tips), [Anchor 설정](https://learn.unity.com/tutorial/manage-screen-size-and-anchors), [Test Framework](https://docs.unity3d.com/kr/current/Manual/com.unity.test-framework.html), [Asset GUID](https://docs.unity3d.com/kr/current/Manual/assets-direct-reference.html), [Assembly Definitions](https://docs.unity3d.com/es/current/Manual/ScriptCompilationAssemblyDefinitionFiles.html).
