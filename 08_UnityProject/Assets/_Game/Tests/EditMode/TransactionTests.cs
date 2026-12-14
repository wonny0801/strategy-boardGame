using System;
using System.Linq;
using NUnit.Framework;
using StrategyBoardGame.Domain;
using StrategyBoardGame.Application;

namespace StrategyBoardGame.Tests.EditMode
{
    public class TransactionTests
    {
        internal static GameSession Ready(RuleSet rules = null)
        {
            var session = new GameSession(rules ?? InitialStateTests.Rules, InitialStateTests.Seats, 19);
            for (int i = 0; i < 4; i++)
            {
                var actor = Actor(session);
                Assert.That(Send(actor, Move.SelectOrder, 4 - i), Is.Null);
                Assert.That(Send(actor, Move.Confirm), Is.Null);
            }
            return session;
        }

        internal static GameSession.ActorPort Actor(GameSession session)
            => Enumerable.Range(0,4).Select(session.BindSeat).Single(port => port.Active != null);

        internal static Command Make(GameSession.ActorPort port, Move move, int n = 0, string target = null, Guid choice = default)
        {
            var view = port.Active;
            return new Command(view.MatchId, view.Preview.Actor, view.Turn, view.Token, Guid.NewGuid(), move, n, target, choice);
        }

        internal static string Send(GameSession.ActorPort port, Move move, int n = 0, string target = null)
            => port.Submit(Make(port, move, n, target));

        internal static PlayerView Self(GameSession.ActorPort p)
            => p.Active.Preview.Seats.Single(seat => seat.Id == p.Active.Preview.Actor);

        internal static RuleSet Edited(int support = 50, int gold = 50, int workers = 5,
            System.Collections.Generic.IEnumerable<ActionRule> actions = null)
        {
            var r = InitialStateTests.Rules;
            var start = new StartingValues(gold,1,50,1,support,10,0,0,0,0,workers);
            return RuleSet.Create(r.Id,r.Version,r.CountryCount,r.Rounds,start,r.Bounds,r.Exchange,r.Politics,r.Military,
                r.FinalResearchVictoryPointsPerSpace,r.ResearchRewards,r.RankAwards,actions ?? r.Actions,r.Technologies,r.Agendas,r.Industries);
        }

        [Test]
        public void FeedbackKeepsCostsAndRewardsInExecutionOrder()
        {
            var actions = InitialStateTests.Rules.Actions.Select(a => a.Id == "A02"
                ? new ActionRule(a.Id, a.Workers, new Cost(10, 0, 0), a.Occupancy, a.Effects, a.Special)
                : a);
            var session = Ready(Edited(actions: actions));
            var actor = Actor(session);
            var before = Self(actor);
            var spectator = Enumerable.Range(0, 4).Select(session.BindSeat).First(p => p != actor);
            var published = spectator.Public;
            Assert.That(Send(actor, Move.Place, target: "A02"), Is.Null);
            Assert.That(spectator.Public, Is.SameAs(published));
            Assert.That(Send(actor, Move.Confirm), Is.Null);
            var step = spectator.Public.Actions.First();
            Assert.That(step.Actor, Is.EqualTo(before.Id));
            Assert.That(step.Changes.Select(c => (c.Stat, c.Delta)), Is.EqualTo(new[]
            {
                (PlayerStat.Gold, -10), (PlayerStat.Workers, -1), (PlayerStat.Gold, 50)
            }));
            Assert.That(spectator.Public.Seats.Single(p => p.Id == before.Id).Gold, Is.EqualTo(before.Gold + 40));
        }

        [Test]
        public void RiotAllowsFreePlacementAndOverflowLeavesPreviewIntact()
        {
            var poor = Actor(Ready(Edited(support:10,gold:0)));
            Assert.That(Send(poor,Move.Place,target:"A04"), Is.Null);
            Assert.That((Self(poor).Gold,Self(poor).AvailableWorkers), Is.EqualTo((0,4)));
            var rich = Actor(Ready(Edited(gold:int.MaxValue - 50)));
            var token = rich.Active.Token;
            Assert.That(Send(rich,Move.Place,target:"A02"), Is.EqualTo("ArithmeticOverflow"));
            Assert.That(rich.Active.Token, Is.EqualTo(token));
            Assert.That(Self(rich).AvailableWorkers, Is.EqualTo(5));
            Assert.That(rich.Active.Preview.Slots["A02"], Is.Null);
        }

