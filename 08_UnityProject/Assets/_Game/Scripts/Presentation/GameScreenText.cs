using StrategyBoardGame.Application;
using System.Collections.Generic;
using System.Linq;
using StrategyBoardGame.Domain;
using TMPro;

namespace StrategyBoardGame.Presentation
{
    internal static class GameScreenText
    {
        internal static string Icon(TMP_Text label, string name, string fallback = "")
        {
            if (label.spriteAsset == null) return fallback;
            TMP_SpriteAsset.SearchForSpriteByHashCode(label.spriteAsset, TMP_TextUtilities.GetHashCode(name),
                includeFallbacks: true, out int index);
            if (index < 0) return fallback;
            string sprite = $"<sprite name=\"{name}\">";
            // The oil artwork has a dark silhouette even at full tint.
            return name is "icon_resource_oil" or "icon_production_oil"
                ? $"<mark=#8BAAC4>{sprite}</mark>" : sprite;
        }

        internal static string CountryToken(TMP_Text label, string id, string fallback = "") => id == null
            ? fallback : Icon(label, $"icon_nation_{id.ToLowerInvariant()}", fallback);

        internal static string Country(string id, string empty = "—") => id == null ? empty : $"{id}국";

        internal static string Phase(MatchPhase phase) => phase switch
        {
            MatchPhase.OrderSelection => "행동순서 선택",
            MatchPhase.Development => "발전",
            MatchPhase.AgendaBoundary => "안건 준비",
            MatchPhase.AgendaVoting => "안건 투표",
            MatchPhase.AgendaResearch => "의무 연구",
            MatchPhase.Industry => "산업",
            MatchPhase.MilitaryMaintenance => "군사 유지비 정산",
            MatchPhase.Ended => "게임 종료",
            _ => "단계 확인 불가"
        };

        internal static string SupportWarning(PlayerView player, RuleSet rules) =>
            player.Support < rules.Politics.NonRiotSupportThreshold ? "<color=#FF927F>폭동 · 골드 제한</color>" :
            player.Support < rules.Politics.NormalSupportThreshold ? "<color=#FFD18A>골드 생산 제한</color>" : "";

        internal static string Vote(VoteSide side) => side == VoteSide.Yes ? "찬성" : "반대";

        internal static string Cost(Cost cost, bool showZero = false)
        {
            var values = new List<string>(3);
            if (showZero || cost.Gold != 0) values.Add($"{cost.Gold}G");
            if (showZero || cost.Oil != 0) values.Add($"원유 {cost.Oil}");
            if (showZero || cost.Influence != 0) values.Add($"영향력 {cost.Influence}");
            return string.Join(" · ", values);
        }

        internal static string Effect(Effect effect) => effect.Kind switch
        {
            EffectKind.Gold => $"골드 +{effect.Amount}",
            EffectKind.Oil => $"원유 +{effect.Amount}",
            EffectKind.GoldProduction => $"골드 생산력 +{effect.Amount}",
            EffectKind.OilProduction => $"원유 생산력 +{effect.Amount}",
            EffectKind.Support => $"지지율 +{effect.Amount}%p",
            EffectKind.Influence => $"영향력 +{effect.Amount}",
            EffectKind.Military => $"군사력 +{effect.Amount}",
            EffectKind.ResearchAdvance => $"연구 {effect.Amount}칸 전진",
            EffectKind.TemporaryWorkers => $"임시 일꾼 +{effect.Amount}기",
            EffectKind.VictoryPoints => $"승점 +{effect.Amount}",
            EffectKind.ReduceNaturalSupportLoss => $"지지율 자연 감소량 −{effect.Amount}%p",
            EffectKind.ReduceIndustryGoldCost => $"산업 발전 비용 −{effect.Amount}G",
            EffectKind.AgendaInfluence => $"안건 시작 시 영향력 +{effect.Amount}",
            EffectKind.ActionMilitaryBonus => $"행동칸 군사력 보상 +{effect.Amount}",
            EffectKind.RoundWorkers => $"기본 일꾼 +{effect.Amount}기",
            EffectKind.ReduceMilitaryOilCost => $"군사 유지비 원유 −{effect.Amount}",
            EffectKind.ForceGoldLoss => $"골드 −{effect.Amount}",
            EffectKind.ForceOilLoss => $"원유 −{effect.Amount}",
            EffectKind.ForceSupportLoss => $"지지율 −{effect.Amount}%p",
            EffectKind.ChooseTechnology => "기술 선택",
            EffectKind.AcquireFinalTechnology => "최종 기술 획득",
            EffectKind.AcquireExchange => $"거래소 영구 소유권 · 승점 +{effect.Amount}",
            EffectKind.DeclareVictory => "군사 즉시 승리",
            EffectKind.ReserveExchange => "거래소 인수 예약",
            EffectKind.ReserveDeclaration => "즉시 승리 권한 예약",
            _ => "효과 확인 불가"
        };

