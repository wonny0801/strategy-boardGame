using System;
using System.Linq;
using NUnit.Framework;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;
using static StrategyBoardGame.Tests.EditMode.TransactionTests;

namespace StrategyBoardGame.Tests.EditMode
{
    public class ResearchBoundaryTests
    {
        private static RuleSet LongResearch()
        {
            var rules = InitialStateTests.Rules;
            var actions = rules.Actions.Select(a => a.Id == "R01"
                ? new ActionRule(a.Id,a.Workers,a.PlacementCost,a.Occupancy,
                    new[] { new Effect(EffectKind.ResearchAdvance,6,EffectTarget.ActingCountry,EffectTiming.Immediate) },a.Special)
                : a);
            return Edited(actions:actions);
        }

        private static void Pick(GameSession.ActorPort p,string tile)
        {
            Assert.That(p.Submit(Make(p,Move.ChooseTechnology,target:tile,choice:p.Active.ChoiceId)), Is.Null);
        }

        private static void Cycle(GameSession.ActorPort p, GameSession session)
        {
            Assert.That(Send(p,Move.Confirm),Is.Null);
            while (p.Active == null)
            {
                var next = Actor(session);
                Assert.That(Send(next,Move.Place,target:"A04"),Is.Null);
                Assert.That(Send(next,Move.Confirm),Is.Null);
            }
        }

        [Test]
        public void NestedResearchResetAndReselectionArePrivateAndAtomic()
        {
            var s = Ready(LongResearch());
            var p = Actor(s);
            var other = Enumerable.Range(0,4).Select(s.BindSeat).First(port => port != p);
            Assert.That(Send(p,Move.Place,target:"R01"), Is.Null);
            Pick(p,"T1-03");
            Assert.That(Self(p).Research,Is.EqualTo(6));
            Cycle(p,s);
            var baseline = Self(p);
            var published = other.Public;
            int signals = 0;
            other.PublicChanged += () => signals++;
            other.PrivateChanged += () => signals++;
            Assert.That(Send(p,Move.Place,target:"R03"),Is.Null);
            var oldChoice = p.Active.ChoiceId;
            Assert.That(Self(p).Research,Is.EqualTo(8));
            foreach (var blocked in new[] { Move.BuyOil,Move.Confirm,Move.Place })
                Assert.That(Send(p,blocked,1,"A04"),Is.Not.Null);
            Pick(p,"T2-03");
            Assert.That((Self(p).Research, Self(p).Gold, Self(p).Oil),
                Is.EqualTo((11, baseline.Gold + 20, baseline.Oil + 1)));
            Assert.That(Send(p,Move.Reset),Is.Null);
            Assert.That(Self(p).ClaimedResearchPositions,Is.EqualTo(baseline.ClaimedResearchPositions));
            Assert.That(p.Active.Preview.Tiles["T2-03"],Is.Null);
            Assert.That(Self(p).AvailableWorkers,Is.EqualTo(baseline.AvailableWorkers));
            Assert.That(Send(p,Move.Place,target:"R03"),Is.Null);
            Assert.That(p.Submit(Make(p,Move.ChooseTechnology,target:"T2-03",choice:oldChoice)),Is.Not.Null);
            Pick(p,"T2-03");
            Assert.That(other.Active,Is.Null);
            Assert.That(other.Public,Is.SameAs(published));
            Assert.That(signals,Is.Zero);
            Assert.That(Send(p,Move.Confirm),Is.Null);
            Assert.That(signals,Is.EqualTo(1));
            Assert.That(other.Public.Tiles["T2-03"],Is.EqualTo(baseline.Id));
        }

        [Test]
        public void MilitaryBonusAppliesOnlyToSubsequentSlotEffects()
        {
            var s = Ready(LongResearch());
            var p = Actor(s);
            Assert.That(Send(p,Move.Place,target:"R01"),Is.Null);
            Pick(p,"T1-03");
            Cycle(p,s);
            Assert.That(Send(p,Move.Place,target:"C03"),Is.Null);
            Pick(p,"T2-04");
            Assert.That(Self(p).Military,Is.EqualTo(20));
            Cycle(p,s);
            Assert.That(Send(p,Move.Place,target:"M04"),Is.Null);
            Assert.That(Self(p).Military,Is.EqualTo(30));
        }

