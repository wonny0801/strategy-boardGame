using System.Collections.Generic;

namespace StrategyBoardGame.Domain
{
    public enum Occupancy { Exclusive = 1, Reservation, Unlimited }
    public enum EffectTarget { ActingCountry = 1, AllCountries, YesVoters, NoVoters, Chair }
    public enum EffectTiming { Immediate = 1, OnAcquisition, RoundSettlement, Industry, AgendaStart,
        SubsequentActionSlot, NextRoundPreparation, MaintenanceAndDeclaration, AgendaResolution, CurrentRoundIndustry }
    public enum EffectKind
    {
        Gold = 1, Oil, GoldProduction, OilProduction, Support, Influence, Military, ResearchAdvance,
        TemporaryWorkers, VictoryPoints, ReduceNaturalSupportLoss, ReduceIndustryGoldCost,
        AgendaInfluence, ActionMilitaryBonus, RoundWorkers, ReduceMilitaryOilCost,
        ForceGoldLoss, ForceOilLoss, ForceSupportLoss, ChooseTechnology, AcquireFinalTechnology,
        AcquireExchange, DeclareVictory, ReserveExchange, ReserveDeclaration
    }
    public enum SpecialKind { None, ExchangeAcquisition, WorldWarDeclaration }
    public enum SpecialCondition { None, ReservedAndUnownedExchange, ReservedAndStrictMilitaryMajority }
    public enum SpecialPayment { None, FixedResourcesWithoutFund, FullMaintenanceOilFirstThenGold }

    public readonly struct Cost
    {
        public int Gold { get; }
        public int Oil { get; }
        public int Influence { get; }

        public Cost(int gold, int oil, int influence)
        {
            Gold = gold;
            Oil = oil;
            Influence = influence;
        }
    }

    public readonly struct Effect
    {
        public EffectKind Kind { get; }
        public int Amount { get; }
        public EffectTarget Target { get; }
        public EffectTiming Timing { get; }

        public Effect(EffectKind kind, int amount, EffectTarget target, EffectTiming timing)
        {
            Kind = kind;
            Amount = amount;
            Target = target;
            Timing = timing;
        }
    }

    public readonly struct StartingValues
    {
        public int Gold { get; }
        public int Oil { get; }
        public int GoldProduction { get; }
        public int OilProduction { get; }
        public int Support { get; }
        public int Military { get; }
        public int Research { get; }
        public int Industry { get; }
        public int VictoryPoints { get; }
        public int Influence { get; }
        public int Workers { get; }

        public StartingValues(int gold, int oil, int goldProduction, int oilProduction, int support, int military, int research, int industry, int victoryPoints, int influence, int workers)
        {
            Gold = gold;
            Oil = oil;
            GoldProduction = goldProduction;
            OilProduction = oilProduction;
            Support = support;
            Military = military;
            Research = research;
            Industry = industry;
            VictoryPoints = victoryPoints;
            Influence = influence;
            Workers = workers;
        }
    }

    public readonly struct TrackBounds
    {
        public int MinimumSupport { get; }
        public int MaximumSupport { get; }
        public int MinimumResearch { get; }
        public int MaximumResearch { get; }
        public int MinimumIndustry { get; }
        public int MaximumIndustry { get; }

        public TrackBounds(int minimumSupport, int maximumSupport, int minimumResearch, int maximumResearch, int minimumIndustry, int maximumIndustry)
        {
            MinimumSupport = minimumSupport;
            MaximumSupport = maximumSupport;
            MinimumResearch = minimumResearch;
            MaximumResearch = maximumResearch;
            MinimumIndustry = minimumIndustry;
            MaximumIndustry = maximumIndustry;
        }
    }

    public readonly struct ExchangeRules
    {
        public int InitialFundGold { get; }
        public int RoundFundGold { get; }
        public int OilPriceGold { get; }
        public int InfluencePriceGold { get; }
        public int FundPercent { get; }

        public ExchangeRules(int initialFundGold, int roundFundGold, int oilPriceGold, int influencePriceGold, int fundPercent)
        {
            InitialFundGold = initialFundGold;
            RoundFundGold = roundFundGold;
            OilPriceGold = oilPriceGold;
            InfluencePriceGold = influencePriceGold;
            FundPercent = fundPercent;
        }
    }

