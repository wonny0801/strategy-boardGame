using System;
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
        [SerializeField] private ProgressTracks progressTracks;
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
        private ActiveTurnView active;
        private bool purchaseOpen, submitting, refreshPending, aiMatch;
        private string aiFailure;

        public void Initialize(RuleSet definition)
        {
            rules = definition ?? throw new ArgumentNullException(nameof(definition));
            progressTracks.Initialize(rules);
            if (slots.Length != rules.Actions.Count || !slots.Select(slot => slot.ActionId).OrderBy(id => id)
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

        public void Fail(string message)
        {
            mainInput.interactable = false;
            overlay.SetActive(false);
            status.text = message;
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
                purchaseLimit.text = "Enter a whole number of 0 or more.";
                return;
            }
            Submit(move, amount);
        }

        private Command Make(Move move, int amount = 0, string target = null)
            => new Command(active.MatchId, active.Preview.Actor, active.Turn, active.Token, Guid.NewGuid(),
                move, amount, target, move == Move.ChooseTechnology ? active.ChoiceId : Guid.Empty);

        private void Submit(Move move, int amount = 0, string target = null)
        {
            if (!isActiveAndEnabled || active == null || submitting || port.Public.Actor != active.Preview.Actor) return;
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
                status.text = error;
                if (purchaseOpen) purchaseLimit.text = error;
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
            hud.text = $"Round {state.Round}   |   {state.Phase}   |   Seat {state.Actor ?? "-"}\n" +
                "Order   " + string.Join("  /  ", state.Order.Select(id => id ?? "-"));
            bool showAgenda = state.Phase is MatchPhase.AgendaVoting or MatchPhase.AgendaResearch;
            bool showIndustry = state.Phase == MatchPhase.Industry;
            bool settlement = state.Phase == MatchPhase.MilitaryMaintenance;
            bool pendingVictory = active?.MilitaryVictoryPending == true;
            var result = state.Result;
            string victory = result?.Kind == VictoryKind.Military ? "Military victory" : "Normal victory";
            status.text = result != null ? $"{victory} · {result.Winner}"
                : aiFailure ?? (pendingVictory ? "Victory pending · Reset or Confirm"
                : aiMatch && state.Actor != null ? (active == null
                    ? $"AI turn · {state.Actor} · In progress" : $"Your turn · {state.Actor}")
                : settlement ? $"Military upkeep · {state.Actor}"
                : showIndustry ? $"Industry phase · {state.Actor}"
                : state.Phase == MatchPhase.AgendaResearch ? $"Mandatory research · {state.Actor}"
                : active == null ? "Waiting for the active seat" : "");
            exchange.text = $"Exchange owner   {state.ExchangeOwner ?? "None"}\nExchange fund   {state.Fund} G\n" +
                $"Oil   {rules.Exchange.OilPriceGold} G   |   Influence   {rules.Exchange.InfluencePriceGold} G";
            militaryResult.gameObject.SetActive(result != null);
            if (result != null)
            {
                normalBoard.SetActive(false);
                specialBoard.SetActive(false);
                militaryResult.text = $"{victory} · Winner {result.Winner}\n\n" +
                    string.Join("\n\n", result.Ranking.Select((id, index) =>
                {
                    var player = state.Seats.Single(seat => seat.Id == id);
                    string ledger = string.Join(" · ", player.VictoryPointsBySource.Where(entry => entry.Value != 0)
                        .Select(entry => $"{entry.Key} {entry.Value}"));
                    return $"{index + 1}. {id}   |   Military {player.Military}   Research {player.Research}   Industry {player.Industry}\n" +
                        $"Support {player.Support}%   |   G {player.Gold} (+{player.GoldProduction})   Oil {player.Oil} (+{player.OilProduction})\n" +
                        $"VP {player.VictoryPoints}" + (ledger.Length == 0 ? "" : $"   |   {ledger}");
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
                profiles[i].text = $"{p.Id}   |   {p.VictoryPoints} VP\n" +
                    $"G {p.Gold} (+{p.GoldProduction})   Oil {p.Oil} (+{p.OilProduction})\n" +
                    $"Influence {p.Influence}   Workers {p.AvailableWorkers}\n" +
                    $"Support {p.Support}%   Military {p.Military}";
            }
            foreach (var slot in slots)
            {
                var definition = rules.Actions.Single(action => action.Id == slot.ActionId);
                bool legal = active?.LegalSlots.Contains(slot.ActionId) == true;
                var cost = definition.PlacementCost;
                string occupancy = state.Slots[slot.ActionId];
                string stateText = definition.Special.Kind == SpecialKind.ExchangeAcquisition && state.ExchangeOwner != null
                    ? $"Closed · {state.ExchangeOwner}"
                    : occupancy != null ? $"Occupied · {occupancy}" : legal ? "Available" : "Unavailable now";
                string effect = string.Join(" · ", definition.Effects.Select(value =>
                    value.Amount == 0 ? value.Kind.ToString() : $"{value.Kind} +{value.Amount}"));
                slot.Caption.text = $"{slot.ActionId}   |   {definition.Workers} worker(s)\n" +
                    $"Cost {cost.Gold} G / {cost.Oil} O / {cost.Influence} I\n{effect}\n{stateText}";
                slot.Button.interactable = legal;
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
            maintenanceSummary.text = $"Military upkeep · {state.Actor}\nOil held {player.Oil}   |   Gold held {player.Gold}";
            decreaseMaintenance.interactable = false;
            increaseMaintenance.interactable = false;
            if (active?.SettlementPayment is not MilitaryMaintenance payment) return;

            decreaseMaintenance.interactable = payment.OilCoveredByGold > 0;
            increaseMaintenance.interactable = payment.OilCoveredByGold < active.MaximumMaintenanceCoverage;
            maintenanceSummary.text += $"\nOil required {payment.RequiredOil}   |   Gold coverage {payment.OilCoveredByGold} / {active.MaximumMaintenanceCoverage}\n" +
                $"Pay {payment.OilSpent} oil + {payment.GoldSpent} G   |   Fund +{payment.FundAdded} G\n" +
                $"Military {player.Military} → {payment.MilitaryAfter}";
        }

        private void RenderIndustry(PublicSnapshot state)
        {
            var advance = active?.Industry;
            advanceIndustry.interactable = advance != null && advance.AdvanceFailure == null;
            passIndustry.interactable = advance?.CanPass == true;
            int stage = state.Seats.Single(player => player.Id == state.Actor).Industry;
            industrySummary.text = $"Industry turn · {state.Actor}\nCurrent stage   {stage}";
            if (advance == null) return;

            if (advance.NextStage is int nextStage)
            {
                var basic = advance.BaseCost;
                var final = advance.FinalCost;
                industrySummary.text += $"   |   Next stage   {nextStage}\n\n" +
                    $"Base cost   {basic.Gold} G / {basic.Oil} O / {basic.Influence} I\n" +
                    $"Final cost   {final.Gold} G / {final.Oil} O / {final.Influence} I\n" +
                    $"Reward   +{advance.GoldProductionReward} G production / +{advance.OilProductionReward} O production / +{advance.VictoryPointsReward} VP";
            }

            industrySummary.text += "\n\n" + (advance.AdvanceFailure switch
            {
                null => "Advancement available",
                "IndustryAlreadyAdvanced" => "Advancement complete",
                "IndustryPassed" => "Pass selected",
                "IndustryMaximum" => "Maximum stage reached",
                "InsufficientResources" => "Insufficient resources",
                _ => "Advancement unavailable"
            });
        }

        private void RenderAgenda(PublicSnapshot state)
        {
            var card = rules.Agendas.Single(item => item.Id == state.AgendaId);
            var outcome = state.AgendaOutcome switch
            {
                AgendaOutcome.Yes => "Yes passed",
                AgendaOutcome.No => "No passed",
                AgendaOutcome.Void => "Void · tied vote",
                _ => $"Voting · {state.Actor}"
            };
            agendaSummary.text = $"{card.Id}\nChair   {state.Chair}\n" +
                $"Yes   {DescribeEffects(card.YesEffects)}\nNo   {DescribeEffects(card.NoEffects)}\n\n" +
                "Vote order   " + string.Join("  /  ", state.VoteOrder) + "\n" +
                string.Join("   |   ", state.Votes.Select(vote => $"{vote.Country}  {vote.Side} {vote.Amount}")) +
                $"\nYes {state.YesVotes}   /   No {state.NoVotes}\n{outcome}";
            if (state.IndustryGoldDiscount > 0)
                agendaSummary.text += $"\nIndustry gold discount   {state.IndustryGoldDiscount} G";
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
            voteDraft.text = !valid ? $"Enter whole votes from 0 to {influence}"
                : !active.PendingVote.HasValue ? $"Influence available   {influence}   |   Choose Yes or No"
                : $"Selected   {active.PendingVote} {active.PendingVoteAmount}   |   Influence left   {influence - active.PendingVoteAmount}";
        }

        private static string DescribeEffects(System.Collections.Generic.IReadOnlyList<Effect> effects)
        {
            if (effects.Count == 0) return "No effect";
            return string.Join("  ·  ", effects.Select(effect =>
            {
                string target = effect.Target switch
                {
                    EffectTarget.AllCountries => "All countries",
                    EffectTarget.Chair => "Chair",
                    EffectTarget.YesVoters => "Yes voters",
                    EffectTarget.NoVoters => "No voters",
                    _ => effect.Target.ToString()
                };
                string change = effect.Kind switch
                {
                    EffectKind.Gold => $"+{effect.Amount} G",
                    EffectKind.ForceGoldLoss => $"-{effect.Amount} G",
                    EffectKind.Military => $"+{effect.Amount} military",
                    EffectKind.ForceOilLoss => $"-{effect.Amount} oil",
                    EffectKind.ResearchAdvance => $"+{effect.Amount} research",
                    EffectKind.ForceSupportLoss => $"-{effect.Amount} support points",
                    EffectKind.ReduceIndustryGoldCost => $"-{effect.Amount} G industry cost this round",
                    _ => $"{effect.Kind} {effect.Amount}"
                };
                return $"{target}  {change}";
            }));
        }

        private void RenderSpecialActions()
        {
            var acquisition = rules.Actions.Single(action => action.Id == "S01").Special;
            bool development = active?.Preview.Phase == MatchPhase.Development && !active.MilitaryVictoryPending;
            activateExchange.interactable = development && active.ExchangeActivationFailure == null;
            declareWar.interactable = development && active.DeclarationFailure == null;
            string exchangeState = development ? active.ExchangeActivationFailure ?? "Ready" : "Unavailable";
            exchangeActivationLabel.text = $"Acquire exchange\n{acquisition.FixedCost.Gold} G + {acquisition.FixedCost.Oil} oil\n{exchangeState}";
            var cost = development ? active.Maintenance : default;
            string declarationState = development ? active.DeclarationFailure ?? "Ready" : "Unavailable";
            declarationLabel.text = development
                ? $"Declare war\nMaintenance {cost.RequiredOil} oil · pay {cost.OilSpent} oil + {cost.GoldForFullPayment} G\n{declarationState}"
                : $"Declare war\n{declarationState}";
        }

        private void RenderPopups()
        {
            bool order = active?.Preview.Phase == MatchPhase.OrderSelection;
            bool mandatory = active?.Preview.Phase == MatchPhase.AgendaResearch;
            bool technology = mandatory || (active != null && active.ChoiceId != Guid.Empty);
            bool purchase = purchaseOpen && active?.CanUseExchange == true;
            bool wasModal = overlay.activeSelf;
            bool modal = order || technology || purchase;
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
                purchaseLimit.text = $"Maximum  Oil {active.MaximumOilPurchase}   /   Influence {active.MaximumInfluencePurchase}";
                buyOil.interactable = active.MaximumOilPurchase > 0;
                buyInfluence.interactable = active.MaximumInfluencePurchase > 0;
            }
            if (technology)
            {
                researchConfirm.gameObject.SetActive(mandatory);
                researchConfirm.interactable = mandatory && active.ChoiceId == Guid.Empty;
                technologyTitle.text = mandatory
                    ? $"Mandatory research · {active.Preview.Actor} · " +
                        (active.ChoiceId == Guid.Empty ? "Confirm" : "Choose a technology")
                    : "Choose a technology";
                for (int i = 0; i < tileOptions.Length; i++)
                {
                    bool visible = i < active.TechnologyChoices.Count;
                    tileOptions[i].gameObject.SetActive(visible);
                    if (!visible) continue;
                    var tile = rules.Technologies.Single(definition => definition.Id == active.TechnologyChoices[i]);
                    tileCaptions[i].text = tile.Id + "  " +
                        string.Join(" · ",tile.Effects.Select(effect => $"{effect.Kind} {effect.Amount} ({effect.Timing})"));
                }
            }
        }
    }
}
