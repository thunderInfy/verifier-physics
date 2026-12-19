"""Focused transport and transcript tests. Set RUN_LEAN=1 for a single real batch."""

from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction
from io import StringIO
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import unittest
from unittest.mock import mock_open, patch

import check

HALF_FILE = check.BASE / "rational-check/half.json"
LATE_FILE = Path(__file__).with_name("late.json")
LATE_LINE = b"some 1/2 24 false 14 12\n"


def invoke(*args):
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        status = check.main(args)
    return status, out.getvalue(), err.getvalue()


class Witnesses(unittest.TestCase):
    def test_rescaled_drop(self):
        def flux(p, q):
            return (p**2 + q**2) / 4 - max(abs(p), abs(q)) * (q - p) / 2

        def update(lam, triple):
            left, center, right = triple
            return center - lam * (flux(center, right) - flux(left, center))

        def check_drop(data, expected_depth, drop):
            depth, ratio, lower, upper = json.loads(data)
            lam = Fraction(*ratio)
            u = tuple(Fraction(*x) for x in lower)
            v = tuple(Fraction(*x) for x in upper)
            self.assertEqual(depth, expected_depth)
            self.assertGreater(lam, 0)
            for x, y in zip(u, v):
                self.assertLessEqual(x, y)
            for x in u + v:
                self.assertLessEqual(lam * abs(x), Fraction(1, 2))
            self.assertEqual(update(lam, u) - update(lam, v), drop)
            return lam, u + v

        late = LATE_FILE.read_bytes()
        self.assertEqual(late, b"[24,[1,2],[[2,3],[-1,1],[2,3]],[[2,3],[-2,3],[2,3]]]\n")
        lam, states = check_drop(HALF_FILE.read_bytes(), 12, Fraction(1, 36))
        scaled_lam, scaled_states = check_drop(late, 24, Fraction(1, 18))
        self.assertEqual(scaled_lam, lam / 2)
        self.assertEqual(scaled_states, tuple(2 * x for x in states))


class Transport(unittest.TestCase):
    def test_limits(self):
        for arg_size, file_size in ((65, 4096), (66, 0), (65, 4097), (0, 0)):
            arg = b"\xff" * arg_size
            data = b"\x00" * file_size
            with self.subTest(arg_size=arg_size, file_size=file_size), \
                    patch.object(Path, "open", mock_open(read_data=data)) as opened, \
                    patch.object(check, "replay", return_value=None) as replay:
                status, out, err = invoke(os.fsdecode(arg), "input")
                self.assertEqual((status, out), (2, ""))
                self.assertTrue(err.startswith("invalid input"))
                if arg_size > 65:
                    opened.assert_not_called()
                else:
                    opened.assert_called_once_with("rb")
                    opened().read.assert_called_once_with(4097)
                if arg_size <= 65 and file_size <= 4096:
                    replay.assert_called_once_with(arg, data)
                else:
                    replay.assert_not_called()

    def test_usage_and_io(self):
        with patch.object(check, "replay") as replay:
            for args in ((), ("1/2",), ("1/2", "file", "extra")):
                status, out, err = invoke(*args)
                self.assertEqual((status, out), (2, ""))
                self.assertIn("usage", err)
            status, out, err = invoke("1/2", str(check.BASE))
            self.assertEqual((status, out), (2, ""))
            self.assertIn("replay error", err)
            replay.assert_not_called()

    def test_source_boundaries(self):
        for name, marker in check.FRAGMENTS:
            path = check.BASE / f"rational-{name.lower()}" / f"{name}.lean"
            original = path.read_text(encoding="utf-8")
            changes = [original + "extra"]
            if marker:
                changes += [original.replace(marker, ""), original.replace(marker, marker * 2)]
            for changed in changes:
                with self.subTest(name=name), patch.object(Path, "read_text", return_value=changed), \
                        self.assertRaises(ValueError):
                    check.fragment(name, marker)


