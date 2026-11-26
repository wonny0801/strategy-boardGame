# S20-AI-1-R4 최종 검증

**TARGETED CORRECTIONS COMPLETE / LOCAL VERIFICATION PASS / DIRECTOR FINAL AUDIT REQUIRED**

기준 main은 `bf4997951f4e51d496303bf280d46163ae54846f`, 총감독 감사 HEAD는 `08cbc1d2e93bc4e9837601b0e46fe83d7e754665`다. 기존 CI #45743015977의 checkout merge `7041f4bc71831c4b27f6ed7e7dedfc835172d8bb`와 감사 HEAD의 tree `bc250d95953329824dbcbf17777352249f55ced2`를 원격 ref와 실제 Git 개체에서 대조했다. PR #17의 보호 HEAD는 `ef5fc6e82e4caf77f7ec6b659738279f50e5a708`이다. [감사 기준 CI](https://github.com/wonny0801/strategy-boardGame/actions/runs/45743015977) · [R3 역사 보고서](S20_AI_1_IMPLEMENTATION_VERIFICATION.md)

이 보고서는 PR #22의 기존 `feature/S20-AI-mixed-controllers` 브랜치에 코드·시험·workflow와 같은 커밋으로 제출한다. 정확한 제출 HEAD와 hosted CI 최종 판정, checkout merge와 tree 대조, job별 실행·아티팩트 검증 및 실제 호스팅 버전은 Draft PR 본문에 게시한다. 보고서 커밋에 자기 자신의 SHA를 기록하는 대신 시험 대상 파일을 [소스 manifest](R4_SOURCE_SHA256.txt)로 식별한다. [Draft PR #22 및 hosted 검증](https://github.com/wonny0801/strategy-boardGame/pull/22)

## P1-01 장애와 중단 경합

- 감사 HEAD를 별도로 실행해 정책이 유효하지 않은 제안을 반환하고 운용자가 그 직후 중단하면 `ABORTED`만 저장되어 원래 정책 장애가 유실됨을 재현했다.
- `Session._confirm_policy_failure`는 Condition 아래 최초 확인 장애와 prompt 또는 입력을 기록하고 `_check_interrupt`는 확인된 장애를 우선한다. 운영자 중단은 별도 오류로 남는다. 확정 전에 중단되어 취소된 worker의 늦은 예외는 무효화한다. 반복 엔진 거절 및 timeout도 공통 경계를 사용한다.
- Event와 Condition으로 정책 예외·부적합 proposal·timeout의 확정 직후 stop, stop 이후 늦은 예외, 통제된 반복 제출 거절 직후 stop을 동기화했다. 실제 JSON의 오류 순서와 개수, `BLOCKED` 또는 `ABORTED`, 늦은 결과 폐기, checkpoint, 파일 바이트와 수정 시간 불변을 확인했다.
- NORMAL/MILITARY가 엔진에서 이미 성립한 뒤의 stop은 해당 결과와 terminal checkpoint를 보존하고 운영자 요청도 기록한다. 1H/3AI 정상 반복 경로와 합법 prefix 이후 실제 AI 군사 종료 Chromium 경로에서 확인했다.

## P1-02 산업 5단계 자동 패스

- 감사 HEAD는 암묵적으로 직전 입력 sequence를 참조했다. 초기 혼합 산업 검사에 선행 입력이 없도록 구성한 합성 fixture에서 `IndexError`를 재현했다. 정상적인 연속 프롬프트에서 이미 확정된 입력은 R3 resolver가 덮어쓰기에서 보호할 수 있지만, 자동 패스가 입력을 참조하는 구조와 별도의 시스템 원장은 없었다.
- `MixedDecisionRouter.industry`가 `automatic=True`로 전달한다. `MixedBrowserTerminal.submit`과 `BrowserTerminal.submit`은 sequence와 부모를 비워 사용하며, `Record.automatic_event`가 method, 실제 이벤트 step/action/actor를 `automatic_events`에 저장한다. 원본 `INDUSTRY_PASS` 이벤트, 기존 canonical SHA 및 4H 스키마는 유지한다.
- 합법적으로 시작한 엔진의 산업 phase에서 두 국가의 레벨만 5로 준비한 합성 경계와, 네 국가가 모두 5인 무입력 합성 경계를 사용했다. HUMAN→연속 자동 패스→AI, AI→연속 자동 패스→HUMAN, 선행 입력이 없는 연속 패스를 검증했다. 이전·다음 실제 입력의 outcome/actor/step, 총 원본 이벤트 4건, 별도 원장과 JSON readback, state/event SHA 재계산을 확인했다. 이 fixture는 제품 정책의 5단계 도달률을 측정하지 않는다.

