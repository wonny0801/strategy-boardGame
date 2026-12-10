using System;
using System.Linq;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;

namespace StrategyBoardGame.AI
{
    public sealed class StrategicAiPolicy : IAiPolicy
    {
        private readonly ulong seed;
        private readonly AiWeights weights;

        public StrategicAiPolicy(ulong seed = 0, AiWeights weights = null)
        {
            this.seed = seed;
            this.weights = weights ?? new AiWeights();
        }

        public double Evaluate(AiDecisionContext context, AiCandidate candidate) =>
            new AiEvaluation(context, weights).Score(candidate);

        public AiAction? Choose(AiDecisionContext context)
        {
            var evaluation = new AiEvaluation(context, weights);
            return context.Candidates.Select((candidate, index) =>
                    (candidate.Action, Score: evaluation.Score(candidate), Tie: Tie(context.Turn.Turn, index)))
                .OrderByDescending(item => item.Score).ThenBy(item => item.Tie)
                .Select(item => (AiAction?)item.Action).FirstOrDefault();
        }

        // Stateless seed-based tie breaking. Command IDs, tokens and the rules RNG never enter scoring.
        private ulong Tie(long turn, int index)
        {
            unchecked
            {
                ulong value = seed + 0x9e3779b97f4a7c15UL * (ulong)turn + (ulong)index;
                value = (value ^ (value >> 30)) * 0xbf58476d1ce4e5b9UL;
                value = (value ^ (value >> 27)) * 0x94d049bb133111ebUL;
                return value ^ (value >> 31);
            }
        }
    }

    internal sealed partial class AiEvaluation
    {
        private readonly AiWeights weights;
        private readonly ActiveTurnView turn;
        private readonly PublicSnapshot board;
        private readonly RuleSet rules;
        private readonly PlayerView self;
        private readonly PlayerView[] rivals;
        private readonly string[] order;
        private readonly int remaining;
        private readonly double progress;
        private readonly double vp;
        private readonly double gold;
        private readonly IndustryRule nextIndustry;
        private readonly RankAward award;

        internal AiEvaluation(AiDecisionContext context, AiWeights weights)
        {
            this.weights = weights;
            turn = context.Turn;
            board = turn.Preview;
            rules = context.Rules;
            self = turn.Position.Player;
            rivals = board.Seats.Where(player => player.Id != self.Id).ToArray();
            order = board.Order.ToArray();
            remaining = rules.Rounds - board.Round;
            progress = (double)(board.Round - 1) / Math.Max(1, rules.Rounds - 1);
            vp = weights.VictoryPoints * (1 + AiWeights.LatePointsBonus * progress);
            gold = weights.Gold * (1 - AiWeights.LateTreasuryDiscount * progress);
            nextIndustry = NextIndustry(self);
            award = rules.RankAwards.Single(item => item.FirstRound <= board.Round && item.LastRound >= board.Round);
        }

        internal double Score(AiCandidate candidate)
        {
            var goal = candidate.Goal;
            var after = candidate.Forecast;
            if (after.MilitaryVictoryPending) return double.PositiveInfinity;
            if (goal.Move == Move.SelectOrder) return OrderScore(goal.Amount);
            if (goal.Move is Move.VoteYes or Move.VoteNo) return VoteScore(candidate);
            if (board.Phase == MatchPhase.MilitaryMaintenance) return MaintenanceScore(after.SettlementPayment.Value);
            if (goal.Move is Move.Confirm or Move.PassIndustry) return 0;

            var placement = candidate.Plan.FirstOrDefault(action => action.Move == Move.Place);
            var rule = placement.Target == null ? null : rules.Actions.Single(action => action.Id == placement.Target);
            double score = PositionDelta(after);
            if (goal.Move == Move.AdvanceIndustry && remaining > 0 && NextIndustry(after.Player) != null)
                score += AiWeights.IndustryOpportunity * Math.Min(remaining, rules.Bounds.MaximumIndustry - after.Player.Industry);

            if (after.ExchangeOwner == self.Id && turn.Position.ExchangeOwner != self.Id)
                score += ExchangeIncome(after.Fund);
            else if (rule?.Special.Kind == SpecialKind.ExchangeAcquisition)
                score += ReserveExchange(rule);
            else if (rule?.Special.Kind == SpecialKind.WorldWarDeclaration)
                score += ReserveDeclaration(after);

            if (rule != null)
            {
                score /= 1 + AiWeights.WorkerEfficiency * (rule.Workers - 1);
            }
            return score - AiWeights.PlanStep * (candidate.Plan.Count - 1);
        }

