using System;
using System.Collections.Generic;
using System.Linq;
using StrategyBoardGame.Domain;
using UnityEngine;

namespace StrategyBoardGame.Infrastructure
{
    [CreateAssetMenu(menuName = "Strategy Board Game/Rules/Rule Set")]
    public sealed class RulesetDefinition : ScriptableObject
    {
        [Header("Identity and match settings")]
        [SerializeField] private string id;
        [SerializeField] private string version;
        [SerializeField] private int countryCount;
        [SerializeField] private int rounds;
        [SerializeField] private StartingValuesData starting;
        [SerializeField] private TrackBoundsData bounds;
        [Header("Shared rules")]
        [SerializeField] private ExchangeRulesData exchange;
        [SerializeField] private PoliticsRulesData politics;
        [SerializeField] private MilitaryRulesData military;
        [SerializeField, Tooltip("Victory points per final research space in a normal ending.")]
        private int finalResearchVictoryPointsPerSpace;
        [SerializeField] private ResearchRewardData[] researchRewards;
        [SerializeField] private RankAwardData[] rankAwards;

        [Header("Definitions")]
        [SerializeField] private ActionDefinition[] actions;
        [SerializeField] private TechnologyDefinition[] technologies;
        [SerializeField] private AgendaDefinition[] agendas;
        [SerializeField] private IndustryDefinition[] industries;

        public IReadOnlyDictionary<string, string> GetDisplayNames() => actions
            .Select(asset => (asset.Id, asset.DisplayName))
            .Concat(technologies.Select(asset => (asset.Id, asset.DisplayName)))
            .Concat(agendas.Select(asset => (asset.Id, asset.DisplayName)))
            .ToDictionary(entry => entry.Id, entry => entry.DisplayName);

        public RuleSet CreateRuleSet()
        {
            var references = new List<(string Field, string Asset)>();
            var actionRules = Read(actions, asset => asset.ToRule(), rule => rule.Id, "Actions", references);
            var technologyRules = Read(technologies, asset => asset.ToRule(), rule => rule.Id, "Technologies", references);
            var agendaRules = Read(agendas, asset => asset.ToRule(), rule => rule.Id, "Agendas", references);
            var industryRules = Read(industries, asset => asset.ToRule(), rule => rule.Stage.ToString(System.Globalization.CultureInfo.InvariantCulture),
                "Industries", references);

            try
            {
                return RuleSet.Create(id, version, countryCount, rounds, starting.ToRule(), bounds.ToRule(),
                    exchange.ToRule(), politics.ToRule(), military.ToRule(), finalResearchVictoryPointsPerSpace,
                    researchRewards?.Select(reward => reward.ToRule()), rankAwards?.Select(award => award.ToRule()),
                    actionRules, technologyRules, agendaRules, industryRules);
            }
            catch (RuleDataException error)
            {
                throw new RuleDataException(error.Issues.Select(issue =>
                {
                    var assets = references.Where(reference => issue.StartsWith(reference.Field, StringComparison.Ordinal))
                        .Select(reference => reference.Asset).Distinct(StringComparer.Ordinal);
                    return $"{name}: {issue} [{string.Join(", ", assets.DefaultIfEmpty(name))}]";
                }));
            }
        }

        private static T[] Read<TAsset, T>(TAsset[] assets, Func<TAsset, T> convert, Func<T, string> key,
            string field, List<(string Field, string Asset)> references) where TAsset : ScriptableObject
        {
            if (assets == null)
                return null;

            var rules = new T[assets.Length];
            for (int i = 0; i < assets.Length; i++)
            {
                var asset = assets[i];
                if (asset == null)
                    continue;
                rules[i] = convert(asset);
                references.Add(($"{field}[{key(rules[i])}]", asset.name));
            }
            return rules;
        }
    }
}
