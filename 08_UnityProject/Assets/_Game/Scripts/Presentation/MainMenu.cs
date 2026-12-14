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

        private void Awake()
        {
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
