"""Run the real ZIP builder and test the extracted product on Python 3.11."""
from contextlib import ExitStack
import hashlib
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
import os
from pathlib import Path
from queue import Queue
import signal
import socket
import subprocess
import sys
import tempfile
from threading import Thread
import time
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit
import zipfile

SCRIPT = Path(__file__).resolve().parents[2] / "06_RELEASES/S20_WIN/tools/win_package.py"
spec = importlib.util.spec_from_file_location("s20_win_package", SCRIPT)
pkg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pkg)


class PackageContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(prefix="S20 패키지 ")
        cls.addClassCleanup(temp.cleanup)
        cls.work = Path(temp.name)
        cls.zip = cls.work / "first.zip"
        pkg.build(cls.zip)
        second = cls.work / "second.zip"
        pkg.build(second, pkg.git("rev-parse", "HEAD").decode().strip())
        if pkg.sha(cls.zip) != pkg.sha(second):
            raise AssertionError("repeated build bytes differ")
        cls.root = cls.work / "압축 해제"
        with zipfile.ZipFile(cls.zip) as archive:
            archive.extractall(cls.root)
        cls.launcher = cls.root / "tools/win_package.py"

    def setUp(self):
        self.record_folder = self.work / self._testMethodName / "개인 기록"

    def test_archive_crc_exact_inventory_and_sha(self):
        with zipfile.ZipFile(self.zip) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.namelist(), sorted({pkg.MANIFEST} | pkg.GIT_PATHS.keys()))
            manifest = json.loads(archive.read(pkg.MANIFEST))
            self.assertEqual(manifest["source_commit"], pkg.git("rev-parse", "HEAD").decode().strip())
            for member, path in pkg.GIT_PATHS.items():
                payload = archive.read(member)
                self.assertEqual(hashlib.sha256(payload).hexdigest(), manifest["files"][member])
                self.assertEqual(payload, pkg.git("show", f'{manifest["source_commit"]}:{path}'))
        self.assertEqual(pkg.check_manifest(self.root), [])

    def test_uncommitted_and_untracked_files_do_not_enter_archive(self):
        with tempfile.TemporaryDirectory(dir=self.work) as tmp:
            # Run the real build against an independent checkout with deliberate
            # tracked and untracked changes. The expected commit is unchanged.
            dirty = Path(tmp) / "dirty"
            subprocess.run(["git", "clone", "-q", "--shared", str(pkg.ROOT), str(dirty)], check=True)
            (dirty / pkg.S17).write_text("modified", encoding="utf-8")
            (dirty / ".env").write_text("untracked package test", encoding="utf-8")
            (dirty / pkg.RELEASE / "tools/extra.py").write_text("untracked", encoding="utf-8")
            out = self.work / "dirty.zip"
            with patch.object(pkg, "ROOT", dirty):
                pkg.build(out)
            self.assertEqual(pkg.sha(self.zip), pkg.sha(out))
            subprocess.run(["git", "-C", str(dirty), "add", pkg.S17], check=True)
            subprocess.run(["git", "-C", str(dirty), "-c", "user.name=Package Test",
                            "-c", "user.email=package-test@example.invalid", "commit", "-qm", "tamper"],
                           check=True)
            with patch.object(pkg, "ROOT", dirty), self.assertRaisesRegex(ValueError, "런타임"):
                pkg.build(out)
            self.assertEqual(pkg.sha(self.zip), pkg.sha(out))

    def test_manifest_rejects_missing_and_tampered_members(self):
        member = self.root / pkg.S17
        payload = member.read_bytes()
        try:
            member.unlink()
            self.assertIn("누락", pkg.check_manifest(self.root)[0])
            member.write_bytes(b"changed")
            self.assertIn("변조", pkg.check_manifest(self.root)[0])
            if os.name == "posix":
                member.unlink()
                member.symlink_to(self.root / pkg.MANIFEST)
                self.assertIn("링크", pkg.check_manifest(self.root)[0])
        finally:
            member.unlink(missing_ok=True)
            member.write_bytes(payload)

    def test_manifest_schema_inventory_traversal_and_duplicates(self):
        path = self.root / pkg.MANIFEST
        original = path.read_text(encoding="utf-8")
        try:
            for bad_name in (None, "../outside.py", "/absolute.py", "C:/absolute.py", pkg.S17.lower()):
                with self.subTest(name=bad_name):
                    manifest = json.loads(original)
                    del manifest["files"][pkg.S17]
                    if bad_name:
                        manifest["files"][bad_name] = pkg.S17_SHA
                    path.write_text(json.dumps(manifest), encoding="utf-8")
                    self.assertTrue(pkg.check_manifest(self.root))
            for key, value in (("schema", "unsupported"), ("source_tree", "incorrect"), ("files", [])):
                manifest = json.loads(original)
                manifest[key] = value
                path.write_text(json.dumps(manifest), encoding="utf-8")
                self.assertTrue(pkg.check_manifest(self.root))
            path.write_text(original.replace('"files": {', '"files": {}, "files": {'), encoding="utf-8")
            self.assertIn("중복", pkg.check_manifest(self.root)[0])
        finally:
            path.write_text(original, encoding="utf-8")

    def command(self, *args):
        return [sys.executable, "-I", "-B", "-u", str(self.launcher),
                *args, "--record-dir", str(self.record_folder)]

    @staticmethod
    def request(port, path="/", data=None, headers=None):
        connection = HTTPConnection("127.0.0.1", port, timeout=3)
        try:
            connection.request("GET" if data is None else "POST", path,
                               None if data is None else json.dumps(data), headers or {})
            response = connection.getresponse()
            return response.status, response.read()
        finally:
            connection.close()

    def start(self, *args):
        process = subprocess.Popen(self.command(*args, "--no-browser"), cwd=self.work,
                                   env={**os.environ, "PYTHONPATH": str(pkg.ROOT / "03_ENGINE")},
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.addCleanup(self.reap, process)
        lines = Queue()

        def read_output():
            for line in process.stdout:
                lines.put(line)
            lines.put(None)

        Thread(target=read_output, daemon=True).start()
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            line = lines.get(timeout=max(0.1, deadline - time.monotonic()))
            if line is None:
                self.fail(f"launcher exited {process.poll()} before readiness")
            if line.startswith("[준비 완료]"):
                return process, urlsplit(line.split()[-1]).port
        self.fail("launcher did not announce readiness")

    @staticmethod
    def reap(process):
        if process.poll() is None:
            process.kill()
            process.wait(timeout=5)
        process.stdout.close()

    def verify_file(self, path, expected_exit=0):
        result = subprocess.run(self.command("verify-record", "--record", str(path)),
                                cwd=self.work, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, expected_exit, result.stderr or result.stdout)
        report = json.loads(result.stdout)
        self.assertNotIn("operator_only_seed", report)
        return report

    @unittest.skipUnless(os.name == "posix", "uses Linux SIGINT; Windows console is a separate gate")
    def test_isolated_service_dynamic_ports_human_input_abort_and_restart(self):
        self.assertEqual(subprocess.run(self.command("check"), cwd=self.work, timeout=10).returncode, 0)
        with socket.socket() as existing:
            try:
                existing.bind(("127.0.0.1", 8765))
                existing.listen()
            except OSError:
                pass  # A system process already owns the default port.
            first, port = self.start("replay")
            second, port2 = self.start("start")
            self.assertNotIn(port, (8765, port2))
            self.assertEqual(self.request(port, "/")[1], (self.root / "03_ENGINE/s20_ui/index.html").read_bytes())
            for asset in ("/style.css", "/app.js"):
                self.assertEqual(self.request(port, asset)[1],
                                 (self.root / "03_ENGINE/s20_ui" / asset[1:]).read_bytes())
            status, data = self.request(port, "/api/state")
            self.assertEqual(status, 200)
            menu = json.loads(data)
            token = {"X-Session-Token": menu["token"]}
            self.assertEqual(self.request(port, "/", headers={"Host": "invalid"})[0], 403)
            self.assertEqual(self.request(port, "/api/start", {}, {})[0], 403)
            self.assertEqual(self.request(port, "/api/start", {}, {**token, "Origin": "http://elsewhere"})[0], 403)
            self.assertEqual(self.request(port, "/api/start",
                                          {"mode": "SINGLE_PLAYER", "nation": "N01"}, token)[0], 200)
            prompt = self.human_prompt(port)
            self.assertEqual(prompt["actor"], "N01")
            self.assertEqual(self.request(port, "/api/choice", dict(prompt, index=0), token)[0], 200)
            self.human_prompt(port, previous=prompt["id"])
            first.send_signal(signal.SIGINT)
            self.assertEqual(first.wait(timeout=20), 0)
            records = list(self.record_folder.glob("*.json"))
            self.assertEqual(len(records), 1)
            payload = json.loads(records[0].read_text(encoding="utf-8"))
            self.assertEqual(payload["operator_only_seed"], 19001)
            receipt = next(e for e in payload["inputs"] if e["input_receipt"])
            self.assertEqual(receipt["input_source"], "HUMAN_UI")
            self.assertEqual(self.verify_file(records[0])["outcome"], "ABORTED")
            digest = pkg.sha(records[0])
            for key in ("state_sha256", "event_sha256", "ai_decision_sha256", "participants"):
                damaged = self.work / "damaged.json"
                altered = dict(payload)
                del altered[key]
                damaged.write_text(json.dumps(altered), encoding="utf-8")
                self.verify_file(damaged, 2)
            damaged.write_text("{", encoding="utf-8")
            self.verify_file(damaged, 2)
            for key, value in (("state_sha256", "0" * 64), ("event_sha256", "0" * 64),
                               ("ai_decision_sha256", "0" * 64)):
                damaged.write_text(json.dumps(dict(payload, **{key: value})), encoding="utf-8")
                self.verify_file(damaged, 2)
            payload["inputs"][0]["participant_id"] = "wrong-participant"
            damaged.write_text(json.dumps(payload), encoding="utf-8")
            self.verify_file(damaged, 2)
            self.assertEqual(self.request(port2)[0], 200)
            second.send_signal(signal.SIGINT)
            self.assertEqual(second.wait(timeout=20), 0)
            third, port3 = self.start("replay")
            self.assertEqual(self.request(port3)[0], 200)
            third.send_signal(signal.SIGINT)
            self.assertEqual(third.wait(timeout=20), 0)
            self.assertEqual(list(self.record_folder.glob("*.json")), records)
            self.assertEqual(pkg.sha(records[0]), digest)
            with self.assertRaises(OSError):
                self.request(port)

    @unittest.skipUnless(os.name == "posix", "uses Linux SIGINT")
    def test_other_http_200_and_all_legacy_ports_occupied(self):
        class OtherHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"other program")

            def log_message(self, *_):
                pass

        with ExitStack() as stack:
            other = None
            for port in range(8765, 8795):
                try:
                    server = ThreadingHTTPServer(("127.0.0.1", port), OtherHandler)
                except OSError:
                    continue  # This candidate already belongs to another process.
                stack.enter_context(server)
                if other is None:
                    other = server
            if other is None:
                other = stack.enter_context(ThreadingHTTPServer(("127.0.0.1", 0), OtherHandler))
            worker = Thread(target=other.serve_forever, daemon=True)
            worker.start()
            stack.callback(worker.join, 5)
            stack.callback(other.shutdown)
            process, actual_port = self.start("replay")
            self.assertNotIn(actual_port, range(8765, 8795))
            self.assertNotEqual(actual_port, other.server_port)
            self.assertEqual(self.request(other.server_port), (200, b"other program"))
            self.assertEqual(self.request(actual_port)[1],
                             (self.root / "03_ENGINE/s20_ui/index.html").read_bytes())
            process.send_signal(signal.SIGINT)
            self.assertEqual(process.wait(timeout=20), 0)
            self.assertEqual(self.request(other.server_port), (200, b"other program"))

    @unittest.skipUnless(os.name == "posix", "uses Linux SIGINT")
    def test_legacy_manual_records_and_independent_general_seeds(self):
        previous_records = set(self.record_folder.glob("*.json"))
        seeds = []
        for command in (("start",), ("start",), ("replay", "--seed", "27518")):
            process, port = self.start(*command)
            menu = json.loads(self.request(port, "/api/state")[1])
            token = {"X-Session-Token": menu["token"]}
            self.assertEqual(self.request(port, "/api/start", {"mode": "MANUAL"}, token)[0], 200)
            prompt = self.human_prompt(port)
            self.assertEqual(self.request(port, "/api/choice", dict(prompt, index=0), token)[0], 200)
            self.human_prompt(port, previous=prompt["id"])
            process.send_signal(signal.SIGINT)
            self.assertEqual(process.wait(timeout=20), 0)
            current_records = set(self.record_folder.glob("*.json"))
            record, = current_records - previous_records
            diagnosis = self.verify_file(record)
            self.assertEqual(diagnosis["schema"], "s20-ui-3-record-v2")
            self.assertEqual(diagnosis["outcome"], "ABORTED")
            seeds.append(json.loads(record.read_text(encoding="utf-8"))["operator_only_seed"])
            previous_records = current_records
        self.assertNotEqual(seeds[0], seeds[1])
        self.assertTrue(all(0 <= seed < 2**63 for seed in seeds[:2]))
        self.assertEqual(seeds[2], 27518)

    def human_prompt(self, port, previous=None):
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            view = json.loads(self.request(port, "/api/state")[1])
            prompt = view["choice"]
            if prompt and prompt["id"] != previous and prompt.get("controller") != "AI":
                return prompt
            time.sleep(0.03)
        self.fail("human prompt did not become available")

    @unittest.skipUnless(os.name == "posix", "process lifecycle instrumentation uses Linux")
    def test_startup_timeout_exit_and_browser_failure_cleanup(self):
        original = subprocess.Popen
        spawned = []

        def spawn(*args, **kwargs):
            process = original(*args, **kwargs)
            spawned.append(process)
            self.addCleanup(lambda: process.kill() if process.poll() is None else None)
            return process

        with patch.object(pkg, "LAUNCHER", self.launcher), patch.object(pkg, "ROOT", self.root), \
                patch.object(pkg, "RUNTIME", self.root / "03_ENGINE/S20_WEB_SERVER.py"), \
                patch.object(pkg.subprocess, "Popen", spawn), patch.object(pkg.webbrowser, "open", return_value=False):
            self.assertEqual(pkg.serve(19001, self.record_folder), 3)
            self.assertEqual(spawned[-1].poll(), 0)

            # Simulate a removed file after the integrity check and exercise
            # a real startup import failure in the extracted launcher child.
            bridge = self.root / "03_ENGINE/S20_AI_POLICY_BRIDGE.py"
            unavailable = bridge.with_suffix(".unavailable")
            bridge.rename(unavailable)
            try:
                with patch.object(pkg, "diagnose", return_value=[]):
                    self.assertEqual(pkg.serve(19001, self.record_folder, False), 3)
                self.assertNotEqual(spawned[-1].poll(), 0)
            finally:
                unavailable.rename(bridge)

            def start_paused(*args, **kwargs):
                process = spawn(*args, **kwargs)
                process.send_signal(signal.SIGSTOP)
                return process

            with patch.object(pkg.subprocess, "Popen", start_paused), patch.object(pkg, "READY_TIMEOUT", .15):
                self.assertEqual(pkg.serve(19001, self.record_folder, False), 4)
                self.assertEqual(spawned[-1].poll(), -signal.SIGKILL)



if __name__ == "__main__":
    unittest.main(verbosity=2)
