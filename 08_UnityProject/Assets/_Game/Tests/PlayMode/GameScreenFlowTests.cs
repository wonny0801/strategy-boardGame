#if UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using StrategyBoardGame.Application;
using StrategyBoardGame.Composition;
using StrategyBoardGame.Domain;
using StrategyBoardGame.Infrastructure;
using StrategyBoardGame.Presentation;
using TMPro;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;
using UnityEngine.UI;

namespace StrategyBoardGame.Tests.PlayMode
{
    public sealed class GameScreenFlowTests
    {
        [UnityTest]
        public IEnumerator SavedSceneRunsOrderPurchasePlacementAndTechnologyReset()
        {
            yield return LoadManualGame();

            var screen = Object.FindObjectsByType<GameScreen>().Single();
            var slots = screen.GetComponentsInChildren<ActionSlotView>(true);
            Assert.That(slots.Select(slot => slot.ActionId).Distinct().Count(), Is.EqualTo(23));
            Assert.That(slots.Count(slot => slot.transform.parent.name == "NormalBoard"), Is.EqualTo(20));
            Assert.That(slots.Single(slot => slot.ActionId == "A04").gameObject.activeInHierarchy, Is.False);
            var hud = Find<TMP_Text>("HUD");
            var status = Find<TMP_Text>("Status");
            var blocker = Find<Image>("Modal blocker");
            Assert.That(blocker.gameObject.activeInHierarchy, Is.True);
            Assert.That(blocker.raycastTarget, Is.True);
            Assert.That(Find<CanvasGroup>("MainInput").interactable, Is.False);
            for (int i = 1; i <= 4; i++)
            {
                Click("Order " + i);
                Click("Confirm order");
            }

            Assert.That(hud.text, Does.Contain("Development"));
            string current = hud.text;
            var profiles = screen.GetComponentsInChildren<TMP_Text>().Where(label => label.name == "Summary").ToArray();
            var published = profiles.Select(label => label.text).ToArray();
            Click("Special menu");
            var free = slots.Single(slot => slot.ActionId == "A04");
            Assert.That(free.gameObject.activeInHierarchy, Is.True);
            Assert.That(slots.Single(slot => slot.ActionId == "R03").gameObject.activeInHierarchy, Is.False);
            Assert.That(slots.Single(slot => slot.ActionId == "S01").Button.interactable, Is.True);
            Assert.That(Find<Button>("Acquire exchange").interactable, Is.False);
            slots.Single(slot => slot.ActionId == "R03").Button.onClick.Invoke();
            Assert.That(Find<Button>("Confirm").interactable, Is.False);
            Click("Normal menu");
            Click("Purchase");
            Click("Close exchange");
            Assert.That(profiles.Select(label => label.text), Is.EqualTo(published));
            Click("Purchase");
            Click("Buy oil");
            Click("Close exchange");
            Assert.That(profiles.Select(label => label.text), Is.Not.EqualTo(published));
            Click("Reset");
            Assert.That(profiles.Select(label => label.text), Is.EqualTo(published));
            Assert.That(hud.text, Is.EqualTo(current));

            PressSlot("R03", slots);
            Click("Confirm");
            Assert.That(hud.text, Is.Not.EqualTo(current));
            for (int i = 0; i < 3; i++)
            {
                Click("Special menu");
                PressSlot("A04", slots);
                Click("Confirm");
            }
            Assert.That(hud.text, Is.EqualTo(current));
            Click("Normal menu");
            PressSlot("C04", slots);
            Assert.That(Find<Button>("Reset technology turn").isActiveAndEnabled, Is.True);
            Assert.That(Find<CanvasGroup>("MainInput").blocksRaycasts, Is.False);
            Assert.That(Find<Button>("Confirm").IsInteractable(), Is.False);
            Click("Reset technology turn");
            Assert.That(blocker.gameObject.activeInHierarchy, Is.False);
            Assert.That(Find<Button>("Confirm").interactable, Is.False);
            Assert.That(status.text, Is.Empty);
        }

