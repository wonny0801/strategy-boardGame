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
        [SerializeField, Min(.1f)] private float maintenanceResultSeconds = 2f;
        [Header("Round transitions")]
        [SerializeField] private Image transitionFrame, chairSeal, chairPortrait;
        [SerializeField] private TMP_Text transitionTitle, chairName;
        [SerializeField, Range(.2f, 3)] private float phaseSeconds = .8f, roundSeconds = 1.2f, endSeconds = .9f;
        [SerializeField, Range(.2f, 3)] private float groupSeconds = .85f;
        [SerializeField, Range(.01f, .6f)] private float fadeIn = .16f, fadeOut = .18f;
        private readonly List<TMP_Text> groupLabels = new();
        private PublicSnapshot opening;
        private Vector3 titleScale;

        private void ShowChair(string id)
        {
            chairPortrait.sprite = Portrait(id);
            chairSeal.color = seatColors[Seat(id)];
            chairName.text = $"<color=#111929><b>의장 {id}국</b></color>";
        }

        private float Title(int round, string heading, string icon, float seconds)
        {
            string symbol = GameScreenText.Icon(transitionTitle, "icon_" + icon);
            transitionTitle.text = $"<color=#FFD990><size=65%>{round} / {rules.Rounds} 라운드</size></color>\n<b>{symbol}  {heading}</b>";
            transitionFrame.gameObject.SetActive(true);
            AnimateRound(0, seconds);
            return seconds;
        }

        private float OpeningTitle(int round) =>
            Title(round, $"{round}라운드 시작  ·  준비 단계", "worker", roundSeconds);

        private void AnimateRound(float t, float seconds)
        {
            if (transitionFrame.gameObject.activeSelf)
            {
                float alpha = Mathf.SmoothStep(0, 1, Mathf.Min(t * seconds / Mathf.Max(.01f, fadeIn),
                    (1 - t) * seconds / Mathf.Max(.01f, fadeOut)));
                transitionFrame.color = new Color(.87f, .92f, 1, alpha);
                transitionTitle.alpha = alpha;
                transitionFrame.transform.localScale = titleScale * (.94f + .06f * alpha);
            }
            foreach (var label in groupLabels)
            {
                label.alpha = Mathf.Clamp01(Mathf.Min(t * 8, (1 - t) * 6));
                label.rectTransform.anchoredPosition = new Vector2(0, Mathf.Lerp(-10, 12, t));
            }
        }

        private void ClearRoundVisuals()
        {
            transitionFrame.gameObject.SetActive(false);
            foreach (var label in groupLabels) Destroy(label.gameObject);
            groupLabels.Clear();
        }

        private void FloatAtProfile(string id, string text)
        {
            if (string.IsNullOrEmpty(text)) return;
            int seat = Seat(id);
            var profile = profiles[seat];
            var label = new GameObject("Round change", typeof(RectTransform), typeof(TextMeshProUGUI))
                .GetComponent<TextMeshProUGUI>();
            groupLabels.Add(label);
            label.transform.SetParent(profile.transform, false);
            label.rectTransform.sizeDelta = new Vector2(profile.rectTransform.rect.width + 12, 105);
            label.raycastTarget = false;
            label.font = profile.font;
            label.spriteAsset = profile.spriteAsset;
            label.alignment = TextAlignmentOptions.Center;
            label.enableAutoSizing = true;
            label.fontSizeMin = 13;
            label.fontSizeMax = 22;
            label.text = $"<mark=#0C162AFE><b><color=#{ColorUtility.ToHtmlStringRGB(seatColors[seat])}>{id}국</color>  {text}</b></mark>";
        }

        private string Symbol(string name) => GameScreenText.Icon(profiles[0], "icon_" + name);

        private IEnumerable<float> PrepareRound(PublicSnapshot state, IEnumerable<StatChange> production)
        {
            normalBoard.SetActive(true);
            specialBoard.SetActive(false);
            RenderBoardSelection();
            RenderSlots(state, state, false);
            status.text = $"준비 단계 · 행동판 갱신 · 거래소 적립금 {state.Fund}G";
            foreach (var player in state.Seats)
            {
                string id = player.Id;
                var changes = production.Where(c => c.Country == id);
                var lines = new List<string> { $"{Symbol("worker")} 가용 {player.AvailableWorkers}기 · 기본 {player.BaseWorkers}기" };
                if (player.Support < rules.Politics.NormalSupportThreshold)
                    lines.Add($"{Symbol("resource_gold")} 생산 제한 {player.GoldProduction} → 0");
                foreach (var c in changes)
                    if (c.Stat is PlayerStat.Gold or PlayerStat.Oil && c.Delta > 0)
                        lines.Add($"{Symbol(c.Stat == PlayerStat.Gold ? "resource_gold" : "resource_oil")} <color=#94FFC2>+{c.Delta}</color>");
                FloatAtProfile(id, string.Join("\n", lines));
            }
            yield return groupSeconds;
            if (state.Phase == MatchPhase.Development)
                yield return Title(state.Round, "발전 단계", "stat_research_progress", phaseSeconds);
        }

        private IEnumerable<float> SettleRound(PublicSnapshot state, ConfirmedAction step)
        {
            var report = step.RoundReport;
            if (previousPhase == MatchPhase.Industry)
            {
                industryPanel.SetActive(false);
                bool finalRound = report.Round == rules.Rounds;
                status.text = finalRound ? "최종 정산 · 군사 유지비" : "라운드 정산 · 군사 유지비";
                yield return Title(report.Round, status.text, "stat_military", finalRound ? finalSettlementSeconds : phaseSeconds);
            }
            foreach (var (id, paid) in report.Payments)
            {
                if (paid.RequiredOil == 0) continue;
                int delta = step.Changes.Take(report.RankStart ?? step.Changes.Count)
                    .Where(change => change.Country == id && change.Stat == PlayerStat.Military).Sum(change => change.Delta);
                string line = $"군사력 {paid.MilitaryAfter - delta} → {paid.MilitaryAfter}\n" +
                    $"필요 원유 {paid.RequiredOil} · 납부 {Symbol("resource_oil")} {paid.OilSpent}  대납 {Symbol("resource_gold")} {paid.GoldSpent}\n" +
                    (paid.IsFullyPaid ? "완납" : $"<color=#FFAA99>미납 · 군사력 {delta}</color>");
                FloatAtProfile(id, line);
            }
            if (groupLabels.Count > 0)
            {
                status.text = $"유지비 납부 · 거래소 적립금 +{report.Payments.Sum(p => p.Payment.FundAdded)}G";
                yield return maintenanceResultSeconds;
            }
            int rank = report.RankStart ?? step.Changes.Count;
            for (int i = 0; i < rank; i++)
            {
                var change = step.Changes[i];
                if (change.Stat != PlayerStat.Military) continue;
                Focus(change.Country);
                status.text = $"{change.Country}국 · 유지비 미납 · 군사력 {change.Delta}";
                changeIndex = i;
                BeginChange(change);
                yield return Mathf.Min(changeSeconds, groupSeconds / 2);
                changeIndex = -1;
                badge.enabled = false;
            }
            if (!report.RankStart.HasValue) yield break;
            maintenancePanel.SetActive(false);
            for (int i = rank; i < report.CleanupStart; i++)
            {
                var change = step.Changes[i];
                if (change.Stat == PlayerStat.VictoryPoints)
                    FloatAtProfile(change.Country, $"{Symbol("stat_victory_points")} +{change.Delta}");
            }
            if (groupLabels.Count > 0)
            {
                status.text = "군사력 순위 승점";
                yield return groupSeconds;
            }
            if (report.FundDue > 0)
            {
                string recipient = report.Recipient;
                string outcome = report.Paid > 0 ? $"{recipient}국 지급 +{report.Paid}G" :
                    recipient != null ? $"{recipient}국 폭동 · 수령 불가 · 소멸" :
                    state.Fund > 0 ? "다음 라운드 이월" : "게임 종료 · 소멸";
                status.text = $"거래소 적립금 {report.FundDue}G · {outcome}";
                exchange.text = $"<b>거래소</b>\n적립금 {report.FundDue}G\n{outcome}";
                if (report.Paid > 0)
                {
                    Focus(recipient);
                    changeIndex = report.CleanupStart - 1;
                    BeginChange(step.Changes[changeIndex]);
                    origin = exchange.rectTransform;
                }
                yield return groupSeconds;
                if (badge) badge.enabled = false;
                changeIndex = -1;
                exchange.text = $"<b>거래소</b>\n적립금 {state.Fund}G\n소유국 {GameScreenText.Country(state.ExchangeOwner, "없음")}";
            }
            status.text = "라운드 종료 · 지지율 및 잔여 자원 정산";
            foreach (var player in state.Seats)
            {
                var lines = new List<string>();
                foreach (var c in step.Changes.Skip(report.CleanupStart).Take(report.CleanupEnd - report.CleanupStart))
                {
                    if (c.Country != player.Id) continue;
                    if (c.Stat == PlayerStat.Support)
                        lines.Add($"{Symbol("stat_approval")} {player.Support - c.Delta} → {player.Support}% ({c.Delta})");
                    else lines.Add($"{Symbol(c.Stat == PlayerStat.Workers ? "worker" : "resource_influence")} {c.Delta}");
                }
                string warning = GameScreenText.SupportWarning(player, rules);
                if (warning.Length > 0) lines.Add(warning);
                FloatAtProfile(player.Id, string.Join("\n", lines));
            }
            if (groupLabels.Count > 0) yield return groupSeconds;
            if (state.Result?.Kind == VictoryKind.Normal)
            {
                progressTracks.Render(state);
                status.text = "최종 연구 승점 · 연구 위치 및 최종 승점";
                foreach (var player in state.Seats)
                {
                    player.VictoryPointsBySource.TryGetValue("Final research", out int gained);
                    FloatAtProfile(player.Id, $"{Symbol("stat_research_progress")} 연구 {player.Research}\n" +
                        $"{Symbol("stat_victory_points")} <color=#94FFC2>+{gained}</color>  →  {player.VictoryPoints}점");
                }
                yield return finalResearchSeconds;
                status.text = "최종 순위 확정";
                yield return Title(report.Round, $"{report.Round}라운드 종료 · 최종 순위 확정", "stat_victory_points", endSeconds);
                yield break;
            }
            yield return Title(report.Round, $"{report.Round}라운드 종료", "stat_approval", endSeconds);
            if (state.Phase == MatchPhase.OrderSelection)
            {
                RenderSlots(state, state, false);
                yield return OpeningTitle(state.Round);
            }
        }
    }
}