        private IndustryRule NextIndustry(PlayerView player) =>
            rules.Industries.FirstOrDefault(stage => stage.Stage == player.Industry + 1);

        private double PositionDelta(TurnPosition after)
        {
            var before = turn.Position;
            var p = after.Player;
            long oilTarget = (nextIndustry?.Cost.Oil ?? 0) + (long)before.Maintenance.RequiredOil;
            double goldTarget = (turn.Industry?.FinalCost.Gold ?? nextIndustry?.Cost.Gold ?? 0)
                + before.Maintenance.GoldForFullPayment;
            double value = GoldValue(p.Gold, goldTarget) - GoldValue(self.Gold, goldTarget)
                + OilValue(p.Oil, oilTarget) - OilValue(self.Oil, oilTarget)
                + InfluenceValue(p.Influence) - InfluenceValue(self.Influence)
                + vp * (p.VictoryPoints - self.VictoryPoints)
                + vp * rules.FinalResearchVictoryPointsPerSpace * (p.Research - self.Research)
                + ResearchProximity(p) - ResearchProximity(self)
                + SupportValue(self, p.Support) - SupportValue(self, self.Support)
                + ProductionValue(p.GoldProduction - self.GoldProduction, p.OilProduction - self.OilProduction, p.Support)
                + AiWeights.Worker * (p.AvailableWorkers - self.AvailableWorkers);

            foreach (string technology in after.OwnedTechnologies.Except(before.OwnedTechnologies))
            {
                var tile = rules.Technologies.Single(item => item.Id == technology);
                value += tile.Effects.Where(effect => effect.Timing != EffectTiming.OnAcquisition)
                    .Sum(effect => EffectValue(effect, p));
            }
            value += AiWeights.DeferredChoice * (ChoiceValue(after.PendingTechnologies, p)
                - ChoiceValue(before.PendingTechnologies, self));
            value += MilitaryValue(after) - MilitaryValue(before);
            return value;
        }

        private double GoldValue(double amount, double target) => gold *
            (Math.Min(amount, target) + AiWeights.SurplusGold * Math.Max(0, amount - target));

        private double OilValue(int amount, long target) => gold * rules.Exchange.OilPriceGold *
            (AiWeights.OilReservePremium * Math.Min(amount, target) + AiWeights.SurplusOil * Math.Max(0, amount - target));

        private double InfluenceValue(int influence)
        {
            int reserve = nextIndustry?.Cost.Influence ?? 0;
            return gold * rules.Exchange.InfluencePriceGold * (AiWeights.IndustryInfluence * Math.Min(influence, reserve)
                + AiWeights.SpareInfluence * Math.Max(0, influence - reserve));
        }

        private double ProductionValue(int goldGain, int oilGain, int support) =>
            remaining * weights.Production * gold * (goldGain * Reliability(support) +
                oilGain * rules.Exchange.OilPriceGold);

        private double Reliability(int support) =>
            support - rules.Politics.SupportLoss >= rules.Politics.NormalSupportThreshold ? 1 : AiWeights.UnreliableProduction;

        private double SupportValue(PlayerView player, int support)
        {
            var politics = rules.Politics;
            int position = Array.IndexOf(order, player.Id);
            bool chair = board.Phase is MatchPhase.OrderSelection or MatchPhase.Development &&
                board.Seats.Where(rival => rival.Id != player.Id).All(rival => support > rival.Support ||
                    (support == rival.Support && position > Array.IndexOf(order, rival.Id)));
            bool produces = support - politics.SupportLoss >= politics.NormalSupportThreshold;
            double income = remaining > 0 && produces ? player.GoldProduction * gold : 0;
            double riot = support < politics.NonRiotSupportThreshold ? AiWeights.RiotRecovery : 0;
            double chairPoints = chair ? vp * politics.ChairVictoryPoints * AiWeights.FutureChair : 0;
            return support * AiWeights.SupportPoint * (remaining > 0 ? 1 : AiWeights.FinalSupport) + income + chairPoints - riot;
        }

