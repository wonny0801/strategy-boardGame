#if UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using NUnit.Framework;
using StrategyBoardGame.AI;
using StrategyBoardGame.Application;
using StrategyBoardGame.Composition;
using StrategyBoardGame.Domain;
using StrategyBoardGame.Infrastructure;
using StrategyBoardGame.Presentation;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.TestTools;
using UnityEngine.UI;
using Object = UnityEngine.Object;
using static StrategyBoardGame.Tests.PlayMode.GameScreenFlowTests;

namespace StrategyBoardGame.Tests.PlayMode
{
    public sealed class AiMatchFlowTests
    {
        private const BindingFlags PrivateInstance = BindingFlags.Instance | BindingFlags.NonPublic;

        [UnityTest]
        public IEnumerator R4SettingsAndExitFlow()
        {
            const string key = "Feedback.Speed";
            int previous = PlayerPrefs.GetInt(key, -1);
            try
            {
                yield return UnityEngine.SceneManagement.SceneManager.LoadSceneAsync(0);
                yield return null;
                var menu = Object.FindAnyObjectByType<SessionMenu>();
                menu.Escape();
                Click("Cancel exit");
                Click("Open settings");
                foreach (int rate in new[] { 2, 1, 3 })
                {
                    if (menu.Rate != rate) Click("Speed " + rate);
                    Assert.That(menu.Rate, Is.EqualTo(rate));
                }
                menu.Escape();
                Click("play");
                yield return null;
                yield return null;
                menu = Object.FindAnyObjectByType<SessionMenu>();
                Assert.That(menu.Rate, Is.EqualTo(3));
                menu.Escape();
                Click("Home button");
                Click("Accept exit");
                yield return null;
                yield return null;
                Assert.That(Object.FindAnyObjectByType<MainMenu>(), Is.Not.Null);
            }
            finally
            {
                if (previous < 0) PlayerPrefs.DeleteKey(key);
                else PlayerPrefs.SetInt(key, previous);
                PlayerPrefs.Save();
            }
        }

        [UnityTest]
        public IEnumerator R4PauseRetainsSelectionsAndHoldsAi()
        {
            yield return LoadGame();
            var session = GetField<GameSession>(Object.FindObjectsByType<GameScreenBootstrap>().Single(), "session");
            var menu = Object.FindAnyObjectByType<SessionMenu>();
            var human = session.BindSeat(0);
            Click("Order " + human.Active.OrderChoices.First());
            var token = human.Active.Token;
            Click("Pause button");
            Click("Home button");
            menu.Escape();
            Click("Options");
            menu.Escape();
            Click("Resume");
            Assert.That(human.Active.Token, Is.EqualTo(token));
            Click("Confirm order");
            var before = session.Public;
            menu.Escape();
            Click("Quit");
            yield return null;
            yield return null;
            Assert.That(session.Public, Is.SameAs(before));
            menu.Escape();
            Assert.That(menu.IsOpen, Is.True);
            menu.Escape();
            yield return null;
            Assert.That(session.Public.Version, Is.GreaterThan(before.Version));
        }

        [UnityTest]
        public IEnumerator RulebookPreservesOrderSelectionAndHoldsAiTurnsUntilClosed()
        {
            yield return LoadGame();
            var session = GetField<GameSession>(Object.FindObjectsByType<GameScreenBootstrap>().Single(), "session");
            var human = session.BindSeat(0);
            var screen = Named<GameScreen>("MainCanvas");
            Click("Order " + human.Active.OrderChoices.First());
            var token = human.Active.Token;
            Click("Open rulebook");
            yield return null;
            Assert.That(screen.IsReadingRules, Is.True);
            Assert.That(Named<CanvasGroup>("MainInput").blocksRaycasts, Is.False);
            Assert.That(Named<Button>("Confirm order").isActiveAndEnabled, Is.False);
            Assert.That(Named<TMP_Text>("PageCounter").text, Is.EqualTo("1 / 10"));
            Click("next");
            Assert.That(Named<TMP_Text>("PageCounter").text, Is.EqualTo("2 / 10"));
            Click("close");
            Assert.That(human.Active.Token, Is.EqualTo(token));
            Click("Confirm order");

            var beforeAi = session.Public;
            Assert.That(human.Active, Is.Null);
            Click("Open rulebook");
            yield return null;
            yield return null;
            Assert.That(session.Public, Is.SameAs(beforeAi));
            Assert.That(Named<TMP_Text>("PageCounter").text, Is.EqualTo("1 / 10"));
            Click("close");
            yield return null;
            Assert.That(session.Public.Version, Is.GreaterThan(beforeAi.Version));
        }

