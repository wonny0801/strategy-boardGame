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

        internal AiEvaluation(AiDecisionContext context, AiWeights weights) : this(context.Turn, context.Rules, weights) { }

        internal AiEvaluation(ActiveTurnView turn, RuleSet rules, AiWeights weights)
        {
            this.weights = weights;
            this.turn = turn;
            this.rules = rules;
            board = turn.Preview;
            self = turn.Position.Player;
            rivals = board.Seats.Where(player => player.Id != self.Id).ToArray();
            order = board.Order.ToArray();
            remaining = rules.Rounds - board.Round;
            progress = (double)(board.Round - 1) / Math.Max(1, rules.Rounds - 1);
            vp = weights.VictoryPoints * (1 + AiWeights.LatePointsBonus * progress);
            gold = weights.Gold * (1 - AiWeights.LateTreasuryDiscount * progress);
            nextIndustry = NextIndustry(self);
            award = rules.RankAwards.Single(item => item.FirstRound <= board.Round && item.LastRound >= board.Round);
            AssessCompetition();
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
            double score = PositionDelta(after, rule);
            if (goal.Move == Move.AdvanceIndustry)
            {
                if (remaining > 0 && NextIndustry(after.Player) is IndustryRule next)
                {
                    double budget = after.Player.Gold + ProductionCash(after.Player,
                        Supported(after.Player, -SupportLoss(self)));
                    double readiness = IndustryReadiness(after.Player, budget, IndustryCost(self, next, currentRound: false), currentRound: false);
                    score += AiWeights.IndustryOpportunity * readiness *
                        Math.Min(remaining, rules.Bounds.MaximumIndustry - after.Player.Industry);
                }
                else if (remaining == 0)
                    score -= AiWeights.LastRoundIndustryCost * gold *
                        PurchaseCost(turn.Industry.FinalCost, self.Oil, self.Influence);
            }

            if (after.ExchangeOwner == self.Id && turn.Position.ExchangeOwner != self.Id)
                score += ExchangeIncome(after.Fund);
            else if (rule?.Special.Kind == SpecialKind.ExchangeAcquisition)
                score += ReserveExchange(rule);
            if (rule != null)
            {
                score += SlotCompetition(rule, score);
                score /= 1 + AiWeights.WorkerEfficiency * (rule.Workers - 1);
            }
            return score + MilitaryCounterplay(after, rule) - AiWeights.PlanStep * (candidate.Plan.Count - 1);
        }

        private IndustryRule NextIndustry(PlayerView player) =>
            rules.Industries.FirstOrDefault(stage => stage.Stage == player.Industry + 1);

        private double PositionDelta(TurnPosition after, ActionRule claimed)
        {
            var before = turn.Position;
            var p = after.Player;
            Cost industry = nextIndustry != null && IndustryOpen(self)
                ? turn.Industry?.FinalCost ?? IndustryCost(self, nextIndustry) : default;
            long oilTarget = industry.Oil + (long)before.Maintenance.RequiredOil;
            double goldTarget = PurchaseCost(industry, self.Oil, self.Influence) + before.Maintenance.GoldForFullPayment;
            double chair = ChairProspect(p, p.Support, claimed) - ChairProspect(self, self.Support, null);
            double rank = RankPoints(after.Maintenance.MilitaryAfter, self.Id) - RankPoints(before.Maintenance.MilitaryAfter, self.Id);
            double points = Standing(p) - Standing(self);
            double value = GoldValue(p.Gold, goldTarget) - GoldValue(self.Gold, goldTarget)
                + OilValue(p.Oil, oilTarget) - OilValue(self.Oil, oilTarget)
                + InfluenceValue(p.Influence) - InfluenceValue(self.Influence)
                + vp * points
                + ResearchProximity(p, claimed) - ResearchProximity(self, null)
                + SupportValue(self, p.Support) - SupportValue(self, self.Support)
                + ProductionValue(p.GoldProduction - self.GoldProduction, p.OilProduction - self.OilProduction, p.Support)
                + ChairValue(chair)
                + RankOpportunity(points + chair * rules.Politics.ChairVictoryPoints + rank, after.Maintenance.MilitaryAfter)
                + AiWeights.Worker * (p.AvailableWorkers - self.AvailableWorkers);

            foreach (string technology in after.OwnedTechnologies.Except(before.OwnedTechnologies))
            {
                var tile = rules.Technologies.Single(item => item.Id == technology);
                value += tile.Effects.Where(effect => effect.Timing != EffectTiming.OnAcquisition)
                    .Sum(effect => EffectValue(effect, p));
                value += TileCompetition(tile, p);
            }
            value += AiWeights.DeferredChoice * (ChoiceValue(after.PendingTechnologies, p)
                - ChoiceValue(before.PendingTechnologies, self));
            value += MilitaryValue(after) - MilitaryValue(before);
            if (board.Phase == MatchPhase.Development &&
                (after.Player.Military != self.Military || after.Maintenance.IsFullyPaid != before.Maintenance.IsFullyPaid ||
                    claimed == declaration))
            {
                double preparation = DeclarationRisk(p, after.DeclarationMilitaryShortfalls[self.Id], after.Maintenance, claimed)
                    - DeclarationRisk(self, before.DeclarationMilitaryShortfalls[self.Id], before.Maintenance, null);
                double gap = leadingProjection - projectedPoints[self.Id];
                double priority = 1 + progress * AiWeights.ClosingMilitaryPriority * gap / (AiWeights.RankWindow + gap);
                value += weights.Military * AiWeights.ThreatPreparation * priority * preparation;
            }
            return value;
        }

        private double Liquidity => remaining > 0 ? 1 :
            board.Phase is MatchPhase.Development or MatchPhase.OrderSelection ? AiWeights.LastRoundActionLiquidity : 0;

        private double GoldValue(double amount, double target) => gold *
            (Math.Min(amount, target) + Liquidity * AiWeights.SurplusGold * Math.Max(0, amount - target));

        private double OilValue(int amount, long target) => gold * rules.Exchange.OilPriceGold *
            (AiWeights.OilReservePremium * Math.Min(amount, target) + Liquidity * AiWeights.SurplusOil * Math.Max(0, amount - target));

        private double InfluenceValue(int influence)
        {
            int reserve = IndustryOpen(self) ? nextIndustry?.Cost.Influence ?? 0 : 0;
            return gold * rules.Exchange.InfluencePriceGold * (AiWeights.IndustryInfluence * Math.Min(influence, reserve)
                + (board.Phase is MatchPhase.Development or MatchPhase.AgendaVoting ? AiWeights.SpareInfluence : 0)
                    * Math.Max(0, influence - reserve));
        }

        private double ProductionValue(int goldGain, int oilGain, int support) =>
            ProductionValue(self, goldGain, oilGain, support);

        private double ProductionValue(PlayerView player, int goldGain, int oilGain, int support) =>
            remaining * weights.Production * gold * (goldGain * Reliability(player, support)
                + oilGain * rules.Exchange.OilPriceGold);

        private double Reliability(PlayerView player, int support)
        {
            if (support - SupportLoss(player) >= rules.Politics.NormalSupportThreshold) return 1;
            return remaining > 1 ? AiWeights.UnreliableProduction * (remaining - 1) / remaining : 0;
        }

        private double ChairValue(double prospect) => vp * rules.Politics.ChairVictoryPoints * prospect *
            AiWeights.FutureChair + weights.Competition * AiWeights.ChairVotePriority * prospect;

        private double SupportValue(PlayerView player, int support)
        {
            double income = remaining > 0 ? player.GoldProduction * gold * Reliability(player, support) : 0;
            double riot = 0;
            if (support < rules.Politics.NonRiotSupportThreshold)
            {
                int lostCash = AgendaAhead ? openActions.Where(action => CanReach(player, action))
                    .Select(action => ActionEffect(action, EffectKind.Gold)).DefaultIfEmpty(0).Max() : 0;
                riot = Liquidity * (AiWeights.RiotRecovery + AiWeights.RiotCashRisk * gold * lostCash);
            }
            double influence = board.Phase is MatchPhase.OrderSelection or MatchPhase.Development
                ? support / rules.Politics.SupportPerInfluence * gold * rules.Exchange.InfluencePriceGold * AiWeights.SpareInfluence : 0;
            return support * AiWeights.SupportPoint * (remaining > 0 ? 1 : AiWeights.FinalSupport) + income + influence - riot;
        }

        private double ResearchProximity(PlayerView player, ActionRule claimed)
        {
            var reward = rules.ResearchRewards.FirstOrDefault(item => item.Position > player.Research &&
                (item.Effect.Kind is EffectKind.ChooseTechnology or EffectKind.AcquireFinalTechnology) &&
                rules.Technologies.Any(tile => tile.Tier == item.Effect.Amount && board.Tiles[tile.Id] == null) &&
                !rules.Technologies.Any(tile => tile.Tier == item.Effect.Amount && board.Tiles[tile.Id] == player.Id));
            if (reward.Position <= 0) return 0;
            int distance = reward.Position - player.Research;
            int reach = board.Phase == MatchPhase.Development ? openActions
                .Where(action => action != claimed && CanReach(player, action))
                .Select(action => ActionEffect(action, EffectKind.ResearchAdvance)).DefaultIfEmpty(0).Max() : 0;
            double horizon = reach + remaining * AiWeights.FutureResearchPerRound;
            return AiWeights.ResearchMilestone * Math.Min(1, horizon / distance) /
                (1 + AiWeights.ResearchApproach * distance);
        }

        private double ChoiceValue(System.Collections.Generic.IReadOnlyList<string> choices, PlayerView player) =>
            choices.Select(id => rules.Technologies.Single(tile => tile.Id == id))
                .Select(tile => tile.Effects.Sum(effect => EffectValue(effect, player)) + TileCompetition(tile, player))
                .DefaultIfEmpty(0).Max();

        private double EffectValue(Effect effect, PlayerView player)
        {
            int amount = effect.Amount;
            return effect.Kind switch
            {
                EffectKind.Gold => player.Support >= rules.Politics.NonRiotSupportThreshold ? gold * amount : 0,
                EffectKind.Oil => gold * rules.Exchange.OilPriceGold * amount,
                EffectKind.Influence => gold * rules.Exchange.InfluencePriceGold * AiWeights.SpareInfluence * amount,
                EffectKind.GoldProduction => ProductionValue(player, amount, 0, player.Support),
                EffectKind.OilProduction => ProductionValue(player, 0, amount, player.Support),
                EffectKind.VictoryPoints => vp * amount,
                EffectKind.TemporaryWorkers => AiWeights.Worker * amount,
                EffectKind.Support => SupportValue(player, Supported(player, amount)) - SupportValue(player, player.Support),
                EffectKind.ResearchAdvance => ResearchGain(player, amount),
                EffectKind.Military => weights.Military * (RankValue(AddedMilitary(player, amount), player.Id)
                    - RankValue(player.Military, player.Id) + AiWeights.ArmyCarryover * amount),
                EffectKind.ReduceNaturalSupportLoss => remaining * gold * amount
                    + (remaining > 0 ? player.GoldProduction * gold *
                        (Reliability(player, Supported(player, amount)) - Reliability(player, player.Support)) : 0),
                EffectKind.ReduceIndustryGoldCost => DiscountValue(player, amount, effect.Timing),
                EffectKind.AgendaInfluence => (remaining + (board.AgendaId == null ? 1 : 0))
                    * gold * rules.Exchange.InfluencePriceGold * AiWeights.SpareInfluence * amount,
                EffectKind.ActionMilitaryBonus => weights.Military * amount *
                    (remaining + (double)player.AvailableWorkers / Math.Max(1, player.BaseWorkers)) * AiWeights.ArmyCarryover * 2,
                EffectKind.RoundWorkers => remaining * AiWeights.Worker * amount,
                EffectKind.ReduceMilitaryOilCost => remaining * gold * rules.Exchange.OilPriceGold *
                    Math.Min(amount, turn.MaintenanceByCountry[player.Id].RequiredOil) * AiWeights.MaintenanceCost,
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

        private double ResearchGain(PlayerView player, int amount, bool sharedAgenda = false)
        {
            int end = (int)Math.Min(rules.Bounds.MaximumResearch, (long)player.Research + amount);
            double result = vp * rules.FinalResearchVictoryPointsPerSpace * (end - player.Research);
            foreach (var reward in rules.ResearchRewards.Where(item => item.Position > player.Research && item.Position <= end))
            {
                if (reward.Effect.Kind == EffectKind.ChooseTechnology)
                {
                    int free = rules.Technologies.Count(tile => tile.Tier == reward.Effect.Amount && board.Tiles[tile.Id] == null);
                    bool owned = rules.Technologies.Any(tile => tile.Tier == reward.Effect.Amount && board.Tiles[tile.Id] == player.Id);
                    if (!owned && free > 0)
                    {
                        int earlier = sharedAgenda ? EarlierResearchClaims(player, reward, amount) : 0;
                        if (free > earlier) result += AiWeights.ResearchMilestone;
                    }
                }
                else if (reward.Effect.Kind == EffectKind.AcquireFinalTechnology)
                {
                    var final = rules.Technologies.Single(tile => tile.Tier == reward.Effect.Amount);
                    if (board.Tiles[final.Id] == null && (!sharedAgenda || EarlierResearchClaims(player, reward, amount) == 0))
                        result += final.Effects.Where(effect => effect.Kind == EffectKind.VictoryPoints).Sum(effect => vp * effect.Amount);
                }
                else if (reward.Effect.Kind != EffectKind.ResearchAdvance)
                    result += EffectValue(reward.Effect, player);
            }
            return result;
        }

        private int EarlierResearchClaims(PlayerView player, ResearchReward reward, int amount) =>
            board.Seats.Count(other => Array.IndexOf(order, other.Id) < Array.IndexOf(order, player.Id)
                && other.Research < reward.Position && (long)other.Research + amount >= reward.Position
                && !rules.Technologies.Any(tile => tile.Tier == reward.Effect.Amount && board.Tiles[tile.Id] == other.Id));

        private double RankValue(int military, string country) => vp * RankPoints(military, country);

        private int RankPoints(int military, string country, int? ownArmy = null)
        {
            if (military == 0) return 0;
            int Army(PlayerView player) => player.Id == self.Id && ownArmy.HasValue
                ? ownArmy.Value : turn.MaintenanceByCountry[player.Id].MilitaryAfter;
            int ahead = board.Seats.Count(player => player.Id != country && Army(player) > military);
            int tied = 1 + board.Seats.Count(player => player.Id != country && Army(player) == military);
            return award.SharedPoints(ahead, tied);
        }

        private double MilitaryValue(TurnPosition position)
        {
            var quote = position.Maintenance;
            double carry = remaining > 0 ? AiWeights.ArmyCarryover * quote.MilitaryAfter * (1 + progress) : 0;
            double cost = quote.RequiredOil * (double)rules.Exchange.OilPriceGold * gold * AiWeights.MaintenanceCost;
            return weights.Military * (RankValue(quote.MilitaryAfter, self.Id) + carry - cost);
        }

        private double MaintenanceScore(MilitaryMaintenance payment)
        {
            int retained = payment.MilitaryAfter;
            double carry = retained * AiWeights.ArmyCarryover * (remaining > 0 ? 1 + progress : 0);
            double treasury = GoldValue(self.Gold - payment.GoldSpent, 0);
            double recoupedFund = board.ExchangeOwner == self.Id ? payment.FundAdded * gold * Liquidity : 0;
            return treasury + recoupedFund + weights.Military * (RankValue(retained, self.Id) + carry)
                + RankOpportunity(RankPoints(retained, self.Id) - RankPoints(turn.Position.Maintenance.MilitaryAfter, self.Id), retained);
        }

        private double ExchangeIncome(int visibleFund)
        {
            double recurring = remaining * (double)rules.Exchange.RoundFundGold * AiWeights.ExchangeFundForecast;
            double current = self.Military > rivals.Max(player => player.Military) ? visibleFund * AiWeights.FundAlreadyLikely : visibleFund;
            double contenders = rivals.Max(rival => AcquisitionProspect(rival) * RivalImportance(rival));
            return (remaining > 0 ? gold * (current + recurring) : 0)
                + weights.Competition * AiWeights.ExchangeRivalDenial * contenders;
        }

        private double ReserveExchange(ActionRule action)
        {
            double prospect = AcquisitionProspect(self);
            var cost = action.Special.FixedCost;
            double value = vp * action.Special.Effect.Amount + ExchangeIncome(board.Fund)
                - gold * PurchaseCost(cost, 0, 0);
            return prospect * AiWeights.ExchangeReservationDiscount * Math.Max(0, value);
        }

        private double OrderScore(int selected)
        {
            double earlier = (selected - 1.0) / rivals.Length;
            var open = openActions.Where(action => CanReach(self, action))
                .Select(action => (Action: action, Value: SlotValue(self, action)))
                .OrderByDescending(item => item.Value).Take(4).ToArray();
            double competition = 0;
            if (open.Length > 1)
            {
                var best = open[0];
                double alternative = Math.Max(0, open[open.Length - 1].Value);
                double pressure = rivals.Sum(rival =>
                {
                    int assigned = Array.IndexOf(order, rival.Id) + 1;
                    double precedes = assigned == 0 ? earlier : assigned < selected ? 1 : 0;
                    return precedes * (best.Action == declaration ? declarationRisks[rival.Id] :
                        Math.Min(1, SlotLoss(rival, best.Action) / Math.Max(1, best.Value)));
                });
                competition = AiWeights.EarlySlotCompetition * (best.Value - alternative) * Math.Min(1, pressure);
            }
            double finalGap = rivals.Min(rival => Math.Abs(projectedPoints[self.Id] - projectedPoints[rival.Id]));
            double tie = AiWeights.LateTie * progress / (1 + finalGap);
            double contestedChair = 1.0 / (1 + Math.Abs(self.Support - rivals.Max(player => player.Support)));
            return ChairValue(ChairProspect(self, self.Support, null, selected))
                + earlier * (tie + AiWeights.LateTie * contestedChair) - competition;
        }

        private double Standing(PlayerView player) =>
            player.VictoryPoints + (double)rules.FinalResearchVictoryPointsPerSpace * player.Research;
    }
}
