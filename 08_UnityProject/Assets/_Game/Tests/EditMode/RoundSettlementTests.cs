using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;
using static StrategyBoardGame.Tests.EditMode.TransactionTests;

namespace StrategyBoardGame.Tests.EditMode
{
    public sealed class RoundSettlementTests
    {
        [Test]
        public void MaintenanceChoicesCommitInOrderAndResetKeepsPriorPayments()
        {
            var session = Ready(WithStarting(military: 90));
            var order = session.Public.Order.ToArray();
            PlayToIndustry(session);
            FinishIndustry(session, buyOilFor: order[1]);

            Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.MilitaryMaintenance));
            Assert.That(session.Public.Actor, Is.EqualTo(order[0]));
            var first = Actor(session);
            var start = session.Public;
            Assert.That(first.Active.SettlementPayment.Value.RequiredOil, Is.EqualTo(3));
            Assert.That(first.Active.MaximumMaintenanceCoverage, Is.EqualTo(1));
            Assert.That(first.Active.CanUseExchange, Is.False);
            Assert.That(Send(first, Move.BuyOil, 0), Is.EqualTo("WrongPhase"));
            Assert.That(Send(first, Move.ActivateSpecial, target: "S02"), Is.Not.Null);
            Assert.That(Send(first, Move.SelectMaintenanceCoverage, 2), Is.EqualTo("InvalidMaintenancePayment"));

            Assert.That(Send(first, Move.SelectMaintenanceCoverage, 1), Is.Null);
            Assert.That(first.Active.SettlementPayment.Value.GoldSpent, Is.EqualTo(30));
            Assert.That(first.Active.SettlementPayment.Value.MilitaryAfter, Is.EqualTo(90));
            Assert.That(session.Public, Is.SameAs(start));
            Accept(first, Move.Reset);
            Assert.That(first.Active.SettlementPayment.Value.OilCoveredByGold, Is.Zero);
            Assert.That(first.Active.SettlementPayment.Value.MilitaryAfter, Is.EqualTo(75));
            Assert.That(first.Active.Preview.Fund, Is.EqualTo(start.Fund));
            Accept(first, Move.SelectMaintenanceCoverage, 1);
            Accept(first, Move.Confirm);

            var committed = session.Public;
            var payments = committed.Actions.Last().RoundReport.Payments;
            Assert.That(payments.Select(p => p.Country), Is.EqualTo(order.Take(2)));
            Assert.That(payments[0].Payment.GoldSpent, Is.EqualTo(30));
            Assert.That(payments[1].Payment.OilSpent, Is.EqualTo(3));
            Assert.That(committed.Actor, Is.EqualTo(order[2]));
            Assert.That(committed.Fund, Is.EqualTo(start.Fund + 9));
            Assert.That(committed.Seats.Single(p => p.Id == order[0]).Gold,
                Is.EqualTo(start.Seats.Single(p => p.Id == order[0]).Gold - 30));
            Assert.That(committed.Seats.Where(p => order.Take(2).Contains(p.Id))
                .Select(p => p.Oil), Is.All.Zero);
            var third = Actor(session);
            Accept(third, Move.SelectMaintenanceCoverage, 1);
            Accept(third, Move.Reset);
            Assert.That(session.Public, Is.SameAs(committed));
            Assert.That(third.Active.SettlementPayment.Value.MilitaryAfter, Is.EqualTo(75));
            Accept(third, Move.Confirm);
            Assert.That(session.Public.Actor, Is.EqualTo(order[3]));
            Accept(Actor(session), Move.Confirm);

