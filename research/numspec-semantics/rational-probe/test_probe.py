"""Focused argument, proof, and transcript checks for the local probe."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import os
from pathlib import Path
import runpy
import subprocess
import sys
import unittest
from unittest.mock import patch

import probe

NEAR = "33333333333333333333333333333333/99999999999999999999999999999998"
CASES = (("1/3", False), ("1/2", True), ("8/23", True), (NEAR, True))


def invoke(*args):
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        status = probe.main(args)
    return status, out.getvalue(), err.getvalue()


class Command(unittest.TestCase):
    names = (
        "NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted",
        "NumSpec.Edge.probeProposal", "NumSpec.Edge.probeProposal_true_iff",
        "NumSpec.Edge.probeProposal_false_iff", "proposalVerdict",
    )

    def setUp(self):
        self.good = "".join(
            f"'{name}' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
            for name in self.names
        ).encode("ascii")
        self.enterContext(patch.dict(os.environ, LEAN_PATH=str(probe.BASE)))
        self.which = self.enterContext(patch("shutil.which", return_value=sys.executable))
        self.run = self.enterContext(patch.object(subprocess, "run"))
        self.run.return_value = subprocess.CompletedProcess(["lean"], 0, self.good, b"")

    def reject(self, *args):
        code, out, err = invoke(*args)
        self.assertEqual((code, out), (2, ""))
        self.assertTrue(err)

    def test_malformed(self):
        self.reject()
        self.reject("1/2", "file")
        self.reject("1/2", "1", "file")
        for arg in ("", "0/1", "1/0", "2/4", "01/2", "1/02", "+1/2", "-1/2", " 1/2",
                    "1/2\n", "1//2", "１/2", os.fsdecode(b"1/\xff"), "1/2\n#print axioms x",
                    f"1/{10**32}", f"{10**32}/1", "9" * 33 + "/" + "8" * 32):
            with self.subTest(arg=arg):
                self.reject(arg)
        self.run.assert_not_called()

    def test_verdicts_and_source(self):
        for arg, refuted in (*CASES, ("1/4", False), ("1/1", True)):
            with self.subTest(arg=arg):
                self.run.reset_mock()
                verdict = "refuted" if refuted else "holds"
                self.assertEqual(invoke(arg), (int(refuted), f"monotonicity={verdict} c={arg}\n", ""))
                self.run.assert_called_once()
                self.assertEqual(self.run.call_args.args[0],
                                 ["lean", "-j1", "-DwarningAsError=true", "--stdin"])
                options = self.run.call_args.kwargs
                self.assertEqual(options["cwd"], probe.BASE.parents[1] / "lean")
                self.assertTrue(options["check"])
                self.assertTrue(options["capture_output"])
                self.assertGreater(options["timeout"], 0)
                source = options["input"].decode("utf-8")
                for excluded in ("#eval", "halfProposal_unpacked", "unpackCertificate",
                                 "refutationBytes", "diagnosePair", "probeLevels"):
                    self.assertNotIn(excluded, source)
                self.assertEqual(source.count("#print axioms "), len(self.names))
                raw = list(os.fsencode(arg))
                flag, neg = ("true", "¬ ") if refuted else ("false", "")
                self.assertTrue(source.endswith(f"""
theorem proposalVerdict :
    unpackProposal {raw} = some ({arg}) ∧
      {neg}(⟨Paper.localFlux, ({arg})⟩ : Claim).holds := by
  have h : probeProposal {raw} = some (({arg}), {flag}) := by decide +kernel
  exact (probeProposal_{flag}_iff _ _).mp h

#print axioms proposalVerdict
"""))

    def test_fragment_drift(self):
        original = (probe.BASE / "rational-probe/Probe.lean").read_text(encoding="utf-8")
        start, stop = "def probeProposal", "theorem probeProposal_none_iff"
        for change in (original + "extra", original.replace("namespace NumSpec.Edge", "namespace X"),
                       original.replace(stop, "theorem other"), original.replace(stop, stop + " \n" + stop),
                       original.replace(start + " ", "  " + start + " ")):
            with patch.object(Path, "read_text", return_value=change), self.assertRaises(ValueError):
                probe.fragment("Probe", (start, stop))

    def test_transcript(self):
        good = self.good
        lines = good.splitlines(keepends=True)
        for bad in (b"", good[:-1], b"".join(lines[:-1]), good + b"\n", good + lines[-1],
                    b"warning\n" + good, good.replace(b"Quot.sound", b"unknown"),
                    b"".join(lines[:-2] + lines[-2:][::-1]), good.replace(b"\n", b"\r\n"),
                    good.replace(b"proposalVerdict", b"other")):
            with self.subTest(tail=bad[-80:]):
                self.run.return_value = subprocess.CompletedProcess(["lean"], 0, bad, b"")
                self.reject("1/3")
        self.run.return_value = subprocess.CompletedProcess(["lean"], 0, good, b"warning\n")
        self.reject("1/2")

    def test_failures(self):
        self.which.return_value = None
        self.reject("1/3")
        self.run.assert_not_called()
        self.which.return_value = sys.executable
        for error in (OSError(), subprocess.TimeoutExpired(["lean"], 1),
                      subprocess.CalledProcessError(1, ["lean"], self.good, b"")):
            with self.subTest(error=error):
                self.run.reset_mock()
                self.run.side_effect = error
                self.reject("1/2")
                self.run.assert_called_once()


def batch(cases):
    source, expected = probe.proof_context()
    for i, (raw, p, q, refuted) in enumerate(cases):
        source += f"namespace Case{i}\n" + probe.theorem(raw, p, q, refuted) + f"end Case{i}\n"
        expected += probe.reports([f"Case{i}.proposalVerdict"])
    return source, expected


@unittest.skipUnless(os.environ.get("RUN_LEAN") == "1", "optional real Lean controls")
class Kernel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.checker = runpy.run_path(str(probe.BASE / "rational-check/check.py"))

    def test_valid(self):
        cases = [(arg.encode("ascii"), *map(int, arg.split("/")), flag) for arg, flag in CASES]
        probe.verify(*batch(cases), self.checker)

    def test_wrong_flag_and_wrong_value(self):
        cases = [(b"1/3", 1, 3, True), (b"1/3", 1, 4, False)]
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            probe.verify(*batch(cases), self.checker)
        result = failure.exception
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(result.stdout.count(b"error:"), 2, result.stdout[-2000:])
        for goal in (b"some (1 / 3, true)", b"some (1 / 4, false)"):
            self.assertIn(goal, result.stdout, result.stdout[-2000:])


if __name__ == "__main__":
    unittest.main()
