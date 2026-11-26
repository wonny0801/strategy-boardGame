"""Explicit decision ownership for the mixed S19 browser input path.

The decision loops mirror S19's input menus. All state changes continue to
use the S19 adapter. The legacy four-human path calls S19 directly.
"""
from S19_HUMAN_CLI import APPROVALS, INDUSTRY, NAMES, Blocked, action_description
from S20_AI_CONTROLLERS import DecisionContext


class MixedDecisionRouter:
    engine_parent = None
    last_placement = None
    last_vote = None

    @property
    def current_sequence(self):
        return self.session.record.inputs[-1]["sequence"]

    def decide(self, owner, kind, caption, options, *, engine_actor=..., parent=None,
               agenda=None, tech_tier=None):
        options = list(options)
        if not options:
            raise Blocked("No S19 decision candidates")
        if engine_actor is ...:
            engine_actor = owner
        context = DecisionContext(owner, kind, engine_actor, parent,
                                  agenda=agenda, tech_tier=tech_tier)
        return options[self.ask(caption, options, context=context)]

    def quantity(self, owner, caption, maximum):
        return self.decide(owner, "OIL_QUANTITY", caption, range(1, maximum+1),
                           parent=self.current_sequence)

    def resume(self, engine_method):
        previous = self.engine_parent
        self.engine_parent = self.current_sequence
        sequence = self.engine_parent
        event_count = len(self.game.events)
        try:
            result = engine_method()
            events = self.game.events[event_count:]
            self.session.record.resolve_technology_children(sequence, events)
            event = next((e for e in reversed(events) if e["legality"]), None)
            self.session.engine_result(True, engine_method.__name__, None, event, sequence=sequence)
            return result
        finally:
            self.engine_parent = previous

    def mixed_objectives(self, draft):
        common = ["NO-01", "NO-02", "NO-03", "NO-04"]
        objectives = {}
        for n in draft:
            hard = "NO-%02d" % (int(n[-1])+4)
            goal = self.decide(n, "OBJECTIVE", f"{n} public objective", common+[hard],
                               engine_actor=None)
            objectives[n] = goal
            self.session.objective_chosen(n, goal)
            if goal in common:
                common.remove(goal)
        return objectives

    def live_tech_choice(self, game, n, tier, available, source):
        """Only actual eligibility invokes this callback, after prior card effects.

        The decision provider sees just the live unowned public cards for this
        tier. No precommitments, no implicit engine default.
        """
        labels = [f"{cid} ({target} {amount:+})" for cid, target, amount in available]
        self.say(f"Technology decision: {n}, source={source}, R={game.p(n).R}, "
                 f"tier={tier}, already owned={game.p(n).claimed}")
        chosen = self.decide(n, "TECH_LIVE", f"{n} technology tier {tier}: choose now ({source})", labels, tech_tier=tier,
                             engine_actor=game.agenda_chair if source == "AG04" else game.current(),
                             parent=self.engine_parent)
        return chosen.split(" ")[0]

    def atomic_boundary(self, game, n, position):
        """Called only from S13B's completed after_P_atom hook.

        There is no new atomic boundary, and no discards in this window.
        """
        if position != "after_P_atom" or not game.atom_window:
            raise Blocked("unapproved atomic boundary")
        while not game.ended:
            self.say(f"Completed P atom: {n} P={game.p(n).P}; "
                     f"boundary={game.turn_phase}; position={position}")
            commands = ["continue action"]
            p = game.p(n)
            price = max(8, 20-p.D-(2 if n == "N01" else 0))
            if p.G >= price:
                commands.append("purchase oil")
            for action in APPROVALS:
                if game.occupied.get(action) == n and action not in game.closed:
                    commands.append("approve " + action)
            decision = self.decide(n, "ATOMIC", f"{n} BETWEEN_COMPLETED_ATOMS after_P_atom",
                                   commands, parent=self.engine_parent)
            if decision == "continue action":
                break
            if decision == "purchase oil":
                quantity = self.quantity(n, f"atomic oil count (G{price}/unit)", p.G//price)
                self.submit(game, "purchase", n, quantity, boundary="between_completed_atoms")
            elif decision.startswith("approve "):
                self.submit(game, "approve", n, decision[8:],
                            boundary="between_completed_atoms")
            if game.ended:
                # S13B already triggered the original military terminal branch.
                # S13B's base place() may still append its aggregate placement
                # event; do not create an artificial new win/round event here.
                return

    def order_choices(self, game):
        self.game = game
        rng_state = game.rng.getstate()
        tie = NAMES[:]
        game.rng.shuffle(tie)
        game.rng.setstate(rng_state)
        priority = sorted(NAMES, key=lambda n: (
            game.p(n).VP,
            -game.p(n).action_order if game.r + 1 > 1 else tie.index(n)))
        remaining = [1, 2, 3, 4]
        picks = {}
        for n in priority:
            picks[n] = self.decide(n, "ORDER", f"{n} choose unclaimed action number", remaining,
                                   engine_actor=None)
            remaining.remove(picks[n])
        return picks

    def post_action(self, game, n):
        # Only action_after: preserves game action/atomic boundary.
        while not game.ended:
            commands = ["finish action"]
            p = game.p(n)
            price = max(8, 20-p.D-(2 if n == "N01" else 0))
            if p.G >= price:
                commands.append("purchase oil")
            if p.G or p.O:
                commands.append("discard resource")
            for a in APPROVALS:
                if game.occupied.get(a) == n and a not in game.closed:
                    commands.append("approve " + a)
            command = self.decide(n, "ACTION_AFTER", f"{n} ACTION_AFTER boundary",
                                  commands, parent=self.last_placement)
            if command == "finish action":
                game.finish_action(n)
                return
            if command == "purchase oil":
                count = self.quantity(n, f"oil count (G{price}/unit)", p.G//price)
                self.submit(game, "purchase", n, count)
            elif command == "discard resource":
                resources = [r for r in ("G", "O") if getattr(p, r)]
                resource = self.decide(n, "DISCARD_RESOURCE", "resource to discard", resources,
                                       parent=self.current_sequence)
                count = self.decide(n, "DISCARD_QUANTITY", f"discard {resource}",
                                    range(1, getattr(p, resource)+1), parent=self.current_sequence)
                self.submit(game, "discard", n, resource, count)
            else:
                self.submit(game, "approve", n, command[8:])

    def actions(self, game):
        while game.phase == "actions" and not game.ended:
            if getattr(game, "_s19_unfinished", None) == "PLACE_WITH_COMMITTED_CHILD":
                actor = game._s19_place["actor"]
                self.decide(actor, "PLACE_RESUME", "Action continuation pending",
                            ["resume interrupted parent action"], parent=self.last_placement)
                self.last_placement = self.current_sequence
                self.resume(game.resume_place)
                if not game.ended:
                    self.post_action(game, actor)
                continue
            n = game.current()
            if n is None:
                if any(game.avail(k) for k in NAMES):
                    raise Blocked("no current player with available workers")
                return
            self.public(game)
            p = game.p(n)
            legal = list(game.legal_actions(n)) if game.turn_phase == "ACTION_BEFORE" else []
            commands = [f"place {a} : {action_description(game,n,a)}" for a in legal]
            price = max(8, 20-p.D-(2 if n == "N01" else 0))
            if p.G >= price:
                commands += ["purchase oil before placement"]
            for a in APPROVALS:
                if game.occupied.get(a) == n and a not in game.closed:
                    commands += [f"approve {a} before placement"]
            choice = self.decide(n, "ACTION_BEFORE", f"{n} ACTION_BEFORE; choose engine-legal command", commands)
            if choice == "purchase oil before placement":
                count = self.quantity(n, "oil count", p.G // price)
                self.submit(game, "purchase", n, count)
            elif choice.startswith("approve "):
                self.submit(game, "approve", n, choice[8:].split(" before")[0])
            else:
                action = choice.split(" : ")[0][6:]
                self.last_placement = self.current_sequence
                try:
                    placed = self.submit(game, "place", n, action,
                                         boundary_hook=self.atomic_boundary)
                except Blocked:
                    if game._s19_unfinished != "PLACE_WITH_COMMITTED_CHILD":
                        raise
                    self.session.continuation_pending(self.last_placement)
                    continue
                if placed and not game.ended:
                    self.post_action(game, n)

    def resume_ag04(self, game):
        # The chair is the final voter and owns the parent resolution.
        self.decide(game.agenda_chair, "AGENDA_RESUME", "AG04 continuation pending",
                    ["resume interrupted AG04"], parent=self.last_vote)
        self.resume(game.resume_agenda)

    def agenda(self, game):
        # Reveal by original random engine draw. Actual AG04 FOR resolution
        # invokes live choices only for nations/tier that are now eligible.
        self.public(game)
        if getattr(game, "_s19_ag04", None) is not None:
            self.resume_ag04(game)
            return
        card = game.begin_agenda()
        self.say(f"AGENDA revealed={card}, chair={game.agenda_chair}, vote order={game.vote_order()}")
        self.say("AG-01 industry G discount; AG-02 O+1 each; AG-03 P+10 each;"
                 " AG-04 R+2 each/technology; AG-05 upkeep O -1; AG-06 next round G+10")
        while game.phase == "agenda":
            n = game.vote_order()[len(game.agenda_votes)]
            self.public(game)
            side = self.decide(n, "VOTE_SIDE", f"{n}: vote on {card}; I={game.influence[n]} G={game.p(n).G}",
                               ["FOR", "AGAINST"], agenda=card)
            vote_sequence = self.current_sequence
            base = self.decide(n, "VOTE_BASE", f"{n} influence votes to spend",
                               range(game.influence[n]+1), agenda=card, parent=vote_sequence)
            extra = self.decide(n, "VOTE_EXTRA", f"{n} additional votes (50G each)",
                                range(game.p(n).G//50+1), agenda=card, parent=vote_sequence)
            self.last_vote = self.current_sequence
            try:
                accepted = self.submit(game, "vote", n, side, base, extra)
            except Blocked:
                if game._s19_ag04 is None:
                    raise
                self.session.continuation_pending(self.last_vote)
                self.resume_ag04(game)
                return
            if not accepted:
                raise Blocked("agenda choice rejected; pending human re-entry required")
        self.say(f"AGENDA result={game.agenda_result} (AGAINST NO_EFFECT != TIE_VOID)")

    def industry(self, game):
        while game.phase == "industry" and game.industry_current() is not None:
            n = game.industry_current()
            p=game.p(n);level=game.industry_levels[n]
            self.public(game)
            if level >= 5:
                if not self.submit(game, "industry_pass", n, automatic=True):
                    raise Blocked("Automatic industry pass rejected")
                continue
            gold,oil,inf,vp=INDUSTRY[level]
            gold=max(0,gold-(20 if game.agenda_01 else 0))
            use_i=min(inf,game.influence[n])
            total=gold+50*(inf-use_i)
            price=max(8,20-p.D-(2 if n=="N01" else 0))
            self.say(f"{n} INDUSTRY {level}-> {level+1}: G {gold}, O {oil}, I {inf}; "
                     f"available I {game.influence[n]}, converted G {50*(inf-use_i)}, "
                     f"total G {total}, reward VP {vp}; deficits G {max(0,total-p.G)}, O {max(0,oil-p.O)}")
            commands=["pass"]
            if p.G>=total and p.O>=oil:
                commands.insert(0,"develop")
            if p.G>=price:
                commands.append("purchase oil")
            choice=self.decide(n, "INDUSTRY", f"{n} industry decision", commands)
            if choice=="pass":
                self.submit(game,"industry_pass",n)
            elif choice=="develop":
                self.submit(game,"industry_develop",n)
            else:
                count=self.quantity(n, f"industry oil buy G{price} each", p.G//price)
                self.submit(game,"industry_purchase",n,count)
