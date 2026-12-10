using System;
using System.Linq;
using NUnit.Framework;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;
using static StrategyBoardGame.Tests.EditMode.TransactionTests;

namespace StrategyBoardGame.Tests.EditMode
{
    public sealed class AgendaPhaseTests
    {
        private static RuleSet Rules => InitialStateTests.Rules;

        private static GameSession Start(string card, RuleSet rules)
        {
            ulong seed = 0;
            while (new GameState(rules, InitialStateTests.Seats, seed).Deck[0] != card) seed++;
            var session = new GameSession(rules, InitialStateTests.Seats, seed);
            for (int order = 1; order <= 4; order++)
            {
                Assert.That(Send(Actor(session), Move.SelectOrder, order), Is.Null);
                Assert.That(Send(Actor(session), Move.Confirm), Is.Null);
            }
            return session;
        }

        private static void Place(GameSession session, string slot, string tile = null)
        {
            var port = Actor(session);
            Assert.That(Send(port, Move.Place, target: slot), Is.Null);
            if (tile != null) Pick(port, tile);
            Assert.That(Send(port, Move.Confirm), Is.Null);
        }

        private static void Pick(GameSession.ActorPort port, string tile)
            => Assert.That(port.Submit(Make(port, Move.ChooseTechnology, target: tile, choice: port.Active.ChoiceId)), Is.Null);

        private static PlayerView Player(GameSession session, string id) => session.Public.Seats.Single(p => p.Id == id);

        private static void Vote(GameSession session, VoteSide side, int amount)
        {
            var port = Actor(session);
            Assert.That(Send(port, side == VoteSide.Yes ? Move.VoteYes : Move.VoteNo, amount), Is.Null);
            Assert.That(Send(port, Move.Confirm), Is.Null);
        }

        [Test]
        public void ChairGrantsOnceAndVotingUsesClockwiseSeatsWithPrivateReplaceableReservations()
        {
            var session = Start("AG-01", Edited(workers: 1));
            for (int i = 0; i < 4; i++) Place(session, "A04");
            var state = session.Public;
            string chair = state.Order.Last();
            Assert.That(state.Chair, Is.EqualTo(chair));
            Assert.That(state.Seats.Select(p => p.VictoryPoints).Sum(), Is.EqualTo(5));
            Assert.That(state.Seats.Select(p => p.Influence), Is.All.EqualTo(2));
            int chairSeat = Array.IndexOf(InitialStateTests.Seats, chair);
            var expected = Enumerable.Range(1, 4).Select(step => InitialStateTests.Seats[(chairSeat + step) % 4]);
            Assert.That(state.VoteOrder, Is.EqualTo(expected));
            Assert.That(state.Actor, Is.EqualTo(state.VoteOrder[0]));
            Assert.That(state.UnusedAgendaIds, Is.EqualTo(Rules.Agendas.Select(a => a.Id).Where(id => id != state.AgendaId)));
            var port = Actor(session);
            var observer = Enumerable.Range(0, 4).Select(session.BindSeat).First(other => other != port);
            Assert.That(Send(port, Move.Confirm), Is.EqualTo("VoteRequired"));
            Assert.That(Send(port, Move.VoteYes, -1), Is.EqualTo("InvalidVoteAmount"));
            Assert.That(Send(port, Move.VoteYes, 3), Is.EqualTo("InvalidVoteAmount"));
            Assert.That(Send(port, Move.BuyInfluence, 1), Is.Null);
            Assert.That(Send(port, Move.VoteYes, 3), Is.Null);
            Assert.That(Send(port, Move.VoteNo, 1), Is.Null);
            Assert.That(Self(port).Influence, Is.EqualTo(3));
            Assert.That(port.Active.PendingVote, Is.EqualTo(VoteSide.No));
            Assert.That(observer.Active, Is.Null);
            Assert.That(observer.Public, Is.SameAs(state));
            Assert.That(port.Active.Preview.Votes, Is.Empty);
            Assert.That(Send(port, Move.Reset), Is.Null);
            Assert.That(port.Active.PendingVote, Is.Null);
            Assert.That(Self(port).Influence, Is.EqualTo(2));
            Assert.That(Self(port).Gold, Is.EqualTo(state.Seats.Single(p => p.Id == state.Actor).Gold));
            Assert.That(port.Active.Preview.Fund, Is.EqualTo(state.Fund));
            Assert.That(Send(port, Move.BuyInfluence, 1), Is.Null);
            Assert.That(Send(port, Move.VoteYes, 3), Is.Null);
            var confirm = Make(port, Move.Confirm);
            Assert.That(port.Submit(confirm), Is.Null);
            Assert.That(port.Submit(confirm), Is.Not.Null);
            Assert.That(Player(session, state.Actor).Influence, Is.Zero);
            Assert.That(session.Public.Fund, Is.EqualTo(state.Fund + 15));
            Assert.That(session.Public.Votes.Single().Amount, Is.EqualTo(3));
            Assert.That(session.Public.YesVotes, Is.EqualTo(3));
            Assert.That(session.Public.Actor, Is.EqualTo(state.VoteOrder[1]));
            Assert.That(session.Public.Seats.Sum(p => p.VictoryPoints), Is.EqualTo(5));
        }

