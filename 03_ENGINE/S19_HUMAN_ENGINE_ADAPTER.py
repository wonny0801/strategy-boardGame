#!/usr/bin/env python3
"""S19-R1 human decision bridge; source S17 engine remains byte-for-byte immutable.

Only replaces the S13B implicit first-available technology choice and the S17
AG04 precommit lookup. All costs, atomic effects, public card ownership, TX
ordering, event records and victory/settlement remain from the imported engine.
"""
import copy
from S17_S16_INTEGRATED_ENGINE import S17Game, TECH, THRESHOLDS, Illegal, Blocked

class S19HumanGame(S17Game):
    def __init__(self, *args, decision_provider=None, **kwargs):
        self._human_decision_provider = decision_provider
        super().__init__(*args, **kwargs)

    def _checkpoint(self):
        # Do not deep-copy a bound human input provider (which may reference
        # this game). Preserve the precise original RNG and event sequence.
        return copy.deepcopy({k: v for k, v in self.__dict__.items()
                              if k != "_human_decision_provider"})

    def _restore(self, checkpoint):
        provider = self._human_decision_provider
        self.__dict__.clear()
        self.__dict__.update(checkpoint)
        self._human_decision_provider = provider

    def _reject_unfinished(self):
        if getattr(self, "_s19_unfinished", None):
            raise Blocked("S19 unfinished transaction; no unsafe replay: " +
                          self._s19_unfinished)

    def place(self, n, action, tech_choices=None, boundary_hook=None):
        self._reject_unfinished()
        checkpoint = self._checkpoint()
        initial_events = len(self.events)
        try:
            return super().place(n, action, tech_choices=tech_choices,
                                 boundary_hook=boundary_hook)
        except (Illegal, Blocked, EOFError, KeyboardInterrupt, Exception) as exc:
            if len(self.events) == initial_events:
                # No independent completed event: an unfinished place() has
                # not committed; undo worker/prepayment/research/claims/RNG.
                self._restore(checkpoint)
            else:
                # A completed nested purchase/approval is irreversible here.
                # Never silently retry the enclosing action or undo that atom.
                self._s19_unfinished = "PLACE_WITH_COMMITTED_CHILD"
            raise Blocked("S19 place interrupted; retry only if no child atom "
                          "was committed") from exc

    def vote(self, n, side, base=1, extra=0):
        self._reject_unfinished()
        try:
            return super().vote(n, side, base, extra)
        except (Illegal, Blocked, EOFError, KeyboardInterrupt, Exception) as exc:
            # AG04 may have committed a last vote, four-country R grant, TX
            # and previous nation's card. A second vote would duplicate them.
            self._s19_unfinished = "AG04_RESOLUTION"
            raise Blocked("S19 AG04 interrupted after committed atoms; "
                          "no automatic vote replay") from exc

    def _choose_live_card(self, nation, tier, available, source):
        """Called only when the engine has a real eligible and unclaimed tier."""
        if not available:
            raise Blocked("no remaining card at stage " + str(tier))
        if self._human_decision_provider is None:
            raise Blocked("human card selection provider missing")
        card_id = self._human_decision_provider(self, nation, tier, tuple(available), source)
        legal_ids = [card[0] for card in available]
        if card_id not in legal_ids:
            # Fail closed; this callback occurs before the corresponding card's effects.
            # The UI must validate numeric choices before calling this method.
            raise Illegal("human-selected card no longer available: " + str(card_id))
        return next(card for card in available if card[0] == card_id)

    def tech_unlock(self, n, choice=None):
        """S13B tier order/effects preserved, no choice.get(tier, available[0])."""
        if choice:
            raise Illegal("S19 does not accept precommitted technology maps")
        p = self.p(n)
        effects = []
        guard = 0
        while True:
            tier = next((t for t, threshold in enumerate(THRESHOLDS, 1)
                         if p.R >= threshold and
                         not any(x.startswith("T"+str(t)+"-") for x in p.claimed)), None)
            if tier is None:
                break
            available = [v for v in TECH[tier] if v[0] not in self.tech_owners]
            cid, target, amount = self._choose_live_card(n, tier, available, "ACTION")
            self.tech_owners[cid] = n
            p.claimed.append(cid)
            effects.append(["CLAIM", cid])
            self.apply_target(p, target, amount, tech=True)
            effects.append([target, amount])
            guard += 1
            if guard > 5:
                raise Blocked("tech unlock recursion")
        # Original S13B TX check occurs after the completed ordinary tech batch.
        if p.R >= 320 and self.tx_owner is None:
            self.tx_owner = n
            effects.append(["TX-01_CLAIM", n])
        return effects

    def _agenda_technology_batch(self, n):
        """Original S17 AG04 card-by-card events and TX checks with live choice."""
        p = self.p(n)
        guard = 0
        cards = 0
        while True:
            tier = next((t for t, threshold in enumerate(THRESHOLDS, 1)
                         if p.R >= threshold and
                         not any(x.startswith("T"+str(t)+"-") for x in p.claimed)), None)
            if tier is None:
                break
            available = [v for v in TECH[tier] if v[0] not in self.tech_owners]
            cid, target, amount = self._choose_live_card(n, tier, available, "AG04")
            before = self.snap()
            self.tech_owners[cid] = n
            p.claimed.append(cid)
            self.apply_target(p, target, amount, tech=True)
            self.record(n, "AG04_TECH_CARD", before,
                        [["CLAIM", cid], ["TECH_TIER", tier], [target, amount]],
                        boundary="exclusive claim and full immediate effect; then eligibility recheck")
            cards += 1
            tx_before = self.snap()
            tx_atoms = []
            self._claim_tx(tx_atoms)
            if tx_atoms:
                self.record(n, "AG04_TX_AFTER_CARD", tx_before, tx_atoms,
                            boundary="first TX eligibility after full card effect")
            guard += 1
            if guard > 5:
                raise Blocked("AG04 tech unlock recursion")
        before = self.snap()
        self.record(n, "AG04_TECH_BATCH", before, [["BATCH_DONE", n, cards]],
                    boundary="zero resource delta: country batch completed")
