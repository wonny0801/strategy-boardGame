using System;
using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace StrategyBoardGame.Presentation
{
    public sealed class MainMenu : MonoBehaviour
    {
        [Serializable]
        private sealed class Page
        {
            public string title;
            [TextArea(3, 8)] public string description;
            public Sprite illustration;
        }

        [Header("Menu")]
        [SerializeField] private GameObject home;
        [SerializeField] private Button play;
        [SerializeField] private Button rules;
        [SerializeField] private Button tutorial;
        [SerializeField] private GameObject notice;
        [SerializeField] private Button accept;

        [Header("Rulebook")]
        [SerializeField] private GameObject book;
        [SerializeField] private TMP_Text heading;
        [SerializeField] private TMP_Text body;
        [SerializeField] private TMP_Text counter;
        [SerializeField] private Image picture;
        [SerializeField] private Button previous;
        [SerializeField] private Button next;
        [SerializeField] private Button close;
        [SerializeField] private Page[] pages;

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
            var page = pages[index];
            heading.text = page.title;
            body.text = page.description;
            counter.text = $"{index + 1}  /  {pages.Length}";
            picture.sprite = page.illustration;
            picture.gameObject.SetActive(page.illustration != null);
            previous.interactable = index > 0;
            next.interactable = index < pages.Length - 1;
        }
    }
}
