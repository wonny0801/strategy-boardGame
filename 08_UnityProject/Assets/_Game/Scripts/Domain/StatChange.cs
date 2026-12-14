namespace StrategyBoardGame.Domain
{
    public enum PlayerStat
    {
        Gold, Oil, Influence, GoldProduction, OilProduction, Support, Military,
        Research, Industry, Workers, VictoryPoints
    }

    public readonly struct StatChange
    {
        public readonly string Country;
        public readonly PlayerStat Stat;
        public readonly int Delta;
        public readonly int? TrackPosition;

        internal StatChange(string country, PlayerStat stat, int before, int after)
        {
            Country = country;
            Stat = stat;
            Delta = after - before;
            TrackPosition = stat is PlayerStat.Research or PlayerStat.Industry ? after : null;
        }
    }
}
