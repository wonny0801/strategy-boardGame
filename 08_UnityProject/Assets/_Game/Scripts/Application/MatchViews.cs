using System;
using System.Collections.Generic;
using System.Collections.ObjectModel;
using System.Linq;
using StrategyBoardGame.Domain;

namespace StrategyBoardGame.Application
{
    // Immutable applied step. Only PublicSnapshot.Actions publishes it to other seats.
    // No command IDs, turn tokens, candidate plans or private choice handles.
    public sealed class ConfirmedAction
    {
        public string Actor { get; }
        public Move Move { get; }
        public string Target { get; }
        public int Amount { get; }
        public IReadOnlyList<StatChange> Changes { get; }

        public RoundReport RoundReport { get; }
        public bool MandatoryResearch { get; }

        // Research before a mandatory choice is private until that country's confirmation.
        internal ConfirmedAction(string country, List<StatChange> changes)
        {
            Actor = country;
            Move = Move.Confirm;
            MandatoryResearch = true;
            Changes = changes.AsReadOnly();
        }

        internal ConfirmedAction(Command command, List<StatChange> changes, RoundReport report = null)
        {
            RoundReport = report;
            Actor = command.Actor;
            Move = command.Move;
            Target = Move is Move.Place or Move.ActivateSpecial or Move.ChooseTechnology ? command.Target : null;
            Amount = Move is Move.SelectOrder or Move.BuyOil or Move.BuyInfluence or Move.VoteYes
                or Move.VoteNo or Move.SelectMaintenanceCoverage ? command.Amount : 0;
            Changes = changes.AsReadOnly();
        }
    }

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
        public bool IndustryAdvancedThisRound { get; }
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
            IndustryAdvancedThisRound = p.IndustryAdvancedThisRound;
            BaseWorkers = p.BaseWorkers; TemporaryWorkers = p.TemporaryWorkers; AvailableWorkers = p.Workers;
            VictoryPointsBySource = new ReadOnlyDictionary<string,int>(new Dictionary<string,int>(p.Points));
            VictoryPoints = p.Points.Values.Sum();
            ClaimedResearchPositions = Array.AsReadOnly(p.Claimed.OrderBy(position => position).ToArray());
        }
    }

    public readonly struct ConfirmedVote
    {
        public string Country { get; }
        public VoteSide Side { get; }
        public int Amount { get; }

        internal ConfirmedVote(string country, VoteSide side, int amount)
        {
            Country = country;
            Side = side;
            Amount = amount;
        }
    }

    public sealed class PublicSnapshot
    {
        public long Version { get; }
        public IReadOnlyList<ConfirmedAction> Actions { get; internal set; } = Array.Empty<ConfirmedAction>();
        public int Round { get; }
        public MatchPhase Phase { get; }
        public string Actor { get; }
        public int Fund { get; }
        public string ExchangeOwner { get; }
        public MatchResult Result { get; }
        public string RulesId { get; }
        public string RulesVersion { get; }
        public string RulesHash { get; }
        public IReadOnlyList<PlayerView> Seats { get; }
        public IReadOnlyList<int> MilitaryAfterUpkeep { get; }
        public IReadOnlyList<string> Priority { get; }
        public IReadOnlyList<string> Order { get; }
        public IReadOnlyList<string> UnusedAgendaIds { get; }
        public string AgendaId { get; }
        public string Chair { get; }
        public IReadOnlyList<string> VoteOrder { get; }
        public IReadOnlyList<ConfirmedVote> Votes { get; }
        public long YesVotes { get; }
        public long NoVotes { get; }
        public AgendaOutcome? AgendaOutcome { get; }
        public int IndustryGoldDiscount { get; }
        public IReadOnlyDictionary<string,string> Slots { get; }
        public IReadOnlyDictionary<string,string> Tiles { get; }
        internal PublicSnapshot(GameState state, long version)
        {
            Round = state.Round; Phase = state.Phase; Version = version; Fund = state.Fund;
            ExchangeOwner = state.ExchangeOwner; Result = state.Result;
            RulesId = state.Rules.Id; RulesVersion = state.Rules.Version; RulesHash = state.Rules.ContentHash;
            Actor = state.Actor < 0 ? null : state.Players[state.Actor].Id;
            Seats = Array.AsReadOnly(state.Players.Select(p => new PlayerView(p)).ToArray());
            // Countries before the current payer have already settled this round.
            int payer = state.Phase == MatchPhase.MilitaryMaintenance ? Array.IndexOf(state.Order, state.Actor) : -1;
            MilitaryAfterUpkeep = Array.AsReadOnly(state.Players.Select((player, seat) =>
                state.Result != null || (payer >= 0 && Array.IndexOf(state.Order, seat) < payer)
                    ? player.Military : state.QuoteMilitaryMaintenance(seat).MilitaryAfter).ToArray());
            Priority = Array.AsReadOnly(state.Priority.Select(i => state.Players[i].Id).ToArray());
            Order = Array.AsReadOnly(state.Order.Select(i => i < 0 ? null : state.Players[i].Id).ToArray());
            var used = state.Deck.Take(state.DeckPosition).ToHashSet();
            UnusedAgendaIds = Array.AsReadOnly(state.Rules.Agendas.Where(card => !used.Contains(card.Id))
                .Select(card => card.Id).ToArray());
            AgendaId = state.Agenda?.Id;
            Chair = state.Chair < 0 ? null : state.Players[state.Chair].Id;
            VoteOrder = Array.AsReadOnly(Chair == null ? Array.Empty<string>() :
                Enumerable.Range(0, state.Players.Length).Select(i => state.Players[state.VoteSeat(i)].Id).ToArray());
            Votes = Array.AsReadOnly(state.Votes.Select(vote =>
                new ConfirmedVote(state.Players[vote.Seat].Id, vote.Side, vote.Amount)).ToArray());
            YesVotes = state.TotalVotes(VoteSide.Yes);
            NoVotes = state.TotalVotes(VoteSide.No);
            AgendaOutcome = state.Outcome;
            IndustryGoldDiscount = state.IndustryGoldDiscount;
            Slots = new ReadOnlyDictionary<string,string>(new Dictionary<string,string>(state.Slots));
            Tiles = new ReadOnlyDictionary<string,string>(new Dictionary<string,string>(state.Tiles));
        }
    }

    public sealed class TurnPosition
    {
        public PlayerView Player { get; }
        public int Fund { get; }
        public string ExchangeOwner { get; }
        public bool MilitaryVictoryPending { get; }
        public MilitaryMaintenance Maintenance { get; }
        public MilitaryMaintenance? SettlementPayment { get; }
        public IReadOnlyDictionary<string, long> DeclarationMilitaryShortfalls { get; }
        public IReadOnlyList<string> OwnedTechnologies { get; }
        public IReadOnlyList<string> PendingTechnologies { get; }

        internal TurnPosition(GameState state)
        {
            Player = new PlayerView(state.Players[state.Actor]);
            Fund = state.Fund;
            ExchangeOwner = state.ExchangeOwner;
            MilitaryVictoryPending = state.MilitaryVictoryPending;
            Maintenance = state.QuoteMilitaryMaintenance(state.Actor);
            if (state.Phase == MatchPhase.MilitaryMaintenance)
                SettlementPayment = state.QuoteMilitaryMaintenance(state.Actor, state.MaintenanceCoverage);
            DeclarationMilitaryShortfalls = new ReadOnlyDictionary<string, long>(state.Players
                .Select((player, index) => (player.Id, Shortfall: state.DeclarationMilitaryShortfall(index)))
                .ToDictionary(entry => entry.Id, entry => entry.Shortfall));
            OwnedTechnologies = Array.AsReadOnly(state.Tiles.Where(tile => tile.Value == Player.Id)
                .Select(tile => tile.Key).ToArray());
            PendingTechnologies = Array.AsReadOnly(state.Candidates.Select(tile => tile.Id).ToArray());
        }
    }

    public sealed class ActiveTurnView
    {
        public Guid MatchId { get; }
        public Guid Token { get; }
        public long Turn { get; }
        public PublicSnapshot Preview { get; }
        public TurnPosition Position { get; }
        public bool WorkerPlaced { get; }
        public bool MilitaryVictoryPending { get; }
        public string ExchangeActivationFailure { get; }
        public string DeclarationFailure { get; }
        public MilitaryMaintenance Maintenance { get; }
        public MilitaryMaintenance? SettlementPayment { get; }
        // Maximum affordable coverage from the visible resources and technology in Preview.
        public IReadOnlyDictionary<string, MilitaryMaintenance> MaintenanceByCountry { get; }
        public int MaximumMaintenanceCoverage { get; }
        public bool CanUseExchange { get; }
        public IndustryAdvance Industry { get; }
        public int? MaximumVoteAmount { get; }
        public VoteSide? PendingVote { get; }
        public int PendingVoteAmount { get; }
        public int MaximumOilPurchase { get; }
        public int MaximumInfluencePurchase { get; }
        public Guid ChoiceId { get; }
        public IReadOnlyList<string> TechnologyChoices { get; }
        public IReadOnlyList<ActionRule> LegalPlacements { get; }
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
            MaintenanceByCountry = new ReadOnlyDictionary<string, MilitaryMaintenance>(state.Players
                .Select((player, index) => (player.Id, Quote: state.QuoteMilitaryMaintenance(index)))
                .ToDictionary(entry => entry.Id, entry => entry.Quote));
            if (state.Phase == MatchPhase.MilitaryMaintenance)
            {
                SettlementPayment = state.QuoteMilitaryMaintenance(state.Actor, state.MaintenanceCoverage);
                MaximumMaintenanceCoverage = state.QuoteMilitaryMaintenance(state.Actor).OilCoveredByGold;
            }
            CanUseExchange = state.ExchangeOpen;
            if (state.Phase == MatchPhase.Industry) Industry = state.QuoteIndustryAdvance();
            if (state.Phase == MatchPhase.AgendaVoting) MaximumVoteAmount = state.Players[state.Actor].Influence;
            PendingVote = state.PendingVote;
            PendingVoteAmount = state.PendingVoteAmount;
            MaximumOilPurchase = state.MaximumPurchase(true);
            MaximumInfluencePurchase = state.MaximumPurchase(false);
            ChoiceId = state.ChoiceId;
            TechnologyChoices = Array.AsReadOnly(state.Candidates
                .Where(tile => Allowed(state, s => s.Choose(tile.Id, ChoiceId))).Select(tile => tile.Id).ToArray());
            LegalPlacements = Array.AsReadOnly(state.Rules.Actions.Where(action => Allowed(state, s => s.Place(action.Id))).ToArray());
            LegalSlots = Array.AsReadOnly(LegalPlacements.Select(action => action.Id).ToArray());
            OrderChoices = Array.AsReadOnly(Enumerable.Range(1, state.Players.Length)
                .Where(n => Allowed(state, s => s.SelectOrder(n))).ToArray());
            Preview = new PublicSnapshot(state, publicVersion);
            Position = new TurnPosition(state);
        }
    }
}
