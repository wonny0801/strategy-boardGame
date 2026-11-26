"""S18 choice scoring through a detached S20 observation.

The S18 action preferences are adapted from S18_COMPETITIVE_AGENTS.select.
S14's scoring, objective, order and live tier preferences remain pure.
"""
from dataclasses import dataclass
from S19_HUMAN_CLI import BASICS, GENERAL, INDUSTRY
from agents.S14_AGENTS import Agent
from S20_AI_CONTROLLERS import ChoiceProposal


@dataclass(frozen=True)
class Observation:
    context: object
    options: tuple
    round: int
    own: tuple
    rivals: tuple
    occupied: tuple
    tech_owners: tuple
    tx_owner: str | None
    market_owner: str | None
    industry_level: int
    influence: int
    upkeep: int
    price: int
    industry_cost: int
    industry_oil: int
    industry_discount: bool
    ready_approvals: tuple
    military_ready: bool
    military_finishes: tuple


class BrowserPolicy(Agent):
    def __init__(self, controller):
        super().__init__(controller.policy_id, controller.policy_seed)
        self.version = controller.policy_version

    def select_placement(self, obs):
        legal = obs["legal_actions"]
        p = obs["players"][obs["actor"]]
        round_number = obs["round"]
        level = obs["industry_level"]
        cash_actions = ("ECON-H-CASH", "ECON-U-CASH", "ECON-F")

        def score(action):
            value = super(BrowserPolicy, self).score(obs, action)
            if self.policy == "economy":
                if level < len(INDUSTRY):
                    gold, oil, influence, _ = INDUSTRY[level]
                    reserve = max(0, gold-(20 if obs["agenda_01"] else 0))
                    if action == "ECON-H-PROD" and round_number <= 3:
                        value += (5-round_number)*24
                    if action in cash_actions and p["G"] < reserve+45:
                        value += 45
                    if action == "REINFORCE-A" and round_number <= 5:
                        value += 48
                    if action == "MIL-U-O" and p["O"] < oil:
                        value += 20
                    if action == "POL-U" and p["P"] < 31:
                        value += 115
                    if (action in ("POL-M-FIX", "POL-M-SCALE") and
                            obs["influence"] < influence and p["G"] < reserve+50):
                        value += 25
                if action == "ECON-MARKET-TAKEOVER":
                    value += 35 if level >= 4 and p["G"] >= 300 else -150
            elif self.policy == "politics":
                if action == "POL-U" and p["P"] <= 70:
                    value += 95
                if action == "POL-F" and p["P"] <= 50:
                    value += 32
                if action in ("POL-M-FIX", "POL-M-SCALE") and p["P"] >= 30:
                    value += 18
                if action in cash_actions[:2] and p["G"] < 100:
                    value += 35
                if action.startswith("REINFORCE-") and round_number <= 4:
                    value += 20
                if action == "POL-SPECIAL":
                    value -= 180
                if action.startswith("TECH-") and obs["tx_owner"] is None and p["R"] >= 220:
                    value += 12
            elif self.policy == "military":
                value += self.strategic_bonus(obs, action)
                # MIL-VICTORY is already filtered for current feasibility.
                if action == "MIL-VICTORY":
                    value += 450
                if action == "ECON-MARKET-TAKEOVER":
                    value -= 900
                if action == "POL-U" and p["P"] <= 31:
                    value += 100
            elif self.policy == "research":
                if action.startswith("TECH-") and obs["tx_owner"] is None:
                    value += max(0, 350-p["R"])*0.04
                if action in ("TECH-H", "TECH-M") and p["R"] < 320:
                    value += 75
                if action == "POL-U" and p["P"] <= 30:
                    value += 100
                if action in cash_actions[:2] and p["G"] < 110:
                    value += 70
                if action.startswith("REINFORCE-") and round_number <= 4:
                    value += 30
            if action in cash_actions and p["rate"] == 0:
                value -= 150
            if action == "POL-U" and p["P"] < 20:
                value += 150
            return value

        return max(legal, key=score)

    def propose(self, observation):
        o = observation
        c = o.context
        options = o.options
        p = dict(o.own)
        rivals = {n: dict(fields) for n, fields in o.rivals}
        obs = dict(actor=c.owner, round=o.round, players={**rivals, c.owner: p},
                   occupied=dict(o.occupied), tech_owners=o.tech_owners, tx_owner=o.tx_owner,
                   market_owner=o.market_owner, industry_level=o.industry_level,
                   influence=o.influence, agenda_01=o.industry_discount, upkeep=o.upkeep)
        kind = c.kind
        explanation = kind
        if kind == "OBJECTIVE":
            choice = self.objective(c.owner, options)
        elif kind == "ORDER":
            choice = self.action_number(options, obs)
        elif kind == "TECH_LIVE":
            # Filter card preferences against the current tier's actual menu.
            preferred = self.tech_choices(obs).get(c.tech_tier)
            choice = next((label for label in options if label.split()[0] == preferred), options[0])
        elif kind in ("ACTION_BEFORE", "ACTION_AFTER", "ATOMIC"):
            choice = self.action_boundary(o, obs, p)
            if choice in o.military_finishes:
                explanation = "MILITARY_FINISH"
            elif choice.startswith("approve "):
                explanation = "APPROVE_READY_RESERVATION"
            elif choice.startswith("purchase oil"):
                explanation = "COVER_UPKEEP"
        elif kind == "INDUSTRY":
            choice = "pass"
            develop = self.policy in ("economy", "politics") or o.industry_level < 2
            if develop and (self.policy == "economy" or o.industry_cost <= 120):
                if "develop" in options:
                    choice = "develop"
                elif ("purchase oil" in options and o.industry_oil > p["O"]
                      and p["G"] >= o.industry_cost + (o.industry_oil-p["O"])*o.price):
                    choice = "purchase oil"
        elif kind == "OIL_QUANTITY":
            choice = c.planned_value
        elif kind == "VOTE_SIDE":
            choice = self.vote_side(o, p, rivals)
        elif kind in ("VOTE_BASE", "VOTE_EXTRA"):
            choice = c.planned_value
        elif kind == "DISCARD_RESOURCE":
            choice = "G" if "G" in options else "O"
        elif kind == "DISCARD_QUANTITY":
            choice = min(options)
        elif kind in ("PLACE_RESUME", "AGENDA_RESUME") and len(options) == 1:
            choice = options[0]
        else:
            raise ValueError(f"Unsupported policy decision: {kind}")
        return ChoiceProposal(options.index(choice), self.policy, self.version, explanation)

    @staticmethod
    def oil_quantity(o, p, industry=False):
        need = max(0, (o.industry_oil if industry else o.upkeep)-p["O"])
        return min(need, p["G"]//o.price)

    def action_boundary(self, o, obs, p):
        if o.military_finishes:
            return o.military_finishes[0]
        for option in o.options:
            if option.startswith("approve ") and option.split()[1] in o.ready_approvals:
                return option
        buy = next((label for label in o.options if label.startswith("purchase oil")), None)
        if buy and self.oil_quantity(o, p):
            return buy
        if o.context.kind == "ATOMIC":
            return "continue action"
        if o.context.kind == "ACTION_AFTER":
            return "finish action"
        places = {label.split()[1]: label for label in o.options if label.startswith("place ")}
        choices = [a for a in places
                   if a != "MIL-VICTORY" or o.military_ready]
        if not choices:
            raise ValueError("No supported placement")
        if p["O"] < o.upkeep and "MIL-U-O" in choices:
            return places["MIL-U-O"]
        obs["legal_actions"] = choices
        return places[self.select_placement(obs)]

    def vote_spend(self, o):
        p = dict(o.own)
        base = min(o.influence, 2 if self.policy == "politics" else 1)
        extra = int(self.policy == "politics" and o.round < 6
                    and p["G"] >= max(150, o.industry_cost+50))
        return base, extra

    def vote_side(self, o, p, rivals):
        card = o.context.agenda
        want = {
            "AG-01": o.industry_level < 5 and p["G"] >= 25,
            "AG-02": self.policy in ("economy", "military") or p["O"] < o.upkeep+2,
            "AG-03": self.policy == "politics" or p["P"] <= 70,
            "AG-04": self.policy == "research" or (o.tx_owner is None and
                       p["R"] >= max(q["R"] for q in rivals.values())-35),
            "AG-05": self.policy == "military" or p["B"] >= 60,
            "AG-06": o.round < 6 and (p["rate"] > 0 or p["P"] > 30),
        }[card]
        return "FOR" if want else "AGAINST"


OWN_FIELDS = ("G", "O", "P", "B", "M", "R", "Q", "D", "S", "rate")
RIVAL_FIELDS = ("M", "R")


def observe(game, context, options):
    """Project scalar fields only. Vote data, event history and seeds stay in the engine."""
    if game is None:
        return Observation(context, tuple(options), 0, (), (), (), (), None, None,
                           0, 0, 0, 0, 0, 0, False, (), False, ())
    n = context.owner
    p = game.p(n)
    level = game.industry_levels[n]
    influence = game.influence[n]
    gold, oil, needed, _ = INDUSTRY[level] if level < len(INDUSTRY) else (0, 0, 0, 0)
    cost = max(0, gold-(20 if game.agenda_01 else 0)) + 50*max(0, needed-influence)
    price = max(8, 20-p.D-(2 if n == "N01" else 0))
    upkeep = game.oil_cost(p.B)
    ready = {
        "ECON-GROWTH": p.Q >= 100 and p.G >= 100 and p.O >= 3,
        "TECH-INNOV": game.r >= 4 and p.R >= 155 and p.G >= 80,
        "POL-SPECIAL": game.r >= 4 and p.P >= 80 and p.G >= 90,
        "ECON-MARKET-TAKEOVER": not game.historical and game.market_owner is None
                               and p.B >= 60 and p.G >= 120,
    }
    target = max(125, 1 + sum(game.p(r).M for r in game.players if r != n))
    finishes = []
    if context.kind == "ACTION_BEFORE" and game.r >= 4 and game.occupied.get("MIL-VICTORY") == n:
        # Heuristic projection for simple military gains. The engine owns the win.
        for option in options:
            if not option.startswith("place "):
                continue
            action = option.split()[1]
            if action in GENERAL:
                _, stat, amount, _ = GENERAL[action]
            else:
                stat, amount = BASICS.get(action, ("S", 12) if action == "NU-06" else ("", 0))
            if stat in ("B", "S") and p.M + amount >= target:
                base = p.B + amount if stat == "B" else p.B
                if p.O >= game.oil_cost(base):
                    finishes.append(option)
    return Observation(
        context, tuple(options), game.r, tuple((k, getattr(p, k)) for k in OWN_FIELDS),
        tuple((r, tuple((k, getattr(game.p(r), k)) for k in RIVAL_FIELDS))
              for r in game.players if r != n),
        tuple(game.occupied.items()), tuple(game.tech_owners), game.tx_owner, game.market_owner,
        level, influence, max(0, upkeep-int(game.agenda_05)), price, cost, oil,
        bool(game.agenda_01), tuple(a for a, ok in ready.items() if ok),
        game.r >= 4 and p.M >= target and p.O >= upkeep, tuple(finishes),
    )
