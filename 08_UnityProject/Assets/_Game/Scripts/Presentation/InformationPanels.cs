using System;
using System.Linq;
using StrategyBoardGame.Application;
using StrategyBoardGame.Domain;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace StrategyBoardGame.Presentation
{
    [Serializable]
    internal sealed class ScoreChart
    {
        [SerializeField] private TMP_Text legend;
        [SerializeField] private Image[] segments;
        [SerializeField] private TMP_Text[] totals;
        private static readonly string[] Names = { "산업 발전", "군사력 순위", "의장", "최종 연구", "기술 보상", "거래소 인수", "기타" };
        private static readonly string[] Colors = { "73D893", "FF857D", "CA9BFF", "81AEFF", "53DDDC", "FFCE67", "CECED6" };

        private static int Category(string source, RuleSet rules) => source switch
        {
            "Military rank" => 1,
            "Chair" => 2,
            "Final research" => 3,
            _ when source.StartsWith("Industry ", StringComparison.Ordinal) => 0,
            _ when rules.Technologies.Any(t => t.Id == source) => 4,
            _ when rules.Actions.Any(a => a.Id == source && a.Special.Kind == SpecialKind.ExchangeAcquisition) => 5,
            _ => 6
        };

        internal void Draw(PlayerView[] players, RuleSet rules)
        {
            legend.text = string.Join("   ", Names.Select((label, i) => $"<color=#{Colors[i]}><b>{label}</b></color>"));
            int maximum = Math.Max(1, players.Max(p => p.VictoryPoints));
            for (int row = 0; row < players.Length; row++)
            {
                var player = players[row];
                var values = new int[Names.Length];
                foreach (var entry in player.VictoryPointsBySource)
                    values[Category(entry.Key, rules)] += entry.Value;
                var total = totals[row];
                float scale = (((RectTransform)total.transform.parent).rect.width - total.rectTransform.rect.width) / maximum;
                int sum = 0;
                for (int i = 0; i < values.Length; i++)
                {
                    var segment = segments[row * Names.Length + i];
                    segment.gameObject.SetActive(values[i] > 0);
                    if (values[i] == 0) continue;
                    ColorUtility.TryParseHtmlString("#" + Colors[i], out var tint);
                    segment.color = tint;
                    float width = values[i] * scale;
                    segment.rectTransform.anchoredPosition = new Vector2(sum * scale, 0);
                    segment.rectTransform.SetSizeWithCurrentAnchors(RectTransform.Axis.Horizontal, width);
                    var label = segment.GetComponentInChildren<TMP_Text>(true);
                    string number = values[i].ToString();
                    label.text = width >= number.Length * 11 + 8 ? $"<color=#101D30><b>{number}</b></color>" : "";
                    sum += values[i];
                }
                Debug.Assert(sum == player.VictoryPoints, "Score ledger differs from total");
                total.rectTransform.anchoredPosition = new Vector2(sum * scale, 0);
                total.text = $"<b> {sum}점</b>";
            }
        }
    }

    public sealed class InformationPanels : MonoBehaviour
    {
        [Serializable]
        private sealed class TechnologyCard
        {
            [SerializeField] private string technologyId;
            [SerializeField] private TMP_Text caption;
            [SerializeField] private Sprite selectionArtwork;
            [SerializeField] private UnityEngine.UI.Outline border;

            internal void ShowOwner(Color? color)
            {
                if (color.HasValue) border.effectColor = color.Value;
                border.enabled = color.HasValue;
            }

            internal string TechnologyId => technologyId;
            internal TMP_Text Caption => caption;
            internal Sprite SelectionArtwork => selectionArtwork;
        }

        [SerializeField] private GameObject menu;
        [SerializeField] private Button[] openButtons;
        [SerializeField] private Button closeButton;
        [SerializeField] private GameObject[] pages;
        [SerializeField] private TMP_Text heading;
        [SerializeField] private TMP_Text[] countries, ranking, industry;
        [SerializeField] private TMP_Text industryNotice;
        [SerializeField] private Image[] industryProfiles;
        [Serializable]
        private sealed class MilitaryRow
        {
            public Image portrait, bar;
            public TMP_Text country, amount;
        }

        [Serializable]
        private sealed class OilBand
        {
            public Image bar;
            public TMP_Text amount, range;
        }

        [SerializeField] private MilitaryRow[] militaryRows;
        [SerializeField] private OilBand[] oilBands;
        private Sprite[] militaryPortraits;
        [SerializeField] private TMP_Text militaryBands;
        [SerializeField] private Button previousBands, nextBands;
        [SerializeField] private ScoreChart rankingChart;
        private int bandPage, maximumOil;
        private Color[] seatColors;
        [SerializeField] private TechnologyCard[] technologies;
        private static readonly string[] Titles = { "국가 정보", "현재 승점 순위", "기술타일", "산업 발전", "군사 정보" };
        private int page = -1;
        private RuleSet rules;
        private Func<string, string> displayName;
        private Func<string, string> scoreSource;

        internal bool IsOpen => page >= 0;

        internal Sprite TechnologyArtwork(string id) => technologies.Single(card => card.TechnologyId == id).SelectionArtwork;

        internal void Initialize(RuleSet definition, Func<string, string> name, Func<string, string> source,
            Action<int> open, Action close, Color[] colors)
        {
            rules = definition;
            seatColors = colors;
            militaryPortraits = militaryRows.Select(row => row.portrait.sprite).ToArray();
            displayName = name;
            scoreSource = source;
            if (openButtons.Length != Titles.Length || pages.Length != Titles.Length ||
                seatColors.Length != rules.CountryCount || industryProfiles.Length != industry.Length * rules.CountryCount ||
                countries.Length != rules.CountryCount || ranking.Length != rules.CountryCount ||
                industry.Length != rules.Bounds.MaximumIndustry - rules.Bounds.MinimumIndustry + 1 ||
                !technologies.Select(card => card.TechnologyId).OrderBy(id => id)
                    .SequenceEqual(rules.Technologies.Select(technology => technology.Id).OrderBy(id => id)))
                throw new InvalidOperationException("Saved information panels do not match the RuleSet.");

            for (int index = 0; index < openButtons.Length; index++)
            {
                int selected = index;
                openButtons[index].onClick.AddListener(() => open(selected));
            }
            previousBands.onClick.AddListener(() => ShowBands(bandPage - 1));
            nextBands.onClick.AddListener(() => ShowBands(bandPage + 1));
            closeButton.onClick.AddListener(() => close());
            SetPage(-1);
        }

        internal void SetPage(int selected)
        {
            page = selected;
            bandPage = 0;
            for (int i = 0; i < pages.Length; i++)
                pages[i].SetActive(i == page);
            if (IsOpen) heading.text = Titles[page];
            gameObject.SetActive(IsOpen);
        }

        internal void SetMenuInteractable(bool available)
        {
            menu.SetActive(available && !IsOpen);
            foreach (var button in openButtons)
                button.interactable = available;
        }

        internal void Render(PublicSnapshot snapshot, ActiveTurnView ownTurn)
        {
            switch (page)
            {
                case 0: RenderCountries(snapshot, ownTurn); break;
                case 1: RenderRanking(snapshot); break;
                case 2: RenderTechnologies(ownTurn?.Preview ?? snapshot); break;
                case 3: RenderIndustry(ownTurn?.Preview ?? snapshot, ownTurn?.Industry); break;
                case 4: RenderMilitary(snapshot, ownTurn); break;
            }
        }

        private void RenderMilitary(PublicSnapshot snapshot, ActiveTurnView own)
        {
            // Stable ordering preserves the seat order for ties. Only substitute the local draft.
            var ordered = snapshot.Seats.Select((player, seat) =>
                (Player: own?.Preview.Actor == player.Id ? own.Position.Player : player, Seat: seat))
                .OrderByDescending(entry => entry.Player.Military).ToArray();
            int maximum = Math.Max(1, ordered[0].Player.Military);
            for (int i = 0; i < ordered.Length; i++)
            {
                var (player, seat) = ordered[i];
                var row = militaryRows[i];
                row.portrait.sprite = militaryPortraits[seat];
                row.country.text = GameScreenText.Country(player.Id);
                row.country.color = row.bar.color = seatColors[seat];
                row.amount.text = player.Military.ToString();
                row.bar.rectTransform.anchorMax = new Vector2((float)player.Military / maximum, 1);
            }
            maximumOil = rules.Military.RequiredOil(ordered[0].Player.Military, 0);
            ShowBands(bandPage);
        }

        private void ShowBands(int pageIndex)
        {
            int count = oilBands.Length;
            int lastPage = maximumOil / count;
            bandPage = Mathf.Clamp(pageIndex, 0, lastPage);
            previousBands.interactable = bandPage > 0;
            nextBands.interactable = bandPage < lastPage;
            militaryBands.text = $"<b>군사력별 기본 유지비</b>    {bandPage + 1} / {lastPage + 1}";
            var military = rules.Military;
            long interval = military.MaintenanceInterval;
            long first = (long)bandPage * count;
            for (int i = 0; i < count; i++)
            {
                var band = oilBands[i];
                long end = (military.ExemptIntervals + first + i) * interval;
                long start = first + i == 0 ? 0 : end - interval + 1;
                bool visible = start <= int.MaxValue;
                band.bar.transform.parent.gameObject.SetActive(visible);
                band.range.gameObject.SetActive(visible);
                if (!visible) continue;
                int oil = military.RequiredOil((int)start, 0);
                float height = oil / (float)Math.Max(1L, first + count - 1);
                band.bar.rectTransform.anchorMax = new Vector2(1, height);
                var label = band.amount.rectTransform;
                label.anchorMin = label.anchorMax = new Vector2(0, height);
                band.amount.text = $"원유 {oil}";
                band.range.text = $"{start}~{Math.Min(int.MaxValue, end)}";
            }
        }

        private void RenderCountries(PublicSnapshot snapshot, ActiveTurnView ownTurn)
        {
            for (int i = 0; i < countries.Length; i++)
            {
                var player = snapshot.Seats[i];
                var visible = snapshot;
                bool preview = player.Id == ownTurn?.Preview.Actor;
                if (preview)
                {
                    visible = ownTurn.Preview;
                    player = ownTurn.Position.Player;
                }

                string tiles = string.Join(", ", visible.Tiles.Where(tile => tile.Value == player.Id)
                    .Select(tile => displayName(tile.Key)));
                string reservations = string.Join(", ", rules.Actions.Where(action =>
                    action.Occupancy == Occupancy.Reservation && visible.Slots[action.Id] == player.Id)
                    .Select(action => displayName(action.Id)));
                countries[i].text = $"<b>{GameScreenText.Country(player.Id)}</b> · {(preview ? "내 차례 상태" : "확정 상태")}\n\n" +
                    $"골드 {player.Gold}   |   원유 {player.Oil}   |   영향력 {player.Influence}\n" +
                    $"골드 생산력 {player.GoldProduction}   |   원유 생산력 {player.OilProduction}\n" +
                    $"지지율 {player.Support}% {GameScreenText.SupportWarning(player, rules)}   |   군사력 {player.Military}\n" +
                    $"기본 일꾼 {player.BaseWorkers}기   |   가용 일꾼 {player.AvailableWorkers}기\n" +
                    $"연구 위치 {player.Research}   |   산업 {player.Industry}단계   |   승점 {player.VictoryPoints}\n" +
                    $"거래소 소유 · {(visible.ExchangeOwner == player.Id ? "소유" : "없음")}\n" +
                    $"특수 행동 예약 · {(reservations.Length == 0 ? "없음" : reservations)}\n" +
                    $"보유 기술 · {(tiles.Length == 0 ? "없음" : tiles)}";
            }
        }

        private void RenderRanking(PublicSnapshot snapshot)
        {
            var result = snapshot.Result;
            heading.text = result == null ? Titles[1] : result.Kind == VictoryKind.Military
                ? "최종 순위 · 군사 승리국 우선" : "최종 순위 · 승점 내역";
            var ordered = result == null ? snapshot.Seats.OrderByDescending(player => player.VictoryPoints).ToArray()
                : result.Ranking.Select(id => snapshot.Seats.Single(player => player.Id == id)).ToArray();
            rankingChart.Draw(ordered, rules);
            for (int i = 0; i < ordered.Length; i++)
            {
                var player = ordered[i];
                int place = result != null ? i + 1 : 1 + ordered.Count(other => other.VictoryPoints > player.VictoryPoints);
                bool tied = result == null && ordered.Count(other => other.VictoryPoints == player.VictoryPoints) > 1;
                string ledger = string.Join(" · ", player.VictoryPointsBySource.Where(entry => entry.Value != 0)
                    .Select(entry => $"{scoreSource(entry.Key)} +{entry.Value}점"));
                ranking[i].text = $"<b>{(tied ? "공동 " : "")}{place}위 · {GameScreenText.Country(player.Id)} · {player.VictoryPoints}점</b>\n" +
                    (ledger.Length == 0 ? "획득 내역 없음" : ledger);
            }
        }

        private void RenderTechnologies(PublicSnapshot snapshot)
        {
            var finalReward = rules.ResearchRewards.Single(reward => reward.Effect.Kind == EffectKind.AcquireFinalTechnology);
            foreach (var card in technologies)
            {
                var technology = rules.Technologies.Single(item => item.Id == card.TechnologyId);
                var owner = snapshot.Tiles[technology.Id];
                bool final = technology.Tier == finalReward.Effect.Amount;
                string eligibility = final ? $"{technology.Tier}단계 · 연구 {finalReward.Position} 최초 도달"
                    : $"기술 {technology.Tier}단계 · 국가당 1종";
                int seat = -1;
                for (int i = 0; i < snapshot.Seats.Count; i++)
                    if (snapshot.Seats[i].Id == owner) seat = i;
                card.ShowOwner(seat < 0 ? null : seatColors[seat]);
                card.Caption.text = $"<b>{displayName(technology.Id)}</b>\n{eligibility}\n" +
                    string.Join(" · ", technology.Effects.Select(GameScreenText.TechnologyEffect));
                if (final)
                {
                    string reached = string.Join(" · ", snapshot.Seats.Where(player => player.Research >= finalReward.Position)
                        .Select(player => GameScreenText.Country(player.Id)));
                    card.Caption.text += $"\n최종 위치 도달 · {(reached.Length == 0 ? "없음" : reached)}";
                }
            }
        }

        private void RenderIndustry(PublicSnapshot snapshot, IndustryAdvance ownAdvance)
        {
            industryNotice.text = "기본 비용 기준 · 이번 라운드 공통 골드 할인 " + snapshot.IndustryGoldDiscount + "G";
            if (ownAdvance?.NextStage is int next && !ownAdvance.AdvancedThisRound && !ownAdvance.Passed)
                industryNotice.text += $"\n내 차례 적용 비용 · {next}단계 {GameScreenText.Cost(ownAdvance.FinalCost, showZero: true)}";
            for (int i = 0; i < industry.Length; i++)
            {
                int stage = rules.Bounds.MinimumIndustry + i;
                var step = rules.Industries.FirstOrDefault(item => item.Stage == stage);
                // Scene slots use the same fixed A-D seat order as the national profiles.
                for (int seat = 0; seat < rules.CountryCount; seat++)
                    industryProfiles[i * rules.CountryCount + seat].enabled = snapshot.Seats[seat].Industry == stage;
                string details = step == null ? "시작 단계" :
                    $"기본 비용 · {GameScreenText.Cost(step.Cost, showZero: true)}\n" +
                    $"골드 생산력 +{Reward(EffectKind.GoldProduction)}   |   원유 생산력 +{Reward(EffectKind.OilProduction)}   |   승점 +{Reward(EffectKind.VictoryPoints)}";
                industry[i].text = $"<b>{stage}단계</b>\n{details}";

                int Reward(EffectKind kind) => step.Rewards.FirstOrDefault(effect => effect.Kind == kind).Amount;
            }
        }
    }
}
