"""Offline checks of the replay guard and rational controls, without Lean."""

import subprocess
import sys
import unittest
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from unittest.mock import patch

import compare

DISPLAY = "certified radius=1/3 z=(1, (-1, 1)) l=(0, (-1, 0)) r=(0, (0, 0)) proposal=1/2 refuted"


class ComparisonTests(unittest.TestCase):
    def test_tampering(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            compare.snapshot(compare.ROOT, root)
            pilot = root / compare.PILOT
            for name in ("upstream.sha256", "compare.py"):
                copyfile(compare.ROOT / compare.PILOT / name, pilot / name)
            manifest = pilot / "upstream.sha256"
            for path in (manifest, root / "lean/lake-manifest.json",
                         root / "papers/sclit-2027/local.json",
                         root / "research/numspec-semantics/pipeline/check.py",
                         root / "research/numspec-semantics/Bridge.lean",
                         *(pilot / name for name in compare.ROUTES)):
                with self.subTest(path=path):
                    original = path.read_bytes()
                    path.write_bytes(original.partition(b"\n")[2] if path == manifest
                                     else b"raise SystemExit(42)\n" + original)
                    run = subprocess.run([sys.executable, "-I", "-B", "-S", pilot / "compare.py"],
                                         capture_output=True, text=True, env={"PATH": ""})
                    path.write_bytes(original)
                    self.assertEqual(run.returncode, 1)
                    self.assertIn("SHA256 mismatch", run.stderr)
                    self.assertIn(path.name, run.stderr)

    def test_controls(self):
        compare.controls(DISPLAY)
        for wrong in (DISPLAY.replace("1/3", "1/4"), DISPLAY.replace("r=(0", "r=(1")):
            with self.assertRaises(SystemExit):
                compare.controls(wrong)
        update = compare.update
        with patch.object(compare, "update", lambda p, speed=None: update(p)):
            with self.assertRaisesRegex(SystemExit, "Frozen speed"):
                compare.controls(DISPLAY)


if __name__ == "__main__":
    unittest.main()
