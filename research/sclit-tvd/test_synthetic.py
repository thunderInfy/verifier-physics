"""Only invented rows, including in the end-to-end subprocess and replay test."""

import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import attempt
import cohort
import evidence
from solver import response
import study


def row(name, scheme):
    return dict(id=name, pde_flux="a*u", params={"a": "-2"}, scheme=scheme,
                claim='tvd_cfl ["0", "1"]')


ROWS = [row("grow", "update: (1 + lam/lam)*u0"),
        row("shrink", "update: u0/3"),
        row("wide", "numerical_flux: minmod(uR-uL,uL-uLL)"),
        row("gain", "numerical_flux: minmod(uR-uL,uLL-uL)"),
        row("signed", "numerical_flux: a*uR")]
ROWS[2]["params"]["a"] = "1"
ROWS[3]["params"]["a"] = "1"
ROWS[4]["claim"] = 'tvd_cfl ["1/3", "1/3"]'
INPUTS = cohort.pretty(ROWS)
QUERIES = cohort.encode(INPUTS)
GROW, SHRINK, WIDE, GAIN, SIGNED = json.loads(QUERIES)


class Synthetic(unittest.TestCase):
    def test_drift_before_execution(self):
        with TemporaryDirectory() as tmp, patch.object(cohort, "SOURCE", Path(tmp)):
            Path(tmp, "gen.py").write_text("raise AssertionError")
            Path(tmp, "results_full.json").write_bytes(b"[]")
            with self.assertRaisesRegex(ValueError, "results_full"):
                cohort.extract()
            with patch.dict(cohort.PINS, {"results_full.json": cohort.digest(b"[]")}):
                with self.assertRaisesRegex(ValueError, "gen.py"):
                    cohort.extract()
        with patch.object(attempt.importlib.metadata, "version", return_value="0"):
            with self.assertRaisesRegex(ValueError, "wheel"):
                attempt.versions()

    def test_structure(self):
        with patch.object(cohort.tvd_check, "check", side_effect=AssertionError):
            self.assertEqual(cohort.validate(INPUTS, QUERIES), 3)
        altered = dict(GROW, coefficients=SHRINK["coefficients"])
        for bad in (altered, SHRINK, dict(GROW, status="unsupported")):
            with self.assertRaises(ValueError):
                cohort.validate(cohort.pretty(ROWS[:1]), cohort.pretty([bad]))
        text = GROW["smtlib"]
        for bad in (text + text, text + "(exit)\n", text.replace("check-sat", "exit"),
                    "(check-sat )\n" + text, "(assert true) (check-sat)\n" + text):
            with self.assertRaises(ValueError):
                cohort.body(bad)
        with self.assertRaises(ValueError):
            cohort.index([{"id": "duplicate"}] * 516)
        with self.assertRaisesRegex(ValueError, "generator mismatch"):
            cohort.project(dict(ROWS[0], kind="", purpose="", variant={}),
                           dict(kind="", purpose="", variant={}, spec={}))

    def test_rejected_evidence(self):
        self.assertFalse(GROW["sum_identically_one"])
        for raw in (response("sat", lam="0"), response("sat", lam="0.2"),
                    response("sat", lam="1"), response("sat", "missing_model"),
                    response("sat", "malformed_model"), response("unsat")):
            self.assertEqual(evidence.check(ROWS[0], GROW, raw)["status"], "invalid")
        self.assertEqual(evidence.check(ROWS[0], GROW, response("unknown"))["status"],
                         "unresolved")
        bad = dict(GROW, coefficients=SHRINK["coefficients"])
        self.assertEqual(evidence.check(ROWS[0], bad, response("sat", lam="-1/3"))["status"],
                         "invalid")
        for diag in ("missing_model", "malformed_model"):
            answer = response("sat", diag)
            self.assertEqual(attempt.decode(0, False, study.log_bytes([answer]), b""), answer)
        for bad in (b"garbage", b"{}", b'{"result":"sat","lam":"0.5","diagnostic":null}'):
            self.assertEqual(attempt.decode(0, False, bad, b""), response("error", "output"))

    def test_process_failures(self):
        raw = attempt.execute([sys.executable, "-c", "import time; time.sleep(5)"], b"", 20_000_000)
        self.assertEqual((raw["result"], raw["exit"]), ("timeout", -9))
        self.assertEqual(attempt.decode(-9, False, b"", b"")["result"], "killed")
        self.assertEqual(attempt.decode(-6, False, b"", b"bad_alloc")["result"], "memory")
        self.assertEqual(attempt.decode(1, False, b"", b"")["result"], "error")
        self.assertEqual(attempt.execute([""], b"")["diagnostic"], "spawn")
        malformed = GROW["smtlib"].replace("(<= lam 0)", "(<= lam absent)")
        for name in attempt.SOLVERS:
            failed = attempt.attempt(dict(GROW, smtlib=malformed), name)
            self.assertEqual((failed["result"], failed["diagnostic"]), ("error", "parse"))

    def test_disagreement(self):
        def raw(name, data):
            return dict(attempt.identity(GROW, name), wall_ns=1, cpu_ns=1, rss_kib=1,
                        exit=0, stdout_bytes=len(json.dumps(data))+1, stderr_bytes=0, **data)

        rows = [raw("z3", response("sat", lam="-1/3")), raw("cvc5", response("unsat"))]
        cases = evidence.evaluate(cohort.pretty(ROWS[:1]), cohort.pretty([GROW]), rows)
        summary = evidence.report(cases, rows, {"grow": dict(verdict="VERIFIED",
                                                            relation="necessary")})["summary"]
        self.assertEqual(summary["disagreement_ids"], ["grow"])
        self.assertEqual(summary["invalid_ids"], ["grow"])
        self.assertEqual(summary["both"]["checked"], 0)
        self.assertEqual(summary["z3"]["checked"], 1)

    def test_run_and_replay(self):
        labels = {r["id"]: dict(verdict="UNKNOWN", relation="necessary") for r in ROWS}
        self.addCleanup(os.sched_setaffinity, 0, os.sched_getaffinity(0))
        with (TemporaryDirectory() as tmp,
              patch.object(study, "prepare", return_value=(INPUTS, QUERIES)),
              patch.object(evidence, "historical", return_value=labels)):
            folder = Path(tmp) / "trial"
            summary = study.run(folder)
            self.assertEqual(summary["both"], dict(denominator=3, checked=3, holds=1, fails=2))
            self.assertEqual(summary["exact_only"], dict(denominator=2, checked=1, holds=0, fails=1))
            self.assertEqual(summary["exact_status"], {"checked": 1, "unresolved": 1})
            with self.assertRaises(FileExistsError):
                study.run(folder)
            log = folder / "attempts.jsonl"
            original = log.read_bytes()
            rows = [json.loads(line) for line in original.splitlines()]
            self.assertEqual([r["solver"] for r in rows],
                             ["z3", "cvc5", "cvc5", "z3", "z3", "cvc5"])
            for r in rows[-2:]:
                self.assertEqual(r["lam"], "-1/6")
                self.assertGreater(r["rss_kib"], 0)
            with patch.object(attempt, "attempt", side_effect=AssertionError):
                self.assertEqual(study.replay(folder), summary)
                for name in ("input.json", "queries.json", "attempts.jsonl",
                             "manifest.json", "report.json"):
                    path = folder / name
                    data = path.read_bytes()
                    path.write_bytes(data[:-1])
                    with self.assertRaises(ValueError):
                        study.replay(folder)
                    path.write_bytes(data)
                # Refresh checksums to exercise structural checks below the digests.
                for bad in (rows[:-1], rows[::-1], [rows[1], rows[0], *rows[2:]],
                            *([dict(rows[0], **change), *rows[1:]] for change in
                              (dict(id="wrong"), dict(version="wrong"), dict(smt_sha256="0"),
                               dict(lam="-0.25"), dict(exit=1), dict(limit_ns=5)))):
                    data = b"".join((json.dumps(r) + "\n").encode() for r in bad)
                    log.write_bytes(data)
                    path = folder / "manifest.json"
                    manifest = dict(json.loads(path.read_bytes()), attempts_sha256=cohort.digest(data))
                    path.write_bytes(cohort.pretty(manifest))
                    (folder / "manifest.sha256").write_text(cohort.digest(path.read_bytes()) + "\n")
                    with self.assertRaises(ValueError):
                        study.replay(folder)


if __name__ == "__main__":
    cohort.environment()
    attempt.versions()
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    unittest.main()
