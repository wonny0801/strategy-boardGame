# 03 — 초기 세팅, 최적화 및 작업 수용 기준

상태: 사용자 승인 개발 지침. P00의 구체적 설정/측정 목표 및 작업 분할은 구현 전 확정.

## 프로젝트 기반 세팅

- Unity 6.3 LTS 계열 사용자 확정. 실제 설치한 정확한 패치와 패키지 호환 확인 후 ProjectVersion.txt에 고정. 임의 업그레이드 금지. 2D Windows PC, uGUI/TMP, 렌더 파이프라인은 필요한 기능 기준으로 결정; 불필요한 3D/후처리/패키지 추가 금지.
- 기존 저장소에 독립 Unity 프로젝트 폴더(예: UnityProject/)를 두고 기존 Python/문서/과거 검증 원본과 구분. 경로명은 확정 전 후보.
- Assets, Packages(manifest/lock), ProjectSettings, .meta 포함. Library/Temp/Obj/Logs/UserSettings/빌드 산출물/IDE 생성 파일/로컬 비밀은 제외; 실제 프로젝트 .gitignore 검토. Force Text 직렬화/메타 파일 보존. 파일 이동 시 Unity GUID 유지. 대형 바이너리 Git LFS는 필요성과 용량 정책 확인 후 도입.
- 폴더 예: Assets/_Game/{Scenes,Prefabs,Art,Data,Scripts/{Domain,Application,AI,Presentation,Infrastructure,Composition},Editor,Tests/{EditMode,PlayMode}}. 외부 에셋/라이선스 분리. asmdef 의존성/테스트 경계를 실제 파일로 관리.
- 프로젝트 설정, 입력 시스템, 해상도/스케일 정책, 색상/폰트/한국어 가독성, 씬 진입, 로그 경로, 버전 관리, 빌드 절차를 README에 기록. 현재 테스트는 직접 인게임 진입; 국가 선택/시드 등 시작 설정 방식은 UI 범위 확정 시 결정. 외부 서버/SDK는 이번 범위 아님.
- 실제 개발은 사용자 Windows PC의 로컬 Codex 앱으로 진행(사용자 확정). Unity 프로젝트 경로, Editor 버전, 접근 권한 및 로컬 컴파일/테스트 실행 가능 여부 먼저 확인. 일반 ChatGPT 총감독은 실제 로컬 실행을 직접 확인했다고 주장하지 않고 제출된 증거와 GitHub 변경을 독립 감사한다. 접근 불가 시 소스 작성만 PASS로 보고하지 않는다.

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

각 작업은 별도 브랜치/제한된 변경, 실제 컴파일/테스트 및 UI 변경 증거, 독립 검토, 사용자 승인 후 main 병합. Actions는 사용량을 고려하여 로컬 검사 우선, 필요한 경우만 실행. 보호 PR #17 및 이전 원본 유지. PR #34는 병합 완료. 개발 원칙의 main 반영과 P00 작업 지시·환경 검증 후에만 신규 구현 착수. P00 기반 감사 이전 전체 게임 구현 착수 금지.

참고: [Unity UI 최적화](https://unity.com/how-to/unity-ui-optimization-tips), [Anchor 설정](https://learn.unity.com/tutorial/manage-screen-size-and-anchors), [Test Framework](https://docs.unity3d.com/kr/current/Manual/com.unity.test-framework.html), [Asset GUID](https://docs.unity3d.com/kr/current/Manual/assets-direct-reference.html), [Assembly Definitions](https://docs.unity3d.com/es/current/Manual/ScriptCompilationAssemblyDefinitionFiles.html).
