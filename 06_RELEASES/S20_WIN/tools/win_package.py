"""Build and run the S20 Windows playtest package with Python's standard library."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
from queue import Empty, Queue
import re
import secrets
import signal
import subprocess
import sys
import tempfile
from threading import Thread
import urllib.request
import webbrowser
import zipfile

SOURCE_SHA = "6df632398aaae7b1a520670a1766b681bc682c8e"
VERSION = "S20-WIN-1-R1"
SCHEMA = "s20-win-package-v2"
REPOSITORY = "wonny0801/strategy-boardGame"
S17 = "03_ENGINE/S17_S16_INTEGRATED_ENGINE.py"
S17_SHA = "56398e94cace2aae479176fa482fcbf9226f1596f885b4516997971dfaae8cd1"
LAUNCHER = Path(__file__).resolve()
HERE = LAUNCHER.parents[1]
ROOT = HERE if (HERE / "03_ENGINE").is_dir() else LAUNCHER.parents[3]
MANIFEST = "PACKAGE_MANIFEST.json"
RUNTIME = ROOT / "03_ENGINE" / "S20_WEB_SERVER.py"
READY_TIMEOUT = 15
STOP_TIMEOUT = 16
RELEASE = "06_RELEASES/S20_WIN/"
PACKAGE_FILES = (
    "CHECK_ENVIRONMENT.bat", "README_KO.md", "START_GAME.bat",
    "START_REPLAY.bat", "STOP_GAME.bat", "VERIFY_RECORD.bat",
    "tools/win_package.py", "tools/verify_record.py",
)
RUNTIME_FILES = (
    "03_ENGINE/S13B_COMPLETE_RULE_ENGINE.py",
    "03_ENGINE/S14_AI_COMPETITION_ENGINE.py",
    S17,
    "03_ENGINE/S19_HUMAN_CLI.py",
    "03_ENGINE/S19_HUMAN_ENGINE_ADAPTER.py",
    "03_ENGINE/S20_AI_CONTROLLERS.py",
    "03_ENGINE/S20_AI_POLICY_BRIDGE.py",
    "03_ENGINE/S20_AI_PROMPT_ROUTER.py",
    "03_ENGINE/S20_PLAYTEST_RECORDS.py",
    "03_ENGINE/S20_RESULT_RESOLVER.py",
    "03_ENGINE/S20_WEB_SERVER.py",
    "03_ENGINE/agents/S14_AGENTS.py",
    "03_ENGINE/s20_ui/app.js",
    "03_ENGINE/s20_ui/index.html",
    "03_ENGINE/s20_ui/style.css",
    "02_TRIAL_PROFILES/S8/TRIAL_NUMERIC_BASELINE_V0_1.md",
    "02_TRIAL_PROFILES/S9/SHARED_TECH_CARD_CATALOG_TRIAL_V0_1.md",
    "02_TRIAL_PROFILES/S10/NATION_ASYMMETRY_TRIAL_CATALOG_V0_1.md",
    "02_TRIAL_PROFILES/S10/OBJECTIVE_AND_ULTIMATE_TRIAL_CATALOG_V0_1.md",
    "02_TRIAL_PROFILES/S11/S11_TRIAL_OVERLAY_FINAL.md",
    "02_TRIAL_PROFILES/S13/DEC165_MARKET_TAKEOVER_TRIAL_V0_1.md",
)
GIT_PATHS = {**{name: name for name in RUNTIME_FILES},
             **{name: RELEASE + name for name in PACKAGE_FILES}}


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def unique_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError("중복 JSON 항목")
        fields[key] = value
    return fields


def regular_file(root, name):
    # Names here are from the fixed inventory. Reject links and Windows junctions
    # in every component, even when the resolved target is inside the package.
    path = root
    for part in name.split("/"):
        path /= part
        attributes = getattr(path.lstat(), "st_file_attributes", 0)
        if path.is_symlink() or attributes & 0x400:
            raise ValueError("허용되지 않는 링크: " + name)
    if not path.is_file():
        raise ValueError("일반 파일이 아닙니다: " + name)
    return path


def check_manifest(root):
    try:
        path = regular_file(root, MANIFEST)
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
        expected = dict(schema=SCHEMA, version=VERSION, repository=REPOSITORY,
                        approved_base_main=SOURCE_SHA, python="3.11")
        if not isinstance(data, dict) or data.keys() != expected.keys() | {
            "source_commit", "source_tree", "files"
        } or any(data[key] != value for key, value in expected.items()):
            raise ValueError("무결성 목록 형식 또는 버전 오류")
        for key in ("source_commit", "source_tree"):
            if not isinstance(data[key], str) or not re.fullmatch("[0-9a-f]{40}", data[key]):
                raise ValueError("Git 원본 식별자 형식 오류")
        files = data["files"]
        if not isinstance(files, dict) or files.keys() != GIT_PATHS.keys():
            raise ValueError("무결성 목록의 필수 파일 누락 또는 허용되지 않는 경로")
        if files[S17] != S17_SHA:
            raise ValueError("보호 S17 원본 SHA256 불일치")
        for name, digest in sorted(files.items()):
            if not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
                raise ValueError("SHA256 형식 오류: " + name)
            try:
                member = regular_file(root, name)
            except FileNotFoundError:
                raise ValueError("파일 누락: " + name) from None
            if sha(member) != digest:
                raise ValueError("파일 변조 또는 손상: " + name)
    except FileNotFoundError:
        return ["패키지 무결성 목록이 없습니다."]
    except OSError:
        return ["패키지 파일을 읽을 수 없습니다."]
    except (ValueError, TypeError) as exc:
        return [str(exc)]
    return []


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT, timeout=20)


def build(dest, source="HEAD"):
    """Read allowlisted regular Git blobs, independent of the worktree."""
    commit = git("rev-parse", "--verify", "--end-of-options", source + "^{commit}").decode().strip()
    git("merge-base", "--is-ancestor", SOURCE_SHA, commit)
    tree = git("rev-parse", commit + "^{tree}").decode().strip()
    approved_entries = set(git("ls-tree", "-rz", SOURCE_SHA, "--", *RUNTIME_FILES).split(b"\0"))
    entries = {}
    for entry in git("ls-tree", "-rz", commit, "--", *GIT_PATHS.values()).split(b"\0"):
        if entry:
            metadata, name = entry.split(b"\t", 1)
            entries[name.decode()] = (metadata.split(), entry)
    payloads = {}
    for name, path in GIT_PATHS.items():
        metadata, entry = entries.get(path, ((), None))
        if len(metadata) != 3 or metadata[0] not in (b"100644", b"100755") or metadata[1] != b"blob":
            raise ValueError("빌드 원본에 일반 추적 파일이 없습니다: " + path)
        if name in RUNTIME_FILES and entry not in approved_entries:
            raise ValueError("승인된 런타임 원본과 다릅니다: " + path)
        payloads[name] = git("cat-file", "blob", metadata[2].decode())

    files = {name: hashlib.sha256(value).hexdigest() for name, value in payloads.items()}
    if files[S17] != S17_SHA:
        raise ValueError("보호 S17 원본 SHA256 불일치")
    data = dict(schema=SCHEMA, version=VERSION, repository=REPOSITORY, python="3.11",
                approved_base_main=SOURCE_SHA, source_commit=commit, source_tree=tree, files=files)
    payloads[MANIFEST] = (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    archive = Path(dest).resolve()
    archive.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=archive.parent, suffix=".tmp", delete=False) as handle:
        temp = Path(handle.name)
    try:
        with zipfile.ZipFile(temp, "w") as output:
            for name, value in sorted(payloads.items()):
                info = zipfile.ZipInfo(name, (2026, 11, 26, 0, 0, 0))
                output.writestr(info, value, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        with zipfile.ZipFile(temp) as output:
            if output.testzip() or output.namelist() != sorted(payloads):
                raise ValueError("ZIP CRC 또는 파일 목록 오류")
            for name, digest in files.items():
                if hashlib.sha256(output.read(name)).hexdigest() != digest:
                    raise ValueError("ZIP SHA256 오류: " + name)
        temp.replace(archive)
    finally:
        temp.unlink(missing_ok=True)
    print("ZIP", archive.name, "SHA256", sha(archive), "파일", len(payloads))
    return 0


def record_dir():
    if os.name == "nt":
        app = os.getenv("LOCALAPPDATA")
        if not app:
            raise ValueError("LOCALAPPDATA가 없습니다. Windows 사용자 환경을 확인하세요.")
        return Path(app) / "StrategyBoardGame" / "private-records"
    return Path.home() / ".local" / "state" / "StrategyBoardGame" / "private-records"


def diagnose(folder):
    errors = check_manifest(ROOT)
    if sys.version_info[:2] != (3, 11):
        errors.append("Python 3.11이 필요합니다.")
    try:
        folder.mkdir(parents=True, exist_ok=True, mode=0o700)
        with tempfile.TemporaryFile(dir=folder):
            pass
    except OSError:
        errors.append("개인 기록 폴더에 쓸 수 없습니다.")
    return errors


def load_engine():
    sys.path.insert(0, str(RUNTIME.parent))


def child_server(seed, folder):
    """Own the listener and accept stop only through the parent's private pipe."""
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    load_engine()
    from S20_WEB_SERVER import Session, make_server

    session = Session(seed, folder)
    with make_server(session, 0) as server:
        def stop_on_eof():
            sys.stdin.buffer.read()
            server.shutdown()

        Thread(target=stop_on_eof, daemon=True).start()
        print(server.server_port, flush=True)
        try:
            server.serve_forever()
        finally:
            session.abort("operator stopped the local server")
        if session.status != "menu" and not session.record.saved:
            print("[실패] 경기 기록 저장을 확인하지 못했습니다.", file=sys.stderr)
            return 5
    return 0


