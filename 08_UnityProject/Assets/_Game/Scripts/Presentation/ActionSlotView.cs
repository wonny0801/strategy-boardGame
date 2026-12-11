using System.Linq;
using StrategyBoardGame.Domain;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace StrategyBoardGame.Presentation
{
    public sealed class ActionSlotView : MonoBehaviour
    {
        [SerializeField] private string actionId;
        [SerializeField] private Button button;
        [SerializeField] private TMP_Text caption, workers, cost, effects, occupant, availability;
        [SerializeField] private Image firstFieldIcon, secondFieldIcon;

        public string ActionId => actionId;
        public Button Button => button;
        public TMP_Text Caption => caption;
        public TMP_Text Occupant => occupant;
        public TMP_Text Availability => availability;

        internal bool HasRequiredReferences => button != null && caption != null && workers != null &&
            cost != null && effects != null && occupant != null && availability != null &&
            firstFieldIcon != null && secondFieldIcon != null;

        internal void Render(string title, ActionRule definition, string occupyingCountry, string exchangeOwner, bool legal)
        {
            caption.text = title;
            workers.text = $"일꾼 {definition.Workers}기";
            bool acquisition = definition.Special.Kind == SpecialKind.ExchangeAcquisition;
            string placement = GameScreenText.Cost(definition.PlacementCost);
            string purchase = acquisition ? GameScreenText.Cost(definition.Special.FixedCost) : "";
            cost.text = placement.Length > 0 ? $"비용 · {placement}"
                : purchase.Length > 0 ? $"인수 · {purchase}" : "";
            effects.text = acquisition
                ? $"영구 소유권 · 승점 +{definition.Special.Effect.Amount}"
                : string.Join("\n", definition.Effects.Select(GameScreenText.Effect));
            bool closed = acquisition && exchangeOwner != null;
            occupant.text = closed ? $"소유 {GameScreenText.Country(exchangeOwner)}"
                : occupyingCountry != null ? $"점유 {GameScreenText.Country(occupyingCountry)}"
                : definition.Occupancy == Occupancy.Unlimited ? "무제한" : "";
            availability.text = closed ? "폐쇄" : legal ? "선택 가능" : "선택 불가";
            button.interactable = legal;
        }
    }
}
