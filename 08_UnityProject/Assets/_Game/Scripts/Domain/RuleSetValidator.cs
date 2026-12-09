using System;
using System.Collections.Generic;
using System.Linq;
using static StrategyBoardGame.Domain.EffectKind;
using static StrategyBoardGame.Domain.EffectTarget;
using static StrategyBoardGame.Domain.EffectTiming;

namespace StrategyBoardGame.Domain
{
    internal sealed class RuleSetValidator
    {
        private readonly List<string> _issues = new();

        private static readonly (string Id, EffectKind[] Effects)[] ActionShapes =
        {
            ("A01", new[] { TemporaryWorkers }), ("A02", new[] { Gold }),
            ("A03", new[] { Oil }), ("A04", new[] { Gold }),
            ("E01", new[] { GoldProduction }), ("E02", new[] { GoldProduction }), ("E03", new[] { OilProduction }),
            ("P01", new[] { Support }), ("P02", new[] { Support }), ("P03", new[] { Support, Influence }),
            ("M01", new[] { Military }), ("M02", new[] { Military }),
            ("M03", new[] { Military }), ("M04", new[] { Military }),
            ("R01", new[] { ResearchAdvance }), ("R02", new[] { ResearchAdvance }), ("R03", new[] { ResearchAdvance }),
            ("C01", new[] { GoldProduction, Support }), ("C02", new[] { Military, Oil }),
            ("C03", new[] { Military, ResearchAdvance }), ("C04", new[] { Support, ResearchAdvance }),
            ("S01", new[] { ReserveExchange }), ("S02", new[] { ReserveDeclaration })
        };

        private static readonly (string Id, int Tier, EffectKind Kind, EffectTiming Timing)[] TechnologyShapes =
        {
            ("T1-01", 1, GoldProduction, OnAcquisition), ("T1-02", 1, Oil, OnAcquisition),
            ("T1-03", 1, ReduceNaturalSupportLoss, RoundSettlement), ("T1-04", 1, ResearchAdvance, OnAcquisition),
            ("T2-01", 2, ReduceIndustryGoldCost, Industry), ("T2-02", 2, AgendaInfluence, AgendaStart),
            ("T2-03", 2, ResearchAdvance, OnAcquisition), ("T2-04", 2, ActionMilitaryBonus, SubsequentActionSlot),
            ("T3-01", 3, Gold, OnAcquisition), ("T3-02", 3, RoundWorkers, NextRoundPreparation),
            ("T3-03", 3, ReduceMilitaryOilCost, MaintenanceAndDeclaration), ("T3-04", 3, ResearchAdvance, OnAcquisition),
            ("T4-01", 4, VictoryPoints, OnAcquisition)
        };

        private static readonly (string Id, Effect Yes, Effect? No)[] AgendaShapes =
        {
            ("AG-01", Shape(Gold, YesVoters, AgendaResolution), Shape(ForceGoldLoss, YesVoters, AgendaResolution)),
            ("AG-02", Shape(Military, AllCountries, AgendaResolution), Shape(ForceOilLoss, YesVoters, AgendaResolution)),
            ("AG-03", Shape(Gold, Chair, AgendaResolution), Shape(ForceGoldLoss, AllCountries, AgendaResolution)),
            ("AG-04", Shape(ResearchAdvance, AllCountries, AgendaResolution), Shape(Gold, AllCountries, AgendaResolution)),
            ("AG-05", Shape(ForceGoldLoss, AllCountries, AgendaResolution), Shape(ForceSupportLoss, NoVoters, AgendaResolution)),
            ("AG-06", Shape(ReduceIndustryGoldCost, AllCountries, CurrentRoundIndustry), null)
        };

        private static readonly EffectKind[][] IndustryShapes =
        {
            new[] { GoldProduction, VictoryPoints },
            new[] { GoldProduction, VictoryPoints },
            new[] { GoldProduction, OilProduction, VictoryPoints },
            new[] { GoldProduction, VictoryPoints },
            new[] { VictoryPoints }
        };

        internal static void Validate(RuleSet rules)
        {
            var validator = new RuleSetValidator();
            validator.CheckCommon(rules);
            validator.CheckResearch(rules);
            validator.CheckDefinitions(rules);
            if (validator._issues.Count > 0)
                throw new RuleDataException(validator._issues);
        }

