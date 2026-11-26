"""Read-only integrity and attribution checks for approved operator records."""
from dataclasses import asdict
import json
import sys

from S19_HUMAN_CLI import digest
from S20_AI_CONTROLLERS import NATIONS, mixed_setup
from S20_PLAYTEST_RECORDS import ACTIVE_TRIAL_PROFILE, OUTCOMES, SCHEMA
from S20_RESULT_RESOLVER import resolve_normal
from win_package import MANIFEST, ROOT, VERSION, check_manifest, unique_fields

MIXED_SCHEMA = "s20-ai-record-v1"
COMPLETE = {"NORMAL", "MILITARY"}
DECISION_FIELDS = ("sequence", "round", "kind", "decision_owner", "parent_sequence",
                   "option_index", "option", "policy_id", "policy_version", "explanation_code")
PARENT_KINDS = {
    "OIL_QUANTITY": {"ACTION_AFTER", "ACTION_BEFORE", "ATOMIC", "INDUSTRY"},
    "DISCARD_RESOURCE": {"ACTION_AFTER"},
    "DISCARD_QUANTITY": {"DISCARD_RESOURCE"},
    "VOTE_BASE": {"VOTE_SIDE"},
    "VOTE_EXTRA": {"VOTE_SIDE"},
    "ACTION_AFTER": {"ACTION_BEFORE", "PLACE_RESUME"},
    "PLACE_RESUME": {"ACTION_BEFORE", "PLACE_RESUME"},
    "AGENDA_RESUME": {"VOTE_EXTRA"},
    "ATOMIC": {"ACTION_BEFORE", "PLACE_RESUME"},
    "TECH_LIVE": {"ACTION_BEFORE", "ATOMIC", "VOTE_EXTRA", "AGENDA_RESUME",
                  "PLACE_RESUME", "ACTION_AFTER"},
}
RECORD_FIELDS = {
    "schema_version", "game_id", "profile", "created_at", "finished_at", "outcome",
    "reason", "participants", "input_mode", "input_resolution_policy",
    "actual_human_participants", "time_measurement", "inputs", "errors",
    "record_completeness", "official_result", "game_state", "events",
    "state_sha256", "event_sha256", "checkpoint_kind", "terminal_input_sha256",
    "operator_only_seed",
}
INPUT_FIELDS = {
    "sequence", "at", "round", "phase", "actor", "actor_source", "actor_role",
    "participant_id", "prompt_id", "prompt_caption", "option_index", "option",
    "input_receipt", "revision", "choice_elapsed_s", "timing_source", "engine_outcome",
    "engine_event_step", "engine_event_action", "input_role",
}
MIXED_INPUT_FIELDS = set(DECISION_FIELDS) | {
    "engine_actor", "input_source", "generation", "planned_quantity",
    "human_ui_elapsed_s", "ai_policy_elapsed_s",
}
INPUT_RESULTS = {
    "ENGINE_ACCEPTED", "ENGINE_REJECTED", "ENGINE_RETURNED_NO_EVENT",
    "INTERMEDIATE_SELECTION", "OPERATOR_ABORTED", "ENGINE_BLOCKED", "ENGINE_COMPLETED",
    "NOT_SUBMITTED", "ENGINE_CONTINUATION_PENDING",
}


def require(condition, category):
    if not condition:
        raise ValueError(category)


def verify_terminal(record, state, events):
    outcome = record["outcome"]
    kind = record["checkpoint_kind"]
    require(kind in {"TERMINAL_ENGINE_BOUNDARY", "COMPLETED_ENGINE_SUBMIT_BOUNDARY",
                     "COMPLETED_PROMPT_BOUNDARY", "NO_ENGINE", "DIRECT_FIXTURE"}, "CHECKPOINT")
    require(record["record_completeness"] == (
        "FULL_END" if outcome in COMPLETE else "PARTIAL_TERMINATION"), "COMPLETENESS")
    if kind == "NO_ENGINE":
        require(state is None and not events and outcome not in COMPLETE, "CHECKPOINT")
        require(record["state_sha256"] is None and record["event_sha256"] is None, "DIGEST")
    else:
        require(isinstance(state, dict) and "ended" in state and "round" in state, "STATE")
        require(digest(state) == record["state_sha256"], "STATE_DIGEST")
        require(digest(events) == record["event_sha256"], "EVENT_DIGEST")
    actions = [event["action"] for event in events]
    if outcome in COMPLETE:
        require(kind in {"TERMINAL_ENGINE_BOUNDARY", "DIRECT_FIXTURE"} and
                state["ended"] == outcome, "TERMINAL_CHECKPOINT")
    elif state is not None:
        require(not state["ended"], "PARTIAL_CHECKPOINT")
    if outcome == "NORMAL":
        require(state["round"] == 6 and actions.count("FINAL_6R") == 1 and
                actions[-1] == "FINAL_6R", "NORMAL_END")
        require(record["official_result"] == resolve_normal(state, events, outcome), "NORMAL_RESULT")
    else:
        require("FINAL_6R" not in actions and record["official_result"] is None, "NON_NORMAL_END")
    if outcome == "MILITARY":
        require(actions.count("MILITARY_AUTO_END") == 1, "MILITARY_END")
        index = actions.index("MILITARY_AUTO_END")
        # The approved base placement may append its aggregate event after the
        # terminal atom, but the round must not settle again.
        require(not {"ROUND_END", "FINAL_6R"}.intersection(actions[index + 1:]), "MILITARY_SETTLEMENT")
        require(state["U"] == 0, "MILITARY_POOL")
    else:
        require("MILITARY_AUTO_END" not in actions, "UNEXPECTED_MILITARY_END")


