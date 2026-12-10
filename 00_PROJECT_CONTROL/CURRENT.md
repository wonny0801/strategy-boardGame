# CURRENT — P00-11 Unity 기반 최종 감사 (2026-12-10)

- PR #46 종결: 승인 main `33fa8e273f1e03b9db9cc8b026b96adeecafcf3d`, 감사 HEAD `f0ebf04fa183a5aa5bd5a013537d842a06e3fb52`, 전체 tree 일치. [종결 기록](https://github.com/wonny0801/strategy-boardGame/pull/46#issuecomment-7572758488). P00 10/11 승인 종결, Regression59+4 및 사용자4/4 수용.
- P00-11 총감독 V0 정적 감사 완료: [Unity 기반 최종 감사 및 후속 구현 로드맵](UNITY_FOUNDATION_AUDIT_CURRENT.md). 승인 PR37~46 병합 확인, 48 SO 및 9 asmdef/3 UI 프리팹, 룰북 blob, 패키지 manifest/lock, 기본 Game 씬 및 기존 검증 증거 확인. 문서 정합성 보완 및 구현/이월 범위 명시. **APPROVAL READY**, 별도 사용자 병합 승인 대기. 신규 Unity 실행/테스트/빌드/성능 NOT RUN; 기존 증거 재사용.
- 사용자 승인에 따라 최신 Windows Player/상세 성능 검증은 실제 기능 구현 후 통합 단계로 이월. P00-11 병합 후 P00 11/11 기반 종결, 전체 게임 완성 아님. 후속 P01-01 군사 유지비 공통 계산 및 종료 기반(로드맵 기술 순서, 세부 구현 설계는 다음 총감독). P01 미착수.
- 룰북 v0.3, 단일 로컬 clone 및 보호 PR #17 유지. 실무 구현/총감독 독립 감사/사용자 승인 전 main 병합 금지. 역사 자료 변경 없음.

---

# CURRENT — P00-10 최소 수직 슬라이스 통합 검증 (2026-12-10)

