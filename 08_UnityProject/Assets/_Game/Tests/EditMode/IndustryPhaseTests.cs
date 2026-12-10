using System;
using System.Linq;
using NUnit.Framework;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;
using static StrategyBoardGame.Tests.EditMode.TransactionTests;

namespace StrategyBoardGame.Tests.EditMode
{
    public sealed class IndustryPhaseTests
    {
        [TestCase(1, 35, 1, 1, 10, 0, 3)]
        [TestCase(2, 65, 1, 1, 20, 0, 5)]
        [TestCase(3, 110, 2, 1, 32, 1, 10)]
        [TestCase(4, 190, 3, 2, 60, 0, 24)]
        [TestCase(5, 350, 4, 2, 0, 0, 40)]
        public void EachStagePaysItsFullCostAndRewardsProductionAndPointsEvenDuringRiot(
            int stage, int gold, int oil, int influence, int goldProduction, int oilProduction, int points)
        {
            var state = new GameState(InitialStateTests.Rules, InitialStateTests.Seats, 0)
            {
                Phase = MatchPhase.Industry,
                Actor = 0,
                Order = new[] { 0, 1, 2, 3 }
            };
            var player = state.Players[0];
            player.Industry = stage - 1;
            player.Support = 0;
            player.Gold = gold;
            player.Oil = oil;
            player.Influence = influence;
            player.AvailableBase = 2;
            int startingGoldProduction = player.GoldProduction;
            int startingOilProduction = player.OilProduction;

            var advance = state.QuoteIndustryAdvance();
            Assert.That(advance.NextStage, Is.EqualTo(stage));
            Assert.That(advance.AdvanceFailure, Is.Null);
            state.AdvanceIndustry();
            Assert.That((player.Gold, player.Oil, player.Influence, player.Workers), Is.EqualTo((0, 0, 0, 2)));
            Assert.That((player.GoldProduction, player.OilProduction),
                Is.EqualTo((startingGoldProduction + goldProduction, startingOilProduction + oilProduction)));
            Assert.That(player.Industry, Is.EqualTo(stage));
            Assert.That(player.Points[$"Industry {stage}"], Is.EqualTo(points));
            Assert.That(player.IndustryAdvancedThisRound, Is.True);
            Assert.That(state.Fund, Is.Zero);

            Assert.That(Assert.Throws<InvalidOperationException>(state.AdvanceIndustry).Message,
                Is.EqualTo("IndustryAlreadyAdvanced"));
            Assert.That(player.Points.Values.Sum(), Is.EqualTo(points));
            if (stage == 5)
            {
                player.IndustryAdvancedThisRound = false;
                player.Gold = 50;
                Assert.That(state.QuoteIndustryAdvance().NextStage, Is.Null);
                Assert.That(Assert.Throws<InvalidOperationException>(state.AdvanceIndustry).Message,
                    Is.EqualTo("IndustryMaximum"));
                state.PassIndustry();
                state.Buy(true, 1);
                Assert.That((player.Oil, state.Fund), Is.EqualTo((1, 9)));
                state.Confirm();
                Assert.That(state.Actor, Is.EqualTo(1));
            }
        }

        [TestCase(false, false, 35, 110)]
        [TestCase(true, false, 5, 80)]
        [TestCase(false, true, 0, 60)]
        [TestCase(true, true, 0, 30)]
        public void TechnologyAndPassedAgendaDiscountOnlyGold(bool technology, bool yes, int firstGold, int thirdGold)
        {
            var state = new GameState(InitialStateTests.Rules, InitialStateTests.Seats, 0)
            {
                Phase = MatchPhase.AgendaBoundary,
                Order = new[] { 2, 1, 3, 0 },
                Deck = new[] { "AG-06" }
            };
            if (technology) state.Tiles["T2-01"] = state.Players[2].Id;
            state.StartAgenda();
            state.SelectVote(yes ? VoteSide.Yes : VoteSide.No, 1);
            state.Confirm();
            for (int i = 0; i < 3; i++)
            {
                state.SelectVote(VoteSide.No, 0);
                state.Confirm();
            }

            Assert.That((state.Phase, state.Actor), Is.EqualTo((MatchPhase.Industry, 2)));
            var first = state.QuoteIndustryAdvance();
            Assert.That((first.FinalCost.Gold, first.FinalCost.Oil, first.FinalCost.Influence),
                Is.EqualTo((firstGold, 1, 1)));
            state.Players[2].Industry = 2;
            var third = state.QuoteIndustryAdvance();
            Assert.That((third.FinalCost.Gold, third.FinalCost.Oil, third.FinalCost.Influence),
                Is.EqualTo((thirdGold, 2, 1)));
        }

