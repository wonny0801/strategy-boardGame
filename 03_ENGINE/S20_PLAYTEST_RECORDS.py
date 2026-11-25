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
from S17_S16_INTEGRATED_ENGINE import PROFILE as ACTIVE_TRIAL_PROFILE

SCHEMA = "s20-ui-3-record-v1"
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
                "participant_id": self.participants.get(prompt.get("actor"), {}).get("id"),
                "prompt_id": prompt["id"],
                "prompt_caption": prompt.get("caption"),
                "option_index": index,
                "option": prompt["options"][index] if isinstance(index, int) and 0 <= index < len(prompt["options"]) else None,
                "input_receipt": receipt,
                "revision": revision,
                "choice_elapsed_s": round(max(0.0, elapsed_seconds), 6),
                "timing_source": mode,
                "engine_outcome": "PENDING" if receipt else "NOT_SUBMITTED",
            }
            self.inputs.append(entry)
            return entry

    def error(self, kind, public_reason, prompt_id=None):
        with self._lock:
            self.errors.append({"at": utc_now(), "kind": kind,
                                "reason": public_reason, "prompt_id": prompt_id})

    def resolve_pending(self, result):
        with self._lock:
            for item in reversed(self.inputs):
                if item["engine_outcome"] == "PENDING":
                    item["engine_outcome"] = result
                    return

    def finalize(self, outcome, game=None, reason=None, terminal=None):
        """Idempotent, atomic replacement with a same-directory temporary file."""
        if outcome not in OUTCOMES:
            raise ValueError("unknown termination type")
        with self._lock:
            if self.saved:
                return self.path
            self.outcome = outcome
            if self.finished_at is None:
                self.finished_at = utc_now()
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
                "actual_human_participants": "NOT VERIFIED",
                "time_measurement": "server monotonic prompt exposure to HTTP receipt; includes network/render delay; not validated human thinking time",
                "inputs": list(self.inputs), "errors": list(self.errors),
                "record_completeness": "FULL_END" if outcome in ("NORMAL","MILITARY") else "PARTIAL_TERMINATION",
                "game_state": game.snap() if game else None,
                "events": list(game.events) if game else [],
                "state_sha256": digest(game.snap()) if game else None,
                "event_sha256": digest(game.events) if game else None,
                "terminal_input_sha256": digest(terminal.inputs) if terminal else None,
                "operator_only_seed": self.seed,
            }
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
