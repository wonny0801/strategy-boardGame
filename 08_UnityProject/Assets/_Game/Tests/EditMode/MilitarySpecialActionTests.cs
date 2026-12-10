using System;
using System.Linq;
using NUnit.Framework;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;
using static StrategyBoardGame.Tests.EditMode.TransactionTests;

namespace StrategyBoardGame.Tests.EditMode
{
    public sealed class MilitarySpecialActionTests
    {
        private static GameState Development()
        {
            return new GameState(InitialStateTests.Rules, InitialStateTests.Seats, 19)
            {
                Phase = MatchPhase.Development, Actor = 0, Order = new[] { 0, 1, 2, 3 }
            };
        }

        [TestCase(0, false, 0)]
        [TestCase(25, false, 0)]
        [TestCase(26, false, 1)]
        [TestCase(75, true, 0)]
        [TestCase(76, true, 1)]
        [TestCase(80, false, 3)]
        [TestCase(226, true, 7)]
        public void MaintenanceUsesIntervalsAndOwnedTechnology(int military, bool discount, int oil)
        {
            var state = Development();
            state.Players[0].Military = military;
            state.Players[0].Oil = 10;
            if (discount) state.Tiles["T3-03"] = "A";
            var payment = state.QuoteMilitaryMaintenance(0, 0);
            Assert.That((payment.RequiredOil, payment.OilSpent, payment.GoldSpent, payment.MilitaryAfter),
                Is.EqualTo((oil, oil, 0, military)));
        }

        [TestCase(0, 50)]
        [TestCase(1, 75)]
        [TestCase(2, 90)]
        public void SettlementConsumesOilThenChosenGoldAndReducesMilitaryOnlyOnShortfall(int covered, int militaryAfter)
        {
            var state = Development();
            var player = state.Players[0];
            player.Military = 90;
            player.Oil = 1;
            player.Gold = 60;
            Assert.Throws<InvalidOperationException>(() => state.SettleMilitaryMaintenance(0, 3));
            Assert.That((player.Military, player.Oil, player.Gold, state.Fund), Is.EqualTo((90, 1, 60, 0)));
            state.SettleMilitaryMaintenance(0, covered);
            Assert.That((player.Military, player.Oil, player.Gold, state.Fund),
                Is.EqualTo((militaryAfter, 0, 60 - 30 * covered, 9 * covered)));
        }

        [Test]
        public void ReservationsAllowWorkerlessTurnsUntilTheLastWorkerIsSpent()
        {
            var state = Development();
            var a = state.Players[0];
            a.AvailableBase = 1;
            state.Players[1].AvailableBase = 1;
            state.Players[2].AvailableBase = 2;
            state.Place("S01");
            Assert.That(a.Workers, Is.Zero);
            Assert.Throws<InvalidOperationException>(() => state.ActivateSpecial("S01"));
            state.Confirm();
            state.Place("S02");
            state.Confirm();
            Assert.That(state.Actor, Is.EqualTo(2));

            state.Place("A04");
            state.Confirm();
            Assert.That(state.Actor, Is.EqualTo(0));
            state.Confirm();
            Assert.That(state.Actor, Is.EqualTo(1));
            state.Confirm();
            Assert.That(state.Actor, Is.EqualTo(2));

            state.Place("A04");
            Assert.That(state.Phase, Is.EqualTo(MatchPhase.Development));
            state.Confirm();
            Assert.That((state.Phase, state.Actor), Is.EqualTo((MatchPhase.AgendaBoundary, -1)));
        }

        [Test]
        public void WorkerlessAcquirerKeepsTurnAndChangesTheFundRecipient()
        {
            var state = Development();
            var a = state.Players[0];
            a.Gold = 180;
            a.Oil = 3;
            state.Fund = 29;
            state.Players[1].Military = 20;
            state.Players[1].AvailableBase = 1;
            state.Slots["S01"] = "A";
            Assert.That(state.ExchangeFundRecipient(), Is.EqualTo("B"));
            state.ActivateSpecial("S01");
            Assert.That((state.Actor, state.ExchangeOwner, state.ExchangeFundRecipient(), state.Slots["S01"]),
                Is.EqualTo((0, "A", "A", (string)null)));
            Assert.That((a.Gold, a.Oil, a.Points["S01"], state.Fund), Is.EqualTo((30, 0, 15, 29)));
            Assert.Throws<InvalidOperationException>(() => state.ActivateSpecial("S01"));
            state.Buy(true, 1);
            Assert.That((a.Oil, state.Fund), Is.EqualTo((1, 38)));
            state.Confirm();
            Assert.That(state.Actor, Is.EqualTo(1));
            Assert.That(state.Fund, Is.EqualTo(38));
        }