        [TestCase("A02",150,10,4)]
        [TestCase("M01",70,22,4)]
        [TestCase("M03",25,38,3)]
        [TestCase("A01",100,10,6)]
        [TestCase("A04",120,10,4)]
        public void PlacementUsesFullCostAndOneAction(string id,int gold,int military,int workers)
        {
            var p = Actor(Ready());
            Assert.That(Send(p,Move.Place,target:id), Is.Null);
            Assert.That((Self(p).Gold,Self(p).Military,Self(p).AvailableWorkers), Is.EqualTo((gold,military,workers)));
            Assert.That(Send(p,Move.Place,target:"A04"), Is.Not.Null);
            Assert.That(Send(p,Move.BuyInfluence,1), Is.EqualTo(gold >= 50 ? null : "InsufficientGold"));
        }

        [Test]
        public void FailedPurchaseOrActionPreservesPreviousPreviewAndResetRestoresTheTurn()
        {
            var p = Actor(Ready());
            Assert.That(Send(p,Move.Confirm), Is.Not.Null);
            Assert.That(Send(p,Move.BuyOil,1), Is.Null);
            var token = p.Active.Token;
            foreach (var bad in new[] { Make(p,Move.Place,target:"M03"), Make(p,Move.BuyOil,-1),
                Make(p,Move.BuyOil,int.MaxValue), Make(p,Move.ActivateSpecial,target:"S01"), Make(p,Move.ActivateSpecial,target:"S02") })
            {
                Assert.That(p.Check(bad), Is.EqualTo(p.Submit(bad)).And.Not.Null);
                Assert.That(p.Active.Token, Is.EqualTo(token));
            }
            Assert.That((Self(p).Gold,Self(p).Oil,p.Active.Preview.Fund), Is.EqualTo((70,3,59)));
            Assert.That(Send(p,Move.Place,target:"M01"), Is.Null);
            Assert.That(Send(p,Move.Reset), Is.Null);
            Assert.That((Self(p).Gold,Self(p).Oil,Self(p).AvailableWorkers,p.Active.Preview.Fund), Is.EqualTo((100,2,5,50)));
            Assert.That(p.Active.Preview.Slots["M01"], Is.Null);
        }

        [Test]
        public void AuthoritiesTokensOccupancyAndAcceptedIdsAreChecked()
        {
            var session = Ready();
            var p = Actor(session);
            var other = Enumerable.Range(0,4).Select(session.BindSeat).First(port => port != p);
            var free = Make(p,Move.BuyOil,0);
            Assert.That(other.Submit(free), Is.Not.Null);
            Assert.That(p.Submit(free), Is.Null);
            Assert.That(p.Active.Token, Is.EqualTo(free.Token));
            Assert.That(p.Submit(free), Is.Not.Null);
            var stale = Make(p,Move.Place,target:"M01");
            Assert.That(Send(p,Move.Reset), Is.Null);
            Assert.That(p.Submit(stale), Is.Not.Null);
            Assert.That(Send(p,Move.Place,target:"M01"), Is.Null);
            var confirm = Make(p,Move.Confirm);
            Assert.That(p.Submit(confirm), Is.Null);
            Assert.That(p.Submit(confirm), Is.Not.Null);
            Assert.That(Send(Actor(session),Move.Place,target:"M01"), Is.Not.Null);
        }

        [Test]
        public void RepeatedUnlimitedPlacementsStopAtAgendaOnlyAfterFinalPurchaseAndConfirm()
        {
            var s = Ready();
            for (int i = 0; i < 20; i++)
            {
                var p = Actor(s);
                Assert.That(Send(p,Move.Place,target:"A04"), Is.Null);
                if (i == 19) Assert.That(Send(p,Move.BuyInfluence,1), Is.Null);
                Assert.That(Send(p,Move.Confirm), Is.Null);
            }
            Assert.That(s.Public.Phase, Is.EqualTo(MatchPhase.AgendaVoting));
            Assert.That(s.Public.Fund, Is.EqualTo(65));
            Assert.That(s.Public.Actor, Is.EqualTo(s.Public.VoteOrder[0]));
            Assert.That(s.Public.Seats.Select(p => p.AvailableWorkers), Is.All.Zero);
            Assert.That(s.Public.Seats.Sum(p => p.VictoryPoints), Is.EqualTo(5));
            Assert.That(s.Public.AgendaId, Is.Not.Null);
        }
    }
}
