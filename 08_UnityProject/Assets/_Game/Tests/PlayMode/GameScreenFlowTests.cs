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
using UnityEngine.EventSystems;

namespace StrategyBoardGame.Tests.PlayMode
{
    public sealed class GameScreenFlowTests
    {
        [UnityTest]
        public IEnumerator R4MenuHitTargetsAndResultLayout()
        {
            yield return SceneManager.LoadSceneAsync(0);
            yield return null;
            void CheckHit(string name)
            {
                Canvas.ForceUpdateCanvases();
                var target = Find<Button>(name);
                var rect = (RectTransform)target.transform;
                var pointer = new PointerEventData(EventSystem.current)
                {
                    position = RectTransformUtility.WorldToScreenPoint(null, rect.TransformPoint(rect.rect.center))
                };
                var hits = new List<RaycastResult>();
                EventSystem.current.RaycastAll(pointer, hits);
                Assert.That(hits, Is.Not.Empty, name + " " + pointer.position + " depth " + target.image.depth);
                Assert.That(hits.First().gameObject, Is.EqualTo(target.gameObject), name);
            }

            CheckHit("exit");
            CheckHit("Open settings");
            Click("exit");
            yield return null;
            CheckHit("Cancel exit");
            CheckHit("Accept exit");
            Click("Cancel exit");
            yield return LoadManualGame();
            CheckHit("Pause button");
            Click("Pause button");
            yield return null;
            CheckHit("Resume");
            CheckHit("Options");
            Click("Options");
            yield return null;
            CheckHit("Close settings");
            var result = Find<RectTransform>("Military Result");
            var information = Find<RectTransform>("InformationMenu");
            foreach (var resolution in new[] { new Vector2(1280, 720), new Vector2(1920, 1080) })
            {
                var canvas = new Rect(Vector2.zero, resolution / (resolution.x / 1920));
                var bounds = ResolveBounds(result, Find<RectTransform>("MainCanvas"), canvas);
                AssertGroupFits(new[] { "New game", "Result home", "Victory artwork", "Final score legend", "Final rank 4" }
                    .Select(Find<RectTransform>), result, bounds, resolution);
                var info = ResolveBounds(information, Find<RectTransform>("PopupCanvas"), canvas);
                AssertGroupFits(information.Cast<RectTransform>(), information, info, resolution);
            }
        }

        [UnityTest]
        public IEnumerator R4HoverShowsInlineIconWithoutBlockingInput()
        {
            yield return LoadManualGame();
            for (int i = 1; i <= 4; i++)
            {
                Click("Order " + i);
                Click("Confirm order");
            }
            yield return null;
            Canvas.ForceUpdateCanvases();
            var menu = Object.FindAnyObjectByType<SessionMenu>();
            var flags = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic;
            typeof(SessionMenu).GetField("hoverDelay", flags).SetValue(menu, 0f);
            var inspect = typeof(SessionMenu).GetMethod("Inspect", flags);
            var profile = Find<RectTransform>("Profile A").GetComponentInChildren<TMP_Text>();
            var gold = profile.textInfo.characterInfo.First(c => c.textElement is TMP_SpriteCharacter s && s.name == "icon_resource_gold");
            var point = RectTransformUtility.WorldToScreenPoint(null, profile.transform.TransformPoint((gold.bottomLeft + gold.topRight) / 2));
            inspect.Invoke(menu, new object[] { point });
            var tip = Find<RectTransform>("Tooltip");
            Assert.That(tip.gameObject.activeInHierarchy, Is.True);
            Assert.That(tip.GetComponentInChildren<TMP_Text>().text, Does.StartWith("골드"));
            Assert.That(tip.GetComponentsInChildren<Graphic>().Any(g => g.raycastTarget), Is.False);
            inspect.Invoke(menu, new object[] { new Vector2(-100, -100) });
            Assert.That(tip.gameObject.activeInHierarchy, Is.False);
        }

        [UnityTest]
        public IEnumerator SavedSceneRendersHangulWithPretendardFallback()
        {
            yield return LoadManualGame();
            var fallback = TMP_Settings.fallbackFontAssets.Single(font =>
                font.faceInfo.familyName == "Pretendard" && font.faceInfo.styleName == "Regular");
            AssertHangulMeshesUse(fallback);

            for (int order = 1; order <= 4; order++)
            {
                Click("Order " + order);
                Click("Confirm order");
            }
            AssertHangulMeshesUse(fallback);
            var profile = Find<RectTransform>("Profile B");
            Assert.That(profile.GetComponentsInChildren<Image>().Any(image =>
                image.sprite != null && image.sprite.name.StartsWith("ui_nation_profile_b")), Is.True);
            var tile = Object.FindObjectsByType<ActionSlotView>().Single(slot => slot.ActionId == "C02");
            var images = tile.GetComponentsInChildren<Image>().Where(image => image.sprite != null).ToArray();
            Assert.That(images.Select(image => image.sprite.name), Has.Some.StartsWith("icon_domain_military"));
            Assert.That(images.Select(image => image.sprite.name), Has.Some.StartsWith("icon_domain_economy"));
            var cost = tile.GetComponentsInChildren<TMP_Text>().Single(label => label.name == "Cost");
            Assert.That(cost.text, Does.Contain("icon_resource_gold").And.Contain("30"));
            cost.ForceMeshUpdate();
            Assert.That(cost.textInfo.characterInfo.Take(cost.textInfo.characterCount)
                .Any(info => info.elementType == TMP_TextElementType.Sprite && info.isVisible &&
                    info.textElement is TMP_SpriteCharacter sprite && sprite.name == "icon_resource_gold" &&
                    info.topRight.x > info.bottomLeft.x), Is.True);
            Assert.That(cost.GetComponentsInChildren<TMP_SubMeshUI>().Any(mesh =>
                mesh.spriteAsset != null && mesh.spriteAsset.spriteSheet != null && mesh.mesh.vertexCount > 0), Is.True);

            Click("Special menu");
            AssertHangulMeshesUse(fallback);

            Click("Purchase");
            AssertHangulMeshesUse(fallback);
        }

        [UnityTest]
        public IEnumerator BoardPolishKeepsTitlesAndSharedTrackTokensInsideTheirLabels()
        {
            yield return LoadManualGame();
            foreach (string track in new[] { "Research 0", "Industry 0" })
            {
                var seats = Find<RectTransform>(track).GetComponentsInChildren<TMP_Text>()
                    .Single(label => label.name == "Seats");
                seats.ForceMeshUpdate();
                var tokens = seats.textInfo.characterInfo.Take(seats.textInfo.characterCount)
                    .Where(character => character.isVisible && character.elementType == TMP_TextElementType.Sprite)
                    .ToArray();
                Assert.That(tokens.Select(token => ((TMP_SpriteCharacter)token.textElement).name).Distinct().Count(),
                    Is.EqualTo(4), track);
                Assert.That(tokens.All(token => token.topRight.x - token.bottomLeft.x >= 18), Is.True, track);
                AssertTextFits(seats, 1);
            }

            for (int order = 1; order <= 4; order++)
            {
                Click("Order " + order);
                Click("Confirm order");
            }
            foreach (string menu in new[] { "Normal menu", "Special menu" })
            {
                Click(menu);
                foreach (var slot in Object.FindObjectsByType<ActionSlotView>())
                {
                    AssertTextFits(slot.Caption, 1);
                    foreach (var label in slot.GetComponentsInChildren<TMP_Text>().Where(label => label != slot.Caption))
                        AssertTextFits(label, 1);
                    if (slot.Button.interactable)
                        Assert.That(slot.Availability.text, Does.Not.Contain("선택 가능"));
                }
            }

            foreach (string name in new[] { "ResetTurn", "ConfirmTurn" })
                AssertTextFits(Find<Button>(name).GetComponentInChildren<TMP_Text>(), 1);
        }

