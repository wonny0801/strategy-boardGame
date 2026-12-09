using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using NUnit.Framework;
using StrategyBoardGame.Domain;
using StrategyBoardGame.Infrastructure;
using UnityEditor;
using UnityEngine;

namespace StrategyBoardGame.Tests.EditMode
{
    public sealed class RuleDataTests
    {
        private const string RulesPath = "Assets/_Game/Data/Rules";
        private const string RootPath = RulesPath + "/Ruleset-v0.3.asset";
        private const string ScratchPath = "Assets/P00-05-rule-data-test";

        [Test]
        public void ApprovedAssetsMatchRulebookV03()
        {
            var rules = LoadRules();
            Assert.That(AssetDatabase.FindAssets("t:ScriptableObject", new[] { RulesPath }).Distinct().Count(), Is.EqualTo(48));
            Assert.That((rules.Id, rules.Version, rules.CountryCount, rules.Rounds), Is.EqualTo(("strategy-board-game", "0.3", 4, 6)));
            Assert.That(rules.Starting, Is.EqualTo(new StartingValues(50, 1, 50, 1, 50, 10, 0, 0, 0, 0, 5)));
            Assert.That(rules.Bounds, Is.EqualTo(new TrackBounds(0, 100, 0, 20, 0, 5)));
            Assert.That(rules.Exchange, Is.EqualTo(new ExchangeRules(0, 50, 30, 50, 30)));
            Assert.That(rules.Politics, Is.EqualTo(new PoliticsRules(31, 11, 10, 25, 5)));
            Assert.That(rules.Military, Is.EqualTo(new MilitaryRules(25, 1)));
            Assert.That(rules.FinalResearchVictoryPointsPerSpace, Is.EqualTo(2));
            Assert.That(rules.RankAwards, Is.EqualTo(new[] { new RankAward(1, 2, 6, 3), new RankAward(3, 4, 8, 4), new RankAward(5, 6, 10, 5) }));

            // Independent transcription of rulebook §§4.2–4.4 and §§5.4, 7.3.
            AssertRows(new[]
            {
                "A01 1 0/0/0 Exclusive TemporaryWorkers:2", "A02 1 0/0/0 Exclusive Gold:50",
                "A03 1 0/0/0 Exclusive Oil:2", "A04 1 0/0/0 Unlimited Gold:20",
                "C01 2 15/0/0 Exclusive GoldProduction:16 Support:15",
                "C02 2 30/0/0 Exclusive Military:10 Oil:2",
                "C03 2 30/0/0 Exclusive Military:10 ResearchAdvance:2",
                "C04 2 0/0/0 Exclusive Support:15 ResearchAdvance:1",
                "E01 1 0/0/0 Exclusive GoldProduction:24", "E02 2 0/0/0 Exclusive GoldProduction:25",
                "E03 1 0/0/0 Exclusive OilProduction:1",
                "M01 1 30/0/0 Exclusive Military:12", "M02 2 30/0/0 Exclusive Military:12",
                "M03 2 75/0/0 Exclusive Military:28", "M04 1 0/0/0 Exclusive Military:5",
                "P01 1 0/0/0 Exclusive Support:15", "P02 2 0/0/0 Exclusive Support:25",
                "P03 1 0/0/0 Exclusive Support:10 Influence:1",
                "R01 1 0/0/0 Exclusive ResearchAdvance:2", "R02 2 0/0/0 Exclusive ResearchAdvance:2",
                "R03 2 0/0/0 Exclusive ResearchAdvance:3",
                "S01 1 0/0/0 Reservation ReserveExchange:0", "S02 1 0/0/0 Reservation ReserveDeclaration:0"
            }, rules.Actions.Select(rule => $"{rule.Id} {rule.Workers} {CostText(rule.PlacementCost)} {rule.Occupancy} {EffectText(rule.Effects)}"));
            foreach (var action in rules.Actions)
            {
                var expected = default(SpecialRule);
                if (action.Id == "S01")
                    expected = new SpecialRule(SpecialKind.ExchangeAcquisition, new Cost(150, 3, 0), 0,
                        SpecialCondition.ReservedAndUnownedExchange, SpecialPayment.FixedResourcesWithoutFund,
                        new Effect(EffectKind.AcquireExchange, 15, EffectTarget.ActingCountry, EffectTiming.Immediate));
                if (action.Id == "S02")
                    expected = new SpecialRule(SpecialKind.WorldWarDeclaration, default, 80,
                        SpecialCondition.ReservedAndStrictMilitaryMajority, SpecialPayment.FullMaintenanceOilFirstThenGold,
                        new Effect(EffectKind.DeclareVictory, 0, EffectTarget.ActingCountry, EffectTiming.Immediate));
                Assert.That(action.Special, Is.EqualTo(expected), action.Id);
            }

            // §6 records the tile acquisition at 20; its VP appear only in the tile.
            AssertRows(new[] { "2 Gold:10", "4 ChooseTechnology:1", "6 Oil:1", "8 ChooseTechnology:2",
                "10 Gold:20", "11 Oil:1", "13 ChooseTechnology:3", "15 Gold:30", "18 Oil:2", "20 AcquireFinalTechnology:4" },
                rules.ResearchRewards.Select(reward => $"{reward.Position} {EffectText(new[] { reward.Effect })}"));
            AssertRows(new[]
            {
                "T1-01 1 GoldProduction:15@OnAcquisition", "T1-02 1 Oil:1@OnAcquisition",
                "T1-03 1 ReduceNaturalSupportLoss:3@RoundSettlement", "T1-04 1 ResearchAdvance:1@OnAcquisition",
                "T2-01 2 ReduceIndustryGoldCost:30@Industry", "T2-02 2 AgendaInfluence:1@AgendaStart",
                "T2-03 2 ResearchAdvance:2@OnAcquisition", "T2-04 2 ActionMilitaryBonus:5@SubsequentActionSlot",
                "T3-01 3 Gold:100@OnAcquisition", "T3-02 3 RoundWorkers:1@NextRoundPreparation",
                "T3-03 3 ReduceMilitaryOilCost:2@MaintenanceAndDeclaration", "T3-04 3 ResearchAdvance:3@OnAcquisition",
                "T4-01 4 VictoryPoints:30@OnAcquisition"
            }, rules.Technologies.Select(rule => $"{rule.Id} {rule.Tier} {EffectText(rule.Effects)}"));

            // §8.4 distinguishes the winning side from the actual recipient of each effect.
            AssertRows(new[]
            {
                "AG-01 Gold:30/YesVoters@AgendaResolution | ForceGoldLoss:30/YesVoters@AgendaResolution",
                "AG-02 Military:5/AllCountries@AgendaResolution | ForceOilLoss:1/YesVoters@AgendaResolution",
                "AG-03 Gold:40/Chair@AgendaResolution | ForceGoldLoss:15/AllCountries@AgendaResolution",
                "AG-04 ResearchAdvance:1/AllCountries@AgendaResolution | Gold:10/AllCountries@AgendaResolution",
                "AG-05 ForceGoldLoss:30/AllCountries@AgendaResolution | ForceSupportLoss:15/NoVoters@AgendaResolution",
                "AG-06 ReduceIndustryGoldCost:50/AllCountries@CurrentRoundIndustry | "
            }, rules.Agendas.Select(card => $"{card.Id} {EffectText(card.YesEffects)} | {EffectText(card.NoEffects)}"));
            AssertRows(new[]
            {
                "1 35/1/1 GoldProduction:10 VictoryPoints:3", "2 65/1/1 GoldProduction:20 VictoryPoints:5",
                "3 110/2/1 GoldProduction:32 OilProduction:1 VictoryPoints:10", "4 190/3/2 GoldProduction:60 VictoryPoints:24",
                "5 350/4/2 VictoryPoints:40"
            }, rules.Industries.Select(industry => $"{industry.Stage} {CostText(industry.Cost)} {EffectText(industry.Rewards)}"));

            // Rulesbook §§2.1, 5.2, 9 and 10.2 list these totals as derived values.
            Assert.That(rules.Starting.Gold + rules.Starting.GoldProduction, Is.EqualTo(100));
            Assert.That(rules.Starting.Oil + rules.Starting.OilProduction, Is.EqualTo(2));
            Assert.That(rules.Exchange.InitialFundGold + rules.Exchange.RoundFundGold, Is.EqualTo(50));
            Assert.That(rules.Exchange.OilPriceGold * rules.Exchange.FundPercent / 100, Is.EqualTo(9));
            Assert.That(rules.Exchange.InfluencePriceGold * rules.Exchange.FundPercent / 100, Is.EqualTo(15));
            Assert.That(rules.Industries.Sum(item => item.Cost.Gold), Is.EqualTo(750));
            Assert.That(rules.Industries.Sum(item => item.Cost.Oil), Is.EqualTo(11));
            Assert.That(rules.Industries.Sum(item => item.Cost.Influence), Is.EqualTo(7));
            int industryVp = rules.Industries.Sum(item => item.Rewards.Last().Amount);
            Assert.That(industryVp, Is.EqualTo(82));
            Assert.That(industryVp + rules.Rounds * rules.Politics.ChairVictoryPoints +
                rules.RankAwards.Sum(award => (award.LastRound - award.FirstRound + 1) * award.FirstPlace) +
                rules.Technologies.Single(rule => rule.Id == "T4-01").Effects.Single().Amount +
                rules.Bounds.MaximumResearch * rules.FinalResearchVictoryPointsPerSpace +
                FindAction(rules, "S01").Special.Effect.Amount, Is.EqualTo(245));
        }

