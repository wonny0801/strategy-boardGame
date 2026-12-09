using System;
using StrategyBoardGame.Domain;
using UnityEngine;

namespace StrategyBoardGame.Infrastructure
{
    [Serializable]
    internal struct CostData
    {
        [SerializeField, Tooltip("Gold (G).")] private int gold;
        [SerializeField, Tooltip("Oil (O).")] private int oil;
        [SerializeField, Tooltip("Influence points.")] private int influence;

        internal Cost ToRule() => new Cost(gold, oil, influence);
    }

    [Serializable]
    internal struct EffectData
    {
        [SerializeField] private EffectKind kind;
        [SerializeField, Tooltip("Nonnegative value in the units of Kind. Technology choice uses a tier number.")] private int amount;
        [SerializeField] private EffectTarget target;
        [SerializeField] private EffectTiming timing;

        internal Effect ToRule() => new Effect(kind, amount, target, timing);
    }

    [Serializable]
    internal struct StartingValuesData
    {
        [SerializeField] private int gold;
        [SerializeField] private int oil;
        [SerializeField] private int goldProduction;
        [SerializeField] private int oilProduction;
        [SerializeField] private int support;
        [SerializeField] private int military;
        [SerializeField] private int research;
        [SerializeField] private int industry;
        [SerializeField] private int victoryPoints;
        [SerializeField] private int influence;
        [SerializeField] private int workers;

        internal StartingValues ToRule() => new StartingValues(gold, oil, goldProduction, oilProduction, support, military, research, industry, victoryPoints, influence, workers);
    }

    [Serializable]
    internal struct TrackBoundsData
    {
        [SerializeField] private int minimumSupport;
        [SerializeField] private int maximumSupport;
        [SerializeField] private int minimumResearch;
        [SerializeField] private int maximumResearch;
        [SerializeField] private int minimumIndustry;
        [SerializeField] private int maximumIndustry;

        internal TrackBounds ToRule() => new TrackBounds(minimumSupport, maximumSupport, minimumResearch, maximumResearch, minimumIndustry, maximumIndustry);
    }

    [Serializable]
    internal struct ExchangeRulesData
    {
        [SerializeField] private int initialFundGold;
        [SerializeField] private int roundFundGold;
        [SerializeField, Tooltip("Gold per oil, also used for military maintenance shortfalls.")] private int oilPriceGold;
        [SerializeField, Tooltip("Gold per influence.")] private int influencePriceGold;
        [SerializeField, Tooltip("Percent of eligible gold spending credited to the exchange fund.")] private int fundPercent;

        internal ExchangeRules ToRule() => new ExchangeRules(initialFundGold, roundFundGold, oilPriceGold, influencePriceGold, fundPercent);
    }

    [Serializable]
    internal struct PoliticsRulesData
    {
        [SerializeField, Tooltip("Minimum support (%) for regular gold production.")] private int normalSupportThreshold;
        [SerializeField, Tooltip("Minimum support (%) for other gold gains.")] private int nonRiotSupportThreshold;
        [SerializeField, Tooltip("Natural support loss in percentage points.")] private int supportLoss;
        [SerializeField, Tooltip("Support percentage points per influence at agenda start.")] private int supportPerInfluence;
        [SerializeField] private int chairVictoryPoints;

        internal PoliticsRules ToRule() => new PoliticsRules(normalSupportThreshold, nonRiotSupportThreshold, supportLoss, supportPerInfluence, chairVictoryPoints);
    }

    [Serializable]
    internal struct MilitaryRulesData
    {
        [SerializeField, Tooltip("Military points per oil maintenance interval.")] private int maintenanceInterval;
        [SerializeField, Tooltip("Number of maintenance intervals exempt before technology reductions.")] private int exemptIntervals;

        internal MilitaryRules ToRule() => new MilitaryRules(maintenanceInterval, exemptIntervals);
    }

    [Serializable]
    internal struct RankAwardData
    {
        [SerializeField] private int firstRound;
        [SerializeField] private int lastRound;
        [SerializeField] private int firstPlace;
        [SerializeField] private int secondPlace;

        internal RankAward ToRule() => new RankAward(firstRound, lastRound, firstPlace, secondPlace);
    }

    [Serializable]
    internal struct ResearchRewardData
    {
        [SerializeField] private int position;
        [SerializeField] private EffectData effect;

        internal ResearchReward ToRule() => new ResearchReward(position, effect.ToRule());
    }

    [Serializable]
    internal struct SpecialRuleData
    {
        [SerializeField] private SpecialKind kind;
        [SerializeField, Tooltip("Fixed activation cost. S02 calculates maintenance separately.")] private CostData fixedCost;
        [SerializeField, Tooltip("Military points required for declaration. Unused for exchange acquisition.")] private int minimumMilitary;
        [SerializeField] private SpecialCondition condition;
        [SerializeField] private SpecialPayment payment;
        [SerializeField, Tooltip("Activation outcome. Acquire Exchange uses Amount for immediate VP.")] private EffectData effect;

        internal SpecialRule ToRule() => new SpecialRule(kind, fixedCost.ToRule(), minimumMilitary, condition, payment, effect.ToRule());
    }
}
