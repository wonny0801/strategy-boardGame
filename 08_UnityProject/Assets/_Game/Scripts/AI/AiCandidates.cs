using System;
using System.Collections.Generic;
using System.Linq;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;

namespace StrategyBoardGame.AI
{
    // Build short, checked plans with a concrete objective. The runner commits only their first move.
    internal sealed class AiCandidates
    {
        private readonly GameSession.ActorPort port;
        private readonly ActiveTurnView turn;
        private readonly List<AiCandidate> candidates = new();
        private PlayerView Self => turn.Position.Player;
        private RuleSet Rules => port.Rules;

        internal AiCandidates(GameSession.ActorPort port, ActiveTurnView turn)
        {
            this.port = port;
            this.turn = turn;
        }

        internal IReadOnlyList<AiCandidate> Build()
        {
            if (turn.MilitaryVictoryPending)
                Confirm();
            else if (turn.ChoiceId != Guid.Empty || turn.TechnologyChoices.Count > 0)
            {
                foreach (string tile in turn.TechnologyChoices) Add(new AiAction(Move.ChooseTechnology, target: tile));
            }
            else
            {
                switch (turn.Preview.Phase)
                {
                    case MatchPhase.OrderSelection:
                        if (turn.Preview.Order.Contains(Self.Id)) Confirm();
                        else foreach (int order in turn.OrderChoices) Add(new AiAction(Move.SelectOrder, order));
                        break;
                    case MatchPhase.Development: Development(); break;
                    case MatchPhase.AgendaVoting: Vote(); break;
                    case MatchPhase.AgendaResearch: Confirm(); break;
                    case MatchPhase.Industry: Industry(); break;
                    case MatchPhase.MilitaryMaintenance: Maintenance(); break;
                }
            }
            return candidates;
        }

        private TurnPosition Project(params AiAction[] plan) =>
            port.Project(turn, plan.Select(action => action.CommandFor(turn)).ToArray());

        private void Add(params AiAction[] plan)
        {
            var forecast = Project(plan);
            if (forecast != null) candidates.Add(new AiCandidate(plan, forecast));
        }

        private void Confirm()
        {
            var action = new AiAction(Move.Confirm);
            if (port.Check(action.CommandFor(turn)) == null)
                candidates.Add(new AiCandidate(new[] { action }, turn.Position));
        }

        private void Fund(Cost cost, params AiAction[] goal)
        {
            int oil = Math.Max(0, cost.Oil - Self.Oil);
            int influence = Math.Max(0, cost.Influence - Self.Influence);
            if (oil > turn.MaximumOilPurchase || influence > turn.MaximumInfluencePurchase ||
                cost.Gold + (long)oil * Rules.Exchange.OilPriceGold +
                    (long)influence * Rules.Exchange.InfluencePriceGold > Self.Gold)
                return;
            var plan = new List<AiAction>();
            if (oil > 0) plan.Add(new AiAction(Move.BuyOil, oil));
            if (influence > 0) plan.Add(new AiAction(Move.BuyInfluence, influence));
            plan.AddRange(goal);
            Add(plan.ToArray());
        }

        private void Development()
        {
            var exchange = Rules.Actions.Single(action => action.Special.Kind == SpecialKind.ExchangeAcquisition);
            var declaration = Rules.Actions.Single(action => action.Special.Kind == SpecialKind.WorldWarDeclaration);
            var acquire = new AiAction(Move.ActivateSpecial, target: exchange.Id);
            var declare = new AiAction(Move.ActivateSpecial, target: declaration.Id);
            if (turn.DeclarationFailure == null)
            {
                Add(declare);
                return;
            }

            if (turn.WorkerPlaced || Self.AvailableWorkers == 0)
            {
                if (turn.Preview.ExchangeOwner == null && turn.Preview.Slots[exchange.Id] == Self.Id)
                    Fund(exchange.Special.FixedCost, acquire);
                var industry = Rules.Industries.FirstOrDefault(stage => stage.Stage == Self.Industry + 1);
                int industryOil = industry?.Cost.Oil ?? 0;
                int industryGold = industry?.Cost.Gold ?? 0;
                // Preserve the cash for a likely industrial payment while securing its oil and upkeep.
                StockOil((long)industryOil + turn.Position.Maintenance.RequiredOil, industryGold);
                Confirm();
                return;
            }

            foreach (var rule in turn.LegalPlacements)
            {
                var place = new AiAction(Move.Place, target: rule.Id);
                Add(place);
                if (rule.Special.Kind == SpecialKind.ExchangeAcquisition)
                    Fund(rule.Special.FixedCost, place, acquire);
                if (rule.Special.Kind == SpecialKind.WorldWarDeclaration ||
                    (turn.Preview.Slots[declaration.Id] == Self.Id &&
                        rule.Effects.Any(effect => effect.Kind == EffectKind.Military)))
                    Add(place, declare);
            }
            if (turn.Preview.ExchangeOwner == null && turn.Preview.Slots[exchange.Id] == Self.Id)
                Fund(exchange.Special.FixedCost, acquire);
        }

