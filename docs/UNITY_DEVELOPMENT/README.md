# Unity 개발 원칙

2026-12-08 | 사용자 승인 공통 개발 지침. P00 기반 감사 및 최신 이월 정책은 현행 인계 문서 참조(2026-12-10).

## 목적 및 우선순위

이번 버전은 인간 1명 + AI 3명이 실제 출시 게임과 유사한 인게임 UX로 플레이하는 Windows 프로토타입이다. 그림 품질은 임시 수준으로 허용하되 UI 배치·정보 표시·조작·전체 라운드 진행의 완성도를 확보한다. 로비/모드 선택/온라인/Steam 연동/미션/비대칭 국가는 이번 구현 범위 밖이다. 기존 Python/S20 웹 및 검증 자료는 삭제하지 않는다.

사용자가 지시한 필수 방향: SOLID, 단일 책임, 쉬운 규칙 변경과 확장, 실제 Unity 씬/Hierarchy/Inspector에서 편집할 수 있는 UI, 초기 구조 설계와 메모리/최적화 고려. 사용자 확정 UI 방식(2026-12-08): 기존 분야별 행동 메뉴를 일반 행동(20칸, 기본 화면)과 특수 행동(3칸: S01/S02/A04) 두 메뉴로 대체하고 동일 행동판 영역에서 전환. 전체 23칸 동시 표시는 이전 검토안으로 대체한다. A04의 룰북상 무제한 행동 유형은 그대로 유지한다. 나머지 세부 설계는 검토안이며 사용자 승인 전 개발 확정 사항이 아니다.

사용자 확정 개발 환경: Unity 6.7 LTS, Windows 로컬 Codex 앱에서 실제 프로젝트 수정·Editor 실행·컴파일·검증. 일반 ChatGPT 총감독은 작업 지시·독립 감사·승인 관리, GitHub는 정본/버전 관리에 사용한다. 정확한 Editor는 6000.7.0f1 (ea2b73bb28cf), 프로젝트는 `C:\Users\User\Documents\GitHub\strategy-boardGame\08_UnityProject`다. 사용자와 Codex는 기존 GitHub 클론 한 곳을 공유하며 작업별 Git 브랜치와 PR을 유지한다. 작업 전 사용자 변경을 확인하고 보호한다. 별도 Worktree 또는 프로젝트 복사본 생성은 사용자 별도 승인 시에만 허용한다. 현행 버전 전환 기준은 [P00-08U UPG-01~06](03_FOUNDATION_QUALITY_GATES.md#p00-08u--unity-67-lts-전환-2026-12-10)을 따르며, P00-02 당시 SET-01~08 확정 사항은 [초기 설정 및 품질 기준](03_FOUNDATION_QUALITY_GATES.md#p00-02--사용자-확정-초기-설정-2026-12-08)을 참조한다.

게임 규칙은 사용자 승인 최신 룰북이 유일한 규칙 근거다. PR #34 병합 기준 main `73d0413cf13ead87430c3f7511d764efb56c17fb`, [RULEBOOK v0.3](../../01_RULES/RULEBOOK_V0_3.md) blob `458bb8bb82b5149948851bcfdba0545366cb2f91`을 기준으로 삼는다. 이 지침은 룰북 수치나 게임 규칙을 변경하지 않는다.

## 문서

- [01_ARCHITECTURE.md](01_ARCHITECTURE.md): SOLID, 의존성, 게임 상태, 데이터, AI, 확장.
- [02_SCENE_UI.md](02_SCENE_UI.md): 씬/프리팹/Inspector 편집, 화면 및 입력 계약.
- [03_FOUNDATION_QUALITY_GATES.md](03_FOUNDATION_QUALITY_GATES.md): 프로젝트 기반 설정, 측정 중심 최적화, 검증/작업 순서.

- [Unity 기반 최종 감사 및 후속 구현 로드맵](../../00_PROJECT_CONTROL/UNITY_FOUNDATION_AUDIT_CURRENT.md): P00-11 기준선·기능 범위·이월 검증·P01~P06 작업 순서.

## 적용 원칙

- UI는 이벤트로 필요한 영역만 갱신하고, 상태 계산은 명령·차례 단위로 수행한다. 데이터·규칙의 Unity 독립성, 구독과 객체 수명, Inspector 편집 및 에셋 직접 참조를 유지한다. 최적화 판단은 핵심 기능 구현 후 통합 실측을 근거로 한다. [P00-09 구조 점검 및 개발 원칙](03_FOUNDATION_QUALITY_GATES.md#p00-09-정적-구조-점검)

- 현행 Game UI의 역할별 Anchor/Pivot, 부모 영역, Canvas Scaler Expand 및 다중 화면 비율 검증 기준은 [P00-07-R2 UI 계약](02_SCENE_UI.md#p00-07-r2--반응형-game-ui-2026-12-10)을 따른다.

- 작업 세션은 먼저 이 폴더의 승인 버전과 최신 룰북을 확인하고 변경 범위·테스트·완료 증거를 정의한다.
- 신규 기능은 기존 규칙 엔진과 UI의 책임 경계를 유지한다. 예외적인 구조 변경은 근거와 영향, 대안을 기록하고 승인받는다.
- 코드가 생성한 화면을 런타임에서 보여주기만 하는 구현은 고정 UI의 완료로 인정하지 않는다.
- 사용자 직접 변경 시험(씬 위치, 프리팹 이미지, 데이터 수치 등)과 새 규칙의 회귀 검증을 통과해야 기반 작업을 승인한다.
- P00에서 승인된 실제 폴더/어셈블리/데이터/씬/UI를 기반으로 기능을 확장한다. 최종 UX와 아트는 후속 사용자 승인 사항이며, 기존 후보안이 최신 R2·SLICE·감사 기준과 충돌하면 최신 승인 기준을 적용한다.

참고: [Unity 6 지원 정책](https://unity.com/releases/unity-6/support), [Unity uGUI 성능 지침](https://unity.com/how-to/unity-ui-optimization-tips), [Unity Test Framework](https://docs.unity3d.com/kr/current/Manual/com.unity.test-framework.html).
