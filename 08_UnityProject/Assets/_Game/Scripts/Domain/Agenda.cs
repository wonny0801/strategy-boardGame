using System;
using System.Collections.Generic;
using System.Linq;

namespace StrategyBoardGame.Domain
{
    public enum VoteSide { Yes, No }
    public enum AgendaOutcome { Yes, No, Void }

    internal sealed partial class GameState
    {
        internal AgendaRule Agenda;
        internal int Chair = -1;
        internal int DeckPosition, IndustryGoldDiscount;
        internal VoteSide? PendingVote;
        internal int PendingVoteAmount;
        internal List<(int Seat, VoteSide Side, int Amount)> Votes = new();
        internal AgendaOutcome? Outcome;
        private int agendaResearchIndex, agendaResearchAdvance;

        internal int VoteSeat(int position) => (Chair + 1 + position) % Players.Length;

        internal void StartAgenda()
        {
            if (Phase != MatchPhase.AgendaBoundary) return;

            Chair = Order.Aggregate((best, next) =>
                Players[next].Support >= Players[best].Support ? next : best);
            var chair = Players[Chair];
            int points = Rules.Politics.ChairVictoryPoints;
            checked
            {
                _ = chair.Points.Values.Sum() + points;
                chair.Points.Add("Chair", points);
                var diplomacy = Rules.Technologies.Single(tile => tile.Id == "T2-02").Effects.Single();
                foreach (var player in Players)
                {
                    player.Influence += player.Support / Rules.Politics.SupportPerInfluence;
                    if (Tiles["T2-02"] == player.Id) player.Influence += diplomacy.Amount;
                }
            }
            string agendaId = Deck[DeckPosition++];
            Agenda = Rules.Agendas.Single(card => card.Id == agendaId);
            Phase = MatchPhase.AgendaVoting;
            Actor = VoteSeat(0);
        }

        internal void SelectVote(VoteSide side, int amount)
        {
            if (Phase != MatchPhase.AgendaVoting) throw new InvalidOperationException("WrongPhase");
            if (amount < 0 || amount > Players[Actor].Influence)
                throw new InvalidOperationException("InvalidVoteAmount");
            PendingVote = side;
            PendingVoteAmount = amount;
        }

        internal long TotalVotes(VoteSide side) => Votes.Where(vote => vote.Side == side).Sum(vote => (long)vote.Amount);

        private void ConfirmVote()
        {
            if (!PendingVote.HasValue) throw new InvalidOperationException("VoteRequired");
            Players[Actor].Influence -= PendingVoteAmount;
            Votes.Add((Actor, PendingVote.Value, PendingVoteAmount));
            PendingVote = null;
            PendingVoteAmount = 0;
            if (Votes.Count < Players.Length)
            {
                Actor = VoteSeat(Votes.Count);
                return;
            }

            long yes = TotalVotes(VoteSide.Yes), no = TotalVotes(VoteSide.No);
            Outcome = yes == no ? AgendaOutcome.Void : yes > no ? AgendaOutcome.Yes : AgendaOutcome.No;
            if (Outcome != AgendaOutcome.Void)
            {
                var effects = Outcome == AgendaOutcome.Yes ? Agenda.YesEffects : Agenda.NoEffects;
                foreach (var effect in effects) ApplyAgendaEffect(effect);
            }
            if (agendaResearchAdvance == 0) EnterIndustry();
        }

        private void ApplyAgendaEffect(Effect effect)
        {
            if (effect.Kind == EffectKind.ReduceIndustryGoldCost)
            {
                IndustryGoldDiscount = effect.Amount;
                return;
            }
            if (effect.Kind == EffectKind.ResearchAdvance)
            {
                agendaResearchAdvance = effect.Amount;
                Phase = MatchPhase.AgendaResearch;
                Actor = Order[0];
                return;
            }

            IEnumerable<int> targets = effect.Target switch
            {
                EffectTarget.AllCountries => Order,
                EffectTarget.Chair => new[] { Chair },
                EffectTarget.YesVoters => Votes.Where(vote => vote.Side == VoteSide.Yes).Select(vote => vote.Seat),
                EffectTarget.NoVoters => Votes.Where(vote => vote.Side == VoteSide.No).Select(vote => vote.Seat),
                _ => throw new InvalidOperationException("UnsupportedAgendaTarget")
            };
            foreach (int seat in targets)
            {
                var player = Players[seat];
                switch (effect.Kind)
                {
                    case EffectKind.ForceGoldLoss: player.Gold = Math.Max(0, player.Gold - effect.Amount); break;
                    case EffectKind.ForceOilLoss: player.Oil = Math.Max(0, player.Oil - effect.Amount); break;
                    case EffectKind.ForceSupportLoss:
                        player.Support = Math.Max(Rules.Bounds.MinimumSupport, player.Support - effect.Amount);
                        break;
                    default: Apply(player, effect, false); break;
                }
            }
        }

        // Called on a fresh copy of the state immediately before this country's advancement.
        internal void BeginMandatoryResearch()
        {
            if (Phase != MatchPhase.AgendaResearch) return;
            Frames.Add(new EffectFrame(EffectKind.ResearchAdvance, agendaResearchAdvance, false));
            Resolve();
        }

        private void ConfirmMandatoryResearch()
        {
            if (ChoiceTier != 0) throw new InvalidOperationException("TechnologyRequired");
            if (++agendaResearchIndex == Order.Length) EnterIndustry();
            else Actor = Order[agendaResearchIndex];
        }

        private void EnterIndustry()
        {
            Phase = MatchPhase.Industry;
            Actor = Order[0];
        }
    }
}