        [TestCase("missing action", "Actions[A02]")]
        [TestCase("missing reference", "Missing definition reference")]
        [TestCase("duplicate action", "Duplicate stable identifier")]
        [TestCase("unsupported ID", "Actions[unknown]")]
        [TestCase("negative cost", "PlacementCost.Gold")]
        [TestCase("unknown effect", "Actions[A02].Effects")]
        [TestCase("negative effect", "Effects[0].Amount")]
        [TestCase("effect target", "Actions[A02].Effects")]
        [TestCase("wrong order", "Actions[C03].Effects")]
        [TestCase("incomplete special", "Actions[S02].Special")]
        [TestCase("wrong tier", "Technologies[T2-03].Tier")]
        [TestCase("missing industry", "Industries[5]")]
        [TestCase("wrong industry", "Industries[6]")]
        [TestCase("research location", "ResearchRewards[21]")]
        [TestCase("research tier reference", "Technology choice")]
        [TestCase("fractional deposit", "Exchange.OilPriceGold")]
        [TestCase("invalid percent", "Exchange.FundPercent")]
        [TestCase("overflow", "FinalResearchVictoryPointsPerSpace")]
        public void InvalidDefinitionsAreRejected(string problem, string diagnostic)
        {
            var rules = LoadRules();
            var actions = rules.Actions.ToList();
            var technology = rules.Technologies.ToList();
            var industries = rules.Industries.ToList();
            var research = rules.ResearchRewards.ToArray();
            var exchange = rules.Exchange;
            int finalVp = rules.FinalResearchVictoryPointsPerSpace;
            int index = actions.FindIndex(action => action.Id == "A02");
            var a02 = actions[index];
            switch (problem)
            {
                case "missing action": actions.RemoveAt(index); break;
                case "missing reference": actions[index] = null; break;
                case "duplicate action": actions.Add(a02); break;
                case "unsupported ID": actions[index] = CopyAction(a02, id: "unknown"); break;
                case "negative cost": actions[index] = CopyAction(a02, cost: new Cost(-1, 0, 0)); break;
                case "unknown effect": actions[index] = CopyAction(a02, effects: new[] { WithAmount(a02.Effects[0], 50, (EffectKind)999) }); break;
                case "negative effect": actions[index] = CopyAction(a02, effects: new[] { WithAmount(a02.Effects[0], -1) }); break;
                case "effect target":
                    actions[index] = CopyAction(a02, effects: new[] { new Effect(EffectKind.Gold, 50, EffectTarget.Chair, EffectTiming.Immediate) });
                    break;
                case "wrong order":
                    int complex = actions.FindIndex(action => action.Id == "C03");
                    actions[complex] = CopyAction(actions[complex], effects: actions[complex].Effects.Reverse());
                    break;
                case "incomplete special":
                    int special = actions.FindIndex(action => action.Id == "S02");
                    actions[special] = CopyAction(actions[special], special: default(SpecialRule));
                    break;
                case "wrong tier":
                    int tile = technology.FindIndex(item => item.Id == "T2-03");
                    technology[tile] = new TechnologyRule("T2-03", 3, technology[tile].Effects);
                    break;
                case "missing industry": industries.RemoveAt(4); break;
                case "wrong industry": industries[4] = new IndustryRule(6, industries[4].Cost, industries[4].Rewards); break;
                case "research location": research[9] = new ResearchReward(21, research[9].Effect); break;
                case "research tier reference": research[1] = new ResearchReward(4, WithAmount(research[1].Effect, 2)); break;
                case "fractional deposit": exchange = new ExchangeRules(0, 50, 31, 50, 30); break;
                case "invalid percent": exchange = new ExchangeRules(0, 50, 30, 50, 101); break;
                case "overflow": finalVp = int.MaxValue; break;
                default: Assert.Fail("Unknown test case"); break;
            }

            var error = Assert.Throws<RuleDataException>(() => Copy(rules, actions, technology, industries, research, exchange, finalVp));
            Assert.That(error.Message, Does.Contain(diagnostic));
        }

