using System;
using System.Collections.Generic;
using System.Linq;

namespace StrategyBoardGame.Domain
{
    public enum VictoryKind { Military, Normal }

    public sealed class MatchResult
    {
        public VictoryKind Kind { get; }
        public IReadOnlyList<string> Ranking { get; }
        public string Winner => Ranking[0];

        internal MatchResult(VictoryKind kind, IEnumerable<string> ranking)
        {
            Kind = kind;
            Ranking = Array.AsReadOnly(ranking.ToArray());
        }
    }

    public readonly struct MilitaryMaintenance
    {
        public int RequiredOil { get; }
        public int OilSpent { get; }
        public int OilCoveredByGold { get; }
        public int GoldSpent { get; }
        public int FundAdded { get; }
        public int MilitaryAfter { get; }
        public long GoldForFullPayment { get; }
        public bool IsFullyPaid => OilSpent + OilCoveredByGold == RequiredOil;

        internal MilitaryMaintenance(int requiredOil, int oilSpent, int oilCoveredByGold, int price,
            int fundPerUnit, int militaryAfter)
        {
            RequiredOil = requiredOil;
            OilSpent = oilSpent;
            OilCoveredByGold = oilCoveredByGold;
            GoldSpent = checked(oilCoveredByGold * price);
            FundAdded = checked(oilCoveredByGold * fundPerUnit);
            MilitaryAfter = militaryAfter;
            GoldForFullPayment = (long)(requiredOil - oilSpent) * price;
        }
    }

    internal sealed partial class GameState
    {
        internal string ExchangeOwner;
        internal bool MilitaryVictoryPending;
        internal MatchResult Result;

        internal MilitaryMaintenance QuoteMilitaryMaintenance(int seat, int? oilCoveredByGold = null)
        {
            var player = Players[seat];
            int interval = Rules.Military.MaintenanceInterval;
            int discount = Tiles["T3-03"] == player.Id
                ? Rules.Technologies.Single(tile => tile.Id == "T3-03").Effects.Single().Amount : 0;
            long brackets = ((long)player.Military + interval - 1) / interval;
            long exempt = (long)Rules.Military.ExemptIntervals + discount;
            int required = (int)Math.Max(0, brackets - exempt);
            int oil = Math.Min(required, player.Oil);
            int price = Rules.Exchange.OilPriceGold;
            int maximum = Math.Min(required - oil, player.Gold / price);
            if (Phase == MatchPhase.MilitaryMaintenance) maximum = LimitByFundCapacity(maximum, price);
            int covered = oilCoveredByGold ?? maximum;
            if (covered < 0 || covered > maximum)
                throw new InvalidOperationException("InvalidMaintenancePayment");

            int military = oil + covered == required ? player.Military
                : (int)Math.Min(player.Military, interval * (oil + (long)covered + exempt));
            return new MilitaryMaintenance(required, oil, covered, price, (int)UnitContribution(price), military);
        }

        internal void SettleMilitaryMaintenance(int seat, int oilCoveredByGold)
        {
            if (Phase == MatchPhase.Ended || MilitaryVictoryPending)
                throw new InvalidOperationException("MaintenanceUnavailable");
            ApplyMilitaryMaintenance(seat, QuoteMilitaryMaintenance(seat, oilCoveredByGold));
        }

        private void ApplyMilitaryMaintenance(int seat, MilitaryMaintenance payment)
        {
            int nextFund = checked(Fund + payment.FundAdded);
            var player = Players[seat];
            player.Oil -= payment.OilSpent;
            player.Gold -= payment.GoldSpent;
            player.Military = payment.MilitaryAfter;
            Fund = nextFund;
        }

        private long RivalMilitary(int seat) => Players.Where((player, index) => index != seat)
            .Sum(player => (long)player.Military);

        internal long DeclarationMilitaryShortfall(int seat)
        {
            var rule = Rules.Actions.Single(action => action.Special.Kind == SpecialKind.WorldWarDeclaration);
            return Math.Max(0, Math.Max(rule.Special.MinimumMilitary, RivalMilitary(seat) + 1)
                - Players[seat].Military);
        }

        internal string SpecialFailure(string id, out MilitaryMaintenance maintenance)
        {
            maintenance = default;
            if (Phase != MatchPhase.Development || Actor < 0 || ChoiceTier != 0 || MilitaryVictoryPending)
                return "Special action unavailable";
            var action = Rules.Actions.FirstOrDefault(item => item.Id == id && item.Occupancy == Occupancy.Reservation);
            if (action == null) return "Unknown special action";
            var player = Players[Actor];
            if (action.Special.Kind == SpecialKind.WorldWarDeclaration)
                maintenance = QuoteMilitaryMaintenance(Actor);
            if (action.Special.Kind == SpecialKind.ExchangeAcquisition && ExchangeOwner != null)
                return "Exchange already owned";
            if (Slots[id] != player.Id) return "Reserve this action first";

            if (action.Special.Kind == SpecialKind.ExchangeAcquisition)
            {
                var cost = action.Special.FixedCost;
                if (player.Gold < cost.Gold || player.Oil < cost.Oil || player.Influence < cost.Influence)
                    return "Insufficient acquisition resources";
                if (player.Points.Values.Sum(value => (long)value) + action.Special.Effect.Amount > int.MaxValue)
                    return "ArithmeticOverflow";
                return null;
            }

            if (player.Military < action.Special.MinimumMilitary)
                return $"Requires {action.Special.MinimumMilitary} military";
            if (player.Military <= RivalMilitary(Actor))
                return "Military must exceed all rivals combined";
            if (!maintenance.IsFullyPaid) return "Full maintenance required";
            return (long)Fund + maintenance.FundAdded > int.MaxValue ? "ArithmeticOverflow" : null;
        }

        internal void ActivateSpecial(string id)
        {
            var failure = SpecialFailure(id, out var maintenance);
            if (failure != null) throw new InvalidOperationException(failure);
            var action = Rules.Actions.Single(item => item.Id == id);
            if (action.Special.Kind == SpecialKind.WorldWarDeclaration)
            {
                ApplyMilitaryMaintenance(Actor, maintenance);
                MilitaryVictoryPending = true;
                return;
            }

            var player = Players[Actor];
            var cost = action.Special.FixedCost;
            player.Points.Add(id, action.Special.Effect.Amount);
            player.Gold -= cost.Gold;
            player.Oil -= cost.Oil;
            player.Influence -= cost.Influence;
            ExchangeOwner = player.Id;
            Slots[id] = null;
        }

        internal string ExchangeFundRecipient()
        {
            if (ExchangeOwner != null) return ExchangeOwner;
            int highest = Players.Max(player => player.Military);
            if (highest == 0) return null;
            var leaders = Players.Where(player => player.Military == highest).ToArray();
            return leaders.Length == 1 ? leaders[0].Id : null;
        }

        private bool MayTakeDevelopmentTurn(int seat)
        {
            var player = Players[seat];
            return player.Workers > 0 || Slots["S01"] == player.Id || Slots["S02"] == player.Id;
        }

        private void ConfirmMilitaryVictory()
        {
            int winner = Actor;
            var ranks = Order.Where(seat => seat != winner)
                .OrderByDescending(seat => Players[seat].Military)
                .ThenByDescending(seat => Array.IndexOf(Order, seat))
                .Prepend(winner)
                .Select(seat => Players[seat].Id);
            MilitaryVictoryPending = false;
            EndMatch(VictoryKind.Military, ranks);
        }
    }
}
