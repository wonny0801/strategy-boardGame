#!/usr/bin/env python3
"""S19-R1 human decision bridge; source S17 engine remains byte-for-byte immutable.

Only replaces the S13B implicit first-available technology choice and the S17
AG04 precommit lookup. All costs, atomic effects, public card ownership, TX
ordering, event records and victory/settlement remain from the imported engine.
"""
import copy
from S17_S16_INTEGRATED_ENGINE import S17Game, TECH, THRESHOLDS, NAMES, GENERAL, Illegal, Blocked

class S19HumanGame(S17Game):
    def __init__(self, *args, decision_provider=None, **kwargs):
        self._human_decision_provider = decision_provider
        self._s19_ag04 = None
        self._s19_place = None
        self._s19_unfinished = None
        self._s19_pause_stage = None
        super().__init__(*args, **kwargs)

    def _checkpoint(self):
        # Do not deep-copy a bound human input provider (which may reference
        # this game). Preserve the precise original RNG and event sequence.
        return copy.deepcopy({k: v for k, v in self.__dict__.items()
                              if k not in ("_human_decision_provider", "_s19_place")})

    def _restore(self, checkpoint):
        provider = self._human_decision_provider
        self.__dict__.clear()
        self.__dict__.update(checkpoint)
        self._human_decision_provider = provider
        self._s19_place = None

    def _reject_unfinished(self):
        if getattr(self, "_s19_unfinished", None):
            raise Blocked("S19 unfinished transaction; no unsafe replay: " +
                          self._s19_unfinished)

    def place(self, n, action, tech_choices=None, boundary_hook=None):
        self._reject_unfinished()
        if self._s19_place is not None:
            raise Blocked("existing pending parent action must resume first")
        checkpoint = self._checkpoint()
        initial_events = len(self.events)
        before = self.snap()
        def wrapped_hook(game, actor, position):
            # This hook runs only at the original S13B after-P-atom boundary.
            self._s19_place = {"actor": n, "action": action,
                               "before": before, "phase": "hook",
                               "hook": boundary_hook, "tech_choices": tech_choices}
            boundary_hook(game, actor, position)
            self._s19_place["phase"] = "tail"
            checkpoint_after_hook = self._checkpoint()
            checkpoint_after_hook["atom_window"] = False
            checkpoint_after_hook["turn_phase"] = "ACTION_BEFORE"
            self._s19_place["tail_checkpoint"] = checkpoint_after_hook

        try:
            result = super().place(n, action, tech_choices=tech_choices,
                                   boundary_hook=wrapped_hook if boundary_hook else None)
            self._s19_place = None
            return result
        except (Illegal, Blocked, EOFError, KeyboardInterrupt) as exc:
            if len(self.events) == initial_events:
                self._restore(checkpoint)
            elif self._s19_place is not None:
                context = self._s19_place
                if context["phase"] == "tail":
                    # Any partial technology choices after the last committed
                    # child are still unrecorded. Rewind ONLY this tail.
                    self._restore(context["tail_checkpoint"])
                    self._s19_place = context
                self._s19_unfinished = "PLACE_WITH_COMMITTED_CHILD"
            else:
                self._s19_unfinished = "PLACE_UNCLASSIFIED_COMMITTED_EVENT"
            raise Blocked("S19 place input paused; committed children preserved"
                          if getattr(self, "_s19_unfinished", None)
                          else "S19 place interrupted; action rolled back") from exc
        except Exception:
            if len(self.events) == initial_events:
                self._restore(checkpoint)
            else:
                self._s19_unfinished = "PROGRAM_ERROR_PLACE"
            raise

    def resume_place(self):
        if self._s19_unfinished != "PLACE_WITH_COMMITTED_CHILD" or self._s19_place is None:
            raise Blocked("no resumable parent placement")
        ctx = self._s19_place
        n = ctx["actor"]
        action = ctx["action"]
        if self.current() != n or self.phase != "actions":
            raise Blocked("resumption has wrong active actor/phase")
        try:
            if ctx["phase"] == "hook":
                old_phase = self.turn_phase
                self.atom_window = True
                self.turn_phase = "BETWEEN_COMPLETED_ATOMS"
                try:
                    if ctx["hook"] is None:
                        raise Blocked("missing original legal boundary hook")
                    ctx["hook"](self, n, "after_P_atom")
                finally:
                    self.atom_window = False
                    self.turn_phase = old_phase
                ctx["phase"] = "tail"
                ctx["tail_checkpoint"] = self._checkpoint()
            if ctx["phase"] != "tail":
                raise Blocked("unknown pending parent stage")
            return self._finish_parent_tail(ctx)
        except (Illegal, Blocked, EOFError, KeyboardInterrupt) as exc:
            ctx = self._s19_place
            if ctx and ctx["phase"] == "tail":
                self._restore(ctx["tail_checkpoint"])
                self._s19_place = ctx
            self._s19_unfinished = "PLACE_WITH_COMMITTED_CHILD"
            raise Blocked("parent input paused; resume from pending original atom") from exc
        except Exception:
            self._s19_unfinished = "PROGRAM_ERROR_PLACE"
            raise

    def _finish_parent_tail(self, ctx):
        # Exact remaining GENERAL-action branch from S13B.place(), called
        # only after its original P-first hook; no second worker or prepay.
        n, action = ctx["actor"], ctx["action"]
        cost, target, amount, pdelta = GENERAL[action]
        if not pdelta:
            raise Blocked("parent continuation only allowed after P atom")
        p = self.p(n)
        atoms = []
        if cost:
            atoms.append(["G_PREPAY", -cost])
        atoms.append(["P_FIRST", pdelta])
        if not self.ended:
            if target == "R" and n == "N04":
                amount += 3
            self.apply_target(p, target, amount,
                              political=(target == "P" or
                                         target == "G" and action.startswith("ECON")))
            atoms.append([target, amount if target != "G" or
                          not action.startswith("ECON") else self.pay(amount, p.rate)])
            if target == "R":
                atoms.extend(self.tech_unlock(n, ctx["tech_choices"]))
        self.refresh()
        self.record(n, action, ctx["before"], atoms,
                    boundary="complete legal atoms; next player turn")
        if not self.ended:
            self.check_win(n)
        self.advance(n)
        if not self.ended:
            self._pending_action = True
            self.turn_phase = "ACTION_AFTER"
        self._s19_place = None
        self._s19_unfinished = None
        return True

    def vote(self, n, side, base=1, extra=0):
        self._reject_unfinished()
        if self._s19_ag04 is not None:
            raise Blocked("AG04 completion pending: use resume_agenda")
        checkpoint = self._checkpoint()
        try:
            return super().vote(n, side, base, extra)
        except (Illegal, Blocked, EOFError, KeyboardInterrupt) as exc:
            if self._s19_ag04 is not None:
                raise Blocked("AG04 selection paused; use resume_agenda") from exc
            if len(self.events) == len(checkpoint["events"]):
                self._restore(checkpoint)
            else:
                self._s19_unfinished = "UNCLASSIFIED_VOTE_ATOM"
            raise Blocked("S19 vote failed at an atomic boundary") from exc
        except Exception:
            self._s19_unfinished = "PROGRAM_ERROR_VOTE"
            raise

    def resolve_agenda(self):
        # Delegation for other cards and both no-effect votes is exact S17.
        forvotes = sum(v["count"] for v in self.agenda_votes.values()
                       if v["side"] == "FOR")
        against = sum(v["count"] for v in self.agenda_votes.values()
                      if v["side"] == "AGAINST")
        if (self.agenda_card != "AG-04" or forvotes <= against):
            return super().resolve_agenda()
        if self._s19_ag04 is not None or self.agenda_result is not None:
            raise Blocked("duplicate AG04 resolution")
        self._s19_ag04 = {"phase": "grant", "nation_index": 0,
                          "cards": 0, "tier": None,
                          "forvotes": forvotes, "against": against,
                          "last_vote_committed": len(self.agenda_votes) == 4}
        self._step_ag04()

    def resume_agenda(self):
        if self._s19_ag04 is None:
            raise Blocked("no interrupted AG04 continuation")
        self._reject_unfinished()
        return self._step_ag04()

    def _step_ag04(self):
        # Only a genuine input interruption at the card menu is resumable.
        c = self._s19_ag04
        if c is None:
            raise Blocked("AG04 continuation not active")
        while True:
            stage = c["phase"]
            if self._s19_pause_stage == stage:
                self._s19_pause_stage = None
                raise Blocked("AG04 paused at completed-atom boundary " + stage)
            if stage == "grant":
                before = self.snap()
                for n in NAMES:
                    self.p(n).R += 2
                self.record(None, "AG04_RESEARCH_SIMULTANEOUS", before,
                            [[n, "R", 2] for n in NAMES],
                            boundary="one atomic four-country grant")
                c["phase"] = "tx_before_batch"
            elif stage == "tx_before_batch":
                before = self.snap()
                atoms = []
                self._claim_tx(atoms)
                self.record(None, "AG04_TX_PRE_BATCH", before, atoms,
                            boundary="single TX decision after common grant")
                c["phase"] = "card"
            elif stage == "card":
                if c["nation_index"] == len(self.order):
                    c["phase"] = "finalize"
                    continue
                nation = self.order[c["nation_index"]]
                p = self.p(nation)
                tier = next((t for t, threshold in enumerate(THRESHOLDS, 1)
                             if p.R >= threshold and not any(
                                 x.startswith("T" + str(t) + "-")
                                 for x in p.claimed)), None)
                c["tier"] = tier
                if tier is None:
                    c["phase"] = "batch_end"
                    continue
                available = [v for v in TECH[tier] if v[0] not in self.tech_owners]
                # Failed choice leaves all completed cards untouched and
                # resumes at this exact nation and the refreshed tier.
                try:
                    cid, target, amount = self._choose_live_card(
                        nation, tier, available, "AG04")
                except (EOFError, KeyboardInterrupt, Illegal, Blocked) as exc:
                    raise Blocked("AG04 human choice paused at " +
                                  nation + " tier " + str(tier)) from exc
                except Exception:
                    self._s19_unfinished = "PROGRAM_ERROR_AG04"
                    raise
                before = self.snap()
                self.tech_owners[cid] = nation
                p.claimed.append(cid)
                self.apply_target(p, target, amount, tech=True)
                self.record(nation, "AG04_TECH_CARD", before,
                            [["CLAIM", cid], ["TECH_TIER", tier], [target, amount]],
                            boundary="exclusive claim and full immediate effect; then eligibility recheck")
                c["cards"] += 1
                c["phase"] = "tx_after_card"
            elif stage == "tx_after_card":
                nation = self.order[c["nation_index"]]
                before = self.snap()
                atoms = []
                self._claim_tx(atoms)
                if atoms:
                    self.record(nation, "AG04_TX_AFTER_CARD", before, atoms,
                                boundary="first TX eligibility after full card effect")
                c["phase"] = "card"
            elif stage == "batch_end":
                nation = self.order[c["nation_index"]]
                before = self.snap()
                self.record(nation, "AG04_TECH_BATCH", before,
                            [["BATCH_DONE", nation, c["cards"]]],
                            boundary="zero resource delta: country batch completed")
                c["nation_index"] += 1
                c["tier"] = None
                c["cards"] = 0
                c["phase"] = "card"
            elif stage == "finalize":
                before = self.snap()
                atoms = [["TALLY", c["forvotes"], c["against"], "FOR"],
                         ["AG04_CHILD_EVENTS_LEDGER_ONLY"]]
                self.agenda_result = "FOR"
                self.discard_pile.append(self.agenda_card)
                atoms.append(["I_REMAIN_FOR_INDUSTRY", dict(self.influence)])
                self.phase = "industry"
                self.turn_phase = "INDUSTRY_OPEN"
                self.industry_index = 0
                self.refresh()
                self.record(None, "AGENDA_RESOLVE", before, atoms,
                            boundary="summary only for AG04; no duplicated child payments")
                self._s19_ag04 = None
                return True
            else:
                raise Blocked("unknown AG04 continuation stage: " + str(stage))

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