        [TestCase(2, 0, 0, 0, Occupancy.Unlimited, ".Workers")]
        [TestCase(1, 1, 0, 0, Occupancy.Unlimited, ".PlacementCost")]
        [TestCase(1, 0, 1, 0, Occupancy.Unlimited, ".PlacementCost")]
        [TestCase(1, 0, 0, 1, Occupancy.Unlimited, ".PlacementCost")]
        [TestCase(1, 0, 0, 0, Occupancy.Exclusive, ".Occupancy")]
        public void A04RequiresOneWorkerFreePlacementAndUnlimitedOccupancy(
            int workers, int gold, int oil, int influence, Occupancy occupancy, string field)
        {
            var rules = LoadRules();
            var actions = rules.Actions.Select(action => action.Id == "A04"
                ? new ActionRule(action.Id, workers, new Cost(gold, oil, influence), occupancy, action.Effects, action.Special)
                : action);
            var error = Assert.Throws<RuleDataException>(() => Copy(rules, actions));
            Assert.That(error.Message, Does.Contain("Actions[A04]" + field));
        }

        [Test]
        public void A04GoldRewardRemainsEditable()
        {
            var rules = LoadRules();
            var actions = rules.Actions.Select(action => action.Id == "A04"
                ? CopyAction(action, effects: new[] { WithAmount(action.Effects.Single(), 24) })
                : action);
            Assert.That(FindAction(Copy(rules, actions), "A04").Effects.Single().Amount, Is.EqualTo(24));
        }