        private static GameState Prepared()
        {
            var state = new GameState(InitialStateTests.Rules, InitialStateTests.Seats,3);
            for (int order = 1; order <= 4; order++)
            {
                state.SelectOrder(order);
                state.Confirm();
            }
            return state;
        }

        [TestCase("C04",25,110)]
        [TestCase("R01",10,100)]
        public void GoldEligibilityUsesSupportAtRewardTime(string slot,int endSupport,int endGold)
        {
            var state = Prepared();
            var p = state.Players[state.Actor];
            p.Research = 1;
            p.Support = 10;
            state.Place(slot);
            Assert.That((p.Support,p.Gold),Is.EqualTo((endSupport,endGold)));
            Assert.That(p.Claimed.Contains(2));
        }

        [Test]
        public void CompletionAwardsOnlyFirstFinisherAndCopiesStayIndependent()
        {
            var state = Prepared();
            foreach (var p in state.Players)
            {
                p.Research = 19;
                foreach (var reward in state.Rules.ResearchRewards.Where(r => r.Position < 20))
                    p.Claimed.Add(reward.Position);
                int seat = Array.IndexOf(state.Players,p);
                for (int tier = 1; tier <= 3; tier++)
                    state.Tiles[state.Rules.Technologies.Where(t => t.Tier == tier).ElementAt(seat).Id] = p.Id;
            }
            var baseline = state.Copy();
            var first = state.Players[state.Actor];
            state.Place("R03");
            state.Confirm();
            var second = state.Players[state.Actor];
            state.Place("R01");
            Assert.That((first.Research,second.Research),Is.EqualTo((20,20)));
            Assert.That(state.Tiles["T4-01"],Is.EqualTo(first.Id));
            Assert.That(first.Points["T4-01"],Is.EqualTo(30));
            Assert.That(second.Points.ContainsKey("T4-01"),Is.False);
            Assert.That(baseline.Tiles["T4-01"],Is.Null);
            Assert.That(baseline.Slots["R03"],Is.Null);
            Assert.That(baseline.Players.All(p => p.Research == 19 && !p.Claimed.Contains(20)));
        }

        [Test]
        public void ActiveCandidatesAndPurchaseLimitsMatchExecutionChecks()
        {
            var p = Actor(Ready());
            var view = p.Active;
            Assert.That(view.LegalSlots,Is.EquivalentTo(InitialStateTests.Rules.Actions
                .Where(action => action.Occupancy != Occupancy.Reservation).Select(action => action.Id)));
            Assert.That((view.MaximumOilPurchase,view.MaximumInfluencePurchase),Is.EqualTo((3,2)));
            Assert.That(p.Check(Make(p,Move.BuyOil,view.MaximumOilPurchase)),Is.Null);
            Assert.That(p.Check(Make(p,Move.BuyOil,view.MaximumOilPurchase + 1)),Is.Not.Null);
            Assert.That(Send(p,Move.BuyInfluence,2),Is.Null);
            Assert.That((Self(p).Gold,Self(p).Influence,p.Active.Preview.Fund),Is.EqualTo((0,2,80)));
            Assert.That(p.Active.LegalSlots,Does.Contain("A04"));
            Assert.That(p.Active.LegalSlots,Does.Not.Contain("M01"));
        }

        [Test]
        public void BoundControllersUseSameRulesAndSubscriberFailureCannotRepeatACommit()
        {
            var human = Actor(Ready());
            var ai = Actor(Ready());
            var humanOrder = Make(human,Move.Place,target:"A02");
            var aiOrder = Make(ai,Move.Place,target:"A02");
            Assert.That(ai.Submit(humanOrder),Is.EqualTo("StaleCommand"));
            Assert.That(human.Check(humanOrder),Is.EqualTo(ai.Check(aiOrder)).And.Null);
            Assert.That(human.Submit(humanOrder),Is.Null);
            Assert.That(ai.Submit(aiOrder),Is.Null);
            Assert.That(Self(ai).Gold,Is.EqualTo(Self(human).Gold));
            var confirm = Make(human,Move.Confirm);
            string nested = null;
            int delivered = 0;
            human.PublicChanged += () => throw new InvalidOperationException();
            human.PublicChanged += () => { delivered++; nested = human.Submit(confirm); };
            long previous = human.Public.Version;
            Assert.That(human.Submit(confirm),Is.Null);
            Assert.That((delivered,nested,human.Public.Version),Is.EqualTo((1,"Busy",previous + 1)));
        }
    }
}
