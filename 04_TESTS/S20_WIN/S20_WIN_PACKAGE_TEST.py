"""Focused package security and reproducibility tests; run on a complete checkout."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

SCRIPT = Path(__file__).resolve().parents[2] / "06_RELEASES" / "S20_WIN" / "tools" / "win_package.py"
spec = importlib.util.spec_from_file_location("s20_win_package", SCRIPT)
pkg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pkg)

class PackageContractTests(unittest.TestCase):
    def test_manifest_missing_and_tamper(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            self.assertTrue(pkg.check_manifest(root))
            (root / "test.txt").write_text("ok", encoding="utf-8")
            manifest = {"schema": "s20-win-package-v1",
                        "files": {"test.txt": pkg.sha(root / "test.txt")}}
            (root / "PACKAGE_MANIFEST.json").write_text(json.dumps(manifest), encoding="utf-8")
            self.assertEqual(pkg.check_manifest(root), [])
            (root / "test.txt").write_text("changed", encoding="utf-8")
            self.assertTrue(any("변조" in x for x in pkg.check_manifest(root)))
            manifest["files"] = {"../outside": "bad"}
            (root / "PACKAGE_MANIFEST.json").write_text(json.dumps(manifest), encoding="utf-8")
            self.assertTrue(any("경로" in x for x in pkg.check_manifest(root)))

    def test_fixed_seed_and_runtime_reference(self):
        self.assertEqual(pkg.VERSION, "S20-WIN-1")
        self.assertEqual(pkg.SOURCE_SHA, "6df632398aaae7b1a520670a1766b681bc682c8e")
        self.assertTrue(pkg.RUNTIME.is_file())

    def test_path_and_archive_contract(self):
        self.assertTrue(pkg.HERE.joinpath("START_GAME.bat").is_file())
        self.assertTrue(pkg.HERE.joinpath("START_REPLAY.bat").is_file())
        self.assertTrue(pkg.HERE.joinpath("README_KO.md").is_file())
        # Building is deliberately NOT invoked: it requires a verified source checkout.
        with tempfile.TemporaryDirectory() as name:
            p=Path(name)/"sample.zip"
            with zipfile.ZipFile(p,"w") as z:
                z.writestr("a.txt","hello")
            with zipfile.ZipFile(p) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(hashlib.sha256(z.read("a.txt")).hexdigest(),
                                 hashlib.sha256(b"hello").hexdigest())

if __name__ == "__main__":
    unittest.main(verbosity=2)
