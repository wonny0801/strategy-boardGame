"""Local pass-and-play web bridge. No rules implemented in HTTP handlers."""
import argparse
import copy
from dataclasses import asdict, replace
import os
import signal
import json
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from S20_PLAYTEST_RECORDS import Record, ACTIVE_TRIAL_PROFILE
from S20_RESULT_RESOLVER import resolve_normal, unresolved
from S19_HUMAN_CLI import Terminal, S19HumanGame, NAMES, GENERAL, BASICS, APPROVALS, NU_EFFECTS, TECH, THRESHOLDS, INDUSTRY, action_description

from S20_AI_CONTROLLERS import ChoiceProposal, Controller, mixed_setup
from S20_AI_POLICY_BRIDGE import BrowserPolicy, observe
from S20_AI_PROMPT_ROUTER import MixedDecisionRouter

AI_TIMEOUT_SECONDS = 3

ASSETS = Path(__file__).with_name("s20_ui")
PLAYER_FIELDS = ("initial_vp","G","O","VP","P","B","M","R","Q","S","C","D","I","workers","temp","objective","used","claimed","rate","final_breakdown")
ACTIONS = sorted(set(GENERAL) | set(BASICS) | set(APPROVALS) | set(NU_EFFECTS) | {"MIL-VICTORY","REINFORCE-A","REINFORCE-B"})


# UI-3 settlement projection: completed engine ROUND_END event is authority.
# Restrict raw event data to named public resource deltas and known public atoms.
def round_settlements(game):
    results = []
    for event in game.events:
        if event.get("action") != "ROUND_END" or event.get("legality") is False:
            continue
        before = event.get("pre_state", {})
        after = event.get("post_state", {})
        old = before.get("players", {})
        new = after.get("players", {})
        nations = {}
        for n in NAMES:
            p0, p1 = old.get(n, {}), new.get(n, {})
            if not p0 or not p1:
                continue
            nations[n] = {
                "gold_change": p1.get("G",0)-p0.get("G",0),
                "oil_change": p1.get("O",0)-p0.get("O",0),
                "base_military_change": p1.get("B",0)-p0.get("B",0),
                "approval_change": p1.get("P",0)-p0.get("P",0),
                "vp_change": p1.get("VP",0)-p0.get("VP",0),
                "next_gold_rate": p1.get("rate"),
                "temp_workers_expired": max(0,p0.get("temp",0)-p1.get("temp",0)),
                "influence_change": after.get("influence",{}).get(n,0)-before.get("influence",{}).get(n,0),
            }
        atoms=[]
        for a in event.get("atoms") or []:
            if not isinstance(a,(list,tuple)) or len(a)<2:
                continue
            if len(a)>=2 and a[0] in NAMES and a[1] in ("UPKEEP","RIOT","CAUTION"):
                atoms.append(list(a))
            elif a[0] in ("U_PAID_MARKET_OWNER","U_PAID","U_DESTROY_TIE","U_CARRIED","I_EXPIRE"):
                atoms.append(list(a))
        industries = [
            {"nation": e.get("player"), "action": e.get("action"),
             "effects": [list(a) for a in (e.get("atoms") or []) if isinstance(a,(list,tuple))
                         and a and a[0] in ("LEVEL","G","O","I","I_REPLACED_G","VP")]}
            for e in game.events if e.get("round")==event.get("round")
            and e.get("action") in ("INDUSTRY_DEVELOP","INDUSTRY_PASS")
            and e.get("legality") is not False
        ]
        u_creation = [
            {"step": e.get("step"), "nation": e.get("player"),
             "amount": a[1]}
            for e in game.events if e.get("round")==event.get("round")
            and e.get("action") in ("PURCHASE_OIL","INDUSTRY_OIL_PURCHASE")
            and e.get("legality") is not False
            for a in (e.get("atoms") or [])
            if isinstance(a,(list,tuple)) and len(a)==2 and a[0]=="U"
            and isinstance(a[1],int) and a[1]>0
        ]
        temp_expirations = [
            {"step": e.get("step"),"nation":e.get("player"),"amount":a[1]}
            for e in game.events if e.get("round")==event.get("round")
            and e.get("action")=="S17_TEMP_WORKER_EXPIRE"
            and e.get("legality") is not False and e.get("player") in NAMES
            for a in (e.get("atoms") or [])
            if isinstance(a,(list,tuple)) and len(a)==2
            and a[0]=="TEMP_WORKER_EXPIRE" and isinstance(a[1],int)
        ]
        agenda = next((e.get("post_state",{}).get("agenda_result")
                      for e in game.events if e.get("round")==event.get("round")
                      and e.get("action")=="AGENDA_RESOLVE"),None)
        results.append({"round":event.get("round"),"step":event.get("step"),
                        "nations":nations,"atoms":atoms,"industry":industries,"U_created_events":u_creation,
                        "temp_expire_events":temp_expirations,
                        "agenda_result":agenda,
                        "U_before":before.get("U"),"U_after":after.get("U")})
    return results

