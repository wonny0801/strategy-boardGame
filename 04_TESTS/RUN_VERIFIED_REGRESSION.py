#!/usr/bin/env python3
"""Run S13 and S13B exact regression in an isolated staging directory.

From repository root:
    python 04_TESTS/RUN_VERIFIED_REGRESSION.py

Optional:
    python 04_TESTS/RUN_VERIFIED_REGRESSION.py --output /tmp/boardgame-replay

The checked-in reference files are never overwritten.
"""
from __future__ import annotations
import argparse
import collections
import csv
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
FILES = {
    "S13_COMPLETE_RULE_ENGINE.py": "03_ENGINE/S13_COMPLETE_RULE_ENGINE.py",
    "S13B_COMPLETE_RULE_ENGINE.py": "03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py",
    "S13_ENGINE_REGRESSION_TESTS.py": "04_TESTS/S13_ENGINE_REGRESSION_TESTS.py",
    "S13B_INDEPENDENT_REGRESSION.py": "04_TESTS/S13B_INDEPENDENT_REGRESSION.py",
    "S12_EXECUTABLE_TEST_HARNESS.py": "04_TESTS/S12_EXECUTABLE_TEST_HARNESS.py",
    "S12_CASE_RESULTS_WITH_ORACLES.csv": "04_TESTS/S12_CASE_RESULTS_WITH_ORACLES.csv",
    "MASTER_HANDOFF_DEC165_2026-11-18_S13_UPDATED.md": "06_ARCHIVE/HISTORICAL_MASTERS/MASTER_HANDOFF_DEC165_S13_UPDATED.md",
    "DEC165_MARKET_TAKEOVER_TRIAL_V0_1.md": "02_TRIAL_PROFILES/S13/DEC165_MARKET_TAKEOVER_TRIAL_V0_1.md",
}
ALIASES = {
    "S12_EXECUTABLE_TEST_HARNESS(2).py": "S12_EXECUTABLE_TEST_HARNESS.py",
    "S12_CASE_RESULTS_WITH_ORACLES(2).csv": "S12_CASE_RESULTS_WITH_ORACLES.csv",
    "MASTER_HANDOFF_DEC165_2026-11-18.md": "MASTER_HANDOFF_DEC165_2026-11-18_S13_UPDATED.md",
    "DEC165_MARKET_TAKEOVER_TRIAL_V0_1(1).md": "DEC165_MARKET_TAKEOVER_TRIAL_V0_1.md",
}
EXPECTED = ROOT / "04_TESTS" / "S13B_VERIFICATION_RECORD.json"
REFERENCE_S13 = ROOT / "04_TESTS" / "S13_CASE_RESULTS.csv"
REFERENCE_S13B = ROOT / "04_TESTS" / "S13B_CASE_RESULTS.csv"


def filehash(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def case_statuses(path: pathlib.Path) -> dict[str, str]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return {r["case_id"]: r["status"] for r in csv.DictReader(stream)}


def execute(destination: pathlib.Path) -> dict:
    destination.mkdir(parents=True, exist_ok=True)
    for target, source in FILES.items():
        path = ROOT / source
        if not path.is_file():
            raise FileNotFoundError(f"Missing repository dependency: {source}")
        shutil.copy2(path, destination / target)
    for alias, target in ALIASES.items():
        shutil.copy2(destination / target, destination / alias)

    commands = []
    for filename in ("S13_ENGINE_REGRESSION_TESTS.py", "S13B_INDEPENDENT_REGRESSION.py"):
        run = subprocess.run(
            [sys.executable, filename],
            cwd=destination,
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
        commands.append({"script": filename, "exit_code": run.returncode, "stdout_tail": run.stdout[-2500:], "stderr_tail": run.stderr[-2500:]})
        if run.returncode != 0:
            raise RuntimeError(f"{filename} exited {run.returncode}: {run.stderr[-1500:]}")

    actual_s13 = case_statuses(destination / "S13_CASE_RESULTS.csv")
    actual_s13b = case_statuses(destination / "S13B_CASE_RESULTS.csv")
    expected_s13 = case_statuses(REFERENCE_S13)
    expected_s13b = case_statuses(REFERENCE_S13B)

    statuses = {
        "S13": dict(collections.Counter(actual_s13.values())),
        "S13B": dict(collections.Counter(actual_s13b.values())),
    }
    verified = json.loads(EXPECTED.read_text(encoding="utf-8"))
    current_hashes = {
        "S13_CASE_RESULTS.csv": filehash(destination / "S13_CASE_RESULTS.csv"),
        "S13_ACTUAL_EVENT_LOG.jsonl": filehash(destination / "S13_ACTUAL_EVENT_LOG.jsonl"),
        "S13B_CASE_RESULTS.csv": filehash(destination / "S13B_CASE_RESULTS.csv"),
        "S13B_EVENT_LOG.jsonl": filehash(destination / "S13B_EVENT_LOG.jsonl"),
    }
    reference_hashes = verified["sources_reproduction_sha256"]
    status_match = actual_s13 == expected_s13 and actual_s13b == expected_s13b
    hash_match = all(current_hashes[k] == reference_hashes[k] for k in current_hashes)
    passed = (
        status_match
        and hash_match
        and statuses == {"S13": {"PASS": 95}, "S13B": {"PASS": 77, "SKIP": 2, "BLOCKED": 1}}
    )
    result = {
        "status": "PASS" if passed else "FAIL",
        "statuses": statuses,
        "case_id_and_status_equal": status_match,
        "all_four_original_sha256_equal": hash_match,
        "hashes": current_hashes,
        "commands": commands,
        "scope": "S13 95 + S13B 80 cases, not AI/human/balance validation",
    }
    (destination / "REPLAY_VERIFICATION.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    if not passed:
        raise AssertionError("Regression mismatch; see REPLAY_VERIFICATION.json")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=None, help="Optional output directory; default is a temporary isolated directory")
    opts = parser.parse_args()
    if opts.output:
        result = execute(pathlib.Path(opts.output).resolve())
    else:
        with tempfile.TemporaryDirectory(prefix="boardgame-s13b-") as tmp:
            result = execute(pathlib.Path(tmp))
    print(json.dumps({k: result[k] for k in ("status", "statuses", "case_id_and_status_equal", "all_four_original_sha256_equal")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
