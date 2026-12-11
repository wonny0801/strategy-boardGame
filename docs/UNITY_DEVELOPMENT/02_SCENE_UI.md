# 02 — 실제 Unity 씬 및 UI 제작 계약

상태: 일반 행동 20칸 / 특수 행동 메뉴 3칸 분리 방식은 사용자 확정(2026-12-08). 실제 Hierarchy/Inspector 편집 가능성은 필수. 공통 UI 제작 계약은 사용자 승인 지침이며 나머지 세부 UI 설계는 P00/후속 UI 검토에서 확정.

## 화면 방향

첨부 기획서 예시의 4개 모서리 국가 프로필, 상단 R/행동순서, 좌측 거래소, 중앙 행동판, 우측 연구/산업, 좌하단 메뉴 구성을 유지 후보로 삼는다. 사용자 확정에 따라 분야별 행동 전환 메뉴를 일반 행동/특수 행동 두 메뉴로 대체한다. 일반 행동판은 일반 행동 20개(5열×4행 등 배치 후보)를 기본 표시하고, 특수 행동판은 S01 거래소 인수, S02 세계대전 선포, A04 기초 경제 활동(무제한) 3개를 같은 행동판 영역에 별도 표시한다. 두 패널은 동시에 표시하지 않는다. 행동 메뉴에서 한 번 클릭하여 서로 전환할 수 있다. 특수 행동이라는 메뉴 명칭은 UI 분류이며 A04의 룰북상 무제한 행동 유형, 비용, 이용 조건을 변경하지 않는다. 분야는 아이콘·색·영역으로 구분하며 색상만으로 상태를 전달하지 않는다. 실제 크기·배치·해상도 지원 범위는 UI 검토에서 확정.

메뉴 전환은 순수 표시 상태 변경으로 게임 명령/일꾼 소비/차례 확정/초기화를 발생시키지 않는다. 숨겨진 패널의 점유·비용·합법성·발동 조건은 엔진이 정상적으로 처리한다. 특수 행동판 미표시 시 자신이 예약한 S01/S02 발동 가능 알림, 상대 예약국을 식별할 수 있는 작은 상태 표시를 메뉴에 제공하는 것을 추천한다(구체적 아이콘/알림 디자인은 후속 검토). 자동 전환은 하지 않는 방향을 추천하며 A04는 항상 한 번의 메뉴 전환으로 접근할 수 있어야 한다. 화면 전환 자체로 특수 행동이 발동하지 않는다.

고정 행동칸에는 행동 이름/아이콘, 일꾼 1~2기, 비용/보상, 점유국 및 활성/불가 이유를 표시. 4개 프로필에는 자원/생산력/지지율/군사력/VP/일꾼 등 승인 공개정보를 적절히 분배한다. 연구 0~20, 기술 획득 위치 및 13종 타일의 선점 상태, 산업 0~5 위치/비용/보상, 거래소 누적금 및 구매, 현재 단계/차례/순서, 차례 초기화/확정. 기술 선택, 투표, 산업, 유지비, 순서 선택, 결과, 상세 정보/기록은 팝업 또는 패널로 구성. 차례 중 필수 선택/승리 예정/상대 진행 중 입력 잠금은 엔진 상태에 따라 표시.

## 씬/프리팹 편집 계약

사용자 확정 uGUI + TextMeshPro (SET-02). 고정 UI는 Edit Mode에서 실제 Hierarchy의 GameObject/RectTransform/Canvas와 저장된 .unity/.prefab으로 존재해야 한다. 사용자는 Play 없이 Scene View, Inspector, Prefab Mode에서 위치, 크기, 이미지, 폰트, 앵커, 계층, 정렬, 레이아웃 그룹, 버튼 설정, 자식 구조를 확인·수정·저장할 수 있어야 한다.

