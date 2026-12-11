using System;
using System.Collections.Generic;
using System.Linq;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;

namespace StrategyBoardGame.AI
{
    internal sealed partial class AiEvaluation
    {
        private ActionRule declaration;
        private ActionRule acquisition;
        private ActionRule[] openActions;
        private Dictionary<string, double> projectedPoints;
        private Dictionary<string, (ActionRule Action, double Value)[]> rivalPreferences;
        private Dictionary<string, double> declarationRisks;
        private double baselineRisk;
        private double baselineRank;
        private Dictionary<string, ILookup<EffectKind, Effect>> technologies;
        private double leadingProjection;

        private void AssessCompetition()
        {
            declaration = rules.Actions.Single(action => action.Special.Kind == SpecialKind.WorldWarDeclaration);
            acquisition = rules.Actions.Single(action => action.Special.Kind == SpecialKind.ExchangeAcquisition);
            openActions = rules.Actions.Where(action => board.Slots[action.Id] == null &&
                (action != acquisition || board.ExchangeOwner == null)).ToArray();
            technologies = board.Seats.ToDictionary(player => player.Id, player =>
                rules.Technologies.Where(tile => board.Tiles[tile.Id] == player.Id)
                    .SelectMany(tile => tile.Effects).ToLookup(effect => effect.Kind));
            projectedPoints = board.Seats.ToDictionary(player => player.Id, ForecastPoints);
            leadingProjection = projectedPoints.Values.Max();
            baselineRank = RankPotential(projectedPoints[self.Id]);
            declarationRisks = new Dictionary<string, double>();
            if (board.Phase is MatchPhase.Development or MatchPhase.OrderSelection)
            {
                foreach (var rival in rivals)
                    declarationRisks.Add(rival.Id, DeclarationRisk(rival,
                        turn.Position.DeclarationMilitaryShortfalls[rival.Id], turn.MaintenanceByCountry[rival.Id], null));
                baselineRisk = declarationRisks.Values.Max();
            }
            rivalPreferences = new Dictionary<string, (ActionRule, double)[]>();
            if (board.Phase is MatchPhase.Development or MatchPhase.OrderSelection)
            {
                foreach (var rival in rivals)
                    rivalPreferences.Add(rival.Id, openActions.Where(action => CanReach(rival, action))
                        .Select(action => (action, SlotValue(rival, action)))
                        .OrderByDescending(item => item.Item2).ToArray());
            }
        }

        private bool BeforeDevelopment => board.Phase == MatchPhase.OrderSelection;

        private int Workers(PlayerView player) => BeforeDevelopment
            ? rules.Starting.Workers + (board.Round > 1 ? TechnologyEffect(player, EffectKind.RoundWorkers) : 0)
            : player.AvailableWorkers;

        private double Cash(PlayerView player) => player.Gold + (BeforeDevelopment ? ProductionCash(player, player.Support) : 0);

        private int TechnologyEffect(PlayerView player, EffectKind kind) =>
            technologies[player.Id][kind].Sum(effect => effect.Amount);

        private double ProductionCash(PlayerView player, int support) =>
            support >= rules.Politics.NormalSupportThreshold ? player.GoldProduction : 0;

        private double PurchaseCost(Cost cost, double oil, double influence) =>
            cost.Gold + Math.Max(0, cost.Oil - oil) * rules.Exchange.OilPriceGold +
                Math.Max(0, cost.Influence - influence) * rules.Exchange.InfluencePriceGold;

        private bool CanReach(PlayerView player, ActionRule action) =>
            Workers(player) >= action.Workers && Cash(player) >= PurchaseCost(action.PlacementCost, player.Oil, player.Influence);

        private static int ActionEffect(ActionRule action, EffectKind kind) =>
            action.Effects.Where(effect => effect.Kind == kind).Sum(effect => effect.Amount);

        private bool IndustryOpen(PlayerView player) => !player.IndustryAdvancedThisRound &&
            (board.Phase is MatchPhase.OrderSelection or MatchPhase.Development or MatchPhase.AgendaVoting or MatchPhase.AgendaResearch ||
                (board.Phase == MatchPhase.Industry && Array.IndexOf(order, player.Id) >= Array.IndexOf(order, self.Id)));