    public readonly struct PoliticsRules
    {
        public int NormalSupportThreshold { get; }
        public int NonRiotSupportThreshold { get; }
        public int SupportLoss { get; }
        public int SupportPerInfluence { get; }
        public int ChairVictoryPoints { get; }

        public PoliticsRules(int normalSupportThreshold, int nonRiotSupportThreshold, int supportLoss, int supportPerInfluence, int chairVictoryPoints)
        {
            NormalSupportThreshold = normalSupportThreshold;
            NonRiotSupportThreshold = nonRiotSupportThreshold;
            SupportLoss = supportLoss;
            SupportPerInfluence = supportPerInfluence;
            ChairVictoryPoints = chairVictoryPoints;
        }
    }

    public readonly struct MilitaryRules
    {
        public int MaintenanceInterval { get; }
        public int ExemptIntervals { get; }

        public int RequiredOil(int military, int discount)
        {
            long brackets = ((long)military + MaintenanceInterval - 1) / MaintenanceInterval;
            return (int)System.Math.Max(0, brackets - ExemptIntervals - discount);
        }

        public MilitaryRules(int maintenanceInterval, int exemptIntervals)
        {
            MaintenanceInterval = maintenanceInterval;
            ExemptIntervals = exemptIntervals;
        }
    }

    public readonly struct RankAward
    {
        public int FirstRound { get; }
        public int LastRound { get; }
        public int FirstPlace { get; }
        public int SecondPlace { get; }

        public int SharedPoints(int ahead, int tied)
        {
            if (ahead < 0 || tied < 1) throw new System.ArgumentOutOfRangeException();
            long points = (ahead == 0 ? (long)FirstPlace : 0) +
                (ahead <= 1 && ahead + (long)tied > 1 ? SecondPlace : 0);
            return (int)(points / tied);
        }

        public RankAward(int firstRound, int lastRound, int firstPlace, int secondPlace)
        {
            FirstRound = firstRound;
            LastRound = lastRound;
            FirstPlace = firstPlace;
            SecondPlace = secondPlace;
        }
    }

    public readonly struct ResearchReward
    {
        public int Position { get; }
        public Effect Effect { get; }

        public ResearchReward(int position, Effect effect)
        {
            Position = position;
            Effect = effect;
        }
    }

    public readonly struct SpecialRule
    {
        public SpecialKind Kind { get; }
        public Cost FixedCost { get; }
        public int MinimumMilitary { get; }
        public SpecialCondition Condition { get; }
        public SpecialPayment Payment { get; }
        public Effect Effect { get; }

        public SpecialRule(SpecialKind kind, Cost fixedCost, int minimumMilitary, SpecialCondition condition, SpecialPayment payment, Effect effect)
        {
            Kind = kind;
            FixedCost = fixedCost;
            MinimumMilitary = minimumMilitary;
            Condition = condition;
            Payment = payment;
            Effect = effect;
        }
    }

    public sealed class ActionRule
    {
        public string Id { get; }
        public int Workers { get; }
        public Cost PlacementCost { get; }
        public Occupancy Occupancy { get; }
        public IReadOnlyList<Effect> Effects { get; }
        public SpecialRule Special { get; }

        public ActionRule(string id, int workers, Cost placementCost, Occupancy occupancy, IEnumerable<Effect> effects, SpecialRule special)
        {
            Id = id;
            Workers = workers;
            PlacementCost = placementCost;
            Occupancy = occupancy;
            Effects = RuleSet.Copy(effects);
            Special = special;
        }
    }

    public sealed class TechnologyRule
    {
        public string Id { get; }
        public int Tier { get; }
        public IReadOnlyList<Effect> Effects { get; }

        public TechnologyRule(string id, int tier, IEnumerable<Effect> effects)
        {
            Id = id;
            Tier = tier;
            Effects = RuleSet.Copy(effects);
        }
    }

    public sealed class AgendaRule
    {
        public string Id { get; }
        public IReadOnlyList<Effect> YesEffects { get; }
        public IReadOnlyList<Effect> NoEffects { get; }

        public AgendaRule(string id, IEnumerable<Effect> yesEffects, IEnumerable<Effect> noEffects)
        {
            Id = id;
            YesEffects = RuleSet.Copy(yesEffects);
            NoEffects = RuleSet.Copy(noEffects);
        }
    }

    public sealed class IndustryRule
    {
        public int Stage { get; }
        public Cost Cost { get; }
        public IReadOnlyList<Effect> Rewards { get; }

        public IndustryRule(int stage, Cost cost, IEnumerable<Effect> rewards)
        {
            Stage = stage;
            Cost = cost;
            Rewards = RuleSet.Copy(rewards);
        }
    }
}
