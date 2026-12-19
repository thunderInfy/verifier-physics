"""Focused offline checks including two real Lean replays."""

from contextlib import redirect_stderr, redirect_stdout
import io
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import export


SCRIPT = Path(__file__).resolve().with_name("export.py")
HALF = b"[12,[1,1],[[1,3],[-1,2],[1,3]],[[1,3],[-1,3],[1,3]]]\n"
REPORTS = b"first report\nsecond report\n"


def invoke(*args):
    out = io.TextIOWrapper(io.BytesIO())
    err = io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        status = export.main(args)
    out.flush()
    return status, out.buffer.getvalue(), err.getvalue()


class ProposalTests(unittest.TestCase):
    def test_grammar(self):
        self.assertEqual(export.parse_proposal("1/1"), (1, 1))
        largest = "9" * 32
        self.assertEqual(export.parse_proposal(f"{largest}/1"), (10**32 - 1, 1))
        self.assertEqual(export.parse_proposal(f"1/{largest}"), (1, 10**32 - 1))
        invalid = [
            "", "1", "2", "0/1", "1/0", "01/1", "1/01", "2/2", "4/6", "-1/3",
            "1/-2", "+1/2", "1/+2", "1 /2", " 1/2", "1/2 ", "1/2\n", "1\t/2",
            "1.0/2", "1e1/2", "1_1/2", "١/2", "1/２", "1/2/3", "1/2)\n#eval 0",
            "1/2$(false)",
        ]
        with patch.object(export, "run_lean") as launch:
            for args in [(), ("1/2", "out"), *((x,) for x in invalid)]:
                with self.subTest(args=args):
                    code, data, error = invoke(*args)
                    self.assertEqual((code, data), (2, b""))
                    self.assertIn("Expected", error)
            for arg in (f"{largest}9/1", f"1/{largest}9", "1/" + "9" * 5000):
                code, data, error = invoke(arg)
                self.assertEqual((code, data), (2, b""))
                self.assertIn("32 digits", error)
            launch.assert_not_called()

    def test_cutoff(self):
        with patch.object(export.math, "isqrt") as sqrt, patch.object(export, "run_lean") as launch:
            for arg in ("1/3", "1/4"):
                code, data, error = invoke(arg)
                self.assertEqual((code, data), (1, b""))
                self.assertIn("No first-prefix", error)
            sqrt.assert_not_called()
            launch.assert_not_called()

    def test_work_guard(self):
        # The near-cutoff fraction has 3p - q = 1.
        p = 10**31
        with patch.object(export, "replay") as replay, patch.object(subprocess, "run") as launch:
            for arg in ("14/41", f"{p}/{3 * p - 1}"):
                with self.subTest(arg=arg):
                    code, data, error = invoke(arg)
                    self.assertEqual((code, data), (2, b""))
                    self.assertIn("Unsupported bracket", error)
            replay.assert_not_called()
            launch.assert_not_called()

    def test_allowed_brackets(self):
        self.assertEqual(export.bracket(2, 1), (0, 16))
        self.assertEqual(export.bracket(1, 2), (4, 36))
        self.assertEqual(export.bracket(3, 8), (16, 64))
        self.assertEqual(export.bracket(14000001, 41000000), (36, 100))


