using System;
using System.Collections.Generic;
using System.Linq;
using System.Runtime.CompilerServices;

[assembly: InternalsVisibleTo("StrategyBoardGame.Application")]
[assembly: InternalsVisibleTo("StrategyBoardGame.Tests.EditMode")]

namespace StrategyBoardGame.Domain
{
    public enum MatchPhase { OrderSelection, Development, AgendaBoundary, Ended, AgendaVoting, AgendaResearch, Industry, MilitaryMaintenance }

    internal sealed class PlayerState
    {
        internal string Id;
        internal int BaseWorkers;
        internal List<StatChange> Changes;
        private int gold, oil, influence, goldProduction, oilProduction, support, military, research, industry, availableBase, temporaryWorkers;
        internal int Gold { get => gold; set => Set(ref gold, value, PlayerStat.Gold); }
        internal int Oil { get => oil; set => Set(ref oil, value, PlayerStat.Oil); }
        internal int Influence { get => influence; set => Set(ref influence, value, PlayerStat.Influence); }
        internal int GoldProduction { get => goldProduction; set => Set(ref goldProduction, value, PlayerStat.GoldProduction); }
        internal int OilProduction { get => oilProduction; set => Set(ref oilProduction, value, PlayerStat.OilProduction); }
        internal int Support { get => support; set => Set(ref support, value, PlayerStat.Support); }
        internal int Military { get => military; set => Set(ref military, value, PlayerStat.Military); }
        internal int Research { get => research; set => Set(ref research, value, PlayerStat.Research); }
        internal int Industry { get => industry; set => Set(ref industry, value, PlayerStat.Industry); }
        internal int AvailableBase { get => availableBase; set => Set(ref availableBase, value, PlayerStat.Workers); }
        internal int TemporaryWorkers { get => temporaryWorkers; set => Set(ref temporaryWorkers, value, PlayerStat.Workers); }

        private void Set(ref int field, int value, PlayerStat stat)
        {
            if (field != value) Changes?.Add(new StatChange(Id, stat, field, value));
            field = value;
        }

        internal void Award(string source, int amount)
        {
            Points.Add(source, amount);
            RecordPoints(amount);
        }

        internal void RecordPoints(int amount)
        {
            if (amount != 0) Changes?.Add(new StatChange(Id, PlayerStat.VictoryPoints, 0, amount));
        }
        internal bool IndustryAdvancedThisRound;
        internal int Workers => checked(AvailableBase + TemporaryWorkers);
        internal Dictionary<string, int> Points = new();
        internal HashSet<int> Claimed = new();

        internal PlayerState Copy()
        {
            var copy = (PlayerState)MemberwiseClone();
            copy.Changes = null;
            copy.Points = new Dictionary<string, int>(Points);
            copy.Claimed = new HashSet<int>(Claimed);
            return copy;
        }
    }

    internal sealed partial class GameState
    {
        internal readonly RuleSet Rules;
        internal PlayerState[] Players;
        internal int[] Priority, Order;
        internal string[] Deck;
        internal ulong RandomState;
        internal Dictionary<string, string> Slots, Tiles;
        internal int Fund, Actor, PriorityIndex;
        internal int Round = 1;
        internal MatchPhase Phase;
        internal bool Placed;

        internal GameState(RuleSet rules, IEnumerable<string> seats, ulong seed)
        {
            Rules = rules ?? throw new ArgumentNullException(nameof(rules));
            var ids = seats?.ToArray();
            if (ids == null || ids.Length != rules.CountryCount || ids.Any(string.IsNullOrWhiteSpace) ||
                ids.Distinct(StringComparer.Ordinal).Count() != ids.Length)
                throw new ArgumentException("Four distinct seat IDs are required.", nameof(seats));
            var start = rules.Starting;
            if (start.Research != 0 || start.Industry != 0)
                throw new ArgumentException("Nonzero initial research or industry requires ownership history.");
            Players = ids.Select(id => new PlayerState { Id = id, Gold = start.Gold, Oil = start.Oil,
                Influence = start.Influence, GoldProduction = start.GoldProduction, OilProduction = start.OilProduction,
                Support = start.Support, Military = start.Military, Industry = start.Industry, Research = start.Research,
                BaseWorkers = start.Workers, Points = new Dictionary<string,int> { ["Starting"] = start.VictoryPoints } }).ToArray();
            Slots = rules.Actions.ToDictionary(rule => rule.Id, rule => (string)null);
            Tiles = rules.Technologies.ToDictionary(rule => rule.Id, rule => (string)null);
            Fund = rules.Exchange.InitialFundGold;
            RandomState = seed;
            Deck = rules.Agendas.Select(card => card.Id).ToArray();
            Shuffle(Deck);
            Priority = Enumerable.Range(0, Players.Length).ToArray();
            Shuffle(Priority);
            Order = Enumerable.Repeat(-1, Players.Length).ToArray();
            Actor = Priority[0];
        }