## P1-03 실제 정책과 특수 경계

| 경계 | 결과와 증거 구분 |
|---|---|
| ECON-GROWTH / ACTION_BEFORE | PASS. 합성 자원 전제, 실제 엔진 예약·기본 AI 승인. 첫 제출은 원본 엔진의 잘못된 경계 거절을 통제해서 유도했다. 거절 전후 snapshot 동일, 후속 합법 승인과 ledger followup 연결, 유효 승인 1회. |
| TECH-INNOV / ACTION_AFTER | PASS. 합성 자원 전제, 실제 예약 이후 기본 AI 승인과 원장. |
| POL-SPECIAL / BETWEEN_COMPLETED_ATOMS | PASS. 합성 자원 전제, 합법 예약 뒤 실제 부모 행동 원자에서 기본 AI 승인과 원장. |
| ECON-MARKET-TAKEOVER / BETWEEN_COMPLETED_ATOMS | PASS. 합성 자원 전제, 실제 예약·시장 승인 경계, 국가·원장 검증. |
| AI 원자 구매와 기술 child | PASS. 합성 유지비 부족 및 연구 tier 직전 전제, 합법 TECH-H 집중 후보 뒤 기본 AI 원유 메뉴·수량·계속·live 기술 선택. 원유 이벤트와 수량 순번, 기술 claim atom과 부모 placement 이벤트, actor를 대조했다. |
| AG04 연속 child와 부모 재개 | PASS. 실제 합법 prefix 및 공개 AG04 뒤 시험 중단. 서로 다른 HUMAN/AI 결정권자, 최신 카드 후보, 부모 순번과 실제 child actor, 단일 grant/resolve를 확인했다. |
| 부모 행동 재개와 중복 방지 | PASS. 원자 원유 이후 중단을 유도한 합법 부모 재개, 폐기, 한 번의 실제 원유와 부모 배치. 반복 거절과 늦은 제출은 별도 경합 시험으로 확인했다. |

제품 기본 `BrowserPolicy.propose`를 사용했다. 경계 재현에 사용한 합성 자원과 통제 장애는 테스트에만 있다. 정책 매핑, 점수, 게임 수치, 공식 규칙, 국가 선택 A안은 유지한다.

## P1-04 기존 CI에 편입

`.github/workflows/s20_ui.yml`의 승인된 경로 필터 4개를 추가했다. 기존 `s20-ui` job에서 전체 AI 통합 suite를 실행하고, `ui4-full-match`에서 이미 설치된 Chromium으로 AI normal과 military를 독립 실행한다. 별도 job이나 추가 브라우저 설치는 없다. pipefail과 종료 코드 집계로 실패를 전파하고, 두 브라우저 경로의 로그와 PNG를 기존 artifact로 보존한다. 기존 27개 PNG와 AI 7개 PNG의 전체 디코딩·1920×1080·SHA256 검증은 각각 독립 단계다. AI artifact에 checkout, tree, 부모 커밋, 소스별 SHA256과 실제 환경을 남긴다. 기존 job 13개와 기존 테스트 assertion은 유지했다. 단일 원격 push의 PR 자동 실행만 사용하며 workflow dispatch나 rerun 없이 검증한다.

## P2-01 버전 및 S20-WIN 이관

