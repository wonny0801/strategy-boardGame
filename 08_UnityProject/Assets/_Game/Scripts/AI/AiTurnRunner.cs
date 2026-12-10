using System;
using System.Collections.Generic;
using System.Linq;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;

namespace StrategyBoardGame.AI
{
    public readonly struct AiAction : IEquatable<AiAction>
    {
        public Move Move { get; }
        public int Amount { get; }
        public string Target { get; }

        public AiAction(Move move, int amount = 0, string target = null)
        {
            Move = move;
            Amount = amount;
            Target = target;
        }

        internal Command CommandFor(ActiveTurnView view) => new Command(
            view.MatchId, view.Preview.Actor, view.Turn, view.Token, Guid.NewGuid(), Move,
            Amount, Target, Move == Move.ChooseTechnology ? view.ChoiceId : Guid.Empty);

        public bool Equals(AiAction other) => Move == other.Move && Amount == other.Amount && Target == other.Target;
        public override bool Equals(object other) => other is AiAction action && Equals(action);
        public override int GetHashCode() => HashCode.Combine(Move, Amount, Target);
        public override string ToString() => $"{Move} {Target ?? Amount.ToString()}";
    }

    public sealed class AiCandidate
    {
        public IReadOnlyList<AiAction> Plan { get; }
        public AiAction Action => Plan[0];
        public AiAction Goal => Plan[Plan.Count - 1];
        public TurnPosition Forecast { get; }

        internal AiCandidate(AiAction[] plan, TurnPosition forecast)
        {
            Plan = Array.AsReadOnly(plan);
            Forecast = forecast;
        }
    }

    public sealed class AiDecisionContext
    {
        public PublicSnapshot Public { get; }
        public ActiveTurnView Turn { get; }
        public RuleSet Rules { get; }
        public IReadOnlyList<AiCandidate> Candidates { get; }

        internal AiDecisionContext(PublicSnapshot snapshot, ActiveTurnView turn, RuleSet rules,
            IEnumerable<AiCandidate> candidates)
        {
            Public = snapshot;
            Turn = turn;
            Rules = rules;
            Candidates = Array.AsReadOnly(candidates.ToArray());
        }
    }

    public interface IAiPolicy
    {
        AiAction? Choose(AiDecisionContext context);
    }

    public sealed class AiTurnResult
    {
        public bool Confirmed => Failure == null;
        public string Failure { get; }
        public IReadOnlyList<AiAction> Executed { get; }

        internal AiTurnResult(List<AiAction> executed, string failure = null)
        {
            Executed = executed.AsReadOnly();
            Failure = failure;
        }
    }

    public sealed class AiTurnRunner
    {
        private const int CommandLimit = 24;
        private readonly GameSession.ActorPort port;
        private readonly IAiPolicy policy;

        public AiTurnRunner(GameSession.ActorPort port, IAiPolicy policy)
        {
            this.port = port ?? throw new ArgumentNullException(nameof(port));
            this.policy = policy ?? throw new ArgumentNullException(nameof(policy));
        }

        public AiTurnResult PlayTurn()
        {
            var executed = new List<AiAction>();
            var view = port.Active;
            if (view == null) return new AiTurnResult(executed, "NoActiveTurn");

            for (int step = 0; step < CommandLimit; step++)
            {
                var candidates = new AiCandidates(port, view).Build();
                if (candidates.Count == 0)
                    return new AiTurnResult(executed, $"NoLegalAiAction ({view.Preview.Phase})");
                var decision = policy.Choose(new AiDecisionContext(port.Public, view, port.Rules, candidates));
                if (!decision.HasValue)
                    return new AiTurnResult(executed, $"PolicyDidNotChoose ({view.Preview.Phase})");
                var action = decision.Value;
                if (!candidates.Any(candidate => candidate.Action.Equals(action)))
                    return new AiTurnResult(executed, $"PolicyChoseOutsideCandidates ({action})");

                var command = action.CommandFor(view);
                string failure = port.Check(command);
                if (failure != null) return new AiTurnResult(executed, $"Check {action}: {failure}");
                failure = port.Submit(command);
                if (failure != null) return new AiTurnResult(executed, $"Submit {action}: {failure}");
                executed.Add(action);
                if (action.Move == Move.Confirm) return new AiTurnResult(executed);

                var updated = port.Active;
                if (updated == null || updated.Turn != view.Turn || updated.Token == view.Token)
                    return new AiTurnResult(executed, $"TurnDidNotProgress ({action})");
                view = updated;
            }

            return new AiTurnResult(executed, $"CommandLimit ({view.Preview.Phase})");
        }
    }
}
