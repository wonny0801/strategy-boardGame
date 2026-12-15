using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace StrategyBoardGame.Presentation
{
    public sealed partial class SessionMenu
    {
        [SerializeField, Min(0)] private float hoverDelay = .4f;
        [SerializeField] private RectTransform tooltip;
        [SerializeField] private TMP_Text explanation;
        private readonly List<Graphic> icons = new();
        private Graphic hovered;
        private string description;
        private float since;

        private void Start()
        {
            if (!game) return;
            foreach (var ray in board)
                foreach (var graphic in ray.GetComponentsInChildren<Graphic>(true))
                    if (graphic is TMP_Text || graphic is Image) icons.Add(graphic);
        }

        private void LateUpdate()
        {
            if (!game) return;
            if (Mouse.current == null || IsOpen || game.HasOverlay)
            {
                Hover(null, null, default);
                return;
            }
            Inspect(Mouse.current.position.ReadValue());
        }

        private void Inspect(Vector2 point)
        {
            foreach (var item in icons)
            {
                if (!item || !item.isActiveAndEnabled || item.canvasRenderer.cull ||
                    !RectTransformUtility.RectangleContainsScreenPoint(item.rectTransform, point)) continue;
                string key = null;
                if (item is Image image && image.sprite) key = image.sprite.name;
                if (item is TMP_Text label && label.spriteAsset)
                {
                    int index = TMP_TextUtilities.FindIntersectingCharacter(label, point, null, true);
                    if (index < 0) continue;
                    var ch = label.textInfo.characterInfo[index];
                    if (ch.textElement is not TMP_SpriteCharacter sprite) continue;
                    key = sprite.name;
                    if (label.name == "Exchange" && key == "icon_resource_gold") key = "fund";
                }
                if (key != null && key.EndsWith("_0")) key = key.Substring(0, key.Length - 2);
                if (Describe(key) is string text)
                {
                    Hover(item, text, point);
                    return;
                }
            }
            Hover(null, null, point);
        }

        private void Hover(Graphic target, string text, Vector2 point)
        {
            if (hovered != target || description != text)
            {
                hovered = target;
                description = text;
                since = Time.unscaledTime;
                tooltip.gameObject.SetActive(false);
            }
            if (!target || Time.unscaledTime - since < hoverDelay) return;
            var parent = (RectTransform)tooltip.parent;
            RectTransformUtility.ScreenPointToLocalPointInRectangle(parent, point, null, out var local);
            var bounds = parent.rect;
            var half = tooltip.rect.size * .5f;
            float y = local.y - half.y - 24;
            if (y < bounds.yMin + half.y) y = local.y + half.y + 24;
            tooltip.localPosition = new Vector2(
                Mathf.Clamp(local.x, bounds.xMin + half.x, bounds.xMax - half.x),
                Mathf.Clamp(y, bounds.yMin + half.y, bounds.yMax - half.y));
            explanation.text = text;
            tooltip.gameObject.SetActive(true);
        }

        private static string Describe(string key) => key switch
        {
            "icon_resource_gold" => "골드\n행동 비용과 자원 구매에 사용합니다.",
            "icon_resource_oil" => "원유\n군사 유지비, 산업 발전, 거래소 인수에 사용합니다.",
            "icon_resource_influence" => "영향력\n안건 투표와 산업 발전에 사용합니다.",
            "icon_production_gold" => "골드 생산력\n라운드 시작 시 생산하는 골드의 양입니다.",
            "icon_production_oil" => "원유 생산력\n라운드 시작 시 생산하는 원유의 양입니다.",
            "icon_worker" => "일꾼\n행동칸을 사용하기 위해 배치합니다.",
            "icon_stat_approval" => "지지율\n낮으면 골드 생산이 제한됩니다.",
            "icon_stat_military" => "군사력\n군사 순위 보상과 군사 승리에 영향을 줍니다.",
            "icon_stat_research_progress" => "연구\n연구 트랙을 전진하고 기술을 획득합니다.",
            "icon_stat_industry" => "산업 발전\n자원을 투자해 생산력과 승점을 얻습니다.",
            "icon_stat_victory_points" => "승점\n일반 승리와 최종 순위를 결정합니다.",
            "fund" => "거래소 적립금\n라운드 종료 시 지급되는 누적 골드입니다.",
            "icon_domain_economy" => "경제 분야\n경제와 자원 확보 관련 행동입니다.",
            "icon_domain_politics" => "정치 분야\n지지율과 영향력 관련 행동입니다.",
            "icon_domain_military" => "군사 분야\n군사력 강화 관련 행동입니다.",
            "icon_domain_technology" => "기술 분야\n연구와 기술 발전 관련 행동입니다.",
            _ => null
        };
    }
}
