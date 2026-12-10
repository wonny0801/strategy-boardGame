using System;
using System.Collections.Generic;
using System.Linq;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;

namespace StrategyBoardGame.AI
{
    internal sealed partial class AiEvaluation
    {
        private double VoteScore(AiCandidate candidate)
        {
            var agenda = rules.Agendas.Single(card => card.Id == board.AgendaId);
            var vote = candidate.Goal;
            var side = vote.Move == Move.VoteYes ? VoteSide.Yes : VoteSide.No;
            var known = board.Votes.ToDictionary(entry => entry.Country, entry => entry.Side);
            known[self.Id] = side;
            var later = board.VoteOrder.Skip(board.Votes.Count + 1)
                .Select(id => board.Seats.Single(player => player.Id == id)).ToArray();
            var ordinary = new Dictionary<string, VoteSide>(known);
            var contested = new Dictionary<string, VoteSide>(known);
            long margin = board.YesVotes - board.NoVotes + Signed(side, vote.Amount);
            long ordinaryMargin = margin;
            long contestedMargin = margin;

            foreach (var player in later)
            {
                double yes = AgendaEffects(agenda.YesEffects, player, VoteSide.Yes);
                double no = AgendaEffects(agenda.NoEffects, player, VoteSide.No);
                VoteSide preferred = yes > no ? VoteSide.Yes : no > yes ? VoteSide.No : side;
                ordinary[player.Id] = preferred;
                contested[player.Id] = preferred == side && Math.Abs(yes - no) < vp
                    ? Opposite(side) : preferred;
                int industryReserve = NextIndustry(player)?.Cost.Influence ?? 0;
                int available = Math.Max(0, player.Influence - industryReserve);
                if (Math.Abs(yes - no) >= AiWeights.VoteEffort)
                    ordinaryMargin += Signed(preferred, Math.Min(player.Influence, (available + 1L) / 2));
                contestedMargin += Signed(contested[player.Id], available);
            }

            // In the abstention scenario, later voters still select a side for its faction effects.
            double value = AiWeights.NoVoteForecast * Outcome(agenda, margin, ordinary)
                + AiWeights.OrdinaryVoteForecast * Outcome(agenda, ordinaryMargin, ordinary)
                + AiWeights.ContestedVoteForecast * Outcome(agenda, contestedMargin, contested);
            var after = candidate.Forecast.Player;
            double goldTarget = (nextIndustry?.Cost.Gold ?? 0) + turn.Position.Maintenance.GoldForFullPayment;
            return value + GoldValue(after.Gold, goldTarget) - GoldValue(self.Gold, goldTarget)
                + InfluenceValue(after.Influence - vote.Amount) - InfluenceValue(self.Influence)
                - AiWeights.VoteEffort * vote.Amount - AiWeights.PlanStep * (candidate.Plan.Count - 1);
        }

        private double Outcome(AgendaRule agenda, long margin, IReadOnlyDictionary<string, VoteSide> sides)
        {
            if (margin == 0) return 0;
            var effects = margin > 0 ? agenda.YesEffects : agenda.NoEffects;
            double value = AgendaEffects(effects, self, sides[self.Id]);
            double strongest = rivals.Max(Standing);
            foreach (var rival in rivals)
            {
                double proximity = 1 / (1 + (strongest - Standing(rival)) / AiWeights.RivalStandingGap);
                value -= weights.Competition * proximity * AgendaEffects(effects, rival, sides[rival.Id]) / rivals.Length;
            }
            return value;
        }

        private double AgendaEffects(IReadOnlyList<Effect> effects, PlayerView player, VoteSide side) =>
            effects.Where(effect => effect.Target switch
            {
                EffectTarget.AllCountries => true,
                EffectTarget.Chair => board.Chair == player.Id,
                EffectTarget.YesVoters => side == VoteSide.Yes,
                EffectTarget.NoVoters => side == VoteSide.No,
                _ => false
            }).Sum(effect => EffectValue(effect, player));

        private static VoteSide Opposite(VoteSide side) => side == VoteSide.Yes ? VoteSide.No : VoteSide.Yes;
        private static long Signed(VoteSide side, long amount) => side == VoteSide.Yes ? amount : -amount;
    }
}
