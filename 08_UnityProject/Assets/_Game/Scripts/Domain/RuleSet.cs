using System;
using System.Collections.Generic;
using System.Linq;

namespace StrategyBoardGame.Domain
{
    public sealed class RuleSet
    {
        public const int HashSchemaVersion = 1;
        public string ContentHash { get; }
        public string Id { get; }
        public string Version { get; }
        public int CountryCount { get; }
        public int Rounds { get; }
        public StartingValues Starting { get; }
        public TrackBounds Bounds { get; }
        public ExchangeRules Exchange { get; }
        public PoliticsRules Politics { get; }
        public MilitaryRules Military { get; }
        public int FinalResearchVictoryPointsPerSpace { get; }
        public IReadOnlyList<ResearchReward> ResearchRewards { get; }
        public IReadOnlyList<RankAward> RankAwards { get; }
        public IReadOnlyList<ActionRule> Actions { get; }
        public IReadOnlyList<TechnologyRule> Technologies { get; }
        public IReadOnlyList<AgendaRule> Agendas { get; }
        public IReadOnlyList<IndustryRule> Industries { get; }

        private RuleSet(string id, string version, int countryCount, int rounds, StartingValues starting, TrackBounds bounds, ExchangeRules exchange, PoliticsRules politics, MilitaryRules military, int finalResearchVictoryPointsPerSpace, IEnumerable<ResearchReward> researchRewards, IEnumerable<RankAward> rankAwards, IEnumerable<ActionRule> actions, IEnumerable<TechnologyRule> technologies, IEnumerable<AgendaRule> agendas, IEnumerable<IndustryRule> industries)
        {
            Id = id;
            Version = version;
            CountryCount = countryCount;
            Rounds = rounds;
            Starting = starting;
            Bounds = bounds;
            Exchange = exchange;
            Politics = politics;
            Military = military;
            FinalResearchVictoryPointsPerSpace = finalResearchVictoryPointsPerSpace;
            ResearchRewards = Copy(researchRewards?.OrderBy(item => item.Position));
            RankAwards = Copy(rankAwards?.OrderBy(item => item.FirstRound));
            Actions = SortDefinitions(actions, item => item.Id, StringComparer.Ordinal);
            Technologies = SortDefinitions(technologies, item => item.Id, StringComparer.Ordinal);
            Agendas = SortDefinitions(agendas, item => item.Id, StringComparer.Ordinal);
            Industries = SortDefinitions(industries, item => item.Stage);
            RuleSetValidator.Validate(this);
            ContentHash = RuleSetHash.Compute(this);
        }

        public static RuleSet Create(string id, string version, int countryCount, int rounds, StartingValues starting, TrackBounds bounds, ExchangeRules exchange, PoliticsRules politics, MilitaryRules military, int finalResearchVictoryPointsPerSpace, IEnumerable<ResearchReward> researchRewards, IEnumerable<RankAward> rankAwards, IEnumerable<ActionRule> actions, IEnumerable<TechnologyRule> technologies, IEnumerable<AgendaRule> agendas, IEnumerable<IndustryRule> industries)
        {
            return new RuleSet(id, version, countryCount, rounds, starting, bounds, exchange, politics, military, finalResearchVictoryPointsPerSpace, researchRewards, rankAwards, actions, technologies, agendas, industries);
        }

        private static IReadOnlyList<T> SortDefinitions<T, TKey>(IEnumerable<T> input,
            Func<T, TKey> key, IComparer<TKey> comparer = null) where T : class
        {
            if (input == null)
                return null;

            var copy = input.ToArray();
            return Array.AsReadOnly(copy.Any(item => item == null) ? copy : copy.OrderBy(key, comparer).ToArray());
        }

        internal static IReadOnlyList<T> Copy<T>(IEnumerable<T> input)
        {
            return input == null ? null : Array.AsReadOnly(input.ToArray());
        }
    }

    public sealed class RuleDataException : Exception
    {
        public IReadOnlyList<string> Issues { get; }

        public RuleDataException(IEnumerable<string> issues) : base(string.Join(Environment.NewLine, issues))
        {
            Issues = RuleSet.Copy(issues);
        }
    }
}
