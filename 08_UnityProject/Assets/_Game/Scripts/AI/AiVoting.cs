using System;
using System.Collections.Generic;
using System.Linq;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;

namespace StrategyBoardGame.AI
{
    internal sealed partial class AiEvaluation
    {
        private sealed class BallotForecast
        {
            internal readonly Dictionary<string, VoteSide> Ordinary;
            internal readonly Dictionary<string, VoteSide> Contested;
            internal long OrdinaryMargin;
            internal long ContestedMargin;
            internal long PublicCapacity;

            internal BallotForecast(Dictionary<string, VoteSide> known)
            {
                Ordinary = known;
                Contested = new Dictionary<string, VoteSide>(known);
            }
        }

        private readonly Dictionary<VoteSide, BallotForecast> ballots = new();
        private AgendaRule Agenda => rules.Agendas.Single(card => card.Id == board.AgendaId);

        private BallotForecast ForecastVotes(VoteSide side)
        {
            if (ballots.TryGetValue(side, out var cached)) return cached;
            var agenda = Agenda;
            var known = board.Votes.ToDictionary(entry => entry.Country, entry => entry.Side);
            known[self.Id] = side;
            var forecast = new BallotForecast(known);
            foreach (string id in board.VoteOrder.Skip(board.Votes.Count + 1))
            {
                var player = board.Seats.Single(country => country.Id == id);
                double yes = AgendaEffects(agenda.YesEffects, player, VoteSide.Yes);
                double no = AgendaEffects(agenda.NoEffects, player, VoteSide.No);
                double advantage = yes - no;
                VoteSide preferred = advantage > 0 ? VoteSide.Yes : advantage < 0 ? VoteSide.No :
                    board.YesVotes >= board.NoVotes ? VoteSide.Yes : VoteSide.No;
                VoteSide contested = preferred == side && Math.Abs(advantage) < vp ? Opposite(side) : preferred;
                forecast.Ordinary[id] = preferred;
                forecast.Contested[id] = contested;

                int reserve = NextIndustry(player)?.Cost.Influence ?? 0;
                int available = Math.Max(0, player.Influence - reserve);
                forecast.PublicCapacity += player.Influence + (long)(player.Gold / rules.Exchange.InfluencePriceGold);
                if (Math.Abs(advantage) >= AiWeights.VoteEffort)
                    forecast.OrdinaryMargin += Signed(preferred, (available + 1L) / 2);
                forecast.ContestedMargin += Signed(contested, available);
            }
            ballots.Add(side, forecast);
            return forecast;
        }

        internal IEnumerable<long> VoteAmounts(VoteSide side)
        {
            var forecast = ForecastVotes(side);
            long deficit = Signed(Opposite(side), board.YesVotes - board.NoVotes);
            // Each scenario can be tied or flipped at one of these boundaries.
            var boundaries = new[] { deficit, deficit - Signed(side, forecast.OrdinaryMargin),
                deficit - Signed(side, forecast.ContestedMargin) };
            foreach (long threshold in boundaries)
            {
                yield return threshold;
                yield return threshold + 1;
            }
            yield return deficit + forecast.PublicCapacity + 1;
        }

        private double VoteScore(AiCandidate candidate)
        {
            var vote = candidate.Goal;
            var side = vote.Move == Move.VoteYes ? VoteSide.Yes : VoteSide.No;
            var forecast = ForecastVotes(side);
            long margin = board.YesVotes - board.NoVotes + Signed(side, vote.Amount);
            var agenda = Agenda;
            double value = AiWeights.NoVoteForecast * Outcome(agenda, margin, forecast.Ordinary)
                + AiWeights.OrdinaryVoteForecast * Outcome(agenda, margin + forecast.OrdinaryMargin, forecast.Ordinary)
                + AiWeights.ContestedVoteForecast * Outcome(agenda, margin + forecast.ContestedMargin, forecast.Contested);
            var after = candidate.Forecast.Player;
            double goldTarget = (nextIndustry == null ? 0 : PurchaseCost(IndustryCost(self, nextIndustry), self.Oil, self.Influence))
                + turn.Position.Maintenance.GoldForFullPayment;
            return value + GoldValue(after.Gold, goldTarget) - GoldValue(self.Gold, goldTarget)
                + InfluenceValue(after.Influence - vote.Amount) - InfluenceValue(self.Influence)
                - AiWeights.VoteEffort * vote.Amount - AiWeights.PlanStep * (candidate.Plan.Count - 1);
        }

        private double Outcome(AgendaRule agenda, long margin, IReadOnlyDictionary<string, VoteSide> sides)
        {
            if (margin == 0) return 0;
            var effects = margin > 0 ? agenda.YesEffects : agenda.NoEffects;
            double value = AgendaEffects(effects, self, sides[self.Id]);
            double importance = rivals.Sum(RivalImportance);
            foreach (var rival in rivals)
                value -= weights.Competition * RivalImportance(rival) / importance *
                    AgendaEffects(effects, rival, sides[rival.Id]);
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
            }).Sum(effect => AgendaEffect(effect, player));

        private double AgendaEffect(Effect effect, PlayerView player)
        {
            if (effect.Kind == EffectKind.ResearchAdvance) return ResearchGain(player, effect.Amount, sharedAgenda: true);
            if (effect.Kind == EffectKind.ReduceIndustryGoldCost && NextIndustry(player) is IndustryRule stage)
            {
                var cost = IndustryCost(player, stage);
                double readiness = IndustryReadiness(player, IndustryBudget(player), cost);
                return EffectValue(effect, player) * readiness;
            }
            if (effect.Kind is EffectKind.Gold or EffectKind.ForceGoldLoss)
            {
                if (effect.Kind == EffectKind.Gold && player.Support < rules.Politics.NonRiotSupportThreshold) return 0;
                var stageCost = NextIndustry(player) is IndustryRule next ? IndustryCost(player, next) : default;
                double target = PurchaseCost(stageCost, player.Oil, player.Influence) +
                    turn.MaintenanceByCountry[player.Id].GoldForFullPayment;
                double amount = effect.Kind == EffectKind.Gold ? effect.Amount : -(double)effect.Amount;
                return GoldValue(Math.Max(0, player.Gold + amount), target) - GoldValue(player.Gold, target);
            }
            return EffectValue(effect, player);
        }

        private static VoteSide Opposite(VoteSide side) => side == VoteSide.Yes ? VoteSide.No : VoteSide.Yes;
        private static long Signed(VoteSide side, long amount) => side == VoteSide.Yes ? amount : -amount;
    }
}