        internal static string TechnologyEffect(Effect effect)
        {
            string timing = effect.Timing switch
            {
                EffectTiming.OnAcquisition => "획득 즉시",
                EffectTiming.RoundSettlement => "라운드 정산",
                EffectTiming.Industry => "산업 발전 시",
                EffectTiming.SubsequentActionSlot => "이후 행동칸 이용 시",
                EffectTiming.NextRoundPreparation => "다음 라운드 준비부터",
                EffectTiming.MaintenanceAndDeclaration => "유지비 정산 및 선포 시",
                _ => ""
            };
            return timing.Length == 0 ? Effect(effect) : $"{Effect(effect)} ({timing})";
        }

        internal static string AgendaEffects(IReadOnlyList<Effect> effects, TMP_Text label)
        {
            if (effects.Count == 0) return "효과 없음";
            return string.Join(" · ", effects.Select(effect =>
            {
                string target = effect.Target switch
                {
                    EffectTarget.AllCountries => "모든 국가",
                    EffectTarget.Chair => "의장",
                    EffectTarget.YesVoters => "찬성 진영",
                    EffectTarget.NoVoters => "반대 진영",
                    _ => "행동국"
                };
                string icon = effect.Kind switch
                {
                    EffectKind.Gold or EffectKind.ForceGoldLoss => "resource_gold",
                    EffectKind.Oil or EffectKind.ForceOilLoss => "resource_oil",
                    EffectKind.Support or EffectKind.ForceSupportLoss => "stat_approval",
                    EffectKind.Military => "stat_military",
                    EffectKind.ResearchAdvance => "stat_research_progress",
                    EffectKind.ReduceIndustryGoldCost => "stat_industry",
                    _ => null
                };
                return $"{target} {(icon == null ? "" : Icon(label, "icon_" + icon))} {Effect(effect)}";
            }));
        }

        internal static string Failure(string reason) => reason switch
        {
            null => "발동 가능",
            "Busy" => "이전 명령을 처리 중입니다.",
            "GameEnded" => "게임이 종료되었습니다.",
            "NoActiveTurn" => "진행 중인 차례가 없습니다.",
            "WrongActor" => "현재 행동국만 조작할 수 있습니다.",
            "StaleCommand" or "InvalidCommandId" => "화면을 갱신한 뒤 다시 시도하세요.",
            "VictoryPending" => "승리 예정입니다. 차례를 초기화하거나 확정하세요.",
            "WrongPhase" => "현재 단계에서 사용할 수 없습니다.",
            "OrderRequired" => "행동순서를 선택하세요.",
            "OrderUnavailable" => "선택할 수 없는 행동순서입니다.",
            "PlacementRequired" => "일꾼을 배치하세요.",
            "PlacementUnavailable" or "UnknownSlot" => "이 행동칸에 배치할 수 없습니다.",
            "InsufficientGold" => "골드가 부족합니다.",
            "InsufficientResources" => "자원이 부족합니다.",
            "ExchangeClosed" => "지금은 거래소를 이용할 수 없습니다.",
            "InvalidQuantity" => "구매 수량을 확인하세요.",
            "TechnologyRequired" => "기술을 먼저 선택하세요.",
            "InvalidChoice" or "UnexpectedChoice" or "UnavailableTechnology" => "선택할 수 없는 기술입니다.",
            "VoteRequired" => "찬성 또는 반대를 선택하세요.",
            "InvalidVoteAmount" => "투표에 사용할 영향력 수량을 확인하세요.",
            "IndustryDecisionRequired" => "산업 발전 또는 패스를 선택하세요.",
            "IndustryAlreadyAdvanced" => "이미 산업 발전을 완료했습니다.",
            "IndustryPassed" => "산업 발전을 패스했습니다.",
            "IndustryMaximum" => "산업 최고 단계에 도달했습니다.",
            "MaintenanceUnavailable" or "InvalidMaintenancePayment" => "군사 유지비 납부 조건을 확인하세요.",
            "Exchange already owned" => "인수 완료",
            "Reserve this action first" => "예약 필요",
            "Insufficient acquisition resources" => "인수 자원 부족",
            "Military must exceed all rivals combined" => "군사력 조건 미충족",
            "Full maintenance required" => "유지비 전액 충당 필요",
            "Special action unavailable" => "발동 불가",
            "ArithmeticOverflow" => "처리할 수 있는 수치 범위를 넘었습니다.",
            _ => "명령을 처리할 수 없습니다."
        };
    }
}
