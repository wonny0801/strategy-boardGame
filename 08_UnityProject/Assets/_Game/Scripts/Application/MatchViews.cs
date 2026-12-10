using System;
using System.Collections.Generic;
using System.Collections.ObjectModel;
using System.Linq;
using StrategyBoardGame.Domain;

namespace StrategyBoardGame.Application
{
    public sealed class PlayerView
    {
        public string Id { get; }
        public int Gold { get; }
        public int Oil { get; }
        public int GoldProduction { get; }
        public int OilProduction { get; }
        public int Support { get; }
        public int Influence { get; }
        public int Military { get; }
        public int Research { get; }
        public int Industry { get; }
        public int BaseWorkers { get; }
        public int TemporaryWorkers { get; }
        public int AvailableWorkers { get; }
        public IReadOnlyDictionary<string,int> VictoryPointsBySource { get; }
        public int VictoryPoints { get; }
        public IReadOnlyList<int> ClaimedResearchPositions { get; }
        internal PlayerView(PlayerState p)
        {
            Id = p.Id; Gold = p.Gold; Oil = p.Oil; GoldProduction = p.GoldProduction;
            OilProduction = p.OilProduction; Support = p.Support; Influence = p.Influence;
            Military = p.Military; Research = p.Research; Industry = p.Industry;
            BaseWorkers = p.BaseWorkers; TemporaryWorkers = p.TemporaryWorkers; AvailableWorkers = p.Workers;
            VictoryPointsBySource = new ReadOnlyDictionary<string,int>(new Dictionary<string,int>(p.Points));
            VictoryPoints = p.Points.Values.Sum();
            ClaimedResearchPositions = Array.AsReadOnly(p.Claimed.OrderBy(position => position).ToArray());
        }
    }

    public sealed class PublicSnapshot
    {
        public long Version { get; }
        public int Round => 1;
        public MatchPhase Phase { get; }
        public string Actor { get; }
        public int Fund { get; }
        public string ExchangeOwner { get; }
        public MatchResult Result { get; }
        public string RulesId { get; }
        public string RulesVersion { get; }
        public string RulesHash { get; }
        public IReadOnlyList<PlayerView> Seats { get; }
        public IReadOnlyList<string> Priority { get; }
        public IReadOnlyList<string> Order { get; }
        public IReadOnlyList<string> UnusedAgendaIds { get; }
        public IReadOnlyDictionary<string,string> Slots { get; }
        public IReadOnlyDictionary<string,string> Tiles { get; }
        internal PublicSnapshot(GameState state, long version)
        {
            Phase = state.Phase; Version = version; Fund = state.Fund;
            ExchangeOwner = state.ExchangeOwner; Result = state.Result;
            RulesId = state.Rules.Id; RulesVersion = state.Rules.Version; RulesHash = state.Rules.ContentHash;
            Actor = state.Actor < 0 ? null : state.Players[state.Actor].Id;
            Seats = Array.AsReadOnly(state.Players.Select(p => new PlayerView(p)).ToArray());
            Priority = Array.AsReadOnly(state.Priority.Select(i => state.Players[i].Id).ToArray());
            Order = Array.AsReadOnly(state.Order.Select(i => i < 0 ? null : state.Players[i].Id).ToArray());
            UnusedAgendaIds = Array.AsReadOnly(state.Rules.Agendas.Select(card => card.Id).ToArray());
            Slots = new ReadOnlyDictionary<string,string>(new Dictionary<string,string>(state.Slots));
            Tiles = new ReadOnlyDictionary<string,string>(new Dictionary<string,string>(state.Tiles));
        }
    }

    public sealed class ActiveTurnView
    {
        public Guid MatchId { get; }
        public Guid Token { get; }
        public long Turn { get; }
        public PublicSnapshot Preview { get; }
        public bool WorkerPlaced { get; }
        public bool MilitaryVictoryPending { get; }
        public string ExchangeActivationFailure { get; }
        public string DeclarationFailure { get; }
        public MilitaryMaintenance Maintenance { get; }
        public int MaximumOilPurchase { get; }
        public int MaximumInfluencePurchase { get; }
        public Guid ChoiceId { get; }
        public IReadOnlyList<string> TechnologyChoices { get; }
        public IReadOnlyList<string> LegalSlots { get; }
        public IReadOnlyList<int> OrderChoices { get; }

        private static bool Allowed(GameState state, Action<GameState> operation)
        {
            try { operation(state.Copy()); return true; }
            catch (InvalidOperationException) { return false; }
            catch (OverflowException) { return false; }
        }

        internal ActiveTurnView(Guid match, long turn, Guid token, GameState state, long publicVersion)
        {
            MatchId = match; Turn = turn; Token = token; WorkerPlaced = state.Placed;
            MilitaryVictoryPending = state.MilitaryVictoryPending;
            ExchangeActivationFailure = state.SpecialFailure("S01", out _);
            DeclarationFailure = state.SpecialFailure("S02", out var maintenance);
            Maintenance = maintenance;
            MaximumOilPurchase = state.MaximumPurchase(true);
            MaximumInfluencePurchase = state.MaximumPurchase(false);
            ChoiceId = state.ChoiceId;
            TechnologyChoices = Array.AsReadOnly(state.Candidates.Select(tile => tile.Id).ToArray());
            LegalSlots = Array.AsReadOnly(state.Rules.Actions.Where(action => Allowed(state, s => s.Place(action.Id)))
                .Select(action => action.Id).ToArray());
            OrderChoices = Array.AsReadOnly(Enumerable.Range(1, state.Players.Length)
                .Where(n => Allowed(state, s => s.SelectOrder(n))).ToArray());
            Preview = new PublicSnapshot(state, publicVersion);
        }
    }
}