def public_state(game):
    s = game.snap()
    return dict(round=game.r, phase=game.phase, turn=game.current(),
        oil_prices={n:max(8,20-game.p(n).D-(2 if n=="N01" else 0)) for n in s["players"]},
        upkeep={n:max(0,game.oil_cost(game.p(n).B)-(1 if game.agenda_05 else 0)) for n in s["players"]},
        agenda_chair=game.agenda_chair if game.phase in ("agenda","industry") else None,
        turn_phase=game.turn_phase, order=list(game.order), ended=game.ended,
        occupied=s["occupied"], closed=s["closed"], tech_owners=s["tech_owners"],
        tx_owner=s["tx_owner"], market_owner=s["market_owner"], U=s["U"],
        industry_levels=s["industry_levels"], influence=s["influence"],
        agenda_card=game.agenda_card if game.phase in ("agenda","industry") else None,
        agenda_result=game.agenda_result if game.phase=="industry" else None,
        agenda_details=({"id":game.agenda_card,"effect":AGENDA_EFFECTS[game.agenda_card],
                         "trial_status":"E25A TRIAL ONLY"} if game.phase in ("agenda","industry") and game.agenda_card in AGENDA_EFFECTS else None),
        players={n:{k:p[k] for k in PLAYER_FIELDS if k in p} for n,p in s["players"].items()},
        public_catalog=public_catalog(game, s),
        terminal_outcome=terminal_outcome(game),
        industry_previews=industry_previews(game, s) if game.phase=="industry" else {},
        round_settlements=round_settlements(game),
        events=[dict(step=e["step"],round=e["round"],action=e["action"],player=e["player"])
                for e in game.events[-40:]])


# Public catalog: descriptive metadata only, never an additional legality engine.
NATION_ABILITIES = {
    "N01": "원유 구매 시 기본 단가에서 2G 할인",
    "N02": "정치 행동의 지지율 획득에 +4 보정",
    "N03": "원유 8 이상 보유 시 유효 군사력 +6",
    "N04": "연구 행동의 연구력 획득에 +3 보정",
}
FIXED_GOALS = {
    "N01": ("산업 생산력 Q 100 이상", "Q", 100),
    "N02": ("지지율 P 70 이상", "P", 70),
    "N03": ("유효 군사력 M 100 이상", "M", 100),
    "N04": ("연구력 R 235 이상", "R", 235),
}
OPTIONAL_GOALS = {
    "NO-01": ("생산력 Q 75 이상", "Q", 75),
    "NO-02": ("지지율 P 45 이상", "P", 45),
    "NO-03": ("유효 군사력 M 55 이상", "M", 55),
    "NO-04": ("연구력 R 90 이상", "R", 90),
    "NO-05": ("N01 생산력 Q 115 이상", "Q", 115),
    "NO-06": ("N02 지지율 P 80 이상", "P", 80),
    "NO-07": ("N03 유효 군사력 M 115 이상", "M", 115),
    "NO-08": ("N04 연구력 R 320 이상", "R", 320),
}
# Read-only setup labels from the existing fixed/optional goals and numeric trial.
# Engine draft/objective choices remain authoritative; this catalog grants no options.
def setup_catalog():
    return {
        "nations": {n: {"ability": NATION_ABILITIES[n],
                        "fixed_goal": FIXED_GOALS[n][0],
                        "fixed_goal_vp": 20} for n in NAMES},
        "objectives": {gid: {"description": fields[0],
                             "final_vp": 10 if int(gid[-2:]) <= 4 else 25,
                             "initial_base_vp": 10 if int(gid[-2:]) <= 4 else 0,
                             "draft_bonus_description": "draft position adds 2 VP per zero-based slot"}
                       for gid, fields in OPTIONAL_GOALS.items()},
        "match": {"players":4,"rounds":6,
                  "profile": ACTIVE_TRIAL_PROFILE+" · E25A/E26I TRIAL ONLY · P10I PROVISIONAL"},
    }

ULTIMATES = {"N01": ("NU-01", "NU-02"), "N02": ("NU-03", "NU-04"),
             "N03": ("NU-05", "NU-06"), "N04": ("NU-07", "NU-08")}
ULTIMATE_CONDITIONS = {"NU-04": "지지율 P 65 이상", "NU-08": "연구력 R 155 이상"}

def terminal_outcome(game):
    """Read only authoritative event provenance; never resolve a winner in UI."""
    if game.ended == "MILITARY":
        event=next((e for e in reversed(game.events)
                    if e.get("action")=="MILITARY_AUTO_END"
                    and e.get("legality") is not False),None)
        winner=event.get("player") if event else None
        return {"type":"MILITARY","winner":winner if winner in NAMES else None,
                "source_event_step":event.get("step") if event else None,
                "round":game.r,
                "winner_authority":"engine MILITARY_AUTO_END event" if event else "UNKNOWN"}
    if game.ended=="NORMAL":
        event=next((e for e in reversed(game.events)
                    if e.get("action")=="FINAL_6R"
                    and e.get("legality") is not False),None)
        snapshot = game.snap() if callable(getattr(game, "snap", None)) else None
        if snapshot is None:
            return unresolved("authoritative terminal snapshot unavailable",
                              event.get("step") if event else None)
        return resolve_normal(snapshot,game.events,game.ended)
    return None

def industry_previews(game, snap):
    """Read-only projection of the approved trial cost table; legality stays in game."""
    result = {}
    for n in NAMES:
        level = game.industry_levels[n]
        if level >= len(INDUSTRY):
            result[n] = {"completed": True, "level": level}
            continue
        base_g, oil, needed_i, vp = INDUSTRY[level]
        discount = min(base_g, 20) if game.agenda_01 else 0
        available_i = game.influence[n]
        use_i = min(needed_i, available_i)
        replacement_g = 50 * (needed_i - use_i)
        player = snap["players"][n]
        result[n] = {
            "completed": False, "level": level, "next_level": level+1,
            "base_gold": base_g, "agenda_discount": discount,
            "oil_cost": oil, "influence_cost": needed_i,
            "influence_available": available_i, "influence_spent": use_i,
            "influence_gold_replacement": replacement_g,
            "total_gold_cost": base_g-discount+replacement_g,
            "gold_shortage": max(0,base_g-discount+replacement_g-player["G"]),
            "oil_shortage": max(0,oil-player["O"]),
            "reward_vp": vp, "gold_owned": player["G"], "oil_owned": player["O"],
            "engine_authority": True,
        }
    return result