def check_http(proc, url):
    if proc.poll() is not None:
        raise RuntimeError("게임 서버가 시작 중 종료되었습니다.")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    index = RUNTIME.parent / "s20_ui" / "index.html"
    with opener.open(url, timeout=2) as response:
        if response.status != 200 or response.read(index.stat().st_size + 1) != index.read_bytes():
            raise RuntimeError("게임 메뉴 응답이 패키지와 일치하지 않습니다.")


@contextmanager
def ignore_interrupt():
    old_handler = signal.signal(signal.SIGINT, signal.SIG_IGN)
    try:
        yield
    finally:
        signal.signal(signal.SIGINT, old_handler)


def stop_server(proc, ready):
    with ignore_interrupt():
        proc.stdin.close()
        try:
            return proc.wait(timeout=STOP_TIMEOUT if ready else 3)
        except subprocess.TimeoutExpired:
            if ready:
                print("[실패] 안전 종료가 확인되지 않았습니다. 서버 PID", proc.pid)
                return 5
            # No listener was published and no game was handed to an operator.
            proc.kill()
            proc.wait(timeout=3)
            return 4


def serve(seed, folder, open_browser=True):
    errors = diagnose(folder)
    if errors:
        for message in errors:
            print("[실패]", message)
        return 2

    command = [sys.executable, "-I", "-B", "-u", str(LAUNCHER), "_server",
               "--seed", str(seed), "--record-dir", str(folder.resolve())]
    creation_flags = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    with ignore_interrupt():
        proc = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, text=True, creationflags=creation_flags)
    ready_queue = Queue()
    reader = Thread(target=lambda: ready_queue.put(proc.stdout.readline()), daemon=True)
    ready = False
    result = 0
    try:
        reader.start()
        line = ready_queue.get(timeout=READY_TIMEOUT).strip()
        if not line.isascii() or not line.isdecimal() or not 1 <= int(line) <= 65535:
            raise RuntimeError("자식 게임 서버가 포트를 보고하지 못했습니다.")
        ready = True
        url = f"http://127.0.0.1:{line}/"
        check_http(proc, url)
        print("[준비 완료]", url, flush=True)
        print("[안내] 종료하려면 이 창에서 Ctrl+C를 누르고 저장 결과를 기다리세요.", flush=True)
        if open_browser and not webbrowser.open(url):
            raise RuntimeError("기본 브라우저를 열 수 없습니다. README_KO.md를 확인하세요.")
        # Poll in Python so Ctrl+C is dispatched promptly on Windows.
        while proc.poll() is None:
            try:
                proc.wait(timeout=0.25)
            except subprocess.TimeoutExpired:
                pass
        result = proc.returncode
    except KeyboardInterrupt:
        print("\n[정보] 기록 저장 및 서버 종료를 기다립니다.", flush=True)
    except Empty:
        print("[실패] 게임 서버 준비 시간이 초과되었습니다.", file=sys.stderr)
        result = 4
    except (OSError, RuntimeError, webbrowser.Error) as exc:
        print("[실패]", exc, file=sys.stderr)
        result = 3
    finally:
        stopped = stop_server(proc, ready)
        if proc.poll() is not None:
            reader.join(timeout=1)
            if not reader.is_alive():
                proc.stdout.close()
    if result == 0 and stopped == 0:
        print("[정상] 게임 서버가 종료되었습니다.", flush=True)
    return result or stopped