            var settled = session.Public;
            Assert.That((settled.Round, settled.Phase, settled.Fund),
                Is.EqualTo((2, MatchPhase.OrderSelection, start.Fund + 9)));
            Assert.That(order.Select(id => settled.Seats.Single(p => p.Id == id).Military),
                Is.EqualTo(new[] { 90, 90, 75, 75 }));
            Assert.That(order.Select(id => settled.Seats.Single(p => p.Id == id).VictoryPointsBySource
                .GetValueOrDefault("Military rank")), Is.EqualTo(new[] { 4, 4, 0, 0 }));
        }

        [Test]
        public void OilOnlyNoAffordableGoldAndMaintenanceTechnologyAllSettleAutomatically()
        {
            var state = AtLastIndustryTurn(1, 90, 90, 90, 0);
            var (a, b, c) = (state.Players[0], state.Players[1], state.Players[2]);
            a.Oil = 4;
            b.Oil = 1;
            b.Gold = 29;
            c.Oil = 1;
            state.Tiles["T3-03"] = c.Id;
            CompleteLastIndustryTurn(state);
            Assert.That(state.Phase, Is.EqualTo(MatchPhase.OrderSelection));
            Assert.That((a.Oil, a.Military, b.Oil, b.Gold, b.Military, c.Oil, c.Military),
                Is.EqualTo((1, 90, 0, 29, 50, 0, 90)));
        }

        [TestCase(1, 20, 10, 10, 10, 6, 1, 1, 1)]
        [TestCase(3, 20, 20, 10, 0, 6, 6, 0, 0)]
        [TestCase(4, 20, 10, 10, 0, 8, 2, 2, 0)]
        [TestCase(5, 20, 20, 20, 20, 3, 3, 3, 3)]
        [TestCase(6, 20, 0, 0, 0, 10, 0, 0, 0)]
        [TestCase(6, 0, 0, 0, 0, 0, 0, 0, 0)]
        public void RankPointsUseOccupiedPlacesAndExcludeZeroMilitary(int round, int militaryA, int militaryB,
            int militaryC, int militaryD, int pointsA, int pointsB, int pointsC, int pointsD)
        {
            var state = AtLastIndustryTurn(round, militaryA, militaryB, militaryC, militaryD);
            CompleteLastIndustryTurn(state);
            Assert.That(state.Players.Select(p => p.Points.GetValueOrDefault("Military rank")),
                Is.EqualTo(new[] { pointsA, pointsB, pointsC, pointsD }));
        }

        [TestCase(1, null, 20, 10, 11, 0, 65, 0)]
        [TestCase(1, "B", 20, 10, 50, 11, 0, 65)]
        [TestCase(1, "B", 20, 10, 50, 10, 0, 0)]
        [TestCase(1, null, 20, 10, 10, 50, 0, 0)]
        [TestCase(1, null, 20, 20, 50, 50, 0, 0)]
        [TestCase(1, null, 0, 0, 50, 50, 0, 0)]
        [TestCase(6, null, 20, 10, 50, 50, 65, 0)]
        [TestCase(6, null, 20, 20, 50, 50, 0, 0)]
        public void ExchangeFundPaysBeforeSupportLossOrCarriesOnlyWithoutRecipient(int round, string owner,
            int militaryA, int militaryB, int supportA, int supportB, int gainA, int gainB)
        {
            var state = AtLastIndustryTurn(round, militaryA, militaryB, 0, 0);
            state.ExchangeOwner = owner;
            state.Fund = 65;
            state.Players[0].Support = supportA;
            state.Players[1].Support = supportB;
            var startingGold = state.Players.Select(p => p.Gold).ToArray();
            CompleteLastIndustryTurn(state);
            Assert.That(state.Players.Select((p, i) => p.Gold - startingGold[i]),
                Is.EqualTo(new[] { gainA, gainB, 0, 0 }));
            Assert.That(state.Fund, Is.EqualTo(round < 6 && owner == null && militaryA == militaryB ? 65 : 0));
        }

        [Test]
        public void RoundCleanupKeepsPermanentStateAndNextPreparationUsesSettledSupport()
        {
            var state = AtLastIndustryTurn(1, 10, 10, 10, 10);
            var (a, b, c) = (state.Players[0], state.Players[1], state.Players[2]);
            state.ExchangeOwner = b.Id;
            state.Tiles["T1-03"] = a.Id;
            state.Tiles["T3-02"] = a.Id;
            a.Support = 38;
            b.Support = 39;
            c.Support = 3;
            a.Industry = 1;
            a.IndustryAdvancedThisRound = true;
            a.Points["Industry 1"] = 3;
            a.GoldProduction = 75;
            a.OilProduction = 3;
            a.Research = 3;
            a.Claimed.Add(3);
            a.AvailableBase = 2;
            a.TemporaryWorkers = 2;
            a.Influence = 4;
            Assert.That(a.BaseWorkers, Is.EqualTo(state.Rules.Starting.Workers));
            state.Slots["A03"] = a.Id;
            state.Slots["S02"] = c.Id;
            state.DeckPosition = 1;
            state.Agenda = state.Rules.Agendas.Single(card => card.Id == state.Deck[0]);
            state.Chair = 2;
            state.Outcome = AgendaOutcome.Yes;
            state.Votes.Add((0, VoteSide.Yes, 2));
            state.IndustryGoldDiscount = 30;
            state.Placed = true;

            CompleteLastIndustryTurn(state);
            Assert.That(state.Priority, Is.EqualTo(new[] { 3, 2, 1, 0 }));
            Assert.That(state.Order, Is.All.EqualTo(-1));
            Assert.That((a.Support, b.Support, c.Support), Is.EqualTo((31, 29, 0)));
            Assert.That((a.Workers, a.Influence, a.IndustryAdvancedThisRound, state.Placed), Is.EqualTo((0, 0, false, false)));
            Assert.That(state.Slots.Values, Is.All.Null);
            Assert.That((state.Chair, state.IndustryGoldDiscount, state.DeckPosition), Is.EqualTo((-1, 0, 1)));
            Assert.That(state.Agenda, Is.Null);
            Assert.That(state.Outcome, Is.Null);
            Assert.That(state.Votes, Is.Empty);
            Assert.That((state.ExchangeOwner, state.Tiles["T1-03"], state.Tiles["T3-02"]), Is.EqualTo(("B", "A", "A")));
            Assert.That((a.Industry, a.Research, a.Claimed.Single(), a.Points["Industry 1"], a.Military),
                Is.EqualTo((1, 3, 3, 3, 10)));

            int goldA = a.Gold, goldB = b.Gold, oilA = a.Oil, oilB = b.Oil;
            for (int number = 1; number <= 4; number++)
            {
                state.SelectOrder(number);
                state.Confirm();
            }
            Assert.That(state.Phase, Is.EqualTo(MatchPhase.Development));
            Assert.That(state.Order, Is.EqualTo(new[] { 3, 2, 1, 0 }));
            Assert.That((a.Gold, b.Gold, a.Oil, b.Oil, a.Workers, b.Workers, state.Fund),
                Is.EqualTo((goldA + 75, goldB, oilA + 3, oilB + 1, 6, 5, 50)));
            Assert.Throws<InvalidOperationException>(() => state.Place("S01"));
        }


        [Test]
        public void AutomationTechnologyDoesNotGrantAWorkerOnAcquisitionTurn()
        {
            var state = AtLastIndustryTurn(1, 10, 10, 10, 10);
            state.Phase = MatchPhase.Development;
            state.Actor = 0;
            var player = state.Players[0];
            player.Research = 12;
            player.AvailableBase = player.BaseWorkers;
            state.Place("R01");
            Assert.That(state.ChoiceTier, Is.EqualTo(3));
            state.Choose("T3-02", state.ChoiceId);
            Assert.That(state.Tiles["T3-02"], Is.EqualTo(player.Id));
            Assert.That((player.BaseWorkers, player.Workers, player.TemporaryWorkers), Is.EqualTo((5, 4, 0)));
            state.Confirm();
            Assert.That(player.Workers, Is.EqualTo(4));
        }

        [Test]
        public void SixRoundsUseEachAgendaOnceAndEndWithOnlyFinalResearchAdded()
        {
            var session = Ready(WithStarting(military: 10));
            var agendas = new HashSet<string>();
            for (int round = 1; round <= 6; round++)
            {
                Assert.That(session.Public.Round, Is.EqualTo(round));
                Assert.That(session.Public.Fund, Is.EqualTo(50 * round));
                var prepare = session.Public.Actions.Last();
                Assert.That(prepare.RoundReport.ProductionEnd, Is.EqualTo(prepare.Changes.Count));
                PlayToIndustry(session, research: true);
                Assert.That(agendas.Add(session.Public.AgendaId), Is.True);
                Assert.That(session.Public.UnusedAgendaIds.Count, Is.EqualTo(6 - round));
                var before = session.Public;
                int rankPoints = round <= 2 ? 2 : 3;
                var finalConfirm = FinishIndustry(session);
                var after = session.Public;
                var report = after.Actions.Last().RoundReport;
                Assert.That(report.Round, Is.EqualTo(round));
                Assert.That(report.FundDue, Is.EqualTo(50 * round));
                Assert.That(report.Paid, Is.Zero);
                Assert.That(report.Recipient, Is.Null);
                Assert.That(report.CleanupEnd, Is.LessThanOrEqualTo(after.Actions.Last().Changes.Count));
                Assert.That(after.Seats.Sum(p => p.VictoryPointsBySource.GetValueOrDefault("Chair")), Is.EqualTo(5 * round));
                Assert.That(after.Seats.Sum(p => p.VictoryPointsBySource.GetValueOrDefault("Military rank")),
                    Is.EqualTo(4 * (2 * Math.Min(2, round) + 3 * Math.Max(0, round - 2))));
                if (round < 6)
                {
                    Assert.That(after.Phase, Is.EqualTo(MatchPhase.OrderSelection));
                    Assert.That(after.Priority, Is.EqualTo(before.Order.Reverse()
                        .OrderBy(id => after.Seats.Single(player => player.Id == id).VictoryPoints)));
                    Assert.That(after.Seats.All(p => !p.VictoryPointsBySource.ContainsKey("Final research")), Is.True);
                    SelectOrder(session);
                    continue;
                }

                Assert.That(after.Seats.Any(p => p.Research > 0), Is.True);
                foreach (var player in after.Seats)
                {
                    int researchPoints = player.Research * 2;
                    Assert.That(player.VictoryPointsBySource["Final research"], Is.EqualTo(researchPoints));
                    Assert.That(player.VictoryPoints,
                        Is.EqualTo(before.Seats.Single(p => p.Id == player.Id).VictoryPoints + rankPoints + researchPoints));
                }
                Assert.That((after.Round, after.Phase, after.Fund, after.Result.Kind),
                    Is.EqualTo((6, MatchPhase.Ended, 0, VictoryKind.Normal)));
                Assert.That(after.Result.Ranking, Is.EqualTo(before.Order.Reverse()
                    .OrderByDescending(id => after.Seats.Single(player => player.Id == id).VictoryPoints)));
                Assert.That(after.Result.Winner, Is.EqualTo(after.Result.Ranking[0]));
                var seat = session.BindSeat(0);
                foreach (Move move in Enum.GetValues(typeof(Move)))
                {
                    var rejected = new Command(session.MatchId, after.Seats[0].Id, 0, Guid.Empty, Guid.NewGuid(), move);
                    Assert.That(seat.Check(rejected), Is.EqualTo("GameEnded"), move.ToString());
                    Assert.That(seat.Submit(rejected), Is.EqualTo("GameEnded"), move.ToString());
                }
                Assert.That(seat.Submit(finalConfirm), Is.EqualTo("GameEnded"));
                Assert.That(session.Public, Is.SameAs(after));
            }
        }

        [Test]
        public void EqualFinalPointsAreRankedInReverseSixthRoundOrder()
        {
            var state = AtLastIndustryTurn(6, 0, 0, 0, 0);
            state.Order = new[] { 2, 0, 3, 1 };
            state.Actor = 1;
            CompleteLastIndustryTurn(state);
            Assert.That(state.Result.Ranking, Is.EqualTo(new[] { "B", "D", "A", "C" }));
        }

        [Test]
        public void WorldWarInRoundTwoSkipsAllLaterPhasesAndResearchPoints()
        {
            var session = Ready(WithStarting(military: 30, workers: 12));
            var winner = Actor(session);
            string winnerId = Self(winner).Id;
            PlayToIndustry(session, research: true);
            FinishIndustry(session);
            Assert.That(session.Public.Round, Is.EqualTo(2));
            SelectOrder(session, first: winnerId);
            Assert.That(Actor(session), Is.SameAs(winner));
            foreach (string action in new[] { "S02", "M03", "M01", "M02", "C03" })
            {
                Accept(winner, Move.Place, target: action);
                var active = winner.Active;
                if (active.ChoiceId != Guid.Empty)
                    Assert.That(winner.Submit(Make(winner, Move.ChooseTechnology, target: active.TechnologyChoices[0],
                        choice: active.ChoiceId)), Is.Null);
                if (action == "C03") break;
                Accept(winner, Move.Confirm);
                while (Actor(session) != winner)
                {
                    var rival = Actor(session);
                    Accept(rival, Move.Place, target: "A04");
                    Accept(rival, Move.Confirm);
                }
            }
            var before = winner.Active.Preview;
            Accept(winner, Move.BuyOil, 2);
            Accept(winner, Move.ActivateSpecial, target: "S02");
            Accept(winner, Move.Confirm);
            var ended = session.Public;
            Assert.That((ended.Round, ended.Phase, ended.Result.Kind, ended.Result.Winner, ended.Fund),
                Is.EqualTo((2, MatchPhase.Ended, VictoryKind.Military, winnerId, 0)));
            Assert.That(ended.UnusedAgendaIds.Count, Is.EqualTo(5));
            Assert.That(ended.Seats.Select(p => p.VictoryPoints), Is.EqualTo(before.Seats.Select(p => p.VictoryPoints)));
            Assert.That(ended.Seats.Single(p => p.Id == winnerId).Support,
                Is.EqualTo(before.Seats.Single(p => p.Id == winnerId).Support));
        }

        private static GameState AtLastIndustryTurn(int round, params int[] military)
        {
            var state = new GameState(InitialStateTests.Rules, InitialStateTests.Seats, 19)
            {
                Round = round,
                Order = new[] { 0, 1, 2, 3 },
                Actor = 3,
                Phase = MatchPhase.Industry
            };
            for (int i = 0; i < military.Length; i++) state.Players[i].Military = military[i];
            return state;
        }

        private static void CompleteLastIndustryTurn(GameState state)
        {
            state.PassIndustry();
            state.Confirm();
        }

        private static RuleSet WithStarting(int military, int workers = 1)
        {
            var rules = InitialStateTests.Rules;
            var start = new StartingValues(500, 1, 50, 1, 50, military, 0, 0, 0, 0, workers);
            return RuleSet.Create(rules.Id, rules.Version, rules.CountryCount, rules.Rounds, start, rules.Bounds,
                rules.Exchange, rules.Politics, rules.Military, rules.FinalResearchVictoryPointsPerSpace,
                rules.ResearchRewards, rules.RankAwards, rules.Actions, rules.Technologies, rules.Agendas, rules.Industries);
        }

        private static void SelectOrder(GameSession session, string first = null)
        {
            int number = first == null ? 1 : 2;
            for (int i = 0; i < 4; i++)
            {
                var actor = Actor(session);
                Accept(actor, Move.SelectOrder, Self(actor).Id == first ? 1 : number++);
                Accept(actor, Move.Confirm);
            }
        }

        private static void PlayToIndustry(GameSession session, bool research = false)
        {
            bool researched = false;
            while (session.Public.Phase == MatchPhase.Development)
            {
                var actor = Actor(session);
                var action = research && !researched ? "R01" : "A04";
                Accept(actor, Move.Place, target: action);
                researched = true;
                while (actor.Active.ChoiceId != Guid.Empty)
                {
                    var active = actor.Active;
                    Assert.That(actor.Submit(Make(actor, Move.ChooseTechnology, target: active.TechnologyChoices[0],
                        choice: active.ChoiceId)), Is.Null);
                }
                Accept(actor, Move.Confirm);
            }
            for (int i = 0; i < 4; i++)
            {
                var actor = Actor(session);
                Accept(actor, Move.VoteNo, 0);
                Accept(actor, Move.Confirm);
            }
            Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.Industry));
        }

        private static Command FinishIndustry(GameSession session, string buyOilFor = null)
        {
            Command last = default;
            foreach (string country in session.Public.Order)
            {
                Assert.That(session.Public.Actor, Is.EqualTo(country));
                var actor = Actor(session);
                if (country == buyOilFor) Accept(actor, Move.BuyOil, 1);
                Accept(actor, Move.PassIndustry);
                last = Make(actor, Move.Confirm);
                Assert.That(actor.Submit(last), Is.Null);
            }
            return last;
        }

        private static void Accept(GameSession.ActorPort actor, Move move, int amount = 0, string target = null)
            => Assert.That(Send(actor, move, amount, target), Is.Null, move.ToString());
    }
}