        [Test]
        public void FailedAdvancePreservesPurchasesAndResetRestoresTheEntirePrivateTurn()
        {
            var session = EnterIndustry();
            var port = Actor(session);
            var observer = Enumerable.Range(0, 4).Select(session.BindSeat).First(seat => seat != port);
            var before = session.Public;
            var original = Self(port);
            int publicSignals = 0;
            observer.PublicChanged += () => publicSignals++;

            Assert.That(Send(port, Move.Confirm), Is.EqualTo("IndustryDecisionRequired"));
            Assert.That(Send(port, Move.ActivateSpecial, target: "S01"), Is.EqualTo("Special action unavailable"));
            Assert.That(Send(port, Move.BuyOil, 1), Is.Null);
            var token = port.Active.Token;
            Assert.That(port.Active.Industry.AdvanceFailure, Is.EqualTo("InsufficientResources"));
            Assert.That(Send(port, Move.AdvanceIndustry), Is.EqualTo("InsufficientResources"));
            Assert.That(port.Active.Token, Is.EqualTo(token));
            Assert.That((Self(port).Industry, Self(port).Oil, Self(port).Gold, port.Active.Preview.Fund),
                Is.EqualTo((0, original.Oil + 1, original.Gold - 30, before.Fund + 9)));

            Assert.That(Send(port, Move.BuyInfluence, 1), Is.Null);
            var advance = Make(port, Move.AdvanceIndustry);
            Assert.That(port.Check(advance), Is.Null);
            Assert.That(Self(port).Industry, Is.Zero);
            Assert.That(port.Submit(advance), Is.Null);
            Assert.That(port.Submit(advance), Is.Not.Null);
            Assert.That(Send(port, Move.AdvanceIndustry), Is.EqualTo("IndustryAlreadyAdvanced"));
            Assert.That(Send(port, Move.BuyOil, 1), Is.Null);
            Assert.That(Self(port).VictoryPoints, Is.EqualTo(original.VictoryPoints + 3));
            Assert.That(observer.Active, Is.Null);
            Assert.That(observer.Public, Is.SameAs(before));
            Assert.That(publicSignals, Is.Zero);

            Assert.That(Send(port, Move.Reset), Is.Null);
            var restored = Self(port);
            Assert.That((restored.Gold, restored.Oil, restored.Influence, restored.Industry, port.Active.Preview.Fund),
                Is.EqualTo((original.Gold, original.Oil, original.Influence, original.Industry, before.Fund)));
            Assert.That((restored.GoldProduction, restored.OilProduction), Is.EqualTo((original.GoldProduction, original.OilProduction)));
            Assert.That(restored.VictoryPointsBySource, Is.EqualTo(original.VictoryPointsBySource));
            Assert.That(restored.IndustryAdvancedThisRound, Is.False);
            Assert.That(observer.Public, Is.SameAs(before));
            Assert.That(Send(port, Move.PassIndustry), Is.Null);
            Assert.That(Send(port, Move.AdvanceIndustry), Is.EqualTo("IndustryPassed"));
            Assert.That(Send(port, Move.BuyInfluence, 1), Is.Null);
            Assert.That(port.Active.Industry.Passed, Is.True);
            Assert.That(Send(port, Move.Reset), Is.Null);
            Assert.That(port.Active.Industry.Passed, Is.False);
            Assert.That(Send(port, Move.Confirm), Is.EqualTo("IndustryDecisionRequired"));
            Assert.That(publicSignals, Is.Zero);

            Assert.That(Send(port, Move.BuyInfluence, 1), Is.Null);
            Assert.That(Send(port, Move.AdvanceIndustry), Is.Null);
            var confirm = Make(port, Move.Confirm);
            Assert.That(port.Submit(confirm), Is.Null);
            Assert.That(port.Submit(confirm), Is.Not.Null);
            var published = observer.Public.Seats.Single(player => player.Id == original.Id);
            Assert.That(published.IndustryAdvancedThisRound, Is.True);
            Assert.That(published.VictoryPoints, Is.EqualTo(original.VictoryPoints + 3));
            Assert.That(observer.Public.Fund, Is.EqualTo(before.Fund + 15));
            Assert.That(publicSignals, Is.EqualTo(1));
        }

        [Test]
        public void FourCountriesFollowRoundOrderAndFinishAutomaticSettlement()
        {
            var session = EnterIndustry();
            var before = session.Public;
            var order = before.Order.ToArray();
            foreach (string country in order)
            {
                Assert.That(session.Public.Actor, Is.EqualTo(country));
                var port = Actor(session);
                if (country == order[0])
                {
                    Assert.That(Send(port, Move.PassIndustry), Is.Null);
                    Assert.That(Send(port, Move.BuyOil, 1), Is.Null);
                }
                else
                {
                    Assert.That(Send(port, Move.AdvanceIndustry), Is.Null);
                }
                Assert.That(Send(port, Move.Confirm), Is.Null);
            }

            Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.OrderSelection));
            Assert.That(session.Public.Actor, Is.EqualTo(session.Public.Priority[0]));
            Assert.That(Enumerable.Range(0, 4).Select(session.BindSeat).Count(port => port.Active != null), Is.EqualTo(1));
            Assert.That(session.Public.Round, Is.EqualTo(2));
            Assert.That(session.Public.Fund, Is.EqualTo(before.Fund + 9));
            Assert.That(session.Public.Seats.Sum(player => player.VictoryPoints),
                Is.EqualTo(before.Seats.Sum(player => player.VictoryPoints) + 9 + 8));
            foreach (var player in session.Public.Seats)
            {
                var original = before.Seats.Single(seat => seat.Id == player.Id);
                Assert.That(player.Support, Is.EqualTo(original.Support - 10));
                Assert.That(player.IndustryAdvancedThisRound, Is.False);
                Assert.That(player.Military, Is.EqualTo(original.Military));
                Assert.That(player.Industry, Is.EqualTo(player.Id == order[0] ? 0 : 1));
            }
        }

        private static GameSession EnterIndustry()
        {
            var session = Ready(Edited(gold: 120, workers: 1));
            while (session.Public.Phase == MatchPhase.Development)
            {
                var port = Actor(session);
                Assert.That(Send(port, Move.Place, target: "A04"), Is.Null);
                Assert.That(Send(port, Move.Confirm), Is.Null);
            }

            for (int i = 0; i < 4; i++)
            {
                var port = Actor(session);
                int votes = session.Public.Actor == session.Public.Order[0] ? Self(port).Influence : 0;
                Assert.That(Send(port, Move.VoteNo, votes), Is.Null);
                Assert.That(Send(port, Move.Confirm), Is.Null);
            }
            Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.Industry));
            return session;
        }
    }
}