        private Cost IndustryCost(PlayerView player, IndustryRule stage, bool currentRound = true) =>
            new Cost((int)Math.Max(0, stage.Cost.Gold - (long)TechnologyEffect(player, EffectKind.ReduceIndustryGoldCost)
                - (currentRound ? board.IndustryGoldDiscount : 0)), stage.Cost.Oil, stage.Cost.Influence);

        private bool AgendaAhead => board.Phase is MatchPhase.OrderSelection or MatchPhase.Development;

        private double IndustryBudget(PlayerView player) => Cash(player) + (AgendaAhead
            ? Workers(player) * AiWeights.WorkerLiquidity : 0);

        private double IndustryReadiness(PlayerView player, double budget, Cost cost, bool currentRound = true)
        {
            long influence = player.Influence;
            if (currentRound && AgendaAhead)
                influence += player.Support / rules.Politics.SupportPerInfluence
                    + TechnologyEffect(player, EffectKind.AgendaInfluence);
            return Math.Min(1, budget / Math.Max(1, PurchaseCost(cost, player.Oil, influence)));
        }

        private double ForecastPoints(PlayerView player)
        {
            double points = Standing(player);
            var stage = NextIndustry(player);
            double budget = IndustryBudget(player);
            if (stage != null && IndustryOpen(player))
            {
                var cost = IndustryCost(player, stage);
                double readiness = IndustryReadiness(player, budget, cost);
                points += AiWeights.CurrentIndustryForecast * readiness * readiness *
                    stage.Rewards.Where(effect => effect.Kind == EffectKind.VictoryPoints).Sum(effect => effect.Amount);
            }
            int army = turn.MaintenanceByCountry[player.Id].MilitaryAfter;
            points += AiWeights.CurrentRankForecast * RankPoints(army, player.Id);
            points += ChairProspect(player, player.Support, null) * rules.Politics.ChairVictoryPoints;
            if (board.Phase is MatchPhase.OrderSelection or MatchPhase.Development)
            {
                points += AcquisitionProspect(player) * AiWeights.TechnologyForecast * acquisition.Special.Effect.Amount;
                int distance = rules.Bounds.MaximumResearch - player.Research;
                int reach = openActions.Where(action => CanReach(player, action))
                    .Select(action => ActionEffect(action, EffectKind.ResearchAdvance)).DefaultIfEmpty(0).Max();
                points += AiWeights.CurrentResearchForecast * Math.Min(distance, reach) * rules.FinalResearchVictoryPointsPerSpace;
                var final = rules.ResearchRewards.Single(reward => reward.Effect.Kind == EffectKind.AcquireFinalTechnology);
                var finalTile = rules.Technologies.Single(tile => tile.Tier == final.Effect.Amount);
                if (board.Tiles[finalTile.Id] == null && distance > 0 && distance <= reach + remaining * AiWeights.FutureResearchPerRound)
                    points += AiWeights.TechnologyForecast *
                        finalTile.Effects.Where(effect => effect.Kind == EffectKind.VictoryPoints).Sum(effect => effect.Amount);
            }
            if (remaining == 0) return points;

            int researchHeadroom = rules.Bounds.MaximumResearch - player.Research;
            points += Math.Min(researchHeadroom, remaining * AiWeights.FutureResearchPerRound)
                * rules.FinalResearchVictoryPointsPerSpace;
            double income = player.OilProduction * (double)rules.Exchange.OilPriceGold
                + ProductionCash(player, Supported(player, -SupportLoss(player))) * AiWeights.IncomeReliability;
            if (board.ExchangeOwner == player.Id) income += rules.Exchange.RoundFundGold * AiWeights.NextFundLiquidity;
            var stages = rules.Industries.Where(item => item.Stage > player.Industry + (IndustryOpen(player) ? 1 : 0))
                .Take(remaining);
            foreach (var future in stages)
            {
                var cost = IndustryCost(player, future, currentRound: false);
                double readiness = Math.Min(1, (budget + remaining * income) /
                    Math.Max(1, PurchaseCost(cost, player.Oil, player.Influence)));
                points += AiWeights.FutureIndustryForecast * readiness * readiness *
                    future.Rewards.Where(effect => effect.Kind == EffectKind.VictoryPoints).Sum(effect => effect.Amount);
                budget = Math.Max(0, budget - cost.Gold);
            }
            return points + remaining * AiWeights.FutureRankForecast * RankPoints(army, player.Id);
        }

