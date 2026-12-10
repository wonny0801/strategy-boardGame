using System;
using System.Linq;
using NUnit.Framework;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;
using static StrategyBoardGame.Tests.EditMode.ApprovedMatchIntegrationTests;
using static StrategyBoardGame.Tests.EditMode.TransactionTests;

namespace StrategyBoardGame.Tests.EditMode
{
    public sealed class LegalCommandViewTests
    {
        [Test]
        public void ActionCostsAndCandidateBoundsUseTheSharedCommandBoundary()
        {
            var rules = InitialStateTests.Rules;
            var session = new GameSession(rules, InitialStateTests.Seats, 9);
            var actor = Actor(session);
            var observer = Enumerable.Range(0, 4).Select(session.BindSeat).First(port => port != actor);
            var published = observer.Public;
            Assert.That(observer.Active, Is.Null);
            Assert.That(published.UnusedAgendaIds, Is.EqualTo(rules.Agendas.Select(card => card.Id)));
            Assert.That(actor.Active.MaximumVoteAmount, Is.Null);
            Assert.That(actor.Check(Make(actor, Move.Confirm)), Is.EqualTo("OrderRequired"));
            Assert.That(actor.Check(Make(actor, Move.Reset)), Is.Null);
            Assert.That(actor.Active.OrderChoices, Is.EqualTo(new[] { 1, 2, 3, 4 }));
            Assert.That(actor.Active.LegalPlacements, Is.Empty);
            var anotherSeat = Make(actor, Move.SelectOrder, 1);
            Assert.That(observer.Submit(anotherSeat), Is.EqualTo("WrongActor"));
            Commit(actor, Move.SelectOrder, 2);
            Assert.That(observer.Public, Is.SameAs(published));
            Assert.That(observer.Active, Is.Null);
            Commit(actor, Move.Confirm);
            Assert.That(Actor(session).Active.OrderChoices, Is.EqualTo(new[] { 1, 3, 4 }));

            foreach (int order in new[] { 1, 3, 4 })
            {
                actor = Actor(session);
                Commit(actor, Move.SelectOrder, order);
                Commit(actor, Move.Confirm);
            }
            actor = Actor(session);
            var view = actor.Active;
            Assert.That(view.LegalPlacements.Select(action => action.Id), Is.EqualTo(view.LegalSlots));
            foreach (var action in rules.Actions)
            {
                var candidate = view.LegalPlacements.SingleOrDefault(item => item.Id == action.Id);
                string rejection = actor.Check(Make(actor, Move.Place, target: action.Id));
                Assert.That(candidate != null, Is.EqualTo(rejection == null), action.Id);
                if (candidate == null) continue;
                Assert.That(candidate.Workers, Is.EqualTo(action.Workers));
                Assert.That(candidate.PlacementCost, Is.EqualTo(action.PlacementCost));
            }
            Assert.That(view.LegalPlacements.Single(action => action.Id == "M03").PlacementCost.Gold, Is.EqualTo(75));
            AssertRange(actor, Move.BuyOil, view.MaximumOilPurchase);
            AssertRange(actor, Move.BuyInfluence, view.MaximumInfluencePurchase);
            Assert.That(actor.Check(Make(actor, Move.ActivateSpecial, target: "S01")), Is.EqualTo(view.ExchangeActivationFailure));
            Assert.That(actor.Check(Make(actor, Move.ActivateSpecial, target: "S02")), Is.EqualTo(view.DeclarationFailure));
            Assert.That(actor.Check(Make(actor, Move.Confirm)), Is.EqualTo("PlacementRequired"));

            Commit(actor, Move.Place, target: "M03");
            Assert.That(actor.Active.LegalPlacements, Is.Empty);
            Commit(actor, Move.Reset);
            Assert.That(actor.Active.LegalSlots, Does.Contain("M03"));
            PlayToVoting(session);
            actor = Actor(session);
            int votes = actor.Active.MaximumVoteAmount.Value;
            Assert.That(votes, Is.EqualTo(Self(actor).Influence).And.Positive);
            AssertRange(actor, Move.VoteYes, votes);
            AssertRange(actor, Move.VoteNo, votes);
            Assert.That(actor.Check(Make(actor, Move.Confirm)), Is.EqualTo("VoteRequired"));
            Commit(actor, Move.VoteYes, votes);
            Assert.That(actor.Check(Make(actor, Move.Confirm)), Is.Null);
            Commit(actor, Move.Reset);
            Assert.That(actor.Active.PendingVote, Is.Null);
        }