        [TestCase(0)]
        [TestCase(2)]
        public void TiesConsumeConfirmedVotesAndCard(int votes)
        {
            var session = Start("AG-06", Edited(workers: 1));
            for (int i = 0; i < 4; i++) Place(session, "A04");
            var original = session.Public;
            Vote(session, VoteSide.Yes, votes);
            Vote(session, VoteSide.No, votes);
            Vote(session, VoteSide.Yes, 0);
            Vote(session, VoteSide.No, 0);
            Assert.That(session.Public.AgendaOutcome, Is.EqualTo(AgendaOutcome.Void));
            Assert.That(session.Public.UnusedAgendaIds, Does.Not.Contain("AG-06"));
            Assert.That(session.Public.IndustryGoldDiscount, Is.Zero);
            Assert.That(session.Public.Votes.Count, Is.EqualTo(4));
            Assert.That(Player(session, original.VoteOrder[0]).Influence, Is.EqualTo(2 - votes));
            Assert.That(Player(session, original.VoteOrder[1]).Influence, Is.EqualTo(2 - votes));
            AssertIndustry(session);
        }

        [TestCase("AG-01", true, 40, 50, 52, 10, 0, 0, 0, 0)]
        [TestCase("AG-01", false, 0, 50, 22, 10, 0, 0, 0, 0)]
        [TestCase("AG-02", true, 10, 50, 52, 15, 0, 0, 0, 0)]
        [TestCase("AG-02", false, 10, 50, 52, 10, 0, 0, 0, 0)]
        [TestCase("AG-03", true, 10, 50, 52, 10, 0, 0, 0, 40)]
        [TestCase("AG-03", false, 0, 35, 37, 10, 0, 0, 0, -15)]
        [TestCase("AG-04", true, 10, 50, 52, 10, 0, 0, 1, 0)]
        [TestCase("AG-04", false, 20, 50, 52, 10, 0, 0, 0, 10)]
        [TestCase("AG-05", true, 0, 20, 22, 10, 0, 0, 0, -30)]
        [TestCase("AG-05", false, 10, 50, 52, 10, 0, 0, 0, 0)]
        [TestCase("AG-06", true, 10, 50, 52, 10, 0, 50, 0, 0)]
        [TestCase("AG-06", false, 10, 50, 52, 10, 0, 0, 0, 0)]
        public void ApprovedCardsResolve(string card, bool yes, int yesGold, int noGold, int riotGold,
            int military, int oil, int discount, int research, int chairGoldChange)
        {
            var state = new GameState(Rules, InitialStateTests.Seats, 0)
            {
                Phase = MatchPhase.AgendaBoundary,
                Order = new[] { 3, 2, 1, 0 },
                Deck = new[] { card }
            };
            state.Players[0].Support = 100;
            state.Players[1].Support = 50;
            state.Players[2].Support = 10;
            state.Players[3].Support = 5;
            state.Players[0].Gold = 100;
            state.Players[1].Gold = 10;
            state.Players[2].Gold = 52;
            state.Players[3].Gold = 50;
            state.Players[1].Oil = 0;
            state.Tiles["T2-04"] = "B";
            state.Tiles["T2-02"] = "C";
            state.StartAgenda();
            state.StartAgenda();
            Assert.That(state.DeckPosition, Is.EqualTo(1));
            Assert.That(state.Players[0].Points["Chair"], Is.EqualTo(5));
            Assert.That(state.Players[2].Influence, Is.EqualTo(1));
            state.SelectVote(VoteSide.Yes, 0); state.Confirm();
            state.SelectVote(VoteSide.Yes, yes ? 1 : 0); state.Confirm();
            state.SelectVote(VoteSide.No, 0); state.Confirm();
            state.SelectVote(VoteSide.No, yes ? 0 : 1); state.Confirm();
            while (state.Phase == MatchPhase.AgendaResearch)
            {
                state.BeginMandatoryResearch();
                state.Confirm();
            }

            Assert.That(state.Outcome, Is.EqualTo(yes ? AgendaOutcome.Yes : AgendaOutcome.No));
            Assert.That(state.Players[1].Gold, Is.EqualTo(yesGold), "Zero-vote Yes country");
            Assert.That(state.Players[3].Gold, Is.EqualTo(noGold), "Zero-vote No country");
            Assert.That(state.Players[2].Gold, Is.EqualTo(riotGold), "Rioting Yes country");
            Assert.That(state.Players[0].Gold, Is.EqualTo(100 + chairGoldChange), "Chair");
            Assert.That(state.Players[1].Military, Is.EqualTo(military));
            Assert.That(state.Players[1].Oil, Is.EqualTo(oil));
            Assert.That(state.Players[2].Oil, Is.EqualTo(card == "AG-02" && !yes ? 0 : 1));
            Assert.That(state.Players[3].Support, Is.EqualTo(card == "AG-05" && !yes ? 0 : 5));
            Assert.That(state.Players[0].Support, Is.EqualTo(card == "AG-05" && !yes ? 85 : 100));
            Assert.That(state.IndustryGoldDiscount, Is.EqualTo(discount));
            Assert.That(state.Players.Select(p => p.Research), Is.All.EqualTo(research));
            Assert.That((state.Phase, state.Actor), Is.EqualTo((MatchPhase.Industry, 3)));
        }