- R3 Codex의 실제 AI 및 기존 전체 경기 로그는 Chromium **156.0.8078.79**였다. 기존 Playwright 경로 `chromium_headless_shell-1161/chrome-linux/headless_shell`이 `/usr/bin/chromium`을 가리킨다. R3 보고서의 Codex 환경에 적힌 134는 정정한다. R3 hosted 실제 NORMAL/MILITARY/TX 브라우저 로그는 **134.0.6998.35**였다. [R3 hosted artifact](https://github.com/wonny0801/strategy-boardGame/actions/runs/45743015977/artifacts/15082525276)
- R4 Codex에서 확인한 실제 환경은 Debian GNU/Linux 13.7, Python 3.11.18, Playwright 1.51.0, Chromium 156.0.8078.79, Pillow 13.0.0이다. R4 hosted 값은 CI의 실제 환경 및 브라우저 로그를 대조해 PR 본문에 게시한다.
- S20-WIN에는 일반 사용자 플레이 seed와 재현 시험용 고정 seed의 정책 분리를 이관한다. 현재 기본값 19001과 승인된 드래프트 수식은 유지한다. Windows 운영과 실제 인간 4인 G9는 NOT RUN이다.

## 범위, 보호 원본 및 잔여 승인

- 생산 변경은 `03_ENGINE/S20_WEB_SERVER.py`의 `Session` 및 두 Terminal의 submit, `03_ENGINE/S20_AI_PROMPT_ROUTER.py`의 `industry`, `03_ENGINE/S20_PLAYTEST_RECORDS.py`의 `automatic_event/finalize`다. `04_TESTS/S20_AI`의 두 실행 파일과 승인된 workflow를 보완했다. 나머지는 R4 보고서와 검증 증거다.
- S13B, S17, S18, S19, 기존 시험과 역사적 오라클 및 승인 규칙의 diff는 0개다. S17 SHA256은 `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1`. E25A/E26I는 TRIAL ONLY, P10I는 PROVISIONAL, E43C는 DEFERRED다.
- 시험 범위에서 추가 P0 결함은 관측되지 않았다. 최종 hosted 증거 확인은 PR 본문에서 추적한다. 총감독 7의 최종 독립 감사와 사용자의 명시적 병합 승인이 필요하다. Draft PR과 보호 ref를 같은 상태로 유지한다.

## AI-G01~14

| Gate | 판정 | R4 근거 |
|---|---|---|
| G01 | PASS | 원본 해시와 기존 4H 회귀, DEC-057 |
| G02 | PASS | 4국 선택, 엔진·드래프트·정책 RNG 분리와 드래프트·시작 VP |
| G03 | PASS | 기존 HTTP 소유권, stale/duplicate, 응답 receipt |
| G04 | PASS, 시험 경로 | 실제 기본 정책의 네 승인, 원유 및 기술, AG04/배치 재개 |
| G05 | PASS | 385 입력, 정책 306, 자동화 79, 323 이벤트, FINAL_6R 1회 |
| G06 | PASS, 집중 경로 | 실제 AI의 N03 R5 즉시 종료, 259 이벤트, U 소멸 18, 후속 정산 없음 |
| G07 | PASS | 2H/2AI 독립 좌석과 372 입력·327 이벤트 |
| G08 | PASS | 기존 1H 세 SHA, 2H 두 SHA 일치, 반복 및 Chromium |
| G09 | PASS | 확정 장애+stop, 늦은 예외, 두 종료 권위, 단일 저장 |
| G10 | PASS | 관측 allowlist, 기존 loopback 및 HTTP 경계 회귀 |
| G11 | PASS | 자동 패스의 별도 원장과 기존 입력·4H 보존 |
| G12 | PASS | 실제 Chromium 2경로, AI PNG 7개와 기존 PNG 27개 |
| G13 | PASS 로컬 | 13개 job 범위와 신규 실행 명령 검증. 정확한 hosted HEAD의 결과와 실제 시험 증거는 PR 참조 |
| G14 | PENDING | 독립 감사와 사용자 승인. Windows와 인간 G9 별도 |

## 실행 증거

[실행 명령과 로그](R4_VERIFICATION_LOG.txt) · [PNG manifest](R4_PNG_SHA256.txt) · [Chromium 증거](r4-evidence/)

Codex에서 13개 job의 실행 범위와 명령 묶음 32/32 통과, AI 통합 15/15, AI 브라우저 정상·군사 각각 exit 0, 기존 PNG 27개 및 신규 PNG 7개의 전체 디코딩을 확인했다. Chromium에서 1920×1080 네 패널의 위치와 무겹침, 페이지 무스크롤, AI 차례 입력 비활성화, 인간 차례와 버튼 가시성, reload prompt 보존, 두 종료 화면 및 운영 기록 ID 마스킹을 확인했다.

### 기존 오라클 16/16 일치

| 시나리오 | State SHA256 | Event SHA256 |
|---|---|---|
| TECH_CHILD | `49a96f212d99b82c3ddee6d8217a173054bf61515d29fa62f33b33a204c2b292` | `fafc14cb1b725cb7f77b171affe782d121316f89ce65908ea073f6cbd45fc5cb` |
| AG04 | `7707a8dc0cfc73ba67e9c9a1a6e74ce98b11ec5374b1ce8ec35820441711544c` | `8e6ff399ac4b8adfb17e1da605f786443a40cbef26ec965912b08f4de485a5df` |
| OIL | `6e73fe55cc23fd3ff9e8e311cd8eb65edb554478c97e922ea1fa2237ccb5da49` | `7a544ca1a029f7b792d3c3643d6039d3fc93cb4601b9e39b65c5c09012d82f36` |
| APPROVE | `7b4dfb0c8d46bd6f1e4457a7f50bd6edda7ec5fabc8df8582ce9e2027c8432e4` | `42755a026b8fdd68d389bf6296deeea1b5c6842826c0e365b05dd635b96119be` |
| ECON-F | `08a175c113cfa7b12e91a78ee017289ffa87ec6ec92a1ac19308729bd6ecd4d3` | `a4a706ff9615d0a03840e3848fc27d00a330107fa3e3e936326bf6445b8d0fbf` |
| NORMAL | `f93a3d88fc8274aa74110eeb13c3b9ea476d3f082fb80ac42b9ac2b9e9dd2eaf` | `494dad0a9bf35e81feb993c438ae64801670e38cd5ebac10c8b72cf580ac7778` |
| MILITARY | `b083775f9738c2b70915e644d34450b9d3c08b903c7172b8b967acfaf1b39b7d` | `edd4c02cbd7bc5d7907b3f7418bfce73954718ea280efef8f5920a60a27f1b2a` |
| TX | `d1e04c4aa4cb2950ccb4eca6615488d7e31a900d8af07459155fa63a2310263b` | `7e10d3e7c5bb4ec15ed73d9a93ca261fa1ce73af07a4b7b236f5eb622c58fe09` |

거절 전후 불변 SHA는 `3ce4fbb8fdcda2e0d638c47ca141619d7e1bb3dd92b0ec0bb1aaf39a975fa6bc`다. S13 95 PASS, S13-B 77 PASS / 역사적 SKIP 2 / BLOCKED 1. 기존 NORMAL VP 54/47/28/22, N03 R5 이벤트 259 및 U 18 소멸, TX R507 및 보상 101 VP를 기존 assertion으로 확인했다.

### 신규 AI 오라클 유지

| 구성 | State SHA256 | Event SHA256 | AI decision SHA256 |
|---|---|---|---|
| 1H/3AI 6R, 반복 및 Chromium | `751d49ec61726d25cb903e7f4e68154c95af30ef8d4af1d25b6e27223bd42ccb` | `ee601a3c47d9ca236d8fa6a926210d80d2aedc07910e39f149c29f80600a08b9` | `9470f1d0ed9c5295d92c28cd3768e30c28df6ce1643538b35e2d6e8ddc28344e` |
| 2H/2AI 6R | `ee619bdf0351706945b05008dbf80935a343576ba91413444e346a4176f27526` | `b15e94c07e7c9c17ed6662898f92c89de2e708754bff44af0b9fb52896d9d269` | — |
| 집중 군사 종료 | `b083775f9738c2b70915e644d34450b9d3c08b903c7172b8b967acfaf1b39b7d` | `edd4c02cbd7bc5d7907b3f7418bfce73954718ea280efef8f5920a60a27f1b2a` | — |

혼합 자동 패스는 별도 항목으로 남아 기존에 정규화한 정책 선택 SHA를 바꾸지 않는다. 검증 기록은 임시 운영자 저장소에 썼고, 공개 증거에는 원시 JSON이나 토큰을 포함하지 않는다.
