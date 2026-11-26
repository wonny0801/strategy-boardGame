# S20-AI-1-R3 구현 및 검증

## 판정 및 근거

**IMPLEMENTATION COMPLETE / CODEX EXECUTION VERIFICATION PASS / FINAL CI PENDING AT SUBMISSION / DIRECTOR AUDIT REQUIRED**

- 기준 main: `bf4997951f4e51d496303bf280d46163ae54846f`. UI-4 감사 HEAD: `bf194df8c4babbdda24cb89e423f79d1342b8099`. PR #17 보호 HEAD: `ef5fc6e82e4caf77f7ec6b659738279f50e5a708`. 기준 hosted CI는 과거 UI-4 승인 증거다. [기준 CI](https://github.com/wonny0801/strategy-boardGame/actions/runs/45580231850) · [보호 PR](https://github.com/wonny0801/strategy-boardGame/pull/17)
- 제출 브랜치: `feature/S20-AI-mixed-controllers`. 구현 커밋: `7269f6107671068dcac137953d2841015bb7dda5`. 최종 시험 소스 커밋: `357f3c8c73a1e3501b81f81108d7ce2b30bc9f18`. [작업 브랜치](https://github.com/wonny0801/strategy-boardGame/tree/feature/S20-AI-mixed-controllers) · [Draft PR 및 제출 HEAD](https://github.com/wonny0801/strategy-boardGame/pulls?q=is%3Apr+head%3Afeature%2FS20-AI-mixed-controllers)
- 이 보고서와 증거만 추가한 제출 커밋의 HEAD는 Draft PR에서 확인한다. [시험 소스 SHA256 목록](SOURCE_SHA256.txt)과 [실행 증거](VERIFICATION_LOG.txt)는 코드와 시험 파일을 식별한다.
- 첨부에는 작업 지시만 있었다. 작업공간과 원격 refs 및 GitHub PR 검색에서 이전 S20-AI 브랜치, 패치, 단위 시험, manifest, AI-0 감사서, 인수 보고서를 찾지 못했다. 승인 원본과 계약을 바탕으로 BrowserTerminal 연결을 재구성했다.
- 실제 실행은 웹 Codex Linux, Python 3.11.18, Playwright 1.51.0, Chromium 134.0.6998.35, loopback HTTP에서 진행했다. PNG 전체 디코딩에는 Pillow 13.0.0을 사용했다. Windows 운영 검증과 실제 인간 4인 G9는 **NOT RUN**.
- 보호 경로의 Git 비교에는 변경이 없었다. S17 실제 파일 SHA256은 `56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1`. S13B, S17, S18 계열, S19 CLI·adapter, 승인 시험·오라클, 룰북·프로필, 기존 workflow를 보존했다. E25A/E26I는 TRIAL ONLY, P10I는 PROVISIONAL, E43C는 DEFERRED 상태다.

## 국가 선택과 결정 라우팅

- 싱글플레이 시작 요청에서 선택국 1개를 HUMAN으로 고정하고 나머지를 AI에 배정한다. 목표 선택 전 별도 RNG로 4국 드래프트 순서를 섞는다. 공용 목표를 선택하면 후보에서 제외하고 국가 고유 목표는 해당 국가 메뉴에만 제공한다. S19 엔진 시작 VP는 공용 목표 10점과 드래프트 위치당 2점의 합이다. 브라우저에 드래프트와 확정된 시작 VP를 표시한다. 4인 수동 모드는 기존 공용 드래프트를 사용한다.
- `MixedDecisionRouter`는 S19 입력 메뉴 순서를 유지하면서 각 호출에 owner, kind, engine actor, parent sequence를 전달한다. 목표 및 행동 순서, 행동 전후, 원유 구매와 수량, 폐기 자원과 수량, 특수 승인, 완료 원자 사이, 기술 live, 투표 side/base/extra, 산업 단계, AG04 및 배치 복구를 연결한다. 일반 행동국과 AG04의 기술 결정권은 각각 원본 부모와 자식 문맥으로 기록한다.
- Controller는 seat, nation, 유형, 참가자 ID, 정책 버전 및 독립 정책 난수 스트림을 가진다. 2H/2AI는 서버 내부 구성에서 N02·N04 HUMAN, N01·N03 AI로 검증했다. 두 HUMAN의 독립 좌석과 입력 라우팅을 같은 로컬 화면 기준으로 다룬다.
- 승인 원본의 상태 전이와 이벤트는 S19/S17이 수행한다. S18의 `develop` 및 `vote_choice`는 웹 정책의 호출 경로에 없다. 관측은 분리된 불변 값과 실제 옵션 목록으로 구성한다. 상대 G/I, 비공개 투표, 원장, 미공개 덱, Game과 RNG 상태는 정책에 제공하지 않는다. S18 스코어와 S14 순수 판단을 재사용한다. R2 128경기의 합법 완주, R4의 N03 군사 경로, R5의 정상 VP 다변화 관측, R6의 하위 국가 군사 경로 미관측을 고려해 기본 정책을 S18 공통 전문화로 선택했다. 군사 즉시 승리는 확보한 예약과 공개 B/S·원유 조건에서 임박한 합법 행동을 우선 평가한다. [S18 실험 보고서](../S18)
- 한 엔진 스레드가 모든 입력과 엔진 변경을 순서대로 처리한다. 정책은 Condition 잠금 밖에서 detached 관측을 계산하고 index 제안을 반환한다. 서버는 id, revision, generation, 결정권, controller, 정책 버전, 후보 범위, 세션 상태를 확인한다. 정책 예외, 잘못된 제안, 3초 단위 정책 타임아웃, 반복 엔진 거절은 BLOCKED로 기록한다. 중단, 종료 및 timeout 이후 결과는 무효다. 지연 daemon 스레드는 엔진 객체를 보유하지 않는다.

## 변경 경로 및 주요 진입점

| 파일 | 함수 및 역할 |
|---|---|
| `03_ENGINE/S20_AI_CONTROLLERS.py` | `mixed_setup`, `stream_seed`, `Controller`, `DecisionContext`, `ChoiceProposal` |
| `03_ENGINE/S20_AI_POLICY_BRIDGE.py` | `observe`, `BrowserPolicy.propose`, `select_placement`, `action_boundary`, `oil_quantity`, `vote_side`, `vote_spend` |
| `03_ENGINE/S20_AI_PROMPT_ROUTER.py` | `decide`, `mixed_objectives`, `order_choices`, `actions`, `post_action`, `atomic_boundary`, `live_tech_choice`, `agenda`, `industry`, `resume` |
| `03_ENGINE/S20_WEB_SERVER.py` | `MixedBrowserTerminal.submit`, `Session.start/play/wait_choice/choose`, `_launch_policy`, `_accept_policy`, `_commit_choice`, `make_server` |
| `03_ENGINE/S20_PLAYTEST_RECORDS.py` | `input`, `resolve_sequence`, `resolve_technology_children`, `finalize` |
| `03_ENGINE/s20_ui/app.js` | 국가 선택, 혼합 시작, 좌석/드래프트 표시, 입력 전송, AI 진행과 중단 표시 |
| `04_TESTS/S20_AI/` | 원본 엔진 통합·집중 시험 및 Chromium 일반/군사 검증 |
| `05_EXPERIMENTS/S20_AI/` | 검증 보고서, 코드 manifest, 실행 증거와 Chromium PNG |

## 운영 기록과 재현성

기존 4H JSON에는 `s20-ui-3-record-v2`를 유지한다. 혼합은 `s20-ai-record-v1`을 사용한다. mode, 국가별 controller, participant ID, 결정권자, 원본 부모 actor, 원장 event actor, parent/child sequence, 정책 ID/버전, 제안 설명, engine outcome을 기록한다. `HUMAN_UI`, `AI_POLICY`, `TEST_AUTOMATION`을 구분한다. Chromium 자동화는 검증 서버에서 HTTP receipt를 기록하되 출처는 `TEST_AUTOMATION`이다. AI 제안에는 HTTP receipt가 없으며 정책 계산과 인간 HTTP 응답 시간을 별도로 기록한다. 기존 state/event 계산을 사용하며 정규화된 AI 결정 해시를 추가한다. 비공개 seed 및 원시 JSON은 운영자 기록에만 남는다.

## AI-G01~14

| 게이트 | 판정 | 실행 증거 |
|---|---|---|
| AI-G01 원본과 4H | PASS | 보호 SHA 및 Git 비교. 4H 동일 입력 Chromium·S19·원장 회귀와 승인 canonical SHA 유지. |
| AI-G02 국가·드래프트 | PASS | N01–N04 실제 HUMAN 등록, 여러 seed의 위치 변경, 4국 유일성, 목표 독점·초기 VP, 새 엔진 RNG 상태와 비교. |
| AI-G03 입력 소유권 | PASS | 실제 HTTP에서 AI 차례 위조 입력 409, HUMAN 차례 내부 AI 거절, stale/duplicate 및 invalid index 검증. |
| AI-G04 실제 prompt | PASS, 시험 경로 기준 | 전체 S19 사용자 입력 호출 매핑. 정상·군사 실경기와 AG04 연속 자식, 원자 원유/부모 재개/폐기 집중 경로, 산업 원유→발전 합성 집중 시험. 기존 원자 승인·기술 child 회귀 포함. |
| AI-G05 정상 경기 | PASS | 1H/3AI, 인간 역할 자동화. 385 입력 중 정책 306, 323 이벤트, 6개 ROUND_END, FINAL_6R 1회. 정치 POL-U, 군사 MIL-H-S, 연구 TECH 행동 확인. |
| AI-G06 군사 즉시 종료 | PASS, 집중 경로 | 승인 seed 18210의 합법 선행 입력 뒤 실제 혼합 AI가 MIL-M-B1과 원자 계속을 제출. N03 R5, 259번째 이벤트, U 18 소멸, 후속 안건·산업·FINAL_6R 없음. 패치 소스의 자연 발생 전 경기 군사 승리는 관측 범위 밖. |
| AI-G07 2H/2AI | PASS | 실엔진 6R 완주, 372 입력·327 이벤트. 인간 독립 좌석 2개와 중복·잘못된 설정 거절. AG04에서 별개 인간·AI 결정권 확인. |
| AI-G08 재현성 | PASS | 동일 인간 입력 2회와 별도 Chromium 완주의 state/event/AI decision 3종 SHA 동일. 엔진, 드래프트, 좌석 정책 RNG 분리. |
| AI-G09 장애·경합 | PASS, 시험 경로 기준 | 예외, 잘못된 index/버전, 3초 timeout 경로의 축소 시간 오라클, 늦은 결과, 반복 엔진 거절, active AI 중단, 터미널 이후 stop(NORMAL/MILITARY), 단일 checkpoint. |
| AI-G10 정보·보안 | PASS | 관측 allowlist와 열람/수정 불변, 비공개 투표와 deck 변화에 관측 동일. 기존 Host/Origin/token/CSP/loopback 회귀. |
| AI-G11 실제 원장 | PASS | 실제 JSON 저장·readback·parse, AI/HUMAN HTTP 분리, parent/child와 event actor, canonical SHA 재계산. 레거시 schema 호환. |
| AI-G12 Chromium | PASS | 실제 선택, AI 진행, N01 차례 활성화, 설정·정치 메뉴, reload prompt 유지, 정상·군사 종료. 1920×1080 DOM 및 PNG 전체 디코딩. |
| AI-G13 기존 회귀와 CI | PASS 로컬 / PENDING hosted | 13개 job 실행 범위, canonical SHA 16/16, historical 95 PASS 및 77 PASS / SKIP 2 / BLOCKED 1, 신규 통합 및 Chromium. Draft의 정확한 HEAD hosted 결과는 GitHub에서 확인. |
| AI-G14 독립 승인 | PENDING | 총감독 7 독립 감사와 사용자 병합 승인. Windows 운영 및 실제 4인 G9는 NOT RUN. |

### 신규 경기 해시

| 증거 | State SHA256 | Event SHA256 | AI decision SHA256 |
|---|---|---|---|
| 1H/3AI 정상 | `751d49ec61726d25cb903e7f4e68154c95af30ef8d4af1d25b6e27223bd42ccb` | `ee601a3c47d9ca236d8fa6a926210d80d2aedc07910e39f149c29f80600a08b9` | `9470f1d0ed9c5295d92c28cd3768e30c28df6ce1643538b35e2d6e8ddc28344e` |
| 2H/2AI 정상 | `ee619bdf0351706945b05008dbf80935a343576ba91413444e346a4176f27526` | `b15e94c07e7c9c17ed6662898f92c89de2e708754bff44af0b9fb52896d9d269` | — |
| 집중 군사 종료 | `b083775f9738c2b70915e644d34450b9d3c08b903c7172b8b967acfaf1b39b7d` | `edd4c02cbd7bc5d7907b3f7418bfce73954718ea280efef8f5920a60a27f1b2a` | 집중 경로의 결과는 승인 state/event와 비교 |

## 기존 승인 오라클 비교

8개 시나리오의 state/event SHA 16개가 모두 기준값과 일치했다.

| 오라클 | Snapshot SHA256 | Event SHA256 |
|---|---|---|
| TECH_CHILD | `49a96f212d99b82c3ddee6d8217a173054bf61515d29fa62f33b33a204c2b292` | `fafc14cb1b725cb7f77b171affe782d121316f89ce65908ea073f6cbd45fc5cb` |
| AG04 | `7707a8dc0cfc73ba67e9c9a1a6e74ce98b11ec5374b1ce8ec35820441711544c` | `8e6ff399ac4b8adfb17e1da605f786443a40cbef26ec965912b08f4de485a5df` |
| OIL | `6e73fe55cc23fd3ff9e8e311cd8eb65edb554478c97e922ea1fa2237ccb5da49` | `7a544ca1a029f7b792d3c3643d6039d3fc93cb4601b9e39b65c5c09012d82f36` |
| APPROVE | `7b4dfb0c8d46bd6f1e4457a7f50bd6edda7ec5fabc8df8582ce9e2027c8432e4` | `42755a026b8fdd68d389bf6296deeea1b5c6842826c0e365b05dd635b96119be` |
| ECON-F | `08a175c113cfa7b12e91a78ee017289ffa87ec6ec92a1ac19308729bd6ecd4d3` | `a4a706ff9615d0a03840e3848fc27d00a330107fa3e3e936326bf6445b8d0fbf` |
| NORMAL | `f93a3d88fc8274aa74110eeb13c3b9ea476d3f082fb80ac42b9ac2b9e9dd2eaf` | `494dad0a9bf35e81feb993c438ae64801670e38cd5ebac10c8b72cf580ac7778` |
| MILITARY | `b083775f9738c2b70915e644d34450b9d3c08b903c7172b8b967acfaf1b39b7d` | `edd4c02cbd7bc5d7907b3f7418bfce73954718ea280efef8f5920a60a27f1b2a` |
| TX | `d1e04c4aa4cb2950ccb4eca6615488d7e31a900d8af07459155fa63a2310263b` | `7e10d3e7c5bb4ec15ed73d9a93ca261fa1ce73af07a4b7b236f5eb622c58fe09` |

엔진 거절 전후 snapshot도 승인값과 같았다. `3ce4fbb8fdcda2e0d638c47ca141619d7e1bb3dd92b0ec0bb1aaf39a975fa6bc`.

기존 NORMAL 순위는 N02 54, N03 47, N04 28, N01 22 VP였다. 기존 MILITARY는 N03 R5, 마지막 이벤트 259, U 18 소멸이었다. 기존 TX는 N04의 112단계 TX 소유, R 507, 보상 101 VP, 최종 점수 101/60/53/28을 검증했다. DEC-057 순위와 군사 승리의 엔진 권위는 기존 오라클을 사용한다.

## 실제 실행과 증거

```bash
sha256sum -c 05_EXPERIMENTS/S20_AI/SOURCE_SHA256.txt
PYTHONPATH=03_ENGINE:04_TESTS/S19 python -u 04_TESTS/S20_AI/S20_AI_INTEGRATION_TEST.py
export PYTHONPATH=03_ENGINE:03_ENGINE/agents:04_TESTS/S19:04_TESTS/S17:04_TESTS/S20_UI
python -u 04_TESTS/S20_AI/S20_AI_BROWSER_TEST.py normal --output /tmp/s20-ai-png
python -u 04_TESTS/S20_AI/S20_AI_BROWSER_TEST.py military --output /tmp/s20-ai-png
```

기존 `.github/workflows/s20_ui.yml`의 실행 명령을 Linux에서 bash pipefail로 실행했다. 호스팅 환경 준비 단계 대신 Codex의 Python/Chromium을 사용했다. [실제 명령과 종료 코드](VERIFICATION_LOG.txt) · [PNG SHA 및 해상도](PNG_SHA256.txt)

- [국가 선택](evidence/AI-country.png), [AI 진행](evidence/AI-progress.png), [목표 선택](evidence/AI-objective.png), [reload 뒤 행동](evidence/AI-reloaded-action.png), [정상 종료](evidence/AI-normal.png), [군사 종료](evidence/AI-military.png).
- 초기 통합에서 S14 군사 점수 입력 `S` 및 점유 매핑이 빠져 제안이 차단됐다. 관측의 공개 필드를 보완하고 완주를 재검증했다. 군사 집중 경로에서는 마지막 prompt가 MIL-VICTORY 예약이 아닌 다음 배치의 원자 계속이었다. 실제 합법 prefix로 수정하고 예약 이후 승리 가능 배치를 평가하도록 보완했다.
- 시험 도구 오류는 기록 경로 `str`의 readback, 산업 원유 이벤트명, Pillow 의존성이었다. `Path` readback, 실제 `INDUSTRY_OIL_PURCHASE` 이벤트 assertion, Pillow 설치 후 재실행으로 확인했다.

## 제출, 남은 검증과 감사 요청

- P0는 실행 범위에서 확인된 잔여 결함이 없다. P1은 실제 제출 HEAD의 hosted CI 및 총감독 독립 감사다. P2는 장기 참여자 사용성, Windows 로컬 운영 및 별도 실제 4인 G9다. 사용자 병합 승인 이전에는 Draft로 검토한다.
- 승인 후 적용할 workflow 최소안은 기존 Python job에 신규 통합 시험, 기존 Chromium job의 한 실행 단계에 정상·군사 AI 브라우저 검증을 추가하고, path 필터에 `03_ENGINE/S20_AI_*.py`, `03_ENGINE/S20_PLAYTEST_RECORDS.py`, `04_TESTS/S20_AI/**`, `05_EXPERIMENTS/S20_AI/**`를 추가하는 것이다. 기존 13개 job, pipefail, 분리 로그 및 PNG만 공개하는 실증 계약을 보존한다. 이번 제출에서 workflow dispatch/rerun을 수행하지 않았다. Codex 비용이나 크레딧은 조회할 수 없었다.
- 총감독 7은 Draft diff의 P0 경계, AG04/원자 재개 원장, 군사 종료 권위, 16개 오라클과 제출 HEAD hosted CI를 대조한다. 승인 이후 Windows에서는 로컬 서버 시작, 소유 좌석 선택과 reload, 사용자 조작, 정산·운영 기록 위치를 검증한다. 4인 G9는 별도로 수행한다.