        [TestCase(10, 11, false)]
        [TestCase(10, 10, true)]
        [TestCase(10, 3, true)]
        [TestCase(6, 4, true)]
        [TestCase(2, 3, false)]
        [TestCase(0, 0, true)]
        public void T103ReductionCannotExceedTheConfiguredNaturalSupportLoss(int supportLoss, int reduction, bool valid)
        {
            var rules = LoadRules();
            var politics = rules.Politics;
            var editedPolitics = new PoliticsRules(politics.NormalSupportThreshold, politics.NonRiotSupportThreshold,
                supportLoss, politics.SupportPerInfluence, politics.ChairVictoryPoints);
            var editedTechnologies = rules.Technologies.Select(tile => tile.Id == "T1-03"
                ? new TechnologyRule(tile.Id, tile.Tier, new[] { WithAmount(tile.Effects.Single(), reduction) })
                : tile);

            RuleSet Convert() => RuleSet.Create(rules.Id, rules.Version, rules.CountryCount, rules.Rounds,
                rules.Starting, rules.Bounds, rules.Exchange, editedPolitics, rules.Military,
                rules.FinalResearchVictoryPointsPerSpace, rules.ResearchRewards, rules.RankAwards,
                rules.Actions, editedTechnologies, rules.Agendas, rules.Industries);

            if (valid)
            {
                var edited = Convert();
                Assert.That(edited.Politics.SupportLoss, Is.EqualTo(supportLoss));
                Assert.That(edited.Technologies.Single(tile => tile.Id == "T1-03").Effects.Single().Amount, Is.EqualTo(reduction));
            }
            else
            {
                var error = Assert.Throws<RuleDataException>(() => Convert());
                Assert.That(error.Message, Does.Contain("Technologies[T1-03].Effects[0].Amount"));
                Assert.That(error.Message, Does.Contain("Politics.SupportLoss"));
            }
        }