class Transcript(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source, cls.reports, cls.checker = check.proof_context()

    def run_cli(self, stdout, stderr=b"", error=None, arg=b"1/2", data=b""):
        result = subprocess.CompletedProcess(["lean"], 0, stdout, stderr)
        context = self.source, self.reports, {"LEAN": self.checker["LEAN"], "lean_env": dict}
        with patch.object(check, "proof_context", return_value=context), \
                patch.object(Path, "open", mock_open(read_data=data)), \
                patch.object(subprocess, "run", return_value=result, side_effect=error) as run:
            status, out, err = invoke(os.fsdecode(arg), "input")
        run.assert_called_once()
        self.assertEqual(run.call_args.args[0], ["lean", "-j1", "-DwarningAsError=true", "--stdin"])
        options = run.call_args.kwargs
        self.assertEqual(options["cwd"], self.checker["LEAN"])
        self.assertTrue(options["check"])
        self.assertTrue(options["capture_output"])
        self.assertGreater(options["timeout"], 0)
        self.assertFalse(options.get("shell"))
        self.assertEqual(options["input"].count(b"#eval"), 1)
        if status == 2:
            self.assertEqual(out, "")
            self.assertTrue(err)
        else:
            self.assertEqual(err, "")
        return status, out, err, options["input"]

    def test_context(self):
        self.assertEqual(len(self.reports.splitlines()), 114)
        self.assertTrue(self.reports.endswith(
            b"'NumSpec.Edge.replayPair' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
            b"'NumSpec.Edge.replayPair_sound' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
        ))
        for name, marker in check.FRAGMENTS:
            path = check.BASE / f"rational-{name.lower()}" / f"{name}.lean"
            original = path.read_text(encoding="utf-8")
            prefix = original.partition(marker)[0] + "end NumSpec.Edge\n" if marker else original
            self.assertEqual(self.source.count(prefix), 1)
        for forbidden in ("#eval", "halfFile", "halfWitness", "exportCodes", "localDirectCenter"):
            self.assertNotIn(forbidden, self.source)

    def test_raw_inputs(self):
        arg = b"\xff2/4\n#eval 7"
        data = b"\x00\xff\r\n#eval 8"
        status, _, err, module = self.run_cli(self.reports + b"none\n", arg=arg, data=data)
        self.assertEqual(status, 2)
        self.assertIn("invalid input", err)
        self.assertIn(
            b"#eval match NumSpec.Edge.replayPair "
            b"(List.flatten [[255, 50, 47, 52, 10, 35, 101, 118, 97, 108, 32, 55]]) "
            b"(List.flatten [[0, 255, 13, 10, 35, 101, 118, 97, 108, 32, 56]]) with", module)
        self.assertNotIn(arg, module)
        self.assertNotIn(data, module)

    def test_full_file_transport(self):
        data = bytes(range(256)) * 16
        chunks = check.byte_list(data)
        self.assertEqual(chunks.count("["), 65)
        self.assertEqual(chunks.replace("], [", ", "), f"(List.flatten [{list(data)}])")

    def test_verdicts(self):
        self.assertEqual(self.run_cli(self.reports + b"some 1/2 12 true 31 6\n")[:2],
                         (0, "accepted c=1/2 N=12 checker_calls=31\n"))
        self.assertEqual(self.run_cli(self.reports + b"some 1/3 12 false 1 6\n", arg=b"1/3")[:2],
                         (1, "rejected c=1/3 N=12 checker_calls=1\n"))
        self.assertEqual(self.run_cli(self.reports + LATE_LINE)[:2],
                         (1, "rejected c=1/2 N=24 checker_calls=14\n"))

    def test_fail_closed(self):
        line = b"some 1/2 12 true 31 6\n"
        good = self.reports + line
        reports = self.reports.splitlines(keepends=True)
        swapped = b"".join(reports[:-2] + reports[-2:][::-1])
        bad = [b"", line, self.reports, good + line, good + b"\n", b"warning\n" + good,
               good[:-1], good.replace(b"Quot.sound", b"extra", 1), swapped + line,
               good.replace(b"replayPair_sound", b"replayPair"), good.replace(b"\n", b"\r\n")]
        bad.extend(self.reports + tail for tail in (
            b"none", b"none\n" + line, b"\xff", b"some 1/2 12 true 31\n",
            b"some 1/3 12 true 31 6\n", b"some 1/2 0 false 1 0\n", b"some 1/2 65 false 1 1\n",
            b"some 1/2 12 True 31 6\n", b"some 1/2 12 true 031 6\n", b"some 1/2 12 false 0 6\n",
            b"some 1/2 12 true 30 6\n", b"some 1/2 12 false 32 6\n", b"some 1/2 12 true 133 12\n",
            b"some 1/2 12 false 1 0\n", b"some 1/2 12 true 112 6\n",
        ))
        for transcript in bad:
            with self.subTest(tail=transcript[-80:]):
                self.assertIn("replay error", self.run_cli(transcript)[2])
        self.assertIn("replay error", self.run_cli(good, stderr=b"warning\n")[2])
        for error in (OSError(), subprocess.CalledProcessError(1, ["lean"]),
                      subprocess.TimeoutExpired(["lean"], 1)):
            self.assertIn("replay error", self.run_cli(good, error=error)[2])

    @unittest.skipUnless(os.environ.get("RUN_LEAN") == "1", "optional real Lean controls")
    def test_real_batch(self):
        fixtures = check.BASE / "rational-export"
        with patch.object(sys, "path", [str(fixtures), *sys.path]):
            controls = runpy.run_path(str(fixtures / "test_export.py"))
        half = HALF_FILE.read_bytes()
        self.assertEqual(half, controls["HALF"])
        late = LATE_FILE.read_bytes()
        high, low = controls["C_HI"], controls["C_LO"]
        cases = (
            (b"2/4", half, None),
            (b"1/2\n", half, None),
            (b"1/2", b"[" + b"9" * 4095, None),
            (b"1/2", half[:-1], None),
            (b"1/2", half, ("1/2", 12, True, 31)),
            (b"1/2", late, ("1/2", 24, False, 14)),
            (b"1/2", late.replace(b"[24,", b"[23,", 1), ("1/2", 23, False, 1)),
            (b"1/2", late.replace(b"[1,2]", b"[0,1]", 1), ("1/2", 24, False, 1)),
            (high.encode(), controls["HI"], (high, 62, True, 1191)),
            (low.encode(), controls["HI"], (low, 62, False, 1)),
        )
        module = self.source + "".join(check.evaluation(arg, data) for arg, data, _ in cases)
        run = subprocess.run(
            ["lean", "-j1", "-DwarningAsError=true", "--stdin"],
            cwd=self.checker["LEAN"], env=self.checker["lean_env"](),
            input=module.encode(), capture_output=True, timeout=180,
        )
        self.assertEqual(run.returncode, 0, (run.stderr, run.stdout[-1500:]))
        self.assertEqual(run.stderr, b"")
        self.assertTrue(run.stdout.startswith(self.reports))
        lines = run.stdout[len(self.reports):].splitlines(keepends=True)
        self.assertEqual(len(lines), len(cases))
        for (arg, data, expected), line in zip(cases, lines):
            if (arg, data) == (b"1/2", late):
                self.assertEqual(line, LATE_LINE)
            self.assertEqual(check.decision(line, arg), expected)


if __name__ == "__main__":
    unittest.main()
