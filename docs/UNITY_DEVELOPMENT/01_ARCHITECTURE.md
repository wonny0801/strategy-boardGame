# 01 — 코드 아키텍처 및 규칙 데이터

상태: 사용자 승인 개발 지침. SOLID 및 책임 경계는 필수 방향이며 구체적 패턴/클래스 예시는 P00 검증·확정 후보.

## SOLID 적용 계약

| 원칙 | 적용 | 금지 사례 |
|---|---|---|
| SRP | 상태, 행동 검증, 효과 처리, 차례 조정, 정산, UI 표시, AI 판단, 저장의 변경 이유 분리 | GameManager 한 클래스에 규칙/AI/화면/저장 전부 구현 |
| OCP | 새 행동/기술/안건 효과를 데이터와 명시적 효과 처리 확장으로 추가 | 여러 화면/AI/엔진에 동일 카드 ID 분기 반복 |
| LSP | 인간·AI·후속 원격 입력은 동일 명령 계약과 합법성 검증을 지킴 | AI만 비용 무시, 특수 승리/기술 선택 별도 규칙 |
| ISP | 소비자에 필요한 작은 읽기/명령/저장 인터페이스 | 모든 기능을 노출하는 IGameManager |
| DIP | 유스케이스가 RNG/저장/플레이어 입력 등 추상 계약에 의존, 조립 지점에서 구현 연결 | 도메인이 MonoBehaviour, UI, 파일, 네트워크에 의존 |

모든 클래스에 인터페이스를 만들 필요는 없다. 순수 함수와 단순 데이터 타입은 그대로 사용하고 실제 변경 경계에서만 추상화한다. 과도한 상속, 전역 Singleton/Service Locator, 불필요한 DI 프레임워크/ECS 금지. 책임 분리와 변경 영향 최소화가 목표다.

## 계층과 의존성

- Domain: 순수 C#; GameState/국가 상태/행동칸 점유/기술 소유/라운드/자원·VP 기록, 합법성, 비용, 효과, 연구 연쇄, 유지비, 승리 규칙. UnityEngine 의존 없음.
- Application: 명령 처리, 차례 상태기계, 임시 상태/확정/초기화, 선택 요청, 공개 상태 투영, 이벤트 기록. 도메인에 의존. 읽기 전용 스냅샷 제공.
- AI: Application의 공개 상태와 합법 명령 조회를 통해 후보 평가·선택; 엔진 외부에서 별도 비용/승리 공식 작성 금지. 동일 합법 명령 제출. AI 정책은 교체 가능.
- Presentation: Unity uGUI/TMP, View(표시·입력 이벤트), Presenter(상태→표시 모델, 명령 전달). 규칙/상태 직접 수정 없음.
- Infrastructure: ScriptableObject 데이터 로딩, 파일 저장·로그, RNG 구현, 후속 Steam/네트워크 어댑터. 규칙 계산은 Domain에 유지.
- Composition: 씬의 Bootstrapper에서 필요한 참조 및 구현 연결. 의존 방향을 asmdef로 강제하고 순환 참조 금지. Core/Domain은 noEngineReferences 설정 검토.
- Editor/Tests: 런타임 어셈블리와 분리. Editor 전용 API가 빌드에 포함되지 않도록 한다.

Domain ← Application ← Presentation/AI. Infrastructure는 안쪽에서 정의한 계약을 구현한다. Composition은 조립할 구현들을 참조한다. 규칙 엔진은 UI, 실제 시간, 프레임, OS 입력 없이 테스트 가능해야 한다.

## P00-03 — 구조 확정 (2026-12-08, 사용자 기술 결정 위임)

이 절은 기존 계층 및 폴더 후보의 구체화이며 룰북/수치/UX 변경이 아니다. 아래 참조표는 직접 프로젝트 어셈블리 참조 허용 목록이자 초기 구현 목표다. 세부 클래스/API는 P00-04에서 설계한다.

### STR-01/02 — 폴더 및 책임

- Assets/_Game/을 자체 개발 루트로 사용. Scripts/{Domain,Application,AI,Presentation,Infrastructure,Composition,Editor}, Tests/{EditMode,PlayMode}에 실제 asmdef/코드 배치. Scenes, Prefabs, Data, Art, Audio, Fonts, Animations는 필요한 시점 생성. Data는 실제 SO 인스턴스, SO 클래스는 Infrastructure, 표시 전용 정의는 Presentation. 기존 Assets/Scenes/SampleScene.unity 및 Assets/Settings 이동 금지.
- Assets/ThirdParty는 외부 에셋 필요 시 사용(공급자가 요구하는 경로 예외). 기능별 하위 폴더는 계층 내부에 필요할 때 추가. 폴더/파일 PascalCase, _Game 예외. 빈 폴더용 .gitkeep 대량 생성 금지.
- Domain: 규칙 및 상태, Application: 명령/진행/공개 읽기 계약, AI: 후보 선택, Presentation: View/Presenter, Infrastructure: 외부 구현/Unity 데이터 변환, Composition: 조립만. 임의로 Core/Shared/Utils 전역 모듈 추가 금지. PresentationCatalog는 후속 P00-05/07에서 구성. 게임 규칙 권위는 v0.3.
 