class TranscriptTests(unittest.TestCase):
    def check_failure(self, output, reason=None, arg="1/2"):
        with patch.object(export, "replay", return_value=("", REPORTS)), \
                patch.object(export, "run_lean", return_value=output):
            code, data, error = invoke(arg)
        self.assertEqual((code, data), (2, b""))
        self.assertTrue(error)
        if reason:
            self.assertIn(reason, error)

    def test_exact_transcript(self):
        for output in [
            b"", HALF, b"second report\nfirst report\n" + HALF, REPORTS * 2 + HALF,
            b"warning\n" + REPORTS + HALF, REPORTS + b"warning\n" + HALF,
            REPORTS + HALF + b"extra\n", REPORTS + HALF * 2, REPORTS + HALF[:-1],
            REPORTS + HALF + b"\n", REPORTS + HALF.replace(b"\n", b"\r\n"),
            REPORTS + b"\xff\n", REPORTS + b"[" * 2000 + b"]" * 2000 + b"\n",
            REPORTS + b"[1,]\n", REPORTS + b" " + HALF,
        ]:
            with self.subTest(output=output[:80]):
                self.check_failure(output)
        self.check_failure(REPORTS + b"none\n", "Unexpected none")
        self.check_failure(REPORTS + b"1" * 4096 + b"\n", "4096")

    def test_bad_certificate(self):
        for old, new in [
            (b"12", b"true"), (b"12", b"12.0"), (b"12", b"1.2e1"), (b"12", b'"12"'),
            (b"12", b"0"), (b"12", b"-1"), (b"12", b"4"), (b"12", b"5"),
            (b"12", b"36"), (b"12", b"37"), (b"12", b"12,1"),
            (b"[1,1],", b""), (b"[1,1]", b"1"), (b"[1,1]", b"[1,1,1]"),
            (b"1,1", b"false,1"), (b"1,1", b"1,1.0"), (b"1,1", b"1,0"),
            (b"1,1", b"1,-1"), (b"1,1", b"2,2"), (b"1,1", b"0,2"),
            (b"-1,2", b"-0,1"), (b"-1,2", b"-1"), (b"-1,2", b"1,NaN"),
            (b"[1,3],", b""), (b"[-1,3]", b"[-1,3],[1,3]"),
            (b"-1,3", b"-" + b"1" * 33 + b",1"), (b"1,3", b"1," + b"9" * 33),
        ]:
            with self.subTest(old=old, new=new):
                self.check_failure(REPORTS + HALF.replace(old, new, 1))

    def test_export_limits(self):
        arg = "14000001/41000000"
        for n in (65, 99, 100):
            self.check_failure(REPORTS + HALF.replace(b"12", str(n).encode()), "Unsupported", arg)
        edge = HALF.replace(b"12", b"64").replace(b"-1,2", b"-" + b"9" * 32 + b",1")
        edge = edge.replace(b"1,3", b"1," + b"9" * 32)
        with patch.object(export, "replay", return_value=("", REPORTS)), \
                patch.object(export, "run_lean", return_value=REPORTS + edge) as launch:
            self.assertEqual(invoke(arg), (0, edge, ""))
            launch.assert_called_once()

    def test_tool_failures(self):
        for result in [
            FileNotFoundError(), subprocess.TimeoutExpired("lean", 1),
            subprocess.CompletedProcess([], 1, REPORTS + HALF, b""),
            subprocess.CompletedProcess([], 0, REPORTS + HALF, b"diagnostic"),
        ]:
            with self.subTest(result=result), patch.object(export, "lean_env", return_value={}), \
                    patch.object(export, "replay", return_value=("", REPORTS)), \
                    patch.object(subprocess, "run", side_effect=[result]):
                code, data, error = invoke("1/2")
                self.assertEqual((code, data), (2, b""))
                self.assertTrue(error)


class ReplayTests(unittest.TestCase):
    def test_paths(self):
        cache = export.LEAN / ".lake/packages"
        with patch.dict(os.environ, {"LEAN_PATH": "relative"}):
            with self.assertRaises(export.ExportError):
                export.lean_env()
        with patch.dict(os.environ, {"LEAN_PATH": ""}), \
                patch.object(Path, "glob", autospec=True, return_value=[export.LEAN]) as glob:
            env = export.lean_env()
            glob.assert_called_once_with(cache, "*/.lake/build/lib/lean")
            self.assertEqual(env["LEAN_PATH"], str(export.LEAN))
            self.assertEqual(env["ELAN_TOOLCHAIN"], (export.LEAN / "lean-toolchain").read_text().strip())

    def test_half_cli_and_cutoff(self):
        def cli(arg):
            return subprocess.run(
                [sys.executable, "-B", "-O", str(SCRIPT), arg],
                cwd=export.LEAN.parent, capture_output=True, timeout=export.TIMEOUT + 30,
            )

        half = cli("1/2")
        self.assertEqual((half.returncode, half.stdout, half.stderr), (0, HALF, b""))
        cutoff = cli("1/3")
        self.assertEqual((cutoff.returncode, cutoff.stdout), (1, b""))
        self.assertIn(b"c <= 1/3", cutoff.stderr)

    def test_controls(self):
        module, reports = export.replay()
        self.assertEqual(len(reports.splitlines()), 253)
        self.assertNotIn("#eval", module)
        controls = ((2, 1), (3, 8), (1, 3))
        commands = "".join(
            f"#eval IO.println (exportCenter ({p:d}/{q:d}))\n" for p, q in controls
        )
        output = export.run_lean(module + commands)
        two = b"[4,[2,1],[[-1,1],[-1,1],[-1,1]],[[-1,1],[0,1],[-1,1]]]\n"
        eighths = b"[35,[1,2],[[2,3],[-3,4],[2,3]],[[2,3],[-2,3],[2,3]]]\n"
        self.assertEqual(output, reports + two + eighths + b"none\n")
        for (p, q), line in zip(controls, (two, eighths)):
            self.assertEqual(export.certificate(reports + line, reports, export.bracket(p, q)), line)


if __name__ == "__main__":
    unittest.main()
