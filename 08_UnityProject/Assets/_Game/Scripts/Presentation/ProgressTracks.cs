using System;
using System.Collections.Generic;
using System.Linq;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;
using TMPro;
using UnityEngine;

namespace StrategyBoardGame.Presentation
{
    public sealed class ProgressTracks : MonoBehaviour
    {
        [Serializable]
        private sealed class Cell
        {
            [SerializeField] private int position;
            [SerializeField] private TMP_Text occupants;
            [SerializeField] private TMP_Text reward;

            internal int Position => position;

            internal void Show(IEnumerable<string> seats) => occupants.text = string.Join(" ", seats
                .Select(seat => SpriteOrText(occupants, seat, seat)));

            private static string SpriteOrText(TMP_Text label, string name, string text) =>
                label.spriteAsset != null && label.spriteAsset.GetSpriteIndexFromName(name) >= 0
                    ? $"<sprite name=\"{name}\">" : text;

            internal void MarkReward(ResearchReward? definition)
            {
                reward.gameObject.SetActive(definition.HasValue);
                if (definition is not ResearchReward item) return;
                var effect = item.Effect;
                string text = effect.Kind switch
                {
                    EffectKind.Gold => $"+{effect.Amount}G",
                    EffectKind.Oil => $"원유+{effect.Amount}",
                    EffectKind.ChooseTechnology or EffectKind.AcquireFinalTechnology => $"기술 {effect.Amount}",
                    _ => GameScreenText.Effect(effect)
                };
                string icon = SpriteOrText(reward, effect.Kind.ToString(), "");
                reward.text = icon.Length == 0 ? text : $"{icon} {effect.Amount}";
            }
        }

        [SerializeField] private Cell[] research;
        [SerializeField] private Cell[] industry;

        public void Initialize(RuleSet rules)
        {
            Validate(research, rules.Bounds.MinimumResearch, rules.Bounds.MaximumResearch);
            Validate(industry, rules.Bounds.MinimumIndustry, rules.Bounds.MaximumIndustry);
            var rewards = rules.ResearchRewards.ToDictionary(reward => reward.Position);
            foreach (var cell in research)
                cell.MarkReward(rewards.TryGetValue(cell.Position, out var reward) ? reward : null);
        }

        public void Render(PublicSnapshot snapshot)
        {
            foreach (var cell in research)
                cell.Show(snapshot.Seats.Where(seat => seat.Research == cell.Position).Select(seat => seat.Id));
            foreach (var cell in industry)
                cell.Show(snapshot.Seats.Where(seat => seat.Industry == cell.Position).Select(seat => seat.Id));
        }

        private static void Validate(Cell[] cells, int minimum, int maximum)
        {
            if (cells == null || !cells.Select(cell => cell.Position).OrderBy(position => position)
                .SequenceEqual(Enumerable.Range(minimum, maximum - minimum + 1)))
                throw new InvalidOperationException("Saved progress cells do not match the RuleSet bounds.");
        }
    }
}