def main():
    # Under -I Python drops the script directory from the import path.
    sys.path.insert(0, str(LAUNCHER.parent))
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("check", "start", "replay", "verify-record", "build", "_server"))
    parser.add_argument("--seed", type=int, default=19001)
    parser.add_argument("--output", default="StrategyBoardGame_S20-WIN-1-R1_Test.zip")
    parser.add_argument("--source", default="HEAD")
    parser.add_argument("--record", type=Path)
    parser.add_argument("--replayed-prefix-events", type=int, default=0,
                        help="Count of pre-session events in an independently replayed military fixture")
    parser.add_argument("--record-dir", type=Path)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if args.command == "build":
        return build(args.output, args.source)
    if args.command == "verify-record":
        if args.record is None:
            parser.error("verify-record requires --record")
        load_engine()
        from verify_record import report
        result = report(args.record, replayed_prefix=args.replayed_prefix_events)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0 if result["integrity"] == "PASS" else 2
    folder = args.record_dir or record_dir()
    if args.command == "_server":
        return child_server(args.seed, folder)
    if args.command == "check":
        errors = diagnose(folder)
        for message in errors:
            print("[실패]", message)
        if not errors:
            provenance = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
            print(json.dumps(dict(version=VERSION, python=sys.version.split()[0],
                                  platform=sys.platform, source=provenance["source_commit"],
                                  environment="PASS")))
        return 2 if errors else 0
    return serve(secrets.randbits(63) if args.command == "start" else args.seed,
                 folder, not args.no_browser)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print("[실패]", exc, file=sys.stderr)
        sys.exit(2)
