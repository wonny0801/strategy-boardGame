#if UNITY_EDITOR
using System.Collections;
using System.Linq;
using NUnit.Framework;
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
            var operation = EditorSceneManager.LoadSceneAsyncInPlayMode("Assets/_Game/Scenes/Game.unity",
                new LoadSceneParameters(LoadSceneMode.Single));
            yield return operation;
            yield return null;

            var screen = Object.FindFirstObjectByType<GameScreen>();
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
            Assert.That(slots.Single(slot => slot.ActionId == "S01").Button.interactable, Is.False);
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

        private static T Find<T>(string name) where T : Component
            => Object.FindObjectsByType<T>(FindObjectsInactive.Include, FindObjectsSortMode.None).Single(item => item.name == name);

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
