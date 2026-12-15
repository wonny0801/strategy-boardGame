using System;
using System.Collections.Generic;
using System.Linq;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace StrategyBoardGame.Presentation
{
    public sealed partial class GameScreen : MonoBehaviour
    {
        [SerializeField] private TMP_Text hud, exchange, status, purchaseLimit;
        [SerializeField] private TMP_Text oilQuote, influenceQuote, purchaseFeedback;
        [SerializeField] private ProgressTracks progressTracks;
        [SerializeField] private InformationPanels information;
        [SerializeField] private TMP_Text[] profiles;
        [SerializeField] private ActionSlotView[] slots;
        [SerializeField] private GameObject normalBoard, specialBoard, overlay, orderPopup, purchasePopup, technologyPopup;
        [SerializeField] private CanvasGroup mainInput;
        [SerializeField] private Button normalTab, specialTab, exchangeOpen, purchaseClose, buyOil, buyInfluence;
        [SerializeField] private Graphic normalTabSelection, specialTabSelection, resultBackdrop;
        [SerializeField] private Button reset, confirm, orderReset, orderConfirm, technologyReset;
        [SerializeField] private Button activateExchange, declareWar;
        [SerializeField] private TMP_Text exchangeActivationLabel, declarationLabel, militaryResult, boardNotice, orderHeading;
        [SerializeField] private Image winnerPortrait, victoryArtwork;
        [SerializeField] private Sprite portraitA, portraitB, portraitC, portraitD, pointsVictoryArtwork, militaryVictoryArtwork;
        [SerializeField] private Button[] orderOptions, tileOptions;
        [SerializeField] private TMP_Text[] orderCaptions, tileCaptions;
        [SerializeField] private Image[] tileArtwork;
        [SerializeField] private TMP_InputField quantity;
        [SerializeField] private GameObject agendaPanel;
        [SerializeField] private Image agendaArt, yesBar, noBar, industryArt;
        [SerializeField] private Image[] voters;
        [SerializeField] private TMP_Text[] ballots;
        [SerializeField] private Sprite[] stageArt;
        [SerializeField] private TMP_Text agendaSummary, agendaYesEffects, agendaNoEffects, voteDraft, technologyTitle;
        [SerializeField] private TMP_InputField voteQuantity;
        [SerializeField] private Button voteYes, voteNo, researchConfirm, decreaseVote, increaseVote;
        [SerializeField] private GameObject industryPanel;
        [SerializeField] private TMP_Text industrySummary;
        [SerializeField] private Button advanceIndustry, passIndustry;
        [SerializeField] private GameObject maintenancePanel;
        [SerializeField] private TMP_Text maintenanceSummary;
        [SerializeField] private Button decreaseMaintenance, increaseMaintenance;
        private GameSession.ActorPort port;
        private RuleSet rules;
        private IReadOnlyDictionary<string, string> displayNames;
        private ActiveTurnView active;
        private bool purchaseOpen, submitting, refreshPending, aiMatch;
        private (Guid Match, long Turn, string Slot) localPlacement;
        private string aiFailure;
        private string localCountry;
        [Header("Final result")]
        [SerializeField] private Button newGame, resultHome, menuButton;
        [SerializeField] private SessionMenu menu;
        internal bool HasOverlay => overlay.activeSelf;
        public bool Paused => menu && menu.IsOpen;
        public bool Finishing => port?.Public.Result != null && IsPlayingFeedback;
        public bool Finished => port?.Public.Result != null && !IsPlayingFeedback;

        public bool CloseTopPanel()
        {
            if (information.IsOpen) CloseInformation();
            else if (purchasePopup.activeSelf) ShowPurchase(false);
            else return false;
            return true;
        }
        [SerializeField] private Image[] rankPortraits;
        [SerializeField] private TMP_Text[] rankRows;
        [SerializeField, Range(.2f, 4)] private float finalSettlementSeconds = 1f, finalResearchSeconds = .9f;
        [SerializeField, Range(.2f, 5)] private float pointsVictorySeconds = 2.3f, militaryVictorySeconds = 2.6f;
        private Vector3 artworkScale;

        private TurnBorder[] turnBorders;

        private void HighlightTurn(int seat)
        {
            for (int i = 0; i < turnBorders.Length; i++)
                turnBorders[i].Show(i == seat, seatColors[i]);
        }

        public void Initialize(RuleSet definition, IReadOnlyDictionary<string, string> names)
        {
            rules = definition ?? throw new ArgumentNullException(nameof(definition));
            displayNames = names ?? throw new ArgumentNullException(nameof(names));
            turnBorders = profiles.Select(label => label.transform.parent.GetComponent<TurnBorder>()).ToArray();
            confirmBase = confirm.image.color;
            labelBase = confirmLabel.color;
            artworkScale = victoryArtwork.transform.localScale;
            menuButton.onClick.AddListener(menu.Pause);
            resultHome.onClick.AddListener(() =>
            {
                if (Finished && !Paused && !information.IsOpen) menu.ReturnHome();
            });
            newGame.onClick.AddListener(() =>
            {
                if (Paused || port?.Public.Result == null || IsPlayingFeedback || information.IsOpen || !newGame.interactable) return;
                newGame.interactable = false;
                UnityEngine.SceneManagement.SceneManager.LoadSceneAsync(gameObject.scene.path);
            });
            titleScale = transitionFrame.transform.localScale;
            progressTracks.Initialize(rules);
            information.Initialize(rules, DisplayName, ScoreSource, OpenInformation, CloseInformation, seatColors);
            quantity.onValueChanged.AddListener(_ => UpdatePurchaseQuotes());
            if (slots.Length != rules.Actions.Count || slots.Any(slot => slot == null || !slot.HasRequiredReferences) ||
                !slots.Select(slot => slot.ActionId).OrderBy(id => id)
                .SequenceEqual(rules.Actions.Select(action => action.Id).OrderBy(id => id)))
                throw new InvalidOperationException("Action slot references are incomplete or duplicated.");

            if (orderOptions.Length != rules.CountryCount || orderCaptions.Length != orderOptions.Length ||
                tileCaptions.Length != tileOptions.Length || tileArtwork.Length != tileOptions.Length)
                throw new InvalidOperationException("Saved phase controls are incomplete.");

            foreach (var slot in slots)
                slot.Button.onClick.AddListener(() => Submit(Move.Place, target: slot.ActionId));
            normalTab.onClick.AddListener(() => ShowBoard(false));
            specialTab.onClick.AddListener(() => ShowBoard(true));
            exchangeOpen.onClick.AddListener(() => ShowPurchase(true));
            activateExchange.onClick.AddListener(() => Submit(Move.ActivateSpecial, target: "S01"));
            declareWar.onClick.AddListener(() => Submit(Move.ActivateSpecial, target: "S02"));
            purchaseClose.onClick.AddListener(() => ShowPurchase(false));
            foreach (var clear in new[] { reset, orderReset, technologyReset })
                clear.onClick.AddListener(() => SubmitFromButton(clear, Move.Reset));
            foreach (var save in new[] { confirm, orderConfirm, researchConfirm })
                save.onClick.AddListener(() => SubmitFromButton(save, Move.Confirm));
            advanceIndustry.onClick.AddListener(() => SelectIndustry(Move.AdvanceIndustry));
            passIndustry.onClick.AddListener(() => SelectIndustry(Move.PassIndustry));
            decreaseMaintenance.onClick.AddListener(() => AdjustMaintenance(-1));
            increaseMaintenance.onClick.AddListener(() => AdjustMaintenance(1));
            voteYes.onClick.AddListener(() => SelectVote(Move.VoteYes));
            voteNo.onClick.AddListener(() => SelectVote(Move.VoteNo));
            decreaseVote.onClick.AddListener(() => AdjustVote(-1));
            increaseVote.onClick.AddListener(() => AdjustVote(1));
            voteQuantity.onValueChanged.AddListener(_ =>
            {
                if (active?.PendingVote is VoteSide side)
                    SelectVote(side == VoteSide.Yes ? Move.VoteYes : Move.VoteNo);
                else if (IsVoting) RenderVoteControls();
            });
            buyOil.onClick.AddListener(() => Buy(Move.BuyOil));
            buyInfluence.onClick.AddListener(() => Buy(Move.BuyInfluence));
            for (int i = 0; i < orderOptions.Length; i++)
            {
                int number = i + 1;
                orderOptions[i].onClick.AddListener(() => Submit(Move.SelectOrder, number));
            }
            for (int i = 0; i < tileOptions.Length; i++)
            {
                int index = i;
                tileOptions[i].onClick.AddListener(() =>
                {
                    if (active != null && index < active.TechnologyChoices.Count)
                        Submit(Move.ChooseTechnology, target: active.TechnologyChoices[index]);
                });
            }
        }

        [Header("Confirmation")]
        [SerializeField] private TMP_Text confirmLabel;
        [SerializeField] private Color confirmHighlight = new Color(1f, .78f, .28f);
        [SerializeField, Range(0, 1)] private float highlightStrength = .85f;
        [SerializeField, Range(0, 5)] private float highlightSpeed = 2f;
        private Color confirmBase, labelBase;
        private bool CanEditPreview => previewing && confirmedEffects == null;
        private bool checkPreview;

        private void UpdateConfirmation()
        {
            if (CanEditPreview && checkPreview)
            {
                checkPreview = false;
                confirm.interactable = active != null && active.ChoiceId == Guid.Empty &&
                    active.Preview.Phase != MatchPhase.AgendaResearch && port.Check(Make(Move.Confirm)) == null;
            }
            bool ready = confirm.IsInteractable() && port != null;
            float glow = highlightStrength * (.85f + .15f * Mathf.Cos(Time.unscaledTime * highlightSpeed));
            confirmLabel.color = ready ? Color.Lerp(labelBase, confirmHighlight, glow) : labelBase;
            confirm.image.color = ready ? Color.Lerp(confirmBase, confirmHighlight, glow * .35f) : confirmBase;
        }

        private void ShowConfirmation(bool completed)
        {
            confirmLabel.text = completed ? "<size=70%>확정\n완료</size>" : "확정";
            if (completed) confirm.interactable = reset.interactable = false;
            confirmLabel.color = labelBase;
            confirm.image.color = confirmBase;
        }

        public void Bind(GameSession.ActorPort next, bool aiMatch = false, string localCountry = null)
        {
            // Manual seats rebind synchronously during publication of the same turn.
            if (next == null || CanEditPreview || (IsPlayingFeedback && next.Public != lastPlayed)) StopFeedback();
            // A disabled bootstrap can detach and restore the same private turn.
            // Retain its display receipts until reset, publication or a fresh binding.
            if (next != null && next.LastPrivateAction == null)
            {
                shownDraft.Clear();
                localPlacement = default;
            }
            Unsubscribe();
            port = next;
            if (next != null) lastPlayed = next.Public;
            this.aiMatch = aiMatch;
            this.localCountry = aiMatch ? localCountry : null;
            aiFailure = null;
            active = null;
            purchaseOpen = false;
            if (next == null && information.IsOpen) information.SetPage(-1);
            RequestRefresh();
            if (port == null) return;
            voteQuantity.SetTextWithoutNotify("0");
            if (!IsPlayingFeedback) status.text = "";
            port.PublicChanged += RequestRefresh;
            port.PrivateChanged += OnPrivateChanged;
            // Bootstrap may run the opening AI turn before the first LateUpdate.
            if (port.Public.Version == 0 && !IsPlayingFeedback)
            {
                Refresh();
                if (opening != port.Public)
                {
                    opening = port.Public;
                    if (actionSeconds > 0 && isActiveAndEnabled) StartFeedback(Array.Empty<ConfirmedAction>(), false);
                }
            }
        }

        public void SetAiFailure(string message)
        {
            aiFailure = message;
            if (port != null) RequestRefresh();
        }

        public void Fail()
        {
            mainInput.interactable = false;
            overlay.SetActive(false);
            status.text = "게임 화면을 초기화하지 못했습니다.";
            enabled = false;
        }

        private void Unsubscribe()
        {
            if (port == null) return;
            port.PublicChanged -= RequestRefresh;
            port.PrivateChanged -= OnPrivateChanged;
        }

        private void OnDestroy() => Unsubscribe();

        private void RequestRefresh() => refreshPending = true;

        // Session events are published while its command guard is still held.
        private void LateUpdate()
        {
            if (Paused) return;
            TickFeedback();
            if (!IsPlayingFeedback && refreshPending && !submitting) Refresh();
            UpdateConfirmation();
        }

        private void ShowBoard(bool special)
        {
            if (overlay.activeSelf || port?.Public.Phase != MatchPhase.Development || active?.MilitaryVictoryPending == true) return;
            normalBoard.SetActive(!special);
            specialBoard.SetActive(special);
            RenderBoardSelection();
            RenderBoardNotice(port.Public);
        }

        private void RenderBoardSelection()
        {
            normalTabSelection.enabled = normalBoard.activeSelf && normalTab.interactable;
            specialTabSelection.enabled = specialBoard.activeSelf && specialTab.interactable;
        }

        private void ShowPurchase(bool open)
        {
            if (IsPlayingFeedback) return;
            if (open && (overlay.activeSelf || active?.CanUseExchange != true))
                return;
            purchaseOpen = open;
            purchaseFeedback.text = "";
            RenderPopups();
        }

        public bool IsReadingRules => information.IsReadingRules;

        private void OpenInformation(int page)
        {
            if (!isActiveAndEnabled || port == null) return;
            information.SetPage(page);
            RenderPopups();
        }

        private void CloseInformation()
        {
            if (!information.IsOpen) return;
            information.SetPage(-1);
            RenderPopups();
        }

        private bool IsVoting => active?.Preview.Phase == MatchPhase.AgendaVoting;

        private bool TryVoteAmount(out int amount) => int.TryParse(voteQuantity.text, out amount) &&
            amount >= 0 && amount <= active?.MaximumVoteAmount;

        private void AdjustVote(int delta)
        {
            if (!IsVoting || overlay.activeSelf || !TryVoteAmount(out int amount)) return;
            long next = (long)amount + delta;
            if (next >= 0 && next <= active.MaximumVoteAmount)
                voteQuantity.text = next.ToString();
        }

        private void SelectVote(Move move)
        {
            if (!IsVoting || overlay.activeSelf) return;
            if (TryVoteAmount(out int amount)) Submit(move, amount);
            else RenderVoteControls();
        }

        private void SelectIndustry(Move move)
        {
            if (!overlay.activeSelf && active?.Industry != null) Submit(move);
        }

        private void AdjustMaintenance(int delta)
        {
            if (overlay.activeSelf || active?.SettlementPayment is not MilitaryMaintenance payment) return;
            int amount = payment.OilCoveredByGold + delta;
            if (amount >= 0 && amount <= active.MaximumMaintenanceCoverage)
                Submit(Move.SelectMaintenanceCoverage, amount);
        }

        private void Buy(Move move)
        {
            if (!purchasePopup.activeInHierarchy) return;
            if (!int.TryParse(quantity.text, out int amount) || amount < 0)
            {
                purchaseFeedback.text = "0 이상의 정수를 입력하세요.";
                return;
            }
            purchaseFeedback.text = "";
            Submit(move, amount);
        }

        private void UpdatePurchaseQuotes()
        {
            if (!purchasePopup.activeInHierarchy || active == null) return;
            bool valid = int.TryParse(quantity.text, out int amount) && amount >= 0;
            oilQuote.text = Quote($"{GameScreenText.Icon(oilQuote, "icon_resource_oil")} 원유", rules.Exchange.OilPriceGold, active.MaximumOilPurchase);
            influenceQuote.text = Quote($"{GameScreenText.Icon(influenceQuote, "icon_resource_influence")} 영향력", rules.Exchange.InfluencePriceGold, active.MaximumInfluencePurchase);

            string Quote(string name, int price, int limit) =>
                $"{name} · 개당 {price}G · 최대 {limit}개\n" +
                (valid ? $"수량 {amount}개 · 총 {(long)price * amount}G" : "수량과 총 비용 · —");
        }

        private void SubmitFromButton(Button button, Move move)
        {
            if (button.isActiveAndEnabled && button.IsInteractable()) Submit(move);
        }

        private Command Make(Move move, int amount = 0, string target = null)
            => new Command(active.MatchId, active.Preview.Actor, active.Turn, active.Token, Guid.NewGuid(),
                move, amount, target, move == Move.ChooseTechnology ? active.ChoiceId : Guid.Empty);

        private void Submit(Move move, int amount = 0, string target = null)
        {
            if (IsPlayingFeedback && !(CanEditPreview && move is Move.Reset or Move.Confirm)) return;
            if (Paused || !isActiveAndEnabled || information.IsOpen || active == null || submitting || port.Public.Actor != active.Preview.Actor) return;
            if (move == Move.Confirm && IsVoting && (!TryVoteAmount(out int votes) || votes != active.PendingVoteAmount)) return;
            if (move == Move.ActivateSpecial && (overlay.activeSelf || !specialBoard.activeInHierarchy)) return;
            if (move == Move.Place)
            {
                var slot = slots.FirstOrDefault(view => view.ActionId == target);
                if (overlay.activeSelf || slot == null || !slot.Button.isActiveAndEnabled || !slot.Button.interactable)
                    return;
            }
            submitting = true;
            try
            {
                var command = Make(move, amount, target);
                var error = port.Submit(command);
                if (error == null && move == Move.Confirm && CanEditPreview) PlayConfirmed(port.Public);
                if (previewing) UpdateConfirmation();
                if (error == null && move == Move.Place)
                    localPlacement = (command.Match, command.Turn, command.Target);
                else if (error == null && (move == Move.Reset || move == Move.Confirm))
                    localPlacement = default;
                if (error == null && (move == Move.Reset || move == Move.Confirm) && IsVoting)
                    voteQuantity.SetTextWithoutNotify("0");
                if (!IsPlayingFeedback && refreshPending) Refresh();
                if (error == null) return;
                string message = GameScreenText.Failure(error);
                status.text = message;
                if (purchaseOpen) purchaseFeedback.text = message;
            }
            finally { submitting = false; }
        }

        private void Refresh()
        {
            refreshPending = false;
            if (port == null)
            {
                RenderPopups();
                mainInput.interactable = false;
                return;
            }
            var next = port.Active;
            if (next?.MaximumVoteAmount != null && (active?.Turn != next.Turn || active?.MatchId != next.MatchId))
                voteQuantity.SetTextWithoutNotify(next.PendingVoteAmount.ToString());
            active = next;
            if (active?.WorkerPlaced != true || active.MatchId != localPlacement.Match || active.Turn != localPlacement.Turn)
                localPlacement = default;
            var published = port.Public;
            var state = active?.Preview ?? published;
            hud.text = $"<b>라운드 {state.Round}</b>   ·   {GameScreenText.Phase(state.Phase)}   ·   " +
                $"행동국 {GameScreenText.Country(state.Actor)}\n" +
                "행동순서   " + string.Join("    ", published.Order.Select((id, i) =>
                {
                    string seat = $"{i + 1} {GameScreenText.Country(id)}";
                    return id == state.Actor ? $"<color=#FFDEA1><b>{seat}</b></color>" : seat;
                }));
            bool showAgenda = state.Phase is MatchPhase.AgendaVoting or MatchPhase.AgendaResearch;
            bool showIndustry = state.Phase == MatchPhase.Industry;
            bool settlement = state.Phase == MatchPhase.MilitaryMaintenance;
            bool pendingVictory = active?.MilitaryVictoryPending == true;
            var result = published.Result;
            status.text = result != null ? $"{VictoryTitle(result.Kind)} · {GameScreenText.Country(result.Winner)}"
                : aiFailure != null ? $"AI 진행 오류 · {state.Actor}국 · {GameScreenText.Phase(state.Phase)} · 자동 진행 중단 (AI-01)"
                : pendingVictory ? "승리 예정 · 차례 확정 시 게임이 종료됩니다."
                : active == null ? $"{(aiMatch ? "AI 차례" : "상대국 차례")} · {GameScreenText.Country(state.Actor)} · 진행 중"
                : showIndustry ? $"산업 단계 · {state.Actor}국 · 선택 후 차례를 확정하세요."
                : settlement ? $"군사 유지비 정산 · {state.Actor}국 · 납부 내용을 확인하고 차례를 확정하세요."
                : state.Phase == MatchPhase.AgendaResearch ? $"필수 선택 진행 중 · 의무 연구 · {state.Actor}국"
                : showAgenda ? $"내 차례 · {state.Actor}국 · 투표 선택 후 차례를 확정하세요."
                : $"내 차례 · {state.Actor}국";
            if (active != null && state.Phase == MatchPhase.Development && !pendingVictory)
            {
                var chosen = state.Tiles.Where(tile => tile.Value == state.Actor && published.Tiles[tile.Key] != tile.Value)
                    .Select(tile => DisplayName(tile.Key)).ToArray();
                if (chosen.Length > 0) status.text = $"기술 선택 · {string.Join(" / ", chosen)} · 차례 확정 전";
            }
            string ownerToken = GameScreenText.CountryToken(exchange, state.ExchangeOwner);
            exchange.text = $"<b>거래소</b>\n적립금  {GameScreenText.Icon(exchange, "icon_resource_gold")} {state.Fund}G\n" +
                $"소유국 {ownerToken} {GameScreenText.Country(state.ExchangeOwner, "없음")}";
            RenderResult(published);
            bool showPhasePanel = showAgenda || showIndustry || settlement;
            normalTab.interactable = result == null && !pendingVictory && !showPhasePanel;
            specialTab.interactable = normalTab.interactable;
            agendaPanel.SetActive(showAgenda);
            industryPanel.SetActive(showIndustry);
            maintenancePanel.SetActive(settlement);
            if (showPhasePanel || result != null)
            {
                normalBoard.SetActive(false);
                specialBoard.SetActive(false);
            }
            if (state.Phase == MatchPhase.Development && !normalBoard.activeSelf && !specialBoard.activeSelf)
                normalBoard.SetActive(true);
            RenderBoardSelection();
            if (settlement) RenderMaintenance(state);
            if (showAgenda) RenderAgenda(published);
            if (showIndustry) RenderIndustry(state);
            RenderSpecialActions(state);
            RenderBoardNotice(published);
            progressTracks.Render(state);
            HighlightTurn(result == null ? Seat(state.Actor) : -1);
            for (int i = 0; i < profiles.Length; i++)
            {
                var player = state.Seats[i];
                var label = profiles[i];
                string Icon(string name, string fallback = "") => GameScreenText.Icon(label, "icon_" + name, fallback);
                string Resource(string name, string fallback, int value) => $"<nobr>{Icon(name, fallback)}{value}</nobr>";
                string turn = result != null || state.Actor != player.Id ? "" : active != null ? "내 차례" : player.Id + "국 차례";
                string warning = GameScreenText.SupportWarning(player, rules);
                string output = warning.Length == 0 ? $"+{player.GoldProduction}" : $"<color=#FFAA87>0/{player.GoldProduction}</color>";
                label.text = $"<b>{GameScreenText.Country(player.Id)}  {Icon("stat_victory_points", "승점")} {player.VictoryPoints}점</b>" +
                    $"  <color=#FFDEA1>{turn}</color>\n" +
                    $"{Resource("resource_gold", "골드 ", player.Gold)}  {Resource("resource_oil", "원유 ", player.Oil)}  {Resource("resource_influence", "영향력 ", player.Influence)}\n" +
                    $"<color=#C1D2EC>생산</color>  {Icon("production_gold", "골드")}{output}  {Icon("production_oil", "원유")}+{player.OilProduction}\n" +
                    $"{Icon("worker", "일꾼")}{player.AvailableWorkers}기  {Icon("stat_approval", "지지율")}{(warning.Length == 0 ? $"{player.Support}%" : $"<color=#FFAA87>{player.Support}%!</color>")}  {Icon("stat_military", "군사력")}{player.Military}";
            }
            bool choosingAction = active?.Preview.Phase == MatchPhase.Development && !active.WorkerPlaced &&
                active.ChoiceId == Guid.Empty && !pendingVictory;
            RenderSlots(state, published, choosingAction);
            exchangeOpen.interactable = active?.CanUseExchange == true;
            reset.interactable = active != null;
            if (IsVoting) RenderVoteControls();
            else confirm.interactable = active != null && state.Phase != MatchPhase.AgendaResearch &&
                port.Check(Make(Move.Confirm)) == null;
            RenderPopups();
        }

        private void RenderSlots(PublicSnapshot state, PublicSnapshot published, bool choosingAction)
        {
            foreach (var slot in slots)
            {
                var definition = rules.Actions.Single(action => action.Id == slot.ActionId);
                bool legal = active?.LegalSlots.Contains(slot.ActionId) == true;
                string occupant = state.Slots[slot.ActionId];
                bool selected = active != null && occupant == state.Actor && occupant != published.Slots[slot.ActionId];
                // Unlimited actions have no public owner. Only the local accepted placement can fill their preview.
                if (definition.Occupancy == Occupancy.Unlimited && localPlacement.Slot == slot.ActionId)
                {
                    occupant = state.Actor;
                    selected = true;
                }
                slot.Render(DisplayName(slot.ActionId), definition, occupant, state.ExchangeOwner, legal, selected, choosingAction);
            }
        }

        private void RenderMaintenance(PublicSnapshot state)
        {
            var player = state.Seats.Single(seat => seat.Id == state.Actor);
            maintenanceSummary.text = $"<b>군사 유지비 정산 · {state.Actor}국</b>\n현재 군사력 {player.Military}\n" +
                $"보유 원유 {player.Oil}   |   보유 골드 {player.Gold}";
            decreaseMaintenance.interactable = false;
            increaseMaintenance.interactable = false;
            if (active?.SettlementPayment is not MilitaryMaintenance payment) return;

            decreaseMaintenance.interactable = payment.OilCoveredByGold > 0;
            increaseMaintenance.interactable = payment.OilCoveredByGold < active.MaximumMaintenanceCoverage;
            maintenanceSummary.text += $"\n\n<color=#FFDEA1>미확정</color> · 필요 원유 {payment.RequiredOil}   |   골드로 충당할 원유 {payment.OilCoveredByGold} / {active.MaximumMaintenanceCoverage}\n" +
                $"예상 지출 원유 {payment.OilSpent} + 골드 {payment.GoldSpent}   |   거래소 적립금 +{payment.FundAdded}G\n" +
                $"정산 후 예상 군사력 {player.Military} → {payment.MilitaryAfter}";
        }

        private Sprite Portrait(string id) => id switch
        {
            "A" => portraitA, "B" => portraitB, "C" => portraitC, "D" => portraitD, _ => null
        };

        private void ShowStage(int stage)
        {
            industryArt.sprite = stage > 0 && stage <= stageArt.Length ? stageArt[stage - 1] : null;
            industryArt.enabled = industryArt.sprite != null;
        }

        private void RenderIndustry(PublicSnapshot state)
        {
            var advance = active?.Industry;
            advanceIndustry.interactable = advance != null && advance.AdvanceFailure == null;
            passIndustry.interactable = advance?.CanPass == true;
            var player = state.Seats.Single(seat => seat.Id == state.Actor);
            int committedStage = port.Public.Seats.Single(seat => seat.Id == state.Actor).Industry;
            ShowStage(advance is { AdvancedThisRound: false, NextStage: int target } ? target : player.Industry);
            string Icon(string name) => GameScreenText.Icon(industrySummary, "icon_" + name);
            industrySummary.text = $"<b>산업 차례 · {state.Actor}국</b>     <color=#FFDEA1>현재 {committedStage}단계</color>";
            if (advance == null) return;
            if (advance.AdvancedThisRound)
            {
                industrySummary.text += $"\n\n<b><color=#94FFC2>발전 완료 · {committedStage} → {advance.CurrentStage}단계</color></b> · 차례 확정 전";
                return;
            }

            if (advance.NextStage is int nextStage)
            {
                var cost = advance.FinalCost;
                var rewards = new List<string>();
                void Reward(string icon, string name, int value)
                {
                    if (value > 0) rewards.Add($"{Icon(icon)} {name} +{value}");
                }
                Reward("production_gold", "골드 생산력", advance.GoldProductionReward);
                Reward("production_oil", "원유 생산력", advance.OilProductionReward);
                Reward("stat_victory_points", "승점", advance.VictoryPointsReward);
                industrySummary.text += $"<b><color=#99DFFF> → {nextStage}단계</color></b>\n\n" +
                    $"<color=#FFD69C>비용</color>   {Icon("resource_gold")} {cost.Gold}G    " +
                    $"{Icon("resource_oil")} {cost.Oil}    {Icon("resource_influence")} {cost.Influence}";
                if (rewards.Count > 0) industrySummary.text += "\n<color=#94FFC2>보상</color>   " + string.Join("   ", rewards);
            }
            industrySummary.text += "\n\n" + (advance.AdvanceFailure switch
            {
                null => "<color=#94FFC2>발전 가능 · 선택 전</color>",
                "IndustryPassed" => "패스 선택 · 차례 확정 전",
                _ => $"<color=#FFAA99>발전 불가 · {GameScreenText.Failure(advance.AdvanceFailure)}</color>"
            });
        }

        private void RenderAgenda(PublicSnapshot state, bool revealResult = true, string highlight = null)
        {
            ShowChair(state.Chair);
            var card = rules.Agendas.Single(item => item.Id == state.AgendaId);
            var draft = IsPlayingFeedback ? null : active?.PendingVote;
            int amount = active?.PendingVoteAmount ?? 0;
            long yes = state.YesVotes + (draft == VoteSide.Yes ? amount : 0);
            long no = state.NoVotes + (draft == VoteSide.No ? amount : 0);
            float share = yes + no == 0 ? .5f : (float)yes / (yes + no);
            void Bar(Image bar, float start, float end, Color tint)
            {
                bar.color = yes + no == 0 ? Color.gray : tint;
                bar.rectTransform.anchorMin = new Vector2(start, 1);
                bar.rectTransform.anchorMax = new Vector2(end, 1);
                bar.rectTransform.sizeDelta = new Vector2(0, bar.rectTransform.sizeDelta.y);
                bar.rectTransform.anchoredPosition = new Vector2(0, bar.rectTransform.anchoredPosition.y);
            }
            Bar(yesBar, 0, share, new Color(.24f,.84f,.75f));
            Bar(noBar, share, 1, new Color(1,.56f,.35f));
            var votes = state.Votes.ToDictionary(v => v.Country);
            int left = 0, right = 4;
            foreach (var image in voters) image.enabled = false;
            foreach (var label in ballots) label.text = "";
            var waiting = new List<string>();
            foreach (string id in state.VoteOrder)
            {
                bool pending = draft.HasValue && id == state.Actor;
                if (!votes.TryGetValue(id, out var vote))
                {
                    waiting.Add(GameScreenText.CountryToken(agendaSummary, id, id));
                    if (!pending) continue;
                }
                int slot = (pending ? draft.Value : vote.Side) == VoteSide.Yes ? left++ : right++;
                voters[slot].sprite = Portrait(id);
                voters[slot].enabled = true;
                ballots[slot].color = seatColors[Seat(id)];
                ballots[slot].text = $"<b>{(pending ? amount : vote.Amount)}표{(pending ? " 미확정" : "")}</b>";
                if (id == highlight) tileGlow = Glow(voters[slot].rectTransform, seatColors[Seat(id)]);
            }
            string Heading(VoteSide side, long count, string tint)
            {
                string title = $"{GameScreenText.Vote(side)} 시 효과   ·   {count}표";
                return draft == side ? $"<mark=#FFD47055><b>{title} (예상)</b></mark>" : $"<color={tint}><b>{title}</b></color>";
            }
            agendaYesEffects.text = Heading(VoteSide.Yes, yes, "#74ECD4") + "\n" + GameScreenText.AgendaEffects(card.YesEffects, agendaYesEffects);
            agendaNoEffects.text = Heading(VoteSide.No, no, "#FFAF88") + "\n" + GameScreenText.AgendaEffects(card.NoEffects, agendaNoEffects);
            string turn = revealResult && state.AgendaOutcome is AgendaOutcome outcome
                ? $"<color=#FFDEA1><b>{OutcomeText(outcome)}</b></color>"
                : state.AgendaOutcome.HasValue ? "투표 종료" : $"현재 투표국 {state.Actor}국";
            agendaSummary.text = $"<size=125%><b>{DisplayName(card.Id)}</b></size>    {turn}\n" +
                $"찬성 {state.YesVotes}표 확정    |    반대 {state.NoVotes}표 확정" +
                (waiting.Count > 0 ? "     확정 대기  " + string.Join(" ", waiting) : "") +
                "\n투표 순서   " + string.Join(" → ", state.VoteOrder.Select(id => GameScreenText.Country(id) + (id == state.Chair ? "(의장)" : "")));
            voteDraft.gameObject.SetActive(IsVoting && !IsPlayingFeedback);
            voteQuantity.gameObject.SetActive(IsVoting && !IsPlayingFeedback);
            voteYes.gameObject.SetActive(IsVoting && !IsPlayingFeedback);
            voteNo.gameObject.SetActive(IsVoting && !IsPlayingFeedback);
            decreaseVote.gameObject.SetActive(IsVoting && !IsPlayingFeedback);
            increaseVote.gameObject.SetActive(IsVoting && !IsPlayingFeedback);
        }

        private void RenderVoteControls()
        {
            int influence = active.MaximumVoteAmount.Value;
            bool valid = TryVoteAmount(out int amount);
            voteQuantity.interactable = true;
            voteYes.interactable = valid;
            voteNo.interactable = valid;
            decreaseVote.interactable = valid && amount > 0;
            increaseVote.interactable = valid && amount < influence;
            confirm.interactable = valid && active.PendingVote.HasValue && amount == active.PendingVoteAmount &&
                port.Check(Make(Move.Confirm)) == null;
            string selection = active.PendingVote is VoteSide side
                ? $"선택 · {GameScreenText.Vote(side)} {active.PendingVoteAmount}표 · 차례 확정 전"
                : "찬성 또는 반대를 선택하세요.";
            voteDraft.text = !valid ? $"보유 영향력 {influence}   |   0~{influence} 사이의 정수를 입력하세요."
                : $"보유 영향력 {influence}   |   사용 예정 {GameScreenText.Icon(voteDraft, "icon_resource_influence")} {amount}   |   {selection}";
        }

        private string DisplayName(string id) =>
            displayNames.TryGetValue(id, out var name) && !string.IsNullOrWhiteSpace(name) ? name : id;

        private string ScoreSource(string source) => source switch
        {
            "Chair" => "의장",
            "Final research" => "최종 연구",
            "Military rank" => "군사력 순위",
            _ when source.StartsWith("Industry ", StringComparison.Ordinal) => "산업 " + source.Substring(9) + "단계",
            _ => DisplayName(source)
        };

        private void RenderSpecialActions(PublicSnapshot state)
        {
            var acquisition = rules.Actions.Single(action => action.Id == "S01").Special;
            var declaration = rules.Actions.Single(action => action.Id == "S02").Special;
            bool development = active?.Preview.Phase == MatchPhase.Development && !active.MilitaryVictoryPending && active.ChoiceId == Guid.Empty;
            activateExchange.interactable = development && active.ExchangeActivationFailure == null;
            declareWar.interactable = development && active.DeclarationFailure == null;
            string unavailable = active == null ? "상대국 진행 중" : "현재 발동 불가";
            string exchangeState = development ? GameScreenText.Failure(active.ExchangeActivationFailure) : unavailable;
            string declarationState = development ? GameScreenText.Failure(active.DeclarationFailure) : unavailable;
            if (development && active.DeclarationFailure?.StartsWith("Requires ", StringComparison.Ordinal) == true)
                declarationState = $"군사력 {declaration.MinimumMilitary} 미달";

            exchangeActivationLabel.text = $"거래소 인수 실행 · {exchangeState}\n" +
                $"예약국 {GameScreenText.Country(state.Slots["S01"], "없음")} · 본인 예약 및 거래소 미소유 상태\n" +
                $"발동 비용 · {GameScreenText.Cost(acquisition.FixedCost)}\n{GameScreenText.Effect(acquisition.Effect)}";
            var cost = active?.Maintenance;
            string payment = cost is MilitaryMaintenance quote && development
                ? $"유지비 원유 {quote.RequiredOil} · 발동 지출 원유 {quote.OilSpent} + 골드 {quote.GoldForFullPayment}"
                : "발동 비용 · 군사 유지비 전액";
            declarationLabel.text = $"세계대전 선포 실행 · {declarationState}\n" +
                $"예약국 {GameScreenText.Country(state.Slots["S02"], "없음")} · 본인 예약 필요\n" +
                $"군사력 {declaration.MinimumMilitary} 이상 · 상대국 합계 초과 · 유지비 전액 납부\n" +
                $"{payment}\n차례 확정 시 {GameScreenText.Effect(declaration.Effect)}";
        }

        private static string OutcomeText(AgendaOutcome outcome) => outcome switch
        {
            AgendaOutcome.Yes => "찬성 가결",
            AgendaOutcome.No => "반대 가결",
            _ => "안건 무효 · 동률"
        };

        private void RenderBoardNotice(PublicSnapshot state)
        {
            boardNotice.text = "";
            if (state.Result != null) return;
            if (state.Phase == MatchPhase.Development && !specialBoard.activeSelf)
            {
                if (activateExchange.interactable && declareWar.interactable)
                    boardNotice.text = "특수 행동 발동 가능 · 거래소 인수 / 세계대전 선포";
                else if (activateExchange.interactable) boardNotice.text = "특수 행동 발동 가능 · 거래소 인수";
                else if (declareWar.interactable) boardNotice.text = "특수 행동 발동 가능 · 세계대전 선포";
            }
            else if (state.Phase != MatchPhase.AgendaResearch && state.AgendaOutcome is AgendaOutcome outcome)
                boardNotice.text = $"{DisplayName(state.AgendaId)} · {OutcomeText(outcome)}\n" +
                    $"찬성 {state.YesVotes}표  |  반대 {state.NoVotes}표";
        }

        private static string VictoryTitle(VictoryKind kind) =>
            kind == VictoryKind.Military ? "군사 즉시 승리" : "승점 승리";

        private string CountryColor(string id) => ColorUtility.ToHtmlStringRGB(seatColors[Seat(id)]);

        [SerializeField] private ScoreChart finalChart;
        [SerializeField] private GameObject finalLegend;

        private void RenderResult(PublicSnapshot state, bool reveal = false)
        {
            var result = state.Result;
            resultBackdrop.enabled = result != null;
            militaryResult.gameObject.SetActive(result != null);
            victoryArtwork.transform.localScale = artworkScale;
            SetRevealAlpha(1);
            if (result == null) return;

            finalLegend.SetActive(!reveal);
            if (!reveal) finalChart.Draw(result.Ranking.Select(id => state.Seats[Seat(id)]).ToArray(), rules);
            bool military = result.Kind == VictoryKind.Military;
            var winner = state.Seats[Seat(result.Winner)];
            winnerPortrait.sprite = Portrait(winner.Id);
            winnerPortrait.enabled = true;
            victoryArtwork.sprite = military ? militaryVictoryArtwork : pointsVictoryArtwork;
            victoryArtwork.enabled = true;
            newGame.gameObject.SetActive(!reveal);
            resultHome.gameObject.SetActive(!reveal);
            string value = military ? $"군사력 {winner.Military}" : $"{winner.VictoryPoints}점";
            string accent = military ? "FFAE88" : "FFD990";
            string personal = localCountry == null ? "" : localCountry == winner.Id ? "  ·  나의 승리" :
                $"  ·  내 국가 {localCountry}국 {result.Ranking.ToList().IndexOf(localCountry) + 1}위";
            string note = military ? "선포 확정 시점 · 군사 승리국 우선" : "최종 정산 완료";
            militaryResult.text = $"<color=#{accent}><b>{state.Round}라운드   /   {VictoryTitle(result.Kind)}{personal}</b></color>\n" +
                $"<size=155%><b><color=#{CountryColor(winner.Id)}>승리국 {winner.Id}국</color>    {value}</b></size>\n" +
                $"<size=80%>{note}</size>";
            for (int i = 0; i < result.Ranking.Count; i++)
            {
                var id = result.Ranking[i];
                var player = state.Seats[Seat(id)];
                rankPortraits[i].gameObject.SetActive(!reveal);
                rankRows[i].gameObject.SetActive(!reveal);
                if (reveal) continue;
                rankPortraits[i].sprite = Portrait(id);
                string mine = id == localCountry ? " (나)" : "";
                string score = i == 0 ? $"<color=#FFD990>{player.VictoryPoints}점</color>" : $"{player.VictoryPoints}점";
                rankRows[i].text = $"<b><color=#{CountryColor(id)}>{i + 1}. {id}국{mine}</color><pos=28%>{score}</b>" +
                    $"<pos=48%>군사력 {player.Military}<pos=71%>연구 {player.Research}   산업 {player.Industry}";
            }
        }

        // Board tabs remain usable. Reset is the only command that can interrupt a local preview.
        private void LockGameCommands()
        {
            foreach (var slot in slots) slot.Button.interactable = false;
            exchangeOpen.interactable = false;
            if (!CanEditPreview) confirm.interactable = false;
            activateExchange.interactable = declareWar.interactable = false;
            advanceIndustry.interactable = passIndustry.interactable = false;
            decreaseMaintenance.interactable = increaseMaintenance.interactable = false;
            voteQuantity.interactable = voteYes.interactable = voteNo.interactable = false;
            decreaseVote.interactable = increaseVote.interactable = false;
            reset.interactable = CanEditPreview;
        }

        private void RenderPopups()
        {
            bool informationAvailable = port != null;
            if (!informationAvailable && information.IsOpen) information.SetPage(-1);
            information.SetMenuInteractable(informationAvailable);
            // Suspend command dialogs, retaining their selection until reading or playback ends.
            bool commandsVisible = !information.IsOpen && !IsPlayingFeedback;
            bool order = commandsVisible && active?.Preview.Phase == MatchPhase.OrderSelection;
            bool mandatory = active?.Preview.Phase == MatchPhase.AgendaResearch;
            bool technology = commandsVisible && (mandatory || (active != null && active.ChoiceId != Guid.Empty));
            bool purchase = commandsVisible && purchaseOpen && active?.CanUseExchange == true;
            bool wasModal = overlay.activeSelf;
            bool changedPopup = orderPopup.activeSelf != order || technologyPopup.activeSelf != technology ||
                purchasePopup.activeSelf != purchase;
            bool modal = order || technology || purchase || information.IsOpen;
            if (information.IsOpen) information.Render(port.Public, port.Active);
            orderPopup.SetActive(order);
            purchasePopup.SetActive(purchase);
            technologyPopup.SetActive(technology);
            overlay.SetActive(modal);
            mainInput.interactable = !modal;
            if (IsPlayingFeedback || port?.Public.Result != null) LockGameCommands();
            mainInput.blocksRaycasts = !modal;
            if ((wasModal != modal || changedPopup) && UnityEngine.EventSystems.EventSystem.current != null)
                UnityEngine.EventSystems.EventSystem.current.SetSelectedGameObject(null);
            if (order)
            {
                orderConfirm.interactable = port.Check(Make(Move.Confirm)) == null;
                orderReset.interactable = port.Check(Make(Move.Reset)) == null;
                orderHeading.text = $"<b>행동순서 선택 · {active.Preview.Actor}국</b>\n" +
                    (orderConfirm.interactable ? "미확정 선택 · 초기화 또는 확정 가능" : "확정 불가 · 행동순서를 선택하세요.");
                for (int i = 0; i < orderOptions.Length; i++)
                {
                    orderOptions[i].interactable = active.OrderChoices.Contains(i + 1);
                    string holder = active.Preview.Order[i];
                    string label = holder == active.Preview.Actor ? "내 선택 · 미확정"
                        : holder != null ? $"{holder}국 선점 확정"
                        : orderOptions[i].interactable ? "선택 가능" : "선택 불가";
                    orderCaptions[i].text = $"{i + 1}순위\n{label}";
                }
            }
            if (purchase)
            {
                purchaseLimit.text = "구매할 수량을 입력하세요.";
                UpdatePurchaseQuotes();
                buyOil.interactable = active.MaximumOilPurchase > 0;
                buyInfluence.interactable = active.MaximumInfluencePurchase > 0;
            }
            if (technology)
            {
                researchConfirm.gameObject.SetActive(mandatory);
                researchConfirm.interactable = mandatory && active.ChoiceId == Guid.Empty && port.Check(Make(Move.Confirm)) == null;
                technologyTitle.text = mandatory
                    ? $"의무 연구 · {active.Preview.Actor}국 · " +
                        (active.ChoiceId == Guid.Empty ? "연구 확정" : "기술 선택")
                    : $"필수 기술 선택 · {active.Preview.Actor}국";
                for (int i = 0; i < tileOptions.Length; i++)
                {
                    bool visible = i < active.TechnologyChoices.Count;
                    tileOptions[i].gameObject.SetActive(visible);
                    if (!visible) continue;
                    var tile = rules.Technologies.Single(definition => definition.Id == active.TechnologyChoices[i]);
                    tileOptions[i].interactable = visible;
                    tileCaptions[i].text = $"{DisplayName(tile.Id)} · <b>기술 {tile.Tier}단계</b>\n" +
                        string.Join("\n", tile.Effects.Select(GameScreenText.TechnologyEffect));
                    var art = information.TechnologyArtwork(tile.Id);
                    tileArtwork[i].sprite = art;
                    tileArtwork[i].enabled = art != null;
                }
            }
        }
    }
}