        [UnityTest]
        public IEnumerator WorkerSlotsShowPreviewResetAndFourConfirmedOwners()
        {
            yield return LoadManualGame();
            for (int i = 1; i <= 4; i++)
            {
                Click("Order " + i);
                Click("Confirm order");
            }

            var slots = Find<GameScreen>("MainCanvas").GetComponentsInChildren<ActionSlotView>(true);
            var free = slots.Single(slot => slot.ActionId == "A04");
            Click("Special menu");
            const string neutral = "worker_slot_empty";
            Assert.That(Workers(free).Single(), Is.EqualTo(neutral));
            PressSlot("A04", slots);
            Assert.That(free.Occupant.text, Is.EqualTo("무제한"));
            Assert.That(free.Availability.text, Is.EqualTo("미확정"));
            Assert.That(Workers(free).Single(), Is.EqualTo(CurrentWorker()));
            Click("ResetTurn");
            Assert.That(free.Availability.text, Is.Empty);
            Assert.That(Workers(free).Single(), Is.EqualTo(neutral));
            Click("Normal menu");

            var owners = new HashSet<string>();
            foreach (string id in new[] { "C02", "A02", "A03", "P01" })
            {
                var tile = slots.Single(slot => slot.ActionId == id);
                int count = id == "C02" ? 2 : 1;
                Assert.That(Workers(tile), Is.EqualTo(Enumerable.Repeat(neutral, count)), id);
                PressSlot(id, slots);
                Assert.That(tile.Availability.text, Is.EqualTo("미확정"), id);
                var preview = Workers(tile);
                Assert.That(preview, Has.Length.EqualTo(count), id);
                Assert.That(preview.Distinct().Count(), Is.EqualTo(1), id);
                Assert.That(preview[0], Is.EqualTo(CurrentWorker()), id);
                Assert.That(owners.Add(preview[0]), Is.True, id);
                Click("ConfirmTurn");
                Assert.That(tile.Availability.text, Is.Empty, id);
                Assert.That(tile.Occupant.text, Is.Empty, id);
                Assert.That(Workers(tile), Is.EqualTo(preview), id);
            }
            var unaffordable = slots.Single(slot => slot.ActionId == "M03");
            Assert.That(unaffordable.Button.IsInteractable(), Is.False);
            Assert.That(unaffordable.Availability.text, Is.EqualTo("선택 불가"));
            Assert.That(Workers(unaffordable), Is.EqualTo(Enumerable.Repeat(neutral, 2)));
            Click("Special menu");
            Assert.That(Workers(free).Single(), Is.EqualTo(neutral));
        }

        private static string CurrentWorker()
        {
            string actor = Find<TMP_Text>("HUD").text.Split('\n')[0].Split(' ').Last().TrimEnd('국');
            return "worker_nation_" + actor.ToLowerInvariant();
        }

        private static string[] Workers(ActionSlotView tile) => tile.GetComponentsInChildren<Image>()
                .Where(image => image.name == "WorkerImage" && image.enabled)
                .Select(image =>
                {
                    Assert.That(image.color, Is.EqualTo(Color.white));
                    Assert.That(image.sprite, Is.Not.Null);
                    return image.sprite.name;
                }).ToArray();

        [UnityTest]
        public IEnumerator ProfilePolishFitsMaximumResourceAmountsAndLargeScores()
        {
            var original = UnityEditor.AssetDatabase.LoadAssetAtPath<RulesetDefinition>(
                "Assets/_Game/Data/Rules/Ruleset-v0.3.asset");
            var testRules = Object.Instantiate(original);
            try
            {
                using var serialized = new UnityEditor.SerializedObject(testRules);
                var starting = serialized.FindProperty("starting");
                foreach (string field in new[] { "gold", "oil", "influence", "military" })
                    starting.FindPropertyRelative(field).intValue = int.MaxValue;
                starting.FindPropertyRelative("goldProduction").intValue = 0;
                starting.FindPropertyRelative("oilProduction").intValue = 0;
                starting.FindPropertyRelative("victoryPoints").intValue = 245;
                serialized.ApplyModifiedPropertiesWithoutUndo();
                yield return LoadGame(bootstrap =>
                {
                    SetBootstrapField(bootstrap, "editorManualSeats", true);
                    SetBootstrapField(bootstrap, "ruleset", testRules);
                });

                foreach (var profile in new[] { "Profile A", "Profile B", "Profile C", "Profile D" })
                {
                    var label = Find<RectTransform>(profile).GetComponentInChildren<TMP_Text>();
                    Assert.That(label.text.Split(int.MaxValue.ToString()).Length - 1, Is.EqualTo(4));
                    Assert.That(label.text, Does.Contain("245점"));
                    AssertTextFits(label, 5);
                }
            }
            finally
            {
                Object.Destroy(testRules);
            }
        }

        private static void AssertTextFits(TMP_Text label, int maxLines)
        {
            if (string.IsNullOrWhiteSpace(label.text)) return;
            Canvas.ForceUpdateCanvases();
            label.ForceMeshUpdate();
            Assert.That(label.textInfo.lineCount, Is.LessThanOrEqualTo(maxLines),
                $"{label.transform.parent.name}/{label.name} · {label.text}");
            var bounds = label.rectTransform.rect;
            foreach (var glyph in label.textInfo.characterInfo.Take(label.textInfo.characterCount)
                         .Where(character => character.isVisible))
            {
                const float paddingTolerance = 1f;
                Assert.That(glyph.bottomLeft.x, Is.GreaterThanOrEqualTo(bounds.xMin - paddingTolerance), label.text);
                Assert.That(glyph.topRight.x, Is.LessThanOrEqualTo(bounds.xMax + paddingTolerance), label.text);
                Assert.That(glyph.bottomLeft.y, Is.GreaterThanOrEqualTo(bounds.yMin - paddingTolerance), label.text);
                Assert.That(glyph.topRight.y, Is.LessThanOrEqualTo(bounds.yMax + paddingTolerance), label.text);
            }
        }

        private static void AssertHangulMeshesUse(TMP_FontAsset fallback)
        {
            static bool IsHangul(char value) => value is >= '\uAC00' and <= '\uD7A3';

            Canvas.ForceUpdateCanvases();
            int checkedGlyphs = 0;
            foreach (var label in Object.FindObjectsByType<TextMeshProUGUI>())
            {
                int expectedCount = label.text.Count(IsHangul);
                if (!label.isActiveAndEnabled || expectedCount == 0) continue;

                label.ForceMeshUpdate();
                int renderedCount = 0;
                for (int index = 0; index < label.textInfo.characterCount; index++)
                {
                    var rendered = label.textInfo.characterInfo[index];
                    char expected = label.text[rendered.index];
                    if (!IsHangul(expected)) continue;

                    Assert.That(rendered.character, Is.EqualTo(expected), label.name);
                    Assert.That(rendered.fontAsset, Is.SameAs(fallback), label.name);
                    renderedCount++;
                }
                Assert.That(renderedCount, Is.EqualTo(expectedCount), label.name);
                checkedGlyphs += renderedCount;
            }
            Assert.That(checkedGlyphs, Is.GreaterThan(20));
        }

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
            var firstOrder = Find<Button>("Order 1");
            var firstCaption = firstOrder.GetComponentInChildren<TMP_Text>();
            Assert.That(firstCaption.text, Does.Contain("선택 가능"));
            Click("Order 1");
            Assert.That(firstCaption.text, Does.Contain("내 선택 · 미확정"));
            Click("Confirm order");
            Assert.That(firstOrder.IsInteractable(), Is.False);
            Assert.That(firstCaption.text, Does.Contain("선점 확정"));
            for (int i = 2; i <= 4; i++)
            {
                Click("Order " + i);
                Click("Confirm order");
            }

            Assert.That(hud.text, Does.Contain("발전"));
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
            Assert.That(Find<Button>("ConfirmTurn").interactable, Is.False);
            Click("Normal menu");
            Click("Purchase");
            Click("Close exchange");
            Assert.That(profiles.Select(label => label.text), Is.EqualTo(published));
            Click("Purchase");
            Click("Buy oil");
            Click("Close exchange");
            Assert.That(profiles.Select(label => label.text), Is.Not.EqualTo(published));
            Click("ResetTurn");
            Assert.That(profiles.Select(label => label.text), Is.EqualTo(published));
            Assert.That(hud.text, Is.EqualTo(current));

            PressSlot("R03", slots);
            Click("ConfirmTurn");
            Assert.That(hud.text, Is.Not.EqualTo(current));
            for (int i = 0; i < 3; i++)
            {
                Click("Special menu");
                PressSlot("A04", slots);
                Click("ConfirmTurn");
            }
            Assert.That(hud.text, Is.EqualTo(current));
            Click("Normal menu");
            SetFeedback(screen);
            PressSlot("C04", slots);
            Assert.That(screen.IsPlayingFeedback, Is.True);
            Assert.That(Find<Button>("ConfirmTurn").IsInteractable(), Is.False);
            yield return WaitForFeedback(screen);
            Assert.That(Find<Button>("Reset technology turn").isActiveAndEnabled, Is.True);
            Click("Open technology information");
            Assert.That(Find<RectTransform>("InformationDialog").gameObject.activeInHierarchy, Is.True);
            Click("Close information");
            Assert.That(Find<Button>("Reset technology turn").isActiveAndEnabled, Is.True);
            Assert.That(Find<CanvasGroup>("MainInput").blocksRaycasts, Is.False);
            Assert.That(Find<Button>("ConfirmTurn").IsInteractable(), Is.False);
            Click("Choice 1");
            Assert.That(screen.IsPlayingFeedback, Is.True);
            Click("ResetTurn");
            Assert.That(screen.IsPlayingFeedback, Is.False);
            Assert.That(blocker.gameObject.activeInHierarchy, Is.False);
            Assert.That(Find<Button>("ConfirmTurn").interactable, Is.False);
            Assert.That(status.text, Does.Contain("내 차례"));
        }