        private double ResearchProximity(PlayerView player)
        {
            var reward = rules.ResearchRewards.FirstOrDefault(item => item.Position > player.Research &&
                (item.Effect.Kind is EffectKind.ChooseTechnology or EffectKind.AcquireFinalTechnology) &&
                rules.Technologies.Any(tile => tile.Tier == item.Effect.Amount && board.Tiles[tile.Id] == null) &&
                !rules.Technologies.Any(tile => tile.Tier == item.Effect.Amount && board.Tiles[tile.Id] == player.Id));
            return reward.Position > 0 ? AiWeights.ResearchMilestone /
                (1 + AiWeights.ResearchApproach * (reward.Position - player.Research)) : 0;
        }

        private double ChoiceValue(System.Collections.Generic.IReadOnlyList<string> choices, PlayerView player) =>
            choices.Select(id => rules.Technologies.Single(tile => tile.Id == id).Effects
                .Sum(effect => EffectValue(effect, player))).DefaultIfEmpty(0).Max();

        private double EffectValue(Effect effect, PlayerView player)
        {
            int amount = effect.Amount;
            return effect.Kind switch
            {
                EffectKind.Gold => player.Support >= rules.Politics.NonRiotSupportThreshold ? gold * amount : 0,
                EffectKind.Oil => gold * rules.Exchange.OilPriceGold * amount,
                EffectKind.Influence => gold * rules.Exchange.InfluencePriceGold * AiWeights.SpareInfluence * amount,
                EffectKind.GoldProduction => ProductionValue(amount, 0, player.Support),
                EffectKind.OilProduction => ProductionValue(0, amount, player.Support),
                EffectKind.VictoryPoints => vp * amount,
                EffectKind.TemporaryWorkers => AiWeights.Worker * amount,
                EffectKind.Support => SupportValue(player, Supported(player, amount)) - SupportValue(player, player.Support),
                EffectKind.ResearchAdvance => ResearchGain(player, amount),
                EffectKind.Military => weights.Military * (RankValue(AddedMilitary(player, amount), player.Id)
                    - RankValue(player.Military, player.Id) + AiWeights.ArmyCarryover * amount),
                EffectKind.ReduceNaturalSupportLoss => remaining * gold * amount
                    + (remaining > 0 ? player.GoldProduction * gold *
                        (Reliability(Supported(player, amount)) - Reliability(player.Support)) : 0),
                EffectKind.ReduceIndustryGoldCost => DiscountValue(player, amount, effect.Timing),
                EffectKind.AgendaInfluence => (remaining + (board.AgendaId == null ? 1 : 0))
                    * gold * rules.Exchange.InfluencePriceGold * AiWeights.SpareInfluence * amount,
                EffectKind.ActionMilitaryBonus => weights.Military * amount *
                    (remaining + (double)player.AvailableWorkers / Math.Max(1, player.BaseWorkers)) * AiWeights.ArmyCarryover * 2,
                EffectKind.RoundWorkers => remaining * AiWeights.Worker * amount,
                EffectKind.ReduceMilitaryOilCost => 0, // The current saving is in the engine's maintenance quote.
                EffectKind.ForceGoldLoss => -gold * Math.Min(player.Gold, amount),
                EffectKind.ForceOilLoss => -gold * rules.Exchange.OilPriceGold * Math.Min(player.Oil, amount),
                EffectKind.ForceSupportLoss => SupportValue(player, Supported(player, -amount)) - SupportValue(player, player.Support),
                _ => 0
            };
        }

        private double DiscountValue(PlayerView player, int discount, EffectTiming timing)
        {
            var stages = rules.Industries.Where(stage => stage.Stage > player.Industry)
                .Take(remaining + 1);
            if (timing == EffectTiming.CurrentRoundIndustry)
                return gold * Math.Min(discount, stages.FirstOrDefault()?.Cost.Gold ?? 0);
            return gold * stages.Sum(stage => (double)Math.Min(discount, stage.Cost.Gold)) * weights.Production;
        }

