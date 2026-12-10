using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using StrategyBoardGame.AI;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;
using static StrategyBoardGame.Tests.EditMode.ApprovedMatchIntegrationTests;
using static StrategyBoardGame.Tests.EditMode.TransactionTests;

namespace StrategyBoardGame.Tests.EditMode
{
    public sealed class AiPolicyTests
    {
        [TestCase(9, VictoryKind.Normal)]
        [TestCase(31, VictoryKind.Military)]
        public void FourAiCountriesCompleteApprovedMatches(int seed, VictoryKind expected)
        {
            var rules = InitialStateTests.Rules;
            var trace = PlayMatch(rules, (ulong)seed, expected);
            if (expected == VictoryKind.Normal)
                Assert.That(PlayMatch(rules, (ulong)seed, expected), Is.EqualTo(trace));
        }

        private static string[] PlayMatch(RuleSet rules, ulong seed, VictoryKind expected)
        {
            var countries = InitialStateTests.Seats;
            var session = new GameSession(rules, countries, seed);
            var runners = countries.Select((id, index) =>
                new AiTurnRunner(session.BindSeat(index), new StrategicAiPolicy((ulong)(200 + index)))).ToArray();
            var trace = new List<string>();
            var phases = new HashSet<MatchPhase>();
            var placements = new HashSet<string>();
            var agendas = new HashSet<string>();
            var orders = new HashSet<int>();
            int advances = 0, purchases = 0, choices = 0, turns = 0;
            while (session.Public.Phase != MatchPhase.Ended)
            {
                var board = session.Public;
                Assert.That(++turns, Is.LessThan(400), "Match did not finish");
                int index = Array.IndexOf(countries, board.Actor);
                var result = runners[index].PlayTurn();
                Assert.That(result.Failure, Is.Null, $"R{board.Round} {board.Phase} {board.Actor}");
                Assert.That(result.Executed.Last().Move, Is.EqualTo(Move.Confirm));
                Assert.That(result.Executed.Count(action => action.Move == Move.Place), Is.LessThanOrEqualTo(1));
                Assert.That(result.Executed.All(action => action.Move != Move.Reset), Is.True);
                Assert.That(session.Public.Version, Is.EqualTo(board.Version + 1));
                phases.Add(board.Phase);
                if (board.AgendaId != null) agendas.Add(board.AgendaId);
                foreach (var action in result.Executed)
                {
                    if (action.Move == Move.Place) placements.Add(action.Target);
                    if (action.Move == Move.SelectOrder) orders.Add(action.Amount);
                    if (action.Move == Move.AdvanceIndustry) advances++;
                    if (action.Move == Move.BuyOil || action.Move == Move.BuyInfluence) purchases++;
                    if (action.Move == Move.ChooseTechnology) choices++;
                }
                trace.Add($"{board.Round}/{board.Phase}/{board.Actor}: {string.Join(", ", result.Executed)}");
            }
            var final = session.Public;
            Assert.That(final.RulesHash, Is.EqualTo(rules.ContentHash));
            Assert.That(final.Result.Kind, Is.EqualTo(expected));
            Assert.That(final.Result.Ranking, Is.EquivalentTo(countries));
            if (expected == VictoryKind.Normal)
            {
                Assert.That(final.Round, Is.EqualTo(rules.Rounds));
                Assert.That(agendas.Count, Is.EqualTo(rules.Rounds));
            }
            else
                Assert.That(trace.Last(), Does.Contain("ActivateSpecial S02, Confirm"));
            Assert.That(phases, Is.SupersetOf(new[] { MatchPhase.OrderSelection, MatchPhase.Development,
                MatchPhase.AgendaVoting, MatchPhase.Industry }));
            Assert.That(placements.Count, Is.GreaterThan(7));
            Assert.That(orders.Count, Is.EqualTo(countries.Length));
            Assert.That(advances, Is.GreaterThan(0));
            Assert.That(choices, Is.GreaterThan(0));
            trace.Add(string.Join(", ", final.Result.Ranking));
            TestContext.WriteLine($"Seed {seed}: R{final.Round} {final.Result.Kind}, {turns} turns, " +
                $"{advances} advances, {purchases} purchases, {choices} technology choices; " +
                $"phases {string.Join(", ", phases)}; ranking {trace.Last()}.");
            return trace.ToArray();
        }

