using System;
using System.Linq;
using StrategyBoardGame.AI;
using StrategyBoardGame.Application;
using StrategyBoardGame.Infrastructure;
using StrategyBoardGame.Presentation;
using UnityEngine;

namespace StrategyBoardGame.Composition
{
    public sealed class GameScreenBootstrap : MonoBehaviour
    {
        [SerializeField] private RulesetDefinition ruleset;
        [SerializeField] private GameScreen screen;
        [SerializeField] private bool editorManualSeats;
        [SerializeField] private int localSeat;
        [SerializeField] private int seed = 19;
        private GameSession session;
        private GameSession.ActorPort notificationPort;
        private AiMatchTurns aiTurns;
        private int boundSeat = -1;

        private void Start()
        {
            try
            {
                if (screen == null || ruleset == null)
                    throw new InvalidOperationException("Game screen or RuleSet reference missing.");
                var rules = ruleset.CreateRuleSet();
                var countries = new[] { "A", "B", "C", "D" };
                if ((uint)localSeat >= (uint)countries.Length)
                    throw new InvalidOperationException("Local seat is outside the match.");
                ulong matchSeed = unchecked((uint)seed);
                session = new GameSession(rules, countries, matchSeed);
                screen.Initialize(rules, ruleset.GetDisplayNames());
                if (!UseManualSeats)
                {
                    var aiSeats = Enumerable.Range(0, countries.Length).Where(seat => seat != localSeat);
                    aiTurns = new AiMatchTurns(session, aiSeats,
                        seat => new StrategicAiPolicy(matchSeed + (ulong)seat));
                }
                AttachScreen();
            }
            catch (Exception error)
            {
                enabled = false;
                if (screen != null) screen.Fail();
                Debug.LogError(error);
            }
        }

        private bool UseManualSeats
        {
            get
            {
#if UNITY_EDITOR
                return editorManualSeats;
#else
                return false;
#endif
            }
        }

        private void OnEnable()
        {
            if (session != null) AttachScreen();
        }

        private void AttachScreen()
        {
            notificationPort = session.BindSeat(localSeat);
            notificationPort.PublicChanged += OnConfirmed;
            if (aiTurns == null)
            {
                BindManualSeat();
                return;
            }

            BindSeat(localSeat);
            screen.SetAiFailure(aiTurns.Failure);
        }

        private void OnConfirmed()
        {
            try { screen.PlayConfirmed(session.Public); }
            finally { if (aiTurns == null) BindManualSeat(); }
        }

        private void BindManualSeat()
        {
            var state = session.Public;
            int seat = state.Actor == null ? localSeat : Enumerable.Range(0, state.Seats.Count)
                .Single(index => state.Seats[index].Id == state.Actor);
            BindSeat(seat);
        }

        private void BindSeat(int seat)
        {
            if (seat == boundSeat) return;
            screen.Bind(session.BindSeat(seat), aiMatch: aiTurns != null, localCountry: session.Public.Seats[localSeat].Id);
            boundSeat = seat;
        }

        private void Update()
        {
            // Each Update owns at most one turn. Session notifications only refresh or rebind the view.
            if (aiTurns == null || session.Public.Result != null || screen == null || !screen.isActiveAndEnabled ||
                screen.Paused || screen.IsPlayingFeedback || screen.IsReadingRules) return;
            if (aiTurns.Advance() is string failure)
            {
                Debug.LogWarning(failure, this);
                screen.SetAiFailure(failure);
            }
        }

        private void OnDisable()
        {
            if (notificationPort != null)
            {
                notificationPort.PublicChanged -= OnConfirmed;
                notificationPort = null;
            }
            if (screen != null && boundSeat >= 0) screen.Bind(null);
            boundSeat = -1;
        }
    }
}