        [UnityTest]
        public IEnumerator ReenteringBuiltInGameSceneStartsFreshSession()
        {
            const string gamePath = "Assets/_Game/Scenes/Game.unity";
            Assert.That(SceneUtility.GetScenePathByBuildIndex(0), Is.EqualTo(gamePath));
            yield return LoadManualGame(useBuildIndex: true);

            var previousScene = SceneManager.GetActiveScene();
            var previousScreen = Find<GameScreen>("MainCanvas");
            var initialHud = Find<TMP_Text>("HUD").text;
            var initialProfiles = ReadProfiles(previousScreen);
            Assert.That(initialHud, Does.Contain("OrderSelection"));
            Assert.That(initialProfiles.Length, Is.EqualTo(4));
            Assert.That(Find<Image>("Modal blocker").gameObject.activeInHierarchy, Is.True);

            for (int i = 1; i <= 4; i++)
            {
                Click("Order " + i);
                Click("Confirm order");
            }

            Assert.That(Find<TMP_Text>("HUD").text, Does.Contain("Development"));
            var beforePurchase = ReadProfiles(previousScreen);
            Click("Purchase");
            Click("Buy oil");
            Click("Close exchange");
            Assert.That(ReadProfiles(previousScreen), Is.Not.EqualTo(beforePurchase));

            var transition = SceneManager.CreateScene("P00-10 Scene Reentry");
            Assert.That(SceneManager.SetActiveScene(transition), Is.True);
            yield return SceneManager.UnloadSceneAsync(previousScene);
            Assert.That(previousScene.isLoaded, Is.False);
            Assert.That(previousScreen == null, Is.True);

            yield return LoadManualGame(useBuildIndex: true);

            var screen = Find<GameScreen>("MainCanvas");
            var hud = Find<TMP_Text>("HUD");
            Assert.That(hud.text, Is.EqualTo(initialHud));
            Assert.That(ReadProfiles(screen), Is.EqualTo(initialProfiles));
            Assert.That(Find<Image>("Modal blocker").gameObject.activeInHierarchy, Is.True);

            Click("Order 1");
            Assert.That(hud.text, Is.Not.EqualTo(initialHud));
            Click("Reset order");
            Assert.That(hud.text, Is.EqualTo(initialHud));
            Click("Order 1");
            Click("Confirm order");
            Assert.That(Find<Button>("Order 1").IsInteractable(), Is.False);
            Assert.That(Find<Button>("Order 2").IsInteractable(), Is.True);
        }

        private static IEnumerator LoadManualGame(bool useBuildIndex = false) =>
            LoadGame(bootstrap => SetBootstrapField(bootstrap, "editorManualSeats", true), useBuildIndex);

        internal static IEnumerator LoadGame(System.Action<GameScreenBootstrap> configure = null, bool useBuildIndex = false)
        {
            const string path = "Assets/_Game/Scenes/Game.unity";
            void Configure(Scene scene, LoadSceneMode mode)
            {
                if (scene.path == path)
                    configure(Object.FindObjectsByType<GameScreenBootstrap>().Single());
            }

            if (configure != null) SceneManager.sceneLoaded += Configure;
            try
            {
                yield return useBuildIndex ? SceneManager.LoadSceneAsync(0, LoadSceneMode.Single)
                    : EditorSceneManager.LoadSceneAsyncInPlayMode(path, new LoadSceneParameters(LoadSceneMode.Single));
                yield return null;
            }
            finally
            {
                if (configure != null) SceneManager.sceneLoaded -= Configure;
            }
        }

        internal static void SetBootstrapField(GameScreenBootstrap bootstrap, string name, object value) =>
            typeof(GameScreenBootstrap).GetField(name, System.Reflection.BindingFlags.Instance |
                System.Reflection.BindingFlags.NonPublic).SetValue(bootstrap, value);

        private static string[] ReadProfiles(GameScreen screen)
            => screen.GetComponentsInChildren<TMP_Text>().Where(label => label.name == "Summary")
                .Select(label => label.text).ToArray();