        [UnityTest]
        public IEnumerator ObserverSeesOnlyPublishedBallotsGrowthAndPass()
        {
            yield return LoadGame();
            var screen = Named<GameScreen>("MainCanvas");
            var session = new GameSession(GetField<RuleSet>(screen, "rules"), new[] { "A", "B", "C", "D" }, 9);
            SetOrder(session, "ABCD");
            while (session.Public.Phase == MatchPhase.Development) PlayPlacement(session, "A04");
            var observer = session.BindSeat(2);
            screen.Bind(observer);
            observer.PublicChanged += () => screen.PlayConfirmed(session.Public);
            typeof(GameScreen).GetField("actionSeconds", PrivateInstance).SetValue(screen, .1f);
            typeof(GameScreen).GetField("changeSeconds", PrivateInstance).SetValue(screen, .1f);
            yield return null;

            for (int i = 0; i < 4; i++)
            {
                var voter = ActingPort(session);
                Send(voter, Move.VoteYes, 0);
                Send(voter, Move.VoteNo, i == 3 ? 1 : 0);
                yield return null;
                if (voter != observer)
                {
                    Assert.That(Named<TMP_Text>("Ballot " + (4 + i)).text, Is.Empty);
                    Assert.That(screen.IsPlayingFeedback, Is.False);
                }
                Send(voter, Move.Confirm);
                if (voter != observer) Assert.That(screen.IsPlayingFeedback, Is.True);
                yield return WaitForFeedback(screen);
            }
            Assert.That(session.Public.AgendaOutcome, Is.EqualTo(AgendaOutcome.No));
            Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.Industry));
            var investor = ActingPort(session);
            Send(investor, Move.AdvanceIndustry);
            Click("Open industry information");
            var portraits = Named<RectTransform>("Industry details 1").GetComponentsInChildren<Image>()
                .Where(image => image.name.StartsWith("Industry portrait ")).ToArray();
            Assert.That(portraits.Count(image => image.enabled), Is.Zero);
            Assert.That(screen.IsPlayingFeedback, Is.False);
            Send(investor, Move.Confirm);
            Assert.That(screen.IsPlayingFeedback, Is.True);
            Assert.That(portraits.Single(image => image.enabled).name, Is.EqualTo("Industry portrait A"));
            yield return WaitForFeedback(screen);
            Click("Close information");
            var next = ActingPort(session);
            Send(next, Move.PassIndustry);
            Assert.That(screen.IsPlayingFeedback, Is.False);
            Send(next, Move.Confirm);
            Assert.That(Named<TMP_Text>("Status").text, Does.Contain("B국 · 산업 패스"));
            yield return WaitForFeedback(screen);
        }

        [UnityTest]
        public IEnumerator FeedbackLocksHumanAndConsecutiveAiUntilComplete()
        {
            yield return LoadGame(feedback: true);
            var session = GetField<GameSession>(Object.FindObjectsByType<GameScreenBootstrap>().Single(), "session");
            var screen = Named<GameScreen>("MainCanvas");
            Assert.That(Named<TMP_Text>("Transition title").text, Does.Contain("1라운드 시작"));
            Assert.That(Named<TMP_Text>("Transition title").raycastTarget, Is.False);
            float deadline = Time.realtimeSinceStartup + 12;
            while (screen.IsPlayingFeedback || session.Public.Version == 0)
            {
                Assert.That(Time.realtimeSinceStartup, Is.LessThan(deadline));
                yield return null;
            }
            void CheckBorder(string actor)
            {
                var colors = GetField<Color[]>(screen, "seatColors");
                for (int i = 0; i < session.Public.Seats.Count; i++)
                {
                    string id = session.Public.Seats[i].Id;
                    var profile = Named<TurnBorder>("Profile " + id);
                    Assert.That(profile.GetComponentsInChildren<Image>().Any(image => image.name == "Action highlight"), Is.False, id);
                    var edges = GetField<Image[]>(profile, "edges");
                    Assert.That(edges.Length, Is.EqualTo(4));
                    foreach (var edge in edges)
                    {
                        Assert.That(edge.enabled, Is.EqualTo(id == actor), id);
                        Assert.That(edge.raycastTarget, Is.False);
                        if (edge.enabled) Assert.That(edge.color, Is.EqualTo(colors[i]));
                    }
                }
            }
            string actingCountry = session.Public.Actor;
            CheckBorder(actingCountry);
            Click("Order " + session.BindSeat(0).Active.OrderChoices.First());
            Click("Confirm order");
            Assert.That(screen.IsPlayingFeedback, Is.True);
            CheckBorder(actingCountry);
            Named<Button>("Confirm order").onClick.Invoke();
            Assert.That(session.Public.Version, Is.EqualTo(2));
            Click("Open ranking information");
            Assert.That(Named<RectTransform>("InformationDialog").gameObject.activeInHierarchy, Is.True);
            Click("Close information");
            Click("Open military information");
            Assert.That(Named<TMP_Text>("Strength value 0").text, Does.EndWith("  " + session.Public.Seats.Max(s => s.Military)));
            Click("Close information");
            Click("Open nation information");
            var info = Named<RectTransform>("InformationDialog");
            var summaries = info.GetComponentsInChildren<TMP_Text>().Where(t => t.name == "Details").ToArray();
            var before = summaries.Select(t => t.text).ToArray();
            Assert.That(summaries, Has.Length.EqualTo(4));
            var held = new HashSet<long>();
            while (session.Public.Version < 5)
            {
                Assert.That(info.gameObject.activeInHierarchy, Is.True);
                Assert.That(Named<Button>("ConfirmTurn").IsInteractable(), Is.False);
                long version = session.Public.Version;
                bool locked = screen.IsPlayingFeedback;
                Assert.That(Time.realtimeSinceStartup, Is.LessThan(deadline));
                yield return null;
                // LateUpdate can finish a playback between this yield and the next Update.
                if (locked && session.Public.Version == version) held.Add(version);
                Assert.That(session.Public.Version - version, Is.InRange(0L, 1L));
            }
            Assert.That(held, Is.SupersetOf(new long[] { 2, 3, 4 }));
            Assert.That(screen.IsPlayingFeedback, Is.True);
            Assert.That(session.Public.Actions.Any(a => a.Move == Move.Place), Is.True);
            Assert.That(info.gameObject.activeInHierarchy, Is.True);
            Assert.That(summaries.Select(t => t.text), Is.Not.EqualTo(before));
            Click("Close information");
            Assert.That(screen.IsPlayingFeedback, Is.True);
            Click("Open technology information");
            Click("Close information");
            Named<Button>("ResetTurn").onClick.Invoke();
            var current = session.Public;
            screen.PlayConfirmed(current);
            Assert.That(session.Public, Is.SameAs(current));
            screen.enabled = false;
            Assert.That(screen.IsPlayingFeedback, Is.False);
            screen.enabled = true;
            yield return LoadGame(feedback: true);
            Assert.That(GetField<GameSession>(Object.FindObjectsByType<GameScreenBootstrap>().Single(), "session").MatchId,
                Is.Not.EqualTo(session.MatchId));
        }

        [UnityTest]
        public IEnumerator FeedbackPublishesOnlyAcceptedCostsAndRestoresUnlimitedSlot()
        {
            yield return LoadGame(b => SetBootstrapField(b, "editorManualSeats", true));
            var session = GetField<GameSession>(Object.FindObjectsByType<GameScreenBootstrap>().Single(), "session");
            for (int i = 1; i <= 4; i++) { Click("Order " + i); Click("Confirm order"); }
            var screen = Named<GameScreen>("MainCanvas");
            typeof(GameScreen).GetField("actionSeconds", PrivateInstance).SetValue(screen, .15f);
            var actor = ActingPort(session);
            var previous = session.Public;
            var view = actor.Active;
            Command Place(string target) => new(view.MatchId, view.Preview.Actor, view.Turn, view.Token,
                Guid.NewGuid(), Move.Place, target: target);
            Assert.That(actor.Check(Place("A04")), Is.Null);
            Assert.That(actor.Project(view, Place("A04")), Is.Not.Null);
            Assert.That(actor.Submit(Place("missing")), Is.Not.Null);
            Assert.That(screen.IsPlayingFeedback, Is.False);
            Click("Special menu");
            var free = screen.GetComponentsInChildren<ActionSlotView>(true).Single(s => s.ActionId == "A04");
            free.Button.onClick.Invoke();
            Assert.That(screen.IsPlayingFeedback, Is.True);
            Assert.That(actor.LastPrivateAction.Target, Is.EqualTo("A04"));
            Assert.That(Named<Button>("ConfirmTurn").IsInteractable(), Is.True);
            var observer = Enumerable.Range(0, 4).Select(session.BindSeat).First(p => p != actor);
            Assert.That(observer.LastPrivateAction, Is.Null);
            Assert.That(observer.Public, Is.SameAs(previous));
            Click("Open nation information");
            Assert.That(Named<RectTransform>("InformationDialog").GetComponentsInChildren<TMP_Text>()
                .Count(t => t.text.Contains("내 차례 상태")), Is.EqualTo(1));
            Click("Close information");
            Click("ResetTurn");
            Assert.That(actor.LastPrivateAction, Is.Null);
            Assert.That(session.Public, Is.SameAs(previous));
            Assert.That(screen.IsPlayingFeedback, Is.False);
            Assert.That(actor.Active.WorkerPlaced, Is.False);
            Assert.That(free.Availability.text, Is.Empty);

            Click("Purchase");
            Named<TMP_InputField>("Quantity").text = "1";
            Click("Buy oil");
            Assert.That(screen.IsPlayingFeedback, Is.True);
            var purchase = actor.LastPrivateAction;
            yield return WaitForFeedback(screen);
            Click("Close exchange");
            free.Button.onClick.Invoke();
            Assert.That(screen.IsPlayingFeedback, Is.True);
            var timeline = GetField<IEnumerator<float>>(screen, "timeline");
            Click("ConfirmTurn");
            var published = session.Public;
            Assert.That(published.Version, Is.EqualTo(previous.Version + 1));
            Assert.That(observer.Public, Is.SameAs(published));
            Assert.That(GetField<IEnumerator<float>>(screen, "timeline"), Is.SameAs(timeline));
            Assert.That(screen.IsPlayingFeedback, Is.True);
            foreach (var name in new[] { "ResetTurn", "ConfirmTurn", "Purchase" })
            {
                Assert.That(Named<Button>(name).IsInteractable(), Is.False);
                Named<Button>(name).onClick.Invoke();
            }
            free.Button.onClick.Invoke();
            Assert.That(session.Public, Is.SameAs(published));
            Assert.That(ActingPort(session).LastPrivateAction, Is.Null);
            Click("Open nation information");
            Assert.That(Named<RectTransform>("InformationDialog").gameObject.activeInHierarchy, Is.True);
            yield return WaitForFeedback(screen);
            Click("Close information");
            Assert.That(session.Public, Is.SameAs(published));
            var actions = session.Public.Actions;
            Assert.That(actions[0], Is.SameAs(purchase));
            Assert.That(actions.Select(a => a.Move), Is.EqualTo(new[] { Move.BuyOil, Move.Place, Move.Confirm }));
            Assert.That(actions[0].Changes.Select(c => c.Stat), Is.EqualTo(new[] { PlayerStat.Gold, PlayerStat.Oil }));
            Assert.That(actions[0].Changes[0].Delta, Is.LessThan(0));
            Assert.That(actions[0].Changes[1].Delta, Is.EqualTo(1));
            Assert.That(actions[1].Target, Is.EqualTo("A04"));
            Assert.That(screen.IsPlayingFeedback, Is.False, "Private effects must not repeat on confirmation.");
            Assert.That(session.Public.Slots["A04"], Is.Null);
            var slot = screen.GetComponentsInChildren<ActionSlotView>(true).Single(s => s.ActionId == "A04");
            Assert.That(slot.GetComponentsInChildren<Image>().Any(i => i.sprite && i.sprite.name == "worker_slot_empty"), Is.True);
            Click("Normal menu");
            var pair = screen.GetComponentsInChildren<ActionSlotView>(true).Single(s => s.ActionId == "C02");
            pair.Button.onClick.Invoke();
            Assert.That(pair.Availability.text, Is.EqualTo("미확정"));
            string owner = session.Public.Actor;
            Assert.That(screen.IsPlayingFeedback, Is.True);
            yield return WaitForFeedback(screen);
            Click("ConfirmTurn");
            Assert.That(screen.IsPlayingFeedback, Is.False);
            Assert.That(session.Public.Slots["C02"], Is.EqualTo(owner));
            Assert.That(pair.GetComponentsInChildren<Image>().Count(i => i.sprite &&
                i.sprite.name == "worker_nation_" + owner.ToLowerInvariant()), Is.EqualTo(2));
        }

        [UnityTest]
        public IEnumerator SavedSceneCompletesSixRoundsWithThreeAiSeatsAndStartsFreshOnReentry()
        {
            yield return LoadGame();
            var bootstrap = Object.FindObjectsByType<GameScreenBootstrap>().Single();
            var session = GetField<GameSession>(bootstrap, "session");
            var screen = Named<GameScreen>("MainCanvas");
            var human = session.BindSeat(0);
            var rules = AssetDatabase.LoadAssetAtPath<RulesetDefinition>("Assets/_Game/Data/Rules/Ruleset-v0.3.asset");
            Assert.That(session.Public.RulesHash, Is.EqualTo(rules.CreateRuleSet().ContentHash));
            Assert.That(Runners(bootstrap).Keys, Is.EquivalentTo(new[] { "B", "C", "D" }));
            Assert.That(session.Public.Priority.First(), Is.EqualTo("C"));
            Assert.That((session.Public.Version, session.Public.Actor), Is.EqualTo((1L, "A")));
            Assert.That(GetField<GameSession.ActorPort>(screen, "port"), Is.SameAs(human));
            Assert.That(Named<TMP_Text>("Status").text, Does.Contain("내 차례").And.Contain("A"));

            yield return null;
            Assert.That(session.Public.Version, Is.EqualTo(1L), "AI must stop at the human");
            var observed = new List<PublicSnapshot> { session.Public };
            human.PublicChanged += Observe;
            void Observe() => observed.Add(session.Public);

            Click("Order " + human.Active.OrderChoices.First());
            Click("Confirm order");
            var afterHuman = session.Public;
            Assert.That(afterHuman.Actor, Is.EqualTo("B"));
            Assert.That(GetField<GameSession.ActorPort>(screen, "port"), Is.SameAs(human));
            Assert.That(Named<TMP_Text>("Status").text, Does.Contain("AI 차례").And.Contain("진행 중"));
            foreach (string name in new[] { "ConfirmTurn", "ResetTurn", "Purchase", "Buy oil", "Buy influence",
                "Order 1", "Confirm order", "Reset order", "Choice 1", "Vote yes", "Vote no",
                "Confirm mandatory research", "Advance industry", "Pass industry", "More gold coverage" })
            {
                var button = Named<Button>(name);
                Assert.That(button.isActiveAndEnabled && button.IsInteractable(), Is.False, name);
                button.onClick.Invoke();
            }
            Assert.That(human.Active, Is.Null);
            Assert.That(session.Public, Is.SameAs(afterHuman));
            Click("Open nation information");
            var info = Named<RectTransform>("InformationDialog");
            Assert.That(info.gameObject.activeInHierarchy, Is.True);
            Assert.That(info.GetComponentsInChildren<TMP_Text>().Count(label => label.text.Contains("확정 상태")), Is.EqualTo(4));
            Assert.That(session.Public, Is.SameAs(afterHuman));
            yield return null;
            Assert.That(session.Public.Version, Is.GreaterThan(afterHuman.Version));
            Assert.That(info.gameObject.activeInHierarchy, Is.True);
            Click("Close information");

            for (int frame = 0; session.Public.Result == null; frame++)
            {
                Assert.That(frame, Is.LessThan(600), $"Match stalled: {Named<TMP_Text>("Status").text}");
                Assert.That(Named<TMP_Text>("Status").text, Does.Not.Contain("AI 진행 오류"));
                if (session.Public.Actor == "A") PlayHumanTurn(human);
                var version = session.Public.Version;
                yield return null;
                Assert.That(session.Public.Version - version, Is.InRange(0L, 1L));
                Assert.That(GetField<GameSession.ActorPort>(screen, "port"), Is.SameAs(human));
            }

            var final = session.Public;
            Assert.That((final.Round, final.Result.Kind), Is.EqualTo((6, VictoryKind.Normal)));
            Assert.That(observed.Select(state => state.Round).Distinct(), Is.EqualTo(Enumerable.Range(1, 6)));
            var aiTurns = observed.Take(observed.Count - 1).Where(state => state.Actor != "A");
            Assert.That(aiTurns.Select(state => state.Phase), Is.SupersetOf(new[] { MatchPhase.OrderSelection,
                MatchPhase.Development, MatchPhase.AgendaVoting, MatchPhase.Industry }));
            Assert.That(observed.Select(state => state.AgendaId).Where(id => id != null).Distinct().Count(), Is.EqualTo(6));
            yield return AssertEndStaysCommitted(session, "승점 승리");
            Assert.That(Named<TMP_Text>("HUD").text, Does.Contain("라운드 6").And.Contain("게임 종료"));
            TestContext.WriteLine($"Approved seed 19: round {final.Round}, {final.Version} turns, " +
                $"winner {final.Result.Winner}, ranking {string.Join("/", final.Result.Ranking)}");
            human.PublicChanged -= Observe;

            yield return LoadGame();
            var next = GetField<GameSession>(Object.FindObjectsByType<GameScreenBootstrap>().Single(), "session");
            Assert.That(next.MatchId, Is.Not.EqualTo(session.MatchId));
            Assert.That((next.Public.Round, next.Public.Version, next.Public.Actor), Is.EqualTo((1, 1L, "A")));
            Assert.That(session.Public, Is.SameAs(final));
        }

        [UnityTest]
        public IEnumerator ConsecutiveTurnsForTheSameAiRunInSeparateFrames()
        {
            yield return LoadGame(bootstrap => SetBootstrapField(bootstrap, "seed", 2));
            var bootstrap = Object.FindObjectsByType<GameScreenBootstrap>().Single();
            var session = GetField<GameSession>(bootstrap, "session");
            bootstrap.enabled = false;
            for (int order = 2; order <= 4; order++)
            {
                var actor = ActingPort(session);
                Send(actor, Move.SelectOrder, order);
                Send(actor, Move.Confirm);
            }
            Assert.That((session.Public.Phase, session.Public.Actor), Is.EqualTo((MatchPhase.OrderSelection, "D")));
            var steps = new List<(int Frame, MatchPhase Phase, string Actor, long Version)>();
            session.BindSeat(0).PublicChanged += () =>
            {
                var state = session.Public;
                steps.Add((Time.frameCount, state.Phase, state.Actor, state.Version));
            };

            bootstrap.enabled = true;
            for (int frame = 0; steps.Count < 2; frame++)
            {
                Assert.That(frame, Is.LessThan(10));
                yield return null;
            }
            Assert.That((steps[0].Phase, steps[0].Actor, steps[0].Version),
                Is.EqualTo((MatchPhase.Development, "D", 4L)));
            Assert.That((steps[1].Actor, steps[1].Version), Is.EqualTo(("A", 5L)));
            Assert.That(steps[1].Frame, Is.GreaterThan(steps[0].Frame));
            yield return null;
            Assert.That(session.Public.Version, Is.EqualTo(5L));
            Assert.That(Named<TMP_Text>("HUD").text, Does.Contain("발전").And.Contain("행동국 A국"));
            Assert.That(Named<Button>("Purchase").IsInteractable(), Is.True);
        }

        [UnityTest]
        public IEnumerator FailedAiTurnKeepsItsDraftPrivateAndDoesNotRetryAfterDisable()
        {
            yield return LoadGame(bootstrap =>
            {
                SetBootstrapField(bootstrap, "seed", 2);
                SetBootstrapField(bootstrap, "localSeat", 1);
            });
            var bootstrap = Object.FindObjectsByType<GameScreenBootstrap>().Single();
            var session = GetField<GameSession>(bootstrap, "session");
            var screen = Named<GameScreen>("MainCanvas");
            var human = session.BindSeat(1);
            Assert.That(Runners(bootstrap).Keys, Is.EquivalentTo(new[] { "A", "C", "D" }));
            Assert.That((session.Public.Version, session.Public.Actor), Is.EqualTo((1L, "B")));
            Assert.That(GetField<GameSession.ActorPort>(screen, "port"), Is.SameAs(human));

            var ai = session.BindSeat(2);
            var failure = new StopAfterSelection();
            Runners(bootstrap)["C"] = new AiTurnRunner(ai, failure);
            Click("Order " + human.Active.OrderChoices.First());
            Click("Confirm order");
            var baseline = session.Public;
            string hud = Named<TMP_Text>("HUD").text;
            PublicSnapshot privateNoticePublic = null;
            string privateNoticeHud = null;
            int notices = 0;
            ai.PrivateChanged += () =>
            {
                notices++;
                privateNoticePublic = human.Public;
                privateNoticeHud = Named<TMP_Text>("HUD").text;
            };

            for (int frame = 0; failure.Decisions < 2; frame++)
            {
                Assert.That(frame, Is.LessThan(10));
                yield return null;
            }
            yield return null;
            Assert.That(failure.Decisions, Is.EqualTo(2));
            Assert.That(notices, Is.EqualTo(1));
            Assert.That(privateNoticePublic, Is.SameAs(baseline));
            Assert.That(privateNoticeHud, Is.EqualTo(hud));
            Assert.That(ai.Active.Preview.Order, Does.Contain("C"));
            Assert.That(human.Active, Is.Null);
            Assert.That(human.Public.Order, Does.Not.Contain("C"));
            Assert.That(Named<TMP_Text>("HUD").text, Is.EqualTo(hud));
            Assert.That(Named<TMP_Text>("Status").text,
                Does.Contain("AI 진행 오류 · C국 · 행동순서 선택"));

            bootstrap.enabled = false;
            yield return null;
            Assert.That(GetField<GameSession.ActorPort>(screen, "port"), Is.Null);
            bootstrap.enabled = true;
            yield return null;
            yield return null;
            Assert.That(session.Public, Is.SameAs(baseline));
            Assert.That(failure.Decisions, Is.EqualTo(2));
            Assert.That(Named<TMP_Text>("Status").text, Does.Contain("AI 진행 오류"));
        }

        [UnityTest]
        public IEnumerator AiTakesExchangeWithNoWorkersRemaining()
        {
            var rules = ControlledRules(gold: 200, military: 10, workers: 3, oil: 3);
            try
            {
                yield return LoadGame(bootstrap => ConfigureStartingHuman(bootstrap, rules));
                var bootstrap = Object.FindObjectsByType<GameScreenBootstrap>().Single();
                bootstrap.enabled = false;
                var session = GetField<GameSession>(bootstrap, "session");
                SetOrder(session, "CABD");

                PlayPlacement(session, "S01");
                PlayOthers(session);
                var acquirer = ActingPort(session);
                Send(acquirer, Move.Place, target: "R02");
                ResolveChoices(acquirer);
                Send(acquirer, Move.Confirm);
                PlayOthers(session);

                Assert.That((session.Public.Actor, acquirer.Active.Position.Player.AvailableWorkers),
                    Is.EqualTo(("C", 0)));
                Assert.That(acquirer.Active.ExchangeActivationFailure, Is.Null);
                Assert.That(session.Public.ExchangeOwner, Is.Null);
                bootstrap.enabled = true;
                for (int frame = 0; session.Public.ExchangeOwner == null; frame++)
                {
                    Assert.That(frame, Is.LessThan(10), Named<TMP_Text>("Status").text);
                    yield return null;
                }
                Assert.That((session.Public.ExchangeOwner, session.Public.Actor), Is.EqualTo(("C", "A")));
                yield return null;
                Assert.That(Named<TMP_Text>("Fund and prices").text, Does.Contain("소유국").And.Contain("icon_nation_c").And.Contain("C국"));
            }
            finally { Object.Destroy(rules); }
        }

        [UnityTest]
        public IEnumerator AiResolvesMandatoryResearchAndUpkeepBeforeNextRound()
        {
            var rules = ControlledRules(gold: 200, military: 80, workers: 2, oil: 1);
            try
            {
                yield return LoadGame(bootstrap =>
                {
                    SetBootstrapField(bootstrap, "ruleset", rules);
                    SetBootstrapField(bootstrap, "seed", 9);
                    SetBootstrapField(bootstrap, "localSeat", 3);
                });
                var bootstrap = Object.FindObjectsByType<GameScreenBootstrap>().Single();
                var session = GetField<GameSession>(bootstrap, "session");
                bootstrap.enabled = false;
                SetOrder(session, "DCAB");

                PlayPlacement(session, "A04");
                PlayPlacement(session, "R03");
                while (session.Public.Phase == MatchPhase.Development) PlayPlacement(session, "A04");
                Assert.That(session.Public.AgendaId, Is.EqualTo("AG-04"));
                while (session.Public.Phase == MatchPhase.AgendaVoting)
                {
                    var voter = ActingPort(session);
                    Send(voter, Move.VoteYes, Math.Min(1, voter.Active.Position.Player.Influence));
                    Send(voter, Move.Confirm);
                }
                Assert.That((session.Public.Phase, session.Public.Actor), Is.EqualTo((MatchPhase.AgendaResearch, "C")));
                Assert.That(ActingPort(session).Active.ChoiceId, Is.Not.EqualTo(Guid.Empty));

                bootstrap.enabled = true;
                for (int frame = 0; session.Public.Phase == MatchPhase.AgendaResearch; frame++)
                {
                    Assert.That(frame, Is.LessThan(10), Named<TMP_Text>("Status").text);
                    yield return null;
                }
                Assert.That(session.Public.Tiles.Values, Does.Contain("C"));
                Assert.That((session.Public.Phase, session.Public.Actor), Is.EqualTo((MatchPhase.Industry, "D")));

                bootstrap.enabled = false;
                while (session.Public.Phase == MatchPhase.Industry)
                {
                    var investor = ActingPort(session);
                    Send(investor, Move.PassIndustry);
                    Send(investor, Move.Confirm);
                }

                var human = session.BindSeat(3);
                Assert.That((session.Public.Phase, session.Public.Actor), Is.EqualTo((MatchPhase.MilitaryMaintenance, "D")));
                Send(human, Move.SelectMaintenanceCoverage, human.Active.MaximumMaintenanceCoverage);
                Send(human, Move.Confirm);
                Assert.That(session.Public.Actor, Is.EqualTo("C"));

                var steps = new List<PublicSnapshot>();
                human.PublicChanged += () => steps.Add(session.Public);
                bootstrap.enabled = true;
                for (int frame = 0; session.Public.Round == 1; frame++)
                {
                    Assert.That(frame, Is.LessThan(10), Named<TMP_Text>("Status").text);
                    yield return null;
                }
                Assert.That(steps.Take(2).Select(state => (state.Phase, state.Actor)),
                    Is.EqualTo(new[] { (MatchPhase.MilitaryMaintenance, "A"), (MatchPhase.MilitaryMaintenance, "B") }));
                Assert.That((steps[2].Round, steps[2].Phase), Is.EqualTo((2, MatchPhase.OrderSelection)));
                yield return null;
                Assert.That(Named<TMP_Text>("HUD").text, Does.Contain("라운드 2"));
            }
            finally { Object.Destroy(rules); }
        }

        [UnityTest]
        public IEnumerator AiDeclaresMilitaryVictoryAndStopsAllFurtherTurns()
        {
            var rules = ControlledRules(gold: 500, military: 30, workers: 12, oil: 1);
            try
            {
                yield return LoadGame(bootstrap => ConfigureStartingHuman(bootstrap, rules));
                var bootstrap = Object.FindObjectsByType<GameScreenBootstrap>().Single();
                bootstrap.enabled = false;
                var session = GetField<GameSession>(bootstrap, "session");
                SetOrder(session, "CABD");
                foreach (string id in new[] { "S02", "M03", "M01", "M02" })
                {
                    PlayPlacement(session, id);
                    PlayOthers(session);
                }
                var declarer = ActingPort(session);
                Send(declarer, Move.Place, target: "C03");
                ResolveChoices(declarer);
                Assert.That(declarer.Active.DeclarationFailure, Is.Null);
                Assert.That(session.Public.Actor, Is.EqualTo("C"));
                Assert.That(session.Public.Result, Is.Null);

                var before = session.Public.Version;
                bootstrap.enabled = true;
                for (int frame = 0; session.Public.Result == null; frame++)
                {
                    Assert.That(frame, Is.LessThan(10), Named<TMP_Text>("Status").text);
                    yield return null;
                }
                Assert.That((session.Public.Result.Kind, session.Public.Result.Winner, session.Public.Version),
                    Is.EqualTo((VictoryKind.Military, "C", before + 1)));
                Assert.That(session.Public.AgendaId, Is.Null);
                yield return AssertEndStaysCommitted(session, "군사 즉시 승리");
            }
            finally { Object.Destroy(rules); }
        }

        private static RulesetDefinition ControlledRules(int gold, int military, int workers, int oil)
        {
            var rules = Object.Instantiate(AssetDatabase.LoadAssetAtPath<RulesetDefinition>(
                "Assets/_Game/Data/Rules/Ruleset-v0.3.asset"));
            using var serialized = new SerializedObject(rules);
            var starting = serialized.FindProperty("starting");
            starting.FindPropertyRelative("gold").intValue = gold;
            starting.FindPropertyRelative("military").intValue = military;
            starting.FindPropertyRelative("workers").intValue = workers;
            starting.FindPropertyRelative("oil").intValue = oil;
            serialized.ApplyModifiedPropertiesWithoutUndo();
            return rules;
        }

        private static void ConfigureStartingHuman(GameScreenBootstrap bootstrap, RulesetDefinition rules)
        {
            SetBootstrapField(bootstrap, "ruleset", rules);
            SetBootstrapField(bootstrap, "seed", 2);
        }

        private static void SetOrder(GameSession session, string order)
        {
            while (session.Public.Phase == MatchPhase.OrderSelection)
            {
                var actor = ActingPort(session);
                Send(actor, Move.SelectOrder, order.IndexOf(session.Public.Actor, StringComparison.Ordinal) + 1);
                Send(actor, Move.Confirm);
            }
        }

        private static void PlayOthers(GameSession session)
        {
            for (int i = 0; i < 3; i++) PlayPlacement(session, "A04");
            Assert.That(session.Public.Actor, Is.EqualTo("C"));
        }

        private static void PlayPlacement(GameSession session, string target)
        {
            var actor = ActingPort(session);
            Send(actor, Move.Place, target: target);
            Send(actor, Move.Confirm);
        }

        private static IEnumerator AssertEndStaysCommitted(GameSession session, string victory)
        {
            yield return null;
            var final = session.Public;
            var result = Named<TMP_Text>("Military Result");
            Assert.That(result.isActiveAndEnabled, Is.True);
            Assert.That(result.text, Does.Contain(victory).And.Contain("승리국 " + final.Result.Winner));
            foreach (var name in new[] { "ResetTurn", "ConfirmTurn" })
            {
                var button = Named<Button>(name);
                Assert.That(button.IsInteractable(), Is.False);
                button.onClick.Invoke();
            }
            yield return null;
            yield return null;
            Assert.That(session.Public, Is.SameAs(final));
        }

        private static void PlayHumanTurn(GameSession.ActorPort human)
        {
            var view = human.Active;
            switch (human.Public.Phase)
            {
                case MatchPhase.OrderSelection:
                    Send(human, Move.SelectOrder, view.OrderChoices.First());
                    break;
                case MatchPhase.Development:
                    if (view.Position.Player.AvailableWorkers > 0)
                    {
                        string slot = new[] { "M03", "M01", "R01", "A04" }.First(view.LegalSlots.Contains);
                        Send(human, Move.Place, target: slot);
                    }
                    ResolveChoices(human);
                    break;
                case MatchPhase.AgendaVoting:
                    Send(human, Move.VoteYes, view.Position.Player.Influence);
                    break;
                case MatchPhase.AgendaResearch:
                    ResolveChoices(human);
                    break;
                case MatchPhase.Industry:
                    Send(human, view.Industry.AdvanceFailure == null ? Move.AdvanceIndustry : Move.PassIndustry);
                    break;
                case MatchPhase.MilitaryMaintenance:
                    Send(human, Move.SelectMaintenanceCoverage, view.MaximumMaintenanceCoverage);
                    break;
            }
            Send(human, Move.Confirm);
        }

        private static void ResolveChoices(GameSession.ActorPort actor)
        {
            while (actor.Active.ChoiceId != Guid.Empty)
                Send(actor, Move.ChooseTechnology, target: actor.Active.TechnologyChoices.First());
        }

        private static void Send(GameSession.ActorPort actor, Move move, int amount = 0, string target = null)
        {
            var turn = actor.Active;
            var command = new Command(turn.MatchId, turn.Preview.Actor, turn.Turn, turn.Token, Guid.NewGuid(),
                move, amount, target, move == Move.ChooseTechnology ? turn.ChoiceId : Guid.Empty);
            Assert.That(actor.Submit(command), Is.Null, $"{turn.Preview.Phase} · {turn.Preview.Actor} · {move} {target}");
        }

        private static GameSession.ActorPort ActingPort(GameSession session) =>
            session.BindSeat(session.Public.Seats.ToList().FindIndex(seat => seat.Id == session.Public.Actor));

        private static Dictionary<string, AiTurnRunner> Runners(GameScreenBootstrap bootstrap) =>
            GetField<Dictionary<string, AiTurnRunner>>(GetField<object>(bootstrap, "aiTurns"), "runners");

        private static T GetField<T>(object owner, string name) =>
            (T)owner.GetType().GetField(name, PrivateInstance).GetValue(owner);

        private static T Named<T>(string name) where T : Component =>
            Object.FindObjectsByType<T>(FindObjectsInactive.Include).Single(item => item.name == name);

        private static void Click(string name)
        {
            var button = Named<Button>(name);
            Assert.That(button.isActiveAndEnabled && button.IsInteractable(), Is.True, name);
            button.onClick.Invoke();
        }

        private sealed class StopAfterSelection : IAiPolicy
        {
            public int Decisions { get; private set; }

            public AiAction? Choose(AiDecisionContext context)
            {
                Decisions++;
                return Decisions == 1
                    ? context.Candidates.First(candidate => candidate.Action.Move == Move.SelectOrder).Action : null;
            }
        }
    }
}
#endif
