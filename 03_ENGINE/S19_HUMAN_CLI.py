#!/usr/bin/env python3
"""S19 local four-seat CLI. S17 is imported, never modified.

Human decisions are explicitly submitted to the engine; no AI is used in
interactive mode. Trial-only S16/S17 values remain trial-only.
"""
import argparse
import hashlib
import os
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from S17_S16_INTEGRATED_ENGINE import (
    S17Game, NAMES, GENERAL, TECH, THRESHOLDS, INDUSTRY,
    PROVISIONAL_POLITICAL_I, Illegal, Blocked,
)
from S13B_COMPLETE_RULE_ENGINE import BASICS
from S19_HUMAN_ENGINE_ADAPTER import S19HumanGame

APPROVALS = ("ECON-GROWTH", "TECH-INNOV", "POL-SPECIAL", "ECON-MARKET-TAKEOVER")
NU_EFFECTS = {"NU-01": "G +75", "NU-02": "Q +18",
              "NU-03": "P +25", "NU-04": "VP +12",
              "NU-05": "O +6", "NU-06": "S +12",
              "NU-07": "R +28", "NU-08": "VP +16"}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def action_description(game, actor, action):
    if action in GENERAL:
        g, target, amount, pdelta = GENERAL[action]
        if action in PROVISIONAL_POLITICAL_I:
            return "P10I provisional: influence +1, old VP removed"
        return f"prepay G{g}; {target} {amount:+}; P {pdelta:+}"
    if action in BASICS:
        target, amount = BASICS[action]
        return f"free repeatable {target} +{amount} (national modifiers in engine)"
    if action in NU_EFFECTS:
        return "national ultimate, once/game: " + NU_EFFECTS[action]
    if action.startswith("REINFORCE-"):
        return "reserve once per round; temporary workers +2" + ("; oil +1" if action.endswith("A") else "")
    if action == "ECON-MARKET-TAKEOVER":
        return "reserve market; later approval B>=60, G>=120, +20VP; trial only"
    return "reserve special; approval if engine conditions satisfied"


