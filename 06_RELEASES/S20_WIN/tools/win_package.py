"""S20-WIN-1 Windows playtest launcher and reproducible ZIP builder (stdlib only)."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
import zipfile

SOURCE_SHA = "6df632398aaae7b1a520670a1766b681bc682c8e"
VERSION = "S20-WIN-1"
ROOT = Path(__file__).resolve().parents[3]
RUNTIME = ROOT / "03_ENGINE" / "S20_WEB_SERVER.py"
HERE = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "PACKAGE_MANIFEST.json"

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()

def included(root):
    """Explicit runtime trees; exclude caches and user records."""
    candidates = sorted((root / "03_ENGINE").rglob("*.py"))
    candidates += sorted((root / "03_ENGINE" / "s20_ui").rglob("*"))
    # Engine may refer to trial tables via relative paths.
    candidates += sorted((root / "02_TRIAL_PROFILES").rglob("*"))
    return sorted({p.relative_to(root).as_posix(): p for p in candidates
                   if p.is_file() and not any(x in p.parts for x in
                   (".git", "__pycache__", ".venv", "s20-private-records"))}.items())

def check_manifest(root):
    manifest = root / "PACKAGE_MANIFEST.json"
    if not manifest.is_file():
        return ["패키지 무결성 목록(PACKAGE_MANIFEST.json)이 없습니다."]
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        return ["무결성 목록을 열 수 없습니다: " + str(e)]
    problems = []
    for name, digest in data.get("files", {}).items():
        p = root / name
        if not p.resolve().is_relative_to(root.resolve()):
            problems.append("허용되지 않는 파일 경로: " + name)
        elif not p.is_file():
            problems.append("파일 누락: " + name)
        elif sha(p) != digest:
            problems.append("파일 변조 또는 손상: " + name)
    if not data.get("files"):
        problems.append("무결성 검사 대상이 비어 있습니다.")
    return problems

def python_ok():
    return sys.version_info[:2] == (3, 11)

def record_dir():
    app = os.getenv("LOCALAPPDATA")
    if not app:
        raise RuntimeError("LOCALAPPDATA가 없습니다. Windows 사용자 환경을 확인하세요.")
    return Path(app) / "StrategyBoardGame" / "private-records"

def diagnose():
    errors, warnings = [], []
    if os.name != "nt":
        errors.append("Windows 실행 환경이 아닙니다.")
    if not python_ok():
        errors.append("Python 3.11이 필요합니다. 현재: " + sys.version.split()[0])
    for path in [RUNTIME, ROOT / "03_ENGINE" / "s20_ui" / "index.html",
                 ROOT / "03_ENGINE" / "S20_AI_CONTROLLERS.py"]:
        if not path.is_file():
            errors.append("필수 파일 누락: " + str(path.relative_to(ROOT)))
    errors.extend(check_manifest(ROOT))
    try:
        folder = record_dir()
        folder.mkdir(parents=True, exist_ok=True)
        probe = folder / (".write-probe-" + secrets.token_hex(6))
        with probe.open("x", encoding="utf-8") as f:
            f.write("ok")
        probe.unlink()
    except (OSError, RuntimeError) as e:
        errors.append("개인 기록 폴더에 쓸 수 없습니다: " + str(e))
    try:
        webbrowser.get()
    except webbrowser.Error:
        warnings.append("기본 브라우저를 확인하지 못했습니다.")
    return errors, warnings

def available_port():
    # Never terminate a process that owns a port. Binding here is only a probe;
    # the child server owns its subsequent actual bind.
    for port in range(8765, 8795):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
            except OSError:
                continue
            return port
    raise RuntimeError("사용 가능한 로컬 포트가 없습니다(8765~8794).")

def serve(seed):
    errors, warnings = diagnose()
    for msg in warnings:
        print("[주의]", msg)
    if errors:
        for msg in errors:
            print("[실패]", msg)
        return 2
    port = available_port()
    url = "http://127.0.0.1:%d/" % port
    # No shell, no network-exposed bind, no global PATH changes.
    command = [sys.executable, "-u", str(RUNTIME), "--port", str(port),
               "--seed", str(seed), "--record-dir", str(record_dir())]
    print("[정보] 게임 서버를 실행합니다. 종료 시 이 창에서 Ctrl+C를 누르세요.")
    print("[정보] 운영자 기록:", record_dir())
    proc = subprocess.Popen(command, cwd=str(ROOT / "03_ENGINE"))
    ready = False
    try:
        for _ in range(80):
            if proc.poll() is not None:
                print("[실패] 서버가 종료되었습니다. 코드:", proc.returncode)
                return 3
            try:
                req = urllib.request.Request(url, headers={"Host": "127.0.0.1:%d" % port})
                with urllib.request.urlopen(req, timeout=0.3) as response:
                    if response.status == 200:
                        ready = True
                        break
            except (OSError, urllib.error.URLError):
                time.sleep(0.15)
        if not ready:
            print("[실패] 서버 응답 제한 시간을 초과했습니다. 다른 프로그램은 종료하지 않습니다.")
            print("[안내] 이 창에서 Ctrl+C를 눌러 서버를 안전하게 중단하세요.")
            return 4
        print("[준비 완료] 브라우저:", url)
        if not webbrowser.open(url):
            print("[주의] 자동으로 열지 못했습니다. 위 주소를 브라우저에 입력하세요.")
        print("[종료] 정상/군사 승리는 게임 안에서 처리됩니다. 운영자 중단은 Ctrl+C.")
        return proc.wait()
    except KeyboardInterrupt:
        # Same-console Ctrl+C reaches the Python web server. Its existing
        # KeyboardInterrupt/finally path writes ABORTED record before exit.
        print("\n[정보] 게임 서버의 안전한 기록 저장 및 종료를 기다립니다.")
        try:
            return proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            print("[주의] 안전한 종료가 확인되지 않았습니다. 강제 종료하지 않습니다.")
            return 5

def build(dest):
    """Requires a complete, verified checkout. No GitHub download or auto-install."""
    if not RUNTIME.exists():
        raise RuntimeError("승인된 저장소 루트에서 실행해야 합니다.")
    # When Git metadata exists, fail closed on an unexpected checkout.
    if (ROOT / ".git").exists():
        completed = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                   capture_output=True, text=True, timeout=10)
        if completed.returncode != 0:
            raise RuntimeError("현재 Git HEAD를 확인할 수 없습니다.")
        parent = subprocess.run(["git", "merge-base", "--is-ancestor", SOURCE_SHA, "HEAD"],
                                cwd=ROOT, capture_output=True, timeout=10)
        if parent.returncode != 0:
            raise RuntimeError("승인 기준 main이 현재 HEAD의 조상이 아닙니다.")
    paths = dict(included(ROOT))
    for p in sorted(HERE.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            paths[p.relative_to(ROOT).as_posix()] = p
    if not paths:
        raise RuntimeError("패키지 파일 없음")
    manifest = {"schema": "s20-win-package-v1", "version": VERSION,
                "repository": "wonny0801/strategy-boardGame",
                "approved_base_main": SOURCE_SHA,
                "source_commit": completed.stdout.strip() if (ROOT / ".git").exists() else "unverified-source-copy",
                "python": "3.11", "files": {n: sha(p) for n,p in sorted(paths.items())}}
    archive = Path(dest).resolve()
    archive.parent.mkdir(parents=True, exist_ok=True)
    # Fixed timestamps/order yield reproducible compressed bytes on same Python/zlib.
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, path in sorted(paths.items()):
            info = zipfile.ZipInfo(name, (2026, 11, 26, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        info = zipfile.ZipInfo("PACKAGE_MANIFEST.json", (2026, 11, 26, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2).encode("utf-8"))
    with zipfile.ZipFile(archive) as z:
        bad = z.testzip()
        if bad:
            raise RuntimeError("ZIP CRC 실패: " + bad)
        for name, digest in manifest["files"].items():
            if hashlib.sha256(z.read(name)).hexdigest() != digest:
                raise RuntimeError("ZIP SHA256 실패: " + name)
    print("ZIP:", archive, "SHA256:", sha(archive), "파일:", len(paths))
    return 0

def main():
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=("check", "start", "replay", "verify", "build"))
    p.add_argument("--seed", type=int, default=19001)
    p.add_argument("--output", default=str(ROOT / "S20-WIN-1.zip"))
    a = p.parse_args()
    if a.command == "build":
        return build(a.output)
    if a.command in ("check", "verify"):
        errors, warnings = diagnose()
        for msg in warnings:
            print("[주의]", msg)
        for msg in errors:
            print("[실패]", msg)
        if not errors:
            print("[정상] 패키지 무결성 및 실행 환경 검사 완료 (게임 동작 시험은 별도).")
        return 2 if errors else 0
    if a.command == "start":
        return serve(secrets.randbits(63))
    return serve(a.seed)

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError) as exc:
        print("[실패]", exc, file=sys.stderr)
        sys.exit(2)
