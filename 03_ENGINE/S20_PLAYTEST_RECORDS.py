"""S20 UI-3 operator-only playtest JSON records.

No raw record file is exposed through the participant HTTP server. Server
process restart recovery is intentionally out of scope.
"""
import json
import os
import tempfile
import threading
from datetime import datetime, timezone
from pathlib import Path
from S19_HUMAN_CLI import digest
from S20_RESULT_RESOLVER import resolve_normal
from S17_S16_INTEGRATED_ENGINE import PROFILE as ACTIVE_TRIAL_PROFILE

SCHEMA = "s20-ui-3-record-v2"
OUTCOMES = frozenset(("NORMAL", "MILITARY", "ABORTED", "BLOCKED"))

def utc_now():
    return datetime.now(timezone.utc).isoformat()

def safe_record_file(directory, game_id):
    """Only session-generated ASCII identifiers are accepted as filenames."""
    import re
    if not re.fullmatch(r"[A-Za-z0-9_-]{8,100}", game_id):
        raise ValueError("invalid generated game record id")
    return Path(directory) / (game_id + ".json")

class Record:
    def __init__(self, identifier, directory, seed):
        self.id = identifier
        self.directory = Path(directory)
        self.seed = seed
        self.created_at = utc_now()
        self.finished_at = None
        self.outcome = None
        self.inputs = []
        self.errors = []
        self.participants = {f"N{i:02}": {"id": f"anonymous-{i:02}", "source": "unverified"} for i in range(1,5)}
        self._lock = threading.RLock()
        self._sequence = 0
        self.saved = False
        self.save_error = None
        self.path = None
        self.mixed_setup = None
        self.automatic_events = []

    def set_alias(self, nation, alias):
        """Optional local-operator mapping; no real-identity assertion."""
        import re
        with self._lock:
            if self.saved:
                raise ValueError("cannot alter finalized record")
            if nation not in self.participants or not isinstance(alias,str):
                raise ValueError("unknown nation or invalid alias")
            alias=alias.strip()
            if not 1<=len(alias)<=40 or not re.fullmatch(r"[A-Za-z0-9_가-힣 .-]+",alias):
                raise ValueError("use a short anonymous operator alias")
            self.participants[nation]={"id":alias,"source":"operator_alias_unverified"}

    def input(self, prompt, index, elapsed_seconds, receipt, revision, mode="browser_unverified"):
        with self._lock:
            self._sequence += 1
            entry = {
                "sequence": self._sequence,
                "at": utc_now(),
                "round": prompt.get("round"),
                "phase": prompt.get("phase"),
                "actor": prompt.get("actor"),
                "actor_source": prompt.get("actor_source"),
                "actor_role": prompt.get("actor_role","UNKNOWN"),
                "participant_id": self.participants.get(prompt.get("actor"), {}).get("id"),
                "prompt_id": prompt["id"],
                "prompt_caption": prompt.get("caption"),
                "option_index": index,
                "option": prompt["options"][index] if isinstance(index, int) and 0 <= index < len(prompt["options"]) else None,
                "input_receipt": receipt,
                "revision": revision,
                "choice_elapsed_s": round(max(0.0, elapsed_seconds), 6),
                "timing_source": mode,
                "engine_outcome": "RECEIVED_NOT_YET_RESOLVED" if receipt else "NOT_SUBMITTED",
                "engine_event_step": None, "engine_event_action": None, "input_role": "SELECTION",
            }
            if "input_source" in prompt:
                entry.update({field: prompt.get(field) for field in (
                    "input_source", "participant_id", "engine_actor", "parent_sequence", "kind",
                    "generation", "policy_id", "policy_version", "explanation_code", "planned_quantity")})
                entry.update(decision_owner=prompt["actor"],
                             engine_outcome="RECEIVED_NOT_YET_RESOLVED",
                             human_ui_elapsed_s=entry["choice_elapsed_s"]
                             if prompt["input_source"] == "HUMAN_UI" else None,
                             ai_policy_elapsed_s=entry["choice_elapsed_s"]
                             if prompt["input_source"] == "AI_POLICY" else None)
            self.inputs.append(entry)
            return entry

    def automatic_event(self, method, event):
        if event is None:
            raise AssertionError("Automatic engine action emitted no event")
        with self._lock:
            self.automatic_events.append({
                "method": method,
                "engine_event_step": event["step"],
                "engine_event_action": event["action"],
                "engine_event_actor": event["player"],
            })

    def error(self, kind, public_reason, prompt_id=None, *, entry=None, event=None):
        with self._lock:
            self.errors.append({"at": utc_now(), "kind": kind,
                "reason": public_reason, "prompt_id": prompt_id,
                "input_sequence": entry.get("sequence") if entry else None,
                "actor": entry.get("actor") if entry else None,
                "participant_id": entry.get("participant_id") if entry else None,
                "engine_event_step": event.get("step") if event else None,
                "engine_event_action": event.get("action") if event else None,
                "followup_legal_input_sequence": None})

    def resolve_pending(self, result, *, event=None, role=None):
        with self._lock:
            for item in reversed(self.inputs):
                if item["engine_outcome"] == "RECEIVED_NOT_YET_RESOLVED":
                    item["engine_outcome"] = result
                    if event:
                        item["engine_event_step"] = event.get("step")
                        item["engine_event_action"] = event.get("action")
                        if self.mixed_setup:
                            item["engine_event_actor"] = event.get("player")
                    if role:
                        item["input_role"] = role
                    return item
            return None

    def resolve_sequence(self, sequence, result, *, event=None, role=None):
        """Link a parent engine submit to its own input, not a nested child prompt."""
        with self._lock:
            item=next((x for x in reversed(self.inputs) if x["sequence"]==sequence),None)
            if item is None or item["engine_outcome"] in ("ENGINE_REJECTED","OPERATOR_ABORTED"):
                return None
            if item["engine_outcome"] not in ("RECEIVED_NOT_YET_RESOLVED",
                                              "INTERMEDIATE_SELECTION"):
                return None
            item["engine_outcome"]=result
            if event is not None:
                item["engine_event_step"]=event.get("step")
                item["engine_event_action"]=event.get("action")
                if self.mixed_setup:
                    item["engine_event_actor"] = event.get("player")
            if role:item["input_role"]=role
            return item

    def resolve_technology_children(self, sequence, events):
        """Associate live selections with original claim atoms in the parent submit."""
        with self._lock:
            for item in self.inputs[sequence or 0:]:
                if item.get("kind") != "TECH_LIVE" or item.get("parent_sequence") != sequence:
                    continue
                claim = ["CLAIM", item["option"].split()[0]]
                event = next((e for e in events if e["player"] == item["decision_owner"]
                              and claim in e["atoms"]), None)
                if event:
                    item.update(engine_outcome="ENGINE_ACCEPTED", input_role="TECHNOLOGY_CHILD",
                                engine_event_step=event["step"], engine_event_action=event["action"],
                                engine_event_actor=event["player"])

    def note_legal_followup(self, entry):
        with self._lock:
            if entry["engine_outcome"] != "ENGINE_ACCEPTED" or not entry["actor"]:
                return
            for err in self.errors:
                if (err["kind"] == "ENGINE_REJECTED"
                        and err["followup_legal_input_sequence"] is None
                        and err["actor"] == entry["actor"]
                        and err["participant_id"] == entry["participant_id"]
                        and err["input_sequence"] is not None
                        and err["input_sequence"] < entry["sequence"]):
                    err["followup_legal_input_sequence"] = entry["sequence"]

    def finalize(self, outcome, game=None, reason=None, terminal=None, *, checkpoint=None):
        """Idempotent, atomic replacement with a same-directory temporary file."""
        if outcome not in OUTCOMES:
            raise ValueError("unknown termination type")
        with self._lock:
            if self.saved:
                return self.path
            self.outcome = outcome
            if self.finished_at is None:
                self.finished_at = utc_now()
            state = checkpoint['state'] if checkpoint is not None else game.snap() if game else None
            events = checkpoint['events'] if checkpoint is not None else list(game.events) if game else []
            payload = {
                "schema_version": SCHEMA, "game_id": self.id,
                "profile": {"id": ACTIVE_TRIAL_PROFILE,
                            "engine": "S17 S16 integrated trial",
                            "E25A": "TRIAL ONLY", "E26I": "TRIAL ONLY",
                            "P10I": "PROVISIONAL"},
                "created_at": self.created_at, "finished_at": self.finished_at,
                "outcome": outcome, "reason": reason,
                "participants": self.participants,
                "input_mode": "browser_unverified",
                "input_resolution_policy": "HTTP receipt independent of engine success; intermediate selections and direct/parent engine actions reconciled against actual events",
                "actual_human_participants": "NOT VERIFIED",
                "time_measurement": "server monotonic prompt exposure to HTTP receipt; includes network/render delay; not validated human thinking time",
                "inputs": list(self.inputs), "errors": list(self.errors),
                "record_completeness": "FULL_END" if outcome in ("NORMAL","MILITARY") else "PARTIAL_TERMINATION",
                "official_result": resolve_normal(state, events, outcome) if outcome == "NORMAL" else None,
                "game_state": state,
                "events": events,
                "state_sha256": digest(state) if state is not None else None,
                "event_sha256": digest(events) if checkpoint is not None or game else None,
                "checkpoint_kind": checkpoint.get("kind") if checkpoint is not None else ("DIRECT_FIXTURE" if game else "NO_ENGINE"),
                "terminal_input_sha256": digest(terminal.inputs) if terminal else None,
                "operator_only_seed": self.seed,
            }
            if self.mixed_setup:
                decisions = [{k: item[k] for k in ("sequence", "round", "kind",
                              "decision_owner", "parent_sequence", "option_index", "option",
                              "policy_id", "policy_version", "explanation_code")}
                             for item in self.inputs if item["input_source"] == "AI_POLICY"]
                payload.update(schema_version="s20-ai-record-v1", match=self.mixed_setup,
                               ai_decision_sha256=digest(decisions), input_mode="mixed_controllers",
                               automatic_events=list(self.automatic_events),
                               time_measurement="Human HTTP receipt latency and policy computation measured separately")
            dest = safe_record_file(self.directory, self.id)
            tmp = None
            try:
                dest.parent.mkdir(parents=True, exist_ok=True)
                if os.name == "posix":
                    os.chmod(dest.parent, 0o700)
                fd, name = tempfile.mkstemp(prefix=".pending-", suffix=".json", dir=str(dest.parent))
                tmp = Path(name)
                if os.name == "posix":
                    os.fchmod(fd, 0o600)
                with os.fdopen(fd, "w", encoding="utf-8") as handle:
                    json.dump(payload, handle, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                    handle.write("\n")
                    handle.flush()
                    os.fsync(handle.fileno())
                # A server-generated identifier prevents ordinary collision.
                # Do not overwrite any preexisting completed record.
                if dest.exists():
                    raise FileExistsError("record already exists")
                os.replace(tmp, dest)
                if os.name == "posix":
                    os.chmod(dest, 0o600)
                with dest.open(encoding="utf-8") as handle:
                    restored = json.load(handle)
                if restored["game_id"] != self.id or restored["outcome"] != outcome:
                    raise AssertionError("saved record verification failed")
                self.saved = True
                self.path = str(dest)
                self.save_error = None
                return self.path
            except Exception as exc:
                self.save_error = type(exc).__name__
                raise
            finally:
                if tmp is not None:
                    tmp.unlink(missing_ok=True)