        [Test]
        public void RuleSetOwnsNestedDataAndHashIsCanonical()
        {
            var rules = LoadRules();
            Assert.That(rules.ContentHash, Does.Match("^[0-9a-f]{64}$"));
            Assert.That(LoadRules().ContentHash, Is.EqualTo(rules.ContentHash));
            using (new CultureScope("tr-TR"))
            {
                var unordered = RuleSet.Create(rules.Id, rules.Version, rules.CountryCount, rules.Rounds,
                    rules.Starting, rules.Bounds, rules.Exchange, rules.Politics, rules.Military, rules.FinalResearchVictoryPointsPerSpace,
                    rules.ResearchRewards.Reverse(), rules.RankAwards.Reverse(), rules.Actions.Reverse(),
                    rules.Technologies.Reverse(), rules.Agendas.Reverse(), rules.Industries.Reverse());
                Assert.That(unordered.ContentHash, Is.EqualTo(rules.ContentHash));
            }

            var a02 = FindAction(rules, "A02");
            var effectList = a02.Effects.ToList();
            var actions = rules.Actions.Select(item => item.Id == a02.Id ? CopyAction(a02, effects: effectList) : item).ToList();
            var snapshot = Copy(rules, actions);
            effectList[0] = WithAmount(effectList[0], 55);
            actions.Clear();
            Assert.That(FindAction(snapshot, "A02").Effects.Single().Amount, Is.EqualTo(50));
            Assert.That(snapshot.ContentHash, Is.EqualTo(rules.ContentHash));
            Assert.Throws<NotSupportedException>(() => ((IList<Effect>)FindAction(snapshot, "A02").Effects)[0] = effectList[0]);
            Assert.Throws<NotSupportedException>(() => ((IList<ActionRule>)snapshot.Actions).Clear());
            var adjusted = Copy(rules, rules.Actions.Select(item => item.Id == a02.Id ? CopyAction(a02, effects: effectList) : item));
            Assert.That(FindAction(adjusted, "A02").Effects.Single().Amount, Is.EqualTo(55));
            Assert.That(adjusted.ContentHash, Is.Not.EqualTo(rules.ContentHash));

            var industries = rules.Industries.ToArray();
            var third = industries[2];
            industries[2] = new IndustryRule(third.Stage, third.Cost, new[] { third.Rewards[1], third.Rewards[0], third.Rewards[2] });
            Assert.That(Copy(rules, industries: industries).ContentHash, Is.Not.EqualTo(rules.ContentHash));
        }