def public_catalog(game, snap):
    nations = {}
    for n, p in snap["players"].items():
        fixed_text, fixed_metric, fixed_target = FIXED_GOALS[n]
        optional = OPTIONAL_GOALS.get(p["objective"])
        # The event array contains nested child actions and summary/parent events.
        # Compare each chronological POST balance to the last booked POST balance,
        # not to its potentially stale PRE state, or child VP is counted twice.
        public_vp_events = []
        last_vp = p["initial_vp"]
        for event in game.events:
            if event.get("legality") is False:
                continue
            post_vp = event.get("post_state", {}).get("players", {}).get(n, {}).get("VP")
            if isinstance(post_vp, int) and post_vp != last_vp:
                public_vp_events.append({"step": event["step"], "action": event["action"],
                                         "delta": post_vp - last_vp})
                last_vp = post_vp
        # No silent balancing entry. Expose reconciliation explicitly.
        vp_reconciled = last_vp == p["VP"]
        tx_owned = snap["tx_owner"] == n
        nations[n] = {
            "public_vp_events": public_vp_events,
            "initial_vp": p["initial_vp"],
            "vp_event_sum": sum(e["delta"] for e in public_vp_events),
            "vp_reconciled": vp_reconciled,
            "tx01_owned": tx_owned,
            "ability": NATION_ABILITIES[n],
            "fixed_goal": {"description": fixed_text, "current": p[fixed_metric],
                           "target": fixed_target, "achieved_now": p[fixed_metric] >= fixed_target},
            "optional_goal": None if optional is None else {
                "id": p["objective"], "description": optional[0],
                "current": p[optional[1]], "target": optional[2],
                "achieved_now": p[optional[1]] >= optional[2]},
            "ultimates": [{"id": a, "effect": NU_EFFECTS[a],
                           "condition": ULTIMATE_CONDITIONS.get(a, "소유 국가의 사용하지 않은 궁극기"),
                           "used": a in p["used"]} for a in ULTIMATES[n]],
            "technology": [{"id": a, "effect": {"target": target, "amount": value},
                            "tier": tier} for tier, cards in TECH.items()
                           for a, target, value in cards if a in p["claimed"]],
            "military_modifiers": [{"name": "S 군사 보정", "value": p["S"]},
                                   {"name": "C 조건부 군사 보정", "value": p["C"]}],
            "approval_status": ("폭동: 다음 생산 골드 100% 감소" if p["rate"] == 0 else
                                "주의: 다음 생산 골드 50% 감소" if p["rate"] == 50 else
                                "정상: 생산 골드 감액 없음"),
            "vp_breakdown": p.get("final_breakdown") or {},
        }
    military_rank = sorted(snap["players"], key=lambda n: (
        -snap["players"][n]["M"], -snap["players"][n]["B"], snap["players"][n]["VP"], n))
    return dict(nations=nations, military_rank=military_rank,
                tx01={"id":"TX-01", "owner":snap["tx_owner"],
                      "research_threshold":320,
                      "vp_effect":"6라운드 정상 종료 최종 정산 시 연구력 R × 20%의 내림 정수 VP (floor(0.20 × R))",
                      "scoring_phase":"6R NORMAL finalization only",
                      "separate_from_regular_technology_tiers":True},
                technology_tiers=[{"tier": tier, "threshold": THRESHOLDS[tier-1],
                                   "cards": [{"id": cid, "target": target, "amount": value,
                                              "owner": snap["tech_owners"].get(cid)}
                                             for cid,target,value in cards]}
                                  for tier,cards in TECH.items()],
                industry_costs=[{"level": i+1, "G": cost[0], "O": cost[1],
                                 "I": cost[2], "VP": cost[3]}
                                for i,cost in enumerate(INDUSTRY)],
                market_acquisition={"description": "예약 후 기본 군사력 B 60 이상, 골드 G 120 이상에서 승인. 120G 지급, 20VP 획득",
                                    "available": game.market_owner is None,
                                    "owner": snap["market_owner"],
                                    "fee_rule": "원유 구매 수수료 U는 라운드 정산에서 인수국이 있으면 그 국가에 지급; 미인수 시 유효 군사력 단독 1위에 지급. 공동 1위는 이월, 6R 잔여 U 소멸"},
                military_victory={"description": "4R 이후 MIL-VICTORY를 점유한 국가의 자기 행동 원자 완료 시 검사. 유효 군사력 M 125 이상, 다른 세 국가의 M 합계 초과, 필요한 원유 보유",
                                  "engine_authority": True,
                                  "public_checkpoints": {
                                      n: {"round_open": game.r >= 4,
                                          "reserved": snap["occupied"].get("MIL-VICTORY") == n,
                                          "effective_at_least_125": p["M"] >= 125,
                                          "exceeds_other_three_sum": p["M"] > sum(
                                              q["M"] for m,q in snap["players"].items() if m != n),
                                          "oil_upkeep_covered": p["O"] >= game.oil_cost(p["B"]),
                                          "self_action_timing": "자기 행동 완료 시 엔진이 검사"}
                                      for n,p in snap["players"].items()}})


AGENDA_EFFECTS = {
    "AG-01": "FOR 통과 시 이번 라운드 산업 발전의 기본 골드 비용 20G 감소",
    "AG-02": "FOR 통과 시 모든 국가 원유 O +1",
    "AG-03": "FOR 통과 시 모든 국가 지지율 P +10 (100 상한)",
    "AG-04": "FOR 통과 시 모든 국가 연구력 R +2 및 엔진 기준 도달 기술의 실시간 선택",
    "AG-05": "FOR 통과 시 이번 라운드 군사 유지 원유 비용 1 감소 (최소 0)",
    "AG-06": "FOR 통과 시 다음 라운드 기본 골드 수입 +10; 6R 통과 시 R7 부재로 보상 없음",
}