- PR #45 종결: 승인 main `2117788a12f48ca786f5165051d41e80d09f72f8`, 감사 HEAD `2ae974be0fde3c93d828cac534c6c8b7056f30e1`, 전체 tree 일치. [종결 기록](https://github.com/wonny0801/strategy-boardGame/pull/45#issuecomment-7572306676). P00 9/11 완료. V0 성능 고려 구조 설계, 실제 성능 검증 기능 구현 후 이월.
- P00-10 [SLICE-01~07](../docs/UNITY_DEVELOPMENT/03_FOUNDATION_QUALITY_GATES.md): 사용자 범위 축소 승인. V2 Editor 최소 기능 통합, 기존 데이터/엔진/UI 및 증거 재사용, 필요한 씬 재진입 검사와 기본 Game 빌드 씬 설정만 보완. localSeat0/seed19 및 Editor Manual Seats 유지, 실제 AI 및 전체 게임 후속. Regression 1회, 사용자 대표 Editor 검증. 신규 Windows 빌드/Player 실행/전체 빌드 해시/상세 성능 NOT RUN — DEFERRED BY USER, P00-11에서 반복 요구하지 않음. Game.unity를 기본 활성 빌드 씬으로 지정하고 SampleScene을 비활성으로 유지했다. 씬 언로드·재진입 후 초기 자원/행동순서 및 버튼 동작을 확인하는 PlayMode 사례를 추가했다. Unity 6000.7.0f1 임포트·컴파일 및 Regression 1회 PASS. EditMode 59/59, PlayMode 4/4, 실패·스킵·미완료 0. [Draft PR #46](https://github.com/wonny0801/strategy-boardGame/pull/46) 사용자 대표 Editor 검증 및 독립 감사 대기.
- 기존 공유 clone 및 사용자 변경 보호, 별도 Worktree 승인 필요. 보호 PR #17/룰북 유지. 독립 감사/사용자 승인 전 main 병합 금지.

---

# CURRENT — P00-09 성능 고려 구조 설계 및 정적 점검 (2026-12-10)

- PR #44 종결: 승인 main `cbf97996b0564ceb3a4be848f5c2d593e3fef743`, 감사 HEAD `fdfdb536ceff76fb11cc79f022582c40bf22f485`, 전체 tree 일치. [종결 기록](https://github.com/wonny0801/strategy-boardGame/pull/44#issuecomment-7571914544). Unity 6000.7.0f1 전환, 단일 로컬 clone 및 반응형 UI 적용. R2 실행 요약 59 EditMode/3 PlayMode/Windows 빌드, 사용자 7개 해상도 및 기능/Inspector/Player 검증 수용. 원본 XML/바이너리 직접 미열람. P00 8/11 종결.
- P00-09 [PERF-01~07](../docs/UNITY_DEVELOPMENT/03_FOUNDATION_QUALITY_GATES.md): 사용자 범위 축소 승인. V0 정적 점검/구조 설계 기본, 실제 코드 수정 시 V1/V2. Profiler/Development Build/상세 성능/해시/사용자 성능 검증은 기능 구현 후 통합 검증으로 이월(NOT RUN — DEFERRED BY USER). 측정 전 무근거 최적화 금지, 직접 참조 유지. 공유 클론에서 V0 정적 점검 완료. 이벤트 기반 UI, 상태 복제·합법성, 구독 수명, Canvas·직접 참조 및 순수 C# 경계를 유지한다. UI 갱신 범위, 후보별 복제, 명령 이력 및 AI 탐색 비용을 후속 실측 후보로 기록했다. [구조 점검 결과](../docs/UNITY_DEVELOPMENT/03_FOUNDATION_QUALITY_GATES.md#p00-09-정적-구조-점검). [Draft PR #45](https://github.com/wonny0801/strategy-boardGame/pull/45) 독립 감사 대기.
- 공유 clone에서 사용자 변경 보호, 별도 Worktree/프로젝트 복사본은 별도 사용자 승인. 보호 PR #17 및 승인 룰북 유지, 독립 감사·사용자 승인 전 main 병합 금지.

---

# CURRENT — P00-07-R2 Game UI 배치 및 자동 검증 (2026-12-10)

- 기존 Game 씬에 중앙 Action Area를 저장했다. 일반·특수 행동판, 메뉴, 초기화·확정, 상태 안내를 같은 부모 아래 배치했다. 네 프로필은 모서리 기준 여백 30으로 대칭 배치했고 두 Canvas Scaler는 기준 1920×1080 Expand로 통일했다.
- Unity 6000.7.0f1 실제 컴파일과 Regression 1회 PASS. EditMode 59/59, PlayMode 3/3, 실패·스킵·미완료 0. 새 PlayMode 사례는 7개 해상도의 논리 좌표에서 모서리 배치, 겹침, 동일 행동판 영역 및 전체 모달 영역을 확인했다.
- 변경된 Game.unity의 Windows x64 Mono 빌드 1회 PASS. 오류 0, 빌드 경고 0, Runtime DLL 6개와 프로젝트 Editor/Test DLL 0개 확인.
- 실제 창 크기 변경, 해상도별 가독성·텍스트·버튼 잘림, Inspector 편집과 실제 플레이는 사용자 직접 검증 대기. 총감독 독립 감사 및 사용자 승인 후 병합. [Draft PR #44](https://github.com/wonny0801/strategy-boardGame/pull/44).

---

# CURRENT — P00-08U Unity 6.7 LTS 로컬 전환 및 검증 (2026-12-10)

- PR #43 종결: 승인 main `10b64e580350e2d242c7797ee425fb1583b0027b`, [병합 기록](https://github.com/wonny0801/strategy-boardGame/pull/43#issuecomment-7542883359). P00 8/11 완료. VAL 자동화 fixture10/Quick1/Regression59+2 실무 보고 수용. 사용자 직접 검증 일회 예외 종료.
- 사용자 승인: Unity 6.7 LTS 전환. 대상 6000.7.0f1, 기존 6000.3.30f1 main 유지. 별도 P00-08U [UPG-01~06](../docs/UNITY_DEVELOPMENT/03_FOUNDATION_QUALITY_GATES.md) V3 호환성 검증; Mono/URP2D/uGUI/TMP/Input System/기존 규칙 유지. P00-09는 전환 종결 후 진행. 이번 전환은 기존 11개 P00 단계 진행률에 별도 추가하지 않는다.
- 사용자 로컬 clone·변경 보호, 총감독 정적 감사 및 사용자 직접 실행 검증 후 별도 병합 승인. 보호 PR #17/룰북/Python/S20 유지.
- Unity 6000.7.0f1 (ea2b73bb28cf) 배치 임포트·컴파일 PASS. Editor 제공 URP 17.7.0, Input System 6.7.0, uGUI 2.7.0, Test Framework 1.9.0에 맞춰 의존성을 해석했다. 기존 PlayMode 테스트의 폐기 예정 검색 API를 교체했다.
- `Invoke-UnityTests.ps1 -Mode Regression` 1회 PASS. 실행 시작 커밋 `aa6b87aecc4257426dbd68855426047354d1dd09`. EditMode 59/59, PlayMode 2/2, 실패·스킵·미완료 0, 종료 코드 0. 이 실행 중 Editor가 URP 에셋 직렬화를 완료했다.
- `99f43ffa113d22bbf72b0ccfd9ce4f8efcdc4d98`에서 `BuildPipeline.BuildPlayer`로 `Assets/_Game/Scenes/Game.unity`의 Windows x64 Mono 빌드 1회 PASS. 오류·빌드 경고 0, Runtime DLL 6개, 프로젝트 Editor/Test DLL 0개, Visual C++ DLL 동봉 확인. 최종 Unity 추적 입력 288개는 빌드 직전 SHA-256과 일치한다.
- 사용자 직접 Editor/Inspector/플레이 검증과 총감독 독립 감사 대기. Player에서 QA 수동 좌석 교대는 Editor 전용이다. 성능 측정은 P00-09에서 진행한다. [Draft PR #44](https://github.com/wonny0801/strategy-boardGame/pull/44).

- P00-08U-R1 사용자 확정. 개발 경로는 기존 클론 `C:\Users\User\Documents\GitHub\strategy-boardGame`의 `08_UnityProject`다. 사용자와 Codex가 같은 프로젝트에서 작업하며 작업별 브랜치와 PR을 유지한다. 착수 전 사용자 변경을 확인·보호하고, 별도 Worktree 또는 프로젝트 복사본은 별도 사용자 승인 시에만 생성한다.

- P00-08U-R1 검증. 이전 Unity 입력 288개 대조 결과 바이트 일치 272개, 줄바꿈 차이 13개, 내용 차이 3개다. 내용 차이는 기존 클론의 패키지 관리자 설정 직렬화와 검증 도구 잠금 안내·README에 한정된다. 기존 패키지 레지스트리, manifest/lock 버전, Editor 리비전을 확인했고 결과 XML 판정 fixture는 10/10 통과했다. 기존 Unity 회귀·빌드 결과를 재사용했다.

---

# CURRENT — P00-08 로컬 테스트 자동화 구현 및 검증 완료

- `08_UnityProject/Tools/Validation/Invoke-UnityTests.ps1`에서 Quick 및 Regression을 제공한다. 승인 Editor 확인, NUnit XML과 종료 코드 판정, 고유 TestResults 폴더, 재현 명령, Git 상태를 기록한다.
- Windows PowerShell XML 판정 자체 검사 10/10. Unity 6000.3.30f1 Quick EditMode 1/1, Regression EditMode 59/59 및 PlayMode 2/2. 실패·스킵·미완료 0, Unity 종료 코드 모두 0. 구현 커밋 `228d6f428ff7ee5e3fc8387ea35e26b36ee0b98f`와 동일한 파일 트리의 격리 복사본에서 실행했다.
- Windows 빌드·수동 GUI·Inspector·전수 해시·상세 ZIP은 NOT RUN. 이번 작업의 사용자 직접 검증은 해당 없음. [Draft PR #43](https://github.com/wonny0801/strategy-boardGame/pull/43) 총감독 독립 감사 및 사용자 병합 승인 대기.

---

# CURRENT — P00-08 테스트·디버깅 자동화 착수 (2026-12-09)

- PR #42 사용자 승인 병합 완료, 승인 main `f541739f7873b375eaeedfcddc41bb0a9c567549`, 감사 HEAD `4fc0247f2226f67286a1096fafa1f2b6a58c53e5`, 전체 tree 동일. [종결 기록](https://github.com/wonny0801/strategy-boardGame/pull/42#issuecomment-7542605565). P00-07 종결(7/11), 사용자 14항목 PASS, V2 EditMode58/PlayMode2 및 R1 EditMode1 실무 보고 수용(원본 XML 직접 미열람), R1 전체 회귀 및 Windows NOT RUN 후속 이월.
- P00-08 [VAL-01~06](../docs/UNITY_DEVELOPMENT/03_FOUNDATION_QUALITY_GATES.md): 단일 PowerShell 테스트 실행/집계/실패 진단/재현 기록. V2, Sol Medium/Standard. 사용자 지시에 따라 이번 한 번만 Codex 실행 검증으로 진행, 사용자 직접 검증 정책의 영구 변경 아님. Quick 및 Regression 실제 실행, 사용자 GUI 검증 불필요. 구현 대기.
- 승인 엔진/씬/룰북/보호 PR #17/사용자 로컬 변경 보호, 신규 Actions 없음. 독립 감사 및 사용자 승인 전 main 병합 금지.

---

# CURRENT — P00-07-R1 진행 트랙 UI 보완

- 사용자 직접 검증 UI-V01~10 PASS. Game.unity의 진행 영역에 연구 21칸과 산업 6칸을 저장했다. 연구 보상 위치는 RuleSet으로, 동시 점유 국가 표시는 읽기 스냅샷으로 바인딩한다.
- V1 Unity 컴파일 성공, ProgressTracksTests EditMode 1/1. 변경된 트랙의 사용자 직접 검증 대기. 전체 회귀, Windows 빌드, 수동 GUI·화면 캡처·증거 ZIP은 NOT RUN.
- 기존 검증 폴더의 Game.unity에도 트랙을 적용하고 사용자가 추가한 카메라를 보존했다. PR에는 트랙 변경을 반영했다. 총감독 감사 및 사용자 병합 승인 대기.

---

# CURRENT — P00-07 구현 및 자동화 검증 완료 (2026-12-09)

- Game.unity와 ActionSlot·PlayerProfile·PopupShell을 저장했다. 일반 20칸과 특수 메뉴 3칸, P00-06 명령 연결, 모달 입력 차단 및 Editor 수동 좌석 교대를 적용했다.
- 승인 Unity 6000.3.30f1 임포트·컴파일 성공. 코드·씬 커밋 `22dc3a8fac8fbb8375bd0b6fb707fc35161ac811`에서 PlayMode 2/2, 최종 전체 EditMode 58/58, 실패·스킵 0. 초기 PlayMode에서 이벤트 중 Confirm 합법성 조회가 Busy로 거절되는 문제를 수정했다.
- **USER VALIDATION PENDING**. 사용자 검증은 격리 복사본의 Assets/_Game/Scenes/Game.unity에서 진행하며 씬의 Game composition에 Editor Manual Seats가 활성화되어 있다. 임시 영문·ID UI를 사용한다. Windows 빌드·플레이어, 전체 해시·증거 ZIP은 NOT RUN. 총감독 최종 감사와 사용자 병합 승인 대기.

---

# CURRENT — P00-07 사용자 직접 검증 정책 적용 (2026-12-09)

- 사용자 확정: 향후 전략 보드게임 Unity 구현은 Codex, 정적 감사·사용자용 상세 검증 방법/체크리스트는 총감독, 수동 Unity GUI/Inspector/해상도/실제 플레이는 사용자 직접 실행 후 결과 제출. 사용자는 Unity 약 6개월 학습, 기본 Editor 사용 및 코드 수정 가능. 필수 자동화 테스트는 Codex 유지. [정책](../docs/UNITY_DEVELOPMENT/03_FOUNDATION_QUALITY_GATES.md) 및 AGENTS/UI-07~08 반영.
- P00-07 구현 미착수(사용자 보고 및 원격 설계 HEAD 확인). 기존 PR #42/브랜치/구현 범위 유지, V2 수동 검증 담당자만 변경. Codex 구현/자동화 결과 이후 총감독이 실제 구현 기반 검증 절차 제공. USER VALIDATION PENDING과 실제 테스트 PASS 구분. 사용자 직접 결과 전 병합 추천 금지.
- 승인 main `00697ebe19bf52988be4c0d581c0675e4d9597bf`, 보호 PR #17/룰북/기존 코드 유지.

---

# CURRENT — 총감독 10 P00-07 UI 공통 기반 착수 (2026-12-09)

- PR #41 사용자 승인 병합 완료, 승인 main `00697ebe19bf52988be4c0d581c0675e4d9597bf`, 감사 HEAD `47087fc9f0a73c94157dd37563556f6131cc0fcd`, 전체 tree 동일. [종결 기록](https://github.com/wonny0801/strategy-boardGame/pull/41#issuecomment-7541424279). P00-06 종결, EditMode 58/58 실무 보고 수용(원본 XML 직접 미열람). V2 PlayMode/Windows 등 NOT RUN 후속 이월. V0~V3 정책 main 반영.
- P00-07 [UI-01~08](../docs/UNITY_DEVELOPMENT/02_SCENE_UI.md) 확정: 실제 편집 가능 Game.unity/Prefab, 일반20/특수3, P00-06 지원 명령/읽기 상태 연결, 모달 및 QA용 좌석 교대. 임시 레이아웃/기본 UI, 최종 UX·아트/AI/후속 규칙 미확정·미구현. V2 실제 UI 편집/Play 및 관련 테스트, 전체 EditMode 최종 1회. 구현 대기. 기본 실무 Sol Medium/Standard.
- 사용자 로컬 변경 격리 및 보호, 룰북/보호 PR #17/Python/S20 유지. 신규 Actions 불필요.

---

## P00-06 V2 실무 검증 완료 · 독립 감사 대기

- 1R 순서 선택·준비, 일반 발전 21칸, 구매, C/B/W 및 Submit/Reset/Confirm, 연구 선택·연쇄, 관찰자 투영을 구현했다. 전원 일꾼 소진 차례 확정 후 안건 진입 경계에서 정지한다.
- Unity 6000.3.30f1 실제 컴파일 및 체크포인트 EditMode A 7/7, B 9/9, C 6/6. 코드 커밋 3d1e0d5에서 구매 후보·한계 사례까지 포함한 최종 전체 EditMode 1회 58/58, 실패·스킵 0, 종료 코드 0.
- V2에서 PlayMode·Windows 빌드/플레이어·Inspector 재검증·전체 입력 해시는 NOT RUN. [Draft PR #41](https://github.com/wonny0801/strategy-boardGame/pull/41) 총감독 독립 감사 및 사용자 병합 승인 대기. P00-07 미착수.

# CURRENT — P00-06 재개 및 검증 효율화 (2026-12-09)

- 사용자 승인: Codex 사용량 절약, ChatGPT 총감독 정적 검증/독립 감사 및 Codex 구현·필수 위험 실행 검증 분리. [V0~V3 정책](../docs/UNITY_DEVELOPMENT/03_FOUNDATION_QUALITY_GATES.md) 및 AGENTS/STA-10 갱신. P00-06 V2, 관련 테스트 및 최종 전체 EditMode 1회, 일반 Windows 빌드/플레이어/전수 입력 해시/상세 ZIP 기본 이월. 핵심 규칙 위험 테스트 유지.
- P00-06 실무가 사용량 한도로 중단되었다고 사용자 보고. 정책 변경 직전 원격 HEAD `57b61efb0cc2d3c9687f122bed06fd545d695e58` (설계 커밋), 원격 구현 커밋 없음. 로컬 파일/커밋/진행 상태 미확인. 재개 시 기존 복사본 작업 보존, fetch 후 최신 정책 커밋을 비파괴 통합. 기존 구현 삭제/재시작 금지. 의미 있는 단위마다 기존 Draft PR #41에 commit/push하고 검증 상태 기록.
- 승인 main `0744b985a5e284073ceea4837109cb05894c9571`, 보호 PR #17 및 룰북 유지. 사용자 별도 승인 전 main 병합 금지.

---

# CURRENT — 총감독 10 P00-06 상태·차례 설계 확정 (2026-12-09)

- PR #40 사용자 승인 병합 완료, 승인 main `0744b985a5e284073ceea4837109cb05894c9571`, 감사 HEAD `c729936b3771d02ce5adc248eec6643a1d64c328`, 전체 tree 일치. [종결 기록](https://github.com/wonny0801/strategy-boardGame/pull/40#issuecomment-7536755469). P00-05 종결, 48 SO/불변 RuleSet/해시, DAT-R1/R2, EditMode 35/35·PlayMode 1/1, Windows x64 Mono 빌드/실행 증거 확인. G03 데이터 범위만 PASS, 일반 권한 실행 NOT RUN 비차단.
- P00-06 STA-01~10 [구조 정본](../docs/UNITY_DEVELOPMENT/01_ARCHITECTURE.md) 확정. A 초기 상태·복사·준비, B 비용·행동·구매·명령·Reset/Confirm, C 연구 선택·연쇄·공개 정보. 1R 준비 및 21 비특수 행동 공통 처리와 안건 진입 경계까지만, 특수 발동 및 후속 전체 규칙/UI/AI 정책 미구현. 실무 구현 미착수.
- 이전 로컬 설정 변경 보존 및 격리 검증 필수. 룰북 v0.3 및 보호 PR #17/Python/S20 보호, 신규 Actions 불필요.

---

# CURRENT — 총감독 10 P00-05-R1 독립 감사 보완 (2026-12-09)

- DAT-R1은 A04의 일꾼 1기·무료 배치·Unlimited를 구조 검증한다. 골드 보상 수치 편집은 허용한다.
- DAT-R2는 T1-03 자연 지지율 감소 완화량이 기본 감소량 이하인지 검사한다. 같은 값과 유효한 밸런스 변경을 회귀 검증에 포함했다.
- 승인 룰북과 기본 에셋은 감사 HEAD와 일치한다. 최신 실행 증거 및 감사 상태는 [Draft PR #40](https://github.com/wonny0801/strategy-boardGame/pull/40)에 기록한다. G03은 데이터 기반 범위이며 총감독 독립 감사 및 사용자 병합 승인 대기, P00-06 미착수.

---

# CURRENT — 총감독 10 P00-05 규칙 데이터 구현 및 실무 검증 (2026-12-09)

- PR #39 사용자 승인 병합 완료, 승인 main `b76a4f695bae7cc78c896b7f815f336d8023eb1d`, 감사 HEAD `7d5342c8d522c79719f6372def8e36d3c3061528`, 전체 tree 동일. [종결 기록](https://github.com/wonny0801/strategy-boardGame/pull/39#issuecomment-7535943921). P00-04 설계 종결, 신규 Unity 실행 NOT RUN(문서 전용). P00-03 실행 증거 구조 기준 유지.
- P00-05 DAT-01~08 총감독 기술 확정: [01_ARCHITECTURE.md](../docs/UNITY_DEVELOPMENT/01_ARCHITECTURE.md). SO 작성 원본 48개, 전체 v0.3 데이터·안정 ID·구조 검증·불변 RuleSet·정규화 해시, 실제 Inspector 수정 및 테스트/빌드 증거. 작성 자산 48개, 불변 RuleSet 및 구조 검사 구현. 승인 데이터 대조와 EditMode 23/23·PlayMode 1/1, Windows x64 Mono 일반 빌드와 플레이어 종료 코드 0을 확인했다. 실제 Inspector에서 임시 A02를 50G → 55G로 수정·저장·재임포트했고 기존 RuleSet과 승인 A02는 50G를 유지했다. G03은 데이터 기반 검증 범위다. [Draft PR #40](https://github.com/wonny0801/strategy-boardGame/pull/40)에서 실무 증거와 총감독 독립 감사 상태를 관리한다. P00-06 상태/명령/실제 효과 실행 선행 금지.
- 사용자 로컬 ProjectSettings.asset과 EditorBuildSettings.asset을 보존하고 승인 Unity 입력을 격리 복사본에서 검증했다. 보호 PR #17 및 룰북/Python/S20 유지.

---

# CURRENT — 총감독 10 P00-04 핵심 아키텍처 실무 설계 검증 완료 (2026-12-09)

- PR #38 사용자 승인 병합 완료, 승인 main `7e165e96950c19d27fe8726efe93b921f8c9d34a`, 감사 HEAD `c82b55677fb156cc6dcf3ff8aa1f23753f2874cc`, 전체 tree 일치. [종결 기록](https://github.com/wonny0801/strategy-boardGame/pull/38#issuecomment-7507126393). P00-03 종결, 9 asmdef, EditMode 2/2·PlayMode 1/1, Windows x64 Mono 일반 빌드/실행 종료 코드 0, Runtime DLL 6/Editor·Test 0, 입력 95개 실무 대조 및 핵심 7개 독립 해시 일치. P00-02 정리 상태의 후속 빌드 검증 해소. 관리자 권한 일반 실행 NOT RUN 비차단.
- P00-04 ARC-01~10 총감독 설계안 [01_ARCHITECTURE.md](../docs/UNITY_DEVELOPMENT/01_ARCHITECTURE.md)에 반영. 단일 명령 경계/차례 깊은 복사/효과 계속 위치/관찰자 투영/단계 상태기계/명시적 조립. 룰북 수치 및 UX 변경 없음. 룰북 §1~10, 실제 asmdef 9개 및 구조 테스트와 대조 완료. ARC-04 차례별 복원·확정 기대값, ARC-05 단계 전이, 비공개 입력의 갱신 범위 및 후속 EditMode 검증 책임을 보완했다. [Draft PR #39](https://github.com/wonny0801/strategy-boardGame/pull/39) 총감독 독립 감사 및 사용자 병합 승인 대기. 신규 컴파일·테스트·Windows 빌드·기능 실행 NOT RUN. P00-05 미착수.

---

# CURRENT — 총감독 10 P00-03 구조 구축 및 로컬 검증 완료 (2026-12-08)

- PR #37 사용자 승인 병합 완료, 승인 main `200e36bb895291d99069b8d5131e8f269246778a`, 감사 HEAD `b94ed866154825cc626eb6aa847806f518a282ed`, 전체 tree 일치. [종결 기록](https://github.com/wonny0801/strategy-boardGame/pull/37#issuecomment-7506246355). P00-01/02 종결, Windows Mono 최소 빌드/플레이어 종료 코드 0, 빈 Scene DXGI 59.94/s. P00-01 GUI 종료 코드 BLOCKED 비차단, 정리 후 최종 HEAD Windows 재빌드 미확인 및 관리자 권한 경고 후속 기록. 룰북 v0.3/PR #17 보호.
- 사용자 기술 결정 위임: 기획 아닌 개발 의사결정 총감독 담당. 기존 확정 제약 및 게임 기획, 유료 서비스, main 병합은 사용자 승인 유지. AGENTS.md 반영.
- [Draft PR #38](https://github.com/wonny0801/strategy-boardGame/pull/38)에서 [구조 정본](../docs/UNITY_DEVELOPMENT/01_ARCHITECTURE.md) STR-01~08 구현 및 로컬 검증 PASS. Assets/_Game에 Runtime 6·Editor 1·Test 2 어셈블리, GUID 명시 참조, Domain/Application/AI 순수 C# 유지. Editor/일반 Player 컴파일 그래프, 순환 부재 및 금지 참조 확인.
- 승인 Unity 6000.3.30f1 (2fdaaa454674) 임포트·컴파일 완료. EditMode XML 2/2 통과, PlayMode XML 1/1 통과, 실패 및 스킵 0. Windows x64 Mono 일반 빌드·플레이어 실행 모두 종료 코드 0, 실제 DX11 출력, Managed에 Runtime 6개와 Editor/Test 0개 확인.
- P00-02 승인 설정·패키지와 SampleScene을 빌드 전후 대조했다. 최종 작업 트리와 Windows 빌드 입력 95개 SHA-256 일치. 기존 GUID·룰북 v0.3·Python/S20·보호 PR #17 보존. 작업 기준 HEAD `9e9f3e004417fb930e98aff99b267ede7518f802`. 총감독 독립 감사 및 사용자 병합 승인 대기. P00-04 미착수.

---

# CURRENT — 총감독 10 P00-02 초기 설정 적용 및 로컬 검증 완료 (2026-12-08)

- 기준 main `071c0830ac8c0d1febbb9003b9d5b6fa35aeb687`, 룰북 v0.3 blob `458bb8bb82b5149948851bcfdba0545366cb2f91`, 보호 PR #17 유지. P00-01 실무 요약 PASS(임포트/컴파일/GUI Play/렌더링); 기존 테스트 SKIP, Windows 빌드 NOT RUN, GUI 종료 코드 BLOCKED. 총감독 원격 무결성 PASS, 상세 로컬 실행 증거 독립 감사 대기.
- SET-01~08 사용자 확정: [초기 설정](../docs/UNITY_DEVELOPMENT/03_FOUNDATION_QUALITY_GATES.md#p00-02--사용자-확정-초기-설정-2026-12-08), [UI 이미지 규약](../docs/UNITY_DEVELOPMENT/02_SCENE_UI.md), [공통 AI 개발 규약](../AGENTS.md). Mono 개발/출시 유지, Inspector 이미지 직접 지정 및 사용자 에셋 요청, Addressables 초기 미도입. 기존 룰북 수치 불변.
- [Draft PR #37](https://github.com/wonny0801/strategy-boardGame/pull/37) 작업 기준 HEAD `9cb51779f84170f363375ae5923a8ae0a214b298`. SET-01~08 적용 및 로컬 검증 PASS. URP 2D·uGUI/TMP·Input System·Force Text/Visible Meta Files 유지. 직접 패키지 10개와 불필요해진 간접 패키지 1개 제거, manifest 42개·lock 및 실제 등록 54개 일치. IDE 2종과 Unity Version Control 연동은 사용 여부를 확인할 수 없어 유지.
- Unity `6000.3.30f1 (2fdaaa454674)` 초기 임포트·컴파일, SampleScene GUI Play 진입·종료 및 URP 프레임 PASS. Windows x64 Mono 최소 빌드/실행 모두 종료 코드 0, 기본 DX11. 1920×1080 테두리 없는 전체 화면에서 DXGI Present 요청 723개, 12.0456초, 59.94 FPS, SyncInterval 1. 빈 템플릿 Scene 측정. 기존 테스트는 대상 부재로 SKIP.
- 승인된 Player/Quality/URP 설정과 패키지 파일만 변경. 에셋 GUID, 승인 룰북, Python/S20 및 AGENTS.md 보존. 로컬 빌드·로그는 Git Ignore 경로에 보관. 총감독 독립 감사 및 사용자 병합 승인 대기. P00-03 미착수.

---

# CURRENT — 총감독 9 Unity 전환 및 P00 개발 방향 확정 (2026-12-08)

- 사용자 승인으로 PR #34 병합 완료: main `73d0413cf13ead87430c3f7511d764efb56c17fb`. [최종 룰북 v0.3](../01_RULES/RULEBOOK_V0_3.md) blob `458bb8bb82b5149948851bcfdba0545366cb2f91`. STEP 11 기획 감사 종결. 실제 엔진/AI/UI/경쟁 밸런스 NOT RUN.
- 사용자 결정: Unity 6.3 LTS, Windows 로컬 Codex 앱에서 실제 개발 및 Unity 실행. 일반 ChatGPT 총감독은 작업 지시/독립 감사/승인 관리. 기존 저장소 유지. 정확한 Editor 패치와 로컬 프로젝트 경로, 접근 및 실행 가능 여부는 빈 프로젝트 생성 후 확인.
- [Unity 개발 원칙](../docs/UNITY_DEVELOPMENT/README.md) 사용자 승인, PR #35 병합 대상. SOLID·책임 분리·확장성, 실제 Scene/Hierarchy/Prefab 편집, 데이터 분리, 측정 기반 최적화. 일반 행동 20칸 기본 표시/특수 메뉴 S01/S02/A04 3칸 분리 확정. 구체적 구조와 설정은 P00 검증 후 확정.
- 다음: 사용자 빈 Unity 프로젝트 생성 후 경로/정확한 Editor 버전/템플릿/Git 상태 확인, STEP 12 총감독 10 인수인계. P00 초기 기반 및 최소 수직 슬라이스 검증에 집중, 전체 게임 구현은 기반 감사 이후. 기존 Python/S20 및 보호 PR #17 보존.

---

# CURRENT — 총감독 9 STEP 11 최종 감사 보완 완료 (2026-12-08)

- 기준 main: 6b3baa5b023bc88d40be9158199f955e99f05859. PR #34의 동일 작업 브랜치에서 사용자 승인 AUD-01~06 전체 및 오해 소지 문구 14개를 [RULEBOOK v0.3](../01_RULES/RULEBOOK_V0_3.md)에 반영. 수치 표 11개, 기존 비용·보상·승리 조건 유지.
- [최종 감사 보고서 §10](STEP11_FINAL_DESIGN_AUDIT_V0_3.md#10-사용자-승인-보완-및-재검증--2026-12-08)에 보완 결과와 독립 재검사 9,032건 실패 0 기록. 최초 감사 기록은 보존. 실제 엔진/저장·복원/AI/UI/Windows/멀티플레이/경쟁 밸런스 NOT RUN.
- 판정: DESIGN AUDIT PASS / RULEBOOK CLARIFICATIONS COMPLETE / MERGE APPROVAL PENDING. v0.3 보완 blob 458bb8bb82b5149948851bcfdba0545366cb2f91. 보호 PR #17 및 기존 v0.2 원본 보존. 별도 승인 전 main 병합 금지.
- 다음 업무: PR #34 사용자 승인·병합·main 무결성 검증 이후 STEP 12 개발 착수 직전 지시서 및 다음 총감독 인수인계 작성.

---

# CURRENT — 총감독 9 STEP 11 최종 기획 감사 (2026-12-08)

- PR #33 사용자 승인 및 병합 완료: main 6b3baa5b023bc88d40be9158199f955e99f05859. [RULEBOOK v0.3](../01_RULES/RULEBOOK_V0_3.md) 기준. v0.2 및 보호 PR #17 보존.
- [STEP 11 최종 기획 감사 보고서](STEP11_FINAL_DESIGN_AUDIT_V0_3.md): 원본 11개 수치 표 동일성, 독립 검사 100,733건 실패 0; 4인 단일 6R 참조 경로 및 별도 특수 사례 단언 3,135회 실패 0, 별도 대표 조건/복원 13건, 1R 군사 상한 부분집합 64건 검사. 실제 엔진/AI/UI/경쟁 밸런스 NOT RUN.
- 판정: DESIGN AUDIT CONDITIONAL PASS / CLARIFICATIONS REQUIRED. AUD-01~06 좌석 순서, 1R 번호 선택, 투표 수정, 안건 기술 선택 초기화, 일꾼0 인수 차례 유지, 정수/동률/서문 명문화 권고. 사용자 승인 전 규칙 변경 없음. 비용·보상·시작 수치 변경 권고 없음.
- 감사 보고서/CURRENT만 변경. 같은 감사 브랜치에서 승인된 명확화 반영 및 재검사 후 main 병합 별도 승인. STEP 12 개발 착수 지시 및 인수인계는 STEP 11 종결 후.

---

# CURRENT — 총감독 9 차기 플레이테스트 최종 룰북 v0.3 작성 (2026-12-08)

- 통합 예외 PR #32 사용자 승인 및 병합 완료: main d7b573e2b6c9d4f04b9333447565ef15c6de21f0.
- 사용자 지시: STEP 10의 산출물은 새 버전 최종 룰북 완성. [RULEBOOK v0.3](../01_RULES/RULEBOOK_V0_3.md) 신규 독립 문서 작성. v0.2 통합 결정·감사 이력은 수정 없이 보존. 버전명 v0.3 및 장 구성은 문서 편집상 결정이며 규칙·수치 추가 변경 없음.
- v0.3: 게임 개요/준비/공통 진행/발전/거래소/연구/군사/정치·안건/산업/정산·종료 10장. 시작 조건, 행동판 23칸, 연구 보상·기술 13종, 안건 6종, 거래소·유지비·군사 VP·정치 안정도·산업·최종 VP 표 등 원본 11개 표 동일성 검사 PASS. 차례 전체 초기화·확정 및 행동 완료 후 특수 행동 조건 검사 등 X01~X12를 각 해당 규칙에 반영. 과거 수치 검증 기록·후속 확장·UI 구현 참고는 v0.2에 보존하고 플레이 규칙에서 분리.
- 차기 테스트 기준 룰북 작성 완료, 실제 엔진/AI/UI 구현·경쟁 밸런스 NOT RUN. STEP 11 독립 최종 기획 감사 및 개발용 구현/AI/테스트 기준은 후속. 사용자 승인 전 main 병합 금지. 보호 PR #17 유지.

---

# CURRENT — 총감독 9 통합 예외 규칙 결정 (2026-12-08)

- 미션/최종 정산 PR #31 사용자 승인 및 병합 완료: main d06b8592854f8d7387e03ec95a2cc5c2fe3d965b.
- X01~X12 사용자 확정: [RULEBOOK DRAFT v0.2 §14](../01_RULES/RULEBOOK_DRAFT_V0_2.md). 모든 플레이어 차례 전체 초기화/일괄 확정, 구매 포함, 복합 효과 고정 순서. S01/S02는 자기 발전 차례 시작/각 행동 완료마다 조건 검사, 최초 배치 직후 및 구매/일반 행동 이후에도 발동 가능, 두 버튼 동시 충족 시 플레이어 선택. S02 실행 후 초기화/확정만 가능, 확정 시 즉시 종료. 이전 차례 시작 한정 검사 및 구매 독립 확정 규칙 대체.
- 일꾼 0 특수칸 점유국의 합법 차례 및 전원 소진+마지막 확정 시 발전 종료; 폭동 중 무보상 행동 가능, 수치 한계/강제 차감, 안건 기술 선택·산업 전체 초기화, 정산 일반 구매 금지/부족 유지비 골드 충당만 허용, 종료 및 보상 획득 기록 복원/중복 방지 명문화. 기존 비용·보상·시작 수치 변경 없음.
- X13 독립 조건/상태 예시 7,076건 오류 0(특수 조건5,760, 차례 대상1,296, 대표 사례20). 실제 엔진 저장/복원·멀티 동기화·AI·중복 입력·통합 경쟁/정식 밸런스 NOT RUN. 이전 감사 기록은 각 당시 범위의 결과이며 최신 규칙과 충돌 시 최신 X 결정 우선.
- X14 룰북/CURRENT만 변경. main 병합 별도 사용자 승인 필요. 보호 PR #17 및 역사 기록 유지. 다음 협의: STEP 10 신규 테스트용 통합 명세.

---

# CURRENT — 총감독 9 미션 적용 범위 및 최종 정산 결정 (2026-12-08)

- 공통 시작 조건 PR #30 사용자 승인 및 병합 완료: main 35a6e894825a0db683f7176ee4caf87131a12abd.
- F01 사용자 확정: 차기 대칭형 테스트는 공통/개인/국가 고정 미션, 국가별 비대칭 시작 요소/고유 능력/궁극기 제외. 기본 재미·상호작용·전략 다양성·밸런스 검증에 집중. F02/F03 미션 상세 설계는 후속 이관(기획 삭제 아님).
- F04~F06 확정: [RULEBOOK DRAFT v0.2 §10](../01_RULES/RULEBOOK_DRAFT_V0_2.md). 산업82/의장30/군사48/최종 기술30/연구 최종40/인수15의 국가별 이론적 합산 상한245VP. 정상 종료 시 누적 VP+연구 위치×2만 추가, 중복 지급 및 잔여 자원/생산력/지표/미션 추가 VP 없음. 정상 VP 내림차순, 군사 즉시 승리 승리국 1위·나머지 현재 군사력 내림차순, 양쪽 동률은 종료 R 행동순서 후순위 우선. 즉시 승리 시 최종 VP 정산 없음.
- F07 독립 산식 검사 175,704건 오류 0(승점 조합88,704, 정상 순위15,000, 군사 종료 순위72,000). 실제 엔진/이벤트 중복 지급 방지/승리 상태기계/경쟁/정식 밸런스 NOT RUN.
- F08 룰북/CURRENT만 변경. main 병합 별도 사용자 승인 필요. 보호 PR #17 및 역사 기록 유지. 다음 협의: STEP 9 전체 예외 규칙.

---

# CURRENT — 총감독 9 공통 시작 조건 결정 (2026-12-08)

- 행동판/산업 PR #29 사용자 승인 및 병합 완료: main bb8ffe20aca705d1bb711e79b000082878d2c06e.
- B01~B04·B06 사용자 확정: [RULEBOOK DRAFT v0.2 §2·§3](../01_RULES/RULEBOOK_DRAFT_V0_2.md). 대칭 4국, G50/O1, 생산력 G50/O1, 지지율50%, 군사10, 일꾼5, 연구/산업/VP/영향력0, 기술/소유권 없음. 1R 준비 후 G100/O2, 공용 적립금50. 준비 순서 행동순서 선택→일꾼 지급→생산→적립금 추가→발전. 1R 선택 우선권 무작위, 이후 누적 VP 오름차순/직전 R 후순위 동률 우선.
- B05 경로 재계산: 경제 5R 산업 완주, 연구 가속 2R 완주, 1R 인수, 견제 없는 조건 2R 군사 승리 가능 경로를 독립 계산으로 확인. 기존 144경로 경쟁 시뮬레이션/평균 VP 보고는 재현 가능한 실행 기록 부재로 검증 근거 제외. 실제 엔진/4인 경쟁/정식 밸런스 NOT RUN. B06 시작 수치 유지.
- B07 룰북/CURRENT만 변경. main 병합 별도 사용자 승인 필요. 보호 PR #17 및 역사 기록 유지. 다음 협의: STEP 8 미션 및 최종 정산.

---

# CURRENT — 총감독 9 행동판 및 산업 통합 수치 결정 (2026-12-08)

- 거래소 PR #28 사용자 승인 및 병합 완료: main 06a9e6928013f4a2debe055a0284a98af22a4776.
- A01~A07 행동판 확정: [RULEBOOK DRAFT v0.2 §4](../01_RULES/RULEBOOK_DRAFT_V0_2.md). 23칸, 기본 일꾼 5, 증원 1칸(+2 임시 일꾼), 20 일반/2 특수/1 무제한, 기존 공통·경제·정치·군사·연구·복합 비용 및 보상 전부 유지. S01/S02 기존 확정 유지.
- A08~A10 산업 확정(§9): G35/65/110/190/350, O1/1/2/3/4, I1/1/1/2/2, 생산력 G10/20/32/60/0, O 3단계 +1, VP 3/5/10/24/40=82. 국가별 R당 최대 1단계, 자유 패스, 독립 구매 유지, 성공/패스 확정 시 차례 종료, 폭동 중 자원 소비·생산력·VP 정상. 확정 전 취소 경계는 STEP 9.
- A11 독립 산식 검사 2,256건 오류 0(행동판 12, 할인 20, 비용/보상 2,160, 일정 64). A04 가상 기본 영향력 계산 P02 매 R 22개, 무투자 4개로 정정(규칙 변경 없음). 실제 엔진/경쟁/정식 밸런스 NOT RUN. 초기 조건 미확정으로 산업 비용 조달 및 균형 검증은 후속.
- A12 문서 반영, 룰북/CURRENT 2개만 변경. main 병합 별도 사용자 승인 필요. 보호 PR #17 및 역사 기록 유지. 다음 협의: STEP 7 공통 시작 조건.

---

# CURRENT — 총감독 9 거래소 시스템 결정 (2026-12-08)

- 군사 PR #27 사용자 승인 및 병합 완료: main a319135f171b5fb8511711bdb3618dbbe7a4afdd.
- 거래소 E01~E08 확정 및 E09 기초 감사: [RULEBOOK DRAFT v0.2 §5](../01_RULES/RULEBOOK_DRAFT_V0_2.md). 원유 30G, 영향력 50G 고정; 자신의 차례 자유 구매, 일꾼/행동 기회 소비 없음. 시작 적립금 0, 매 R 준비 50G 추가, 구매 및 군사 유지비 충당 지출 30% 적립(원유 9G/영향력 15G). 수수료 추가 없음.
- 유지비 및 군사 순위 VP 처리 이후 소유국 우선/미소유 군사력 단독 1위 지급; 공동 1위(전원 0 포함) 이월, 폭동 대상 지급 처리 후 소멸, 종료 잔액 소멸. S01 일꾼 1기 무료 예약, 이후 자기 발전 차례 시작 검사(일꾼 0 포함), 성공 비용 150G/O3, 즉시 15VP 및 영구 소유권/행동칸 폐쇄, 실패 예약 R 종료 해제. 인수 비용 자체 수수료 제외.
- 독립 산식/상태 검사 242,181건 오류 0(구매 5,733, 지급 회계 226,800, 인수 9,648). 실제 엔진/경쟁/정식 밸런스 NOT RUN. 초반 인수 집중, 군사 경제 환류, 후반 인수 가치 관측 필요. 정산 중 일반 구매 범위 및 특수칸 동시 검사/자유 구매/취소 선후관계는 통합 예외에서 명시.
- 다음 협의: 행동판 및 산업 통합 수치. 변경은 룰북/CURRENT 2개 문서만, main 병합 별도 사용자 승인 필요. PR #17 및 역사 기록 유지.

---

# CURRENT — 총감독 9 군사 시스템 결정 (2026-12-07)

- 정치 PR #26 사용자 승인 및 병합 완료: main 635a2cb00a1e229b8c1587adbe53edbbbd574e90.
- 군사 M01~M08 확정 및 M09 산식 감사: [RULEBOOK DRAFT v0.2 §7](../01_RULES/RULEBOOK_DRAFT_V0_2.md). 군사력 상한 없음; 0~25 무료, 이후 25당 원유 1; T3-03 양쪽 유지비 적용. 정산 행동순서대로 공개 처리, 원유 우선 강제 소비, 부족분 골드 선택 충당(거래소 가격/적립금 적용), 미충당 시 최대 유지 가능 군사력으로 감소. 전원 유지비 이후 순위 VP 6/3, 8/4, 10/5(각 2R), 동률 점유 순위 합산 내림 분배, 0군사력 제외.
- S02 선점 후 자기 발전 차례 시작 시만 즉시 승리 검사(일꾼 0도 발전 중 검사, 전체 소진 시 추가 검사 없음), 최소 80 및 상대 합계 엄격 초과, R 제한 없음, 유지비 전액 충당/지불 필수. 실패/거부 시 자원·군사력 변화 없음.
- 산업 VP 사용자 직접 변경 3/5/10/24/40 = 82VP. 비용·생산력은 후보 유지.
- 독립 산식 212,788건 오류 0(유지비 210,913, 순위 1,875). 엔진/실제 플레이테스트/정식 밸런스 NOT RUN. 다음 협의: 거래소 가격·수수료·적립금/소유권 및 폭동 지급 실패; 행동판/산업 수치와 시작 조건, 통합 예외 및 상태기계는 후속. 
- 변경은 룰북/CURRENT 2개 문서만. main 병합 별도 사용자 승인 필요. 보호 PR #17 및 기존 역사 기록 유지.

---

# CURRENT — 총감독 9 정치 시스템 결정 (2026-12-07)

- 연구 분야 PR #25 사용자 승인 및 병합 완료: main d57bc77c178a115315c9f0814e956236ea375b40. 조기 완주 자체는 기획 결함으로 판단하지 않으며 수치 유지; 실제 경쟁 및 통합 밸런스 미검증.
- 정치 P01~P09 사용자 결정 및 P10 산식 감사: [RULEBOOK DRAFT v0.2 §8](../01_RULES/RULEBOOK_DRAFT_V0_2.md). 정기 골드 생산 30% 이하 중단, 10% 이하 모든 골드 획득 금지(10% 초과 즉시 해제, 소급 없음), 원유 제외. 영향력 지지율 25%당 1개, 자신의 합법적 차례 구매 가능(가격 50G 후보), 의장 즉시 5VP, 6종 안건 비복원 자동 채택, 의장 마지막 공개 찬반 투표(0표 허용, 기권 없음), 동률 무효 및 반환 없음. 차기 확장 20종 이상/의장 후보 선택권은 이번 테스트 미적용.
- 기초 검증: 20,303개 산식 확인 오류 0(0~100 지지율 및 각국 0~4표 한정 투표 조합). 실제 게임/엔진/정식 밸런스 NOT RUN. 폭동 중 공유 적립금 처리, 복합 효과 순서, 영향력 구매 가격 및 통합 수치는 후속 단계에서 결정. 다음 협의: 군사.
- 변경은 룰북/CURRENT 2개 문서만, main 병합 사용자 별도 승인 필요. PR #17 및 과거 기록 보호.

---

# CURRENT — 총감독 9 연구 시스템 결정 (2026-12-07)

- 연구 R01~R11 사용자 결정 및 R12 독립 경로 감사: [RULEBOOK DRAFT v0.2 §6](../01_RULES/RULEBOOK_DRAFT_V0_2.md#6-연구-및-기술--r01r11-사용자-결정-2026-12-07). 20칸, 기술 위치 4/8/13/20, 4/4/4/1종, 기본 최종 위치×2 VP, 최종 독점 즉시 30VP, 중간 보상 B안(완주 60G/O4), 발동·획득·연쇄·동시·취소 규칙 확정. 이름 가칭, 시작 위치 0 후보는 공통 시작 조건에서 종결.
- 독립 경로 계산 수행: 가속 기술 3종 선점 시 2R 완주 가능(일꾼 10기 예시), 6R 최소 연구 일꾼 8기(경쟁/비용 제약 제외). 통합 수치 단계 및 테스트에서 조기 독점·기술 선택률 검증 필요. 엔진·실제 플레이테스트·정식 밸런스 NOT RUN.
- 기준 main 25330ad79cd16c4d0f44ce5dc04d0562d7fcd1bf. 연구 문서 변경만 제안; main 병합은 사용자 별도 승인. 다음 협의: 정치·안건. 과거 기록 원형 보존.

---

# CURRENT — 차기 대칭형 테스트 기획 개편 (2026-12-07)

- 차기 기획 기준: [RULEBOOK DRAFT v0.2](../01_RULES/RULEBOOK_DRAFT_V0_2.md). 사용자 확정 구조와 첨부 기획서 수치 후보, 미정 사항을 분리했다. 연구소 제외, 기본 일꾼 5기, 행동당 1~2기, 무제한 골드칸 1개, 군사 1·2위 매 R VP, 연구 트랙 및 안건/산업 단계.
- 문서 변경 전 승인 실행 기준 main: `cffd6e133b5aa040f330e97992e14522c389ac6f` (PR #23). 과거 엔진·시험 프로필·패키지의 권위 및 검증 상태는 변경하지 않음. PR #17 보호 유지.
- 새 설계는 **문서 개편 / 구현 NOT RUN / 밸런스 NOT RUN**. 미정 항목 §11 확정 후 별도 개발 작업; main 병합은 사용자 승인 후. 아래 과거 CURRENT 기록은 원문 보존.

---

# CURRENT — S14.7 중후반 시장 인수 경제 견제 실측 증분 (2026-11-19, PR #10 총감독 감사 전)

- **권위:** 병합된 `main=a95e60e729c1922304be6d3f78575c3a2bb9cd08`이 정본이며 본 S14.7 증분은 브랜치 `feature/S14-7-midgame-counterplay-value`의 미승인 실험 증거. 아래 S14.5 및 이전 본문은 과거 당시 기준의 역사적 기록으로 원형 보존한다.
- S14.6 총감독 교정: 1~3R 인수 강제 탐색 중단, 4~6R 인수의 경제적 전략 가치·군사 수수료 차단 및 전체 정책 효과를 구분해 실험. 군사 전문 AI의 직접 시장 인수 강제 없음.
- S14.5 역사 384경기 재현: 인수 **117**(4R 43, 5R 73, 6R 1), 소유국 U 2,622G, 실제 소유국 승리 1회. 원본 기록과 별도 재현, 합산 금지.
- S14.7 신규 96 고유 시드×2 정책군(candidate/counter)×2 통제군(A 억제/B 허용) = **384 실제 4국 경기**. 신규 거래소 인수 **69건(42+27)**, A 인수0, B 소유국 U 수령 1,503G. 정상384, 군사 즉시 종료0, 경제 담당국 최종 우승0. 모든 신규 오라클 오류0.
- 군사국 U 평균 B−A: candidate −12.03G, counter −6.09G. 군사국 보정 M: candidate −1.27, counter +0.34. 경제국 VP: candidate +8.00, counter +5.71. **군사·경제국 승률에 대한 견제 인과효과 NOT ESTABLISHED**; 군사 승리 관측0이 불가능성·변화0의 증거는 아님.
- 세부 상태·회귀·원시 이벤트·실험 재현·해시: `05_EXPERIMENTS/S14_7/README.md`, `.github/workflows/s14_7_counterplay_verification.yml`. DEC165 시험 B60/G120/+20VP, 승인 원형/과거 S14~S14.6 원본 수정0.
- G1 PASS, G2 PASS, G3 PASS, G4 PASS(관측 범위), G5 PARTIAL, G6 PARTIAL, G7 PARTIAL, G8 PASS(관측 범위). 미해결은 경제국 최종 승률·군사 즉시 승리 인과효과/희귀 분기·인수 대안 행동 기회비용 완전 분해.
- **병합 정책:** `main` 직접 수정·합병 금지. PR #10 총감독 독립 감사 후 승인 범위만 병합 검토.

---

# CURRENT — S14.5 전략 견제 실험 현행 상태 증분 (2026-11-19, PR 검토 전)

> 아래 기존 CURRENT 전문은 이 신규 절 다음에 **원형 보존**한다. 정본은 병합된 main, 이 브랜치는 아직 실험 증거이다.

- 최신 병합 `main` 기준 SHA: `77b00e524d67c2478209c0fdadcffef12ab231cd`; S14.4 총감독 감사 후 전략 목적 교정. **군사 AI에 시장 인수를 강제하지 않는다.**
- S14.1: 군사·시장 AI 전략 가능성 실험(역사 기준선과 분리). S14.2/S14.2-B: 결합·U 종료·8006 경계/엄격 CI 보완, 역사 기록 분리. S14.3: 신규 288경기, 동일국 결합 NOT OBSERVED, `13005` 타국 결합 회귀. S14.4: 신규 288경기(정상279/군사9), 동일국 결합 NOT OBSERVED, G1/G7 PARTIAL, 15036 재현·총감독 범위 한정 감사. 각 세션 원본 실험은 `05_EXPERIMENTS/S14_1..S14_4` 참조.
- S14.5 목적: 미소유 시장 수수료 U → 군사력 단독 선두국; 거래소 인수 뒤 U → 영구 소유국. 군사국 경제 우위와 경제국 견제를 4국 경쟁에서 각각 관찰. 소유권 변경=군사국 승률 하락 **인과적 주장 금지**.
- S14.5 신규 실험 브랜치 `feature/S14-5-strategic-counterplay`: `03_ENGINE/agents/S14_5_COUNTERPLAY_AGENTS.py`, `04_TESTS/S14/S14_5_COUNTERPLAY_COMPETITION.py`, `05_EXPERIMENTS/S14_5/README.md`, Actions 워크플로. 신규 시드 17000..17095, 96조건×4정책=384경기; 병합 정본 수치와 합산 금지.
- 최종 CI 실측 384경기: 정상369, 군사15, 거래소 인수117, 정상 미인수 군사 단독 선두 U 지급 22,272G, 인수국 U 지급 2,622G, 독립 이벤트 오라클 신규 위반0. S14.5 세부 정책별 결과·원시 해시는 `05_EXPERIMENTS/S14_5/README.md`와 Actions [44431791898](https://github.com/wonny0801/strategy-boardGame/actions/runs/44431791898) 아티팩트에서 확인. 1~3R 조기 인수, 신규 시장 소유 상태 군사 즉시 종료는 **NOT OBSERVED**.
- 공식 DEC-001~165, 시험 승인 숫자(S8~S13·DEC165 B60/G120/+20VP), 과거 실행기/엔진/원본 증빙 모두 변경 금지. S11 역사 SKIP/BLOCKED 유지. 본 증분은 **기존 정본 문서 내용을 소급 수정하지 않음**.

---

# CURRENT — 단일 정본 진입점

업데이트: 2026-11-18 · 상태: **S13-B 엔진 시험 게이트 완료 / S14 경쟁형 AI 1차 140경기 실측 이관(PARTIAL 밸런스)**

## 우선 확인
1. [GitHub 운영 정책](../docs/GITHUB_WORKFLOW_POLICY.md)
2. [현행 DEC 누적 마스터](MASTER_HANDOFF_CURRENT.md), [현행 GAP](MPR_GAP_AND_TEST_REGISTER_CURRENT.md)
3. [룰북](../01_RULES/RULEBOOK_DRAFT_V0_1.md)
4. [S8 시험 기준](../02_TRIAL_PROFILES/S8/TRIAL_NUMERIC_BASELINE_V0_1.md), [S9 기술](../02_TRIAL_PROFILES/S9/SHARED_TECH_CARD_CATALOG_TRIAL_V0_1.md), [S10 국가/목표](../02_TRIAL_PROFILES/S10/), [S11](../02_TRIAL_PROFILES/S11/S11_TRIAL_OVERLAY_FINAL.md), [DEC165](../02_TRIAL_PROFILES/S13/DEC165_MARKET_TAKEOVER_TRIAL_V0_1.md)
5. [S13-B 승인 시험 엔진](../03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py), [이전 회귀 기록](../04_TESTS/S13B_VERIFICATION_RECORD.json)
6. [S14 실험 계약](../05_EXPERIMENTS/S14/EXPERIMENT_AND_METRICS_SPEC.md), [S14 경쟁형 AI 결과](../05_EXPERIMENTS/S14/S14_AGGREGATE_METRICS.json), [S14 상세 분석](../05_EXPERIMENTS/S14/S14_BALANCE_FINDINGS.md)
7. [S14 정책 엔진 어댑터](../03_ENGINE/S14_AI_COMPETITION_ENGINE.py), [AI 정책](../03_ENGINE/agents/S14_AGENTS.py), [실행기](../03_ENGINE/runners/S14_SIMULATION_RUNNER.py), [S14 검증](../04_TESTS/S14/S14_REGRESSION_REPORT.json), [GitHub 재현 방법](../05_EXPERIMENTS/S14/S14_REPRODUCE_README.md)

## 실측 및 승인 범위
- **S13 역사 기준선:** 95 PASS. S13-B: 77 PASS / 2 SKIP / 1 BLOCKED; S11 역사 37 PASS / 2 SKIP / 1 BLOCKED.
- **S14 이전 실제 실행 기록:** 7종 정책, 140/140 실제 4국6R 정상 종료, 군사 승리0, 시장 인수 성공0, 128개 정책 배치, 드래프트 순열24/24.
- **U 이벤트 회계:** 이벤트36,636건 위반0, U 발행4,878 = 지급4,878 + 소멸0 + 잔액0.
- **TX 소유:** 최종 집계 JSON 기준 **100경기**. 기존 S14 마스터의 '99' 기록과 상충하므로 원본은 보존하고 교차 대조 기록 남김.
- **S14 1차 기록:** 기존 140경기 CSV·집계·시드는 역사적 기준선으로만 유지. `random_legal` 기술 카드 선택 함수가 로그/실행을 위해 두 번 호출된 결함이 있어 원본 기술 선택 결정 로그를 실제 실행의 확정 증거로 사용할 수 없음.
- **S14 RNG-LOG-FIX-v0.2 후속 코드:** 기술 카드 선택 1회 생성·동일 객체를 로그/엔진에 사용. 별도 `S14-RNGFIX-` 경기 ID·출력, 과거 S14 승률과 병합 금지.
- **2026-11-18 PR #3 보완 실측:** GitHub 경로에 맞춘 격리 회귀 S13 95 PASS, S13-B 77 PASS/2 SKIP/1 BLOCKED 및 역사 해시 4종 일치; S14 어댑터 11 PASS; 수정 RNG 로그-실행 일치 8개 경기·195회 random_legal 선택·51개 실제 카드 선점 대조 PASS. 별도 CLI smoke 6 NORMAL. 전체 역사 140경기는 **재실행하지 않음**. 자세한 증거는 [PR #3 감사 기록](../04_TESTS/S14/S14_PR3_AUDIT_VERIFICATION.json) 참조.
- **승인:** 공식 DEC 변경0, 기존 시험 수치 변경0, S14 규칙 수치 패치 NOT RUN. 전략 능력 편향이 있어 수치 밸런스 확정 불가. 인간 플레이/시간 NOT RUN.
- **대형 로그:** 원본 3.8MB S14 아카이브와 이벤트 JSONL gzip은 Git에 중복 등록하지 않음. SHA 및 출처는 [이관 출처](../05_EXPERIMENTS/S14/MIGRATION_PROVENANCE.md)에 보관.
- **다음 우선순위:** S14.1 군사 즉시승리·시장 인수 AI 경로 실현, 통제된 paired-seed 비교 후 별도 사용자 승인 필요성 판단.

## 작업 규약
`main` 직접 수정 금지 → 독립 브랜치 수정 → 회귀 확인 → PR → 총감독 및 사용자 검토 후 병합. 공식 승인·시험 수치 자동 승격 금지. 새 AI 세션 지시 전문은 채팅에서 제공하며 GitHub에 신규 프롬프트 파일을 생성하지 않는다.