        private static Image[] VisibleProfiles(int stage) =>
            Find<RectTransform>("Industry details " + stage).GetComponentsInChildren<Image>()
                .Where(image => image.enabled && image.name.StartsWith("Industry portrait ")).ToArray();

        [UnityTest]
        public IEnumerator DetailArtworkAndHitAreasFollowTheSavedLayout()
        {
            yield return LoadManualGame();
            for (int i = 1; i <= 4; i++) { Click("Order " + i); Click("Confirm order"); }
            foreach (var name in new[] { "ResetTurn", "ConfirmTurn", "Reset order", "Reset technology turn",
                "Confirm order", "Confirm mandatory research" })
            {
                var button = Find<Button>(name);
                var symbol = button.transform.Find("Button symbol").GetComponent<Image>();
                Assert.That(symbol.preserveAspect, Is.True);
                Assert.That(symbol.type, Is.EqualTo(Image.Type.Simple));
                var box = symbol.rectTransform.rect;
                Assert.That(box.width / box.height, Is.EqualTo(symbol.sprite.rect.width / symbol.sprite.rect.height).Within(.02f));
            }
            var menu = Find<RectTransform>("InformationMenu");
            Assert.That(menu.childCount, Is.EqualTo(6));
            Assert.That(menu.GetChild(0).name, Is.EqualTo("Open rulebook"));
            var tab = (RectTransform)menu.GetChild(0);
            var nation = (RectTransform)menu.GetChild(1);
            Assert.That(tab.anchoredPosition.y - tab.rect.height - nation.anchoredPosition.y, Is.EqualTo(24f));
            Assert.That(menu.Cast<RectTransform>().Select(t => t.anchoredPosition.x).Distinct().Count(), Is.EqualTo(1));
            AssertGroupFits(menu.Cast<RectTransform>(), menu, menu.rect, Vector2.one);
            var tabPointer = new PointerEventData(EventSystem.current)
            {
                position = RectTransformUtility.WorldToScreenPoint(null, tab.TransformPoint(tab.rect.center))
            };
            var tabHits = new List<RaycastResult>();
            EventSystem.current.RaycastAll(tabPointer, tabHits);
            Assert.That(tabHits.First().gameObject, Is.EqualTo(tab.gameObject));
            ExecuteEvents.Execute(tab.gameObject, tabPointer, ExecuteEvents.pointerClickHandler);
            Assert.That(Find<RulebookView>("Rulebook").gameObject.activeInHierarchy, Is.True);
            Click("close");
            var dialog = Find<RectTransform>("InformationDialog");
            var close = Find<Button>("Close information");
            Assert.That(close.transition, Is.EqualTo(Selectable.Transition.None));
            Assert.That(close.image.color.a, Is.Zero);
            Assert.That(close.GetComponentInChildren<TMP_Text>(true), Is.Null);
            foreach (string page in new[] { "nation", "ranking", "technology", "industry", "military" })
            {
                Click("Open " + page + " information");
                yield return null;
                Canvas.ForceUpdateCanvases();
                var x = Rect.PointToNormalized(dialog.rect, dialog.InverseTransformPoint(close.transform.position));
                Assert.That(Vector2.Distance(x, new Vector2(.939f, .915f)), Is.LessThan(.002f));
                var pointer = new PointerEventData(EventSystem.current)
                {
                    position = RectTransformUtility.WorldToScreenPoint(null, dialog.TransformPoint(
                        Rect.NormalizedToPoint(dialog.rect, new Vector2(.939f, .915f)))),
                    button = PointerEventData.InputButton.Left
                };
                var hits = new List<RaycastResult>();
                EventSystem.current.RaycastAll(pointer, hits);
                Assert.That(hits.First().gameObject, Is.EqualTo(close.gameObject), page);
                ExecuteEvents.Execute(hits.First().gameObject, pointer, ExecuteEvents.pointerClickHandler);
                Assert.That(dialog.gameObject.activeSelf, Is.False);
            }

            Click("Open industry information");
            var profiles = VisibleProfiles(0);
            Assert.That(profiles.Select(p => p.name.Last()), Is.EqualTo("ABCD".ToCharArray()));
            Assert.That(profiles.All(p => p.preserveAspect && p.sprite && p.rectTransform.anchoredPosition.y ==
                profiles[0].rectTransform.anchoredPosition.y), Is.True);
            for (int stage = 0; stage < 6; stage++)
            {
                if (stage > 0) Assert.That(VisibleProfiles(stage), Is.Empty);
                var label = Find<RectTransform>("Industry details " + stage).GetComponentInChildren<TMP_Text>();
                Assert.That(label.text, Does.Not.Contain("해당 국가 없음"));
                AssertTextFits(label, 3);
                Assert.That(label.rectTransform.anchoredPosition.y - label.rectTransform.rect.height,
                    Is.GreaterThanOrEqualTo(profiles[0].rectTransform.anchoredPosition.y));
            }

            // Use an isolated display fixture, leaving the running match and its private turn untouched.
            var flags = System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance;
            var info = dialog.GetComponent<InformationPanels>();
            var screen = Find<GameScreen>("MainCanvas");
            var palette = (Color[])typeof(GameScreen).GetField("seatColors", flags).GetValue(screen);
            var rules = (RuleSet)typeof(GameScreen).GetField("rules", flags).GetValue(screen);
            var snapshot = new GameSession(rules, new[] { "A", "B", "C", "D" }, 19).Public;
            var render = typeof(InformationPanels).GetMethod("Render", flags);
            for (int i = 0; i < 4; i++)
            {
                typeof(PlayerView).GetField("<Industry>k__BackingField", flags).SetValue(snapshot.Seats[i], 1);
                render.Invoke(info, new object[] { snapshot, null });
                Assert.That(VisibleProfiles(1), Has.Length.EqualTo(i + 1));
                Assert.That(VisibleProfiles(0), Has.Length.EqualTo(3 - i));
            }
            Click("Close information");
            Click("Open technology information");
            var owners = snapshot.Tiles.ToDictionary(pair => pair.Key, pair => pair.Value);
            for (int i = 0; i < 4; i++) owners["T1-0" + (i + 1)] = snapshot.Seats[i].Id;
            owners["T4-01"] = "C";
            typeof(PublicSnapshot).GetField("<Tiles>k__BackingField", flags).SetValue(snapshot, owners);
            foreach (var seat in snapshot.Seats)
                typeof(PlayerView).GetField("<Research>k__BackingField", flags).SetValue(seat, rules.Bounds.MaximumResearch);
            render.Invoke(info, new object[] { snapshot, null });
            foreach (var pair in owners)
            {
                var border = Find<RectTransform>(pair.Key).GetComponent<UnityEngine.UI.Outline>();
                Assert.That(border.enabled, Is.EqualTo(pair.Value != null));
                if (border.enabled) Assert.That(border.effectColor, Is.EqualTo(palette[pair.Value[0] - 'A']));
            }
            var final = Find<RectTransform>("T4-01").GetComponentInChildren<TMP_Text>();
            Assert.That(final.text, Does.Contain("A국 · B국 · C국 · D국"));
            AssertTextFits(final, 4);
            Click("Close information");
        }

