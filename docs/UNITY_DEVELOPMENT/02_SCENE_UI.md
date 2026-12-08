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

## UI 수용 기준

사용자가 Editor에서 행동칸 하나의 위치·크기·스프라이트를 변경하고 씬 저장 → Play → 종료 → 재열기에도 변경이 남으며 코드 수정 없이 적용되어야 한다. 프로필/팝업 프리팹 수정도 동일. 23개 ID 참조와 중복/누락 없음(일반 20개, 특수 메뉴 3개), 두 메뉴/패널의 상호 전환 및 미표시 패널의 입력 차단, 미표시 특수칸의 상태·발동 조건 유지, A04 접근성, 메뉴 전환에 따른 게임 상태 불변을 검증한다. 필수 팝업 내용/비용/활성 사유가 실제 룰과 일치. 기본 클릭으로 모든 단계 및 선택을 완료, 초기화/확정과 오류 안내 명확, 모달 뒤 클릭 차단, 포커스/키보드/해상도 겹침 및 텍스트 잘림 검사. 화면 스크린샷과 실제 Unity 씬/Prefab 변경 증거 제출. 임시 이미지라도 정보 전달 및 조작 편의성을 완료 기준으로 삼는다.

## SET-02 / SET-06 — 사용자 확정 이미지 제작 및 관리 규약 (2026-12-08)

- UI는 uGUI + TextMeshPro로 확정. 고정 이미지의 Unity Image 컴포넌트 Source Image를 Inspector에서 지정/교체할 수 있어야 한다. 상태별 이미지 참조도 Inspector에서 지정한다. 위치·크기·색상·투명도 및 프리팹 편집 가능.
- C# 코드로 이미지, Texture2D, Sprite 등 UI 에셋을 직접 생성하거나 사용자 지정 이미지를 자동 덮어쓰지 않는다. 필요한 이미지 에셋은 총감독을 통해 사용자에게 용도·권장 크기·파일 형식·수량을 명시하여 요청한다. 준비 전에는 빈 참조 또는 Unity 기본 UI 요소로 구조/기능을 검증한다. 임의 제작·대체 에셋 도입 금지.
- Sprite (2D and UI) 임포트, 공용 원본 재사용, GUID 및 .meta 보존, 외부 에셋 출처/상업적 이용 라이선스 기록. 압축/Atlas는 실제 에셋 확인 후 검토. Addressables 초기 미도입. 규칙 ID와 표시 리소스 분리, 경로 하드코딩 금지.