        [Test]
        public void TakeoverRemainsPrivateUntilConfirmAndResetRestoresReservationAndPayment()
        {
            var session = Ready(Edited(gold: 200));
            var actor = Actor(session);
            string owner = Self(actor).Id;
            Assert.That(Send(actor, Move.Place, target: "S01"), Is.Null);
            Assert.That(Send(actor, Move.Confirm), Is.Null);
            ContinueTo(session, actor);
            var before = actor.Active.Preview;
            Assert.That(Send(actor, Move.BuyOil, 1), Is.Null);
            var execute = Make(actor, Move.ActivateSpecial, target: "S01");
            Assert.That(actor.Check(execute), Is.Null);
            Assert.That(actor.Active.Preview.ExchangeOwner, Is.Null);
            Assert.That(actor.Submit(execute), Is.Null);
            Assert.That(actor.Active.Preview.ExchangeOwner, Is.EqualTo(owner));
            Assert.That(session.Public.ExchangeOwner, Is.Null);
            Assert.That(session.Public.Slots["S01"], Is.EqualTo(owner));
            Assert.That(Self(actor).VictoryPointsBySource["S01"], Is.EqualTo(15));
            Assert.That(actor.Active.Preview.Fund, Is.EqualTo(before.Fund + 9));
            Assert.That(Send(actor, Move.ActivateSpecial, target: "S01"), Is.Not.Null);
            Assert.That(Send(actor, Move.Reset), Is.Null);
            Assert.That(actor.Active.Preview.Slots["S01"], Is.EqualTo(owner));
            Assert.That(actor.Active.Preview.ExchangeOwner, Is.Null);
            Assert.That(Self(actor).VictoryPointsBySource.ContainsKey("S01"), Is.False);
            Assert.That(Self(actor).Gold, Is.EqualTo(before.Seats.Single(seat => seat.Id == owner).Gold));

            Assert.That(Send(actor, Move.Place, target: "A03"), Is.Null);
            Assert.That(Send(actor, Move.ActivateSpecial, target: "S01"), Is.Null);
            Assert.That(Send(actor, Move.Confirm), Is.Null);
            Assert.That(session.Public.ExchangeOwner, Is.EqualTo(owner));
            Assert.That(session.Public.Seats.Single(seat => seat.Id == owner).VictoryPoints, Is.EqualTo(15));
            Assert.That(Send(Actor(session), Move.Place, target: "S01"), Is.Not.Null);
        }

        [TestCase(79, 70, 100)]
        [TestCase(80, 80, 100)]
        [TestCase(80, 79, 59)]
        public void InvalidDeclarationKeepsReservationAndCosts(int army, int rival, int gold)
        {
            var state = Development();
            var player = state.Players[0];
            player.Military = army;
            player.Oil = 1;
            player.Gold = gold;
            state.Players[1].Military = rival;
            state.Slots["S02"] = "A";
            Assert.Throws<InvalidOperationException>(() => state.ActivateSpecial("S02"));
            Assert.That((player.Military, player.Oil, player.Gold, state.Fund, state.Slots["S02"], state.MilitaryVictoryPending),
                Is.EqualTo((army, 1, gold, 0, "A", false)));
        }