        [UnityTest]
        public IEnumerator MilitaryChartsSortSeatsAndExtendIntervals()
        {
            yield return LoadManualGame();
            Click("Open military information");
            var flags = System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance;
            var screen = Find<GameScreen>("MainCanvas");
            var rules = (RuleSet)typeof(GameScreen).GetField("rules", flags).GetValue(screen);
            var snapshot = new GameSession(rules, new[] { "A", "B", "C", "D" }, 19).Public;
            var info = Find<RectTransform>("InformationDialog").GetComponent<InformationPanels>();
            var palette = (Color[])typeof(GameScreen).GetField("seatColors", flags).GetValue(screen);
            var portraits = Enumerable.Range(0, 4).Select(i => Find<Image>("Military portrait " + i).sprite).ToArray();
            void Render(params int[] strengths)
            {
                for (int i = 0; i < strengths.Length; i++)
                    typeof(PlayerView).GetField("<Military>k__BackingField", flags).SetValue(snapshot.Seats[i], strengths[i]);
                typeof(PublicSnapshot).GetField("<MilitaryAfterUpkeep>k__BackingField", flags).SetValue(snapshot, strengths);
                typeof(InformationPanels).GetMethod("Render", flags).Invoke(info, new object[] { snapshot, null });
                Canvas.ForceUpdateCanvases();
            }

            Render(25, 51, 51, 101);
            var order = new[] { 3, 1, 2, 0 };
            var ranges = new[] { "0~25", "26~50", "51~75", "76~100" };
            for (int i = 0; i < order.Length; i++)
            {
                var seat = snapshot.Seats[order[i]];
                Assert.That(Find<TMP_Text>("Military country " + i).color, Is.EqualTo(palette[order[i]]));
                Assert.That(Find<Image>("Military portrait " + i).sprite, Is.EqualTo(portraits[order[i]]));
                var row = Find<RectTransform>("Military row " + i);
                Assert.That(Find<TMP_Text>("Military country " + i).text, Is.EqualTo(seat.Id + "국"));
                Assert.That(Find<TMP_Text>("Strength value " + i).text, Does.EndWith("  " + seat.Military));
                int points = new[] { 6, 1, 1, 0 }[i];
                Assert.That(Find<TMP_Text>("Rank forecast " + i).text, Does.Contain($"1라운드 예상 승점 <color=#FFDA85>+{points}</color>"));
                AssertGroupFits(row.Cast<RectTransform>(), row, row.rect, Vector2.one);
                Assert.That(Find<TMP_Text>("Oil range " + i).text, Is.EqualTo(ranges[i]));
                Assert.That(Find<TMP_Text>("Oil value " + i).text, Is.EqualTo("원유 " + i));
                for (int j = 0; j < 4; j++)
                {
                    var segment = Find<Image>($"Military segment {j}-{i}");
                    Assert.That(segment.color, Is.EqualTo(Find<Image>("Oil bar " + j).color));
                    Assert.That(segment.rectTransform.anchorMax.x, Is.EqualTo(Mathf.Clamp01((seat.Military - j * 25) / 25f)));
                }
            }
            var scroll = Find<ScrollRect>("Military scroll");
            var fixedPosition = Find<Image>("Military portrait 0").transform.position;
            Assert.That(scroll.GetComponent<RectMask2D>().isActiveAndEnabled, Is.True);
            scroll.OnScroll(new PointerEventData(EventSystem.current) { scrollDelta = Vector2.down * 2 });
            yield return null;
            Assert.That(scroll.content.anchoredPosition.x, Is.LessThan(0));
            Click("Next intervals");
            Assert.That(scroll.content.anchoredPosition.x, Is.LessThan(-428));
            Assert.That(Find<Image>("Military portrait 0").transform.position, Is.EqualTo(fixedPosition));
            scroll.horizontalNormalizedPosition = 1;
            yield return null;
            Canvas.ForceUpdateCanvases();
            Assert.That(Find<TMP_Text>("Oil range 3").text, Is.EqualTo("101~125"));
            Assert.That(Find<TMP_Text>("Oil value 3").text, Is.EqualTo("원유 4"));
            Assert.That(Find<Image>("Military segment 3-0").rectTransform.anchorMax.x, Is.EqualTo(.04f));
            Render(10, 0, 0, 0);
            Assert.That(Find<Image>("Military segment 0-0").rectTransform.rect.width / scroll.viewport.rect.width,
                Is.EqualTo(.2f).Within(.002f));
            Render(0, 0, 0, 0);
            Assert.That(Find<Image>("Military segment 0-0").rectTransform.rect.width, Is.Zero);
            Assert.That(Find<TMP_Text>("Oil range 0").text, Is.EqualTo("0~25"));
            Click("Close information");
        }

        [UnityTest]
        public IEnumerator SavedInformationMenusShowReadOnlyDetails()
        {
            yield return LoadManualGame();
            var screen = Find<GameScreen>("MainCanvas");
            var portField = typeof(GameScreen).GetField("port",
                System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic);
            var initial = ((GameSession.ActorPort)portField.GetValue(screen)).Public;
            var nations = Find<Button>("Open nation information");
            var dialog = Find<RectTransform>("InformationDialog");
            Assert.That(nations.IsInteractable(), Is.True);
            nations.onClick.Invoke();
            Assert.That(dialog.gameObject.activeInHierarchy, Is.True);
            Click("Close information");
            Assert.That(dialog.gameObject.activeInHierarchy, Is.False);

            for (int i = 1; i <= 4; i++)
            {
                Click("Order " + i);
                Click("Confirm order");
            }
            var port = (GameSession.ActorPort)portField.GetValue(screen);
            var before = port.Public;
            var active = port.Active;
            Assert.That(before.Version, Is.GreaterThan(initial.Version));
            TMP_Text[] Details(string page) => Find<RectTransform>(page).GetComponentsInChildren<TMP_Text>()
                .Where(label => label.name == "Details").ToArray();

            Click("Open nation information");
            Assert.That(dialog.gameObject.activeInHierarchy, Is.True);
            Assert.That(Find<CanvasGroup>("MainInput").blocksRaycasts, Is.False);
            var summaries = Details("NationsPage");
            Assert.That(summaries.Length, Is.EqualTo(4));
            Assert.That(summaries.Count(label => label.text.Contains("내 차례 상태")), Is.EqualTo(1));
            Assert.That(summaries.All(label => label.text.Contains("가용 일꾼") && label.text.Contains("보유 기술")), Is.True);
            Find<Button>("ResetTurn").onClick.Invoke();
            Find<Button>("ConfirmTurn").onClick.Invoke();
            Assert.That(port.Active.Token, Is.EqualTo(active.Token));
            Click("Close information");
            Assert.That(Find<CanvasGroup>("MainInput").blocksRaycasts, Is.True);

            Click("Open ranking information");
            Assert.That(Details("RankingPage").Count(label => label.text.Contains("공동 1위")), Is.EqualTo(4));
            Click("Close information");
            Click("Open technology information");
            var tiles = Details("TechnologiesPage");
            Assert.That(tiles.Length, Is.EqualTo(13));
            Assert.That(tiles.All(label => !label.text.Contains("미선점") &&
                !label.GetComponentInParent<UnityEngine.UI.Outline>(true).enabled), Is.True);
            foreach (var tile in tiles) AssertTextFits(tile, 4);
            Assert.That(tiles.Single(label => label.text.Contains("특이점 돌파")).text, Does.Contain("최종 위치 도달"));
            Click("Close information");
            Click("Open industry information");
            Assert.That(Details("IndustryPage").Length, Is.EqualTo(6));
            Assert.That(Details("IndustryPage").Any(label => label.text.Contains("기본 비용 · 35G")), Is.True);
            Click("Close information");
            Assert.That(port.Public, Is.SameAs(before));
            Assert.That(port.Active.Token, Is.EqualTo(active.Token));

            Click("Purchase");
            Find<TMP_InputField>("Quantity").text = "2";
            Assert.That(Find<TMP_Text>("Oil purchase quote").text, Does.Contain("개당 30G").And.Contain("총 60G").And.Contain("최대"));
            Assert.That(Find<TMP_Text>("Influence purchase quote").text, Does.Contain("수량 2개"));
            Click("Close exchange");
            Assert.That(port.Public, Is.SameAs(before));
        }

