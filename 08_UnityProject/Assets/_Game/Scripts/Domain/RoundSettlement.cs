using System;
using System.Collections.Generic;
using System.Linq;

namespace StrategyBoardGame.Domain
{
    // Offsets refer to the same ordered StatChange list as the confirmed command.
    // A single confirmation can settle several countries or skip the payment prompt entirely.
    public sealed class RoundReport
    {
        internal RoundReport(int round) => Round = round;
        public int Round { get; }
        public int? ProductionEnd { get; internal set; }
        public int? RankStart { get; internal set; }
        public int CleanupStart { get; internal set; }
        public int CleanupEnd { get; internal set; }
        public int FundDue { get; internal set; }
        public string Recipient { get; internal set; }
        public int Paid { get; internal set; }
        private readonly List<(string Country, MilitaryMaintenance Payment)> payments = new();
        public IReadOnlyList<(string Country, MilitaryMaintenance Payment)> Payments => payments.AsReadOnly();
        internal void Record(string country, MilitaryMaintenance payment) => payments.Add((country, payment));
    }

    internal sealed partial class GameState
    {
        internal RoundReport Report;
        private int ChangeCount => Players[0].Changes.Count;
        internal int MaintenanceCoverage { get; private set; }
        private int maintenanceIndex;

        internal void SelectMaintenanceCoverage(int amount)
        {
            if (Phase != MatchPhase.MilitaryMaintenance) throw new InvalidOperationException("WrongPhase");
            _ = QuoteMilitaryMaintenance(Actor, amount);
            MaintenanceCoverage = amount;
        }

        private void ConfirmMaintenance()
        {
            SettleMilitaryMaintenance(Actor, MaintenanceCoverage);
            maintenanceIndex++;
            AdvanceMaintenance();
        }

        private void AdvanceMaintenance()
        {
            MaintenanceCoverage = 0;
            while (maintenanceIndex < Order.Length)
            {
                Actor = Order[maintenanceIndex];
                if (QuoteMilitaryMaintenance(Actor).OilCoveredByGold > 0) return;

                SettleMilitaryMaintenance(Actor, 0);
                maintenanceIndex++;
            }

            if (Report != null) Report.RankStart = ChangeCount;
            AwardMilitaryRankPoints();
            PayExchangeFund();
            if (Report != null) Report.CleanupStart = ChangeCount;
            ClearRoundState();
            if (Report != null) Report.CleanupEnd = ChangeCount;

            if (Round == Rules.Rounds)
            {
                foreach (var player in Players)
                    AddVictoryPoints(player, "Final research", checked(player.Research * Rules.FinalResearchVictoryPointsPerSpace));

                var ranking = Order.Reverse().OrderByDescending(seat => VictoryPoints(Players[seat]))
                    .Select(seat => Players[seat].Id);
                EndMatch(VictoryKind.Normal, ranking);
                return;
            }

            // Stable ordering preserves reverse action order within each VP tie.
            Priority = Order.Reverse().OrderBy(seat => VictoryPoints(Players[seat])).ToArray();
            Array.Fill(Order, -1);
            PriorityIndex = 0;
            Actor = Priority[0];
            Round++;
            Phase = MatchPhase.OrderSelection;
        }

        private void AwardMilitaryRankPoints()
        {
            var award = Rules.RankAwards.Single(item => item.FirstRound <= Round && Round <= item.LastRound);
            var groups = Players.Where(player => player.Military > 0).OrderByDescending(player => player.Military)
                .GroupBy(player => player.Military);
            int position = 0;
            foreach (var group in groups)
            {
                int count = group.Count();
                int share = award.SharedPoints(position, count);
                if (share > 0)
                {
                    foreach (var player in group)
                        AddVictoryPoints(player, "Military rank", share);
                }
                position += count;
            }
        }

        private void PayExchangeFund()
        {
            string recipient = ExchangeFundRecipient();
            if (Report != null)
            {
                Report.FundDue = Fund;
                Report.Recipient = recipient;
            }
            if (recipient == null) return;

            var beneficiary = Players.Single(player => player.Id == recipient);
            int before = beneficiary.Gold;
            Apply(beneficiary,
                new Effect(EffectKind.Gold, Fund, EffectTarget.ActingCountry, EffectTiming.RoundSettlement), false);
            if (Report != null) Report.Paid = beneficiary.Gold - before;
            Fund = 0;
        }

        private void ClearRoundState()
        {
            var reduction = Rules.Technologies.Single(tile => tile.Id == "T1-03").Effects.Single().Amount;
            foreach (var player in Players)
            {
                int loss = Rules.Politics.SupportLoss - (Tiles["T1-03"] == player.Id ? reduction : 0);
                player.Support = Math.Max(Rules.Bounds.MinimumSupport, player.Support - loss);
                player.AvailableBase = 0;
                player.TemporaryWorkers = 0;
                player.Influence = 0;
                player.IndustryAdvancedThisRound = false;
            }
            foreach (string slot in Rules.Actions.Select(action => action.Id))
                Slots[slot] = null;

            Chair = -1;
            Agenda = null;
            PendingVote = null;
            PendingVoteAmount = 0;
            Votes.Clear();
            Outcome = null;
            IndustryGoldDiscount = 0;
            agendaResearchIndex = 0;
            agendaResearchAdvance = 0;
            industryPassed = false;
            Placed = false;
            Frames.Clear();
            ChoiceTier = 0;
            ChoiceId = Guid.Empty;
            maintenanceIndex = 0;
        }

        private void PrepareDevelopment()
        {
            int extraWorkers = Rules.Technologies.Single(tile => tile.Id == "T3-02").Effects.Single().Amount;
            checked
            {
                foreach (var player in Players)
                {
                    player.BaseWorkers = Rules.Starting.Workers;
                    if (Round > 1 && Tiles["T3-02"] == player.Id) player.BaseWorkers += extraWorkers;
                    player.AvailableBase = player.BaseWorkers;
                    if (player.Support >= Rules.Politics.NormalSupportThreshold) player.Gold += player.GoldProduction;
                    player.Oil += player.OilProduction;
                }
                Fund += Rules.Exchange.RoundFundGold;
            }

            if (Report != null) Report.ProductionEnd = ChangeCount;
            int first = Array.FindIndex(Order, seat => Players[seat].Workers > 0);
            Actor = first < 0 ? -1 : Order[first];
            Phase = first < 0 ? MatchPhase.AgendaBoundary : MatchPhase.Development;
        }

        private static int VictoryPoints(PlayerState player) => player.Points.Values.Sum();

        private static void AddVictoryPoints(PlayerState player, string source, int points)
        {
            _ = checked(VictoryPoints(player) + points);
            player.Points.TryGetValue(source, out int previous);
            player.Points[source] = checked(previous + points);
            player.RecordPoints(points);
        }

        private void EndMatch(VictoryKind kind, IEnumerable<string> ranking)
        {
            Result = new MatchResult(kind, ranking);
            Fund = 0;
            Phase = MatchPhase.Ended;
            Actor = -1;
        }
    }
}