### STR-03 — 직접 asmdef 참조

어셈블리명 및 rootNamespace는 StrategyBoardGame.{아래 이름}. 참조 화살표는 소비자에서 의존 대상으로 향한다.

| 이름 | 직접 내부 참조 | No Engine References | 플랫폼 |
|---|---|---|---|
| Domain | 없음 | true | 전체 |
| Application | Domain | true | 전체 |
| AI | Application, Domain | true | 전체 |
| Presentation | Application, Domain | false | 전체 |
| Infrastructure | Application, Domain | false | 전체 |
| Composition | Domain, Application, AI, Presentation, Infrastructure | false | 전체 |
| Editor | Domain, Application, Presentation, Infrastructure | false | Editor only |
| Tests.EditMode | Domain, Application, AI, Presentation, Infrastructure, Composition | false | Editor only / Test |
| Tests.PlayMode | Domain, Application, AI, Presentation, Infrastructure, Composition | false | Test (일반 플랫폼) |

AI/Presentation의 Domain 참조는 불변 값 타입·읽기 계약에 한정, 내부 상태 직접 쓰기/규칙 재계산 금지. P00-04에서 공개 API/가시성으로 보강한다. UnityEngine.UI/Unity.TextMeshPro/Unity.InputSystem 등 외부 asmdef 참조는 실제 사용 시 명시(현재 표에는 프로젝트 내부 참조만). 순수 C# 계층의 외부 Unity 및 UnityEditor 참조 금지. Composition으로 역참조 금지, 순환 금지. 전 계층 autoReferenced=false, allowUnsafeCode=false, 참조 GUID 방식 선호(실제 .meta와 대조); 프로젝트 asmdef 참조는 명시. 외부 DLL 자동 참조로 경계가 우회되지 않는지 실제 컴파일 그래프 및 참조 검사. asmdef만으로 public API의 읽기/쓰기 권한까지 강제된다고 간주하지 않는다.

### STR-04/05 — Runtime / Editor / Tests

- 6개 Runtime, 1개 Editor, 2개 Test 총 9개 asmdef. Runtime은 Editor/Tests 참조 금지, Editor API/UnityEditor 코드 금지. Editor asmdef는 includePlatforms Editor. 테스트는 설치된 Test Framework 1.6.0의 Unity 생성 방식과 호환되는 명시적 Test Assembly 설정 및 NUnit/TestRunner 참조 사용. 일반 Windows 빌드에 테스트/Editor DLL 미포함 검증. PlayMode 테스트는 Editor PlayMode로 실행하고 필요할 때만 테스트 플레이어 빌드.
- P00-03에서는 실제 어셈블리 생성 확인을 위한 최소 구조용 타입 및 검사만 허용. 빈 asmdef가 DLL을 생성하지 않을 수 있으므로 필요한 최소 내부 marker 타입 1개씩(실제 기능 대체 아님)을 사용하고 향후 실코드가 생기면 제거. Editor 구조 검증 및 EditMode/PlayMode 테스트 각 1개 이상 실제 검증 조건 포함. 테스트가 단순 Assert.Pass 또는 상수 자기비교가 되지 않도록 한다. 테스트는 허용 참조/금지 참조/플랫폼 분리 및 실제 순수 C# DLL/Play 실행을 검증. 모든 레이어를 사용하는 가짜 게임 시스템 금지.

### STR-06/07 — 네이밍 및 에셋

- 네임스페이스 StrategyBoardGame.<계층>[.<기능>], 타입/공개 멤버 PascalCase, 매개변수/지역 camelCase, private 필드 _camelCase, MonoBehaviour/SO 공개 클래스명과 파일명 일치. 명확한 이름 사용, Manager/Helper/Utils 남용 금지. 런타임 상태와 정의/표시 자산 분리, 규칙 ID는 룰북 유지. 기존 파일 스타일 충돌 시 변경 범위 외 정리 금지.
- Inspector 직접 참조 및 사용자 이미지 요청 계약 유지. Resources/StreamingAssets/Addressables/새 패키지 도입 안 함. 외부 에셋 라이선스와 출처 기록, GUID 보존. .meta와 asmdef를 추적하고 빌드·로그·테스트 결과 생성물은 제외.

### STR-08 — 수용 조건

