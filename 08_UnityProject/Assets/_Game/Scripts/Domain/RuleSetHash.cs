using System;
using System.Collections.Generic;
using System.IO;
using System.Security.Cryptography;
using System.Text;

namespace StrategyBoardGame.Domain
{
    internal static class RuleSetHash
    {
        internal static string Compute(RuleSet rules)
        {
            using var stream = new MemoryStream();
            using var writer = new BinaryWriter(stream, new UTF8Encoding(false, true), true);
            writer.Write(RuleSet.HashSchemaVersion);
            writer.Write(rules.Id);
            writer.Write(rules.Version);
            writer.Write(rules.CountryCount);
            writer.Write(rules.Rounds);
            Write(writer, rules.Starting);
            Write(writer, rules.Bounds);
            Write(writer, rules.Exchange);
            Write(writer, rules.Politics);
            Write(writer, rules.Military);
            writer.Write(rules.FinalResearchVictoryPointsPerSpace);

            writer.Write(rules.ResearchRewards.Count);
            foreach (var reward in rules.ResearchRewards)
                Write(writer, reward);
            writer.Write(rules.RankAwards.Count);
            foreach (var award in rules.RankAwards)
                Write(writer, award);
            writer.Write(rules.Actions.Count);
            foreach (var action in rules.Actions)
            {
                writer.Write(action.Id);
                writer.Write(action.Workers);
                Write(writer, action.PlacementCost);
                writer.Write((int)action.Occupancy);
                Write(writer, action.Effects);
                Write(writer, action.Special);
            }
            writer.Write(rules.Technologies.Count);
            foreach (var technology in rules.Technologies)
            {
                writer.Write(technology.Id);
                writer.Write(technology.Tier);
                Write(writer, technology.Effects);
            }
            writer.Write(rules.Agendas.Count);
            foreach (var agenda in rules.Agendas)
            {
                writer.Write(agenda.Id);
                Write(writer, agenda.YesEffects);
                Write(writer, agenda.NoEffects);
            }
            writer.Write(rules.Industries.Count);
            foreach (var industry in rules.Industries)
            {
                writer.Write(industry.Stage);
                Write(writer, industry.Cost);
                Write(writer, industry.Rewards);
            }
            writer.Flush();

            using var sha = SHA256.Create();
            return BitConverter.ToString(sha.ComputeHash(stream.ToArray())).Replace("-", "").ToLowerInvariant();
        }

        private static void Write(BinaryWriter writer, IReadOnlyList<Effect> effects)
        {
            writer.Write(effects.Count);
            foreach (var effect in effects)
                Write(writer, effect);
        }

        private static void Write(BinaryWriter writer, Cost value)
        {
            writer.Write(value.Gold);
            writer.Write(value.Oil);
            writer.Write(value.Influence);
        }

        private static void Write(BinaryWriter writer, Effect value)
        {
            writer.Write((int)value.Kind);
            writer.Write(value.Amount);
            writer.Write((int)value.Target);
            writer.Write((int)value.Timing);
        }

        private static void Write(BinaryWriter writer, StartingValues value)
        {
            writer.Write(value.Gold);
            writer.Write(value.Oil);
            writer.Write(value.GoldProduction);
            writer.Write(value.OilProduction);
            writer.Write(value.Support);
            writer.Write(value.Military);
            writer.Write(value.Research);
            writer.Write(value.Industry);
            writer.Write(value.VictoryPoints);
            writer.Write(value.Influence);
            writer.Write(value.Workers);
        }

        private static void Write(BinaryWriter writer, TrackBounds value)
        {
            writer.Write(value.MinimumSupport);
            writer.Write(value.MaximumSupport);
            writer.Write(value.MinimumResearch);
            writer.Write(value.MaximumResearch);
            writer.Write(value.MinimumIndustry);
            writer.Write(value.MaximumIndustry);
        }

        private static void Write(BinaryWriter writer, ExchangeRules value)
        {
            writer.Write(value.InitialFundGold);
            writer.Write(value.RoundFundGold);
            writer.Write(value.OilPriceGold);
            writer.Write(value.InfluencePriceGold);
            writer.Write(value.FundPercent);
        }

        private static void Write(BinaryWriter writer, PoliticsRules value)
        {
            writer.Write(value.NormalSupportThreshold);
            writer.Write(value.NonRiotSupportThreshold);
            writer.Write(value.SupportLoss);
            writer.Write(value.SupportPerInfluence);
            writer.Write(value.ChairVictoryPoints);
        }

        private static void Write(BinaryWriter writer, MilitaryRules value)
        {
            writer.Write(value.MaintenanceInterval);
            writer.Write(value.ExemptIntervals);
        }

        private static void Write(BinaryWriter writer, RankAward value)
        {
            writer.Write(value.FirstRound);
            writer.Write(value.LastRound);
            writer.Write(value.FirstPlace);
            writer.Write(value.SecondPlace);
        }

        private static void Write(BinaryWriter writer, ResearchReward value)
        {
            writer.Write(value.Position);
            Write(writer, value.Effect);
        }

        private static void Write(BinaryWriter writer, SpecialRule value)
        {
            writer.Write((int)value.Kind);
            Write(writer, value.FixedCost);
            writer.Write(value.MinimumMilitary);
            writer.Write((int)value.Condition);
            writer.Write((int)value.Payment);
            Write(writer, value.Effect);
        }
    }
}
