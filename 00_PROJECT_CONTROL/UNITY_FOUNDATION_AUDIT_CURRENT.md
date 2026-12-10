# Unity 프레임워크 최종 감사 및 후속 구현 로드맵 — P00-11

2026-12-10 | 총감독 10 | **FOUNDATION STATIC AUDIT PASS / APPROVAL READY** (문서 전용 V0; 사용자 별도 병합 승인 전)
 
## 1. 감사 기준과 정본

- 저장소 `wonny0801/strategy-boardGame`. 감사 입력 main `33fa8e273f1e03b9db9cc8b026b96adeecafcf3d`, Git tree `a4d88988f6c0e4f7c1dd07868cfb6e3c839cdc80` (571 tracked blob, 잘림 없음). P00-10 종결 PR #46. P00-11은 이 입력의 Unity 트리를 변경하지 않는다.
- 규칙 유일 정본: [RULEBOOK v0.3](../01_RULES/RULEBOOK_V0_3.md), blob `458bb8bb82b5149948851bcfdba0545366cb2f91`. 과거 v0.2/Python/S20 수치·시험은 역사 자료이며 신규 Unity 합격 증거 또는 룰 근거가 아님. 보호 PR #17은 Open/Draft, HEAD `ef5fc6e82e4caf77f7ec6b659738279f50e5a708` 유지.
- [AGENTS.md](../AGENTS.md), [개발 원칙](../docs/UNITY_DEVELOPMENT/README.md), [아키텍처](../docs/UNITY_DEVELOPMENT/01_ARCHITECTURE.md), [UI 계약](../docs/UNITY_DEVELOPMENT/02_SCENE_UI.md), [검증 정책](../docs/UNITY_DEVELOPMENT/03_FOUNDATION_QUALITY_GATES.md), [CURRENT](CURRENT.md)가 운영 근거다. 사용자 승인 제약과 최신 개정 정책이 초기 역사 지시보다 우선한다.
- 총감독이 기술 설계·독립 감사·병합 승인을 관리하며, 기획/룰/밸런스/핵심 UX/에셋/유료 서비스/병합은 사용자 결정. Codex 실무 구현과 필수 자동 테스트, 사용자 직접 GUI 확인 분리. 사용자 승인 전 main 병합 금지.

## 2. 기반 단계 증거 원장

각 PR의 실제 Closed/Merged 상태 및 merge SHA를 GitHub에서 확인했다. 과거 실행 결과는 해당 단계에서 승인한 실무 보고/사용자 결과를 재사용한다. 이번 문서 감사에서 테스트나 바이너리를 새로 실행하지 않았다.