        private int Supported(PlayerView player, int change) =>
            (int)Math.Max(rules.Bounds.MinimumSupport, Math.Min(rules.Bounds.MaximumSupport, (long)player.Support + change));

        private static int AddedMilitary(PlayerView player, int amount) =>
            (int)Math.Min(int.MaxValue, (long)player.Military + amount);

        private double ResearchGain(PlayerView player, int amount)
        {
            int end = (int)Math.Min(rules.Bounds.MaximumResearch, (long)player.Research + amount);
            double result = vp * rules.FinalResearchVictoryPointsPerSpace * (end - player.Research);
            foreach (var reward in rules.ResearchRewards.Where(item => item.Position > player.Research && item.Position <= end))
            {
                if (reward.Effect.Kind == EffectKind.ChooseTechnology)
                {
                    if (rules.Technologies.Any(tile => tile.Tier == reward.Effect.Amount && board.Tiles[tile.Id] == null))
                        result += AiWeights.ResearchMilestone;
                }
                else if (reward.Effect.Kind == EffectKind.AcquireFinalTechnology)
                {
                    var final = rules.Technologies.Single(tile => tile.Tier == reward.Effect.Amount);
                    if (board.Tiles[final.Id] == null)
                        result += final.Effects.Where(effect => effect.Kind == EffectKind.VictoryPoints).Sum(effect => vp * effect.Amount);
                }
                else if (reward.Effect.Kind != EffectKind.ResearchAdvance)
                    result += EffectValue(reward.Effect, player);
            }
            return result;
        }

        private double RankValue(int military, string country)
        {
            if (military == 0) return 0;
            int ahead = board.Seats.Count(player => player.Id != country && player.Military > military);
            int tied = 1 + board.Seats.Count(player => player.Id != country && player.Military == military);
            return vp * award.SharedPoints(ahead, tied);
        }

        private double MilitaryValue(TurnPosition position)
        {
            var quote = position.Maintenance;
            double threat = rivals.Sum(rival => Threat(position.DeclarationMilitaryShortfalls[rival.Id]));
            double carry = AiWeights.ArmyCarryover * quote.MilitaryAfter * (1 + progress);
            double cost = quote.RequiredOil * (double)rules.Exchange.OilPriceGold * gold * AiWeights.MaintenanceCost;
            double futureSaving = Math.Max(0, turn.Position.Maintenance.RequiredOil - quote.RequiredOil)
                * (double)rules.Exchange.OilPriceGold * gold * AiWeights.MaintenanceCost * remaining * weights.Production;
            return weights.Military * (RankValue(quote.MilitaryAfter, self.Id) + carry + futureSaving - cost
                - threat + DeclarationApproach(position));
        }

        private double DeclarationApproach(TurnPosition position)
        {
            var declaration = rules.Actions.Single(action => action.Special.Kind == SpecialKind.WorldWarDeclaration);
            string owner = board.Slots[declaration.Id];
            if (!position.Maintenance.IsFullyPaid || (owner != null && owner != self.Id)) return 0;
            long gap = position.DeclarationMilitaryShortfalls[self.Id];
            return AiWeights.ThreatPreparation * Math.Max(0, 1 - gap / AiWeights.ThreatHorizon);
        }

        private double Threat(long shortfall) =>
            AiWeights.Threat * Math.Max(0, 1 - Math.Max(0, shortfall) / AiWeights.ThreatHorizon);

        private double MaintenanceScore(MilitaryMaintenance payment)
        {
            int retained = payment.MilitaryAfter;
            double threat = rivals.Sum(rival =>
                Threat(turn.Position.DeclarationMilitaryShortfalls[rival.Id] - (self.Military - retained)));
            double carry = retained * AiWeights.ArmyCarryover * (remaining > 0 ? 1 + progress : 0);
            double treasury = GoldValue(self.Gold - payment.GoldSpent, nextIndustry?.Cost.Gold ?? 0);
            double recoupedFund = board.ExchangeOwner == self.Id ? payment.FundAdded * gold : 0;
            return treasury + recoupedFund + weights.Military * (RankValue(retained, self.Id) + carry
                - (remaining > 0 ? threat : 0));
        }

