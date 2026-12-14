using System;
using System.Collections.Generic;
using System.Linq;
using StrategyBoardGame.Domain;

namespace StrategyBoardGame.Application
{
    public enum Move { SelectOrder, Reset, Confirm, Place, BuyOil, BuyInfluence, ChooseTechnology, ActivateSpecial, VoteYes, VoteNo, AdvanceIndustry, PassIndustry, SelectMaintenanceCoverage }
    public readonly struct Command
    {
        public readonly Guid Match, Id, Token, Choice;
        public readonly long Turn;
        public readonly string Actor, Target;
        public readonly Move Move;
        public readonly int Amount;

        public Command(Guid match, string actor, long turn, Guid token, Guid id, Move move,
            int amount = 0, string target = null, Guid choice = default)
        {
            Match = match; Actor = actor; Turn = turn; Token = token; Id = id;
            Move = move; Amount = amount; Target = target; Choice = choice;
        }
    }

    // The composition root retains this owner and hands each controller only its bound port.
    public sealed class GameSession
    {
        private GameState committed, baseline, working;
        private readonly HashSet<Guid> accepted = new();
        private readonly List<ConfirmedAction> draft = new();
        private readonly List<Command> pending = new();
        private readonly List<Command[]> history = new();
        private readonly ActorPort[] ports;
        private Guid token = Guid.NewGuid();
        private long revision;
        private long turn = 1;
        private bool busy;
        private readonly int ownerThread = Environment.CurrentManagedThreadId;
        public Guid MatchId { get; } = Guid.NewGuid();
        public PublicSnapshot Public { get; private set; }

        public GameSession(RuleSet rules, IEnumerable<string> seats, ulong seed)
        {
            committed = new GameState(rules, seats, seed);
            baseline = committed.Copy();
            working = baseline.Copy();
            Public = new PublicSnapshot(committed, 0);
            ports = committed.Players.Select((p, i) => new ActorPort(this, i)).ToArray();
        }

        public ActorPort BindSeat(int seat) => ports[seat];

        public sealed class ActorPort
        {
            private readonly GameSession owner;
            internal readonly int Seat;
            internal ActorPort(GameSession owner, int seat) { this.owner = owner; Seat = seat; }
            public PublicSnapshot Public => owner.Public;
            public RuleSet Rules => owner.working.Rules;
            public TurnPosition Project(ActiveTurnView view, params Command[] commands) =>
                owner.Project(this, view, commands);
            public ActiveTurnView Active => owner.working.Actor == Seat
                ? new ActiveTurnView(owner.MatchId, owner.turn, owner.token, owner.working, Public.Version) : null;
            public string Submit(Command command) => owner.Process(this, command, true);
            public string Check(Command command) => owner.Process(this, command, false);
            // Only the acting seat can read the latest accepted private command.
            // Reset clears pending even when mandatory research rebuilds the draft.
            public ConfirmedAction LastPrivateAction => owner.working.Actor == Seat && owner.pending.Count > 0
                ? owner.draft[owner.draft.Count - 1] : null;

            public event Action PublicChanged;
            public event Action PrivateChanged;
            internal void Notify(bool published)
            {
                var signal = published ? PublicChanged : PrivateChanged;
                if (signal == null) return;
                foreach (Action listener in signal.GetInvocationList())
                {
                    try { listener(); }
                    catch (Exception) { /* A failed display subscriber cannot undo a command. */ }
                }
            }
        }

        // Project commands within the active turn only. Confirm and Reset can cross an
        // information boundary or restore a private baseline and are execution-only.
        private TurnPosition Project(ActorPort port, ActiveTurnView view, Command[] commands)
        {
            if (Environment.CurrentManagedThreadId != ownerThread || busy ||
                view == null || commands == null || working.Actor != port.Seat ||
                view.MatchId != MatchId || view.Turn != turn || view.Token != token)
                return null;

            var next = working.Copy();
            var projectedIds = new HashSet<Guid>();
            try
            {
                foreach (var command in commands)
                {
                    if (command.Match != MatchId || command.Actor != view.Preview.Actor ||
                        command.Token != token || command.Turn != turn || command.Id == Guid.Empty ||
                        accepted.Contains(command.Id) || !projectedIds.Add(command.Id) || command.Move == Move.Confirm ||
                        command.Move == Move.Reset || next.MilitaryVictoryPending)
                        return null;
                    ApplyMove(next, command);
                }
                return new TurnPosition(next);
            }
            catch (InvalidOperationException) { return null; }
            catch (OverflowException) { return null; }
        }

        private static void ApplyMove(GameState next, Command cmd)
        {
            if (cmd.Move != Move.ChooseTechnology && cmd.Choice != Guid.Empty)
                throw new InvalidOperationException("UnexpectedChoice");
            switch (cmd.Move)
            {
                case Move.SelectOrder: next.SelectOrder(cmd.Amount); break;
                case Move.Reset: next.BeginMandatoryResearch(); break;
                case Move.Confirm: next.Confirm(); break;
                case Move.AdvanceIndustry: next.AdvanceIndustry(); break;
                case Move.PassIndustry: next.PassIndustry(); break;
                case Move.SelectMaintenanceCoverage: next.SelectMaintenanceCoverage(cmd.Amount); break;
                case Move.VoteYes: next.SelectVote(VoteSide.Yes, cmd.Amount); break;
                case Move.VoteNo: next.SelectVote(VoteSide.No, cmd.Amount); break;
                case Move.ChooseTechnology: next.Choose(cmd.Target, cmd.Choice); break;
                case Move.Place: next.Place(cmd.Target); break;
                case Move.ActivateSpecial: next.ActivateSpecial(cmd.Target); break;
                case Move.BuyOil:
                case Move.BuyInfluence: next.Buy(cmd.Move == Move.BuyOil, cmd.Amount); break;
                default: throw new InvalidOperationException("UnsupportedCommand");
            }
        }

