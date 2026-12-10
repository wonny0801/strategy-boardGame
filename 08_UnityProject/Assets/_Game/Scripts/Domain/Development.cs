using System;
using System.Linq;

namespace StrategyBoardGame.Domain
{
    internal sealed partial class GameState
    {
        private int UnitPrice(bool oil) => oil ? Rules.Exchange.OilPriceGold : Rules.Exchange.InfluencePriceGold;
        private long UnitContribution(int price) => (long)price * Rules.Exchange.FundPercent / 100;

        private int LimitByFundCapacity(int quantity, int price)
        {
            long contribution = UnitContribution(price);
            return contribution == 0 ? quantity : (int)Math.Min(quantity, (int.MaxValue - Fund) / contribution);
        }

        internal int MaximumPurchase(bool oil)
        {
            if (Actor < 0 || !ExchangeOpen) return 0;
            var p = Players[Actor];
            int price = UnitPrice(oil);
            int limit = Math.Min(p.Gold / price, int.MaxValue - (oil ? p.Oil : p.Influence));
            return LimitByFundCapacity(limit, price);
        }

        internal bool ExchangeOpen => ChoiceTier == 0 && !MilitaryVictoryPending &&
            (Phase is MatchPhase.Development or MatchPhase.AgendaVoting or MatchPhase.Industry);

        internal void Buy(bool oil, int count)
        {
            if (!ExchangeOpen) RequireDevelopment();
            if (count < 0) throw new InvalidOperationException("InvalidQuantity");
            int price = UnitPrice(oil);
            var player = Players[Actor];
            long total = (long)price * count;
            if (total > player.Gold) throw new InvalidOperationException("InsufficientGold");
            checked
            {
                player.Gold -= (int)total;
                if (oil) player.Oil += count;
                else player.Influence += count;
                long contribution = UnitContribution(price);
                Fund += (int)(contribution * count);
            }
        }

        internal void Place(string id)
        {
            RequireDevelopment();
            var action = Rules.Actions.FirstOrDefault(item => item.Id == id);
            if (action == null) throw new InvalidOperationException("UnknownSlot");
            if (action.Special.Kind == SpecialKind.ExchangeAcquisition && ExchangeOwner != null)
                throw new InvalidOperationException("ExchangeClosed");
            if (Placed || Slots[id] != null) throw new InvalidOperationException("PlacementUnavailable");
            var p = Players[Actor];
            var cost = action.PlacementCost;
            if (p.Workers < action.Workers || p.Gold < cost.Gold || p.Oil < cost.Oil || p.Influence < cost.Influence)
                throw new InvalidOperationException("InsufficientResources");
            p.Gold -= cost.Gold;
            p.Oil -= cost.Oil;
            p.Influence -= cost.Influence;
            int temporary = Math.Min(action.Workers, p.TemporaryWorkers);
            p.TemporaryWorkers -= temporary;
            p.AvailableBase -= action.Workers - temporary;
            Placed = true;
            if (action.Occupancy != Occupancy.Unlimited) Slots[id] = p.Id;
            if (action.Occupancy != Occupancy.Reservation)
            {
                PushEffects(action.Effects, true);
                Resolve();
            }
        }

        private void RequireDevelopment()
        {
            if (ChoiceTier != 0) throw new InvalidOperationException("TechnologyRequired");
            if (Phase != MatchPhase.Development) throw new InvalidOperationException("WrongPhase");
            if (MilitaryVictoryPending) throw new InvalidOperationException("VictoryPending");
        }

        private void Apply(PlayerState p, Effect effect, bool fromSlot)
        {
            checked
            {
                switch (effect.Kind)
                {
                    case EffectKind.Gold:
                        if (p.Support >= Rules.Politics.NonRiotSupportThreshold) p.Gold += effect.Amount;
                        break;
                    case EffectKind.Oil: p.Oil += effect.Amount; break;
                    case EffectKind.Influence: p.Influence += effect.Amount; break;
                    case EffectKind.Military:
                        p.Military += effect.Amount;
                        if (fromSlot && Tiles["T2-04"] == p.Id)
                            p.Military += Rules.Technologies.Single(tile => tile.Id == "T2-04").Effects.Single().Amount;
                        break;
                    case EffectKind.VictoryPoints:
                        _ = p.Points.Values.Sum() + effect.Amount;
                        p.Points.Add("T4-01", effect.Amount);
                        break;
                    case EffectKind.GoldProduction: p.GoldProduction += effect.Amount; break;
                    case EffectKind.OilProduction: p.OilProduction += effect.Amount; break;
                    case EffectKind.TemporaryWorkers:
                        _ = p.Workers + effect.Amount;
                        p.TemporaryWorkers += effect.Amount;
                        break;
                    case EffectKind.Support:
                        p.Support = (int)Math.Min(Rules.Bounds.MaximumSupport, (long)p.Support + effect.Amount);
                        break;
                    default: throw new InvalidOperationException("UnsupportedEffect");
                }
            }
        }
    }
}
