using TMPro;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace StrategyBoardGame.Presentation
{
    public sealed class RulebookView : MonoBehaviour
    {
        [SerializeField] private TMP_Text counter;
        [SerializeField] private Button previous;
        [SerializeField] private Button next;
        [SerializeField] private Button close;
        [SerializeField] private GameObject[] pages;

        private int index;

        internal void Initialize(UnityAction onClose)
        {
            previous.onClick.AddListener(() => DisplayPage(index - 1));
            next.onClick.AddListener(() => DisplayPage(index + 1));
            close.onClick.AddListener(onClose);
        }

        internal void Open()
        {
            DisplayPage(0);
            gameObject.SetActive(true);
        }

        private void DisplayPage(int number)
        {
            index = Mathf.Clamp(number, 0, pages.Length - 1);
            for (int i = 0; i < pages.Length; i++)
                pages[i].SetActive(i == index);

            counter.text = $"{index + 1} / {pages.Length}";
            previous.interactable = index > 0;
            next.interactable = index < pages.Length - 1;
        }
    }
}
