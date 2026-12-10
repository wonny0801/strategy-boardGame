using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;
using static StrategyBoardGame.Tests.EditMode.TransactionTests;

namespace StrategyBoardGame.Tests.EditMode
{
    public sealed class ApprovedMatchIntegrationTests
    {
        private static readonly string[] Countries = { "A", "B", "C", "D" };
        private static readonly string[][] DevelopmentScript =
        {
            new[] { "M03", "M01", "M02", "M04", "A04" },
            new[] { "R03", "R01", "R02", "P03", "A04" },
            new[] { "E01", "E02", "A02", "A03", "A04" },
            new[] { "P01", "P02", "P03", "C01", "E03", "A04" }
        };

        [Test]
        public void ApprovedRulesSupportACompleteSixRoundMatchWithContestedVotesAndSpecialActions()
        {
            var rules = InitialStateTests.Rules;
            var session = new GameSession(rules, Countries, 9);
            var agendaIds = new HashSet<string>();
            var placements = new HashSet<string>();
            bool resetMandatoryChoice = false, paidWithGold = false, boughtOil = false;
            int industryAdvances = 0;
            Assert.That(session.Public.RulesHash, Is.EqualTo(rules.ContentHash));
            Assert.That(session.Public.Seats.Select(p => (p.Gold, p.Oil, p.AvailableWorkers)),
                Is.All.EqualTo((50, 1, 0)));

            for (int round = 1; round <= 6; round++)
            {
                var before = session.Public;
                Assert.That((before.Round, before.Phase), Is.EqualTo((round, MatchPhase.OrderSelection)));
                foreach (string chooser in before.Priority)
                {
                    Assert.That(session.Public.Actor, Is.EqualTo(chooser));
                    var actor = Actor(session);
                    Commit(actor, Move.SelectOrder, Array.IndexOf(Countries, chooser) + 1);
                    Commit(actor, Move.Confirm);
                }
                Assert.That(session.Public.Order, Is.EqualTo(Countries));
                Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.Development));
                AssertPreparation(before, session.Public);

                for (int turns = 0; session.Public.Phase == MatchPhase.Development; turns++)
                {
                    Assert.That(turns, Is.LessThan(64), "Development did not finish");
                    var actor = Actor(session);
                    var view = actor.Active;
                    string country = view.Preview.Actor;
                    if (round == 1 && country == "D" && !boughtOil)
                    {
                        int oilBefore = Self(actor).Oil;
                        Commit(actor, Move.BuyOil, 1);
                        Assert.That(Self(actor).Oil, Is.EqualTo(oilBefore + 1));
                        Assert.That(actor.Active.Preview.Fund, Is.EqualTo(view.Preview.Fund + 9));
                        boughtOil = true;
                        view = actor.Active;
                    }
                    if (round == 2 && country == "C" && view.Preview.ExchangeOwner == null)
                    {
                        Commit(actor, Move.Place, target: "S01");
                        Assert.That(actor.Active.ExchangeActivationFailure, Is.Null);
                        Commit(actor, Move.ActivateSpecial, target: "S01");
                        placements.Add("S01");
                    }
                    else if (Self(actor).AvailableWorkers > 0)
                    {
                        var script = DevelopmentScript[Array.IndexOf(Countries, country)];
                        string slot = script.First(id => view.LegalSlots.Contains(id) &&
                            !(round == 1 && country == "B" && Self(actor).Research == 3 && (id == "R01" || id == "R02")));
                        Commit(actor, Move.Place, target: slot);
                        placements.Add(slot);
                        ResolveTechnology(actor);
                    }
                    Commit(actor, Move.Confirm);
                }