- 고정 화면을 Awake/Start/Update에서 AddComponent/Instantiate로 통째로 조립하거나 C# 좌표/크기 상수로 덮어쓰지 않는다.
- Editor 도구로 초기 반복 프리팹 인스턴스를 생성하는 것은 가능하나, 실제 씬에 저장하고 재생 없이 편집 가능해야 한다. 사용자 수정 내용을 자동 재생성으로 덮어쓰지 않는다. 생성 작업은 명시적 메뉴/승인, Undo, 대상 범위, 멱등성, 변경 diff 검증.
- 고정 영역: 네 프로필, 일반/특수 행동 메뉴와 각각 20개/3개 행동칸을 갖는 두 패널, 연구/산업 트랙, 거래소, 상단·하단 HUD, 핵심 팝업 프리팹. 두 행동판은 모두 실제 씬에 저장하되 선택된 메뉴의 패널만 표시/입력 가능하게 한다. Editor에서 미표시 패널도 직접 열어 수정할 수 있어야 한다. 동적으로 변하는 텍스트/색/점유 토큰/표시 여부/버튼 활성 상태만 코드에서 바인딩.
- 동적 길이 로그, 툴팁 내용, 가변 카드 목록, 애니메이션 효과는 미리 제작한 편집 가능 프리팹에서 필요한 만큼 생성/재사용 허용. 고정 행동칸의 배치를 동적 리스트 생성으로 대체하지 않는다.
- UI와 룰 데이터의 연결은 안정 ID + Inspector 직렬화 참조. 이름 문자열 검색, Transform.Find 경로, 배열 인덱스=행동 ID 가정에 의존하지 않는다. 필수 참조/중복 ID를 Editor 검증에서 감지.
- [SerializeField]로 필요한 필드만 노출; 사용자가 Inspector로 조정 가능한 값과 도메인 권위 상태를 구분. View는 상태를 바꾸지 않는다.
- 프리팹 원본과 인스턴스 override 정책을 기록. 사용자 수정 보존. 화면 전체에 스크립트가 좌표를 재지정하는 방식 금지.

## Hierarchy 후보 (실제 생성 전 확정)

```
Game.unity
  Bootstrap
  EventSystem
  MainCanvas
    Background
    RoundHUD
      RoundPhase
      TurnOrder
    PlayerProfiles
      Seat01
      Seat02
      Seat03
      Seat04
    ExchangePanel
    ActionMenu
      GeneralTab
      SpecialTab
    ActionBoard
      GeneralActionsPanel (기본 표시)
        A01, A02, A03, E01 ... C04 (20개 명시적 인스턴스)
      SpecialActionsPanel (메뉴 선택 시 표시)
        S01
        S02
        A04 (무제한)
    ResearchTrack
    IndustryTrack
    BottomMenu
    TurnControls
      ResetTurn
      ConfirmTurn
  PopupCanvas
    TurnOrderPopup
    ExchangePopup
    TechnologyPopup
    AgendaPopup
    IndustryPopup
    MaintenancePopup
    NationDetailsPopup
    RankingPopup
    ResultsPopup
  OverlayCanvas (Tooltip/알림/효과)
```

실제 Canvas 분할 및 팝업 활성 방식은 측정에 따라 조정. 프리팹 예: ActionSlot, PlayerProfile, WorkerToken, ResearchCell, IndustryCell, TechnologyTile, AgendaCard, ResourceIcon, PopupShell. 1920×1080 기준 레이아웃을 후보로 두고 1280×720/2560×1440 등 지원 후보의 가독성 검증. Canvas Scaler/Anchor/Pivot/필요한 Layout Group을 Editor에서 설정. 중첩 Layout Group 과다 사용 금지; 고정 위치는 명시적 RectTransform 가능.

## P00-07-R2 — 반응형 Game UI (2026-12-10)