        private double ExchangeIncome(int visibleFund)
        {
            double recurring = remaining * (double)rules.Exchange.RoundFundGold * AiWeights.ExchangeFundForecast;
            double current = self.Military > rivals.Max(player => player.Military) ? visibleFund * AiWeights.FundAlreadyLikely : visibleFund;
            var cost = rules.Actions.Single(action => action.Special.Kind == SpecialKind.ExchangeAcquisition).Special.FixedCost;
            int contenders = rivals.Count(rival => rival.AvailableWorkers > 0 &&
                rival.Gold >= cost.Gold + Math.Max(0, cost.Oil - rival.Oil) * (double)rules.Exchange.OilPriceGold &&
                rival.Influence >= cost.Influence);
            return gold * (current + recurring) + AiWeights.ExchangeRivalDenial * contenders / rivals.Length;
        }

        private double ReserveExchange(ActionRule action)
        {
            if (self.AvailableWorkers <= action.Workers) return 0;
            var cost = action.Special.FixedCost;
            double gap = cost.Gold - (double)self.Gold
                + Math.Max(0, cost.Oil - self.Oil) * (double)rules.Exchange.OilPriceGold
                + Math.Max(0, cost.Influence - self.Influence) * (double)rules.Exchange.InfluencePriceGold;
            int likelyIncome = rules.Actions.Where(slot => board.Slots[slot.Id] == null && slot.Id != action.Id)
                .SelectMany(slot => slot.Effects).Where(effect => effect.Kind == EffectKind.Gold)
                .Select(effect => effect.Amount).DefaultIfEmpty(0).Max();
            if (gap > likelyIncome || (gap > 0 && self.Support < rules.Politics.NonRiotSupportThreshold)) return 0;
            double value = vp * action.Special.Effect.Amount + ExchangeIncome(board.Fund)
                - gold * (cost.Gold + cost.Oil * (double)rules.Exchange.OilPriceGold
                    + cost.Influence * (double)rules.Exchange.InfluencePriceGold);
            return AiWeights.ExchangeReservationDiscount * Math.Max(0, value);
        }

        private double ReserveDeclaration(TurnPosition after)
        {
            if (after.Player.AvailableWorkers == 0) return 0;
            long gap = after.DeclarationMilitaryShortfalls[self.Id];
            int likelyGain = rules.Actions.Where(action => board.Slots[action.Id] == null &&
                action.Workers <= after.Player.AvailableWorkers && action.PlacementCost.Gold <= self.Gold)
                .SelectMany(action => action.Effects).Where(effect => effect.Kind == EffectKind.Military)
                .Select(effect => effect.Amount).DefaultIfEmpty(0).Max();
            return gap <= likelyGain && after.Maintenance.IsFullyPaid ? AiWeights.ThreatPreparation : 0;
        }

        private double OrderScore(int order)
        {
            double Value(ActionRule slot) => (slot.Effects.Sum(effect => EffectValue(effect, self))
                - gold * slot.PlacementCost.Gold) / slot.Workers;
            var desired = rules.Actions.Where(action => action.Occupancy == Occupancy.Exclusive &&
                action.Workers <= self.BaseWorkers && action.PlacementCost.Gold <= self.Gold + (double)self.GoldProduction)
                .Select(action => (Action: action, Value: Value(action)))
                .OrderByDescending(item => item.Value).Take(4).ToArray();
            double competition = 0;
            if (desired.Length > 1)
            {
                var best = desired[0];
                int competitors = rivals.Count(player => player.BaseWorkers >= best.Action.Workers &&
                    player.Gold + (double)player.GoldProduction >= best.Action.PlacementCost.Gold);
                competition = AiWeights.EarlySlotCompetition * (best.Value - desired[desired.Length - 1].Value)
                    * competitors / rivals.Length;
            }
            int chairGap = Math.Abs(self.Support - rivals.Max(player => player.Support));
            double finalGap = Math.Abs(Standing(self) - rivals.Max(Standing));
            double tie = AiWeights.LateTie * (1.0 / (1 + chairGap) + progress / (1 + finalGap));
            double later = (order - 1.0) / rivals.Length;
            return (1 - later) * competition + later * tie;
        }

        private double Standing(PlayerView player) =>
            player.VictoryPoints + (double)rules.FinalResearchVictoryPointsPerSpace * player.Research;
    }
}