        // SplitMix64 v1. All UInt64 seeds are valid. Rejection sampling removes modulo bias.
        private ulong Next()
        {
            unchecked
            {
                ulong value = RandomState += 0x9e3779b97f4a7c15UL;
                value = (value ^ (value >> 30)) * 0xbf58476d1ce4e5b9UL;
                value = (value ^ (value >> 27)) * 0x94d049bb133111ebUL;
                return value ^ (value >> 31);
            }
        }

        private void Shuffle<T>(T[] values)
        {
            for (int i = values.Length - 1; i > 0; i--)
            {
                ulong bound = (ulong)i + 1;
                ulong threshold = unchecked(0UL - bound) % bound;
                ulong sample;
                do { sample = Next(); } while (sample < threshold);
                int j = (int)(sample % bound);
                (values[i], values[j]) = (values[j], values[i]);
            }
        }

        internal GameState Copy()
        {
            var copy = (GameState)MemberwiseClone();
            copy.Players = Players.Select(p => p.Copy()).ToArray();
            copy.Priority = (int[])Priority.Clone();
            copy.Order = (int[])Order.Clone();
            copy.Deck = (string[])Deck.Clone();
            copy.Slots = new Dictionary<string,string>(Slots);
            copy.Tiles = new Dictionary<string,string>(Tiles);
            copy.Frames = new List<EffectFrame>(Frames);
            copy.Votes = new List<(int Seat, VoteSide Side, int Amount)>(Votes);
            return copy;
        }

        internal void SelectOrder(int number)
        {
            if (Phase != MatchPhase.OrderSelection || number < 1 || number > Order.Length ||
                (Order[number - 1] >= 0 && Order[number - 1] != Actor))
                throw new InvalidOperationException("OrderUnavailable");
            int previous = Array.IndexOf(Order, Actor);
            if (previous >= 0) Order[previous] = -1;
            Order[number - 1] = Actor;
        }

        internal void Confirm()
        {
            if (Phase == MatchPhase.AgendaVoting) { ConfirmVote(); return; }
            if (Phase == MatchPhase.AgendaResearch) { ConfirmMandatoryResearch(); return; }
            if (Phase == MatchPhase.Industry) { ConfirmIndustry(); return; }
            if (Phase == MatchPhase.MilitaryMaintenance) { ConfirmMaintenance(); return; }
            if (Phase == MatchPhase.Development)
            {
                if (ChoiceTier != 0) throw new InvalidOperationException("TechnologyRequired");
                if (MilitaryVictoryPending)
                {
                    ConfirmMilitaryVictory();
                    return;
                }
                if (!Placed && Players[Actor].Workers > 0)
                    throw new InvalidOperationException("PlacementRequired");
                Placed = false;
                if (!Players.Any(p => p.Workers > 0))
                {
                    Phase = MatchPhase.AgendaBoundary;
                    Actor = -1;
                    return;
                }

                int current = Array.IndexOf(Order, Actor);
                for (int step = 1; step <= Order.Length; step++)
                {
                    int candidate = Order[(current + step) % Order.Length];
                    if (!MayTakeDevelopmentTurn(candidate)) continue;
                    Actor = candidate;
                    return;
                }
                throw new InvalidOperationException("MissingDevelopmentActor");
            }
            if (Phase != MatchPhase.OrderSelection || !Order.Contains(Actor))
                throw new InvalidOperationException("OrderRequired");
            if (++PriorityIndex < Players.Length)
            {
                Actor = Priority[PriorityIndex];
                return;
            }
            PrepareDevelopment();
        }
    }
}