def verify_mix(record):
    match = record["match"]
    mode = match["mode"]
    require(mode in {"SINGLE_PLAYER", "LOCAL_2H2AI"}, "MATCH_MODE")
    controllers = match["controllers"]
    humans = [n for n, c in controllers.items() if c["controller_type"] == "HUMAN"]
    require(len(humans) == (1 if mode == "SINGLE_PLAYER" else 2), "CONTROLLER_COUNT")
    expected, draft, seed = mixed_setup(record["operator_only_seed"], humans, record["participants"])
    require(controllers == {n: asdict(c) for n, c in expected.items()}, "CONTROLLERS")
    require(match["draft"] == draft and match["operator_only_draft_seed"] == seed, "DRAFT")
    require(record["input_mode"] == "mixed_controllers", "INPUT_MODE")
    return controllers


def verify_decision(entry, prior, controllers):
    require(MIXED_INPUT_FIELDS <= entry.keys(), "MIXED_INPUT_FIELDS")
    owner = entry["decision_owner"]
    require(owner in controllers and owner == entry["actor"] and
            entry["engine_actor"] in (*NATIONS, None), "DECISION_OWNER")
    controller = controllers[owner]
    source = entry["input_source"]
    require(source in {"HUMAN_UI", "AI_POLICY", "TEST_AUTOMATION"}, "INPUT_SOURCE")
    ai = source == "AI_POLICY"
    require(controller["controller_type"] == ("AI" if ai else "HUMAN"), "DECISION_CONTROLLER")
    require(all(entry[key] == controller[key] for key in
                ("participant_id", "policy_id", "policy_version")), "PARTICIPANT")
    timing = {"HUMAN_UI": "browser_unverified", "AI_POLICY": "policy_monotonic",
              "TEST_AUTOMATION": "test_automation"}
    require(entry["timing_source"] == timing[source] and
            (source == "TEST_AUTOMATION" or entry["input_receipt"] is (not ai)), "INPUT_RECEIPT")
    elapsed = entry["choice_elapsed_s"]
    require(entry["human_ui_elapsed_s"] == (elapsed if source == "HUMAN_UI" else None) and
            entry["ai_policy_elapsed_s"] == (elapsed if ai else None), "INPUT_TIMING")
    kind = entry["kind"]
    if kind in {"OBJECTIVE", "ORDER"}:
        require(entry["engine_actor"] is None, "ENGINE_ACTOR")
    elif kind == "TECH_LIVE":
        require(entry["engine_actor"] in NATIONS, "ENGINE_ACTOR")
    else:
        require(entry["engine_actor"] == owner, "ENGINE_ACTOR")
    parent = entry["parent_sequence"]
    if parent is not None:
        require(type(parent) is int and parent in prior, "PARENT_SEQUENCE")
        previous = prior[parent]
        require(previous["kind"] in PARENT_KINDS.get(kind, set()), "PARENT_KIND")
        expected_owner = entry["engine_actor"] if kind == "TECH_LIVE" else owner
        require(previous["decision_owner"] == expected_owner, "PARENT_OWNER")
        if ai and kind == "OIL_QUANTITY":
            require(previous["planned_quantity"] == entry["option"], "OIL_QUANTITY")
    elif kind in PARENT_KINDS and kind != "TECH_LIVE":
        raise ValueError("PARENT_REQUIRED")


