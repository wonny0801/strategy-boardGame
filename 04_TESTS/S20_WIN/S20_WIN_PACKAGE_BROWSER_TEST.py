"""Run the existing Chromium oracles against modules and assets from a built ZIP."""
import argparse
import importlib
import json
from contextlib import nullcontext
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Thread
from unittest.mock import patch
import zipfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("case", choices=("normal", "military"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--chromium", default=None)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[2]
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="S20 Chromium ") as tmp:
        root = Path(tmp) / "압축 해제"
        records = Path(tmp) / "private"
        with zipfile.ZipFile(args.archive) as archive:
            if archive.testzip():
                raise ValueError("invalid package ZIP")
            archive.extractall(root)
        sys.path[:0] = [str(root / "03_ENGINE"), str(repo / "04_TESTS/S20_AI"),
                        str(repo / "04_TESTS/S20_UI"), str(repo / "04_TESTS/S19")]
        from playwright.sync_api import expect, sync_playwright
        from S20_AI_BROWSER_TEST import normal, military
        from S20_WEB_SERVER import Session, make_server
        import S20_AI_BROWSER_TEST as browser_oracle

        for name in ("S20_WEB_SERVER", "S17_S16_INTEGRATED_ENGINE", "S19_HUMAN_ENGINE_ADAPTER",
                     "S20_AI_POLICY_BRIDGE", "S20_PLAYTEST_RECORDS"):
            assert Path(importlib.import_module(name).__file__).is_relative_to(root), name
        launcher = root / "tools/win_package.py"
        cli = [sys.executable, "-I", "-B", str(launcher)]
        subprocess.run([*cli, "check", "--record-dir", str(records)], cwd=root, check=True)

        # The product uses the normal handler. The approved browser harness sets
        # TEST_AUTOMATION only for these scripted browser receipts.
        session = Session(19001 if args.case == "normal" else 18210, record_dir=records)
        prefix_count = []

        def observe_fixture():
            game, expected = original_fixture()
            prefix_count.append(len(game.events))
            return game, expected

        original_fixture = browser_oracle.military_fixture
        fixture_observer = (patch.object(browser_oracle, "military_fixture", observe_fixture)
                            if args.case == "military" else nullcontext())
        with make_server(session, 0, test_automation=True) as server, sync_playwright() as playwright, fixture_observer:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            browser = playwright.chromium.launch(executable_path=args.chromium)
            print("Chromium", browser.version, args.case, flush=True)
            page = browser.new_page(viewport={"width": 1920, "height": 1080})
            try:
                page.goto(f"http://127.0.0.1:{server.server_port}")
                expect(page.get_by_role("button", name="새 게임 시작")).to_be_visible()
                (normal if args.case == "normal" else military)(page, session, args.output)
            finally:
                session.abort()
                browser.close()
                server.shutdown()
                thread.join(5)
        record_files = list(records.glob("*.json"))
        assert len(record_files) == 1
        raw = record_files[0].read_bytes()
        assert session.record.finalize(session.record.outcome) == str(record_files[0])
        assert record_files[0].read_bytes() == raw
        prefix_flag = ["--replayed-prefix-events", str(prefix_count[0])] if prefix_count else []
        result = subprocess.run([*cli, "verify-record", "--record", str(record_files[0]), *prefix_flag],
                                cwd=root, capture_output=True, text=True)
        print(result.stdout.strip(), flush=True)
        assert result.returncode == 0, "record verifier rejected the browser record"
        record = json.loads(raw)
        if args.case == "normal":
            assert len(record["inputs"]) == 385 and len(record["events"]) == 323
            assert sum(i["input_source"] == "AI_POLICY" for i in record["inputs"]) == 306
        else:
            assert record["game_state"]["round"] == 5 and len(record["events"]) == 259
            assert record["game_state"]["U_destroyed"] == 18

        # Force an existing policy failure path, preserving the runtime source.
        if args.case == "normal":
            from S20_AI_POLICY_BRIDGE import BrowserPolicy
            from S20_AI_INTEGRATION_TEST import drive
            from S19_HUMAN_ENGINE_ADAPTER import S19HumanGame

            blocked = Session(19001, record_dir=records)
            with patch.object(BrowserPolicy, "propose", side_effect=RuntimeError("controlled test fault")):
                assert blocked.start(["N01"])
                assert drive(blocked)["outcome"] == "BLOCKED"
            subprocess.run([*cli, "verify-record", "--record", blocked.record.path],
                           cwd=root, check=True)
            engine_blocked = Session(19001, record_dir=records)
            with patch.object(S19HumanGame, "start_round", side_effect=RuntimeError("controlled engine fault")):
                assert engine_blocked.start(["N01"])
                assert drive(engine_blocked)["outcome"] == "BLOCKED"
            subprocess.run([*cli, "verify-record", "--record", engine_blocked.record.path],
                           cwd=root, check=True)


if __name__ == "__main__":
    main()
