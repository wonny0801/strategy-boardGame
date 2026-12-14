using System;
using System.Collections.Generic;
using System.Linq;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace StrategyBoardGame.Presentation
{
    public sealed partial class GameScreen
    {
        [Header("Action feedback")]
        [SerializeField, Range(0, 1)] private float actionSeconds = .29f;
        [SerializeField, Range(.08f, 1)] private float changeSeconds = .26f;
        [SerializeField, Range(1, 2)] private float previewSpeed = 1.5f;
        [SerializeField, Range(0, .6f)] private float highlightAlpha = .25f;
        [SerializeField, Range(0, .5f)] private float workerPulse = .22f;
        [SerializeField] private Color[] seatColors = {
            new(.38f,.7f,1), new(1,.4f,.34f), new(.42f,.92f,.53f), new(1,.8f,.31f)
        };

        private PublicSnapshot lastPlayed;
        private IReadOnlyList<ConfirmedAction> playback;
        private readonly HashSet<ConfirmedAction> shownDraft = new();
        private bool previewing;
        private int actionIndex, changeIndex;
        private float elapsed;
        private Image actorGlow, tileGlow;
        private TextMeshProUGUI badge;
        private RectTransform origin, destination, changeProfile;
        private Vector3 statOffset;
        private ActionSlotView placing;
        private int workerCount;
        public bool IsPlayingFeedback => playback != null;

        private void OnPrivateChanged()
        {
            RequestRefresh();
            var step = port.LastPrivateAction;
            if (step == null)
            {
                shownDraft.Clear();
                localPlacement = default;
                purchaseOpen = false;
                if (previewing) StopFeedback();
                return;
            }

            // Replaceable choices already have immediate selection controls. Only applied
            // effects and acquisitions need a separate animation before confirmation.
            if (!isActiveAndEnabled || actionSeconds <= 0 ||
                (step.Changes.Count == 0 && step.Move is not (Move.Place or Move.ActivateSpecial or Move.ChooseTechnology)))
                return;

            active = port.Active; // Reset must use the token issued after this command.
            if (step.Move == Move.Place) localPlacement = (active.MatchId, active.Turn, step.Target);
            if (shownDraft.Add(step)) StartFeedback(new[] { step }, true);
        }

        public void PlayConfirmed(PublicSnapshot snapshot)
        {
            if (snapshot == lastPlayed || snapshot != port?.Public || snapshot.Actions.Count == 0) return;
            lastPlayed = snapshot;
            // Session publishes the same immutable steps in order. Identity distinguishes
            // repeated equal purchases; remote seats never received any of these steps.
            var remaining = snapshot.Actions.Where(step => !shownDraft.Contains(step) &&
                (step.Move != Move.Confirm || step.Changes.Count != 0 || step.MandatoryResearch)).ToArray();
            shownDraft.Clear();
            if (remaining.Length == 0)
            {
                if (previewing) StopFeedback();
                return;
            }
            if (isActiveAndEnabled && actionSeconds > 0) StartFeedback(remaining, false);
        }

        private void StartFeedback(IReadOnlyList<ConfirmedAction> actions, bool preview)
        {
            try
            {
                StopFeedback();
                playback = actions;
                previewing = preview;
                actionIndex = 0;
                changeIndex = -1;
                elapsed = 0;
                RenderPopups();
                BeginAction();
            }
            catch (Exception error) { AbortFeedback(error); }
        }

        private int Seat(string id) => port.Public.Seats.ToList().FindIndex(p => p.Id == id);

        private Image Glow(RectTransform target, Color color)
        {
            var image = new GameObject("Action highlight", typeof(RectTransform), typeof(Image)).GetComponent<Image>();
            image.transform.SetParent(target, false);
            image.raycastTarget = false;
            image.rectTransform.anchorMin = Vector2.zero;
            image.rectTransform.anchorMax = Vector2.one;
            image.rectTransform.sizeDelta = Vector2.zero;
            color.a = highlightAlpha;
            image.color = color;
            return image;
        }

        private void BeginAction()
        {
            var action = playback[actionIndex];
            int seat = Seat(action.Actor);
            if (!actorGlow) actorGlow = Glow(profiles[seat].rectTransform, seatColors[seat]);
            if (tileGlow) Destroy(tileGlow.gameObject);
            placing = null;
            if (action.Move is Move.Place or Move.ActivateSpecial)
            {
                var slot = slots.Single(s => s.ActionId == action.Target);
                var rule = rules.Actions.Single(a => a.Id == action.Target);
                bool special = slot.transform.IsChildOf(specialBoard.transform);
                normalBoard.SetActive(!special);
                specialBoard.SetActive(special);
                RenderBoardSelection();
                tileGlow = Glow((RectTransform)slot.Button.transform, seatColors[seat]);
                slot.Availability.text = previewing && action.Move == Move.Place ? "미확정" : "";
                if (action.Move == Move.Place)
                {
                    placing = slot;
                    workerCount = rule.Workers;
                    placing.ShowPlacement(action.Actor, workerCount, .45f);
                }
            }
            string title = action.MandatoryResearch ? "의무 연구" : action.Move switch
            {
                Move.Place or Move.ChooseTechnology => DisplayName(action.Target),
                Move.ActivateSpecial => DisplayName(action.Target) + " 발동",
                Move.BuyOil => $"원유 {action.Amount} 구매",
                Move.BuyInfluence => $"영향력 {action.Amount} 구매",
                Move.SelectOrder => $"{action.Amount}순위 선택",
                Move.VoteYes => $"찬성 {action.Amount}표",
                Move.VoteNo => $"반대 {action.Amount}표",
                Move.AdvanceIndustry => "산업 발전",
                Move.PassIndustry => "산업 통과",
                Move.SelectMaintenanceCoverage => "군사 유지비",
                _ => "차례 확정"
            };
            status.text = $"{action.Actor}국 · {title}";
        }

        private void BeginChange(StatChange change)
        {
            if (!badge)
            {
                badge = new GameObject("Applied change", typeof(RectTransform), typeof(TextMeshProUGUI))
                    .GetComponent<TextMeshProUGUI>();
                badge.transform.SetParent(transform, false);
                badge.raycastTarget = false;
                badge.font = profiles[0].font;
                badge.spriteAsset = profiles[0].spriteAsset;
                badge.fontSize = 28;
                badge.alignment = TextAlignmentOptions.Center;
                badge.rectTransform.sizeDelta = new Vector2(200, 48);
            }
            var label = profiles[Seat(change.Country)];
            var profile = changeProfile = label.rectTransform;
            var stat = change.Stat;
            string icon = stat switch
            {
                PlayerStat.Gold => "resource_gold", PlayerStat.Oil => "resource_oil",
                PlayerStat.Influence => "resource_influence", PlayerStat.Workers => "worker",
                PlayerStat.GoldProduction => "production_gold", PlayerStat.OilProduction => "production_oil",
                PlayerStat.Support => "stat_approval", PlayerStat.Military => "stat_military",
                PlayerStat.Research => "stat_research_progress", PlayerStat.Industry => "stat_industry",
                _ => "stat_victory_points"
            };
            string token = change.TrackPosition.HasValue ? GameScreenText.CountryToken(badge, change.Country) : "";
            string symbol = GameScreenText.Icon(badge, "icon_" + icon, stat.ToString());
            string tint = change.Delta > 0 ? "#94FFC2" : "#FFA495";
            badge.text = $"<mark=#10192AF0><b>{token}{symbol} <color={tint}>{change.Delta:+0;-0}</color></b></mark>";
            // Anchor the badge to the matching sprite in the existing TMP summary.
            statOffset = Vector3.zero;
            label.ForceMeshUpdate();
            var text = label.textInfo;
            int spriteStart = label.text.IndexOf($"<sprite name=\"icon_{icon}\">", StringComparison.Ordinal);
            for (int i = 0; i < text.characterCount; i++)
            {
                var glyph = text.characterInfo[i];
                if (glyph.elementType != TMP_TextElementType.Sprite ||
                    glyph.index != spriteStart) continue;
                var center = (glyph.bottomLeft + glyph.topRight) * .5f + Vector3.right * 15;
                statOffset = profile.TransformVector(center - (Vector3)profile.rect.center);
                break;
            }
            origin = destination = profile;
            if (change.TrackPosition is int position)
            {
                origin = progressTracks.Anchor(stat, position - change.Delta) ?? profile;
                destination = progressTracks.Anchor(stat, position) ?? profile;
            }
            else if (tileGlow && stat is PlayerStat.Gold or PlayerStat.Oil or PlayerStat.Influence)
            {
                if (change.Delta > 0) origin = tileGlow.rectTransform;
                else destination = tileGlow.rectTransform;
            }
            badge.enabled = true;
        }

        private void TickFeedback()
        {
            if (!IsPlayingFeedback) return;
            try
            {
                elapsed += Time.unscaledDeltaTime * (previewing ? previewSpeed : 1f);
                var action = playback[actionIndex];
                float duration = changeIndex < 0 ? actionSeconds : changeSeconds;
                // Keep automatic production and settlement sequences short without netting changes.
                if (changeIndex >= 0 && action.Changes.Count > 6)
                    duration *= Mathf.Max(.5f, 6f / action.Changes.Count);
                float t = Mathf.Clamp01(elapsed / Mathf.Clamp(duration, .05f, 1f));
                if (placing && changeIndex < 0)
                    placing.ShowPlacement(action.Actor, workerCount,
                        Mathf.Lerp(.45f, 1, t * 2) + workerPulse * Mathf.Sin(t * Mathf.PI));
                if (changeIndex >= 0)
                {
                    Vector3 Center(RectTransform rect) => rect.TransformPoint(rect.rect.center) +
                        (rect == changeProfile ? statOffset : Vector3.zero);
                    badge.transform.position = Vector3.Lerp(Center(origin), Center(destination),
                        Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.15f, .8f, t)));
                    badge.transform.localScale = Vector3.one * (1 + workerPulse * Mathf.Sin(t * Mathf.PI));
                }
                if (t < 1) return;
                elapsed = 0;
                if (++changeIndex < action.Changes.Count)
                {
                    BeginChange(action.Changes[changeIndex]);
                    return;
                }
                if (badge) badge.enabled = false;
                changeIndex = -1;
                if (++actionIndex >= playback.Count)
                    StopFeedback();
                else BeginAction();
            }
            catch (Exception error) { AbortFeedback(error); }
        }

        private void AbortFeedback(Exception error)
        {
            StopFeedback();
            Debug.LogException(error, this);
        }

        private void OnDisable() => StopFeedback();

        private void StopFeedback()
        {
            if (!IsPlayingFeedback) return;
            previewing = false;
            playback = null; // Release the gate before touching transient Unity objects.
            RequestRefresh();
            if (actorGlow) Destroy(actorGlow.gameObject);
            if (tileGlow) Destroy(tileGlow.gameObject);
            if (badge) Destroy(badge.gameObject);
            actorGlow = tileGlow = null;
            badge = null;
            placing = null;
        }
    }
}
