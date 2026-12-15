using UnityEngine;
using UnityEngine.UI;

namespace StrategyBoardGame.Presentation
{
    public sealed class TurnBorder : MonoBehaviour
    {
        [SerializeField] private Image[] edges;

        internal void Show(bool visible, Color color)
        {
            foreach (var edge in edges)
            {
                if (visible) edge.color = color;
                edge.enabled = visible;
            }
        }
    }
}