        [Test]
        public void WorkerlessReservationBuysOnlyTheAcquisitionShortfallAndConfirms()
        {
            var session = Ready(Edited(gold: 165, workers: 1));
            var reserved = Actor(session);
            string owner = Self(reserved).Id;
            Commit(reserved, Move.Place, target: "S01");
            Commit(reserved, Move.Confirm);
            PlayPlacement(session, "A01");
            PlayPlacement(session, "A04");
            PlayPlacement(session, "A04");
            Assert.That(Actor(session), Is.SameAs(reserved));
            Assert.That(Self(reserved).AvailableWorkers, Is.Zero);

            var actions = Run(reserved);
            Assert.That(actions.Take(2), Is.EqualTo(new[]
            {
                new AiAction(Move.BuyOil, 1), new AiAction(Move.ActivateSpecial, target: "S01")
            }));
            Assert.That(actions.All(action => action.Move != Move.Place), Is.True);
            Assert.That(actions.Last().Move, Is.EqualTo(Move.Confirm));
            Assert.That(session.Public.ExchangeOwner, Is.EqualTo(owner));
            Assert.That(session.Public.Seats.Single(player => player.Id == owner).VictoryPoints, Is.EqualTo(15));
        }

        [Test]
        public void ReservedDeclarationBeatsPlacementAndPaysTheEngineQuote()
        {
            var approved = InitialStateTests.Rules;
            var changed = approved.Actions.Select(action => Magnitude(action, "M03", EffectKind.Military, 70));
            var session = Ready(Edited(gold: 250, workers: 4, actions: changed));
            var declarer = Actor(session);
            string country = Self(declarer).Id;
            PlayPlacement(session, "S02");
            for (int i = 0; i < 3; i++) PlayPlacement(session, "A04");
            PlayPlacement(session, "M03");
            for (int i = 0; i < 3; i++) PlayPlacement(session, "A04");

            Assert.That(declarer.Active.DeclarationFailure, Is.Null);
            Assert.That(Self(declarer).AvailableWorkers, Is.EqualTo(1));
            Assert.That(declarer.Active.Maintenance.GoldSpent, Is.EqualTo(30));
            int gold = Self(declarer).Gold;
            Assert.That(Run(declarer), Is.EqualTo(new[]
            {
                new AiAction(Move.ActivateSpecial, target: "S02"), new AiAction(Move.Confirm)
            }));
            Assert.That(session.Public.Result.Kind, Is.EqualTo(VictoryKind.Military));
            Assert.That(session.Public.Result.Winner, Is.EqualTo(country));
            Assert.That(session.Public.Seats.Single(player => player.Id == country).Gold, Is.EqualTo(gold - 30));
        }

        [Test]
        public void RequiredChoicesAreRefreshedForDevelopmentChainsAndAgendaResearch()
        {
            var approved = InitialStateTests.Rules;
            var longResearch = approved.Actions.Select(action => Magnitude(action, "R01", EffectKind.ResearchAdvance, 13));
            var development = Ready(Edited(workers: 1, actions: longResearch));
            var researcher = Actor(development);
            Commit(researcher, Move.Place, target: "R01");
            var seen = new HashSet<Guid>();
            var audited = new ObservingPolicy(context =>
            {
                if (context.Candidates.All(candidate => candidate.Action.Move == Move.ChooseTechnology))
                {
                    Assert.That(context.Turn.ChoiceId, Is.Not.EqualTo(Guid.Empty));
                    Assert.That(seen.Add(context.Turn.ChoiceId), Is.True);
                    Assert.That(context.Candidates.Select(candidate => candidate.Action.Target),
                        Is.EquivalentTo(context.Turn.TechnologyChoices));
                }
            });
            Assert.That(Run(researcher, audited).Select(action => action.Move), Is.EqualTo(new[]
                { Move.ChooseTechnology, Move.ChooseTechnology, Move.ChooseTechnology, Move.Confirm }));
            Assert.That(seen.Count, Is.EqualTo(3));

            var agenda = StartAgenda("AG-04", Edited(workers: 2));
            PlayPlacement(agenda, "R03");
            while (agenda.Public.Phase == MatchPhase.Development) PlayPlacement(agenda, "A04");
            for (int i = 0; i < 4; i++) Vote(agenda, Move.VoteYes, i == 0 ? 1 : 0);
            Assert.That(agenda.Public.Phase, Is.EqualTo(MatchPhase.AgendaResearch));
            Assert.That(Run(Actor(agenda), audited).Select(action => action.Move),
                Is.EqualTo(new[] { Move.ChooseTechnology, Move.Confirm }));
            Assert.That(agenda.Public.Phase, Is.EqualTo(MatchPhase.Industry));
        }