TARGET_KO = {"G": "골드", "O": "원유", "VP": "승점", "P": "지지율",
             "PVP": "지지율 비례 승점", "B": "기본 군사력", "S": "군사 보정",
             "Q": "생산력", "D": "무역 할인", "R": "연구력"}
def korean_action_description(game, actor, action):
    """Display-only labels derived from the same source tables as the engine."""
    if action in GENERAL:
        cost, target, amount, pdelta = GENERAL[action]
        if action in ("POL-M-FIX", "POL-M-SCALE"):
            return "정치 P10I 임시 프로필: 영향력 +1, 기존 직접 승점 대신 적용"
        return " / ".join((("골드 %s 소비" % cost) if cost else "골드 비용 없음",
                           TARGET_KO.get(target,target) + (" +" + str(amount) if amount else " (현재 지지율 비례)"),
                           ("지지율 %s" % pdelta) if pdelta else "지지율 추가 비용 없음"))
    if action in BASICS:
        target, value = BASICS[action]
        return "무제한 기본칸 · %s +%s (국가 보정은 엔진 적용)" % (TARGET_KO.get(target,target),value)
    if action in NU_EFFECTS:
        return "국가 전용 · 게임당 1회 · " + NU_EFFECTS[action]
    if action.startswith("REINFORCE-"):
        return "일꾼 2기 추가(이번 라운드 한정)" + (" · 원유 +1" if action.endswith("A") else "")
    special = {
        "ECON-GROWTH":"예약 후 생산력 Q 100·골드 100·원유 3 조건으로 승인 시 24VP",
        "ECON-MARKET-TAKEOVER":"예약 후 기본 군사력 B 60·골드 120 조건으로 승인 시 20VP 및 거래소 소유",
        "POL-SPECIAL":"4라운드부터 예약 · 지지율 80·골드 90 조건으로 승인 시 24VP",
        "TECH-INNOV":"4라운드부터 예약 · 연구력 155·골드 80 조건으로 승인 시 20VP",
        "MIL-VICTORY":"4라운드부터 예약 · 자기 행동 완료 시 엔진이 군사 승리 조건 검사",
    }
    return special.get(action, action_description(game,actor,action))

class OperatorAbort(Exception):
    """Cooperative stop at an engine-owned safe boundary."""

def prompt_actor(game, caption):
    first = caption.split()[0].rstrip(":") if caption.split() else ""
    if first in NAMES:
        return first, "EXPLICIT_NATION_PROMPT", "NATION"
    if caption.startswith("Draft next nation"):
        return None, "COMMON_DRAFT_SELECTION", "SETUP_COMMON"
    if game is None:
        return None, "NO_ENGINE_YET", "SETUP_COMMON"
    if game.phase == "industry":
        nation = game.industry_current()
        if nation in NAMES:
            return nation, "ENGINE_INDUSTRY_CURRENT", "NATION"
    if game.phase == "actions":
        nation = game.current()
        if nation in NAMES:
            return nation, "ENGINE_ACTION_CURRENT", "NATION"
    return None, "UNRESOLVED_COMMON_PROMPT", "COMMON_UNKNOWN"

class BrowserTerminal(Terminal):
    def __init__(self, session):
        super().__init__(output=lambda _: None)
        self.session = session
        self.game = None
        self.feedback = ""
        self.last_rejection = None  # operator/test only; never serialized

    def submit(self, game, method, *args, automatic=False, **kwargs):
        self.feedback = ""
        event_count = len(game.events)
        submitted_sequence = (self.session.record.inputs[-1]["sequence"]
                              if not automatic and self.session.record.inputs else None)
        before = game.snap() if method == "approve" else None
        result = super().submit(game, method, *args, **kwargs)
        # Legacy Game.approve can return a truthy record with legality=False.
        # Terminal.submit only treats literal False as rejection. Normalize
        # the direct approval record here, not nested child events of place.
        direct_rejection = method == "approve" and any(
            e.get("legality") is False and e.get("player") == args[0]
            and e.get("action") == "APPROVE_" + args[1]
            for e in game.events[event_count:])
        if direct_rejection:
            if game.snap() != before:
                raise AssertionError("Rejected approval changed gameplay state")
            if result:
                self.errors += 1
        if not result or direct_rejection:
            # Map only known public rejection classes, never arbitrary exception text.
            reasons = {"threshold/cost unmet": "threshold or cost unmet", "not reserved or already closed": "reservation unavailable", "historical mode / reservation / B60 / G120 / prior owner": "market acquisition conditions unmet", "illegal boundary / foreign player / ended": "action not permitted at this boundary"}
            reason = next((reasons[e.get("skip_reason")] for e in reversed(game.events[event_count:]) if not e.get("legality") and e.get("skip_reason") in reasons), "conditions not met or action not permitted")
            self.feedback = "Engine rejected: " + method + " — " + reason + "; choose again if available."
            self.last_rejection = dict(method=method, terminal_result=result, direct_rejection=direct_rejection, reason=reason, feedback=self.feedback)
            event=next((e for e in reversed(game.events[event_count:]) if e.get("legality") is False),None)
            self.session.engine_result(False,method,reason,event,sequence=submitted_sequence)
            return False
        recent = [e for e in game.events[event_count:] if e.get("legality") is not False]
        event = recent[-1] if recent else None
        if not automatic and getattr(self.session, "draft", None) and recent:
            action = {"place": args[1] if method == "place" else None,
                      "vote": "AGENDA_VOTE"}.get(method)
            if action is not None:
                event = next((e for e in recent if e["action"] == action
                              and e["player"] == args[0]), event)
            self.session.record.resolve_technology_children(submitted_sequence, recent)
        if automatic:
            self.session.record.automatic_event(method, event)
        self.session.engine_result(True,method,None,event,sequence=submitted_sequence)
        return result

    def public(self, game):
        self.game = game

    def order_choices(self, game):
        self.game = game
        return super().order_choices(game)

    def live_tech_choice(self, game, n, tier, available, source):
        self.game = game
        return super().live_tech_choice(game,n,tier,available,source)

    def ask(self, caption, options=None, default=None, *, context=None):
        # All S19 decisions are finite lists. Never invent a default.
        if not options:
            raise RuntimeError("Unsupported unbounded prompt")
        start = time.monotonic()
        kwargs = {"context": context} if context is not None else {}
        result = self.session.wait_choice(self.game, caption, list(options), self.feedback, **kwargs)
        self.feedback = ""
        self.inputs.append({"question": caption, "options": list(options), "input": str(result+1)})
        if context is None:
            self.timing.append({"question": caption, "elapsed_s": time.monotonic()-start,
                                "source": "browser_unverified"})
        else:
            entry = self.session.record.inputs[-1]
            self.timing.append({"question": caption, "elapsed_s": entry["choice_elapsed_s"],
                                "source": entry["timing_source"]})
        return result

