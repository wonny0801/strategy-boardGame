using System;
using System.Collections.Generic;
using StrategyBoardGame.AI;
using StrategyBoardGame.Application;

namespace StrategyBoardGame.Composition
{
    internal sealed class AiMatchTurns
    {
        private readonly GameSession session;
        private readonly Dictionary<string, AiTurnRunner> runners = new();
        private bool advancing;

        internal string Failure { get; private set; }

        internal AiMatchTurns(GameSession session, IEnumerable<int> aiSeats, Func<int, IAiPolicy> createPolicy)
        {
            this.session = session;
            foreach (int seat in aiSeats)
                runners.Add(session.Public.Seats[seat].Id, new AiTurnRunner(session.BindSeat(seat), createPolicy(seat)));
        }

        // Returns a newly encountered failure once. A failed turn stays private and is never retried.
        internal string Advance()
        {
            var state = session.Public;
            if (advancing || Failure != null || state.Result != null || state.Actor == null ||
                !runners.TryGetValue(state.Actor, out var runner)) return null;

            advancing = true;
            string cause;
            try
            {
                cause = runner.PlayTurn().Failure;
            }
            catch (Exception error)
            {
                cause = $"{error.GetType().Name}: {error.Message}";
            }
            finally
            {
                advancing = false;
            }

            if (cause != null)
                Failure = $"AI error · {state.Actor} · {state.Phase} · {cause}";
            return Failure;
        }
    }
}