        private void StockOil(long desired, int reservedGold)
        {
            int budget = Math.Max(0, Self.Gold - reservedGold) / Rules.Exchange.OilPriceGold;
            int amount = (int)Math.Min(Math.Min(turn.MaximumOilPurchase, budget), Math.Max(0, desired - Self.Oil));
            if (amount > 0) Add(new AiAction(Move.BuyOil, amount));
        }

        private void Industry()
        {
            if (turn.Industry.AdvancedThisRound || turn.Industry.Passed)
            {
                Confirm();
                return;
            }
            if (turn.Industry.NextStage.HasValue)
                Fund(turn.Industry.FinalCost, new AiAction(Move.AdvanceIndustry));
            if (turn.Industry.CanPass) Add(new AiAction(Move.PassIndustry));
        }

        private void Vote()
        {
            if (turn.PendingVote.HasValue)
            {
                Confirm();
                return;
            }

            var board = turn.Preview;
            var industry = Rules.Industries.FirstOrDefault(stage => stage.Stage == Self.Industry + 1);
            long possible = Math.Min(int.MaxValue, (long)Self.Influence + turn.MaximumInfluencePurchase);
            long laterInfluence = board.VoteOrder.Skip(board.Votes.Count + 1)
                .Sum(id => (long)board.Seats.Single(player => player.Id == id).Influence);
            long margin = board.YesVotes - board.NoVotes;
            foreach (var side in new[] { Move.VoteYes, Move.VoteNo })
            {
                long deficit = side == Move.VoteYes ? -margin : margin;
                var amounts = new SortedSet<int> { 0 };
                foreach (long amount in new[] { 1L, deficit, deficit + 1, deficit + laterInfluence / 3 + 1,
                    deficit + laterInfluence + 1, Math.Max(0, Self.Influence - (industry?.Cost.Influence ?? 0)),
                    Self.Influence })
                {
                    if (amount > 0) amounts.Add((int)Math.Min(possible, amount));
                }
                foreach (int amount in amounts)
                    Fund(new Cost(0, 0, amount), new AiAction(side, amount));
            }
        }

        private void Maintenance()
        {
            Confirm();
            if (turn.SettlementPayment.Value.OilCoveredByGold > 0) return;
            int maximum = turn.MaximumMaintenanceCoverage;
            if (maximum == 0) return;

            var quotes = new Dictionary<int, TurnPosition> { [0] = turn.Position };
            TurnPosition Quote(int amount)
            {
                if (!quotes.TryGetValue(amount, out var quote))
                {
                    quote = Project(new AiAction(Move.SelectMaintenanceCoverage, amount));
                    quotes.Add(amount, quote);
                }
                return quote;
            }

            var amounts = new SortedSet<int> { maximum, 1 };
            if (maximum > 2) amounts.Add(maximum / 2);
            int retained = Quote(maximum)?.SettlementPayment?.MilitaryAfter ?? 0;
            foreach (var rival in turn.Preview.Seats.Where(player => player.Id != Self.Id))
            {
                foreach (long target in new[] { (long)rival.Military, (long)rival.Military + 1 })
                {
                    if (target <= turn.SettlementPayment.Value.MilitaryAfter || target > retained) continue;
                    int low = 1, high = maximum;
                    while (low < high)
                    {
                        int middle = low + (high - low) / 2;
                        if (Quote(middle).SettlementPayment.Value.MilitaryAfter >= target) high = middle;
                        else low = middle + 1;
                    }
                    amounts.Add(low);
                }
            }
            foreach (int amount in amounts)
            {
                var forecast = Quote(amount);
                if (forecast != null)
                    candidates.Add(new AiCandidate(new[] { new AiAction(Move.SelectMaintenanceCoverage, amount) }, forecast));
            }
        }
    }
}
