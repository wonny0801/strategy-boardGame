# AGENTS.md — 공통 개발 규약

이 저장소의 모든 AI 실무 작업에 적용한다. 작업 지시 범위 및 사용자 확정 사항을 준수한다. 기존 역사 자료에 Unity 신규 규칙을 소급 적용하지 않는다.

## 정본과 범위
- 현행 상태: [CURRENT](00_PROJECT_CONTROL/CURRENT.md). 신규 Unity 규칙 정본: [RULEBOOK v0.3](01_RULES/RULEBOOK_V0_3.md). 과거 Python/S20과 충돌하면 신규 Unity에는 승인 룰북을 적용한다.
- [Unity 개발 원칙](docs/UNITY_DEVELOPMENT/README.md), [초기 설정/검증](docs/UNITY_DEVELOPMENT/03_FOUNDATION_QUALITY_GATES.md), [아키텍처](docs/UNITY_DEVELOPMENT/01_ARCHITECTURE.md), [UI 계약](docs/UNITY_DEVELOPMENT/02_SCENE_UI.md), [Git 정책](docs/GITHUB_WORKFLOW_POLICY.md)을 작업 관련 범위에서 읽는다.
- Unity 개발 영역은 08_UnityProject/. Unity 6000.7.0f1 LTS (ea2b73bb28cf), URP 2D, uGUI/TMP, Input System, Windows x64 Mono(출시 포함). 승인 없이 버전·규칙·범위 변경 금지.

- 사용자 확정(2026-12-10): `C:\Users\User\Documents\GitHub\strategy-boardGame`을 단일 개발 작업 공간으로 사용한다. 사용자와 Codex는 이 클론의 `08_UnityProject`를 공유하고, 작업별 Git 브랜치와 PR을 유지한다. 작업 전 미커밋·미추적 변경을 확인하고 보호한다. Unity가 열린 상태에서 충돌 가능한 변경이나 자동 검증이 필요하면 사용자에게 저장 후 정상 종료를 요청한다. 별도 Worktree 또는 프로젝트 복사본은 사용자 별도 승인 시에만 생성한다.

## 의사결정 권한
- 사용자 지시(2026-12-08): 기획 아닌 기술적 개발 결정은 총감독 위임. 총감독이 구현 방식/구조/테스트/작업 분할을 확정하고 실무자는 따른다. 기존 사용자 확정 제약, 게임 규칙·밸런스·핵심 UX·에셋, 유료 서비스 및 main 병합은 별도 사용자 승인 유지. 충돌 시 총감독에게 보고.

## 구현 계약
- SOLID, 책임 및 asmdef 경계, 순수 C# Domain(향후 구성), UI/AI와 규칙 분리. 인간·AI 동일 명령/합법성 경로. 과도한 추상화, 전역 Singleton, 임시 기능 누적 금지.
- 수치는 단일 정의 자산으로 Inspector 편집 가능하게 하고 런타임 상태와 분리. 차례 초기화/확정 및 공개 정보 경계 유지.
- 고정 UI는 실제 Scene/Prefab/Hierarchy에 저장. Inspector로 위치·크기·이미지·참조 수정 가능. 런타임 화면 전체 생성 및 사용자 편집 덮어쓰기 금지.
- 이미지/Texture/Sprite를 코드로 직접 생성하지 않는다. Source Image와 상태별 이미지 참조를 Inspector에서 지정. 에셋 필요 시 사용자에게 용도·크기·형식·수량 요청, 준비 전 빈 참조 또는 Unity 기본 UI 사용. 사용자 제공 에셋 및 라이선스 보호.
- 이벤트 기반 갱신, 측정 중심 최적화. 미사용 기능/외부 서비스 선행 구현 금지. Addressables 초기 미도입.

## 검증·Git·사용량
- 실무 기본 Sol Medium / Standard, 정형 변경은 낮은 추론, 복합 오류에만 Sol High 또는 필요시 Astra. 총감독의 설계 및 정적 감사를 실무에서 반복하지 않는다.
- 최신 main, 작업 브랜치, 로컬 변경 및 보호 PR #17 확인. 작업별 독립 브랜치, 논리적 커밋, PR, 총감독 감사 및 사용자 승인 후 병합. main 직접 수정, force-push, 사용자 변경 삭제, 역사 자료 덮어쓰기 금지.
- 사용자 승인(2026-12-09): Codex는 구현 및 필수 위험 실행 검증에 집중. ChatGPT 총감독은 설계/정적 검증/룰북·Git·코드 감사. [V0~V3 검증 효율화 정책](docs/UNITY_DEVELOPMENT/03_FOUNDATION_QUALITY_GATES.md#unity-검증-효율화-정책--사용자-승인-2026-12-09)을 적용한다. 이전 지시의 반복 빌드/상세 증거 요구는 이 정책으로 대체. PASS/FAIL/SKIP/BLOCKED/NOT RUN 구분. 실제 실행하지 않은 결과 PASS 금지. 로그/빌드/비밀 미커밋, Actions 최소화.
- 사용자 확정(2026-12-09): Unity 수동 GUI/Inspector/해상도/실제 플레이 검증은 총감독이 실제 구현을 검토해 상세 방법·체크리스트를 작성하고 사용자가 직접 실행·보고한다. Codex는 구현/컴파일/필수 위험 자동화만 수행하며 수동 GUI 검증과 사용자용 검증 지시서 작성을 반복하지 않는다. [사용자 직접 실행 검증 정책](docs/UNITY_DEVELOPMENT/03_FOUNDATION_QUALITY_GATES.md) 적용. 필수 사용자 결과 전 감사 종결/병합 추천 금지.
- 관련 파일만 선별 열람, 승인 설계 재설계 금지, 관련 로그 구간 우선, 최소 diff, 불필요한 반복 검사/리팩터링 금지. 사용량 절약을 이유로 필수 검증 생략 금지.
- 의미 있는 구현 단위마다 기존 Draft PR에 commit/push 및 간략한 진행 기록. 미완료 시 WIP/검증 상태 표시. 사용자 변경/비밀 포함 금지, 원격 변경 시 비파괴 통합. 보고는 범위·실제 실행 명령/집계·변경 경로·기준/최종 SHA·PR·미결/차단·롤백만 간결하게. 원본 로그/XML은 보관하고 필요한 부분만 제출. 상세 ZIP/전수 해시/반복 빌드는 V3 또는 감사상 필요할 때만.
