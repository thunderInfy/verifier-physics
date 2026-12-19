"""Focused CLI tests. Set RUN_LEAN=1 to run all real controls in one Lean process."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import mock_open, patch

import explain


def invoke(*args):
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        status = explain.main(args)
    return status, out.getvalue(), err.getvalue()


class Preflight(unittest.TestCase):
    def test_usage_and_io(self):
        with patch.object(explain, "diagnose") as diagnose:
            for args in ((), ("1/2",), ("1/2", "file", "extra")):
                status, out, err = invoke(*args)
                self.assertEqual((status, out), (2, ""))
                self.assertIn("usage  explain.py p/q certificate.json", err)
            status, out, err = invoke("1/2", str(explain.BASE))
            self.assertEqual((status, out), (2, ""))
            self.assertIn("execution error", err)
            diagnose.assert_not_called()

    def test_limits(self):
        for arg_size, file_size in ((0, 0), (65, 4096), (66, 0), (65, 4097)):
            arg = b"\xff" * arg_size
            data = b"\x00" * file_size
            with self.subTest(sizes=(arg_size, file_size)), \
                    patch.object(Path, "open", mock_open(read_data=data)) as opened, \
                    patch.object(explain, "diagnose", return_value=None) as diagnose:
                status, out, err = invoke(os.fsdecode(arg), "input")
                self.assertEqual((status, out), (2, ""))
                self.assertIn("invalid input", err)
                if arg_size > 65:
                    opened.assert_not_called()
                else:
                    opened.assert_called_once_with("rb")
                    opened().read.assert_called_once_with(4097)
                if arg_size > 65 or file_size > 4096:
                    diagnose.assert_not_called()
                else:
                    diagnose.assert_called_once_with(arg, data)


class Transcript(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source, cls.reports, cls.checker = explain.proof_context()
        fixtures = explain.BASE / "rational-ambiguity"
        cls.drop = (fixtures / "drop.json").read_bytes()
        cls.tie = (fixtures / "tie.json").read_bytes()

    def test_literal_files(self):
        upper = b"[64,[8,23],[[16,17],[-1,1],[16,17]],[[16,17],[-16,17],[16,17]]]\n"
        lower = b"[64,[8,23],[[15,16],[-1,1],[15,16]],[[15,16],[-15,16],[15,16]]]\n"
        self.assertEqual((len(self.drop), len(self.tie)), (64, 64))
        self.assertEqual(self.drop, upper)
        self.assertEqual(self.tie, lower)

    def test_context(self):
        original, reports, _ = explain.ROUNDTRIP["proof_context"]()
        diagnosis = Path(__file__).with_name("Diagnosis.lean").read_text(encoding="utf-8")
        names = ("diagnosePair", "diagnosePair_projection", "diagnosePair_sound",
                 "diagnosePair_refutes")
        self.assertEqual(self.source, original + "\n" + diagnosis + "".join(
            f"#print axioms NumSpec.Edge.{name}\n" for name in names))
        self.assertEqual(self.reports, reports + b"".join(
            f"'NumSpec.Edge.{name}' depends on axioms: "
            "[propext, Classical.choice, Quot.sound]\n".encode("ascii") for name in names))
        self.assertEqual(len(self.reports.splitlines()), 118)
        self.assertNotIn("#eval", self.source)

    def run_cli(self, stdout, stderr=b"", error=None, arg=b"1/2", data=b""):
        result = subprocess.CompletedProcess(["lean"], 0, stdout, stderr)
        env = {"ELAN_TOOLCHAIN": "pinned"}
        checker = {"LEAN": self.checker["LEAN"], "lean_env": lambda: env}
        context = self.source, self.reports, checker
        with patch.object(explain, "proof_context", return_value=context), \
                patch.object(Path, "open", mock_open(read_data=data)), \
                patch.object(subprocess, "run", return_value=result, side_effect=error) as run:
            output = invoke(os.fsdecode(arg), "input")
        run.assert_called_once()
        self.assertEqual(run.call_args.args, (["lean", "-j1", "-DwarningAsError=true", "--stdin"],))
        options = run.call_args.kwargs
        self.assertEqual(options["cwd"], self.checker["LEAN"])
        self.assertIs(options["env"], env)
        self.assertTrue(options["check"])
        self.assertTrue(options["capture_output"])
        self.assertEqual(options["timeout"], 180)
        self.assertFalse(options.get("shell"))
        module = options["input"]
        self.assertTrue(module.startswith(self.source.encode()))
        self.assertEqual(module.count(b"#eval"), 1)
        self.assertEqual(module.count(b"#eval match NumSpec.Edge.diagnosePair "), 1)
        return output, module

    def test_raw_bytes(self):
        output, module = self.run_cli(self.reports + b"none\n",
                                      arg=b"\xff2/4\n#eval", data=b"\x00\xff\r\n#eval")
        self.assertEqual(output, (2, "", "invalid input  malformed or out of policy\n"))
        self.assertIn(b"#eval match NumSpec.Edge.diagnosePair "
                      b"(List.flatten [[255, 50, 47, 52, 10, 35, 101, 118, 97, 108]]) "
                      b"(List.flatten [[0, 255, 13, 10, 35, 101, 118, 97, 108]]) with", module)

    def test_verdicts(self):
        for line, status, verdict in (
            (b"some 1/2 12 accepted 31 6\n", 0,
             "witness=refutes certificate=accepted c=1/2 N=12 checker_calls=31\n"),
            (b"some 1/2 24 nonminimal 14 12\n", 1,
             "witness=refutes certificate=nonminimal c=1/2 N=24 checker_calls=14\n"),
            (b"some 1/2 13 wrongDepth 1 7\n", 1,
             "witness=refutes certificate=wrongDepth c=1/2 N=13 checker_calls=1\n"),
            (b"some 1/2 13 invalidWitness 1 7\n", 1,
             "witness=no_refutation certificate=invalidWitness c=1/2 N=13 checker_calls=1\n"),
        ):
            with self.subTest(line=line):
                output, _ = self.run_cli(self.reports + line)
                self.assertEqual(output, (status, verdict, ""))

    def assert_execution_error(self, *args, **kwargs):
        (status, out, err), _ = self.run_cli(*args, **kwargs)
        self.assertEqual((status, out), (2, ""))
        self.assertTrue(err.startswith("execution error"), err)

    def test_diagnostics_and_reports(self):
        line = b"some 1/2 12 accepted 31 6\n"
        good = self.reports + line
        reports = self.reports.splitlines(keepends=True)
        for transcript in (
            b"", line, self.reports, good + line, good + b"\n", good[:-1],
            b"warning\n" + good, good + b"warning\n", good.replace(b"\n", b"\r\n"),
            b"".join(reports[:-1]) + line, b"".join(reports[:-2] + reports[-2:][::-1]) + line,
            good.replace(b"diagnosePair_refutes", b"diagnosePair"),
            good.replace(b"Quot.sound", b"extra"),
        ):
            with self.subTest(tail=transcript[-80:]):
                self.assert_execution_error(transcript)
        self.assert_execution_error(good, stderr=b"warning\n")
        for error in (subprocess.TimeoutExpired(["lean"], 180),
                      subprocess.CalledProcessError(1, ["lean"]), OSError()):
            self.assert_execution_error(good, error=error)

    def test_bad_decisions(self):
        for line in (
            b"none", b"none\nnone\n", b"\xff", b"some 1/2 12 accepted 31\n",
            b"some 1/3 12 accepted 31 6\n", b"some 1/2 12 true 31 6\n",
            b"some 1/2 12 rejected 1 6\n", b"some 1/2 12 wrongdepth 1 6\n",
            b"some 1/2 12 accepted 30 6\n", b"some 1/2 12 accepted 32 6\n",
            b"some 1/2 12 nonminimal 1 6\n", b"some 1/2 12 nonminimal 32 6\n",
            b"some 1/2 12 wrongDepth 2 6\n", b"some 1/2 12 invalidWitness 2 6\n",
            b"some 1/2 12 wrongDepth 0 6\n", b"some 1/2 12 invalidWitness 01 6\n",
            b"some 1/2 0 wrongDepth 1 0\n", b"some 1/2 65 wrongDepth 1 6\n",
            b"some 1/2 12 accepted 133 12\n", b"some 1/2 12 wrongDepth 1 0\n",
            b"some 1/2 1 wrongDepth 1 1\n", b"some 1/2 12 accepted 31 6 \n",
        ):
            with self.subTest(line=line):
                self.assert_execution_error(self.reports + line)
        for arg in (b"2/4", b"01/2", b"1/0", b"9" * 33 + b"/1", b"1/" + b"9" * 33):
            self.assert_execution_error(self.reports + b"some " + arg + b" 12 accepted 31 6\n",
                                        arg=arg)

    @unittest.skipUnless(os.environ.get("RUN_LEAN") == "1", "optional real Lean controls")
    def test_real_batch(self):
        half = (explain.BASE / "rational-check/half.json").read_bytes()
        wrong = half.replace(b"[12,", b"[13,", 1)
        invalid = wrong.replace(b"[1,1]", b"[6,7]", 1)
        literals = (
            (b"8/23", self.drop, ("8/23", 64, "wrongDepth", 1)),
            (b"8/23", self.tie, ("8/23", 64, "invalidWitness", 1)),
        )
        verdicts = {
            self.drop: "witness=refutes certificate=wrongDepth c=8/23 N=64 checker_calls=1\n",
            self.tie: "witness=no_refutation certificate=invalidWitness c=8/23 N=64 checker_calls=1\n",
        }
        cases = (
            (b"1/2", half, ("1/2", 12, "accepted", 31)),
            (b"1/2", wrong, ("1/2", 13, "wrongDepth", 1)),
            (b"1/2", invalid, ("1/2", 13, "invalidWitness", 1)),
            (b"2/4", half, None),
            (b"1/2", half[:-1], None),
            *literals,
        )
        module = self.source + "".join(explain.evaluation(arg, data) for arg, data, _ in cases)
        # Run the original checker on the same bytes in this Lean process.
        module += "".join(explain.ROUNDTRIP["evaluation"](arg, data) for arg, data, _ in literals)
        lines = explain.run_lean(module, self.reports, self.checker).splitlines(keepends=True)
        self.assertEqual(len(lines), len(cases) + len(literals))
        for (arg, data, expected), line in zip(cases, lines[:len(cases)]):
            with self.subTest(arg=arg, data=data):
                self.assertEqual(explain.decision(line, arg), expected)
                if arg == b"8/23":
                    output, _ = self.run_cli(self.reports + line, arg=arg, data=data)
                    self.assertEqual(output, (1, verdicts[data], ""))

        drop, tie = lines[len(cases):]
        self.assertEqual(drop, tie)
        self.assertEqual(explain.ROUNDTRIP["decision"](drop, b"8/23"), ("8/23", 64, False, 1))


if __name__ == "__main__":
    unittest.main()
