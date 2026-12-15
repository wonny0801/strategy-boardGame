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

        [SerializeField] private RulebookView rulebook;

        [SerializeField] private SessionMenu menu;
        [SerializeField] private Button settings, exit;
        [SerializeField] private TMPro.TMP_Text title;

        public void Escape()
        {
            if (home.activeSelf) menu.Quit();
            else Show(home);
        }

        private void Awake()
        {
            title.text = UnityEngine.Application.productName;
            settings.onClick.AddListener(menu.Settings);
            exit.onClick.AddListener(menu.Quit);
            play.onClick.AddListener(StartMatch);
            rulebook.Initialize(() => Show(home));
            rules.onClick.AddListener(() => Show(rulebook.gameObject));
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
            if (screen == rulebook.gameObject) rulebook.Open();
            else rulebook.gameObject.SetActive(false);
            notice.SetActive(screen == notice);
        }
    }
}