        [Test]
        public void RiotRecoveryRestoresGoldRewardsAndMaintenanceChoosesAnIntermediatePayment()
        {
            var riot = Ready(Edited(support: 10, gold: 0));
            var actor = Actor(riot);
            string country = Self(actor).Id;
            Run(actor);
            Assert.That(riot.Public.Seats.Single(player => player.Id == country).Support,
                Is.GreaterThanOrEqualTo(InitialStateTests.Rules.Politics.NonRiotSupportThreshold));

            var approved = InitialStateTests.Rules;
            var actions = approved.Actions.Select(action =>
                Magnitude(Magnitude(action, "M03", EffectKind.Military, 80), "M01", EffectKind.Military, 55));
            var military = Ready(Edited(gold: 170, workers: 2, actions: actions));
            var lead = Actor(military);
            string leader = Self(lead).Id;
            PlayPlacement(military, "M03");
            PlayPlacement(military, "M01");
            while (military.Public.Phase == MatchPhase.Development) PlayPlacement(military, "A04");
            while (military.Public.Phase == MatchPhase.AgendaVoting) Vote(military, Move.VoteNo, 0);
            Commit(lead, Move.AdvanceIndustry);
            Commit(lead, Move.Confirm);
            while (military.Public.Phase == MatchPhase.Industry)
            {
                Commit(Actor(military), Move.PassIndustry);
                Commit(Actor(military), Move.Confirm);
            }

            Assert.That(military.Public.Phase, Is.EqualTo(MatchPhase.MilitaryMaintenance));
            Assert.That(lead.Active.MaximumMaintenanceCoverage, Is.EqualTo(2));
            Assert.That(Run(lead), Is.EqualTo(new[]
                { new AiAction(Move.SelectMaintenanceCoverage, 1), new AiAction(Move.Confirm) }));
            Assert.That(military.Public.Seats.Single(player => player.Id == leader).Military, Is.EqualTo(75));
        }

        [Test]
        public void ConfirmedVotesCanFavorAZeroVoteAndIndustryBuysOnlyWhatItNeeds()
        {
            var session = StartAgenda("AG-01", Edited(workers: 1));
            while (session.Public.Phase == MatchPhase.Development) PlayPlacement(session, "A04");
            string firstInvestor = session.Public.Order[0];
            for (int i = 0; i < 3; i++)
                Vote(session, Move.VoteYes, session.Public.Actor == firstInvestor ? Self(Actor(session)).Influence : 0);
            var voter = Actor(session);
            string chair = Self(voter).Id;
            int influence = Self(voter).Influence;
            int gold = Self(voter).Gold;
            var ballot = Run(voter);
            Assert.That(ballot, Is.EqualTo(new[] { new AiAction(Move.VoteYes, 0), new AiAction(Move.Confirm) }));
            var rewarded = session.Public.Seats.Single(player => player.Id == chair);
            Assert.That((rewarded.Gold, rewarded.Influence), Is.EqualTo((gold + 30, influence)));

            var first = Actor(session);
            string investor = Self(first).Id;
            Assert.That(Self(first).Influence, Is.Zero);
            Assert.That(Run(first), Is.EqualTo(new[] { new AiAction(Move.BuyInfluence, 1),
                new AiAction(Move.AdvanceIndustry), new AiAction(Move.Confirm) }));
            Assert.That(session.Public.Seats.Single(player => player.Id == investor).Industry, Is.EqualTo(1));

            var conservative = Actor(session);
            Assert.That(conservative.Active.Industry.AdvanceFailure, Is.Null);
            var cashPolicy = new StrategicAiPolicy(weights: new AiWeights(gold: 0.5, victoryPoints: 0, production: 0));
            Assert.That(Run(conservative, cashPolicy), Is.EqualTo(new[]
                { new AiAction(Move.PassIndustry), new AiAction(Move.Confirm) }));
        }

