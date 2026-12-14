using System;
using System.Linq;
using StrategyBoardGame.Domain;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace StrategyBoardGame.Presentation
{
    public sealed class ActionSlotView : MonoBehaviour
    {
        [Serializable]
        private sealed class WorkerSlot
        {
            [SerializeField] private Image frame, worker;
            internal Image Image => worker;
            internal bool IsReady => frame != null && worker != null;

            internal void Show(bool needed, Sprite sprite)
            {
                frame.gameObject.SetActive(needed);
                worker.sprite = sprite;
            }
        }

        [SerializeField] private string actionId;
        [SerializeField] private Button button;
        [SerializeField] private TMP_Text caption, cost, effects, occupant, availability;
        [SerializeField] private WorkerSlot firstWorker, secondWorker;
        [SerializeField] private Sprite emptySlot, countryA, countryB, countryC, countryD;
        [SerializeField] private Image firstFieldIcon, secondFieldIcon;

        public string ActionId => actionId;
        public Button Button => button;
        public TMP_Text Caption => caption;
        public TMP_Text Occupant => occupant;
        public TMP_Text Availability => availability;

        internal bool HasRequiredReferences => button != null && caption != null &&
            firstWorker?.IsReady == true && secondWorker?.IsReady == true &&
            emptySlot != null && countryA != null && countryB != null && countryC != null && countryD != null &&
            cost != null && effects != null && occupant != null && availability != null &&
            firstFieldIcon != null && secondFieldIcon != null;

        internal void Render(string title, ActionRule definition, string occupyingCountry, string exchangeOwner, bool legal, bool selected, bool showUnavailable)
        {
            firstWorker.Image.transform.localScale = secondWorker.Image.transform.localScale = Vector3.one;
            caption.text = title;
            bool acquisition = definition.Special.Kind == SpecialKind.ExchangeAcquisition;
            string placement = CostIcons(definition.PlacementCost);
            cost.text = placement.Length > 0 || !acquisition ? placement : CostIcons(definition.Special.FixedCost);
            effects.text = acquisition
                ? $"영구 소유권 · {GameScreenText.Icon(effects, "icon_stat_victory_points", "승점")} +{definition.Special.Effect.Amount}"
                : string.Join("  ", definition.Effects.Select(EffectIcon));
            bool closed = acquisition && exchangeOwner != null;
            bool unlimited = definition.Occupancy == Occupancy.Unlimited;
            string workerCountry = closed || (unlimited && !selected) ? null : occupyingCountry;
            Sprite sprite = WorkerSprite(workerCountry);
            firstWorker.Show(definition.Workers >= 1, sprite);
            secondWorker.Show(definition.Workers >= 2, sprite);

            string country = closed ? exchangeOwner : workerCountry;
            string token = GameScreenText.CountryToken(occupant, country, GameScreenText.Country(country));
            occupant.text = closed ? $"소유 {token}"
                : unlimited ? "무제한"
                : definition.Occupancy == Occupancy.Reservation && country != null ? $"예약 {token}" : "";
            availability.text = closed ? "폐쇄" : selected ? "미확정"
                : showUnavailable && !legal && workerCountry == null ? "선택 불가" : "";
            button.interactable = legal;
        }

        internal void ShowPlacement(string country, int count, float scale)
        {
            var sprite = WorkerSprite(country);
            firstWorker.Show(true, sprite);
            secondWorker.Show(count == 2, sprite);
            firstWorker.Image.transform.localScale = secondWorker.Image.transform.localScale = Vector3.one * scale;
        }

        private Sprite WorkerSprite(string country) => country switch
        {
            "A" => countryA,
            "B" => countryB,
            "C" => countryC,
            "D" => countryD,
            _ => emptySlot
        };

        private string CostIcons(Cost value) => string.Join("  ", new[]
        {
            Item("icon_resource_gold", value.Gold, "G"),
            Item("icon_resource_oil", value.Oil, "원유"),
            Item("icon_resource_influence", value.Influence, "영향력")
        }.Where(item => item.Length > 0));

        private string Item(string icon, int amount, string fallback) => amount == 0 ? "" :
            $"{GameScreenText.Icon(cost, icon, fallback)} −{amount}";

        private string EffectIcon(Effect effect)
        {
            var (name, unit) = effect.Kind switch
            {
                EffectKind.Gold => ("icon_resource_gold", ""),
                EffectKind.Oil => ("icon_resource_oil", ""),
                EffectKind.Influence => ("icon_resource_influence", ""),
                EffectKind.GoldProduction => ("icon_production_gold", ""),
                EffectKind.OilProduction => ("icon_production_oil", ""),
                EffectKind.Support => ("icon_stat_approval", "%p"),
                EffectKind.Military => ("icon_stat_military", ""),
                EffectKind.ResearchAdvance => ("icon_stat_research_progress", "칸"),
                EffectKind.TemporaryWorkers => ("icon_worker", " 임시"),
                EffectKind.VictoryPoints => ("icon_stat_victory_points", "점"),
                _ => (null, null)
            };
            string icon = name == null ? "" : GameScreenText.Icon(effects, name);
            return icon.Length > 0 ? $"{icon} +{effect.Amount}{unit}" : GameScreenText.Effect(effect);
        }
    }
}