        [UnityTest]
        public IEnumerator SavedSpecialActionsSeparateReservationAndExchangeActivation()
        {
            yield return LoadManualGame();
            for (int i = 1; i <= 4; i++)
            {
                Click("Order " + i);
                Click("Confirm order");
            }

            var screen = Find<GameScreen>("MainCanvas");
            var slots = screen.GetComponentsInChildren<ActionSlotView>(true);
            var s01 = slots.Single(slot => slot.ActionId == "S01");
            var acquire = Find<Button>("Acquire exchange");
            var declare = Find<Button>("Declare war");
            var exchange = Find<TMP_Text>("Fund and prices");
            Click("Special menu");
            Assert.That(declare.IsInteractable(), Is.False);
            Assert.That(declare.GetComponentInChildren<TMP_Text>().text, Does.Contain("Maintenance"));
            PressSlot("S01", slots);
            Assert.That(s01.Caption.text, Does.Contain("Occupied"));
            Assert.That(acquire.IsInteractable(), Is.False);
            Click("Confirm");
            for (int stage = 0; stage < 2; stage++)
            {
                for (int seat = 0; seat < 3; seat++)
                {
                    PressSlot("A04", slots);
                    Click("Confirm");
                }
                Click("Normal menu");
                PressSlot(stage == 0 ? "A03" : "A02", slots);
                Click("Special menu");
                if (stage == 0) Click("Confirm");
            }
            Assert.That(acquire.IsInteractable(), Is.True);
            Click("Acquire exchange");
            Assert.That(s01.Caption.text, Does.Contain("Closed"));
            Assert.That(exchange.text, Does.Not.Contain("None"));
            Assert.That(acquire.IsInteractable(), Is.False);
            Click("Reset");
            Assert.That(exchange.text, Does.Contain("None"));
            Assert.That(s01.Caption.text, Does.Contain("Occupied"));
        }

