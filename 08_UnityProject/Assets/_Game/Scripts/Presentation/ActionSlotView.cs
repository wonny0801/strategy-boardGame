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

        internal void Render(string title, ActionRule definition, string occupyingCountry, string exchangeOwner, bool legal, bool selected)
        {
            caption.text = title;
            workers.text = $"{GameScreenText.Icon(workers, "icon_worker", "일꾼")} {definition.Workers}기";
            bool acquisition = definition.Special.Kind == SpecialKind.ExchangeAcquisition;
            string placement = CostIcons(definition.PlacementCost);
            string purchase = acquisition ? CostIcons(definition.Special.FixedCost) : "";
            cost.text = placement.Length > 0 ? $"비용 · {placement}"
                : purchase.Length > 0 ? $"인수 · {purchase}" : "";
            effects.text = acquisition
                ? $"영구 소유권 · {GameScreenText.Icon(effects, "icon_stat_victory_points", "승점")} +{definition.Special.Effect.Amount}"
                : "보상 · " + string.Join("  ", definition.Effects.Select(EffectIcon));
            bool closed = acquisition && exchangeOwner != null;
            var country = closed ? exchangeOwner : occupyingCountry;
            string token = GameScreenText.CountryToken(occupant, country);
            string countryLabel = $"{token}{GameScreenText.Country(country)}";
            occupant.text = closed ? $"소유 {countryLabel}"
                : occupyingCountry != null ? $"{(definition.Occupancy == Occupancy.Reservation ? "예약" : "점유")} {countryLabel}"
                : definition.Occupancy == Occupancy.Unlimited ? "무제한" : "";
            availability.text = closed ? "폐쇄" : selected ? "선택됨" : legal ? "선택 가능" : "선택 불가";
            button.interactable = legal;
        }

        private string CostIcons(Cost value) => string.Join("  ", new[]
        {
            Item("icon_resource_gold", value.Gold, "G"),
            Item("icon_resource_oil", value.Oil, "원유"),
            Item("icon_resource_influence", value.Influence, "영향력")
        }.Where(item => item.Length > 0));

        private string Item(string icon, int amount, string fallback) => amount == 0 ? "" :
            $"{GameScreenText.Icon(cost, icon, fallback)} {amount}";

        private string EffectIcon(Effect effect)
        {
            var (name, unit) = effect.Kind switch
            {
                EffectKind.Gold => ("icon_resource_gold", ""),
                EffectKind.Oil => ("icon_resource_oil", ""),
                EffectKind.Influence => ("icon_resource_influence", ""),
                EffectKind.GoldProduction => ("icon_production_gold", " 생산"),
                EffectKind.OilProduction => ("icon_production_oil", " 생산"),
                EffectKind.Support => ("icon_stat_approval", "%p"),
                EffectKind.Military => ("icon_stat_military", ""),
                EffectKind.ResearchAdvance => ("icon_stat_research_progress", "칸"),
                EffectKind.TemporaryWorkers => ("icon_worker", "기 임시"),
                EffectKind.VictoryPoints => ("icon_stat_victory_points", "점"),
                _ => (null, null)
            };
            string icon = name == null ? "" : GameScreenText.Icon(effects, name);
            return icon.Length > 0 ? $"{icon} +{effect.Amount}{unit}" : GameScreenText.Effect(effect);
        }
    }
}
