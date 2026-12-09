using System;
using System.Collections.Generic;
using System.Linq;

namespace StrategyBoardGame.Domain
{
    internal sealed partial class GameState
    {
        internal readonly struct EffectFrame
        {
            internal readonly EffectKind Kind;
            internal readonly int Amount;
            internal readonly bool FromSlot;
            internal EffectFrame(EffectKind kind, int amount, bool fromSlot)
            {
                Kind = kind;
                Amount = amount;
                FromSlot = fromSlot;
            }
        }

        internal List<EffectFrame> Frames = new();
        internal int ChoiceTier;
        internal Guid ChoiceId;
        internal IEnumerable<TechnologyRule> Candidates => Rules.Technologies.Where(tile =>
            tile.Tier == ChoiceTier && Tiles[tile.Id] == null);

        private void PushEffects(IReadOnlyList<Effect> effects, bool fromSlot)
        {
            for (int i = effects.Count - 1; i >= 0; i--)
            {
                var effect = effects[i];
                if (!fromSlot && effect.Timing != EffectTiming.OnAcquisition) continue;
                Frames.Add(new EffectFrame(effect.Kind, effect.Amount, fromSlot));
            }
        }

        private void Resolve()
        {
            var player = Players[Actor];
            while (Frames.Count > 0 && ChoiceTier == 0)
            {
                var frame = Frames[Frames.Count - 1];
                Frames.RemoveAt(Frames.Count - 1);
                if (frame.Kind == EffectKind.ResearchAdvance)
                {
                    if (frame.Amount <= 0 || player.Research >= Rules.Bounds.MaximumResearch) continue;
                    if (frame.Amount > 1)
                        Frames.Add(new EffectFrame(frame.Kind, frame.Amount - 1, frame.FromSlot));
                    Advance(player);
                }
                else Apply(player, new Effect(frame.Kind, frame.Amount, EffectTarget.ActingCountry, EffectTiming.Immediate), frame.FromSlot);
            }
        }

        private void Advance(PlayerState player)
        {
            player.Research++;
            var reward = Rules.ResearchRewards.FirstOrDefault(item => item.Position == player.Research);
            if (reward.Position != player.Research || !player.Claimed.Add(player.Research)) return;
            var effect = reward.Effect;
            if (effect.Kind == EffectKind.ChooseTechnology)
            {
                if (Rules.Technologies.Any(t => t.Tier == effect.Amount && Tiles[t.Id] == player.Id)) return;
                ChoiceTier = effect.Amount;
                if (Candidates.Any()) ChoiceId = Guid.NewGuid();
                else ChoiceTier = 0;
            }
            else if (effect.Kind == EffectKind.AcquireFinalTechnology)
            {
                var final = Rules.Technologies.Single(t => t.Tier == effect.Amount);
                if (Tiles[final.Id] == null) Acquire(final, player);
            }
            else Apply(player, effect, false);
        }

        private void Acquire(TechnologyRule tile, PlayerState player)
        {
            Tiles[tile.Id] = player.Id;
            PushEffects(tile.Effects, false);
        }

        internal void Choose(string tileId, Guid request)
        {
            if (ChoiceTier == 0 || request != ChoiceId) throw new InvalidOperationException("InvalidChoice");
            var tile = Candidates.FirstOrDefault(item => item.Id == tileId);
            if (tile == null) throw new InvalidOperationException("UnavailableTechnology");
            Acquire(tile, Players[Actor]);
            ChoiceId = Guid.Empty;
            ChoiceTier = 0;
            Resolve();
        }
    }
}