                var agenda = session.Public;
                Assert.That(agenda.Phase, Is.EqualTo(MatchPhase.AgendaVoting));
                Assert.That(agendaIds.Add(agenda.AgendaId), Is.True);
                Assert.That(agenda.UnusedAgendaIds.Count, Is.EqualTo(6 - round));
                Assert.That(agenda.Seats.Sum(p => p.VictoryPointsBySource.GetValueOrDefault("Chair")), Is.EqualTo(5 * round));
                if (round == 1)
                {
                    Assert.That(agenda.AgendaId, Is.EqualTo("AG-04"));
                    Assert.That(Seat(agenda, "B").Research, Is.EqualTo(3));
                }
                foreach (string voter in agenda.VoteOrder)
                {
                    var actor = Actor(session);
                    Assert.That(session.Public.Actor, Is.EqualTo(voter));
                    int amount = Math.Min(1, actor.Active.MaximumVoteAmount.Value);
                    Commit(actor, voter == "A" ? Move.VoteNo : Move.VoteYes, amount);
                    Commit(actor, Move.Confirm);
                }
                Assert.That(session.Public.AgendaOutcome, Is.EqualTo(AgendaOutcome.Yes));
                Assert.That(session.Public.YesVotes, Is.GreaterThan(0));
                if (round == 1)
                    Assert.That(session.Public.NoVotes, Is.GreaterThan(0));

