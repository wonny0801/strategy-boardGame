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
    public sealed class GameScreen : MonoBehaviour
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
        [SerializeField] private Button reset, confirm, orderReset, orderConfirm, technologyReset;
        [SerializeField] private Button activateExchange, declareWar;
        [SerializeField] private TMP_Text exchangeActivationLabel, declarationLabel, militaryResult;
        [SerializeField] private Button[] orderOptions, tileOptions;
        [SerializeField] private TMP_Text[] orderCaptions, tileCaptions;
        [SerializeField] private TMP_InputField quantity;
        [SerializeField] private GameObject agendaPanel;
        [SerializeField] private TMP_Text agendaSummary, voteDraft, technologyTitle;
        [SerializeField] private TMP_InputField voteQuantity;
        [SerializeField] private Button voteYes, voteNo, researchConfirm;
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
        private string aiFailure;

        public void Initialize(RuleSet definition, IReadOnlyDictionary<string, string> names)
        {
            rules = definition ?? throw new ArgumentNullException(nameof(definition));
            displayNames = names ?? throw new ArgumentNullException(nameof(names));
            progressTracks.Initialize(rules);
            information.Initialize(rules, DisplayName, ScoreSource, OpenInformation, CloseInformation);
            quantity.onValueChanged.AddListener(_ => UpdatePurchaseQuotes());
            if (slots.Length != rules.Actions.Count || slots.Any(slot => slot == null || !slot.HasRequiredReferences) ||
                !slots.Select(slot => slot.ActionId).OrderBy(id => id)
                .SequenceEqual(rules.Actions.Select(action => action.Id).OrderBy(id => id)))
                throw new InvalidOperationException("Action slot references are incomplete or duplicated.");

            foreach (var slot in slots)
                slot.Button.onClick.AddListener(() => Submit(Move.Place, target: slot.ActionId));
            normalTab.onClick.AddListener(() => ShowBoard(false));
            specialTab.onClick.AddListener(() => ShowBoard(true));
            exchangeOpen.onClick.AddListener(() => ShowPurchase(true));
            activateExchange.onClick.AddListener(() => Submit(Move.ActivateSpecial, target: "S01"));
            declareWar.onClick.AddListener(() => Submit(Move.ActivateSpecial, target: "S02"));
            purchaseClose.onClick.AddListener(() => ShowPurchase(false));
            foreach (var clear in new[] { reset, orderReset, technologyReset })
                clear.onClick.AddListener(() => Submit(Move.Reset));
            foreach (var save in new[] { confirm, orderConfirm, researchConfirm })
                save.onClick.AddListener(() => Submit(Move.Confirm));
            advanceIndustry.onClick.AddListener(() => SelectIndustry(Move.AdvanceIndustry));
            passIndustry.onClick.AddListener(() => SelectIndustry(Move.PassIndustry));
            decreaseMaintenance.onClick.AddListener(() => AdjustMaintenance(-1));
            increaseMaintenance.onClick.AddListener(() => AdjustMaintenance(1));
            voteYes.onClick.AddListener(() => SelectVote(Move.VoteYes));
            voteNo.onClick.AddListener(() => SelectVote(Move.VoteNo));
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

        public void Bind(GameSession.ActorPort next, bool aiMatch = false)
        {
            Unsubscribe();
            port = next;
            this.aiMatch = aiMatch;
            aiFailure = null;
            active = null;
            purchaseOpen = false;
            if (next != null && information.IsOpen) information.SetPage(-1);
            RequestRefresh();
            if (port == null) return;
            voteQuantity.SetTextWithoutNotify("0");
            status.text = "";
            port.PublicChanged += RequestRefresh;
            port.PrivateChanged += RequestRefresh;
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
            port.PrivateChanged -= RequestRefresh;
        }

        private void OnDestroy() => Unsubscribe();

        private void RequestRefresh() => refreshPending = true;

        // Session events are published while its command guard is still held.
        private void LateUpdate()
        {
            if (refreshPending && !submitting) Refresh();
        }

        private void ShowBoard(bool special)
        {
            if (overlay.activeSelf || port?.Public.Phase != MatchPhase.Development || active?.MilitaryVictoryPending == true) return;
            normalBoard.SetActive(!special);
            specialBoard.SetActive(special);
        }

        private void ShowPurchase(bool open)
        {
            if (open && (overlay.activeSelf || active?.CanUseExchange != true))
                return;
            purchaseOpen = open;
            purchaseFeedback.text = "";
            RenderPopups();
        }

        private void OpenInformation(int page)
        {
            if (!isActiveAndEnabled || port == null || overlay.activeSelf) return;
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
            amount >= 0 && amount <= active.Preview.Seats.Single(player => player.Id == active.Preview.Actor).Influence;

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
            oilQuote.text = Quote("원유", rules.Exchange.OilPriceGold, active.MaximumOilPurchase);
            influenceQuote.text = Quote("영향력", rules.Exchange.InfluencePriceGold, active.MaximumInfluencePurchase);

            string Quote(string name, int price, int limit) =>
                $"{name} · 개당 {price}G · 최대 {limit}개\n" +
                (valid ? $"수량 {amount}개 · 총 {(long)price * amount}G" : "수량과 총 비용 · —");
        }

        private Command Make(Move move, int amount = 0, string target = null)
            => new Command(active.MatchId, active.Preview.Actor, active.Turn, active.Token, Guid.NewGuid(),
                move, amount, target, move == Move.ChooseTechnology ? active.ChoiceId : Guid.Empty);

        private void Submit(Move move, int amount = 0, string target = null)
        {
            if (!isActiveAndEnabled || information.IsOpen || active == null || submitting || port.Public.Actor != active.Preview.Actor) return;
            if (move == Move.Confirm && IsVoting && (!TryVoteAmount(out int votes) || votes != active.PendingVoteAmount)) return;
            if (move == Move.Place)
            {
                var slot = slots.FirstOrDefault(view => view.ActionId == target);
                if (overlay.activeSelf || slot == null || !slot.Button.isActiveAndEnabled || !slot.Button.interactable)
                    return;
            }
            submitting = true;
            try
            {
                var error = port.Submit(Make(move, amount, target));
                if (error == null && (move == Move.Reset || move == Move.Confirm) && IsVoting)
                    voteQuantity.SetTextWithoutNotify("0");
                if (refreshPending) Refresh();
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
            active = port.Active;
            var state = active?.Preview ?? port.Public;
            hud.text = $"라운드 {state.Round}   |   {GameScreenText.Phase(state.Phase)}   |   행동국 {GameScreenText.Country(state.Actor)}\n" +
                "행동순서   " + string.Join("  /  ", state.Order.Select(id => GameScreenText.Country(id)));
            bool showAgenda = state.Phase is MatchPhase.AgendaVoting or MatchPhase.AgendaResearch;
            bool showIndustry = state.Phase == MatchPhase.Industry;
            bool settlement = state.Phase == MatchPhase.MilitaryMaintenance;
            bool pendingVictory = active?.MilitaryVictoryPending == true;
            var result = state.Result;
            string victory = result?.Kind == VictoryKind.Military ? "군사 즉시 승리" : "승점 승리";
            status.text = result != null ? $"{victory} · {result.Winner}"
                : aiFailure != null ? $"AI 진행 오류 · {state.Actor}국 · {GameScreenText.Phase(state.Phase)} · 자동 진행 중단 (AI-01)"
                : (pendingVictory ? "승리 예정 · 차례를 확정하거나 초기화하세요."
                : aiMatch && state.Actor != null ? (active == null
                    ? $"AI 차례 · {state.Actor}국 · 진행 중" : $"내 차례 · {state.Actor}국")
                : settlement ? $"군사 유지비 정산 · {state.Actor}국"
                : showIndustry ? $"산업 단계 · {state.Actor}국"
                : state.Phase == MatchPhase.AgendaResearch ? $"의무 연구 · {state.Actor}국"
                : active == null ? "현재 행동국의 차례를 기다리는 중" : "");
            exchange.text = $"거래소\n적립금 {state.Fund}G   |   소유국 {GameScreenText.Country(state.ExchangeOwner, "없음")}";
            militaryResult.gameObject.SetActive(result != null);
            if (result != null)
            {
                normalBoard.SetActive(false);
                specialBoard.SetActive(false);
                militaryResult.text = $"{victory} · 승리국 {result.Winner}\n\n" +
                    string.Join("\n\n", result.Ranking.Select((id, index) =>
                {
                    var player = state.Seats.Single(seat => seat.Id == id);
                    string ledger = string.Join(" · ", player.VictoryPointsBySource.Where(entry => entry.Value != 0)
                        .Select(entry => $"{ScoreSource(entry.Key)} {entry.Value}"));
                    return $"{index + 1}. {id}   |   군사력 {player.Military}   연구 {player.Research}   산업 {player.Industry}\n" +
                        $"지지율 {player.Support}%   |   골드 {player.Gold} (+{player.GoldProduction})   원유 {player.Oil} (+{player.OilProduction})\n" +
                        $"승점 {player.VictoryPoints}" + (ledger.Length == 0 ? "" : $"   |   {ledger}");
                }));
            }
            bool showPhasePanel = showAgenda || showIndustry || settlement;
            normalTab.interactable = result == null && !pendingVictory && !showPhasePanel;
            specialTab.interactable = normalTab.interactable;
            agendaPanel.SetActive(showAgenda);
            industryPanel.SetActive(showIndustry);
            maintenancePanel.SetActive(settlement);
            if (showPhasePanel)
            {
                normalBoard.SetActive(false);
                specialBoard.SetActive(false);
            }
            if (state.Phase == MatchPhase.Development && !normalBoard.activeSelf && !specialBoard.activeSelf)
                normalBoard.SetActive(true);
            if (settlement) RenderMaintenance(state);
            if (showAgenda) RenderAgenda(state);
            if (showIndustry) RenderIndustry(state);
            RenderSpecialActions();
            progressTracks.Render(state);
            for (int i = 0; i < profiles.Length; i++)
            {
                var p = state.Seats[i];
                profiles[i].text = $"{p.Id}국   |   승점 {p.VictoryPoints}\n" +
                    $"골드 {p.Gold} (+{p.GoldProduction})   원유 {p.Oil} (+{p.OilProduction})\n" +
                    $"영향력 {p.Influence}   일꾼 {p.AvailableWorkers}기\n" +
                    $"지지율 {p.Support}%   군사력 {p.Military}";
            }
            foreach (var slot in slots)
            {
                var definition = rules.Actions.Single(action => action.Id == slot.ActionId);
                bool legal = active?.LegalSlots.Contains(slot.ActionId) == true;
                slot.Render(DisplayName(slot.ActionId), definition, state.Slots[slot.ActionId], state.ExchangeOwner, legal);
            }
            exchangeOpen.interactable = active?.CanUseExchange == true;
            reset.interactable = active != null;
            if (IsVoting) RenderVoteControls();
            else confirm.interactable = active != null && state.Phase != MatchPhase.AgendaResearch &&
                port.Check(Make(Move.Confirm)) == null;
            RenderPopups();
        }

        private void RenderMaintenance(PublicSnapshot state)
        {
            var player = state.Seats.Single(seat => seat.Id == state.Actor);
            maintenanceSummary.text = $"군사 유지비 정산 · {state.Actor}국\n보유 원유 {player.Oil}   |   보유 골드 {player.Gold}";
            decreaseMaintenance.interactable = false;
            increaseMaintenance.interactable = false;
            if (active?.SettlementPayment is not MilitaryMaintenance payment) return;

            decreaseMaintenance.interactable = payment.OilCoveredByGold > 0;
            increaseMaintenance.interactable = payment.OilCoveredByGold < active.MaximumMaintenanceCoverage;
            maintenanceSummary.text += $"\n필요 원유 {payment.RequiredOil}   |   골드로 충당할 원유 {payment.OilCoveredByGold} / {active.MaximumMaintenanceCoverage}\n" +
                $"지출 원유 {payment.OilSpent} + 골드 {payment.GoldSpent}   |   적립금 +{payment.FundAdded}G\n" +
                $"군사력 {player.Military} → {payment.MilitaryAfter}";
        }

        private void RenderIndustry(PublicSnapshot state)
        {
            var advance = active?.Industry;
            advanceIndustry.interactable = advance != null && advance.AdvanceFailure == null;
            passIndustry.interactable = advance?.CanPass == true;
            int stage = state.Seats.Single(player => player.Id == state.Actor).Industry;
            industrySummary.text = $"산업 차례 · {state.Actor}국\n현재 단계 {stage}";
            if (advance == null) return;

            if (advance.NextStage is int nextStage)
            {
                var basic = advance.BaseCost;
                var final = advance.FinalCost;
                industrySummary.text += $"   |   다음 단계 {nextStage}\n\n" +
                    $"기본 비용 · {GameScreenText.Cost(basic)}\n" +
                    $"최종 비용 · {GameScreenText.Cost(final)}\n" +
                    $"보상 · 골드 생산력 +{advance.GoldProductionReward} / 원유 생산력 +{advance.OilProductionReward} / 승점 +{advance.VictoryPointsReward}";
            }

            industrySummary.text += "\n\n" + (advance.AdvanceFailure switch
            {
                null => "발전 가능",
                "IndustryAlreadyAdvanced" => "발전 완료",
                "IndustryPassed" => "패스 선택",
                "IndustryMaximum" => "최고 단계 도달",
                "InsufficientResources" => "자원 부족",
                _ => "발전 불가"
            });
        }

        private void RenderAgenda(PublicSnapshot state)
        {
            var card = rules.Agendas.Single(item => item.Id == state.AgendaId);
            var outcome = state.AgendaOutcome switch
            {
                AgendaOutcome.Yes => "찬성 가결",
                AgendaOutcome.No => "반대 가결",
                AgendaOutcome.Void => "안건 무효 · 동률",
                _ => $"투표 중 · {state.Actor}국"
            };
            agendaSummary.text = $"{DisplayName(card.Id)}\n의장 {state.Chair}국\n" +
                $"찬성 · {GameScreenText.AgendaEffects(card.YesEffects)}\n반대 · {GameScreenText.AgendaEffects(card.NoEffects)}\n\n" +
                "투표 순서   " + string.Join("  /  ", state.VoteOrder) + "\n" +
                string.Join("   |   ", state.Votes.Select(vote => $"{vote.Country}  {GameScreenText.Vote(vote.Side)} {vote.Amount}")) +
                $"\n찬성 {state.YesVotes}   /   반대 {state.NoVotes}\n{outcome}";
            if (state.IndustryGoldDiscount > 0)
                agendaSummary.text += $"\n이번 라운드 산업 발전 비용 · 골드 {state.IndustryGoldDiscount} 할인";
            voteDraft.gameObject.SetActive(IsVoting);
            voteQuantity.gameObject.SetActive(IsVoting);
            voteYes.gameObject.SetActive(IsVoting);
            voteNo.gameObject.SetActive(IsVoting);
        }

        private void RenderVoteControls()
        {
            var influence = active.Preview.Seats.Single(player => player.Id == active.Preview.Actor).Influence;
            bool valid = TryVoteAmount(out int amount);
            voteYes.interactable = valid;
            voteNo.interactable = valid;
            confirm.interactable = valid && active.PendingVote.HasValue && amount == active.PendingVoteAmount;
            voteDraft.text = !valid ? $"0~{influence} 사이의 정수를 입력하세요."
                : !active.PendingVote.HasValue ? $"보유 영향력 {influence}   |   찬성 또는 반대를 선택하세요."
                : $"선택 · {GameScreenText.Vote(active.PendingVote.Value)} {active.PendingVoteAmount}   |   남은 영향력 {influence - active.PendingVoteAmount}";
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

        private void RenderSpecialActions()
        {
            var acquisition = rules.Actions.Single(action => action.Id == "S01").Special;
            bool development = active?.Preview.Phase == MatchPhase.Development && !active.MilitaryVictoryPending;
            activateExchange.interactable = development && active.ExchangeActivationFailure == null;
            declareWar.interactable = development && active.DeclarationFailure == null;
            string exchangeState = development ? GameScreenText.Failure(active.ExchangeActivationFailure) : "발동 불가";
            exchangeActivationLabel.text = $"거래소 인수 실행\n{GameScreenText.Cost(acquisition.FixedCost)}\n{exchangeState}";
            var cost = development ? active.Maintenance : default;
            string declarationState = development ? GameScreenText.Failure(active.DeclarationFailure) : "발동 불가";
            declarationLabel.text = development
                ? $"세계대전 선포 실행\n유지비 원유 {cost.RequiredOil} · 지출 원유 {cost.OilSpent} + 골드 {cost.GoldForFullPayment}\n{declarationState}"
                : $"세계대전 선포 실행\n{declarationState}";
        }

        private void RenderPopups()
        {
            bool order = active?.Preview.Phase == MatchPhase.OrderSelection;
            bool mandatory = active?.Preview.Phase == MatchPhase.AgendaResearch;
            bool technology = mandatory || (active != null && active.ChoiceId != Guid.Empty);
            bool purchase = purchaseOpen && active?.CanUseExchange == true;
            bool wasModal = overlay.activeSelf;
            bool informationAvailable = port != null && port.Public.Result == null;
            information.SetMenuInteractable(informationAvailable);
            if ((order || technology || purchase || !informationAvailable) && information.IsOpen)
                information.SetPage(-1);
            bool modal = order || technology || purchase || information.IsOpen;
            if (information.IsOpen) information.Render(port.Public, active);
            orderPopup.SetActive(order);
            purchasePopup.SetActive(purchase);
            technologyPopup.SetActive(technology);
            overlay.SetActive(modal);
            mainInput.interactable = !modal;
            mainInput.blocksRaycasts = !modal;
            if (wasModal != modal && UnityEngine.EventSystems.EventSystem.current != null)
                UnityEngine.EventSystems.EventSystem.current.SetSelectedGameObject(null);
            if (order)
            {
                orderConfirm.interactable = port.Check(Make(Move.Confirm)) == null;
                for (int i = 0; i < orderOptions.Length; i++)
                {
                    orderOptions[i].interactable = active.OrderChoices.Contains(i + 1);
                    string holder = active.Preview.Order[i];
                    orderCaptions[i].text = holder == null ? $"{i+1}" : $"{i+1} · {holder}";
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
                researchConfirm.interactable = mandatory && active.ChoiceId == Guid.Empty;
                technologyTitle.text = mandatory
                    ? $"의무 연구 · {active.Preview.Actor}국 · " +
                        (active.ChoiceId == Guid.Empty ? "연구 확정" : "기술 선택")
                    : "기술 선택";
                for (int i = 0; i < tileOptions.Length; i++)
                {
                    bool visible = i < active.TechnologyChoices.Count;
                    tileOptions[i].gameObject.SetActive(visible);
                    if (!visible) continue;
                    var tile = rules.Technologies.Single(definition => definition.Id == active.TechnologyChoices[i]);
                    tileCaptions[i].text = DisplayName(tile.Id) + "\n" +
                        string.Join(" · ", tile.Effects.Select(GameScreenText.TechnologyEffect));
                }
            }
        }
    }
}