class MixedBrowserTerminal(MixedDecisionRouter, BrowserTerminal):
    def submit(self, game, method, *args, automatic=False, **kwargs):
        previous = self.engine_parent
        self.engine_parent = None if automatic else self.current_sequence
        try:
            return super().submit(game, method, *args, automatic=automatic, **kwargs)
        finally:
            self.engine_parent = previous


class PolicyFailure(Exception):
    """The mixed session reached a decision with no usable policy answer."""


class Session:
    def __init__(self, seed=19001, record_dir=None, aliases=None):
        self.cv = threading.Condition()
        self.seed = seed
        self.pending = None
        self.answer = None
        self.status = "menu"
        self.view = {}
        self.game = None
        self.token = secrets.token_urlsafe(32)
        self.revision = 0
        self.feedback = ""
        self.terminal = None
        self.record = Record(secrets.token_hex(18), record_dir or os.environ.get("S20_RECORD_DIR","s20-private-records"), seed)
        for nation, alias in (aliases or {}).items():
            self.record.set_alias(nation,alias)
        self.prompt_since = None
        self.stop_requested = False
        self.stop_reason = None
        self.policy_failure = None
        self.worker = None
        self.checkpoint = None
        self.controllers = {n: Controller(n, n, "HUMAN", self.record.participants[n]["id"])
                            for n in NAMES}
        self.mode = "MANUAL"
        self.draft = None
        self.objectives = {}
        self.policies = {}
        self.generation = 0
        self.ai_rejections = 0
        self.vote_intent = None
        self.event_source = None

    def start(self, human_nations=None):
        with self.cv:
            if self.status != "menu":
                return False
            if human_nations is not None:
                self.controllers, self.draft, draft_seed = mixed_setup(
                    self.seed, human_nations, self.record.participants)
                self.mode = "SINGLE_PLAYER" if len(human_nations) == 1 else "LOCAL_2H2AI"
                self.policies = {n: BrowserPolicy(c) for n, c in self.controllers.items()
                                 if c.controller_type == "AI"}
                self.record.mixed_setup = dict(mode=self.mode, draft=self.draft,
                                               operator_only_draft_seed=draft_seed,
                                               controllers={n: asdict(c) for n, c in self.controllers.items()})
            self.generation += 1
            self.status = "running"
            self.revision += 1
            self.worker = threading.Thread(target=self.run,daemon=True)
            self.worker.start()
            return True

    def _capture(self, game, kind):
        # Called exclusively by the engine thread when there is no mutation in flight.
        # S13B appends complete, immutable event records. S19 rollback replaces
        # the entire event list, which invalidates the previous captured prefix.
        prior = self.checkpoint["events"] if self.event_source is game.events and self.checkpoint else []
        events = prior + copy.deepcopy(game.events[len(prior):])
        self.event_source = game.events
        return {"state": copy.deepcopy(game.snap()), "events": events, "kind": kind}

    def _save_record(self, outcome, checkpoint=None, reason=None, terminal=None):
        try:
            self.record.finalize(outcome,reason=reason,terminal=terminal,checkpoint=checkpoint)
        except Exception:
            import traceback
            traceback.print_exc()

    def _finish(self, status, outcome, *, checkpoint, reason=None):
        with self.cv:
            if self.status in ("ended","aborted","blocked"):
                return
            self.status = status
            self.pending = None
            self.answer = None
            self.record.resolve_pending("OPERATOR_ABORTED" if status=="aborted" else
                                        "ENGINE_BLOCKED" if status=="blocked" else "ENGINE_COMPLETED")
            self._save_record(outcome,checkpoint=checkpoint,reason=reason,terminal=self.terminal)
            self.revision += 1
            self.cv.notify_all()

    def play(self, terminal):
        if self.draft:
            objectives = terminal.mixed_objectives(self.draft)
            return terminal.run(seed=self.seed, draft=self.draft, objectives=objectives)
        return terminal.run(seed=self.seed)

    def run(self):
        try:
            terminal = (MixedBrowserTerminal if self.draft else BrowserTerminal)(self)
            with self.cv:
                self.terminal = terminal
            game = self.play(terminal)
            # Final engine-owned checkpoint takes precedence over any subsequent
            # operator stop, because the terminal event already occurred.
            checkpoint=self._capture(game,"TERMINAL_ENGINE_BOUNDARY")
            with self.cv:
                self.view = public_state(game)
                self.game = game
                self.checkpoint = checkpoint
            if game.ended in ("NORMAL","MILITARY"):
                self._finish("ended",game.ended,checkpoint=checkpoint)
            elif self.stop_requested:
                self._finish("aborted","ABORTED",checkpoint=checkpoint,reason=self.stop_reason)
            else:
                self._finish("blocked","BLOCKED",checkpoint=checkpoint,reason="unexpected nonterminal return")
        except PolicyFailure as exc:
            with self.cv:
                failure = self._confirm_policy_failure(str(exc))
                self._finish("blocked", "BLOCKED", checkpoint=self.checkpoint, reason=str(failure))
        except OperatorAbort:
            # Only engine thread accesses engine state; latest completed boundary
            # is immutable. Unfinished work is never represented as fully complete.
            if not self.draft:
                self.record.error("OPERATOR_ABORT",self.stop_reason or "operator requested stop")
            self._finish("aborted","ABORTED",checkpoint=self.checkpoint,reason=self.stop_reason)
        except Exception:
            import traceback
            traceback.print_exc()
            with self.cv:
                if self.stop_requested and not self.draft:
                    self.record.error("OPERATOR_ABORT",self.stop_reason or "operator requested stop")
                self.record.error("ENGINE_OR_SERVER_FAILURE","Internal engine session stopped")
                self._finish("blocked","BLOCKED",checkpoint=self.checkpoint,reason="engine or server error")

    def abort(self, reason="operator stopped the local server"):
        with self.cv:
            if self.status not in ("running","stopping"):
                return False
            if self.stop_requested:
                return False
            self.generation += 1
            self.stop_requested = True
            self.stop_reason = reason
            if self.draft:
                self.record.error("OPERATOR_ABORT", reason)
            self.status = "stopping"
            self.pending = None
            self.answer = None
            self.revision += 1
            self.cv.notify_all()
        # Wait outside the condition; the engine owns final checkpoint/save.
        if threading.current_thread() is not self.worker and self.worker is not None:
            self.worker.join(timeout=12)
        return True

    def engine_result(self, success, method, reason, event, *, sequence=None):
        # Called inside BrowserTerminal.submit on the engine thread after the
        # original engine's action has completed or rejected the request.
        with self.cv:
            entry=(self.record.resolve_sequence(sequence,
                    "ENGINE_ACCEPTED" if success and event is not None else
                    "ENGINE_REJECTED" if not success else "ENGINE_RETURNED_NO_EVENT",
                    event=event,role="ENGINE_ACTION") if sequence is not None else None)
            if not success:
                self.record.error("ENGINE_REJECTED",reason or "engine rejected action",
                                  entry.get("prompt_id") if entry else None,entry=entry,event=event)
            elif entry and event is not None:
                self.record.note_legal_followup(entry)
            if self.game is not None:
                self.checkpoint=self._capture(self.game,"COMPLETED_ENGINE_SUBMIT_BOUNDARY")
            if entry and entry.get("input_source") == "AI_POLICY":
                self.ai_rejections = 0 if success else self.ai_rejections+1
                if self.ai_rejections >= 2:
                    raise self._confirm_policy_failure("Engine repeatedly rejected AI inputs", entry=entry)

    def continuation_pending(self, sequence):
        with self.cv:
            self.record.resolve_sequence(sequence, "ENGINE_CONTINUATION_PENDING",
                                         role="INTERRUPTED_PARENT")

    def objective_chosen(self, nation, goal):
        with self.cv:
            self.objectives[nation] = goal

    def wait_choice(self, game, caption, options, feedback="", *, context=None):
        with self.cv:
            self._check_interrupt()
            previous_step=(self.checkpoint["events"][-1].get("step",0)
                           if self.checkpoint and self.checkpoint["events"] else 0)
            progressed=[e for e in game.events if e.get("step",0)>previous_step] if game else []
            successful=next((e for e in reversed(progressed) if e.get("legality") is not False),None)
            if successful:
                entry=self.record.resolve_pending("ENGINE_ACCEPTED",event=successful,
                                                  role="DIRECT_ENGINE_OR_CONTINUATION")
                if entry:self.record.note_legal_followup(entry)
            else:
                self.record.resolve_pending("INTERMEDIATE_SELECTION",role="PRE_ENGINE_OR_MULTI_STEP")
            self.game = game
            if game is not None:
                self.checkpoint=self._capture(game,"COMPLETED_PROMPT_BOUNDARY")
            self.view = public_state(game) if game else {}
            if game:
                self.view["board"] = [
                    dict(id=a, description=korean_action_description(game,game.current(),a),
                         unlimited=a in BASICS,
                         round_locked=a in ("POL-H","POL-SPECIAL","TECH-INNOV","MIL-VICTORY") and game.r<4)
                    for a in ACTIONS]
            self.view = json.loads(json.dumps(self.view))
            self.feedback = feedback
            self.revision += 1
            self.answer = None
            if self.draft and context is None:
                raise self._confirm_policy_failure("Mixed decision has no explicit owner")
            if context is None:
                actor, source, role = prompt_actor(game, caption)
            else:
                actor, source, role = context.owner, "DECISION_CONTEXT", "NATION"
            self.pending=dict(id=secrets.token_urlsafe(18),caption=caption,
                              options=options,actor=actor,actor_source=source,actor_role=role)
            if context is not None:
                controller = self.controllers[context.owner]
                self.pending.update(controller=controller.controller_type, kind=context.kind,
                                    engine_actor=context.engine_actor,
                                    parent_sequence=context.parent_sequence,
                                    generation=self.generation, revision=self.revision)
                self.pending["agenda"] = context.agenda
                if controller.controller_type == "AI":
                    if context.kind in ("VOTE_BASE", "VOTE_EXTRA"):
                        scope = (game.r, context.agenda, context.owner, context.parent_sequence)
                        if self.vote_intent is None or self.vote_intent[0] != scope:
                            raise self._confirm_policy_failure("AI ballot decision lost its parent")
                        _, base, extra = self.vote_intent
                        context = replace(context, planned_value=base if context.kind == "VOTE_BASE" else extra)
                    if context.kind == "OIL_QUANTITY":
                        parent = self.record.inputs[-1]
                        if (parent["input_source"] != "AI_POLICY"
                                or parent["sequence"] != context.parent_sequence
                                or parent["decision_owner"] != context.owner):
                            raise self._confirm_policy_failure("AI oil decision lost its parent")
                        context = replace(context, planned_value=parent["planned_quantity"])
                    observation = observe(game, context, options)
                    self._launch_policy(self.pending, controller, observation)
            self.prompt_since=time.monotonic()
            self.cv.notify_all()
            deadline = (self.prompt_since+AI_TIMEOUT_SECONDS
                        if self.pending.get("controller") == "AI" else None)
            while self.answer is None and not self.stop_requested and self.policy_failure is None:
                remaining = None if deadline is None else deadline-time.monotonic()
                if remaining is not None and remaining <= 0:
                    raise self._confirm_policy_failure("AI decision timed out")
                self.cv.wait(remaining)
            self._check_interrupt()
            answer=self.answer
            self.answer=None
            return answer

    def _check_interrupt(self):
        if self.policy_failure is not None:
            raise self.policy_failure
        if self.stop_requested:
            raise OperatorAbort()

    def _confirm_policy_failure(self, reason, *, entry=None):
        # Called under the condition. Confirmation survives clearing the prompt/answer.
        if self.policy_failure is None:
            self.policy_failure = PolicyFailure(reason)
            prompt_id = self.pending["id"] if self.pending else None
            self.record.error("AI_POLICY_FAILURE", reason, prompt_id, entry=entry)
        return self.policy_failure

    def _launch_policy(self, prompt, controller, observation):
        policy = self.policies[controller.nation_id]

        def decide():
            # Wait for the engine to publish the prompt and release the condition.
            with self.cv:
                if self.pending is not prompt or self.stop_requested:
                    return
            started = time.monotonic()
            spend = None
            try:
                proposal = policy.propose(observation)
                quantity = None
                if observation.context.kind == "VOTE_SIDE":
                    spend = policy.vote_spend(observation)
                if isinstance(proposal, ChoiceProposal) and type(proposal.index) is int:
                    if 0 <= proposal.index < len(observation.options):
                        option = observation.options[proposal.index]
                        if isinstance(option, str) and option.startswith("purchase oil"):
                            quantity = BrowserPolicy.oil_quantity(
                                observation, dict(observation.own),
                                industry=observation.context.kind == "INDUSTRY")
            except Exception:
                proposal = None
                quantity = None
            self._accept_policy(prompt, controller, proposal, quantity, time.monotonic()-started, spend=spend)

        threading.Thread(target=decide, daemon=True, name="s20-policy").start()

    def _accept_policy(self, prompt, controller, proposal, quantity, elapsed, *, spend=None):
        with self.cv:
            if (self.status != "running" or self.stop_requested or self.pending is not prompt
                    or prompt["revision"] != self.revision or prompt["generation"] != self.generation
                    or prompt["actor"] != controller.nation_id
                    or self.controllers.get(prompt["actor"]) != controller
                    or controller.controller_type != "AI" or self.answer is not None
                    or self.policy_failure is not None):
                return False
            if time.monotonic() >= self.prompt_since + AI_TIMEOUT_SECONDS:
                self._confirm_policy_failure("AI decision timed out")
            elif (not isinstance(proposal, ChoiceProposal)
                  or proposal.policy_id != controller.policy_id
                  or proposal.policy_version != controller.policy_version
                  or not isinstance(proposal.explanation_code, str)
                  or type(proposal.index) is not int or not 0 <= proposal.index < len(prompt["options"])):
                self._confirm_policy_failure("AI policy returned no valid proposal")
            else:
                if prompt["kind"] == "VOTE_SIDE" and spend is not None:
                    scope = (self.view["round"], prompt["agenda"], prompt["actor"],
                             len(self.record.inputs)+1)
                    self.vote_intent = (scope, *spend)
                elif prompt["kind"] == "VOTE_EXTRA":
                    self.vote_intent = None
                self._commit_choice(prompt, proposal.index, "AI_POLICY", elapsed,
                                    controller, proposal.explanation_code, quantity)
            self.cv.notify_all()
            return self.policy_failure is None

    def snapshot(self):
        with self.cv:
            return json.loads(json.dumps(dict(status=self.status,state=self.view,
                choice=self.pending,token=self.token,revision=self.revision,feedback=self.feedback,
                setup_catalog=setup_catalog(),
                match=dict(mode=self.mode, draft=self.draft, controllers={
                    n: c.controller_type for n, c in self.controllers.items()},
                    objectives=self.objectives, initial_vp={
                        n: (10 if self.objectives[n] in ("NO-01", "NO-02", "NO-03", "NO-04") else 0)
                           + 2*i for i, n in enumerate(self.draft or ()) if n in self.objectives}),
                record_status={"id":self.record.id,"saved":self.record.saved,
                               "save_failed":self.record.save_error is not None})))

    def choose(self,request, *, automation=False, http_receipt=False):
        with self.cv:
            if self.status!="running" or self.stop_requested:
                self.record.error("POST_AFTER_STOP","No input accepted after stop")
                return 409
            p=self.pending
            if not p or request.get("id")!=p["id"]:
                self.record.error("STALE_OR_DUPLICATE_PROMPT","Prompt is not current",request.get("id"))
                return 409
            controller = self.controllers.get(p.get("actor"))
            if self.draft and (controller is None or controller.controller_type != "HUMAN"
                               or type(request.get("revision")) is not int
                               or type(request.get("generation")) is not int
                               or request.get("revision") != self.revision
                               or request.get("generation") != self.generation):
                self.record.error("INPUT_OWNER_OR_VERSION_REJECT", "Human prompt is not current", p["id"])
                return 409
            i=request.get("index")
            if type(i) is not int or not 0<=i<len(p["options"]):
                self.record.error("INVALID_OPTION_INDEX","Option is not available",p["id"])
                return 400
            self._commit_choice(p, i, "TEST_AUTOMATION" if automation else "HUMAN_UI",
                                time.monotonic()-(self.prompt_since or time.monotonic()), controller,
                                http_receipt=http_receipt or not automation)
            return 200

    def _commit_choice(self, prompt, index, source, elapsed, controller, explanation=None,
                       planned_quantity=None, *, http_receipt=False):
        data = dict(prompt, round=self.view.get("round"), phase=self.view.get("phase"))
        if self.draft:
            data.update(input_source=source, participant_id=controller.participant_id,
                        policy_id=controller.policy_id, policy_version=controller.policy_version,
                        explanation_code=explanation, planned_quantity=planned_quantity)
        self.record.input(data, index, elapsed, http_receipt, self.revision,
                          mode={"HUMAN_UI": "browser_unverified", "AI_POLICY": "policy_monotonic",
                                "TEST_AUTOMATION": "test_automation"}[source])
        self.pending = None
        self.revision += 1
        self.feedback = ""
        self.answer = index
        self.cv.notify_all()

