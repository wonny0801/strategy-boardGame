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
        private GameSession.ActorPort port;
        private RuleSet rules;
        private ActiveTurnView active;
        private bool purchaseOpen, submitting, refreshPending;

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
            foreach (var save in new[] { confirm, orderConfirm })
                save.onClick.AddListener(() => Submit(Move.Confirm));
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

        public void Bind(GameSession.ActorPort next)
        {
            Unsubscribe();
            port = next;
            purchaseOpen = false;
            status.text = "";
            if (port == null) return;
            port.PublicChanged += RequestRefresh;
            port.PrivateChanged += RequestRefresh;
            RequestRefresh();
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
            if (overlay.activeSelf || port?.Public.Result != null || active?.MilitaryVictoryPending == true) return;
            normalBoard.SetActive(!special);
            specialBoard.SetActive(special);
        }

        private void ShowPurchase(bool open)
        {
            if (open && (active == null || overlay.activeSelf || active.MilitaryVictoryPending ||
                active.Preview.Phase != MatchPhase.Development))
                return;
            purchaseOpen = open;
            RenderPopups();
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
            if (active == null || submitting) return;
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
            active = port.Active;
            var state = active?.Preview ?? port.Public;
            hud.text = $"Round {state.Round}   |   {state.Phase}   |   Seat {state.Actor ?? "-"}\n" +
                "Order   " + string.Join("  /  ", state.Order.Select(id => id ?? "-"));
            bool locked = state.Phase == MatchPhase.AgendaBoundary;
            bool pendingVictory = active?.MilitaryVictoryPending == true;
            var result = state.Result;
            status.text = result != null ? "Military victory confirmed"
                : pendingVictory ? "Victory pending · Reset or Confirm"
                : locked ? "Agenda boundary · later stages unavailable"
                : active == null ? "Waiting for the active seat" : "";
            exchange.text = $"Exchange owner   {state.ExchangeOwner ?? "None"}\nExchange fund   {state.Fund} G\n" +
                $"Oil   {rules.Exchange.OilPriceGold} G   |   Influence   {rules.Exchange.InfluencePriceGold} G";
            militaryResult.gameObject.SetActive(result != null);
            if (result != null)
            {
                normalBoard.SetActive(false);
                specialBoard.SetActive(false);
                militaryResult.text = "Military victory\n" + string.Join("\n\n", result.Ranking.Select((id, index) =>
                {
                    var player = state.Seats.Single(seat => seat.Id == id);
                    string ledger = string.Join(" · ", player.VictoryPointsBySource.Select(entry => $"{entry.Key} {entry.Value}"));
                    return $"{index + 1}. {id}   |   Military {player.Military}   Research {player.Research}   Industry {player.Industry}\n" +
                        $"VP {player.VictoryPoints}   |   {ledger}";
                }));
            }
            normalTab.interactable = result == null && !pendingVictory;
            specialTab.interactable = result == null && !pendingVictory;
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
            exchangeOpen.interactable = active != null && state.Phase == MatchPhase.Development && !pendingVictory;
            reset.interactable = active != null;
            confirm.interactable = active != null && port.Check(Make(Move.Confirm)) == null;
            RenderPopups();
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
            bool technology = active != null && active.ChoiceId != Guid.Empty;
            bool purchase = purchaseOpen && active != null && !active.MilitaryVictoryPending && !order && !technology;
            bool modal = order || technology || purchase;
            orderPopup.SetActive(order);
            purchasePopup.SetActive(purchase);
            technologyPopup.SetActive(technology);
            overlay.SetActive(modal);
            mainInput.interactable = !modal;
            mainInput.blocksRaycasts = !modal;
            if (UnityEngine.EventSystems.EventSystem.current != null)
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
