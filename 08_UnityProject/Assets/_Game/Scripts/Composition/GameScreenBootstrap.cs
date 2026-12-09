using System;
using System.Linq;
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
        private int boundSeat = -1;

        private void Awake()
        {
            try
            {
                if (screen == null || ruleset == null)
                    throw new InvalidOperationException("Game screen or RuleSet reference missing.");
                var rules = ruleset.CreateRuleSet();
                session = new GameSession(rules, new[] { "A", "B", "C", "D" }, unchecked((uint)seed));
                screen.Initialize(rules);
                notificationPort = session.BindSeat(0);
                notificationPort.PublicChanged += BindAfterCommit;
                BindAfterCommit();
            }
            catch (Exception error)
            {
                if (screen != null) screen.Fail(error.Message);
                Debug.LogError(error);
            }
        }

        private void BindAfterCommit()
        {
            int seat = localSeat;
#if UNITY_EDITOR
            if (editorManualSeats && session.Public.Actor != null)
            {
                string actor = session.Public.Actor;
                seat = Enumerable.Range(0,session.Public.Seats.Count)
                    .Single(index => session.Public.Seats[index].Id == actor);
            }
#endif
            if (seat == boundSeat) return;
            screen.Bind(session.BindSeat(seat));
            boundSeat = seat;
        }

        private void OnDestroy()
        {
            if (notificationPort != null) notificationPort.PublicChanged -= BindAfterCommit;
        }
    }
}