        private void CheckCommon(RuleSet rules)
        {
            Require(!string.IsNullOrWhiteSpace(rules.Id), "Id", "A rule set ID is required.");
            Require(!string.IsNullOrWhiteSpace(rules.Version), "Version", "A version is required.");
            Require(rules.CountryCount == 4, "CountryCount", "The current schema supports four countries.");
            Require(rules.Rounds == 6, "Rounds", "The current schema supports six rounds.");
            var bounds = rules.Bounds;
            Require(bounds.MinimumSupport == 0 && bounds.MaximumSupport > bounds.MinimumSupport &&
                bounds.MaximumSupport <= 100, "Bounds.Support", "Expected a percentage range within 0–100 starting at zero.");
            Require(bounds.MinimumResearch == 0 && bounds.MaximumResearch > bounds.MinimumResearch,
                "Bounds.Research", "Expected a positive research track starting at zero.");
            Require(bounds.MinimumIndustry == 0 && bounds.MaximumIndustry == IndustryShapes.Length,
                "Bounds.Industry", "Expected industrial stages 0–5.");
            var start = rules.Starting;
            Nonnegative(start.Gold, "Starting.Gold");
            Nonnegative(start.Oil, "Starting.Oil");
            Nonnegative(start.GoldProduction, "Starting.GoldProduction");
            Nonnegative(start.OilProduction, "Starting.OilProduction");
            Nonnegative(start.Military, "Starting.Military");
            Nonnegative(start.VictoryPoints, "Starting.VictoryPoints");
            Nonnegative(start.Influence, "Starting.Influence");
            Nonnegative(start.Workers, "Starting.Workers");
            Require(start.Support >= bounds.MinimumSupport && start.Support <= bounds.MaximumSupport &&
                start.Research >= bounds.MinimumResearch && start.Research <= bounds.MaximumResearch &&
                start.Industry >= bounds.MinimumIndustry && start.Industry <= bounds.MaximumIndustry,
                "Starting.Support/Research/Industry", "Starting values must lie within their track bounds.");

            var exchange = rules.Exchange;
            Nonnegative(exchange.InitialFundGold, "Exchange.InitialFundGold");
            Nonnegative(exchange.RoundFundGold, "Exchange.RoundFundGold");
            Require(exchange.FundPercent >= 0 && exchange.FundPercent <= 100, "Exchange.FundPercent", "Expected 0–100%.");
            CheckPrice(exchange.OilPriceGold, exchange.FundPercent, "Exchange.OilPriceGold");
            CheckPrice(exchange.InfluencePriceGold, exchange.FundPercent, "Exchange.InfluencePriceGold");
            Require((long)start.Gold + start.GoldProduction <= int.MaxValue &&
                (long)start.Oil + start.OilProduction <= int.MaxValue &&
                (long)exchange.InitialFundGold + exchange.RoundFundGold <= int.MaxValue,
                "Starting/Exchange", "First preparation totals exceed the supported integer range.");

            var politics = rules.Politics;
            Require(politics.NonRiotSupportThreshold > bounds.MinimumSupport &&
                politics.NormalSupportThreshold > politics.NonRiotSupportThreshold &&
                politics.NormalSupportThreshold <= bounds.MaximumSupport,
                "Politics.SupportThresholds", "Expected riot, caution and normal ranges in ascending order.");
            Nonnegative(politics.SupportLoss, "Politics.SupportLoss");
            Require(politics.SupportPerInfluence > 0, "Politics.SupportPerInfluence", "Expected a positive divisor.");
            Nonnegative(politics.ChairVictoryPoints, "Politics.ChairVictoryPoints");
            Require(rules.Military.MaintenanceInterval > 0, "Military.MaintenanceInterval", "Expected a positive interval.");
            Nonnegative(rules.Military.ExemptIntervals, "Military.ExemptIntervals");
            Nonnegative(rules.FinalResearchVictoryPointsPerSpace, "FinalResearchVictoryPointsPerSpace");
            Require((long)bounds.MaximumResearch * rules.FinalResearchVictoryPointsPerSpace <= int.MaxValue,
                "FinalResearchVictoryPointsPerSpace", "Maximum research VP exceeds the supported integer range.");

            int nextRound = 1;
            foreach (var rank in rules.RankAwards ?? Array.Empty<RankAward>())
            {
                string field = $"RankAwards[{rank.FirstRound}]";
                Require(rank.FirstRound == nextRound && rank.LastRound >= rank.FirstRound && rank.LastRound <= rules.Rounds,
                    field, "Award ranges must cover successive rounds without overlap or gaps.");
                Require(rank.FirstPlace >= rank.SecondPlace && rank.SecondPlace >= 0 &&
                    (long)rank.FirstPlace + rank.SecondPlace <= int.MaxValue,
                    field, "Expected nonnegative descending awards with a representable group sum.");
                if (rank.LastRound >= 1 && rank.LastRound <= rules.Rounds)
                    nextRound = rank.LastRound + 1;
            }
            Require(nextRound == 7, "RankAwards", "Missing coverage through round six.");
        }