class Terminal:
    def __init__(self, scripted=None, output=print):
        self.scripted = scripted
        self.output = output
        self.inputs = []
        self.observations = []
        self.errors = 0
        self.timing = []
        self._started = time.monotonic()

    def say(self, message):
        self.output(str(message))

    def ask(self, caption, options=None, default=None):
        """An index, not a raw engine command; invalid input never touches engine."""
        options = list(options or [])
        while True:
            self.say(caption)
            if options:
                for i, item in enumerate(options, 1):
                    self.say(f"  {i}. {item}")
            start = time.monotonic()
            if self.scripted is None:
                raw = input("> ").strip()
            else:
                raw = self.scripted(caption, options)
                raw = str(raw)
            elapsed = time.monotonic() - start
            self.timing.append({"question": caption, "elapsed_s": elapsed, "source": "scripted" if self.scripted else "human"})
            self.inputs.append({"question": caption, "options": options, "input": raw})
            if options:
                if raw.isdecimal() and 1 <= int(raw) <= len(options):
                    return int(raw) - 1
            elif raw.isdecimal():
                return int(raw)
            elif default is not None and raw == "":
                return default
            self.errors += 1
            self.say("Invalid input; state unchanged. Enter a displayed number.")

    def choose(self, caption, options):
        if not options:
            raise Blocked("S19 no legal decision candidates: " + caption)
        return options[self.ask(caption, options)]

    def number(self, caption, maximum, minimum=0):
        if maximum < minimum:
            raise Blocked("S19 no legal numeric candidates: " + caption)
        return self.choose(caption, list(range(minimum, maximum + 1)))

    def public(self, game):
        s = game.snap()
        # The public observation hash must not depend on the unrevealed deck.
        public_state = {"round": game.r, "phase": game.phase,
                        "turn": game.current(), "turn_phase": game.turn_phase,
                        "order": list(game.order), "occupied": s["occupied"],
                        "closed": s["closed"], "tech_owners": s["tech_owners"],
                        "tx_owner": s["tx_owner"], "market_owner": s["market_owner"],
                        "U": s["U"], "players": s["players"],
                        "industry_levels": s["industry_levels"],
                        "influence": s["influence"],
                        "agenda_card": game.agenda_card if game.phase in ("agenda","industry") else None}
        self.observations.append(digest(public_state))
        self.say(f"ROUND {game.r}/6 PHASE {game.phase} STEP {game.step} TURN {game.current()} / {game.turn_phase}")
        self.say(f"market={game.market_owner} U={game.U} issued={game.U_created} paid={game.U_paid} destroyed={game.U_destroyed}")
        self.say(f"order={game.order} occupied={s['occupied']} closed={s['closed']} technology={s['tech_owners']} TX={s['tx_owner']}")
        for n in NAMES:
            p = s["players"][n]
            self.say(f"{n} VP={p['VP']} G={p['G']} O={p['O']} P={p['P']} rate={p['rate']} "
                     f"B={p['B']} M={p['M']} R={p['R']} Q={p['Q']} "
                     f"industry={game.industry_levels[n]} I={game.influence[n]} "
                     f"workers={p['workers']}+{p['temp']} objective={p['objective']} "
                     f"ultimates={p['used']} tech={p['claimed']}")
        self.say("S16 E25A/E26I: trial only; P10I: provisional; agenda 6 representative cards.")

    def live_tech_choice(self, game, n, tier, available, source):
        """Only actual eligibility invokes this callback, after prior card effects.

        The decision provider sees just the live unowned public cards for this
        tier. No precommitments, no implicit engine default.
        """
        labels = [f"{cid} ({target} {amount:+})" for cid, target, amount in available]
        self.say(f"Technology decision: {n}, source={source}, R={game.p(n).R}, "
                 f"tier={tier}, already owned={game.p(n).claimed}")
        chosen = self.choose(f"{n} technology tier {tier}: choose now ({source})", labels)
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
            decision = self.choose(f"{n} BETWEEN_COMPLETED_ATOMS after_P_atom", commands)
            if decision == "continue action":
                break
            if decision == "purchase oil":
                quantity = self.number(f"atomic oil count (G{price}/unit)", p.G//price, 1)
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
            picks[n] = self.choose(f"{n} choose unclaimed action number", remaining)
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
            command = self.choose(f"{n} ACTION_AFTER boundary", commands)
            if command == "finish action":
                game.finish_action(n)
                return
            if command == "purchase oil":
                count = self.number(f"oil count (G{price}/unit)", p.G//price, 1)
                self.submit(game, "purchase", n, count)
            elif command == "discard resource":
                resources = [r for r in ("G", "O") if getattr(p, r)]
                resource = self.choose("resource to discard", resources)
                count = self.number(f"discard {resource}", getattr(p, resource), 1)
                self.submit(game, "discard", n, resource, count)
            else:
                self.submit(game, "approve", n, command[8:])

    def submit(self, game, method, *args, **kwargs):
        before = game.snap()
        event_count = len(game.events)
        try:
            outcome = getattr(game, method)(*args, **kwargs)
        except (Illegal, Blocked) as exc:
            if getattr(game, "_s19_unfinished", None):
                raise Blocked("S19 transaction incomplete: continuation BLOCKED") from exc
            if getattr(game, "_s19_ag04", None) is not None:
                raise Blocked("AG04 input paused; resume existing agenda, do not re-vote") from exc
            if game.snap() != before:
                raise AssertionError("S19 invalid input mutated engine state") from exc
            self.errors += 1
            self.say(f"REJECTED: {exc}")
            return False
        rejected = outcome is False
        if rejected:
            # Legacy engine sometimes appends a rejection event; gameplay state must hold.
            if game.snap() != before:
                raise AssertionError("S19 rejected input changed state")
            self.errors += 1
            self.say("REJECTED by engine; no state change")
            return False
        for event in game.events[event_count:]:
            self.say(f"EVENT {event['step']} {event['action']} {event['player']} {event['atoms']}")
        return True

    def actions(self, game):
        while game.phase == "actions" and not game.ended:
            if getattr(game, "_s19_unfinished", None) == "PLACE_WITH_COMMITTED_CHILD":
                self.choose("Action continuation pending", ["resume interrupted parent action"])
                actor = game._s19_place["actor"]
                game.resume_place()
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
            choice = self.choose(f"{n} ACTION_BEFORE; choose engine-legal command", commands)
            if choice == "purchase oil before placement":
                count = self.number("oil count", p.G // price, 1)
                self.submit(game, "purchase", n, count)
            elif choice.startswith("approve "):
                self.submit(game, "approve", n, choice[8:].split(" before")[0])
            else:
                action = choice.split(" : ")[0][6:]
                if self.submit(game, "place", n, action,
                               boundary_hook=self.atomic_boundary) and not game.ended:
                    self.post_action(game,n)

    def agenda(self, game):
        # Reveal by original random engine draw. Actual AG04 FOR resolution
        # invokes live choices only for nations/tier that are now eligible.
        self.public(game)
        if getattr(game, "_s19_ag04", None) is not None:
            choice = self.choose("AG04 continuation pending", ["resume interrupted AG04"])
            if choice != "resume interrupted AG04":
                raise Blocked("AG04 resume not approved")
            game.resume_agenda()
            self.say(f"AGENDA result={game.agenda_result} (resumed)")
            return
        card = game.begin_agenda()
        self.say(f"AGENDA revealed={card}, chair={game.agenda_chair}, vote order={game.vote_order()}")
        self.say("AG-01 industry G discount; AG-02 O+1 each; AG-03 P+10 each;"
                 " AG-04 R+2 each/technology; AG-05 upkeep O -1; AG-06 next round G+10")
        while game.phase == "agenda":
            n = game.vote_order()[len(game.agenda_votes)]
            self.public(game)
            side = self.choose(f"{n}: vote on {card}; I={game.influence[n]} G={game.p(n).G}",
                               ["FOR", "AGAINST"])
            base = self.number(f"{n} influence votes to spend",game.influence[n],0)
            extra = self.number(f"{n} additional votes (50G each)",game.p(n).G//50,0)
            if not self.submit(game,"vote",n,side,base,extra):
                raise Blocked("agenda choice rejected; pending human re-entry required")
        self.say(f"AGENDA result={game.agenda_result} (AGAINST NO_EFFECT != TIE_VOID)")

    def industry(self, game):
        while game.phase == "industry" and game.industry_current() is not None:
            n = game.industry_current()
            p=game.p(n);level=game.industry_levels[n]
            self.public(game)
            if level >= 5:
                self.submit(game,"industry_pass",n)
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
            choice=self.choose(f"{n} industry decision",commands)
            if choice=="pass":
                self.submit(game,"industry_pass",n)
            elif choice=="develop":
                self.submit(game,"industry_develop",n)
            else:
                count=self.number(f"industry oil buy G{price} each",p.G//price,1)
                self.submit(game,"industry_purchase",n,count)

    def run(self, seed=19001, objectives=None, draft=None, log=None):
        if draft is None:
            shuffled=NAMES[:]
            random.Random(seed).shuffle(shuffled)
            draft=[]
            remaining=shuffled[:]
            while remaining:
                draft.append(self.choose("Draft next nation (unique)",remaining[:]))
                remaining.remove(draft[-1])
        if objectives is None:
            objectives={}
            common=["NO-01","NO-02","NO-03","NO-04"]
            for n in draft:
                hard="NO-%02d"%(int(n[-1])+4)
                opts=common+[hard]
                goal=self.choose(f"{n} public objective",opts)
                objectives[n]=goal
                if goal in common:common.remove(goal)
        game=S19HumanGame(seed=seed,game_id="S19-human-path-"+str(seed),
                          draft=draft, objectives=objectives,
                          decision_provider=self.live_tech_choice)
        if callable(getattr(self.scripted, "bind", None)):
            self.scripted.bind(game)
        while not game.ended:
            picks=self.order_choices(game)
            game.start_round(order_choices=picks)
            self.actions(game)
            if game.ended:break
            self.agenda(game)
            self.industry(game)
            if not game.ended:
                game.settle_round()
        self.public(game)
        self.say(f"GAME END={game.ended}; final breakdowns=" +
                 str({n:game.p(n).final_breakdown for n in NAMES}))
        if game.ended=="MILITARY":
            self.say("MILITARY end: no industry/agenda after termination, no final VP settlement")
        self.say(f"FINAL VP={[(n,game.p(n).VP) for n in NAMES]}")
        if log:
            target=Path(log)
            target.parent.mkdir(parents=True,exist_ok=True)
            payload={"base":"S17 trial", "seed":seed,"game_id":game.id,
                     "inputs":self.inputs,"observations":self.observations,
                     "events":game.events,"outcome":game.ended,
                     "event_sha256":digest(game.events),
                     "final_sha256":digest(game.snap()),
                     "input_sha256":digest(self.inputs),
                     "elapsed_wall_s":time.monotonic()-self._started,
                     "timing":self.timing,"input_errors":self.errors,
                     "input_mode":"interactive" if self.scripted is None else "scripted",
                     "actual_human_participants":"NOT VERIFIED"}
            # No rolling raw logfile during gameplay. Restrict filesystem access
            # to the operating-system account after the game completes.
            flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
            descriptor = os.open(target, flags, 0o600)
            with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                stream.write(canonical(payload)+"\n")
            os.chmod(target, 0o600)
        return game


def main():
    parser=argparse.ArgumentParser(description="S19 local 4-player pass-and-play CLI")
    parser.add_argument("--seed",type=int,default=19001)
    parser.add_argument("--log",default="s19-human-input-log.json")
    args=parser.parse_args()
    try:
        Terminal().run(seed=args.seed,log=args.log)
    except (Illegal,Blocked,EOFError,KeyboardInterrupt) as err:
        print(f"SESSION STOPPED / NOT COMPLETED: {err}",file=sys.stderr)
        raise SystemExit(2)


if __name__=="__main__":
    main()
