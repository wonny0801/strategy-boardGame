using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace StrategyBoardGame.Presentation
{
    public sealed class ActionSlotView : MonoBehaviour
    {
        [SerializeField] private string actionId;
        [SerializeField] private Button button;
        [SerializeField] private TMP_Text caption;

        public string ActionId => actionId;
        public Button Button => button;
        public TMP_Text Caption => caption;
    }
}