- 실제 Unity 임포트/컴파일(9개 어셈블리의 실제 생성 및 Editor/Player 컴파일 그래프 확인), 모든 내부 직접 참조와 순환/금지 경계 자동 검사, Domain/Application/AI의 UnityEngine/UnityEditor 참조 금지 검사. Editor 및 Test 어셈블리의 일반 Player 제외 확인.
- EditMode/PlayMode 각각 실제 테스트 실행, XML 결과 수/실패/스킵/명령/핵심 로그 제출. 테스트 0개는 PASS 불가. Windows x64 Mono 정상 빌드 및 플레이어 실행, Managed DLL 목록으로 Editor/Tests 미포함 검사(런타임 미사용 DLL 제거 가능성은 실제 그래프로 별도 판단). 기존 SampleScene 변경 없음. P00-02 최종 정리 후 빌드 미확인 사항도 이 빌드로 후속 기준 확보.
- 기존 승인 설정/패키지/룰북/역사 자료/PR #17 보호. 신규 코드 파일/asmdef/.meta 및 필요한 테스트만 생성. P00-04 이후 게임 상태, 명령, SO 수치, UI, AI 정책, 서비스 구현 금지. 불필요한 추가 프레임워크/CI 금지.
- 로컬 실행 결과 핵심 로그/명령/테스트 XML 발췌와 최종 HEAD의 일치 근거를 보고서 본문에 포함하거나 파일로 전달. 로컬 경로만 제출 금지. 기존 검사 재사용, 변경 영향 범위 검증 우선. 독립 감사 및 사용자 병합 승인 전 main 병합 금지.

## 규칙 데이터

추천: Inspector에서 편집 가능한 ScriptableObject 정의 자산을 작성 원본으로 삼고, 시작 시 순수 C# 불변 RuleSet으로 변환/검증한다. JSON은 로그·스냅샷·재현용 내보내기 등으로 활용한다. 같은 수치의 JSON/SO 이중 수동 관리 금지. 필요 시 승인된 단일 작성 원본 방식으로 조정한다.

- ActionDefinition: 안정 ID, 일꾼 수, 비용, 점유 유형, 순서 있는 효과.
- TechnologyDefinition: ID, 단계, 획득 효과/지속 효과, 적용 조건.
- AgendaDefinition: ID, 찬/반 효과, 대상, 적용 시점.
- IndustryDefinition: 단계, 비용, 보상.
- RulesetDefinition: 시작 조건, 한계, 수수료, 유지비/배점/임계, 라운드 수.
- PresentationCatalog: 규칙 ID에 대응하는 아이콘, 이름/문구 로컬라이즈 키, 테마 등. 표시 데이터가 규칙의 별도 원본이 되지 않도록 한다.

숫자는 정의 자산에 두고 조건/효과 의미는 명시적 검증 가능한 코드에 둔다. 복잡한 모든 규칙을 범용 스크립트 언어로 미리 구현하지 않는다. ID 중복, 참조 누락, 비용 음수, 단계 누락, 기술 타일 수·안건 수 등 승인 룰북 기준 데이터 검증. 런타임 상태를 ScriptableObject 원본에 저장/변경하지 않는다. 매치 시작 시 룰셋 버전/hash 고정, 진행 중 데이터 교체 금지.

## 차례 및 상태 일관성

- 명령 처리 단일 경로. UI/AI는 명령을 제출하고 Domain/Application에서 합법성을 검사한다. UI의 버튼 비활성화는 권한 검증을 대신하지 않는다.
- 이전 확정 상태와 현재 차례 임시 상태 분리. 시작 스냅샷에 공용 적립금, 점유, 기술, 보상 기록, 선택 상태, 필요한 RNG/순서 등을 포함. 초기화/확정/승리 예정 상태의 정확한 경계를 최신 룰북으로 검증.
- 중복/오래된 차례 명령은 차례 식별자·상태 리비전 등으로 거절. 확정 시 단일 상태 갱신 및 기록. 미확정 상태는 타국/AI에 노출하지 않는다.
- 하나의 일반 일꾼 행동 및 복합 연쇄 처리, 특수 조건 이벤트 재검사, 기술 선택 요청, 안건·산업·군사 정산 등을 명시적 단계/선택 상태로 모델링한다. Coroutine/애니메이션 완료가 규칙 결과를 결정하지 않는다.
- 무작위 더미/선택 우선권은 명시적 시드 및 재현 가능한 RNG. RNG 결과/명령/룰셋 버전/게임 상태 기록. 애니메이션·AI 정책용 랜덤 스트림을 게임 규칙 RNG와 분리.
- 보상 및 종료의 1회성 보장, 로그는 확정 기록과 진단용 임시 기록 구분. 저장 복원 시 룰셋 버전 검사.

## 확장성 수용 예시

| 변경 | 주된 수정 대상 |
|---|---|
| 행동 비용 30→35 | 해당 정의 자산, 관련 기준 테스트 |
| 기존 효과 조합의 행동 추가 | 정의 자산 + 씬의 편집 가능한 프리팹 인스턴스 + 데이터 검증 |
| 새로운 효과 유형 | Domain 효과 처리 및 관련 테스트, 필요한 표시 |
| UI 위치/크기/스킨 | Scene/Prefab/PresentationCatalog |
| AI 정책 교체 | AI 구현/설정 |
| 향후 미션·국가 능력 | 도메인 모듈/정의/테스트/표시, 기존 공통 규칙과 통합 검증 |
| 온라인 입력/저장 | Application 명령 경계, Infrastructure 및 보안/동기화 별도 설계 |

이 표는 목표 변경 범위이며 복합 규칙 변경 시 추가 통합 검증은 필수다. 미래 모드를 미리 구현하거나 미완성 빈 시스템을 대량 생성하지 않는다.
