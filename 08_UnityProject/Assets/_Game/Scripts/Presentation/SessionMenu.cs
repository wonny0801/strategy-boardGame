using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace StrategyBoardGame.Presentation
{
    [DefaultExecutionOrder(-100)]
    public sealed partial class SessionMenu : MonoBehaviour
    {
        [SerializeField] private GameObject shade, pause, settings, question;
        [SerializeField] private Button resume, options, home, quit, cancel, accept, close;
        [SerializeField] private TMP_Text prompt, actionLabel;
        [SerializeField] private Button[] modes, speeds;
        [SerializeField] private GraphicRaycaster[] board;
        [SerializeField] private MainMenu main;
        [SerializeField] private GameScreen game;
        private bool returning, leaving, navigation;
        private GameObject selection;
        private const string Mode = "Display.Fullscreen", Speed = "Feedback.Speed";
        public bool IsOpen => shade.activeSelf;
        public int Rate { get; private set; }

        private void Awake()
        {
            Rate = Mathf.Clamp(PlayerPrefs.GetInt(Speed, 1), 1, 3);
            if (PlayerPrefs.HasKey(Mode) && Screen.fullScreenMode != (Full ? FullScreenMode.FullScreenWindow : FullScreenMode.Windowed)) ApplyMode(Full);
            resume.onClick.AddListener(Back);
            options.onClick.AddListener(Settings);
            home.onClick.AddListener(ReturnHome);
            quit.onClick.AddListener(Quit);
            cancel.onClick.AddListener(Back);
            close.onClick.AddListener(Back);
            accept.onClick.AddListener(Leave);
            for (int i = 0; i < modes.Length; i++)
            {
                bool full = i == 0;
                modes[i].onClick.AddListener(() =>
                {
                    if (Full != full) ApplyMode(full);
                    Save(Mode, full ? 1 : 0);
                });
            }
            for (int i = 0; i < speeds.Length; i++)
            {
                int rate = i + 1;
                speeds[i].onClick.AddListener(() => Save(Speed, Rate = rate));
            }
        }

        private static bool Full => PlayerPrefs.GetInt(Mode, Screen.fullScreen ? 1 : 0) == 1;

        private static void ApplyMode(bool full)
        {
#if UNITY_STANDALONE_WIN && !UNITY_EDITOR
            var display = Screen.currentResolution;
            if (full && !Screen.fullScreen)
            {
                PlayerPrefs.SetInt("Display.Width", Screen.width);
                PlayerPrefs.SetInt("Display.Height", Screen.height);
            }
            int width = PlayerPrefs.GetInt("Display.Width", 1920);
            int height = PlayerPrefs.GetInt("Display.Height", 1080);
            if (width >= display.width || height >= display.height)
            {
                width = Mathf.Min(1280, display.width * 4 / 5);
                height = Mathf.Min(720, display.height * 4 / 5);
            }
            Screen.SetResolution(full ? display.width : width, full ? display.height : height,
                full ? FullScreenMode.FullScreenWindow : FullScreenMode.Windowed);
#endif
        }

        private void Save(string key, int value)
        {
            PlayerPrefs.SetInt(key, value);
            PlayerPrefs.Save();
            Settings();
        }

        public void Settings()
        {
            Show(settings);
            for (int i = 0; i < modes.Length; i++) Mark(modes[i], (i == 0) == Full);
            for (int i = 0; i < speeds.Length; i++) Mark(speeds[i], i + 1 == Rate);
        }

        private static void Mark(Button button, bool selected)
        {
            button.interactable = !selected;
            button.image.color = selected ? Color.white : new Color(.09f, .18f, .31f);
            button.GetComponentInChildren<TMP_Text>().color = selected
                ? new Color(.035f, .085f, .17f) : new Color(.94f, .77f, .42f);
        }

        private void Update()
        {
            if (Keyboard.current?.escapeKey.wasPressedThisFrame == true) Escape();
        }

        public void Escape()
        {
            if (IsOpen) Back();
            else if (main) main.Escape();
            else if (!game.CloseTopPanel()) Pause();
        }

        public void Pause()
        {
            home.interactable = !game.Finishing;
            Show(pause);
        }

        public void Quit() => Confirm(false);

        public void ReturnHome()
        {
            if (game.Finishing) return;
            if (game.Finished)
            {
                returning = true;
                Leave();
            }
            else Confirm(true);
        }

        private void Confirm(bool toHome)
        {
            returning = toHome;
            prompt.text = toHome ? "메인 메뉴로 돌아가시겠습니까?" : "게임을 종료하시겠습니까?";
            if (game && !game.Finished) prompt.text += "\n<size=70%>현재 진행 중인 게임은 저장되지 않습니다.</size>";
            actionLabel.text = toHome ? "돌아가기" : "종료";
            Show(question);
        }

        private void Leave()
        {
            if (leaving) return;
            leaving = true;
            if (returning) SceneManager.LoadScene("MainMenu");
            else
            {
#if UNITY_EDITOR
                UnityEditor.EditorApplication.isPlaying = false;
#else
                UnityEngine.Application.Quit();
#endif
            }
        }

        private void Back() => Show(game && !pause.activeSelf ? pause : null);

        private void Show(GameObject panel)
        {
            var events = EventSystem.current;
            if (!IsOpen)
            {
                selection = events.currentSelectedGameObject;
                navigation = events.sendNavigationEvents;
                events.sendNavigationEvents = false;
                foreach (var ray in board) ray.enabled = false;
            }
            events.SetSelectedGameObject(null);
            shade.SetActive(panel != null);
            pause.SetActive(panel == pause);
            settings.SetActive(panel == settings);
            question.SetActive(panel == question);
            if (panel) return;
            foreach (var ray in board) ray.enabled = true;
            events.sendNavigationEvents = navigation;
            if (selection && selection.activeInHierarchy) events.SetSelectedGameObject(selection);
        }
    }
}