        [Test]
        public void TechnologyCandidatesExcludeEffectsThatWouldFailTheCommand()
        {
            var rules = RulesWith(new StartingValues(0, 1, int.MaxValue - 5, 1, 50, 10, 0, 0, 0, 0, 5));
            var session = Ready(rules);
            var actor = Actor(session);
            Commit(actor, Move.BuyOil, 1);
            Commit(actor, Move.Place, target: "R01");
            Commit(actor, Move.Confirm);
            foreach (string action in new[] { "P01", "P02", "P03" })
            {
                var rival = Actor(session);
                Commit(rival, Move.Place, target: action);
                Commit(rival, Move.Confirm);
            }
            Assert.That(Actor(session), Is.SameAs(actor));
            Commit(actor, Move.Place, target: "R02");
            var view = actor.Active;
            Assert.That(view.ChoiceId, Is.Not.EqualTo(Guid.Empty));
            Assert.That(view.TechnologyChoices, Is.EquivalentTo(new[] { "T1-02", "T1-03", "T1-04" }));
            foreach (var tile in rules.Technologies.Where(tile => tile.Tier == 1))
            {
                var command = Make(actor, Move.ChooseTechnology, target: tile.Id, choice: view.ChoiceId);
                Assert.That(actor.Check(command), Is.EqualTo(tile.Id == "T1-01" ? "ArithmeticOverflow" : null));
            }
            var rejected = Make(actor, Move.ChooseTechnology, target: "T1-01", choice: view.ChoiceId);
            Assert.That(actor.Submit(rejected), Is.EqualTo("ArithmeticOverflow"));
            Assert.That(actor.Active.Token, Is.EqualTo(view.Token));
            Commit(actor, Move.ChooseTechnology, target: "T1-04", choice: view.ChoiceId);
            Commit(actor, Move.Confirm);
        }

        [TestCase(0)]
        [TestCase(1)]
        public void MaintenanceChoicesAndAutomaticTurnsRespectAvailableFundCapacity(int capacity)
        {
            var exchange = new ExchangeRules(int.MaxValue - 50 - 9 * capacity, 50, 30, 50, 30);
            var rules = RulesWith(new StartingValues(100, 0, 50, 1, 10, 100, 0, 0, 0, 0, 1), exchange);
            var session = Ready(rules);
            var order = session.Public.Order.ToArray();
            PlayToVoting(session);
            for (int i = 0; i < 4; i++)
            {
                var actor = Actor(session);
                Commit(actor, Move.VoteNo);
                Commit(actor, Move.Confirm);
            }
            for (int i = 0; i < 4; i++)
            {
                var actor = Actor(session);
                Commit(actor, Move.PassIndustry);
                Commit(actor, Move.Confirm);
            }

            if (capacity > 0)
            {
                Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.MilitaryMaintenance));
                var actor = Actor(session);
                Assert.That(actor.Active.MaximumMaintenanceCoverage, Is.EqualTo(capacity));
                AssertRange(actor, Move.SelectMaintenanceCoverage, capacity);
                Commit(actor, Move.SelectMaintenanceCoverage, capacity);
                Commit(actor, Move.Confirm);
            }
            Assert.That((session.Public.Round, session.Public.Phase), Is.EqualTo((2, MatchPhase.OrderSelection)));
            Assert.That(order.Select(id => session.Public.Seats.Single(player => player.Id == id).Military),
                Is.EqualTo(new[] { 50 + 25 * capacity, 50, 50, 50 }));
            Assert.That(session.Public.Fund, Is.EqualTo(capacity > 0 ? 0 : int.MaxValue));
        }

        private static void AssertRange(GameSession.ActorPort actor, Move move, int maximum)
        {
            Assert.That(actor.Check(Make(actor, move, -1)), Is.Not.Null);
            Assert.That(actor.Check(Make(actor, move, 0)), Is.Null);
            Assert.That(actor.Check(Make(actor, move, maximum)), Is.Null);
            Assert.That(actor.Check(Make(actor, move, maximum + 1)), Is.Not.Null);
        }

        private static RuleSet RulesWith(StartingValues starting, ExchangeRules? exchange = null)
        {
            var rules = InitialStateTests.Rules;
            return RuleSet.Create(rules.Id, rules.Version, rules.CountryCount, rules.Rounds, starting, rules.Bounds,
                exchange ?? rules.Exchange, rules.Politics, rules.Military, rules.FinalResearchVictoryPointsPerSpace,
                rules.ResearchRewards, rules.RankAwards, rules.Actions, rules.Technologies, rules.Agendas, rules.Industries);
        }

        private static void PlayToVoting(GameSession session)
        {
            while (session.Public.Phase == MatchPhase.Development)
            {
                var actor = Actor(session);
                Commit(actor, Move.Place, target: "A04");
                Commit(actor, Move.Confirm);
            }
            Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.AgendaVoting));
        }
    }
}