        [Test]
        public void DeclarationResetAndConfirmAreAtomicAndTerminal()
        {
            var r = InitialStateTests.Rules;
            var starts = new StartingValues(500, 1, 50, 1, 50, 30, 0, 0, 0, 0, 12);
            var rules = RuleSet.Create(r.Id, r.Version, r.CountryCount, r.Rounds, starts, r.Bounds, r.Exchange, r.Politics,
                r.Military, r.FinalResearchVictoryPointsPerSpace, r.ResearchRewards, r.RankAwards, r.Actions, r.Technologies,
                r.Agendas, r.Industries);
            var session = Ready(rules);
            var actor = Actor(session);
            string winner = Self(actor).Id;
            Assert.That(Send(actor, Move.Place, target: "S02"), Is.Null);
            Assert.That(Send(actor, Move.ActivateSpecial, target: "S02"), Is.Not.Null);
            Assert.That(Send(actor, Move.Confirm), Is.Null);
            foreach (string id in new[] { "M03", "M01", "M02" })
            {
                ContinueTo(session, actor);
                Assert.That(Send(actor, Move.Place, target: id), Is.Null);
                Assert.That(Send(actor, Move.Confirm), Is.Null);
            }
            ContinueTo(session, actor);
            var baseline = Self(actor);
            var before = session.Public;
            Assert.That(Send(actor, Move.Place, target: "C03"), Is.Null);
            var placed = Self(actor);
            var declare = Make(actor, Move.ActivateSpecial, target: "S02");
            Assert.That(actor.Check(declare), Is.Null);
            Assert.That(Self(actor).Oil, Is.EqualTo(placed.Oil));
            Assert.That(actor.Submit(declare), Is.Null);
            Assert.That(actor.Active.MilitaryVictoryPending, Is.True);
            Assert.That((Self(actor).Oil, Self(actor).Gold, actor.Active.Preview.Fund),
                Is.EqualTo((0, placed.Gold - 30, before.Fund + 9)));
            Assert.That(session.Public, Is.SameAs(before));
            Assert.That(Send(actor, Move.BuyOil, 0), Is.EqualTo("VictoryPending"));
            Assert.That(Send(actor, Move.Place, target: "A04"), Is.EqualTo("VictoryPending"));
            Assert.That(Send(actor, Move.Reset), Is.Null);
            Assert.That(actor.Active.MilitaryVictoryPending, Is.False);
            Assert.That((Self(actor).Oil, Self(actor).Gold, Self(actor).Military, Self(actor).Research, actor.Active.Preview.Fund),
                Is.EqualTo((baseline.Oil, baseline.Gold, baseline.Military, baseline.Research, before.Fund)));

            Assert.That(Send(actor, Move.Place, target: "C03"), Is.Null);
            Assert.That(Send(actor, Move.ActivateSpecial, target: "S02"), Is.Null);
            var confirm = Make(actor, Move.Confirm);
            Assert.That(actor.Submit(confirm), Is.Null);
            var final = session.Public;
            Assert.That(final.Phase, Is.EqualTo(MatchPhase.Ended));
            Assert.That(final.Actor, Is.Null);
            Assert.That(final.Fund, Is.Zero);
            Assert.That(final.Result.Kind, Is.EqualTo(VictoryKind.Military));
            Assert.That(final.Result.Ranking, Is.EqualTo(before.Order.Reverse().Where(id => id != winner).Prepend(winner)));
            var leader = final.Seats.Single(seat => seat.Id == winner);
            Assert.That((leader.Research, leader.Gold, leader.VictoryPoints),
                Is.EqualTo((placed.Research, placed.Gold - 30, placed.VictoryPoints)));
            Assert.That(actor.Active, Is.Null);
            Assert.That(actor.Submit(confirm), Is.EqualTo("GameEnded"));
            Assert.That(actor.Submit(declare), Is.EqualTo("GameEnded"));
            Assert.That(session.Public, Is.SameAs(final));
        }

        [Test]
        public void DeclarationNeedsNoPlacementAndRanksRivalsByMilitaryThenLateOrder()
        {
            var state = Development();
            state.Order = new[] { 2, 0, 3, 1 };
            state.Players[0].Military = 80;
            state.Players[0].Oil = 3;
            state.Players[0].AvailableBase = 4;
            state.Players[1].Military = 20;
            state.Players[2].Military = 10;
            state.Players[3].Military = 20;
            state.Slots["S02"] = "A";
            Assert.That(state.Placed, Is.False);
            state.ActivateSpecial("S02");
            state.Confirm();
            Assert.That(state.Phase, Is.EqualTo(MatchPhase.Ended));
            Assert.That(state.Result.Ranking, Is.EqualTo(new[] { "A", "B", "D", "C" }));
            Assert.That(state.Players[0].Workers, Is.EqualTo(4));
            Assert.Throws<InvalidOperationException>(() => state.SettleMilitaryMaintenance(0, 0));
        }

        private static void ContinueTo(GameSession session, GameSession.ActorPort wanted)
        {
            for (int i = 0; i < 3; i++)
            {
                var other = Actor(session);
                Assert.That(other, Is.Not.SameAs(wanted));
                Assert.That(Send(other, Move.Place, target: "A04"), Is.Null);
                Assert.That(Send(other, Move.Confirm), Is.Null);
            }
            Assert.That(Actor(session), Is.SameAs(wanted));
        }
    }
}