        private double RivalImportance(PlayerView player) =>
            1 / (1 + (leadingProjection - projectedPoints[player.Id]) / AiWeights.RivalStandingGap);

        private double RankPotential(double points, int? ownArmy = null) => rivals.Sum(rival =>
        {
            double expected = projectedPoints[rival.Id];
            if (ownArmy.HasValue)
            {
                int army = turn.MaintenanceByCountry[rival.Id].MilitaryAfter;
                expected += AiWeights.CurrentRankForecast * (RankPoints(army, rival.Id, ownArmy) - RankPoints(army, rival.Id));
            }
            double gap = points - expected +
                (Array.IndexOf(order, self.Id) > Array.IndexOf(order, rival.Id) ? 0.5 : -0.5);
            return gap / (AiWeights.RankWindow + Math.Abs(gap));
        });

        private double RankOpportunity(double gainedPoints, int? ownArmy = null) =>
            vp * weights.Competition * progress * progress * AiWeights.RankOpportunity *
                (RankPotential(projectedPoints[self.Id] + gainedPoints, ownArmy) - baselineRank);

        private int SupportLoss(PlayerView player) =>
            rules.Politics.SupportLoss - TechnologyEffect(player, EffectKind.ReduceNaturalSupportLoss);

        private double ChairProspect(PlayerView player, int support, ActionRule claimed, int? chosenOrder = null)
        {
            if (board.Phase is not (MatchPhase.OrderSelection or MatchPhase.Development)) return 0;
            double result = 1;
            int position = chosenOrder ?? Array.IndexOf(order, player.Id) + 1;
            int ownResponse = openActions.Where(action => action != claimed && CanReach(player, action))
                .Select(action => ActionEffect(action, EffectKind.Support)).DefaultIfEmpty(0).Max();
            foreach (var other in board.Seats.Where(other => other.Id != player.Id))
            {
                int otherPosition = Array.IndexOf(order, other.Id) + 1;
                double gap = support - other.Support + (position > otherPosition ? 0.5 : -0.5);
                int response = openActions.Where(action => action != claimed && CanReach(other, action))
                    .Select(action => ActionEffect(action, EffectKind.Support)).DefaultIfEmpty(0).Max();
                double chance = gap > 0 ? 1 - AiWeights.PoliticsResponse * Math.Max(0, 1 - gap / Math.Max(1, response))
                    : AiWeights.ChairRecovery * Math.Max(0, 1 + gap / Math.Max(1, ownResponse));
                result *= chance;
            }
            return result;
        }

        private int MilitaryGain(PlayerView player, ActionRule action)
        {
            int baseGain = ActionEffect(action, EffectKind.Military);
            return baseGain > 0 ? (int)Math.Min(int.MaxValue,
                (long)baseGain + TechnologyEffect(player, EffectKind.ActionMilitaryBonus)) : 0;
        }