        private void CheckResearch(RuleSet rules)
        {
            var kinds = new[] { Gold, ChooseTechnology, Oil, ChooseTechnology, Gold, Oil, ChooseTechnology, Gold, Oil, AcquireFinalTechnology };
            var rewards = rules.ResearchRewards;
            if (!Require(rewards?.Count == kinds.Length, "ResearchRewards", "Expected ten ordered reward positions."))
                return;

            int lastPosition = rules.Bounds.MinimumResearch;
            int tier = 0;
            for (int i = 0; i < kinds.Length; i++)
            {
                var reward = rewards[i];
                string field = $"ResearchRewards[{reward.Position}]";
                Require(reward.Position > lastPosition && reward.Position <= rules.Bounds.MaximumResearch,
                    field, "Expected a distinct reward position within the research track.");
                lastPosition = reward.Position;
                CheckEffect(reward.Effect, Shape(kinds[i]), field);
                if (kinds[i] == ChooseTechnology)
                    Require(reward.Effect.Amount == ++tier, field, "Technology choice must reference the next tier.");
                if (kinds[i] == AcquireFinalTechnology)
                    Require(reward.Position == rules.Bounds.MaximumResearch && reward.Effect.Amount == 4,
                        field, "The track endpoint must award the final tier directly.");
            }
        }

        private void CheckDefinitions(RuleSet rules)
        {
            var actions = CheckIds(rules.Actions, action => action.Id, ActionShapes.Select(shape => shape.Id), "Actions");
            foreach (var shape in ActionShapes)
            {
                if (!actions.TryGetValue(shape.Id, out var action))
                    continue;
                string field = $"Actions[{shape.Id}]";
                var occupancy = shape.Id == "A04" ? Occupancy.Unlimited :
                    shape.Id == "S01" || shape.Id == "S02" ? Occupancy.Reservation : Occupancy.Exclusive;
                Require(action.Occupancy == occupancy, field + ".Occupancy", "Incorrect occupancy type.");
                Require(action.Workers >= 1 && action.Workers <= 2, field + ".Workers", "Expected one or two workers.");
                CheckCost(action.PlacementCost, field + ".PlacementCost");
                // A04 must remain available with one worker and no resources.
                if (action.Id == "A04")
                {
                    Require(action.Workers == 1, field + ".Workers", "A04 requires exactly one worker.");
                    Require(action.PlacementCost.Equals(default(Cost)), field + ".PlacementCost", "A04 placement must be free.");
                }
                Require(action.PlacementCost.Oil == 0 && action.PlacementCost.Influence == 0,
                    field + ".PlacementCost", "Action placement uses workers and optional gold.");
                CheckEffects(action.Effects, shape.Effects.Select(kind => Shape(kind)), field + ".Effects");
                CheckSpecial(action, field);
            }

            var technologies = CheckIds(rules.Technologies, technology => technology.Id,
                TechnologyShapes.Select(shape => shape.Id), "Technologies");
            foreach (var shape in TechnologyShapes)
            {
                if (!technologies.TryGetValue(shape.Id, out var technology))
                    continue;
                string field = $"Technologies[{shape.Id}]";
                Require(technology.Tier == shape.Tier, field + ".Tier", "Tier does not match the stable tile ID.");
                CheckEffects(technology.Effects, new[] { Shape(shape.Kind, ActingCountry, shape.Timing) }, field + ".Effects");
                if (shape.Id == "T1-03" && technology.Effects?.Count == 1 &&
                    technology.Effects[0].Kind == ReduceNaturalSupportLoss)
                    Require(technology.Effects[0].Amount <= rules.Politics.SupportLoss, field + ".Effects[0].Amount",
                        "Natural support loss reduction cannot exceed Politics.SupportLoss.");
            }

            var agendas = CheckIds(rules.Agendas, agenda => agenda.Id, AgendaShapes.Select(shape => shape.Id), "Agendas");
            foreach (var shape in AgendaShapes)
            {
                if (!agendas.TryGetValue(shape.Id, out var agenda))
                    continue;
                string field = $"Agendas[{shape.Id}]";
                CheckEffects(agenda.YesEffects, new[] { shape.Yes }, field + ".YesEffects");
                CheckEffects(agenda.NoEffects, shape.No.HasValue ? new[] { shape.No.Value } : Array.Empty<Effect>(), field + ".NoEffects");
            }

            var industries = CheckIds(rules.Industries, industry => industry.Stage,
                Enumerable.Range(1, IndustryShapes.Length), "Industries");
            foreach (var pair in industries)
            {
                string field = $"Industries[{pair.Key}]";
                CheckCost(pair.Value.Cost, field + ".Cost");
                var shapes = IndustryShapes[pair.Key - 1];
                // Stage three awards both production increases before VP. The rulebook permits either increase first.
                if (pair.Key == 3 && pair.Value.Rewards?.Count == 3 && pair.Value.Rewards[0].Kind == OilProduction)
                    shapes = new[] { OilProduction, GoldProduction, VictoryPoints };
                CheckEffects(pair.Value.Rewards, shapes.Select(kind => Shape(kind)), field + ".Rewards");
            }
        }

