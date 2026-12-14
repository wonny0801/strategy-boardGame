using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace StrategyBoardGame.Presentation
{
    public sealed class MainMenu : MonoBehaviour
    {
        [Header("Menu")]
        [SerializeField] private GameObject home;
        [SerializeField] private Button play;
        [SerializeField] private Button rules;
        [SerializeField] private Button tutorial;
        [SerializeField] private GameObject notice;
        [SerializeField] private Button accept;

        [Header("Rulebook")]
        [SerializeField] private GameObject book;
        [SerializeField] private TMP_Text counter;
        [SerializeField] private Button previous;
        [SerializeField] private Button next;
        [SerializeField] private Button close;
        [SerializeField] private GameObject[] pages;

        private int index;

        private void Awake()
        {
            play.onClick.AddListener(StartMatch);
            rules.interactable = pages != null && pages.Length > 0;
            rules.onClick.AddListener(() =>
            {
                Show(book);
                DisplayPage(0);
            });
            previous.onClick.AddListener(() => DisplayPage(index - 1));
            next.onClick.AddListener(() => DisplayPage(index + 1));
            close.onClick.AddListener(() => Show(home));
            tutorial.onClick.AddListener(() => Show(notice));
            accept.onClick.AddListener(() => Show(home));
            Show(home);
        }

        private void StartMatch()
        {
            play.interactable = false;
            SceneManager.LoadScene("Game", LoadSceneMode.Single);
        }

        private void Show(GameObject screen)
        {
            home.SetActive(screen == home);
            book.SetActive(screen == book);
            notice.SetActive(screen == notice);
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