                for (int choices = 0; session.Public.Phase == MatchPhase.AgendaResearch; choices++)
                {
                    Assert.That(choices, Is.LessThan(4));
                    var actor = Actor(session);
                    var view = actor.Active;
                    if (round == 1 && view.Preview.Actor == "B")
                    {
                        var confirmed = session.Public;
                        Assert.That((Seat(confirmed, "B").Research, Self(actor).Research), Is.EqualTo((3, 4)));
                        Commit(actor, Move.ChooseTechnology, target: "T1-03", choice: view.ChoiceId);
                        Assert.That(actor.Active.Preview.Tiles["T1-03"], Is.EqualTo("B"));
                        Commit(actor, Move.Reset);
                        Assert.That(session.Public, Is.SameAs(confirmed));
                        Assert.That(actor.Active.Preview.Tiles["T1-03"], Is.Null);
                        Assert.That(actor.Active.ChoiceId, Is.Not.EqualTo(view.ChoiceId));
                        Assert.That(Self(actor).Research, Is.EqualTo(4));
                        Commit(actor, Move.ChooseTechnology, target: "T1-03", choice: actor.Active.ChoiceId);
                        resetMandatoryChoice = true;
                    }
                    else ResolveTechnology(actor);
                    Commit(actor, Move.Confirm);
                }

                Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.Industry));
                if (session.Public.AgendaId == "AG-06")
                    Assert.That(session.Public.IndustryGoldDiscount, Is.EqualTo(50));
                foreach (string country in Countries)
                {
                    var actor = Actor(session);
                    Assert.That(session.Public.Actor, Is.EqualTo(country));
                    var advance = actor.Active.Industry;
                    if (country != "A" && advance.AdvanceFailure == null)
                    {
                        int industry = Self(actor).Industry;
                        Commit(actor, Move.AdvanceIndustry);
                        Assert.That(Self(actor).Industry, Is.EqualTo(industry + 1));
                        industryAdvances++;
                    }
                    else Commit(actor, Move.PassIndustry);
                    Commit(actor, Move.Confirm);
                }

                for (int payments = 0; session.Public.Phase == MatchPhase.MilitaryMaintenance; payments++)
                {
                    Assert.That(payments, Is.LessThan(4));
                    var actor = Actor(session);
                    var view = actor.Active;
                    Assert.That(view.MaximumMaintenanceCoverage, Is.GreaterThan(0));
                    Assert.That(view.CanUseExchange, Is.False);
                    Commit(actor, Move.SelectMaintenanceCoverage, 1);
                    Assert.That(actor.Active.SettlementPayment.Value.GoldSpent, Is.EqualTo(30));
                    paidWithGold = true;
                    Commit(actor, Move.Confirm);
                }

                var after = session.Public;
                AssertCleanupAndCarryover(before, after);
                if (round < 6)
                {
                    Assert.That(after.Result, Is.Null);
                    Assert.That(after.Priority, Is.EqualTo(Countries.Reverse()
                        .OrderBy(country => Seat(after, country).VictoryPoints)));
                }
            }

            var final = session.Public;
            Assert.That(resetMandatoryChoice, Is.True);
            Assert.That(paidWithGold, Is.True);
            Assert.That(boughtOil, Is.True);
            Assert.That(industryAdvances, Is.GreaterThanOrEqualTo(2));
            Assert.That(placements, Is.SupersetOf(new[] { "M03", "R03", "E01", "P01", "S01" }));
            Assert.That((final.Round, final.Phase, final.Result.Kind, final.Fund),
                Is.EqualTo((6, MatchPhase.Ended, VictoryKind.Normal, 0)));
            Assert.That(final.ExchangeOwner, Is.EqualTo("C"));
            Assert.That(Seat(final, "C").VictoryPointsBySource["S01"], Is.EqualTo(15));
            Assert.That(final.Seats.Sum(p => p.VictoryPointsBySource.GetValueOrDefault("Military rank")), Is.Positive);
            Assert.That(Seat(final, "B").Research, Is.GreaterThan(4));
            foreach (var player in final.Seats)
                Assert.That(player.VictoryPointsBySource["Final research"], Is.EqualTo(2 * player.Research));
            Assert.That(final.Result.Ranking, Is.EqualTo(Countries.Reverse()
                .OrderByDescending(country => Seat(final, country).VictoryPoints)));
            Assert.That(final.Result.Winner, Is.EqualTo(final.Result.Ranking[0]));

            foreach (var port in Enumerable.Range(0, Countries.Length).Select(session.BindSeat))
            {
                Assert.That(port.Active, Is.Null);
                var confirm = new Command(session.MatchId, "A", 0, Guid.Empty, Guid.NewGuid(), Move.Confirm);
                Assert.That(port.Check(confirm), Is.EqualTo("GameEnded"));
                Assert.That(port.Submit(confirm), Is.EqualTo("GameEnded"));
                Assert.That(port.Public, Is.SameAs(final));
            }
        }

        private static void AssertPreparation(PublicSnapshot before, PublicSnapshot development)
        {
            Assert.That(development.Fund, Is.EqualTo(before.Fund + 50));
            foreach (var player in development.Seats)
            {
                var previous = Seat(before, player.Id);
                int expectedGold = previous.Gold + (previous.Support >= 31 ? previous.GoldProduction : 0);
                int expectedWorkers = before.Tiles["T3-02"] == player.Id ? 6 : 5;
                Assert.That((player.Gold, player.Oil, player.AvailableWorkers),
                    Is.EqualTo((expectedGold, previous.Oil + previous.OilProduction, expectedWorkers)));
            }
        }

        private static void AssertCleanupAndCarryover(PublicSnapshot before, PublicSnapshot after)
        {
            Assert.That(after.Slots.Values, Is.All.Null);
            Assert.That(after.AgendaId, Is.Null);
            Assert.That(after.Votes, Is.Empty);
            Assert.That(after.IndustryGoldDiscount, Is.Zero);
            Assert.That(after.Tiles.Where(tile => before.Tiles[tile.Key] != null), Is.EqualTo(
                before.Tiles.Where(tile => tile.Value != null)));
            if (before.ExchangeOwner != null)
                Assert.That(after.ExchangeOwner, Is.EqualTo(before.ExchangeOwner));
            foreach (var player in after.Seats)
            {
                var previous = Seat(before, player.Id);
                Assert.That((player.Influence, player.AvailableWorkers, player.TemporaryWorkers, player.IndustryAdvancedThisRound),
                    Is.EqualTo((0, 0, 0, false)));
                Assert.That(player.ClaimedResearchPositions, Is.SupersetOf(previous.ClaimedResearchPositions));
                Assert.That(player.Industry, Is.GreaterThanOrEqualTo(previous.Industry));
                Assert.That(player.VictoryPoints, Is.GreaterThanOrEqualTo(previous.VictoryPoints));
            }
        }

        private static PlayerView Seat(PublicSnapshot snapshot, string country)
            => snapshot.Seats.Single(player => player.Id == country);

        private static void ResolveTechnology(GameSession.ActorPort actor)
        {
            while (actor.Active.ChoiceId != Guid.Empty)
            {
                var view = actor.Active;
                string tile = view.TechnologyChoices.Contains("T3-02") ? "T3-02" : view.TechnologyChoices.First();
                Commit(actor, Move.ChooseTechnology, target: tile, choice: view.ChoiceId);
            }
        }

        internal static void Commit(GameSession.ActorPort actor, Move move, int amount = 0, string target = null,
            Guid choice = default)
        {
            var command = Make(actor, move, amount, target, choice);
            string context = $"R{actor.Public.Round} {actor.Public.Phase} {actor.Public.Actor}: {move} {target} {amount}";
            Assert.That(actor.Check(command), Is.Null, context);
            Assert.That(actor.Submit(command), Is.Null, context);
        }
    }
}
