namespace StrategyBoardGame.AI
{
    // Utility coefficients in approximate VP units. Rule values are supplied by the match.
    public sealed class AiWeights
    {
        public double Gold { get; }
        public double VictoryPoints { get; }
        public double Production { get; }
        public double Military { get; }
        public double Competition { get; }

        public AiWeights(double gold = 0.065, double victoryPoints = 1, double production = 0.78,
            double military = 1, double competition = 0.55)
        {
            Gold = gold;
            VictoryPoints = victoryPoints;
            Production = production;
            Military = military;
            Competition = competition;
        }

        internal const double LatePointsBonus = 0.65;
        internal const double LateTreasuryDiscount = 0.38;
        internal const double SurplusGold = 0.42;
        internal const double OilReservePremium = 1.20;
        internal const double SurplusOil = 0.35;
        internal const double IndustryInfluence = 0.68;
        internal const double SpareInfluence = 0.25;
        internal const double Worker = 2.8;
        internal const double WorkerEfficiency = 0.65;
        internal const double SupportPoint = 0.035;
        internal const double FinalSupport = 0.35;
        internal const double RiotRecovery = 2.8;
        internal const double UnreliableProduction = 0.45;
        internal const double FutureChair = 0.48;
        internal const double ResearchMilestone = 1.25;
        internal const double ResearchApproach = 0.24;
        internal const double DeferredChoice = 0.78;
        internal const double IndustryOpportunity = 1.25;
        internal const double LateTie = 1.65;
        internal const double EarlySlotCompetition = 0.70;
        internal const double ArmyCarryover = 0.04;
        internal const double Threat = 8;
        internal const double ThreatHorizon = 34;
        internal const double ThreatPreparation = 3;
        internal const double ExchangeFundForecast = 1.35;
        internal const double ExchangeReservationDiscount = 0.40;
        internal const double ExchangeRivalDenial = 1.8;
        internal const double FundAlreadyLikely = 0.35;
        internal const double MaintenanceCost = 0.56;
        internal const double VoteEffort = 0.08;
        internal const double RivalStandingGap = 20;
        internal const double NoVoteForecast = 0.30;
        internal const double OrdinaryVoteForecast = 0.50;
        internal const double ContestedVoteForecast = 0.20;
        internal const double PlanStep = 0.04;
    }
}