- MainCanvas와 PopupCanvas는 Scale With Screen Size, 기준 1920×1080, Screen Match Mode Expand를 사용한다. 16:9에서 기준 배치를 유지하며 폭이 넓어지거나 높이가 늘어나면 각 영역은 맡은 기준점에 붙는다.
- PlayerProfile 공용 프리팹의 네 인스턴스는 A 좌상단, B 우상단, C 좌하단, D 우하단에 배치한다. Anchor Min/Max와 Pivot은 같은 모서리를 사용하며 두 축의 여백 절댓값은 각각 30이다. 내부 Summary는 부모 크기에 맞춰 늘어나고 가로 15, 세로 10의 여백을 유지한다.
- HUD는 상단 중앙, 거래소는 좌상단, 연구·산업은 우측 중앙에 둔다. 중앙 Action Area 안에서 일반·특수 행동판은 같은 영역을 사용한다. 메뉴는 상단, 초기화·확정은 우하단, 상태 안내는 하단 중앙에 둔다. 팝업은 중앙, 모달 차단 배경은 전체 Stretch를 사용한다.
- 새 UI도 부모 영역을 먼저 정한 뒤 역할에 맞는 Anchor/Pivot을 사용한다. 고정 크기 카드·셀 내부는 해당 부모 기준으로 편집한다. 위치·크기·이미지와 직렬화 참조는 Inspector에서 편집할 수 있게 저장하고, 해상도에 대응하는 런타임 좌표 재계산을 추가하지 않는다.
- 1280×720, 1920×1080, 2560×1440, 1920×1200, 1440×1080, 2560×1080, 3840×1080에서 Canvas 논리 좌표의 영역 경계와 겹침을 검증한다. 실제 창 리사이즈, 줄바꿈·가독성, 화면 입력 및 Inspector 편집은 사용자 직접 검증에서 확인한다.

## P03-02 — 인게임 한글화 및 행동 타일