        private void CheckSpecial(ActionRule action, string field)
        {
            var special = action.Special;
            field += ".Special";
            CheckCost(special.FixedCost, field + ".FixedCost");

            if (action.Id != "S01" && action.Id != "S02")
            {
                Require(special.Equals(default(SpecialRule)), field, "Only S01 and S02 have a special activation.");
                return;
            }

            Require(action.Workers == 1 && action.PlacementCost.Equals(default(Cost)),
                field, "Reservation requires one worker and no resource payment.");
            if (action.Id == "S01")
            {
                Require(special.Kind == SpecialKind.ExchangeAcquisition &&
                    special.Condition == SpecialCondition.ReservedAndUnownedExchange &&
                    special.Payment == SpecialPayment.FixedResourcesWithoutFund &&
                    special.FixedCost.Influence == 0 && special.MinimumMilitary == 0,
                    field, "Exchange activation requires a reservation, an unowned exchange and a fixed gold/oil payment.");
                CheckEffect(special.Effect, Shape(AcquireExchange), field + ".Effect");
            }
            else
            {
                Require(special.Kind == SpecialKind.WorldWarDeclaration &&
                    special.Condition == SpecialCondition.ReservedAndStrictMilitaryMajority &&
                    special.Payment == SpecialPayment.FullMaintenanceOilFirstThenGold &&
                    special.MinimumMilitary > 0 && special.FixedCost.Equals(default(Cost)),
                    field, "Declaration requires a reservation, a military threshold, a strict majority and full maintenance.");
                CheckEffect(special.Effect, Shape(DeclareVictory), field + ".Effect");
            }
        }

        private Dictionary<TKey, TValue> CheckIds<TKey, TValue>(IReadOnlyList<TValue> definitions,
            Func<TValue, TKey> getKey, IEnumerable<TKey> expected, string field) where TValue : class
        {
            var allowed = new HashSet<TKey>(expected);
            var indexed = new Dictionary<TKey, TValue>();
            if (definitions != null)
            {
                for (int i = 0; i < definitions.Count; i++)
                {
                    var definition = definitions[i];
                    if (!Require(definition != null, $"{field}[{i}]", "Missing definition reference."))
                        continue;
                    var key = getKey(definition);
                    if (Require(key is not null && allowed.Contains(key), $"{field}[{key}]", "Unsupported or blank stable identifier."))
                        Require(indexed.TryAdd(key, definition), $"{field}[{key}]", "Duplicate stable identifier.");
                }
            }
            foreach (var key in allowed)
                Require(indexed.ContainsKey(key), $"{field}[{key}]", "Required definition is missing.");
            return indexed;
        }

        private void CheckEffects(IReadOnlyList<Effect> actual, IEnumerable<Effect> expected, string field)
        {
            var shapes = expected.ToArray();
            if (!Require(actual?.Count == shapes.Length, field, "Incorrect effect count."))
                return;
            for (int i = 0; i < shapes.Length; i++)
                CheckEffect(actual[i], shapes[i], $"{field}[{i}]");
        }

        private void CheckEffect(Effect actual, Effect expected, string field)
        {
            Require(actual.Kind == expected.Kind && actual.Target == expected.Target && actual.Timing == expected.Timing,
                field, $"Expected {expected.Kind} / {expected.Target} / {expected.Timing} at this position.");
            Nonnegative(actual.Amount, field + ".Amount");
            if (actual.Kind == ReserveExchange || actual.Kind == ReserveDeclaration || actual.Kind == DeclareVictory)
                Require(actual.Amount == 0, field + ".Amount", "This effect has no numeric parameter.");
        }

        private void CheckCost(Cost value, string field)
        {
            Nonnegative(value.Gold, field + ".Gold");
            Nonnegative(value.Oil, field + ".Oil");
            Nonnegative(value.Influence, field + ".Influence");
        }

        private void CheckPrice(int price, int percent, string field)
        {
            Require(price > 0 && (long)price * percent % 100 == 0,
                field, "The positive price and percentage must produce a whole-gold contribution.");
        }

        private void Nonnegative(int value, string field) => Require(value >= 0, field, "Expected a nonnegative integer.");

        private bool Require(bool condition, string field, string reason)
        {
            if (!condition)
                _issues.Add($"{field}: {reason}");
            return condition;
        }

        private static Effect Shape(EffectKind kind, EffectTarget target = ActingCountry, EffectTiming timing = Immediate)
            => new Effect(kind, 0, target, timing);
    }
}