        [UnityTest]
        public IEnumerator MainMenuOpensRulebookAndTutorialThenStartsMatch()
        {
            Assert.That(SceneUtility.GetScenePathByBuildIndex(0), Is.EqualTo("Assets/_Game/Scenes/MainMenu.unity"));
            yield return SceneManager.LoadSceneAsync(0);
            yield return null;

            IEnumerator Press(string name)
            {
                yield return null;
                var button = GameObject.Find(name).GetComponent<Button>();
                Assert.That(button.IsInteractable(), Is.True, name);
                var pointer = new PointerEventData(EventSystem.current)
                {
                    position = RectTransformUtility.WorldToScreenPoint(null, button.transform.position)
                };
                var hits = new List<RaycastResult>();
                EventSystem.current.RaycastAll(pointer, hits);
                Assert.That(hits, Is.Not.Empty, name);
                Assert.That(hits[0].gameObject, Is.EqualTo(button.gameObject), name);
                Assert.That(button.colors.highlightedColor, Is.Not.EqualTo(button.colors.normalColor));
                Assert.That(button.colors.pressedColor, Is.Not.EqualTo(button.colors.highlightedColor));
                ExecuteEvents.Execute(button.gameObject, pointer, ExecuteEvents.pointerEnterHandler);
                ExecuteEvents.Execute(button.gameObject, pointer, ExecuteEvents.pointerDownHandler);
                ExecuteEvents.Execute(button.gameObject, pointer, ExecuteEvents.pointerUpHandler);
                ExecuteEvents.Execute(button.gameObject, pointer, ExecuteEvents.pointerClickHandler);
            }

            var background = Find<Image>("MenuBackground");
            Assert.That(background.rectTransform.anchorMin, Is.EqualTo(Vector2.zero));
            Assert.That(background.rectTransform.anchorMax, Is.EqualTo(Vector2.one));
            var content = Find<RectTransform>("PageContent");
            Assert.That(content.childCount, Is.EqualTo(10));
            var sample = Find<Image>("victory_points").sprite;
            Assert.That(sample, Is.Not.Null);

            void CheckSlot(Image slot)
            {
                Assert.That(slot.isActiveAndEnabled && slot.preserveAspect && !slot.raycastTarget, Is.True, slot.name);
                var rect = slot.rectTransform.rect;
                Assert.That(rect.width > 0 && rect.height > 0, Is.True, slot.name);
                var original = slot.sprite;
                slot.sprite = null;
                Canvas.ForceUpdateCanvases();
                Assert.That(slot.canvasRenderer.GetMesh().vertexCount, Is.Zero, slot.name);
                slot.sprite = sample;
                Canvas.ForceUpdateCanvases();
                Assert.That(slot.canvasRenderer.GetMesh().vertexCount, Is.GreaterThan(0), slot.name);
                Assert.That(slot.rectTransform.rect, Is.EqualTo(rect), slot.name);
                slot.sprite = original;
            }

            CheckSlot(background);
            var slots = new HashSet<string>();
            yield return Press("rules");
            for (int i = 1; i <= 10; i++)
            {
                yield return null;
                Assert.That(Find<TMP_Text>("PageCounter").text, Is.EqualTo($"{i} / 10"));
                var page = content.Cast<Transform>().Single(child => child.gameObject.activeSelf);
                Assert.That(page.GetSiblingIndex(), Is.EqualTo(i - 1));
                AssertHangulMeshesUse(page.Find("Heading").GetComponent<TMP_Text>().font);
                foreach (var label in page.GetComponentsInChildren<TMP_Text>())
                {
                    Assert.That(label.isTextOverflowing, Is.False, label.text);
                    Assert.That(label.textBounds.size.x, Is.LessThanOrEqualTo(label.rectTransform.rect.width + 2), label.text);
                    Assert.That(label.preferredHeight, Is.LessThanOrEqualTo(label.rectTransform.rect.height + 1), label.text);
                }
                foreach (var filter in page.GetComponentsInChildren<EmptySpriteFilter>())
                {
                    var slot = filter.GetComponent<Image>();
                    CheckSlot(slot);
                    slots.Add(slot.name.Substring(0, 5));
                }
                Assert.That(Find<Button>("previous").IsInteractable(), Is.EqualTo(i > 1));
                Assert.That(Find<Button>("next").IsInteractable(), Is.EqualTo(i < 10));
                if (i < 10) yield return Press("next");
            }
            Assert.That(slots, Is.EquivalentTo(Enumerable.Range(1, 13).Select(id => $"SS-{id:00}")));
            yield return Press("previous");
            Assert.That(Find<TMP_Text>("PageCounter").text, Is.EqualTo("9 / 10"));
            yield return Press("close");
            yield return Press("rules");
            Assert.That(Find<TMP_Text>("PageCounter").text, Is.EqualTo("1 / 10"));

            var next = Find<Button>("next");
            var previous = Find<Button>("previous");
            for (int i = 0; i < 15; i++) next.onClick.Invoke();
            Assert.That(Find<TMP_Text>("PageCounter").text, Is.EqualTo("10 / 10"));
            for (int i = 0; i < 15; i++) previous.onClick.Invoke();
            Assert.That(content.Cast<Transform>().Single(child => child.gameObject.activeSelf), Is.EqualTo(content.GetChild(0)));
            Assert.That(Find<TMP_Text>("PageCounter").text, Is.EqualTo("1 / 10"));

            yield return Press("close");
            yield return Press("tutorial");
            Assert.That(Find<TMP_Text>("Message").text, Is.EqualTo("아직 준비중입니다."));
            yield return Press("accept");
            yield return Press("play");
            yield return null;
            yield return null;
            Assert.That(SceneManager.GetActiveScene().path, Is.EqualTo("Assets/_Game/Scenes/Game.unity"));
            Assert.That(Find<GameScreen>("MainCanvas").isActiveAndEnabled, Is.True);
            Assert.That(Find<TMP_Text>("HUD").text, Is.Not.Empty);
        }

        [UnityTest]
        public IEnumerator ReenteringBuiltInGameSceneStartsFreshSession()
        {
            const string gamePath = "Assets/_Game/Scenes/Game.unity";
            Assert.That(SceneUtility.GetScenePathByBuildIndex(1), Is.EqualTo(gamePath));
            yield return LoadManualGame(useBuildIndex: true);

            var previousScene = SceneManager.GetActiveScene();
            var previousScreen = Find<GameScreen>("MainCanvas");
            var initialHud = Find<TMP_Text>("HUD").text;
            var initialProfiles = ReadProfiles(previousScreen);
            Assert.That(initialHud, Does.Contain("행동순서 선택"));
            Assert.That(initialProfiles.Length, Is.EqualTo(4));
            Assert.That(Find<Image>("Modal blocker").gameObject.activeInHierarchy, Is.True);

            for (int i = 1; i <= 4; i++)
            {
                Click("Order " + i);
                Click("Confirm order");
            }

            Assert.That(Find<TMP_Text>("HUD").text, Does.Contain("발전"));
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

            var caption = Find<Button>("Order 1").GetComponentInChildren<TMP_Text>();
            Click("Order 1");
            Assert.That(hud.text, Is.EqualTo(initialHud));
            Assert.That(caption.text, Does.Contain("내 선택 · 미확정"));
            Click("Reset order");
            Assert.That(caption.text, Does.Contain("선택 가능"));
            Click("Order 1");
            Click("Confirm order");
            Assert.That(Find<Button>("Order 1").IsInteractable(), Is.False);
            Assert.That(Find<Button>("Order 2").IsInteractable(), Is.True);
        }

        internal static IEnumerator WaitForFeedback(GameScreen screen)
        {
            float deadline = Time.realtimeSinceStartup + 8;
            while (screen.IsPlayingFeedback)
            {
                Assert.That(Time.realtimeSinceStartup, Is.LessThan(deadline));
                yield return null;
            }
        }

        private static void SetFeedback(GameScreen screen, float seconds = .15f) =>
            typeof(GameScreen).GetField("actionSeconds", System.Reflection.BindingFlags.Instance |
                System.Reflection.BindingFlags.NonPublic).SetValue(screen, seconds);

        private static IEnumerator LoadManualGame(bool useBuildIndex = false) =>
            LoadGame(bootstrap => SetBootstrapField(bootstrap, "editorManualSeats", true), useBuildIndex);