        [Test]
        public void SavedAssetEditsAffectNewSnapshotsOnly()
        {
            Assert.That(AssetDatabase.IsValidFolder(ScratchPath), Is.False);
            AssetDatabase.CreateFolder("Assets", "P00-05-rule-data-test");
            try
            {
                string rootCopy = ScratchPath + "/Ruleset.asset";
                string source = RulesPath + "/Actions/A02.asset";
                string actionCopy = ScratchPath + "/A02.asset";
                Assert.That(AssetDatabase.CopyAsset(RootPath, rootCopy), Is.True);
                Assert.That(AssetDatabase.CopyAsset(source, actionCopy), Is.True);
                var root = AssetDatabase.LoadAssetAtPath<RulesetDefinition>(rootCopy);
                var editable = AssetDatabase.LoadAssetAtPath<ActionDefinition>(actionCopy);
                var reference = new SerializedObject(root).FindProperty("actions");
                var original = AssetDatabase.LoadAssetAtPath<ActionDefinition>(source);
                var slot = Enumerable.Range(0, reference.arraySize).Single(i => reference.GetArrayElementAtIndex(i).objectReferenceValue == original);
                reference.GetArrayElementAtIndex(slot).objectReferenceValue = editable;
                reference.serializedObject.ApplyModifiedPropertiesWithoutUndo();
                var before = root.CreateRuleSet();
                string originalHash = before.ContentHash;

                var serialized = new SerializedObject(editable);
                serialized.FindProperty("displayName").stringValue = "Display-only label";
                serialized.ApplyModifiedPropertiesWithoutUndo();
                Assert.That(root.CreateRuleSet().ContentHash, Is.EqualTo(originalHash));
                serialized.FindProperty("effects.Array.data[0].amount").intValue = 55;
                serialized.ApplyModifiedPropertiesWithoutUndo();
                AssetDatabase.SaveAssets();
                AssetDatabase.ImportAsset(actionCopy, ImportAssetOptions.ForceUpdate | ImportAssetOptions.ForceSynchronousImport);
                var after = AssetDatabase.LoadAssetAtPath<RulesetDefinition>(rootCopy).CreateRuleSet();

                Assert.That(FindAction(before, "A02").Effects.Single().Amount, Is.EqualTo(50));
                Assert.That(before.ContentHash, Is.EqualTo(originalHash));
                Assert.That(FindAction(after, "A02").Effects.Single().Amount, Is.EqualTo(55));
                Assert.That(after.ContentHash, Is.Not.EqualTo(originalHash));
                Assert.That(FindAction(LoadRules(), "A02").Effects.Single().Amount, Is.EqualTo(50));
                TestContext.WriteLine($"A02 old=50 {originalHash}, saved/reimported=55 {after.ContentHash}");
            }
            finally
            {
                AssetDatabase.DeleteAsset(ScratchPath);
            }
        }

        private static RuleSet LoadRules() => AssetDatabase.LoadAssetAtPath<RulesetDefinition>(RootPath).CreateRuleSet();

        private static ActionRule FindAction(RuleSet rules, string id) => rules.Actions.Single(action => action.Id == id);

        private static ActionRule CopyAction(ActionRule action, string id = null, Cost? cost = null,
            IEnumerable<Effect> effects = null, SpecialRule? special = null)
            => new ActionRule(id ?? action.Id, action.Workers, cost ?? action.PlacementCost, action.Occupancy,
                effects ?? action.Effects, special ?? action.Special);

        private static Effect WithAmount(Effect effect, int amount, EffectKind? kind = null)
            => new Effect(kind ?? effect.Kind, amount, effect.Target, effect.Timing);

        private static RuleSet Copy(RuleSet rules, IEnumerable<ActionRule> actions = null, IEnumerable<TechnologyRule> technologies = null,
            IEnumerable<IndustryRule> industries = null, IEnumerable<ResearchReward> research = null, ExchangeRules? exchange = null, int? finalVp = null)
            => RuleSet.Create(rules.Id, rules.Version, rules.CountryCount, rules.Rounds, rules.Starting,
                rules.Bounds, exchange ?? rules.Exchange, rules.Politics, rules.Military, finalVp ?? rules.FinalResearchVictoryPointsPerSpace,
                research ?? rules.ResearchRewards, rules.RankAwards, actions ?? rules.Actions,
                technologies ?? rules.Technologies, rules.Agendas, industries ?? rules.Industries);

        private static string CostText(Cost cost) => $"{cost.Gold}/{cost.Oil}/{cost.Influence}";

        private static string EffectText(IEnumerable<Effect> effects)
            => string.Join(" ", effects.Select(effect => $"{effect.Kind}:{effect.Amount}" +
                (effect.Target == EffectTarget.ActingCountry ? "" : "/" + effect.Target) +
                (effect.Timing == EffectTiming.Immediate ? "" : "@" + effect.Timing)));

        private static void AssertRows(string[] expected, IEnumerable<string> actual) => Assert.That(actual.ToArray(), Is.EqualTo(expected));

        private sealed class CultureScope : IDisposable
        {
            private readonly CultureInfo _previous = CultureInfo.CurrentCulture;

            public CultureScope(string culture) => CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo(culture);

            public void Dispose() => CultureInfo.CurrentCulture = _previous;
        }
    }
}