- 인게임 HUD, 국가 프로필, 행동판, 거래소, 선택 화면, 상태 안내와 결과는 룰북 v0.3의 한글 용어를 사용한다. 행동·기술·안건 이름은 기존 정의 자산의 표시명을 사용하며, 내부 ID와 수치 참조는 유지한다.
- 공용 행동 타일 프리팹은 행동명, 분야 텍스트 및 두 개의 Image 슬롯, 필요 일꾼, 비용, 효과, 점유국, 선택 상태를 각각 편집할 수 있게 저장한다. 분야 텍스트는 아이콘 준비 전에도 표시하며, 0인 비용 항목은 생략한다. 아이콘은 각 Image에 Source Image를 지정하고 컴포넌트를 활성화한다. 일반 20칸과 특수 메뉴 3칸은 기존 위치에서 한 판씩 전환한다.
- 차례 초기화·확정은 화면 우하단의 `MainCanvas/MainInput/TurnControls`에 저장한다. `MainInput`의 모달 차단을 함께 적용하며, 기존 모달 내 초기화와 확정 조작도 유지한다.
- [Pretendard Regular v1.3.9](https://github.com/orioncactus/pretendard/releases/tag/v1.3.9)의 원본 TTF로 동적 TMP SDF를 생성하고 `TMP Settings`의 Fallback Font Assets에 등록했다. 저작권 고지와 OFL 1.1 전문은 `Assets/StreamingAssets/ThirdPartyNotices/Pretendard-OFL.txt`에 두어 빌드에 포함한다.

### UI-BACKLOG-01 — 분야별 행동판 및 필터

- 경제·정치·군사·기술 아이콘을 활용한 행동 분류와 복합 행동의 복수 분야 표시를 검토한다.
- 동일 행동이 여러 보기에서 같은 점유 상태 및 사용 조건을 공유하도록 설계한다.
- 전체 보기, 분야별 탭, 필터 방식을 검토한다. 전체 UI 이미지와 아이콘을 적용한 실제 화면을 기준으로 도입 여부를 결정한다. 이번 구현에는 포함하지 않는다.

## P03-03 — 인게임 상세 정보

- `MainCanvas/MainInput/InformationMenu`의 네 버튼은 기존 모달 차단 배경을 공유하는 조회 화면을 연다. 국가 정보는 확정 공개 상태와 본인 미확정 상태를 구분하고, 승점 순위는 확정 점수로 동률을 표시한다. 필수 팝업은 조회보다 우선한다.
- 기술타일 13개와 산업 상세 0~5단계는 씬에 저장한다. 기술의 소유국과 최종 연구 위치 도달국을 구분한다. 산업은 기본 비용, 공통 할인 및 본인 산업 차례의 실제 견적을 구분한다.
- 연구 트랙은 RuleSet의 보상 수치와 기술 획득 위치를 표시한다. 연구·산업 칸의 국가 표시는 TMP Sprite Asset에 국가 ID를 이름으로 등록해 교체할 수 있다. 연구 보상은 EffectKind 이름의 스프라이트가 있으면 수치와 함께 표시한다.
- 거래소 구매 창은 자원별 단가, 수량, 총 비용, 현재 구매 한도를 표시한다. 실제 구매와 차례 초기화·확정은 기존 ActorPort 명령을 사용한다.

## P03-04 — 단계별 선택과 기술·결과 이미지

- 행동순서와 기술 팝업은 본인 차례에만 열리며 필수 선택 중 보드의 포인터와 키보드 입력을 막는다. 행동순서 HUD에는 확정 공개 순서를 표시한다. 안건 화면은 확정 공개 투표와 본인 투표 수량·선택을 구분하며, 의무 연구를 거치지 않는 경우에도 산업 화면 상단에 안건명·결과·누적 투표량을 표시한다.
- 기술 선택 이미지 13종은 게임 씬의 InformationPanels 컴포넌트 Technologies에서 해당 기술 ID의 Selection Artwork에 연결한다. 선택 카드의 Technology artwork Image는 80×80 논리 픽셀에 비율을 유지한다. 원본은 256×256 투명 PNG를 권장한다.
- 결과 화면은 GameScreen의 Portrait A~Portrait D에 국가별 이미지 4종을, Points Victory Artwork와 Military Victory Artwork에 승리 방식별 이미지 2종을 연결한다. 국가 이미지는 512×512 투명 PNG, 승리 연출 이미지는 640×360(16:9) 투명 PNG를 권장한다. 씬의 Winner portrait와 Victory artwork가 표시 영역이다.

### 동적 TMP 폰트 관리

- Pretendard 및 LiberationSans 폴백은 둘 다 Dynamic이며 Clear Dynamic Data On Build가 켜져 있다. 렌더링 중 처음 필요한 문자의 글리프가 Atlas에 채워지고, uGUI 패키지의 TMP_EditorResourceManager가 갱신된 폰트와 텍스처를 저장 대상으로 표시한다. 씬을 수정하지 않아도 캐시가 바뀔 수 있다.
- 설치된 패키지는 빌드 전과 Unity Editor 종료 시 이 설정을 검사해 동적 글리프 테이블을 비운다. Play 정지와 씬 저장은 Editor 종료 콜백을 실행하지 않는다. Play에서 채운 데이터나 Atlas가 저장에 반영될 수 있으므로 씬 작업 후에도 두 폰트의 diff를 확인한다.
- 캐시 변경 여부는 m_CharacterTable, m_GlyphTable, Atlas 텍스처와 직렬화된 픽셀 데이터 및 사용·빈 글리프 사각형을 중심으로 확인한다. 원본 TTF, 폴백 연결, Atlas 모드와 설정 변경을 캐시 변화와 구분하고 씬 커밋의 스테이징에서 캐시를 제외한다.
- Windows Git의 core.autocrlf=true와 별도 EOL 속성이 없는 LF 작업 파일에서 LF→CRLF 경고가 발생한다. git ls-files --eol과 git config --show-origin --get core.autocrlf로 확인한다. 동적 폰트 설정과 저장소 줄바꿈 정책을 유지한다.

## P03-05-06 — UI 이미지 연결

- 공통 이미지의 위치·크기·색상은 Game 씬과 ActionSlot, PlayerProfile, PopupShell 프리팹에서 수정한다. 분야 아이콘과 국가 프로필 이미지는 Game 씬에서 인스턴스별 Source Image로 지정한다. 조작 버튼의 입력 영역과 전환 색상은 Button 설정에 남긴다.
- Board Icons TMP Sprite Asset은 원본 자원·생산·지표·국가 토큰 Sprite를 참조한다. 프로필, 행동 비용·보상, 거래소, 연구·산업 트랙에서 공유한다. 투명 영역을 살리는 Simple Image를 사용하며 프레임·버튼·트랙의 Mesh Type은 Full Rect다.
- 기술 선택의 Selection Artwork와 상세 기술 카드의 Image는 기술 단계 1~4에 매핑한다. 각 기술의 효과와 획득국은 기존 데이터로 표시한다. 산업 상세는 1~5단계 일러스트를 사용하며, 결과 화면의 국가는 프로필 이미지를 공유한다.

## UI 수용 기준

사용자가 Editor에서 행동칸 하나의 위치·크기·스프라이트를 변경하고 씬 저장 → Play → 종료 → 재열기에도 변경이 남으며 코드 수정 없이 적용되어야 한다. 프로필/팝업 프리팹 수정도 동일. 23개 ID 참조와 중복/누락 없음(일반 20개, 특수 메뉴 3개), 두 메뉴/패널의 상호 전환 및 미표시 패널의 입력 차단, 미표시 특수칸의 상태·발동 조건 유지, A04 접근성, 메뉴 전환에 따른 게임 상태 불변을 검증한다. 필수 팝업 내용/비용/활성 사유가 실제 룰과 일치. 기본 클릭으로 모든 단계 및 선택을 완료, 초기화/확정과 오류 안내 명확, 모달 뒤 클릭 차단, 포커스/키보드/해상도 겹침 및 텍스트 잘림 검사. 화면 스크린샷과 실제 Unity 씬/Prefab 변경 증거 제출. 임시 이미지라도 정보 전달 및 조작 편의성을 완료 기준으로 삼는다.

## SET-02 / SET-06 — 사용자 확정 이미지 제작 및 관리 규약 (2026-12-08)

- UI는 uGUI + TextMeshPro로 확정. 고정 이미지의 Unity Image 컴포넌트 Source Image를 Inspector에서 지정/교체할 수 있어야 한다. 상태별 이미지 참조도 Inspector에서 지정한다. 위치·크기·색상·투명도 및 프리팹 편집 가능.
- C# 코드로 이미지, Texture2D, Sprite 등 UI 에셋을 직접 생성하거나 사용자 지정 이미지를 자동 덮어쓰지 않는다. 필요한 이미지 에셋은 총감독을 통해 사용자에게 용도·권장 크기·파일 형식·수량을 명시하여 요청한다. 준비 전에는 빈 참조 또는 Unity 기본 UI 요소로 구조/기능을 검증한다. 임의 제작·대체 에셋 도입 금지.
- Sprite (2D and UI) 임포트, 공용 원본 재사용, GUID 및 .meta 보존, 외부 에셋 출처/상업적 이용 라이선스 기록. 압축/Atlas는 실제 에셋 확인 후 검토. Addressables 초기 미도입. 규칙 ID와 표시 리소스 분리, 경로 하드코딩 금지.

## P00-07 — 편집 가능한 UI 공통 기반 (2026-12-09)

총감독 기술 결정 UI-01~08. 사용자 확정 일반20/특수메뉴3 분리 및 기존 씬/이미지 계약 유지. 아래 화면 위치와 기본 요소는 기술 검증용 임시 배치이며 최종 UX/아트/배치 승인이 아니다. P00-07은 P00-06 지원 기능에만 연결하고 P00-10 전체 통합/후속 P01~03 기능을 선행하지 않는다.

### UI-01/02 — 실제 씬·프리팹 및 화면

- Assets/_Game/Scenes/Game.unity 신규 저장 씬, Assets/_Game/Prefabs/UI/ 아래 재사용 ActionSlot, PlayerProfile, PopupShell 등 최소 프리팹. 고정 요소는 Edit Mode Hierarchy에 실제 저장. 기존 SampleScene/설정/빌드 씬 목록은 이번에 변경하지 않고 Editor에서 Game 씬을 직접 열어 검증. 초기 생성 Editor 도구가 필요하면 명시적 1회 실행, 기존 씬/프리팹 덮어쓰기 금지; 자동 생성 도구를 유지할 이유가 없으면 저장된 산출물만 유지.
- uGUI + TMP, InputSystemUIInputModule 1개, EventSystem 1개. MainCanvas/PopupCanvas 분리 및 필요할 때만 Overlay. CanvasScaler의 P00-07 당시 설정은 Scale With Screen Size 1920×1080 Match0.5이며 현재는 위 P00-07-R2의 Expand 정책으로 대체되었다. 앵커/Pivot/레이아웃은 Inspector 편집 가능. P00-07 당시 1280×720/1920×1080 검증에 더해 P00-07-R2에서 지정 7개 해상도를 검증했다. 최종 UI/모든 임의 해상도 보장을 뜻하지 않는다. 게임 전체 화면을 런타임 생성하거나 RectTransform/Source Image를 강제 설정하지 않는다.
- 임시 기능 레이아웃: 네 모서리 프로필(확정/본인 임시 자원·지표, 일꾼, VP), 상단 라운드/단계/현재 국가/행동순서, 좌측 거래소(적립금 및 구매 진입), 중앙 행동판, 우측 연구(0~20 및 보상 위치 표시)/산업(0~5) 위치, 좌하단 메뉴 공간, 초기화/확정 및 짧은 상태 안내. 일반 패널 20개 실제 인스턴스, 특수 패널 S01/S02/A04 3개 실제 인스턴스, 일반 기본 표시. 같은 영역 전환, 숨긴 패널 raycast/입력 차단. 특수는 A04 실행 가능, S01/S02 미구현 표시/비활성. 23개 stable ID 정확히 한 번씩 연결. 비용/효과 수치 RuleSet 참조(문구/표시용 이름은 별도 Inspector 설정 가능), UI의 룰 계산·수치 하드코딩 금지. 점유/불가 상태를 색만으로 표현하지 않는다.
- 기본 Unity UI 및 빈 Sprite 참조 사용. Image.Source Image/상태 이미지/폰트/색/크기/위치는 사용자 편집 가능. 코드 이미지/Texture/Sprite 생성 및 사용자 아트 자동 덮어쓰기 금지. 신규 외부 에셋 없음. 사용 가능한 기존 적법 폰트로 한글 표시, 한글 폰트 부재 시 가독성 있는 임시 영문/ID 사용 및 후속 요청 사유 보고(완성 한국어 UI 판정 금지). 필요 이미지 요청은 후속 총감독 경유.

### UI-03/04 — 바인딩과 입력

- Composition Bootstrapper가 Inspector의 기존 RulesetDefinition 참조로 RuleSet 생성, GameSession 조립 및 bound ActorPort 제공. Presentation은 GameSession 소유자나 BindSeat 권한을 갖지 않고 포트/불변 읽기 정보/필요 최소 표시 정의만 받는다. Domain/Application은 Unity 타입/UI 의존 금지. Presentation에서 RuleSet의 불변 정의를 표시용으로 읽거나 Composition이 투영; 같은 수치 별도 복제 금지. uGUI/TMP/InputSystem 외부 asmdef 참조는 실제 사용 시 최소 추가, 기존 내부 의존 그래프 유지.
- View/Presenter는 표시/입력 변환만 담당. 안정 ID 및 직렬화 참조, 필수 참조/중복 누락 확인. PublicChanged/PrivateChanged 시 최신 본인 ActiveTurnView 한 번 조회 및 재사용, 본인 차례엔 Preview, 그 외 확정 Public. UI 전환에서 명령 제출 금지. Update에서 매 프레임 Active/합법 후보 조회 금지. 구독 해제/재바인딩/씬 종료, 명령 제출 중 재입력 가드. 실패 결과 표시, 중복 클릭은 실제 토큰/권한 검사와 UI 가드로 처리. Confirm 가능 여부는 엔진 Check 등 동일 명령 경로, UI에서 독립 규칙 계산 금지.
- 실제 연결: 행동순서 선택(선택 후 Reset/Confirm), 21 지원 행동칸 배치, 원유/영향력 수량 구매, 차례 초기화·확정, 연구 기술 선택(허용 후보와 ChoiceId). 각 명령은 최신 바인딩 포트의 Match/Actor/Turn/Token 및 새 CommandId 사용. 기술 선택 중 다른 행동/구매/확정 잠금, Reset 접근은 유지(모달 내부 버튼 또는 허용된 제어). 기술 선택은 취소로 우회하지 않음. 구매 팝업은 열기/닫기 자체 무변경, 승인 수량만 Submit. 안건 진입 시 후속 미구현 안내 및 변경 입력 잠금, 정상 승리로 표시하지 않는다.
- PopupShell 재사용, 실제 저장된 행동순서/구매/기술 선택 UI와 모달 차단. 선택 목록만 동적 길이 프리팹 사용 가능. 안건/산업/유지비/결과 등 미지원 팝업은 이번에 빈 기능을 대량 제작하지 않으며 후속 연장 위치만 확보. 사용자 최종 UI 기획 및 상세 메뉴는 후속.

### UI-05/06 — 제한된 실행 및 권한

- 실제 AI 정책은 범위 밖. Editor 기술 검증용으로 Composition에 명시적 QA 수동 좌석 교대 모드 허용(임시 4인 로컬 핫시트, 실제 사용자 게임 모드 결정 아님). QA 모드에서는 확정 후에만 현재 행동 주체의 bound port로 Presenter를 재바인딩, 이전 포트 이벤트 해제/선택 UI 초기화. 미확정 중 임의 좌석 변경 및 타국 임시 상태 표시 금지. 일반 모드에서는 고정된 본인 포트만 연결하고 다른 차례 읽기 전용. QA 모드는 Editor/테스트 전용으로 제한하거나 정식 빌드에서 비활성; 실제 AI를 가장하는 자동 패스/행동 생성 금지. 이 도구를 위해 GameSession 내부 상태를 수정/공개하지 않는다.
- 모달 뒤 raycast/키보드 선택 차단, 비활성 패널에서 Submit 불가. UI에서 임의 상태 변경·별도 엔진·GameSession 공개 전역 인스턴스 금지. 초기 데이터/필수 참조 실패 시 설명 가능한 오류 표시 및 입력 잠금. P00-06의 엔진 버그 발견 시 총감독에게 보고하며 이번 UI 범위를 무단 확장하지 않는다.

### UI-07/08 — V2 검증 및 완료

- Codex 실제 Unity 컴파일 및 필수 자동화 테스트. Game 씬의 수동 Play/Inspector 조작 및 해상도 검증은 사용자 직접 실행 정책에 따라 총감독이 검증 지시서를 작성하고 사용자가 수행한다. 23칸 ID/참조/패널 전환 및 미표시 입력 차단, 메뉴 전환/팝업 열기·닫기 무변경, 실제 순서 선택→발전→구매/배치→Reset/Confirm, 필수 기술 선택/모달 뒤 차단 및 상대 차례 입력 잠금/안건 경계는 관련 대표 사례로 검증. 사용자가 실제 UI 버튼/참조를 통해 동작 확인(엔진 테스트만으로 대체 금지). 위험한 결합 부분에 최소 PlayMode 테스트, 기존 EditMode 최종 전체 1회(58개 유지), 기존 PlayMode 포함 관련 PlayMode 실행. 중복 테스트 대량 생성 금지.
- 사용자 직접 실제 저장/편집: 격리 복제 씬 또는 프리팹 인스턴스에서 대표 행동칸 위치·크기·Image.Source Image(기본 Unity 제공 Sprite 또는 null↔기본값) 변경 후 저장→Play→종료→재열기에도 보존 확인. 사용자 편집 덮어쓰기 없음; 검증용 변화만 원복, 원본 사용자 파일 보호. 총감독은 실제 최종 HEAD의 Hierarchy/Inspector/QA 진입 방식에 맞춘 체크리스트와 기대값을 작성한다. 사용자는 대표 Game View(1920×1080/1280×720)와 편집 지속성 관측 결과, 실패 화면/Console 오류를 필요한 최소 범위로 제출. Codex의 수동 화면 조작/캡처는 NOT RUN(사용자 검증 대기). 사용자 검증 전 G04 종결 및 병합 추천 금지. 상세 ZIP/전수 해시/Windows 일반 빌드는 기본 NOT RUN, 후속 V3 이월. G04 UI 기반 범위만, 전체 G05/G06 및 실제 완성 게임 미종결.
- 변경 허용: Scenes/Game.unity 및 관련 meta, Prefabs/UI, Presentation/Composition, 필요한 최소 Editor/테스트, 실제 사용 외부 asmdef 참조, 문서. 원래 Scene/설정/패키지/RuleSet 데이터·규칙 엔진 불변 기본. 실제 구현이 생긴 계층의 marker 제거 가능. 사용자 로컬 변경 보호/격리, 의미 있는 구현 단위별 commit/push, 최종 전체 회귀는 한 번. 독립 감사 및 사용자 승인 전 main 병합 금지. P00-08 선행 금지.