def make_server(session, port=8765, *, test_automation=False):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, data, mime="application/json"):
            if isinstance(data, dict):
                data = json.dumps(data, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(data)

        def valid_host(self):
            return self.headers.get("Host") == "127.0.0.1:%d" % self.server.server_port

        def do_GET(self):
            if not self.valid_host():
                return self.reply(403, {})
            if self.path == "/api/state":
                return self.reply(200, session.snapshot())
            files = {"/":("index.html","text/html; charset=utf-8"),
                     "/style.css":("style.css","text/css"),
                     "/app.js":("app.js","text/javascript")}
            if self.path not in files:
                return self.reply(404,{})
            name,mime = files[self.path]
            self.reply(200,(ASSETS/name).read_bytes(),mime)

        def do_POST(self):
            if not self.valid_host():
                session.record.error("HTTP_HOST_REJECT","Invalid local host header")
                return self.reply(403,{})
            if self.headers.get("X-Session-Token") != session.token:
                session.record.error("HTTP_TOKEN_REJECT","Invalid session credential")
                return self.reply(403,{})
            if self.headers.get("Origin") not in (None, "http://127.0.0.1:%d" % self.server.server_port):
                session.record.error("HTTP_ORIGIN_REJECT","Non-loopback origin")
                return self.reply(403,{})
            try:
                size = int(self.headers.get("Content-Length","0"))
                if not 0 < size <= 4096:
                    raise ValueError()
                data = json.loads(self.rfile.read(size))
                if not isinstance(data,dict):
                    raise ValueError()
            except (ValueError, UnicodeError):
                session.record.error("HTTP_BODY_REJECT","Malformed or oversized JSON request")
                return self.reply(400,{})
            if self.path == "/api/start":
                mode = data.get("mode", "MANUAL")
                try:
                    if mode == "SINGLE_PLAYER":
                        code = 200 if session.start([data.get("nation")]) else 409
                    elif mode == "MANUAL":
                        code = 200 if session.start() else 409
                    else:
                        code = 400
                except ValueError:
                    code = 400
            elif self.path == "/api/choice":
                code = (session.choose(data, automation=True, http_receipt=True)
                        if test_automation else session.choose(data))
            else:
                session.record.error("HTTP_UNKNOWN_ROUTE","Unsupported POST route")
                code = 404
            self.reply(code,dict(accepted=code==200, meaning="input receipt only; engine outcome follows in state"))
    return ThreadingHTTPServer(("127.0.0.1",port),Handler)

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--seed",type=int,default=19001)
    parser.add_argument("--record-dir",default=None,help="Operator-only JSON record directory")
    parser.add_argument("--alias",action="append",default=[],metavar="N01=alias",help="Anonymous operator seat alias; repeat per nation")
    args=parser.parse_args()
    aliases={}
    for item in args.alias:
        if "=" not in item:
            parser.error("alias requires nation=anonymous-name")
        n, name = item.split("=",1)
        if n in aliases:
            parser.error("duplicate alias nation")
        aliases[n]=name
    try:
        session=Session(args.seed,args.record_dir,aliases=aliases)
    except ValueError as exc:
        parser.error(str(exc))
    server=make_server(session,args.port)
    if hasattr(signal,"SIGTERM"):
        signal.signal(signal.SIGTERM,lambda *_: threading.Thread(target=server.shutdown,daemon=True).start())
    print("Open http://127.0.0.1:%d" % server.server_port,flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        session.abort("operator keyboard interrupt")
    finally:
        session.abort("local server shutdown")
        server.server_close()