        [Test]
        public void LateOrderWinsWhenTheTieBreakOutweighsSlotCompetition()
        {
            var actions = InitialStateTests.Rules.Actions
                .Select(action => Magnitude(action, "A01", EffectKind.TemporaryWorkers, 1));
            var match = new GameSession(Edited(workers: 1, actions: actions), InitialStateTests.Seats, 9);
            var policy = new StrategicAiPolicy(weights: new AiWeights(gold: 0, victoryPoints: 0.4, production: 0, military: 0));
            var actor = Actor(match);
            Assert.That(actor.Active.OrderChoices, Is.EqualTo(new[] { 1, 2, 3, 4 }));
            Assert.That(Run(actor, policy).First(), Is.EqualTo(new AiAction(Move.SelectOrder, 4)));
        }

        [Test]
        public void ProductionIsPreferredEarlyAndResearchPointsMatterAtTheEnd()
        {
            var rules = Edited(workers: 1);
            var match = Ready(rules);
            var first = Run(Actor(match)).First(action => action.Move == Move.Place);
            Assert.That(new[] { "E01", "E03" }, Does.Contain(first.Target));
            while (match.Public.Round < rules.Rounds)
            {
                switch (match.Public.Phase)
                {
                    case MatchPhase.Development: PlayPlacement(match, "A04"); break;
                    case MatchPhase.AgendaVoting: Vote(match, Move.VoteNo, 0); break;
                    case MatchPhase.Industry:
                        Commit(Actor(match), Move.PassIndustry);
                        Commit(Actor(match), Move.Confirm);
                        break;
                    case MatchPhase.OrderSelection: SelectRemainingOrder(match); break;
                    default: Assert.Fail($"Unexpected phase {match.Public.Phase}"); break;
                }
            }
            SelectRemainingOrder(match);
            var actor = Actor(match);
            IAiPolicy inspect = new ObservingPolicy(context =>
            {
                if (context.Candidates.Any(candidate => candidate.Action.Move == Move.Place))
                {
                    var policy = new StrategicAiPolicy();
                    var production = context.Candidates.Single(candidate => candidate.Action.Target == "E03");
                    var research = context.Candidates.Single(candidate => candidate.Action.Target == "R01");
                    Assert.That(policy.Evaluate(context, research), Is.GreaterThan(policy.Evaluate(context, production)));
                }
            });
            Run(actor, inspect);
        }

        [Test]
        public void IndustryAtStageFiveCanPassAndConfirm()
        {
            var session = Ready(Edited(gold: 2000, workers: 1));
            string country = session.Public.Actor;
            int invested = 0;
            while (session.Public.Phase != MatchPhase.Ended)
            {
                switch (session.Public.Phase)
                {
                    case MatchPhase.OrderSelection: SelectRemainingOrder(session); break;
                    case MatchPhase.Development: PlayPlacement(session, "A04"); break;
                    case MatchPhase.AgendaVoting: Vote(session, Move.VoteNo, 0); break;
                    case MatchPhase.Industry:
                        var actor = Actor(session);
                        if (session.Public.Actor == country)
                        {
                            var actions = Run(actor);
                            if (invested < 5)
                            {
                                Assert.That(actions.Select(action => action.Move), Does.Contain(Move.AdvanceIndustry));
                                invested++;
                            }
                            else
                                Assert.That(actions, Is.EqualTo(new[]
                                    { new AiAction(Move.PassIndustry), new AiAction(Move.Confirm) }));
                        }
                        else
                        {
                            Commit(actor, Move.PassIndustry);
                            Commit(actor, Move.Confirm);
                        }
                        break;
                    default: Assert.Fail($"Unexpected phase {session.Public.Phase}"); break;
                }
            }
            Assert.That(session.Public.Seats.Single(player => player.Id == country).Industry, Is.EqualTo(5));
        }

