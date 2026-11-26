"""Fixed local controller assignments and independent random streams."""
from dataclasses import dataclass
from hashlib import sha256
from random import Random

NATIONS = ("N01", "N02", "N03", "N04")
SPECIALTIES = ("economy", "politics", "military", "research")
VERSION = "s20-s18-bridge-v1"


def stream_seed(seed, domain):
    return int.from_bytes(sha256(f"s20-ai-v1:{domain}:{seed}".encode()).digest(), "big")


@dataclass(frozen=True)
class Controller:
    seat_id: str
    nation_id: str
    controller_type: str
    participant_id: str
    policy_id: str | None = None
    policy_version: str | None = None
    policy_seed: int | None = None


def mixed_setup(seed, humans, participants):
    if (not isinstance(humans, (tuple, list)) or len(humans) not in (1, 2)
            or any(n not in NATIONS for n in humans) or len(set(humans)) != len(humans)):
        raise ValueError("Select one or two distinct human nations")
    controllers = {}
    for n, specialty in zip(NATIONS, SPECIALTIES):
        if n in humans:
            controllers[n] = Controller(n, n, "HUMAN", participants[n]["id"])
        else:
            controllers[n] = Controller(n, n, "AI", f"policy-{n}", specialty, VERSION,
                                        stream_seed(seed, f"policy:{n}"))
    draft_seed = stream_seed(seed, "draft")
    draft = list(NATIONS)
    Random(draft_seed).shuffle(draft)
    return controllers, draft, draft_seed


@dataclass(frozen=True)
class DecisionContext:
    owner: str
    kind: str
    engine_actor: str | None
    parent_sequence: int | None = None
    planned_value: int | None = None
    agenda: str | None = None
    tech_tier: int | None = None


@dataclass(frozen=True)
class ChoiceProposal:
    index: int
    policy_id: str
    policy_version: str
    explanation_code: str
