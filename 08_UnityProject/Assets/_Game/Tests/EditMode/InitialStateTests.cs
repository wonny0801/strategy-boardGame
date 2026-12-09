using System;
using System.Linq;
using NUnit.Framework;
using StrategyBoardGame.Domain;
using StrategyBoardGame.Infrastructure;
using UnityEditor;

namespace StrategyBoardGame.Tests.EditMode
{
    public class InitialStateTests
    {
        internal static RuleSet Rules => AssetDatabase.LoadAssetAtPath<RulesetDefinition>(
            "Assets/_Game/Data/Rules/Ruleset-v0.3.asset").CreateRuleSet();
        internal static readonly string[] Seats = { "A", "B", "C", "D" };

        [Test]
        public void SeedAndCopiesPreserveIndependentSeatsDeckAndPriority()
        {
            var original = new GameState(Rules, Seats, 0);
            var same = new GameState(Rules, Seats, 0);
            Assert.That(original.Priority, Is.EqualTo(same.Priority));
            Assert.That(original.Deck, Is.EqualTo(same.Deck));
            Assert.That(original.Deck.Distinct().Count(), Is.EqualTo(6));
            var copy = original.Copy();
            copy.Players[0].Gold++;
            copy.Deck[0] = "changed";
            copy.RandomState++;
            copy.Players[0].Points["Starting"]++;
            Assert.That(original.Players.All(p => p.Gold == 50 && p.Workers == 0 && p.Points["Starting"] == 0));
            Assert.That(original.Deck, Is.EqualTo(same.Deck));
            Assert.That(original.RandomState, Is.EqualTo(same.RandomState));
        }

        [TestCase(0,1)]
        [TestCase(1,0)]
        [TestCase(0,0)]
        public void InitialHistoryAndEditedStartingValues(int research, int industry)
        {
            var r = Rules;
            var start = new StartingValues(57, 2, 60, 3, 50, 10, research, industry, 4, 1, 5);
            var edited = RuleSet.Create(r.Id,r.Version,r.CountryCount,r.Rounds,start,r.Bounds,r.Exchange,r.Politics,
                r.Military,r.FinalResearchVictoryPointsPerSpace,r.ResearchRewards,r.RankAwards,r.Actions,r.Technologies,r.Agendas,r.Industries);
            if (research != 0 || industry != 0)
                Assert.Throws<ArgumentException>(() => new GameState(edited, Seats, 1));
            else
            {
                var state = new GameState(edited, Seats, 1);
                Assert.That(state.Players[0].Gold, Is.EqualTo(57));
                Assert.That(state.Players[0].Points["Starting"], Is.EqualTo(4));
            }
        }

        [TestCase(50,100)]
        [TestCase(20,50)]
        [TestCase(10,50)]
        public void PreparationFollowsConfirmedOrderOnce(int support,int gold)
        {
            var state = new GameState(Rules, Seats, 9);
            foreach (var player in state.Players) player.Support = support;
            var baseline = state.Copy();
            state.SelectOrder(1);
            state = baseline.Copy();
            Assert.That(state.Order.All(slot => slot == -1));
            for (int i = 4; i > 0; i--)
            {
                if (i < 4) Assert.Throws<InvalidOperationException>(() => state.SelectOrder(i + 1));
                state.SelectOrder(i);
                state.Confirm();
            }
            Assert.That(state.Order, Is.EqualTo(state.Priority.Reverse().ToArray()));
            Assert.That(state.Phase, Is.EqualTo(MatchPhase.Development));
            Assert.That(state.Players.All(p => p.Gold == gold && p.Oil == 2 && p.Workers == 5));
            Assert.That(state.Fund, Is.EqualTo(50));
            Assert.Throws<InvalidOperationException>(() => state.Confirm());
            Assert.That(state.Fund, Is.EqualTo(50));
        }
    }
}