        [Test]
        public void MandatoryResearchUsesPerCountryBaselineAndRepeatsTheFullChainOnReset()
        {
            var actions = Rules.Actions.Select(action => action.Id is "R01" or "R02"
                ? new ActionRule(action.Id, action.Workers, action.PlacementCost, action.Occupancy,
                    new[] { new Effect(EffectKind.ResearchAdvance, 7, EffectTarget.ActingCountry, EffectTiming.Immediate) },
                    action.Special)
                : action);
            var session = Start("AG-04", Edited(workers: 2, actions: actions));
            var order = session.Public.Order;
            Place(session, "R01", "T1-01");
            Place(session, "R02", "T1-03");
            while (session.Public.Phase == MatchPhase.Development) Place(session, "A04");
            for (int i = 0; i < 4; i++) Vote(session, VoteSide.Yes, i == 0 ? 1 : 0);

            var first = Actor(session);
            Assert.That(session.Public.Actor, Is.EqualTo(order[0]));
            Assert.That(Player(session, order[0]).Research, Is.EqualTo(7));
            Assert.That(Self(first).Research, Is.EqualTo(8));
            Assert.That(Send(first, Move.Confirm), Is.EqualTo("TechnologyRequired"));
            int firstInfluence = Self(first).Influence;
            Pick(first, "T2-02");
            Assert.That(Self(first).Influence, Is.EqualTo(firstInfluence));
            Assert.That(Send(first, Move.Confirm), Is.Null);
            Assert.That(session.Public.Tiles["T2-02"], Is.EqualTo(order[0]));

            var second = Actor(session);
            Assert.That(session.Public.Actor, Is.EqualTo(order[1]));
            Assert.That(Self(second).Research, Is.EqualTo(8));
            var saved = session.Public;
            var oldChoice = Make(second, Move.ChooseTechnology, target: "T2-03", choice: second.Active.ChoiceId);
            var baseline = Player(session, order[1]);
            Assert.That(second.Submit(oldChoice), Is.Null);
            Assert.That(Self(second).Research, Is.EqualTo(10));
            Assert.That(Self(second).Gold, Is.EqualTo(baseline.Gold + 20));
            Assert.That(Self(second).ClaimedResearchPositions, Does.Contain(10));
            Assert.That(session.Public.Tiles["T2-03"], Is.Null);
            Assert.That(session.Public, Is.SameAs(saved));
            Assert.That(second.Active.CanUseExchange, Is.False);
            Assert.That(Send(second, Move.BuyOil, 1), Is.EqualTo("WrongPhase"));
            Assert.That(Send(second, Move.ActivateSpecial, target: "S01"), Is.Not.Null);
            Assert.That(Send(second, Move.Reset), Is.Null);
            Assert.That(Self(second).Research, Is.EqualTo(8));
            Assert.That(Self(second).Gold, Is.EqualTo(baseline.Gold));
            Assert.That(Self(second).Oil, Is.EqualTo(baseline.Oil));
            Assert.That(Self(second).VictoryPoints, Is.EqualTo(baseline.VictoryPoints));
            Assert.That(Self(second).ClaimedResearchPositions, Is.EqualTo(baseline.ClaimedResearchPositions.Append(8)));
            Assert.That(second.Active.Preview.Tiles["T2-03"], Is.Null);
            Assert.That(second.Active.Preview.Tiles["T2-02"], Is.EqualTo(order[0]));
            Assert.That(session.Public.Votes.Count, Is.EqualTo(4));
            Assert.That(second.Submit(oldChoice), Is.Not.Null);
            Pick(second, "T2-03");
            Assert.That(Send(second, Move.Confirm), Is.Null);
            Assert.That(Player(session, order[1]).Gold, Is.EqualTo(baseline.Gold + 20));
            Assert.That(session.Public.Seats.Where(p => p.Id != order[0] && p.Id != order[1]).Select(p => p.Research),
                Is.All.EqualTo(1));
            AssertIndustry(session);
        }

        private static void AssertIndustry(GameSession session)
        {
            Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.Industry));
            Assert.That(session.Public.Actor, Is.EqualTo(session.Public.Order[0]));
            var activeViews = Enumerable.Range(0, 4).Select(session.BindSeat).Select(port => port.Active)
                .Where(view => view != null).ToArray();
            Assert.That(activeViews, Has.Length.EqualTo(1));
            Assert.That(activeViews[0].Preview.Actor, Is.EqualTo(session.Public.Order[0]));
            Assert.That(Send(Actor(session), Move.Confirm), Is.EqualTo("IndustryDecisionRequired"));
        }
    }
}
