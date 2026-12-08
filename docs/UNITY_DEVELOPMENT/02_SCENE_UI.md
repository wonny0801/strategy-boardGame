# 02 — 실제 Unity 씬 및 UI 제작 계약

상태: 검토안. 사용자 요구인 실제 Hierarchy/Inspector 편집 가능성은 필수.

## 화면 방향

첨부 기획서 예시의 4개 모서리 국가 프로필, 상단 R/행동순서, 좌측 거래소, 중앙 행동판, 우측 연구/산업, 좌하단 메뉴 구성을 유지 후보로 삼는다. 분야별 행동 전환 메뉴는 제거. 추천은 일반 행동 20개(5열×4행 후보) 상시 표시 + S01/S02 특수 행동 및 A04 무제한 칸 별도 상시 표시. 23개 모두 현재 화면에서 볼 수 있어야 한다. 분야는 아이콘·색·영역으로 구분하며 색상만으로 상태를 전달하지 않는다. 실제 크기·배치·해상도 지원 범위는 UI 검토에서 확정.

고정 행동칸에는 행동 이름/아이콘, 일꾼 1~2기, 비용/보상, 점유국 및 활성/불가 이유를 표시. 4개 프로필에는 자원/생산력/지지율/군사력/VP/일꾼 등 승인 공개정보를 적절히 분배한다. 연구 0~20, 기술 획득 위치 및 13종 타일의 선점 상태, 산업 0~5 위치/비용/보상, 거래소 누적금 및 구매, 현재 단계/차례/순서, 차례 초기화/확정. 기술 선택, 투표, 산업, 유지비, 순서 선택, 결과, 상세 정보/기록은 팝업 또는 패널로 구성. 차례 중 필수 선택/승리 예정/상대 진행 중 입력 잠금은 엔진 상태에 따라 표시.

## 씬/프리팹 편집 계약

추천 uGUI + TextMeshPro. 고정 UI는 Edit Mode에서 실제 Hierarchy의 GameObject/RectTransform/Canvas와 저장된 .unity/.prefab으로 존재해야 한다. 사용자는 Play 없이 Scene View, Inspector, Prefab Mode에서 위치, 크기, 이미지, 폰트, 앵커, 계층, 정렬, 레이아웃 그룹, 버튼 설정, 자식 구조를 확인·수정·저장할 수 있어야 한다.

- 고정 화면을 Awake/Start/Update에서 AddComponent/Instantiate로 통째로 조립하거나 C# 좌표/크기 상수로 덮어쓰지 않는다.
- Editor 도구로 초기 반복 프리팹 인스턴스를 생성하는 것은 가능하나, 실제 씬에 저장하고 재생 없이 편집 가능해야 한다. 사용자 수정 내용을 자동 재생성으로 덮어쓰지 않는다. 생성 작업은 명시적 메뉴/승인, Undo, 대상 범위, 멱등성, 변경 diff 검증.
- 고정 영역: 네 프로필, 20개 일반 행동칸 및 3개 별도 행동칸, 연구/산업 트랙, 거래소, 상단·하단 HUD, 핵심 팝업 프리팹. 동적으로 변하는 텍스트/색/점유 토큰/표시 여부/버튼 활성 상태만 코드에서 바인딩.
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
    ActionBoard
      GeneralActions
        A01 ... C04 (20개 명시적 인스턴스)
      SpecialActions
        S01
        S02
      UnlimitedAction
        A04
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

사용자가 Editor에서 행동칸 하나의 위치·크기·스프라이트를 변경하고 씬 저장 → Play → 종료 → 재열기에도 변경이 남으며 코드 수정 없이 적용되어야 한다. 프로필/팝업 프리팹 수정도 동일. 23개 ID 참조와 중복/누락 없음, 필수 팝업 내용/비용/활성 사유가 실제 룰과 일치. 기본 클릭으로 모든 단계 및 선택을 완료, 초기화/확정과 오류 안내 명확, 모달 뒤 클릭 차단, 포커스/키보드/해상도 겹침 및 텍스트 잘림 검사. 화면 스크린샷과 실제 Unity 씬/Prefab 변경 증거 제출. 임시 이미지라도 정보 전달 및 조작 편의성을 완료 기준으로 삼는다.