def verify(record, *, replayed_prefix=0):
    require(isinstance(record, dict) and RECORD_FIELDS <= record.keys(), "RECORD_FIELDS")
    schema = record["schema_version"]
    require(schema in {SCHEMA, MIXED_SCHEMA}, "SCHEMA")
    require(record["outcome"] in OUTCOMES, "OUTCOME")
    require(record["profile"]["id"] == ACTIVE_TRIAL_PROFILE, "PROFILE")
    participants = record["participants"]
    require(set(participants) == set(NATIONS) and all(
        isinstance(p["id"], str) and p["id"] and
        p["source"] in {"unverified", "operator_alias_unverified"}
        for p in participants.values()), "PARTICIPANTS")
    require(all(isinstance(record[key], list) for key in ("inputs", "events", "errors")), "RECORD_ARRAYS")
    events = record["events"]
    require(0 <= replayed_prefix < len(events) if replayed_prefix else True, "PREFIX_COUNT")
    if replayed_prefix:
        require(schema == MIXED_SCHEMA and record["outcome"] == "MILITARY", "PREFIX_SCOPE")
    by_step = {}
    for event in events:
        step = event["step"]
        require(type(step) is int and step > 0 and
                (not by_step or step > next(reversed(by_step))), "EVENT_SEQUENCE")
        by_step[step] = event
    verify_terminal(record, record["game_state"], events)
    mixed = schema == MIXED_SCHEMA
    controllers = verify_mix(record) if mixed else {}
    if not mixed:
        require(record["input_mode"] == "browser_unverified", "INPUT_MODE")

    prior = {}
    decisions = []
    attributed_steps = set()
    for sequence, entry in enumerate(record["inputs"], 1):
        require(INPUT_FIELDS <= entry.keys() and type(entry["sequence"]) is int and
                entry["sequence"] == sequence, "INPUT_SEQUENCE")
        require(type(entry["input_receipt"]) is bool and
                entry["engine_outcome"] in INPUT_RESULTS, "INPUT_OUTCOME")
        require(record["outcome"] == "ABORTED" or
                entry["engine_outcome"] != "OPERATOR_ABORTED", "INPUT_ABORT")
        require(record["outcome"] == "BLOCKED" or
                entry["engine_outcome"] != "ENGINE_BLOCKED", "INPUT_BLOCKED")
        actor = entry["actor"]
        require(actor in (*NATIONS, None), "INPUT_ACTOR")
        if mixed:
            verify_decision(entry, prior, controllers)
            if entry["input_source"] == "AI_POLICY":
                decisions.append({key: entry[key] for key in DECISION_FIELDS})
        else:
            require(entry["participant_id"] == participants.get(actor, {}).get("id"), "PARTICIPANT")
        step = entry["engine_event_step"]
        if step is None:
            require(entry["engine_event_action"] is None and
                    entry["engine_outcome"] != "ENGINE_ACCEPTED", "INPUT_EVENT_MISSING")
        else:
            event = by_step.get(step)
            require(event is not None and event["action"] == entry["engine_event_action"], "INPUT_EVENT")
            if mixed:
                require(event["player"] == entry["engine_event_actor"], "INPUT_EVENT_ACTOR")
            if mixed and entry["input_role"] == "TECHNOLOGY_CHILD":
                require(event["player"] == actor and
                        ["CLAIM", entry["option"].split()[0]] in event["atoms"], "TECHNOLOGY_CHILD")
            attributed_steps.add(step)
        prior[sequence] = entry

    if mixed:
        require(digest(decisions) == record["ai_decision_sha256"], "AI_DECISION_DIGEST")
        require(isinstance(record["automatic_events"], list), "AUTOMATIC_EVENTS")
        for entry in record["automatic_events"]:
            step = entry["engine_event_step"]
            event = by_step.get(step)
            require(step not in attributed_steps and event is not None and
                    entry["method"] == "industry_pass" and
                    entry["engine_event_action"] == event["action"] == "INDUSTRY_PASS" and
                    entry["engine_event_actor"] == event["player"], "AUTOMATIC_EVENT")
            attributed_steps.add(step)
        require(all(event["action"] != "INDUSTRY_PASS" or event["step"] in attributed_steps
                    for event in events[replayed_prefix:]), "UNATTRIBUTED_INDUSTRY_PASS")
        if replayed_prefix:
            require(not attributed_steps.intersection(e["step"] for e in events[:replayed_prefix]),
                    "PREFIX_ATTRIBUTION")


def reject_constant(_):
    raise ValueError("JSON_PARSE")


def report(path, *, replayed_prefix=0):
    result = dict(version=VERSION, python=sys.version.split()[0], platform=sys.platform,
                  command="verify-record", integrity="FAIL")
    try:
        with path.open(encoding="utf-8") as handle:
            record = json.load(handle, object_pairs_hook=unique_fields, parse_constant=reject_constant)
    except (OSError, ValueError):
        return dict(result, error="JSON_READ_OR_PARSE")
    try:
        verify(record, replayed_prefix=replayed_prefix)
    except ValueError as exc:
        category = str(exc)
        # Only our fixed category codes may enter the diagnostic.
        return dict(result, error=category if category.isascii() and
                    category.replace("_", "").isalpha() and category.isupper() and
                    len(category) <= 32 else "INVALID_RECORD_VALUE")
    except (TypeError, KeyError, AttributeError, IndexError):
        return dict(result, error="INVALID_RECORD_STRUCTURE")
    if not check_manifest(ROOT):
        result["source"] = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))["source_commit"]
    if replayed_prefix:
        result["replayed_prefix_events"] = replayed_prefix
    return dict(result, integrity="PASS", schema=record["schema_version"], outcome=record["outcome"],
                inputs=len(record["inputs"]), events=len(record["events"]))