        // Null denotes acceptance. IDs of successful zero purchases are consumed without a new token or signal.
        private string Process(ActorPort port, Command cmd, bool submit)
        {
            if (Environment.CurrentManagedThreadId != ownerThread) return "WrongThread";
            if (busy) return "Busy";
            if (working.Phase == MatchPhase.Ended) return "GameEnded";
            if (working.Actor < 0) return "NoActiveTurn";
            if (working.Actor != port.Seat || cmd.Actor != working.Players[port.Seat].Id) return "WrongActor";
            if (cmd.Match != MatchId || cmd.Turn != turn || cmd.Token != token) return "StaleCommand";
            if (cmd.Id == Guid.Empty || accepted.Contains(cmd.Id)) return "InvalidCommandId";
            if (working.MilitaryVictoryPending && cmd.Move != Move.Reset && cmd.Move != Move.Confirm)
                return "VictoryPending";
            busy = true;
            try
            {
                var next = cmd.Move == Move.Reset ? baseline.Copy() : working.Copy();
                var changes = submit ? new List<StatChange>() : null;
                foreach (var player in next.Players) player.Changes = changes;
                List<StatChange> mandatory = null;
                var report = submit && cmd.Move == Move.Confirm &&
                    next.Phase is MatchPhase.OrderSelection or MatchPhase.Industry or MatchPhase.MilitaryMaintenance
                    ? new RoundReport(next.Round) : null;
                next.Report = report;
                ApplyMove(next, cmd);
                next.Report = null;
                if (report != null && !report.ProductionEnd.HasValue && !report.RankStart.HasValue &&
                    next.Phase != MatchPhase.MilitaryMaintenance) report = null;
                if ((cmd.Move is Move.BuyOil or Move.BuyInfluence) && cmd.Amount == 0)
                {
                    if (submit) accepted.Add(cmd.Id);
                    return null;
                }
                GameState nextWorking = next;
                PublicSnapshot nextPublic = null;
                if (cmd.Move == Move.Confirm)
                {
                    next.StartAgenda();
                    while (next.Phase == MatchPhase.AgendaResearch)
                    {
                        nextWorking = next.Copy();
                        mandatory = submit ? new List<StatChange>() : null;
                        foreach (var player in nextWorking.Players) player.Changes = mandatory;
                        nextWorking.BeginMandatoryResearch();
                        if (nextWorking.ChoiceTier != 0) break;
                        nextWorking.Confirm();
                        changes?.AddRange(mandatory);
                        mandatory = null;
                        next = nextWorking;
                    }
                    if (next.Phase != MatchPhase.AgendaResearch) nextWorking = next;
                    nextPublic = new PublicSnapshot(next, Public.Version + 1);
                }
                if (!submit) return null;
                foreach (var player in nextWorking.Players) player.Changes = null;
                if (cmd.Move == Move.Reset) draft.Clear();
                // Only the final selection in a replaceable input group takes effect.
                if (cmd.Move is Move.SelectOrder or Move.VoteYes or Move.VoteNo or Move.SelectMaintenanceCoverage)
                    draft.RemoveAll(a => a.Move == cmd.Move ||
                        (cmd.Move is Move.VoteYes or Move.VoteNo && a.Move is Move.VoteYes or Move.VoteNo));
                if (cmd.Move != Move.Reset || changes.Count > 0)
                    draft.Add(cmd.Move == Move.Reset
                        ? new ConfirmedAction(next.Players[next.Actor].Id, changes)
                        : new ConfirmedAction(cmd, changes, report));
                accepted.Add(cmd.Id);
                revision++;
                token = Guid.NewGuid();
                working = nextWorking;
                if (cmd.Move == Move.Confirm)
                {
                    pending.Add(cmd);
                    history.Add(pending.ToArray());
                    pending.Clear();
                    committed = next.Copy();
                    baseline = committed.Copy();
                    turn++;
                    nextPublic.Actions = Array.AsReadOnly(draft.ToArray());
                    draft.Clear();
                    if (mandatory != null) draft.Add(new ConfirmedAction(nextWorking.Players[nextWorking.Actor].Id, mandatory));
                    Public = nextPublic;
                    foreach (var observer in ports) observer.Notify(true);
                }
                else
                {
                    if (cmd.Move == Move.Reset) pending.Clear();
                    else pending.Add(cmd);
                    port.Notify(false);
                }
                return null;
            }
            catch (InvalidOperationException error) { return error.Message; }
            catch (OverflowException) { return "ArithmeticOverflow"; }
            finally { busy = false; }
        }
    }
}