        private double DeclarationRisk(PlayerView player, long gap, MilitaryMaintenance maintenance, ActionRule claimed)
        {
            string owner = claimed == declaration ? self.Id : board.Slots[declaration.Id];
            if (owner != null && owner != player.Id) return 0;
            int reserve = owner == player.Id ? 0 : declaration.Workers;
            int workers = Workers(player) - reserve;
            if (workers < 0) return 0;
            if (gap == 0 && maintenance.IsFullyPaid) return 1;
            if (workers == 0) return 0;

            double cash = Cash(player);
            double oil = player.Oil + (BeforeDevelopment ? player.OilProduction : 0);
            double best = 0;
            int discount = TechnologyEffect(player, EffectKind.ReduceMilitaryOilCost);
            foreach (var first in openActions)
            {
                if (first == claimed || first.Workers > workers || first.Occupancy == Occupancy.Reservation ||
                    cash < PurchaseCost(first.PlacementCost, oil, player.Influence)) continue;
                int gain = MilitaryGain(player, first);
                int fuel = ActionEffect(first, EffectKind.Oil) - first.PlacementCost.Oil;
                double money = cash - PurchaseCost(first.PlacementCost, oil, player.Influence)
                    + (player.Support >= rules.Politics.NonRiotSupportThreshold ? ActionEffect(first, EffectKind.Gold) : 0);
                if (gain == 0 && fuel <= 0 && money <= cash) continue;

                bool Funded(long army, double availableOil, double availableGold) =>
                    army <= int.MaxValue && Math.Max(0, rules.Military.RequiredOil((int)army, discount) - availableOil)
                        * rules.Exchange.OilPriceGold <= availableGold;
                if (gain >= gap && Funded((long)player.Military + gain, oil + fuel, money))
                    best = Math.Max(best, owner == player.Id ? AiWeights.ReservedMilitaryPath : AiWeights.OpenMilitaryPath);

                // Two affordable military/resource placements are the outer limit of the forecast.
                if (workers <= first.Workers || best >= AiWeights.OpenMilitaryPath) continue;
                foreach (var second in openActions)
                {
                    if (second == claimed || second == first || first.Workers + second.Workers > workers ||
                        second.Occupancy == Occupancy.Reservation) continue;
                    long total = (long)gain + MilitaryGain(player, second);
                    if (total < gap) continue;
                    double price = PurchaseCost(second.PlacementCost, oil + fuel, player.Influence);
                    if (money < price) continue;
                    double afterGold = money - price + (player.Support >= rules.Politics.NonRiotSupportThreshold
                        ? ActionEffect(second, EffectKind.Gold) : 0);
                    double afterOil = oil + fuel + ActionEffect(second, EffectKind.Oil) - second.PlacementCost.Oil;
                    if (Funded(player.Military + total, afterOil, afterGold))
                        best = Math.Max(best, AiWeights.TwoActionMilitaryPath);
                }
            }
            return best;
        }

        private double MilitaryCounterplay(TurnPosition after, ActionRule action)
        {
            if (baselineRisk <= 0 || board.Phase != MatchPhase.Development) return 0;
            bool endsDevelopment = after.Player.AvailableWorkers == 0 && rivals.All(rival => rival.AvailableWorkers == 0);
            if (!endsDevelopment && after.Player.Military == self.Military &&
                (action == null || action.Occupancy == Occupancy.Unlimited || (action != declaration &&
                MilitaryGain(self, action) == 0 && ActionEffect(action, EffectKind.Gold) == 0 &&
                ActionEffect(action, EffectKind.Oil) == 0))) return 0;
            double next = endsDevelopment ? 0 : rivals.Max(rival => DeclarationRisk(rival,
                after.DeclarationMilitaryShortfalls[rival.Id], turn.MaintenanceByCountry[rival.Id], action));
            return weights.Military * weights.Competition * AiWeights.Threat * (baselineRisk - next);
        }

        private double SlotValue(PlayerView player, ActionRule action)
        {
            if (action == declaration)
                return weights.Military * AiWeights.Threat * (player.Id == self.Id
                    ? Math.Max(baselineRisk, DeclarationRisk(player, turn.Position.DeclarationMilitaryShortfalls[player.Id],
                        turn.MaintenanceByCountry[player.Id], null))
                    : declarationRisks[player.Id]);
            if (action == acquisition) return AcquisitionProspect(player) *
                (vp * acquisition.Special.Effect.Amount + gold * (board.Fund + remaining * (double)rules.Exchange.RoundFundGold));
            double value = action.Effects.Sum(effect => EffectValue(effect, player));
            if (board.Phase == MatchPhase.OrderSelection && ActionEffect(action, EffectKind.ResearchAdvance) > 0)
                value += ResearchRaceBonus(player, action);
            if (ActionEffect(action, EffectKind.Support) > 0)
                value += vp * rules.Politics.ChairVictoryPoints * (ChairProspect(player,
                    Supported(player, ActionEffect(action, EffectKind.Support)), action) -
                    ChairProspect(player, player.Support, null));
            return (value - gold * PurchaseCost(action.PlacementCost, player.Oil, player.Influence)) / action.Workers;
        }