        internal static IEnumerator LoadGame(System.Action<GameScreenBootstrap> configure = null, bool useBuildIndex = false, bool feedback = false)
        {
            const string path = "Assets/_Game/Scenes/Game.unity";
            void Configure(Scene scene, LoadSceneMode mode)
            {
                if (scene.path != path) return;
                // Existing synchronous button tests exercise the instant presentation path.
                if (!feedback)
                    typeof(GameScreen).GetField("actionSeconds", System.Reflection.BindingFlags.Instance |
                        System.Reflection.BindingFlags.NonPublic).SetValue(Object.FindObjectsByType<GameScreen>().Single(), 0f);
                configure?.Invoke(Object.FindObjectsByType<GameScreenBootstrap>().Single());
            }

            SceneManager.sceneLoaded += Configure;
            try
            {
                yield return useBuildIndex ? SceneManager.LoadSceneAsync(SceneUtility.GetBuildIndexByScenePath(path), LoadSceneMode.Single)
                    : EditorSceneManager.LoadSceneAsyncInPlayMode(path, new LoadSceneParameters(LoadSceneMode.Single));
                yield return null;
            }
            finally
            {
                SceneManager.sceneLoaded -= Configure;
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
            Assert.That(declare.GetComponentInChildren<TMP_Text>().text, Does.Contain("유지비"));
            PressSlot("S01", slots);
            Assert.That(Workers(s01), Is.Not.Empty.And.All.EqualTo(CurrentWorker()));
            Assert.That(s01.Occupant.text, Does.Contain("예약").And.Contain("icon_nation_"));
            Assert.That(acquire.IsInteractable(), Is.False);
            Click("ConfirmTurn");
            for (int stage = 0; stage < 2; stage++)
            {
                for (int seat = 0; seat < 3; seat++)
                {
                    var free = slots.Single(slot => slot.ActionId == "A04");
                    PressSlot("A04", slots);
                    Assert.That(Workers(free).Single(), Is.EqualTo(CurrentWorker()));
                    Click("ConfirmTurn");
                    Assert.That(Workers(free).Single(), Is.EqualTo("worker_slot_empty"));
                }
                Click("Normal menu");
                PressSlot(stage == 0 ? "A03" : "A02", slots);
                Click("Special menu");
                if (stage == 0) Click("ConfirmTurn");
            }
            Assert.That(acquire.IsInteractable(), Is.True);
            Click("Normal menu");
            Assert.That(Find<TMP_Text>("Board notice").text, Does.Contain("특수 행동 발동 가능").And.Contain("거래소 인수"));
            Assert.That(acquire.gameObject.activeInHierarchy, Is.False);
            Click("Special menu");
            Click("Acquire exchange");
            Assert.That(s01.Availability.text, Does.Contain("폐쇄"));
            Assert.That(Workers(s01), Is.Not.Empty.And.All.EqualTo("worker_slot_empty"));
            Assert.That(exchange.text, Does.Not.Contain("없음"));
            Assert.That(acquire.IsInteractable(), Is.False);
            Click("ResetTurn");
            Assert.That(exchange.text, Does.Contain("없음"));
            Assert.That(s01.Occupant.text, Does.Contain("예약").And.Contain("icon_nation_"));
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
            Assert.That(war.GetComponentInChildren<TMP_Text>().text, Does.Contain("원유 2 + 골드 30"));
            SetFeedback(Find<GameScreen>("MainCanvas"), .08f);
            Click("Declare war");
            Assert.That(Find<GameScreen>("MainCanvas").IsPlayingFeedback, Is.True);
            Assert.That(Find<Button>("Purchase").IsInteractable(), Is.False);
            Assert.That(war.IsInteractable(), Is.False);
            Assert.That(Find<Button>("ResetTurn").IsInteractable(), Is.True);
            var screen = Find<GameScreen>("MainCanvas");
            Assert.That(Find<TMP_Text>("Military Result").isActiveAndEnabled, Is.False);
            winner.PublicChanged += () => screen.PlayConfirmed(session.Public);
            foreach (var field in new[] { "changeSeconds", "militaryVictorySeconds" })
                typeof(GameScreen).GetField(field, System.Reflection.BindingFlags.Instance |
                    System.Reflection.BindingFlags.NonPublic).SetValue(screen, .12f);
            Click("ConfirmTurn");
            Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.Ended));
            Assert.That(screen.IsPlayingFeedback, Is.True);
            Assert.That(Find<TMP_Text>("Military Result").isActiveAndEnabled, Is.False);
            yield return WaitForFeedback(screen);
            Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.Ended));
            var result = Find<TMP_Text>("Military Result");
            Assert.That(result.gameObject.activeInHierarchy, Is.True);
            Assert.That(result.text, Does.Contain("군사 즉시 승리").And.Contain("선포 확정 시점"));
            yield return CheckFinalDetails(screen, session.Public);
            Assert.That(Find<Button>("ConfirmTurn").IsInteractable(), Is.False);
        }

        private static IEnumerator CheckFinalDetails(GameScreen screen, PublicSnapshot state)
        {
            for (int i = 0; i < state.Result.Ranking.Count; i++)
            {
                var id = state.Result.Ranking[i];
                var seat = state.Seats.Single(s => s.Id == id);
                Assert.That(seat.VictoryPointsBySource.Values.Sum(), Is.EqualTo(seat.VictoryPoints));
                var bar = Find<TMP_Text>($"Final rank {i + 1}").transform.Find($"Score bar {i + 1}");
                var total = bar.Find("Score total").GetComponent<TMP_Text>();
                Assert.That(total.text, Does.Contain($"{seat.VictoryPoints}점"));
                float width = bar.GetComponentsInChildren<Image>().Sum(image => image.rectTransform.rect.width);
                float axis = ((RectTransform)bar).rect.width - total.rectTransform.rect.width;
                Assert.That(width, Is.EqualTo(axis * seat.VictoryPoints / Mathf.Max(1, state.Seats.Max(p => p.VictoryPoints))).Within(.01f));
                Assert.That(Find<TMP_Text>($"Final rank {i + 1}").text,
                    Does.Contain($"{i + 1}. {id}국").And.Contain($"{seat.VictoryPoints}점"));
            }
            void PointerClick(string name)
            {
                Canvas.ForceUpdateCanvases();
                var target = Find<Button>(name);
                var rect = (RectTransform)target.transform;
                var pointer = new PointerEventData(EventSystem.current)
                {
                    position = RectTransformUtility.WorldToScreenPoint(null, rect.TransformPoint(rect.rect.center)),
                    button = PointerEventData.InputButton.Left
                };
                var hits = new List<RaycastResult>();
                EventSystem.current.RaycastAll(pointer, hits);
                Assert.That(hits, Is.Not.Empty, name);
                Assert.That(hits[0].gameObject, Is.EqualTo(target.gameObject), name);
                ExecuteEvents.Execute(target.gameObject, pointer, ExecuteEvents.pointerClickHandler);
            }
            foreach (string page in new[] { "nation", "ranking", "technology", "industry", "military" })
            {
                yield return null;
                PointerClick($"Open {page} information");
                yield return null;
                Assert.That(Find<RectTransform>("InformationDialog").gameObject.activeInHierarchy, Is.True);
                if (page == "military")
                {
                    Assert.That(Find<TMP_Text>("Strength value 0").text, Does.EndWith("  " + state.Seats.Max(s => s.Military)));
                    Assert.That(Find<TMP_Text>("Rank forecast 0").text, Is.Empty);
                }
                PointerClick("Close information");
                yield return null;
                Assert.That(Find<RectTransform>("InformationDialog").gameObject.activeSelf, Is.False);
                screen.PlayConfirmed(state);
                Assert.That(screen.IsPlayingFeedback, Is.False);
                Assert.That(Find<Button>("New game").isActiveAndEnabled, Is.True);
            }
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
            var turnControls = Find<RectTransform>("TurnControls");
            var informationMenu = Find<RectTransform>("InformationMenu");
            var buttons = new[] { Find<RectTransform>("ResetTurn"), Find<RectTransform>("ConfirmTurn") };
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
            AssertPlacement(buttons[0], Vector2.zero, Vector2.up, new Vector2(0, .5f));
            AssertPlacement(buttons[1], Vector2.right, Vector2.one, new Vector2(1, .5f));
            foreach (var button in buttons)
            {
                Assert.That(button.anchoredPosition, Is.EqualTo(Vector2.zero));
                Assert.That(button.sizeDelta, Is.EqualTo(new Vector2(154, 0)));
            }

            var panels = new[] { normal, special, Find<RectTransform>("Agenda panel"),
                Find<RectTransform>("Industry panel"), Find<RectTransform>("Military upkeep panel"), Find<RectTransform>("Military Result") };
            var controls = menus.Append(status).Append(Find<RectTransform>("Board notice")).ToArray();
            foreach (var item in panels.Concat(controls))
                Assert.That(item.parent, Is.EqualTo(area), item.name);
            Assert.That(turnControls.parent, Is.EqualTo(Find<RectTransform>("MainInput")));
            Assert.That(turnControls.IsChildOf(main), Is.True);
            AssertPlacement(turnControls, Vector2.right, Vector2.right, Vector2.right);
            Assert.That(turnControls.anchoredPosition, Is.EqualTo(new Vector2(-390, 30)));
            Assert.That(turnControls.sizeDelta, Is.EqualTo(new Vector2(320, 60)));
            Assert.That(informationMenu.parent, Is.EqualTo(popup));
            AssertPlacement(informationMenu, Vector2.zero, Vector2.zero, Vector2.zero);
            foreach (var button in buttons) Assert.That(button.parent, Is.EqualTo(turnControls));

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
                var board = profiles.Concat(new[] { hud, exchange, tracks, area, turnControls }).ToArray();
                AssertGroupFits(board, main, canvas, resolution);
                var menuBounds = ResolveBounds(informationMenu, popup, canvas);
                AssertContained(menuBounds, canvas, $"Information menu at {resolution}");
                foreach (var region in board)
                    Assert.That(menuBounds.Overlaps(ResolveBounds(region, main, canvas)), Is.False, region.name);
                AssertGroupFits(informationMenu.Cast<RectTransform>(), informationMenu, menuBounds, resolution);
                AssertGroupFits(buttons, turnControls, ResolveBounds(turnControls, main, canvas), resolution);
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
                    if (dialog.name == "Choose a technology" || dialog.name == "Select action order")
                        AssertGroupFits(dialog.Cast<RectTransform>(), dialog, bounds, resolution);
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

            Assert.That(Find<TMP_Text>("Chair name").text, Does.Contain("의장 " + session.Public.Chair + "국"));
            Assert.That(Find<Image>("Chair portrait").sprite, Is.Not.Null);
            var summary = Find<TMP_Text>("Agenda Summary");
            Assert.That(summary.text, Does.Contain("국제 기술 협력").And.Contain("의장").And.Contain("현재 투표국"));
            Assert.That(Find<TMP_Text>("Yes effect").text, Does.Contain("연구 1칸 전진"));
            Assert.That(Find<TMP_Text>("No effect").text, Does.Contain("반대 시 효과"));
            var purchase = Find<Button>("Purchase");
            var mainInput = Find<CanvasGroup>("MainInput");
            string agenda = summary.text;
            Click("Purchase");
            Assert.That(mainInput.blocksRaycasts, Is.False);
            Click("Buy influence");
            Click("Close exchange");
            Click("Vote no");
            var quantity = Find<TMP_InputField>("Vote quantity");
            quantity.text = "2";
            Click("Increase vote quantity");
            Assert.That(quantity.text, Is.EqualTo("3"));
            Click("Decrease vote quantity");
            Assert.That(quantity.text, Is.EqualTo("2"));
            Assert.That(Find<TMP_Text>("Vote draft").text, Does.Contain("반대 2"));
            Assert.That(summary.text, Is.EqualTo(agenda));
            Assert.That(Find<TMP_Text>("Ballot 4").text, Does.Contain("2표 미확정"));
            Assert.That(Find<Image>("noBar").rectTransform.anchorMin.x, Is.Zero);
            Assert.That(session.Public.Votes, Is.Empty);
            Click("ResetTurn");
            Assert.That(Find<TMP_Text>("Ballot 4").text, Is.Empty);
            Assert.That(Find<Image>("noBar").rectTransform.anchorMin.x, Is.EqualTo(.5f));
            Assert.That(quantity.text, Is.EqualTo("0"));
            Assert.That(Find<Button>("ConfirmTurn").IsInteractable(), Is.False);
            Click("Vote yes");
            quantity.text = "1";
            Assert.That(Find<TMP_Text>("Vote draft").text, Does.Contain("찬성 1"));
            Click("ConfirmTurn");
            Assert.That(summary.text, Does.Contain("찬성 1"));

            for (int i = 0; i < 3; i++)
            {
                Click("Vote no");
                Click("ConfirmTurn");
            }
            Assert.That(summary.text, Does.Contain("찬성 가결").And.Contain("반대 0표 확정"));
            Assert.That(session.Public.Phase, Is.EqualTo(MatchPhase.AgendaResearch));
            Assert.That(mainInput.blocksRaycasts, Is.False);
            Assert.That(purchase.IsInteractable(), Is.False);
            Assert.That(Find<Button>("Confirm mandatory research").IsInteractable(), Is.False);
            var technology = Find<RectTransform>("Choose a technology");
            var illustrations = technology.GetComponentsInChildren<Image>()
                .Where(image => image.name == "Technology artwork" && image.enabled).ToArray();
            Assert.That(illustrations, Has.Length.EqualTo(4));
            Assert.That(illustrations.All(image => image.sprite != null), Is.True);
            void ChooseOilTile()
            {
                var choice = technology.GetComponentsInChildren<Button>().Single(button =>
                    button.GetComponentInChildren<TMP_Text>().text.StartsWith("에너지 개발"));
                Assert.That(choice.IsInteractable(), Is.True);
                choice.onClick.Invoke();
            }

            void CheckOilBorder(bool expected)
            {
                Click("Open technology information");
                Assert.That(Find<RectTransform>("T1-02").GetComponent<UnityEngine.UI.Outline>().enabled, Is.EqualTo(expected));
                Click("Close information");
            }
            ChooseOilTile();
            CheckOilBorder(true);
            Assert.That(session.Public.Tiles["T1-02"], Is.Null);
            Click("Reset technology turn");
            Assert.That(Find<Button>("Confirm mandatory research").IsInteractable(), Is.False);
            CheckOilBorder(false);
            ChooseOilTile();
            CheckOilBorder(true);
            Assert.That(mainInput.blocksRaycasts, Is.False);
            Click("Confirm mandatory research");
            Assert.That(session.Public.Tiles["T1-02"], Is.EqualTo(session.Public.Order[0]));
            Assert.That(Find<TMP_Text>("Status").text, Does.Contain("산업 단계"));
            Assert.That(Find<Button>("ConfirmTurn").IsInteractable(), Is.False);
            Assert.That(mainInput.blocksRaycasts, Is.True);
            Click("Open technology information");
            var acquired = Find<RectTransform>("T1-02").GetComponentInChildren<TMP_Text>();
            Assert.That(acquired.text, Does.Not.Contain("획득국"));
            Assert.That(acquired.GetComponentInParent<UnityEngine.UI.Outline>(true).enabled, Is.True);
            Click("Close information");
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
            var treasury = slots.Single(slot => slot.ActionId == "A02");
            string owner = CurrentWorker();
            PressSlot("A02", slots);
            Click("ConfirmTurn");
            Assert.That(Workers(treasury).Single(), Is.EqualTo(owner));
            Click("Special menu");
            for (int i = 1; i < 19; i++)
            {
                PressSlot("A04", slots);
                Click("ConfirmTurn");
            }
            SetFeedback(screen);
            PressSlot("A04", slots);
            var field = typeof(GameScreen).GetField("playback",
                System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic);
            var placement = field.GetValue(screen);
            Click("ConfirmTurn");
            Assert.That(field.GetValue(screen), Is.SameAs(placement));
            float deadline = Time.realtimeSinceStartup + 8;
            while (field.GetValue(screen) == placement)
            {
                Assert.That(Time.realtimeSinceStartup, Is.LessThan(deadline));
                yield return null;
            }
            Assert.That(screen.IsPlayingFeedback, Is.True);
            var settlement = (IReadOnlyList<ConfirmedAction>)field.GetValue(screen);
            Assert.That(settlement.Single().Move, Is.EqualTo(Move.Confirm));
            Assert.That(settlement.Single().Changes.Select(c => c.Stat),
                Is.EqualTo(new[] { PlayerStat.VictoryPoints }.Concat(Enumerable.Repeat(PlayerStat.Influence, 4))));
            yield return WaitForFeedback(screen);
            for (int i = 0; i < 4; i++)
            {
                Click("Vote no");
                Click("ConfirmTurn");
                Assert.That(screen.IsPlayingFeedback, Is.EqualTo(i == 3));
            }
            for (int i = 4; i < 8; i++)
                Assert.That(Find<TMP_Text>("Ballot " + i).text, Does.Contain("0표").And.Not.Contain("미확정"));
            Assert.That(Find<TMP_Text>("Agenda Summary").text, Does.Contain("동률"));
            yield return WaitForFeedback(screen);
            SetFeedback(screen, 0);

            Assert.That(Find<TMP_Text>("Board notice").text, Does.Contain("안건 무효 · 동률"));
            var summary = Find<TMP_Text>("Industry Summary");
            var hud = Find<TMP_Text>("HUD");
            var confirm = Find<Button>("ConfirmTurn");
            var purchase = Find<Button>("Purchase");
            var advance = Find<Button>("Advance industry");
            var mainInput = Find<CanvasGroup>("MainInput");
            var stageOne = Find<RectTransform>("Industry 1").GetComponentsInChildren<TMP_Text>()
                .Single(label => label.gameObject.name == "Seats");
            string first = hud.text.Split('\n')[0].Split(' ').Last().TrimEnd('국');
            Assert.That(summary.text, Does.Contain("산업 차례 · " + first + "국").And.Contain("현재 0단계")
                .And.Contain("→ 1단계").And.Contain("35G").And.Contain("승점 +3").And.Contain("발전 가능"));
            Assert.That(summary.text, Does.Not.Contain("보유 자원").And.Not.Contain("기본 비용").And.Not.Contain("적용 할인"));
            Assert.That(summary.text.Split("35G").Length, Is.EqualTo(2));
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
            Assert.That(summary.text, Does.Contain("발전 완료"));
            Assert.That(stageOne.text, Does.Contain($"icon_nation_{first.ToLowerInvariant()}"));
            Assert.That(advance.IsInteractable(), Is.False);
            Assert.That(purchase.IsInteractable(), Is.True);
            Click("Open industry information");
            Assert.That(VisibleProfiles(1).Single().name, Is.EqualTo("Industry portrait " + first));
            Assert.That(VisibleProfiles(0), Has.Length.EqualTo(3));
            Click("Close information");
            Click("ResetTurn");
            Click("Open industry information");
            Assert.That(VisibleProfiles(1), Is.Empty);
            Assert.That(VisibleProfiles(0), Has.Length.EqualTo(4));
            Click("Close information");
            Assert.That(stageOne.text, Is.Empty);
            Assert.That(confirm.IsInteractable(), Is.False);
            SetFeedback(screen);
            Click("Advance industry");
            Assert.That(screen.IsPlayingFeedback, Is.True);
            Assert.That(confirm.IsInteractable(), Is.True);
            Click("ConfirmTurn");
            confirm.onClick.Invoke();
            Assert.That(confirm.IsInteractable(), Is.False);
            Assert.That(confirm.GetComponentInChildren<TMP_Text>().text, Does.Contain("완료"));
            Assert.That(Find<Button>("ResetTurn").IsInteractable(), Is.False);
            Click("Open industry information");
            Assert.That(VisibleProfiles(1).Single().name, Is.EqualTo("Industry portrait " + first));
            Click("Close information");
            Click("Open military information");
            yield return WaitForFeedback(screen);
            Assert.That(Find<RectTransform>("MilitaryPage").gameObject.activeInHierarchy, Is.True);
            Click("Close information");
            SetFeedback(screen, 0);
            Assert.That(stageOne.text, Does.Contain($"icon_nation_{first.ToLowerInvariant()}"));
            Click("Open industry information");
            Assert.That(VisibleProfiles(0), Has.Length.EqualTo(3));
            Assert.That(VisibleProfiles(1).Single().name, Is.EqualTo("Industry portrait " + first));
            Click("Close information");
            Click("Open ranking information");
            var industryScore = Find<RectTransform>("RankingPage").GetComponentsInChildren<TMP_Text>()
                .Single(label => label.text.Contains(first + "국 · 3점"));
            Assert.That(industryScore.text, Does.Contain("산업 1단계 +3점"));
            Click("Close information");

            for (int i = 0; i < 3; i++)
            {
                Assert.That(summary.text, Does.Not.Contain("산업 차례 · " + first + "국"));
                Click("Pass industry");
                Assert.That(summary.text, Does.Contain("패스 선택"));
                Assert.That(advance.IsInteractable(), Is.False);
                if (i == 0)
                {
                    Click("Purchase");
                    Click("Buy influence");
                    Click("Close exchange");
                }
                Click("ConfirmTurn");
            }

            Assert.That(summary.gameObject.activeInHierarchy, Is.False);
            Assert.That(hud.text, Does.Contain("라운드 2").And.Contain("행동순서 선택"));
            Assert.That(mainInput.blocksRaycasts, Is.False);
            Assert.That(confirm.IsInteractable(), Is.False);
            Assert.That(purchase.IsInteractable(), Is.False);
            for (int i = 1; i <= 4; i++)
            {
                Click("Order " + i);
                Click("Confirm order");
            }
            Assert.That(hud.text, Does.Contain("라운드 2").And.Contain("발전"));
            Assert.That(mainInput.blocksRaycasts, Is.True);
            Assert.That(Workers(treasury).Single(), Is.EqualTo("worker_slot_empty"));
            PressSlot("P01", slots);
            Click("ConfirmTurn");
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

            var title = Find<TMP_Text>("Transition title");
            foreach (var field in new[] { "phaseSeconds", "roundSeconds", "endSeconds", "groupSeconds", "changeSeconds" })
                typeof(GameScreen).GetField(field, System.Reflection.BindingFlags.Instance |
                    System.Reflection.BindingFlags.NonPublic).SetValue(screen, .08f);
            void Publish()
            {
                bool roundStep = session.Public.Actions.Last().RoundReport != null;
                SetFeedback(screen, roundStep ? .08f : 0);
                screen.PlayConfirmed(session.Public);
                SetFeedback(screen, 0);
                BindCurrent();
            }
            session.BindSeat(0).PublicChanged += Publish;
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
                yield return WaitForFeedback(screen);
                Assert.That(title.text, Does.Contain("발전 단계"));
                for (int i = 0; i < 4; i++)
                {
                    Send(Move.Place, target: round == 6 && i == 0 ? "R01" : "A04");
                    while (Current().Active.ChoiceId != System.Guid.Empty)
                    {
                        var actor = Current();
                        var view = actor.Active;
                        Assert.That(actor.Submit(new Command(view.MatchId, view.Preview.Actor, view.Turn, view.Token,
                            System.Guid.NewGuid(), Move.ChooseTechnology, 0, view.TechnologyChoices[0], view.ChoiceId)), Is.Null);
                    }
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

                yield return WaitForFeedback(screen);
                if (round == 1)
                {
                    yield return null;
                    string first = session.Public.Actor;
                    Assert.That(summary.isActiveAndEnabled, Is.True);
                    Assert.That(summary.text, Does.Contain(first).And.Contain("보유 원유 2").And.Contain("필요 원유 3")
                        .And.Contain("군사력 90 → 75"));
                    Assert.That(purchase.IsInteractable(), Is.False);
                    Assert.That(less.IsInteractable(), Is.False);
                    Click("More gold coverage");
                    Assert.That(summary.text, Does.Contain("원유 2 + 골드 30").And.Contain("적립금 +9G").And.Contain("군사력 90 → 90"));
                    Click("Less gold coverage");
                    Assert.That(summary.text, Does.Contain("원유 2 + 골드 0"));
                    Click("More gold coverage");
                    Click("ResetTurn");
                    Assert.That(summary.text, Does.Contain("골드로 충당할 원유 0 / 1").And.Contain("군사력 90 → 75"));
                    Click("More gold coverage");
                    Assert.That(more.IsInteractable(), Is.False);
                    Click("ConfirmTurn");
                    yield return WaitForFeedback(screen);
                    Assert.That(session.Public.Actor, Is.Not.EqualTo(first));
                    Assert.That(session.Public.Seats.Single(seat => seat.Id == first).Military, Is.EqualTo(90));
                }
                while (session.Public.Phase == MatchPhase.MilitaryMaintenance)
                {
                    Send(Move.Confirm);
                    if (session.Public.Result != null)
                    {
                        float timeout = Time.realtimeSinceStartup + 6;
                        while (!Find<TMP_Text>("Status").text.StartsWith("최종 연구 승점"))
                        {
                            Assert.That(screen.IsPlayingFeedback && Time.realtimeSinceStartup < timeout, Is.True);
                            yield return null;
                        }
                        var labels = screen.GetComponentsInChildren<TMP_Text>().Where(t => t.name == "Round change").ToArray();
                        Assert.That(labels.Length, Is.EqualTo(4));
                        Assert.That(session.Public.Seats.Any(p => p.Research > 0), Is.True);
                        foreach (var player in session.Public.Seats)
                        {
                            player.VictoryPointsBySource.TryGetValue("Final research", out int gained);
                            var label = labels.Single(t => t.text.Contains(player.Id + "국"));
                            Assert.That(label.text, Does.Contain($"연구 {player.Research}").And.Contain($"+{gained}</color>")
                                .And.Contain($"→ {player.VictoryPoints}점"));
                        }
                    }
                    yield return WaitForFeedback(screen);
                }
                Assert.That(title.text, Does.Contain(round == 6 ? "6라운드 종료" : $"{round + 1}라운드 시작"));
                screen.PlayConfirmed(session.Public);
                Assert.That(screen.IsPlayingFeedback, Is.False);
            }

            yield return null;
            var final = session.Public;
            var result = Find<TMP_Text>("Military Result");
            Assert.That(hud.text, Does.Contain("라운드 6").And.Contain("게임 종료"));
            Assert.That(summary.isActiveAndEnabled, Is.False);
            Assert.That(result.isActiveAndEnabled, Is.True);
            Assert.That(result.text, Does.Contain("승점 승리").And.Contain("승리국 " + final.Result.Winner)
                .And.Contain("6라운드"));
            yield return CheckFinalDetails(screen, final);
            Assert.That(Find<Button>("ConfirmTurn").IsInteractable(), Is.False);
            Assert.That(Find<Button>("ResetTurn").IsInteractable(), Is.False);
            screen.Bind(session.BindSeat(2));
            yield return null;
            Assert.That(session.Public, Is.SameAs(final));
            Assert.That(result.text, Does.Contain("승점 승리"));
            session.BindSeat(0).PublicChanged -= Publish;
            Click("New game");
            float deadline = Time.realtimeSinceStartup + 8;
            while (screen)
            {
                Assert.That(Time.realtimeSinceStartup, Is.LessThan(deadline));
                yield return null;
            }
            yield return null;
            Assert.That(Find<TMP_Text>("Transition title").text, Does.Contain("1라운드 시작"));
            Assert.That(Find<TMP_Text>("Military Result").isActiveAndEnabled, Is.False);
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