| 단계 | 종결 PR 및 main merge SHA | 수용 범위 |
|---|---|---|
| P00-01/02 | [#37](https://github.com/wonny0801/strategy-boardGame/pull/37) `200e36bb895291d99069b8d5131e8f269246778a` | 초기 Unity 환경, URP2D/Mono Windows, 설정 및 빈 씬 실행 |
| P00-03 | [#38](https://github.com/wonny0801/strategy-boardGame/pull/38) `7e165e96950c19d27fe8726efe93b921f8c9d34a` | 9 asmdef, EditMode2/PlayMode1, 당시 Runtime6/Editor·Test0 Windows 실행 |
| P00-04 | [#39](https://github.com/wonny0801/strategy-boardGame/pull/39) `b76a4f695bae7cc78c896b7f815f336d8023eb1d` | ARC-01~10 설계, V0 |
| P00-05 | [#40](https://github.com/wonny0801/strategy-boardGame/pull/40) `0744b985a5e284073ceea4837109cb05894c9571` | 48 SO, 불변 RuleSet, EditMode35/PlayMode1, 데이터 편집/당시 Player |
| P00-06 | [#41](https://github.com/wonny0801/strategy-boardGame/pull/41) `00697ebe19bf52988be4c0d581c0675e4d9597bf` | 1R 상태/명령/연구, EditMode58 |
| P00-07/R1 | [#42](https://github.com/wonny0801/strategy-boardGame/pull/42) `f541739f7873b375eaeedfcddc41bb0a9c567549` | 실제 Game 씬/트랙/3프리팹, EditMode58/PlayMode2 및 R1 관련1, 사용자14/14 |
| P00-08 | [#43](https://github.com/wonny0801/strategy-boardGame/pull/43) `10b64e580350e2d242c7797ee425fb1583b0027b` | VAL runner, fixture10/Quick1/Regression59+2 |
| P00-08U/07-R2 | [#44](https://github.com/wonny0801/strategy-boardGame/pull/44) `cbf97996b0564ceb3a4be848f5c2d593e3fef743` | Unity6.7/공유 clone/반응형 UI, Regression59+3, 당시 Windows Mono/사용자 검증 |
| P00-09 | [#45](https://github.com/wonny0801/strategy-boardGame/pull/45) `2117788a12f48ca786f5165051d41e80d09f72f8` | V0 성능 고려 구조, 실측 이월 |
| P00-10 | [#46](https://github.com/wonny0801/strategy-boardGame/pull/46) `33fa8e273f1e03b9db9cc8b026b96adeecafcf3d` | V2 Editor 통합, EditMode59/PlayMode4, 사용자4/4, 기본 Game 씬 |
| P00-11 | 현재 문서 PR | 기존 증거/정적 정합성, 사용자 병합 승인 대기 |

P00-01~10 승인 종결(10/11), P00-11 병합 승인 시 기반 작업 11/11 종결. 추가 U/R 작업은 기존 11개 분모에 더하지 않는다. **완성 게임 구현률을 뜻하지 않는다.**

## 3. 현재 기준선 및 독립 정적 확인

- Unity `6000.7.0f1 (ea2b73bb28cf)`, 공유 Windows clone `C:\Users\User\Documents\GitHub\strategy-boardGame` 및 `08_UnityProject`. 별도 Worktree/복사본은 사용자 승인 예외만. 사용자 변경 보호, 열린 Editor 충돌 시 저장 후 정상 종료 요청. URP17.7.0, uGUI/TMP2.7.0(uGUI 패키지 버전), InputSystem6.7.0, TestFramework1.9.0, Windows x64 Mono 유지. manifest 직접47/lock60, 모든 직접 버전·depth 및 lock 의존 키 일치.
- 실제 9 asmdef(런타임6/Editor1/Test2). Domain/Application/AI의 noEngineReferences=true, 9개 모두 autoReferenced=false/overrideReferences=true/allowUnsafeCode=false. 승인 의존 방향 유지. 이전 실제 Player의 프로젝트 Runtime6/Editor·Test0은 PR44 당시 증거.
- 48 SO = root1 + Action23 + Technology13 + Agenda6 + Industry5. PR40 승인 tree 대비 Data 파일과 meta 모두 동일. 기준 RuleSet content hash는 P00-05 승인 `ea463c1f65000c5a7cc6be0bc9ab98d6018b9dcfeede297105eca075bae96a9f` (이번 신규 런타임 계산 아님). 실제 정의→불변 RuleSet 변환/구조 검증 유지.
- 실제 `Assets/_Game/Scenes/Game.unity`와 `Prefabs/UI/{ActionSlot,PlayerProfile,PopupShell}.prefab`. MainCanvas/PopupCanvas 기준 1920×1080 Expand, 네 모서리 프로필, Action Area, 일반20/특수3 동일 영역, 연구/산업 트랙, 모달 입력 차단, Inspector 편집. PR44 승인 Unity tree 이후 변경은 `GameScreenFlowTests.cs`와 `EditorBuildSettings.asset` 2개뿐. Game 빌드 index0, SampleScene 비활성/원본 및 GUID 유지.
- 순수 C# `GameSession`의 확정(C)/기준(B)/임시(W), ActorPort의 Check/Submit, 명령 ID/턴/토큰/주체/스레드 검증, 깊은 복사, 공개/본인 임시 투영, 연구 효과 연쇄, UI 이벤트 기반 갱신 및 명시적 Composition. 현재 Phase는 OrderSelection/Development/AgendaBoundary, 공개 Round는 1 고정. 새 게임은 seed19, A/B/C/D, Editor Manual Seats 활성, localSeat0. AI 어셈블리는 표식 단계. 일반 Player는 고정 A 포트이므로 최초 C 차례에서 대기하는 알려진 제한; 가짜 AI/자동 패스 추가 금지.
- VAL 명령(저장소 루트 PowerShell): `& ./08_UnityProject/Tools/Validation/Invoke-UnityTests.ps1 -Mode Quick -Platform EditMode -TestFilter <관련테스트>` 또는 `-Mode Regression`. XML/log/summary를 ignored TestResults에 저장. 기존 테스트 삭제/약화 금지. 실제 실행 0개/누락 결과를 PASS 금지.
- 최종 V2 실행 보고: PR46, Unity6.7, EditMode59/59 + PlayMode4/4, 실패·스킵·미완료0. 사용자 재진입/초기화/버튼/Console 4/4 PASS. 원본 P00-10 XML 및 로컬 바이너리는 총감독 직접 미열람. 실행 시작 dirty HEAD와 새 테스트·설정 일치 보고는 수용했으나 전체 로컬 작업 트리의 독립 동일성 검증은 아님. 신규 Unity 실행/빌드/성능 수치를 이번 감사에서 생성하지 않음.

| 기반 게이트 | 판정 및 제한 |
|---|---|
| G01 | PASS — 승인 정본/권한/범위 및 버전 |
| G02 | PASS — 승인 구성, 기존 컴파일 및 어셈블리 증거 |
| G03 | PASS (P00 범위) — 규칙 데이터/기본 상태/공통 명령 및 기존 EditMode; 전체 규칙 실행 미완 |
| G04 | PASS (P00 범위) — 실제 UI/Inspector/반응형 사용자 검증; 최종 디자인 미완 |
| G05 | PASS (P00 범위) — 1R 최소 통합, Reset/Confirm/공개 상태, 동일 명령 경로; 실제 AI 미구현 |
| G06 | PASS (개정 P00 범위) — Editor 진입/재진입/감사 및 이전 승인 Player 증거. 신규 Player/성능 검증은 사용자 승인 이월. 최종 제품 G06 전체 합격 선언 아님 |

## 4. 현재 기능 경계 및 이월 원장

| 영역 | 현재 상태 | 후속 |
|---|---|---|
| 시작·준비·차례 | 1R 순서 선택/생산/일꾼/적립금, 트랜잭션, 공통 권한 | 2~6R 순서 우선권/전이 및 종료 |
| 발전·자원·연구 | 21개 비특수 행동, 거래소 구매, 연구/타일 연쇄, 1R 발전 종료 | S01/S02 예약/발동, 0일꾼 예약국 차례, 전체 단계의 구매 권한 |
| 군사 | 행동 군사력/기술 효과 기반 | 유지비 선택, 순위 VP, 군사 즉시 승리 및 순위 |
| 정치 | 지지율/정기 생산 제한/정치 행동 | 의장, 영향력, 더미·투표·안건 효과 및 의무 연구 |
| 산업·정산·승리 | 데이터 정의 및 UI 표시 기반만 | 산업 실행/패스/할인, 적립금/지지율/회수, 반복·정상 및 군사 종료 |
| AI·플레이 | 동일 입력 계약 검증, Editor 수동 4좌석 QA | 실제 AI3 및 인간1, 사용자 국가 선택, 정보 경계·취소·진행 |
| UX | 임시 영문 기능 UI, 트랙/팝업, Inspector 편집 | 전체 단계 UI, 결과 화면, 한국어 표시/최종 UX·아트 |
| 제품 검증 | 이전 승인 Player + 최근 Editor 기준선 | 최신 완성 기능의 Windows 빌드, 실제 통합 플레이, 성능/밸런스 |

미실시 신규 Windows 빌드/Player, 전체 빌드 해시, 상세 Profiler/성능: **NOT RUN — DEFERRED BY USER**. P00-11에서 재요구하지 않는다. 로컬 미커밋 사용자 카메라/설정 등은 원격 정본으로 간주하지 않으며 차후 착수 때 확인·보호. 정식 아트, 온라인/Steam 연동, 로비·모드 선택, 미션/비대칭 국가는 이번 인간1+AI3 프로토타입의 범위 밖이다.

## 5. 후속 구현 로드맵 (총감독 기술적 작업 순서)

아래는 기존 P01~P06 개발 순서를 의존 관계에 맞춰 구체화한 기술 계획이다. 룰북 수치·UX·범위를 변경하지 않는다. 개별 작업의 설계/브랜치/테스트는 다음 총감독이 실제 정본을 확인하고 시작하며, 사용자 병합 승인 전 P01 착수 금지.

| 작업 | 범위 및 우선 검증 |
|---|---|
| P01-01 군사 유지비 공통 계산 및 종료 기반 | §7.1/§7.3/§10.3~4. 일반 유지비/즉시 승리의 동일 비용 계산, 부족분/골드·적립금, 선택/Reset/Confirm 및 종료 상태 계약. 실제 정산 전이는 후속 P01-05, 종료 전체 구현은 P01-06. 필요한 만큼만 구현. 경계값·비용 원자성 검사. |
| P01-02 특수 행동 및 거래소 소유권 | §4.4/§5.4/§7.3. S01/S02 예약·발동 별개, 발동 가능 재검사, 0일꾼 예약국 차례 및 발전 종료, 영구 폐쇄·소유권·15VP, S02 예정과 Reset/Confirm/즉시 종료. 공통 유지비 사용. 예약·폐쇄·지급·종료 경계 검사. |
| P01-03 안건 단계 | §8.2~4. 의장/영향력 1회, 비복원 안건 공개, 고정 좌석 투표(0표/변경/구매/공개 확정), 동률 무효, 모든 카드 실제 효과, AG04 의무 연구·연쇄 및 국가별 Reset. 기존 연구 처리와 선택 계약 재사용. |
| P01-04 산업 단계 | §9. 순차 발전/명시 패스/구매 전후, T2-01+AG06 할인, 1R1회, 자원·생산력·VP 원자성 및 Reset. |
| P01-05 라운드 정산 | §5.3/§7.1~2/§10.1. 현재 행동순서 유지비 선택/자동, 군사 순위 동률, 적립금 지급/이월/폭동, 지지율 감소, 일꾼·영향력 회수 및 영구 상태 보존. |
| P01-06 2~6R 및 게임 종료 | §2/§3.2/§10.2~4. 라운드 상태/후속 순서 우선권, 초기 1R 로직 재사용, 6R 정상 정산 및 연구VP, 정상/군사 순위·잔액 소멸·종료 잠금. P01-02의 즉시 종료와 일관되게 연결, 중복 지급/7R/종료 후 변경 방지. |
| P01-07 규칙 엔진 통합 | 4국 실제 6R 정상·군사 종료를 결정론적 테스트 입력으로 검증, 합법 후보/공개 정보/원자성/보상 1회. 전체 룰북 §1~10 추적, V2 Editor/순수 엔진 증거. 정식 AI 아직 아님. |
| P02 AI 정책 및 인간1+AI3 | 관찰자 입력/합법 후보/공통 Submit 기반, 모든 단계와 필수 선택 지원, 진행 불능·취소·오래된 명령 방지. 균형 판단은 실제 대전/사용자 테스트 후. |
| P03 인게임 UX·프리팹 | 사용자 국가 선택, 안건/산업/유지비/특수/결과 등 필요한 실제 씬과 Inspector 편집 UI, 한국어 표시·정보 공개 경계. 핵심 UX와 에셋 사용자 승인. 필요한 기능 UI는 P01 단계와 병행 가능. |
| P04 전체 통합 | 실제 인간1+AI3 전 라운드, 종료/재시작, 기능 회귀 및 성능 실측/필요 개선. 임시 에셋 성능과 정식 에셋 성능 구분. |
| P05 Windows 빌드·독립 감사 | 실제 Game 플레이 가능한 빌드, 코드/데이터/빌드 입력, 실제 종료·권한·로그 및 성능 증거. 이전 PR44 빌드를 최신 제품 검증으로 대체하지 않음. |
| P06 인간 플레이테스트 | 사용자의 실제 플레이/밸런스/재미/UX/소요시간, 발견된 문제와 기획 조정 별도 승인. |

### P01 첫 작업의 착수 원칙

P01-01은 새 총감독이 실제 Domain/Development/Research/RuleDefinitions/RuleSet, Application/GameSession/MatchViews와 §7/§10을 대조한 뒤 유지비 공통 계약을 설계한다. S02에서 사용할 전액 충당 검사와 일반 정산의 선택·감소 계산이 일치해야 한다. 아직 산업/안건/AI/6R을 함께 구현하거나 임시 승리 규칙을 만들지 않는다. 기존 기술 효과 및 수치 원본을 재사용하고, 가변 엔진 상태를 UI/AI에 노출하지 않는다. 단계별 V2 위험 검증, 관련 테스트 및 최종 회귀를 사용한다. 별도 Windows 빌드는 해당 위험/통합 마일스톤에만.

## 6. 운영 및 종결 조건

- Codex 기본 Sol Medium/Standard, 관련 소스만 읽고 중복 분석/대량 테스트/불필요한 전체 로그 출력 금지. 총감독 설계·정적 검증, Codex 구현·필수 실행 검증, 사용자가 대표 UI 조작. GitHub Actions 기본 미사용.
- V0 문서/정적, V1 국소 코드, V2 핵심 기능/Editor 통합, V3 마일스톤/환경/배포. 신규 빌드는 실제 필요성 및 사용자 승인 이월 정책 고려. 상세 성능 실측은 기능 구현 완료 후 통합 단계, 정식 에셋/출시 재검증. 명백한 문제만 조기 선별 대응. 테스트 삭제/약화·미실시 PASS 금지.
- 실제 고정 UI는 씬/프리팹/Inspector, 역할별 Anchor/Pivot 및 Expand 유지. 런타임 강제 배치/이미지 생성 금지. 직접 참조 및 단일 SO 데이터 원본, 런타임 불변 규칙. 새로운 라이브러리/Addressables/캐시/풀링은 실제 필요성 확인 후.
- P00-11은 위 감사/문서만 변경하며 소스/씬/데이터/프로젝트 설정/과거 역사 자료 보호. SLICE-03의 실제 테스트 소속 `ResearchBoundaryTests` 오기 정정, R2 및 최신 이월 정책이 과거 UI/빌드 지시보다 우선하도록 연결. 별도 Codex/Unity/사용자 GUI 검증 없음.
- 별도 Draft PR에서 문서 diff와 링크/기준 SHA 확인, 사용자 명시적 병합 승인 후 실제 main/tree/보호 PR 검증. 인수인계의 기준 SHA는 P00-11 실제 병합 SHA로 갱신한다. 세션용 복사 프롬프트 자체는 채팅으로 전달(기존 Git 정책). 
