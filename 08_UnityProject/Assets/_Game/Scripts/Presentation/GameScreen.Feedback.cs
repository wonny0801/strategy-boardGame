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

        [SerializeField, Range(.2f, 1.5f)] private float emphasisSeconds = .85f;
        [SerializeField, Range(.3f, 2)] private float resultSeconds = 1.1f;
        private PublicSnapshot lastPlayed;
        private MatchPhase previousPhase;
        private IEnumerator<float> timeline;
        private IReadOnlyList<ConfirmedAction> playback;
        private readonly HashSet<ConfirmedAction> shownDraft = new();
        private bool previewing;
        // Non-null during a published local animation, even when no more effects remain.
        private ConfirmedAction[] confirmedEffects;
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

            if (step.Move is Move.VoteYes or Move.VoteNo or Move.PassIndustry)
            {
                shownDraft.RemoveWhere(a => a.Move is Move.VoteYes or Move.VoteNo);
                shownDraft.Add(step);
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
            previousPhase = lastPlayed?.Phase ?? snapshot.Phase;
            lastPlayed = snapshot;
            bool boundary = previousPhase != snapshot.Phase &&
                snapshot.Phase is MatchPhase.AgendaVoting or MatchPhase.AgendaResearch or MatchPhase.Industry;
            // Session publishes the same immutable steps in order. Identity distinguishes
            // repeated equal purchases; remote seats never received any of these steps.
            var remaining = snapshot.Actions.Where(step => !shownDraft.Contains(step) && step.Move != Move.SelectMaintenanceCoverage &&
                (step.Move != Move.Confirm || step.Changes.Count != 0 || step.MandatoryResearch || step.RoundReport != null || boundary || snapshot.Result != null)).ToArray();
            shownDraft.Clear();
            if (previewing)
            {
                confirmedEffects = remaining;
                ShowConfirmation(true);
                if (placing) placing.Availability.text = "";
                if (playback[actionIndex].Move == Move.AdvanceIndustry)
                    industrySummary.text = industrySummary.text.Replace(" · 미확정", "");
                return;
            }
            if (remaining.Length == 0) return;
            if (isActiveAndEnabled && actionSeconds > 0) StartFeedback(remaining, false);
        }

        private void StartFeedback(IReadOnlyList<ConfirmedAction> actions, bool preview)
        {
            try
            {
                StopFeedback();
                playback = actions;
                previewing = preview;
                checkPreview = preview;
                confirm.interactable = false;
                actionIndex = 0;
                changeIndex = -1;
                elapsed = 0;
                RenderPopups();
                timeline = Timeline();
                if (!timeline.MoveNext()) StopFeedback();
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
            Focus(action.Actor);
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
                Move.PassIndustry => "산업 패스",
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

        private void Focus(string country, RectTransform target = null)
        {
            if (actorGlow) Destroy(actorGlow.gameObject);
            if (tileGlow) Destroy(tileGlow.gameObject);
            int seat = Seat(country);
            actorGlow = Glow(profiles[seat].rectTransform, seatColors[seat]);
            tileGlow = target ? Glow(target, seatColors[seat]) : null;
        }

        private IEnumerator<float> Timeline()
        {
            var state = previewing ? active.Preview : port.Public;
            if (playback.Count == 0) yield return OpeningTitle(state.Round);
            for (actionIndex = 0; actionIndex < playback.Count; actionIndex++)
            {
                var action = playback[actionIndex];
                // The published state may already point to the next seat during playback.
                HighlightTurn(Seat(action.Actor));
                bool confirmStep = action.Move == Move.Confirm && !action.MandatoryResearch;
                var report = action.RoundReport;
                int firstChange = 0;
                if (report != null)
                {
                    placing = null;
                    if (actorGlow) Destroy(actorGlow.gameObject);
                    if (tileGlow) Destroy(tileGlow.gameObject);
                    if (report.ProductionEnd is int produced)
                    {
                        foreach (float time in PrepareRound(state, action.Changes.Take(produced))) yield return time;
                        firstChange = produced;
                        if (state.Phase == MatchPhase.Development) continue;
                    }
                    else
                    {
                        foreach (float time in SettleRound(state, action)) yield return time;
                        if (state.Result != null) continue;
                        firstChange = report.CleanupEnd;
                        if (!report.RankStart.HasValue || firstChange == action.Changes.Count) continue;
                    }
                }
                bool election = confirmStep && previousPhase != MatchPhase.AgendaVoting && state.Phase == MatchPhase.AgendaVoting;
                bool vote = confirmStep && previousPhase == MatchPhase.AgendaVoting;
                bool result = vote && state.AgendaOutcome.HasValue;
                bool enter = confirmStep && state.Phase == MatchPhase.Industry &&
                    previousPhase is MatchPhase.AgendaVoting or MatchPhase.AgendaResearch;
                bool growth = action.Move == Move.AdvanceIndustry;
                int stage = growth ? action.Changes.Single(c => c.Stat == PlayerStat.Industry).TrackPosition.Value : 0;
                changeIndex = -1;
                BeginAction();
                if (election)
                {
                    Focus(state.Chair);
                    status.text = $"의장 선출 · {state.Chair}국";
                    yield return Title(state.Round, $"안건 단계 · 의장 {state.Chair}국 선출", "stat_victory_points", emphasisSeconds);
                }
                else if (vote)
                {
                    RenderAgenda(state, false);
                    LockGameCommands();
                    status.text = $"{action.Actor}국 · 투표 확정";
                }
                else if (action.Move is Move.VoteYes or Move.VoteNo)
                {
                    RenderAgenda(state, false, action.Actor);
                    LockGameCommands();
                    yield return Mathf.Max(.35f, actionSeconds);
                }
                else if (growth)
                {
                    ShowStage(stage);
                    Focus(action.Actor, industryArt.rectTransform);
                    industrySummary.text = $"<b>{action.Actor}국 · 산업 발전</b>\n\n{stage - 1}단계 → <color=#FFDEA1>{stage}단계</color>";
                    yield return actionSeconds;
                }
                else if (!enter || action.Changes.Count > 0)
                    yield return action.Move == Move.PassIndustry ? .18f : actionSeconds;

                // ConfirmVote debits a nonzero ballot before resolving the adopted effects.
                int payment = result && state.Votes.Last().Amount > 0 ? 1 : 0;
                for (int i = firstChange; i <= action.Changes.Count; i++)
                {
                    if (result && i == payment)
                    {
                        RenderAgenda(state);
                        LockGameCommands();
                        status.text = OutcomeText(state.AgendaOutcome.Value);
                        tileGlow = Glow(agendaSummary.rectTransform, new Color(1,.8f,.3f));
                        yield return resultSeconds;
                        if (tileGlow) Destroy(tileGlow.gameObject);
                        tileGlow = null;
                        if (state.IndustryGoldDiscount > 0)
                        {
                            status.text = $"산업 발전 비용 · 골드 −{state.IndustryGoldDiscount}G";
                            yield return emphasisSeconds;
                        }
                    }
                    if (i == action.Changes.Count) break;
                    var change = action.Changes[i];
                    if (election || result || action.MandatoryResearch)
                    {
                        Focus(change.Country);
                        status.text = $"{change.Country}국 · " + (election ? "의장 선출 및 영향력 지급" :
                            i < payment ? "투표 영향력 지불" : "안건 효과");
                    }
                    changeIndex = i;
                    BeginChange(change);
                    yield return changeSeconds * Mathf.Clamp(6f / action.Changes.Count, .5f, 1);
                    badge.enabled = false;
                    changeIndex = -1;
                    if (growth && change.Stat == PlayerStat.Industry)
                    {
                        progressTracks.Render(state);
                        status.text = $"{action.Actor}국 · 산업 {stage}단계 도달";
                    }
                }
                if (growth)
                {
                    industrySummary.text += "\n\n<b><color=#94FFC2>발전 완료</color></b>" + (CanEditPreview ? " · 미확정" : "");
                    yield return emphasisSeconds;
                }
                if (election)
                {
                    normalBoard.SetActive(false);
                    specialBoard.SetActive(false);
                    agendaPanel.SetActive(true);
                    RenderAgenda(state);
                    LockGameCommands();
                    Focus(state.Chair, agendaArt.rectTransform);
                    status.text = $"안건 공개 · {DisplayName(state.AgendaId)}";
                    yield return emphasisSeconds;
                }
                if (enter)
                {
                    agendaPanel.SetActive(false);
                    industryPanel.SetActive(true);
                    ShowStage(Math.Max(1, state.Seats[Seat(state.Actor)].Industry));
                    Focus(state.Actor, industryArt.rectTransform);
                    industrySummary.text = $"<size=140%><b>산업 단계</b></size>\n\n{state.Actor}국 차례";
                    status.text = $"산업 단계 · {state.Actor}국";
                    yield return Title(state.Round, $"산업 단계 · {state.Actor}국 차례", "stat_industry", phaseSeconds);
                }
            }
            if (!previewing && state.Result != null)
            {
                placing = null;
                if (actorGlow) Destroy(actorGlow.gameObject);
                if (tileGlow) Destroy(tileGlow.gameObject);
                normalBoard.SetActive(false);
                specialBoard.SetActive(false);
                HighlightTurn(-1);
                status.text = VictoryTitle(state.Result.Kind);
                RenderResult(state, true);
                SetRevealAlpha(0);
                yield return state.Result.Kind == VictoryKind.Military ? militaryVictorySeconds : pointsVictorySeconds;
            }
        }

        private void SetRevealAlpha(float alpha)
        {
            militaryResult.alpha = alpha;
            winnerPortrait.color = new Color(1, 1, 1, alpha);
            victoryArtwork.color = new Color(1, 1, 1, alpha);
        }

        private void TickFeedback()
        {
            if (!IsPlayingFeedback) return;
            try
            {
                elapsed += Time.unscaledDeltaTime * menu.Rate * (previewing ? previewSpeed : 1f);
                float t = Mathf.Clamp01(elapsed / Mathf.Max(.05f, timeline.Current));
                AnimateRound(t, timeline.Current);
                if (militaryResult.gameObject.activeSelf && port.Public.Result != null)
                {
                    float appear = Mathf.SmoothStep(0, 1, t * 4);
                    SetRevealAlpha(appear);
                    victoryArtwork.transform.localScale = artworkScale * (.85f + .15f * appear);
                }
                if (tileGlow && changeIndex < 0)
                {
                    var tint = tileGlow.color;
                    tint.a = highlightAlpha * (.55f + .65f * Mathf.Sin(t * Mathf.PI));
                    tileGlow.color = tint;
                }
                if (placing && changeIndex < 0)
                    placing.ShowPlacement(playback[actionIndex].Actor, workerCount,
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
                ClearRoundVisuals();
                elapsed = 0;
                if (!timeline.MoveNext())
                {
                    var effects = confirmedEffects;
                    StopFeedback();
                    if (effects != null && effects.Length > 0)
                    {
                        StartFeedback(effects, false);
                        if (IsPlayingFeedback) ShowConfirmation(true);
                    }
                }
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
            confirmedEffects = null;
            ShowConfirmation(false);
            checkPreview = false;
            previewing = false;
            timeline = null;
            playback = null; // Release the gate before touching transient Unity objects.
            ClearRoundVisuals();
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