        [Test]
        public void ForecastIsPrivateAndAStaleOrInvalidDecisionStopsWithoutRetry()
        {
            var session = Ready();
            var actor = Actor(session);
            var other = Enumerable.Range(0, 4).Select(session.BindSeat).First(port => port != actor);
            var before = actor.Active;
            var command = Make(actor, Move.BuyOil, 1);
            var forecast = actor.Project(before, command);
            Assert.That(forecast.Player.Oil, Is.EqualTo(before.Position.Player.Oil + 1));
            Assert.That(actor.Active.Token, Is.EqualTo(before.Token));
            Assert.That(actor.Public, Is.SameAs(other.Public));
            Assert.That(other.Project(before, command), Is.Null);
            Assert.That(actor.Project(before, Make(actor, Move.Confirm)), Is.Null);
            Assert.That(actor.Project(before, command, command), Is.Null);
            Assert.That(new AiTurnRunner(other, new StrategicAiPolicy()).PlayTurn().Failure, Is.EqualTo("NoActiveTurn"));

            var invalid = new AiTurnRunner(actor, new ResetPolicy()).PlayTurn();
            Assert.That(invalid.Failure, Does.StartWith("PolicyChoseOutsideCandidates"));
            Assert.That(invalid.Executed, Is.Empty);
            Assert.That(actor.Active.Token, Is.EqualTo(before.Token));

            int decisions = 0;
            var stale = new AiTurnRunner(actor, new ObservingPolicy(_ =>
            {
                decisions++;
                Commit(actor, Move.BuyOil, 1);
            })).PlayTurn();
            Assert.That(stale.Failure, Does.Contain("StaleCommand"));
            Assert.That(stale.Executed, Is.Empty);
            Assert.That(decisions, Is.EqualTo(1));
            Assert.That(actor.Project(before, command), Is.Null);
        }

        private static ActionRule Magnitude(ActionRule action, string id, EffectKind kind, int amount)
        {
            if (action.Id != id) return action;
            return new ActionRule(id, action.Workers, action.PlacementCost, action.Occupancy,
                action.Effects.Select(effect => effect.Kind == kind
                    ? new Effect(kind, amount, effect.Target, effect.Timing) : effect), action.Special);
        }

        private static GameSession StartAgenda(string id, RuleSet rules)
        {
            ulong seed = 0;
            while (new GameState(rules, InitialStateTests.Seats, seed).Deck[0] != id) seed++;
            var match = new GameSession(rules, InitialStateTests.Seats, seed);
            SelectRemainingOrder(match);
            return match;
        }

        private static void SelectRemainingOrder(GameSession match)
        {
            while (match.Public.Phase == MatchPhase.OrderSelection)
            {
                var actor = Actor(match);
                Commit(actor, Move.SelectOrder, actor.Active.OrderChoices.First());
                Commit(actor, Move.Confirm);
            }
        }

        private static void PlayPlacement(GameSession session, string slot)
        {
            var actor = Actor(session);
            Commit(actor, Move.Place, target: slot);
            Commit(actor, Move.Confirm);
        }

        private static void Vote(GameSession session, Move side, int amount)
        {
            var actor = Actor(session);
            Commit(actor, side, amount);
            Commit(actor, Move.Confirm);
        }

        private static IReadOnlyList<AiAction> Run(GameSession.ActorPort actor, IAiPolicy policy = null)
        {
            var turn = actor.Active;
            var result = new AiTurnRunner(actor, policy ?? new StrategicAiPolicy()).PlayTurn();
            Assert.That(result.Failure, Is.Null, $"R{turn.Preview.Round} {turn.Preview.Phase} {turn.Preview.Actor}");
            Assert.That(result.Executed.Last().Move, Is.EqualTo(Move.Confirm));
            return result.Executed;
        }

        private sealed class ObservingPolicy : IAiPolicy
        {
            private readonly StrategicAiPolicy policy = new StrategicAiPolicy();
            private readonly Action<AiDecisionContext> observe;
            internal ObservingPolicy(Action<AiDecisionContext> observe) { this.observe = observe; }
            public AiAction? Choose(AiDecisionContext context)
            {
                observe(context);
                return policy.Choose(context);
            }
        }

        private sealed class ResetPolicy : IAiPolicy
        {
            public AiAction? Choose(AiDecisionContext context) => new AiAction(Move.Reset);
        }
    }
}
