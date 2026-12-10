using System;
using System.Linq;

namespace StrategyBoardGame.Domain
{
    public sealed class IndustryAdvance
    {
        public int CurrentStage { get; }
        public int? NextStage { get; }
        public Cost BaseCost { get; }
        public Cost FinalCost { get; }
        public int GoldProductionReward { get; }
        public int OilProductionReward { get; }
        public int VictoryPointsReward { get; }
        public string AdvanceFailure { get; }
        public bool AdvancedThisRound { get; }
        public bool Passed { get; }
        public bool CanPass => !Passed && !AdvancedThisRound;

        internal IndustryAdvance(PlayerState player, IndustryRule next, long goldDiscount, bool passed)
        {
            CurrentStage = player.Industry;
            AdvancedThisRound = player.IndustryAdvancedThisRound;
            Passed = passed;
            NextStage = next?.Stage;
            if (next != null)
            {
                BaseCost = next.Cost;
                FinalCost = new Cost((int)Math.Max(0, BaseCost.Gold - goldDiscount),
                    BaseCost.Oil, BaseCost.Influence);
                GoldProductionReward = next.Rewards.FirstOrDefault(effect => effect.Kind == EffectKind.GoldProduction).Amount;
                OilProductionReward = next.Rewards.FirstOrDefault(effect => effect.Kind == EffectKind.OilProduction).Amount;
                VictoryPointsReward = next.Rewards.FirstOrDefault(effect => effect.Kind == EffectKind.VictoryPoints).Amount;
            }

            if (AdvancedThisRound) AdvanceFailure = "IndustryAlreadyAdvanced";
            else if (Passed) AdvanceFailure = "IndustryPassed";
            else if (next == null) AdvanceFailure = "IndustryMaximum";
            else if (player.Gold < FinalCost.Gold || player.Oil < FinalCost.Oil ||
                player.Influence < FinalCost.Influence)
                AdvanceFailure = "InsufficientResources";
            else if ((long)player.GoldProduction + GoldProductionReward > int.MaxValue ||
                (long)player.OilProduction + OilProductionReward > int.MaxValue ||
                player.Points.Values.Sum(points => (long)points) + VictoryPointsReward > int.MaxValue)
                AdvanceFailure = "ArithmeticOverflow";
        }
    }

    internal sealed partial class GameState
    {
        private bool industryPassed;

        internal IndustryAdvance QuoteIndustryAdvance()
        {
            if (Phase != MatchPhase.Industry) throw new InvalidOperationException("WrongPhase");
            var player = Players[Actor];
            var next = Rules.Industries.FirstOrDefault(rule => rule.Stage == player.Industry + 1);
            long goldDiscount = IndustryGoldDiscount;
            if (Tiles["T2-01"] == player.Id)
                goldDiscount += Rules.Technologies.Single(tile => tile.Id == "T2-01").Effects.Single().Amount;

            return new IndustryAdvance(player, next, goldDiscount, industryPassed);
        }

        internal void AdvanceIndustry()
        {
            var advance = QuoteIndustryAdvance();
            if (advance.AdvanceFailure != null) throw new InvalidOperationException(advance.AdvanceFailure);

            var player = Players[Actor];
            player.Gold -= advance.FinalCost.Gold;
            player.Oil -= advance.FinalCost.Oil;
            player.Influence -= advance.FinalCost.Influence;
            player.Industry = advance.NextStage.Value;
            player.GoldProduction += advance.GoldProductionReward;
            player.OilProduction += advance.OilProductionReward;
            player.Points.Add($"Industry {player.Industry}", advance.VictoryPointsReward);
            player.IndustryAdvancedThisRound = true;
        }

        internal void PassIndustry()
        {
            if (Phase != MatchPhase.Industry) throw new InvalidOperationException("WrongPhase");
            if (Players[Actor].IndustryAdvancedThisRound) throw new InvalidOperationException("IndustryAlreadyAdvanced");
            if (industryPassed) throw new InvalidOperationException("IndustryPassed");
            industryPassed = true;
        }

        private void ConfirmIndustry()
        {
            if (!industryPassed && !Players[Actor].IndustryAdvancedThisRound)
                throw new InvalidOperationException("IndustryDecisionRequired");

            industryPassed = false;
            int next = Array.IndexOf(Order, Actor) + 1;
            if (next < Order.Length)
            {
                Actor = Order[next];
                return;
            }

            Phase = MatchPhase.MilitaryMaintenance;
            AdvanceMaintenance();
        }
    }
}