        [UnityTest]
        public IEnumerator SavedSceneLocksPendingDeclarationAndShowsConfirmedRanking()
        {
            yield return LoadManualGame();

            var approved = UnityEditor.AssetDatabase.LoadAssetAtPath<RulesetDefinition>(
                "Assets/_Game/Data/Rules/Ruleset-v0.3.asset").CreateRuleSet();
            var starting = new StartingValues(500, 1, 50, 1, 50, 30, 0, 0, 0, 0, 12);
            var rules = RuleSet.Create(approved.Id, approved.Version, approved.CountryCount, approved.Rounds,
                starting, approved.Bounds, approved.Exchange, approved.Politics, approved.Military,
                approved.FinalResearchVictoryPointsPerSpace, approved.ResearchRewards, approved.RankAwards,
                approved.Actions, approved.Technologies, approved.Agendas, approved.Industries);
            var session = new GameSession(rules, new[] { "A", "B", "C", "D" }, 19);
            GameSession.ActorPort Current() => Enumerable.Range(0, 4).Select(session.BindSeat).Single(port => port.Active != null);
            void Send(Move move, int amount = 0, string target = null)
            {
                var port = Current();
                var view = port.Active;
                Assert.That(port.Submit(new Command(view.MatchId, view.Preview.Actor, view.Turn, view.Token,
                    System.Guid.NewGuid(), move, amount, target)), Is.Null);
            }

            for (var i = 1; i <= 4; i++)
            {
                Send(Move.SelectOrder, i);
                Send(Move.Confirm);
            }
            var winner = Current();
            foreach (var id in new[] { "S02", "M03", "M01", "M02" })
            {
                Send(Move.Place, target: id);
                Send(Move.Confirm);
                for (int i = 0; i < 3; i++)
                {
                    Send(Move.Place, target: "A04");
                    Send(Move.Confirm);
                }
                Assert.That(Current(), Is.SameAs(winner));
            }
            Send(Move.Place, target: "C03");
            Find<GameScreen>("MainCanvas").Bind(winner);
            yield return null;

            Click("Special menu");
            var war = Find<Button>("Declare war");
            Assert.That(war.GetComponentInChildren<TMP_Text>().text, Does.Contain("2 oil + 30 G"));
            Click("Declare war");
            Assert.That(Find<TMP_Text>("Status").text, Does.Contain("Victory pending"));
            Assert.That(Find<Button>("Purchase").IsInteractable(), Is.False);
            Assert.That(war.IsInteractable(), Is.False);
            Assert.That(Find<Button>("Reset").IsInteractable(), Is.True);
            Click("Confirm");
            Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.Ended));
            var result = Find<TMP_Text>("Military Result");
            Assert.That(result.gameObject.activeInHierarchy, Is.True);
            Assert.That(result.text, Does.Contain("1. " + session.Public.Result.Ranking[0]));
            Assert.That(Find<Button>("Confirm").IsInteractable(), Is.False);
        }

        [UnityTest]
        public IEnumerator SavedSceneFitsSupportedAspectRatios()
        {
            yield return EditorSceneManager.LoadSceneAsyncInPlayMode("Assets/_Game/Scenes/Game.unity",
                new LoadSceneParameters(LoadSceneMode.Single));

            var main = Find<RectTransform>("MainCanvas");
            var popup = Find<RectTransform>("PopupCanvas");
            var reference = new Vector2(1920, 1080);
            foreach (var canvas in new[] { main, popup })
            {
                var scaler = canvas.GetComponent<CanvasScaler>();
                Assert.That(scaler.uiScaleMode, Is.EqualTo(CanvasScaler.ScaleMode.ScaleWithScreenSize));
                Assert.That(scaler.referenceResolution, Is.EqualTo(reference));
                Assert.That(scaler.screenMatchMode, Is.EqualTo(CanvasScaler.ScreenMatchMode.Expand));
            }

            var profiles = new[] { "Profile A", "Profile B", "Profile C", "Profile D" }
                .Select(Find<RectTransform>).ToArray();
            var corners = new[] { Vector2.up, Vector2.one, Vector2.zero, Vector2.right };
            for (int i = 0; i < profiles.Length; i++)
            {
                var corner = corners[i];
                AssertPlacement(profiles[i], corner, corner, corner);
                Assert.That(profiles[i].anchoredPosition, Is.EqualTo((Vector2.one - 2 * corner) * 30));
                Assert.That(profiles[i].sizeDelta, Is.EqualTo(profiles[0].sizeDelta));
            }

            var hud = Find<RectTransform>("HUD");
            var exchange = Find<RectTransform>("Exchange");
            var tracks = Find<RectTransform>("Progress tracks");
            var area = Find<RectTransform>("Action Area");
            var blocker = Find<RectTransform>("Modal blocker");
            var normal = Find<RectTransform>("NormalBoard");
            var special = Find<RectTransform>("SpecialBoard");
            var menus = new[] { Find<RectTransform>("Normal menu"), Find<RectTransform>("Special menu") };
            var buttons = new[] { Find<RectTransform>("Reset"), Find<RectTransform>("Confirm") };
            var status = Find<RectTransform>("Status");

            var center = new Vector2(.5f, .5f);
            var topCenter = new Vector2(.5f, 1f);
            var rightCenter = new Vector2(1f, .5f);
            AssertPlacement(hud, topCenter, topCenter, topCenter);
            AssertPlacement(exchange, Vector2.up, Vector2.up, Vector2.up);
            AssertPlacement(tracks, rightCenter, rightCenter, rightCenter);
            AssertPlacement(area, center, center, center);
            AssertPlacement(blocker, Vector2.zero, Vector2.one, center);
            AssertPlacement(status, Vector2.zero, Vector2.right, new Vector2(.5f, 0));
            foreach (var menu in menus)
                AssertPlacement(menu, Vector2.up, Vector2.up, Vector2.up);
            foreach (var button in buttons)
                AssertPlacement(button, Vector2.right, Vector2.right, Vector2.right);

            var panels = new[] { normal, special };
            var controls = menus.Concat(buttons).Append(status).ToArray();
            foreach (var item in panels.Concat(controls))
                Assert.That(item.parent, Is.EqualTo(area), item.name);

            var resolutions = new[]
            {
                new Vector2(1280, 720), new Vector2(1920, 1080), new Vector2(2560, 1440),
                new Vector2(1920, 1200), new Vector2(1440, 1080), new Vector2(2560, 1080), new Vector2(3840, 1080)
            };
            foreach (var resolution in resolutions)
            {
                // Expand scales by the smaller axis ratio. Resolve the saved RectTransforms
                // in canvas units so the test does not need an actual window or screen resize.
                float scale = Mathf.Min(resolution.x / reference.x, resolution.y / reference.y);
                var canvas = new Rect(Vector2.zero, resolution / scale);
                AssertGroupFits(profiles.Concat(new[] { hud, exchange, tracks, area }), main, canvas, resolution);
                var actionBounds = ResolveBounds(area, main, canvas);
                Assert.That(ResolveBounds(normal, area, actionBounds), Is.EqualTo(ResolveBounds(special, area, actionBounds)));
                foreach (var panel in panels)
                {
                    AssertGroupFits(controls.Append(panel), area, actionBounds, resolution);
                    AssertGroupFits(panel.Cast<RectTransform>(), panel, ResolveBounds(panel, area, actionBounds), resolution);
                }

                foreach (var profile in profiles)
                {
                    var bounds = ResolveBounds(profile, main, canvas);
                    AssertGroupFits(profile.Cast<RectTransform>(), profile, bounds, resolution);
                }

                var modalBounds = ResolveBounds(blocker, popup, canvas);
                Assert.That(modalBounds, Is.EqualTo(canvas), $"Modal blocker at {resolution}");
                foreach (RectTransform dialog in blocker)
                {
                    AssertPlacement(dialog, center, center, center);
                    var bounds = ResolveBounds(dialog, blocker, modalBounds);
                    Assert.That(bounds.center, Is.EqualTo(canvas.center), $"{dialog.name} at {resolution}");
                    AssertContained(bounds, modalBounds, $"{dialog.name} at {resolution}");
                }
            }
        }

        [UnityTest]
        public IEnumerator SavedAgendaControlsVoteResetAndConfirmMandatoryResearch()
        {
            yield return LoadManualGame();

            var rules = UnityEditor.AssetDatabase.LoadAssetAtPath<RulesetDefinition>(
                "Assets/_Game/Data/Rules/Ruleset-v0.3.asset").CreateRuleSet();
            var session = new GameSession(rules, new[] { "A", "B", "C", "D" }, 9);
            GameSession.ActorPort Current() => Enumerable.Range(0, 4).Select(session.BindSeat)
                .SingleOrDefault(port => port.Active != null);
            void Send(Move move, int amount = 0, string target = null)
            {
                var port = Current();
                var view = port.Active;
                Assert.That(port.Submit(new Command(view.MatchId, view.Preview.Actor, view.Turn, view.Token,
                    System.Guid.NewGuid(), move, amount, target)), Is.Null);
            }

            for (int order = 1; order <= 4; order++)
            {
                Send(Move.SelectOrder, order);
                Send(Move.Confirm);
            }
            Send(Move.Place, target: "R03");
            Send(Move.Confirm);
            while (session.Public.Phase == MatchPhase.Development)
            {
                Send(Move.Place, target: "A04");
                Send(Move.Confirm);
            }

            var screen = Find<GameScreen>("MainCanvas");
            screen.Bind(Current());
            void BindCurrent()
            {
                var port = Current();
                if (port != null) screen.Bind(port);
            }
            session.BindSeat(0).PublicChanged += BindCurrent;
            yield return null;

            var summary = Find<TMP_Text>("Agenda Summary");
            Assert.That(summary.text, Does.Contain("AG-04").And.Contain("Chair").And.Contain("+1 research"));
            var purchase = Find<Button>("Purchase");
            var mainInput = Find<CanvasGroup>("MainInput");
            string agenda = summary.text;
            Click("Purchase");
            Assert.That(mainInput.blocksRaycasts, Is.False);
            Click("Buy influence");
            Click("Close exchange");
            Click("Vote no");
            var quantity = Find<TMP_InputField>("Vote quantity");
            quantity.text = "3";
            Assert.That(Find<TMP_Text>("Vote draft").text, Does.Contain("No 3"));
            Assert.That(summary.text, Is.EqualTo(agenda));
            Click("Reset");
            Assert.That(quantity.text, Is.EqualTo("0"));
            Assert.That(Find<Button>("Confirm").IsInteractable(), Is.False);
            Click("Vote yes");
            quantity.text = "1";
            Assert.That(Find<TMP_Text>("Vote draft").text, Does.Contain("Yes 1"));
            Click("Confirm");
            Assert.That(summary.text, Does.Contain("Yes 1"));

            for (int i = 0; i < 3; i++)
            {
                Click("Vote no");
                Click("Confirm");
            }
            Assert.That(summary.text, Does.Contain("Yes passed"));
            Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.AgendaResearch));
            Assert.That(mainInput.blocksRaycasts, Is.False);
            Assert.That(purchase.IsInteractable(), Is.False);
            Assert.That(Find<Button>("Confirm mandatory research").IsInteractable(), Is.False);
            var technology = Find<RectTransform>("Choose a technology");
            void ChooseOilTile()
            {
                var choice = technology.GetComponentsInChildren<Button>().Single(button =>
                    button.GetComponentInChildren<TMP_Text>().text.StartsWith("T1-02"));
                Assert.That(choice.IsInteractable(), Is.True);
                choice.onClick.Invoke();
            }

            ChooseOilTile();
            Assert.That(session.Public.Tiles["T1-02"], Is.Null);
            Click("Reset technology turn");
            Assert.That(Find<Button>("Confirm mandatory research").IsInteractable(), Is.False);
            ChooseOilTile();
            Assert.That(mainInput.blocksRaycasts, Is.False);
            Click("Confirm mandatory research");
            Assert.That(session.Public.Tiles["T1-02"], Is.EqualTo(session.Public.Order[0]));
            Assert.That(Find<TMP_Text>("Status").text, Does.Contain("Industry phase"));
            Assert.That(Find<Button>("Confirm").IsInteractable(), Is.False);
            Assert.That(mainInput.blocksRaycasts, Is.True);
            session.BindSeat(0).PublicChanged -= BindCurrent;
        }

        [UnityTest]
        public IEnumerator SavedIndustryControlsAdvancePassResetAndOpenNextRound()
        {
            yield return LoadManualGame();

            for (int i = 1; i <= 4; i++)
            {
                Click("Order " + i);
                Click("Confirm order");
            }

            var screen = Find<GameScreen>("MainCanvas");
            var slots = screen.GetComponentsInChildren<ActionSlotView>(true);
            Click("Special menu");
            for (int i = 0; i < 20; i++)
            {
                PressSlot("A04", slots);
                Click("Confirm");
            }
            for (int i = 0; i < 4; i++)
            {
                Click("Vote no");
                Click("Confirm");
            }

            var summary = Find<TMP_Text>("Industry Summary");
            var hud = Find<TMP_Text>("HUD");
            var confirm = Find<Button>("Confirm");
            var purchase = Find<Button>("Purchase");
            var advance = Find<Button>("Advance industry");
            var mainInput = Find<CanvasGroup>("MainInput");
            var stageOne = Find<RectTransform>("Industry 1").GetComponentsInChildren<TMP_Text>()
                .Single(label => label.gameObject.name == "Seats");
            string first = hud.text.Split('\n')[0].Split(' ').Last();
            Assert.That(summary.text, Does.Contain("Industry turn · " + first).And.Contain("Current stage   0")
                .And.Contain("Next stage   1").And.Contain("Base cost   35 G").And.Contain("Final cost   35 G")
                .And.Contain("3 VP").And.Contain("Advancement available"));
            Assert.That(confirm.IsInteractable(), Is.False);
            Assert.That(Find<Button>("Special menu").IsInteractable(), Is.False);

            Click("Purchase");
            Assert.That(mainInput.blocksRaycasts, Is.False);
            Assert.That(advance.IsInteractable(), Is.False);
            advance.onClick.Invoke();
            Assert.That(stageOne.text, Is.Empty);
            Click("Buy oil");
            Click("Close exchange");
            Click("Advance industry");
            Assert.That(summary.text, Does.Contain("Advancement complete"));
            Assert.That(stageOne.text, Is.EqualTo(first));
            Assert.That(advance.IsInteractable(), Is.False);
            Assert.That(purchase.IsInteractable(), Is.True);
            Click("Reset");
            Assert.That(stageOne.text, Is.Empty);
            Assert.That(confirm.IsInteractable(), Is.False);
            Click("Advance industry");
            Click("Confirm");
            Assert.That(stageOne.text, Is.EqualTo(first));

            for (int i = 0; i < 3; i++)
            {
                Assert.That(summary.text, Does.Not.Contain("Industry turn · " + first));
                Click("Pass industry");
                Assert.That(summary.text, Does.Contain("Pass selected"));
                Assert.That(advance.IsInteractable(), Is.False);
                if (i == 0)
                {
                    Click("Purchase");
                    Click("Buy influence");
                    Click("Close exchange");
                }
                Click("Confirm");
            }

            Assert.That(summary.gameObject.activeInHierarchy, Is.False);
            Assert.That(hud.text, Does.Contain("Round 2").And.Contain("OrderSelection"));
            Assert.That(mainInput.blocksRaycasts, Is.False);
            Assert.That(confirm.IsInteractable(), Is.False);
            Assert.That(purchase.IsInteractable(), Is.False);
            for (int i = 1; i <= 4; i++)
            {
                Click("Order " + i);
                Click("Confirm order");
            }
            Assert.That(hud.text, Does.Contain("Round 2").And.Contain("Development"));
            Assert.That(mainInput.blocksRaycasts, Is.True);
            PressSlot("P01", slots);
            Click("Confirm");
        }

        [UnityTest]
        public IEnumerator SavedMaintenanceControlsResetConfirmAndShowNormalResult()
        {
            yield return LoadManualGame();

            var approved = UnityEditor.AssetDatabase.LoadAssetAtPath<RulesetDefinition>(
                "Assets/_Game/Data/Rules/Ruleset-v0.3.asset").CreateRuleSet();
            var starting = new StartingValues(500, 1, 50, 1, 50, 90, 0, 0, 0, 0, 1);
            var rules = RuleSet.Create(approved.Id, approved.Version, approved.CountryCount, approved.Rounds,
                starting, approved.Bounds, approved.Exchange, approved.Politics, approved.Military,
                approved.FinalResearchVictoryPointsPerSpace, approved.ResearchRewards, approved.RankAwards,
                approved.Actions, approved.Technologies, approved.Agendas, approved.Industries);
            var session = new GameSession(rules, new[] { "A", "B", "C", "D" }, 19);
            var screen = Find<GameScreen>("MainCanvas");
            GameSession.ActorPort bound = null;
            GameSession.ActorPort Current() => Enumerable.Range(0, 4).Select(session.BindSeat).Single(port => port.Active != null);
            void BindCurrent()
            {
                if (session.Public.Actor == null) return;
                var next = Current();
                if (next == bound) return;
                screen.Bind(next);
                bound = next;
            }
            void Send(Move move, int amount = 0, string target = null)
            {
                var port = Current();
                var view = port.Active;
                Assert.That(port.Submit(new Command(view.MatchId, view.Preview.Actor, view.Turn, view.Token,
                    System.Guid.NewGuid(), move, amount, target)), Is.Null);
            }

            session.BindSeat(0).PublicChanged += BindCurrent;
            BindCurrent();
            var summary = Find<TMP_Text>("Maintenance Summary");
            var purchase = Find<Button>("Purchase");
            var less = Find<Button>("Less gold coverage");
            var more = Find<Button>("More gold coverage");
            var hud = Find<TMP_Text>("HUD");

            for (int round = 1; round <= 6; round++)
            {
                for (int i = 1; i <= 4; i++)
                {
                    Send(Move.SelectOrder, i);
                    Send(Move.Confirm);
                }
                for (int i = 0; i < 4; i++)
                {
                    Send(Move.Place, target: "A04");
                    Send(Move.Confirm);
                }
                for (int i = 0; i < 4; i++)
                {
                    Send(Move.VoteNo, 0);
                    Send(Move.Confirm);
                }
                for (int i = 0; i < 4; i++)
                {
                    Send(Move.PassIndustry);
                    Send(Move.Confirm);
                }

                if (round == 1)
                {
                    yield return null;
                    string first = session.Public.Actor;
                    Assert.That(summary.isActiveAndEnabled, Is.True);
                    Assert.That(summary.text, Does.Contain(first).And.Contain("Oil held 2").And.Contain("Oil required 3")
                        .And.Contain("Military 90 → 75"));
                    Assert.That(purchase.IsInteractable(), Is.False);
                    Assert.That(less.IsInteractable(), Is.False);
                    Click("More gold coverage");
                    Assert.That(summary.text, Does.Contain("2 oil + 30 G").And.Contain("Fund +9 G").And.Contain("Military 90 → 90"));
                    Click("Less gold coverage");
                    Assert.That(summary.text, Does.Contain("2 oil + 0 G"));
                    Click("More gold coverage");
                    Click("Reset");
                    Assert.That(summary.text, Does.Contain("Gold coverage 0 / 1").And.Contain("Military 90 → 75"));
                    Click("More gold coverage");
                    Assert.That(more.IsInteractable(), Is.False);
                    Click("Confirm");
                    Assert.That(session.Public.Actor, Is.Not.EqualTo(first));
                    Assert.That(session.Public.Seats.Single(seat => seat.Id == first).Military, Is.EqualTo(90));
                }
                while (session.Public.Phase == MatchPhase.MilitaryMaintenance)
                    Send(Move.Confirm);
            }

            yield return null;
            var final = session.Public;
            var result = Find<TMP_Text>("Military Result");
            Assert.That(hud.text, Does.Contain("Round 6").And.Contain("Ended"));
            Assert.That(summary.isActiveAndEnabled, Is.False);
            Assert.That(result.isActiveAndEnabled, Is.True);
            Assert.That(result.text, Does.Contain("Normal victory").And.Contain("Winner " + final.Result.Winner)
                .And.Contain("1. " + final.Result.Ranking[0]).And.Contain("4. " + final.Result.Ranking[3])
                .And.Contain("Research").And.Contain("Industry").And.Contain("Military rank"));
            Assert.That(Find<Button>("Confirm").IsInteractable(), Is.False);
            Assert.That(Find<Button>("Reset").IsInteractable(), Is.False);
            screen.Bind(session.BindSeat(2));
            yield return null;
            Assert.That(session.Public, Is.SameAs(final));
            Assert.That(result.text, Does.Contain("Normal victory"));
            session.BindSeat(0).PublicChanged -= BindCurrent;
        }

        private static void AssertPlacement(RectTransform item, Vector2 min, Vector2 max, Vector2 pivot)
        {
            Assert.That(item.anchorMin, Is.EqualTo(min), item.name);
            Assert.That(item.anchorMax, Is.EqualTo(max), item.name);
            Assert.That(item.pivot, Is.EqualTo(pivot), item.name);
        }

        private static Rect ResolveBounds(RectTransform item, RectTransform root, Rect rootBounds)
        {
            if (item == root)
                return rootBounds;

            var parent = ResolveBounds((RectTransform)item.parent, root, rootBounds);
            var min = parent.min + Vector2.Scale(parent.size, item.anchorMin) + item.offsetMin;
            var max = parent.min + Vector2.Scale(parent.size, item.anchorMax) + item.offsetMax;
            return Rect.MinMaxRect(min.x, min.y, max.x, max.y);
        }

        private static void AssertGroupFits(IEnumerable<RectTransform> items, RectTransform root, Rect bounds, Vector2 resolution)
        {
            var regions = items.Select(item => (item.name, Rect: ResolveBounds(item, root, bounds))).ToArray();
            for (int i = 0; i < regions.Length; i++)
            {
                AssertContained(regions[i].Rect, bounds, $"{regions[i].name} at {resolution}");
                for (int j = i + 1; j < regions.Length; j++)
                    Assert.That(regions[i].Rect.Overlaps(regions[j].Rect), Is.False,
                        $"{regions[i].name} overlaps {regions[j].name} at {resolution}");
            }
        }

        private static void AssertContained(Rect inner, Rect outer, string message)
        {
            const float tolerance = .01f;
            Assert.That(inner.xMin, Is.GreaterThanOrEqualTo(outer.xMin - tolerance), message);
            Assert.That(inner.yMin, Is.GreaterThanOrEqualTo(outer.yMin - tolerance), message);
            Assert.That(inner.xMax, Is.LessThanOrEqualTo(outer.xMax + tolerance), message);
            Assert.That(inner.yMax, Is.LessThanOrEqualTo(outer.yMax + tolerance), message);
        }

        private static T Find<T>(string name) where T : Component
            => Object.FindObjectsByType<T>(FindObjectsInactive.Include).Single(item => item.name == name);

        private static void Click(string name)
        {
            var button = Find<Button>(name);
            Assert.That(button.isActiveAndEnabled && button.IsInteractable(), Is.True, name);
            button.onClick.Invoke();
        }

        private static void PressSlot(string id, ActionSlotView[] slots)
        {
            var button = slots.Single(slot => slot.ActionId == id).Button;
            Assert.That(button.isActiveAndEnabled && button.IsInteractable(), Is.True, id);
            button.onClick.Invoke();
        }
    }
}
#endif