        private double AcquisitionProspect(PlayerView player)
        {
            if (board.ExchangeOwner != null) return 0;
            string holder = board.Slots[acquisition.Id];
            if (holder != player.Id && (holder != null || Workers(player) < acquisition.Workers)) return 0;
            double cost = PurchaseCost(acquisition.Special.FixedCost, player.Oil, player.Influence);
            double gap = cost - Cash(player);
            if (gap <= 0) return 1;
            int workers = Workers(player) - (holder == player.Id ? 0 : acquisition.Workers);
            double income = player.Support >= rules.Politics.NonRiotSupportThreshold
                ? openActions.Where(action => action.Workers <= workers && CanReach(player, action))
                    .Select(action => ActionEffect(action, EffectKind.Gold)).DefaultIfEmpty(0).Max() : 0;
            return gap <= income ? AiWeights.OpenMilitaryPath : 0;
        }

        private double SlotCompetition(ActionRule action, double ownValue)
        {
            if (action.Occupancy == Occupancy.Unlimited || action == declaration) return 0;
            double loss = rivals.Max(rival => SlotLoss(rival, action) * RivalImportance(rival));
            double useful = Math.Max(0, ownValue);
            return weights.Competition * Math.Min(loss, AiWeights.SlotDenialCap + AiWeights.SlotUsefulness * useful);
        }

        private double SlotLoss(PlayerView rival, ActionRule action)
        {
            var choices = rivalPreferences[rival.Id];
            double value = choices.FirstOrDefault(item => item.Action == action).Value;
            double substitute = Math.Max(0, choices.FirstOrDefault(item => item.Action != action).Value);
            return value <= 0 ? 0 : value * Math.Max(0, 1 - substitute / (value + AiWeights.SlotSubstituteWindow));
        }

        private double ResearchRaceBonus(PlayerView player, ActionRule action)
        {
            long end = (long)player.Research + ActionEffect(action, EffectKind.ResearchAdvance);
            return rules.ResearchRewards.Where(reward => reward.Position > player.Research && reward.Position <= end &&
                    reward.Effect.Kind is EffectKind.ChooseTechnology or EffectKind.AcquireFinalTechnology)
                .Select(reward => rules.Technologies.Where(tile => tile.Tier == reward.Effect.Amount && board.Tiles[tile.Id] == null)
                    .Select(tile => TileCompetition(tile, player)).DefaultIfEmpty(0).Max()).Sum();
        }

        private double TileCompetition(TechnologyRule tile, PlayerView player)
        {
            int alternatives = rules.Technologies.Count(other => other.Tier == tile.Tier && board.Tiles[other.Id] == null);
            if (alternatives == 0) return 0;
            int milestone = rules.ResearchRewards.First(reward =>
                (reward.Effect.Kind is EffectKind.ChooseTechnology or EffectKind.AcquireFinalTechnology) &&
                reward.Effect.Amount == tile.Tier).Position;
            return board.Seats.Where(rival => rival.Id != player.Id && rival.Research < milestone &&
                    !rules.Technologies.Any(other => other.Tier == tile.Tier && board.Tiles[other.Id] == rival.Id))
                .Select(rival =>
                {
                    int reach = openActions.Where(action => CanReach(rival, action))
                        .Select(action => ActionEffect(action, EffectKind.ResearchAdvance)).DefaultIfEmpty(0).Max();
                    int distance = milestone - rival.Research;
                    if (reach == 0 || distance > reach) return 0;
                    double value = tile.Effects.Sum(effect => Math.Max(0, EffectValue(effect, rival)));
                    return RivalImportance(rival) * value / (alternatives * distance);
                }).DefaultIfEmpty(0).Max() * weights.Competition * AiWeights.TileDenial;
        }
    }
}
