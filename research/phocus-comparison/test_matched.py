"""Tiny synthetic inputs only. No native imports, network or real target generation."""
import json
import sys
import tempfile
import unittest
from fractions import Fraction as Q
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import adapter
import oracle
import runner


BOX = [(Q(0), Q(x)) for x in (0, 1, 0, 0, 0)]
EPS = Q(1, 10**8)


def fixture(mode, side):
    rows = oracle.corners(BOX, mode)
    queries = oracle.targets(rows, mode)
    data = dict(rows=rows, profile_errors=[[0, 0]]*5,
                envelope_slack=adapter.slack(rows[5], queries["envelope"][1]),
                answers=adapter.evaluate(rows, mode, queries, side == "numspec"))
    return queries, json.loads(json.dumps(data, default=str))


class Ranges(unittest.TestCase):
    def test_orientation_and_all_queries(self):
        for mode in runner.MODES:
            for side in runner.SIDES:
                queries, data = fixture(mode, side)
                self.assertEqual(len(queries), 7 + (mode == "dirichlet"))
                want = ["0" if mode == "dirichlet" else "3/8", "0", "5/8", "0", "0"]
                self.assertEqual([b for a, b in data["rows"][1]], want)
                result = oracle.validate(data, mode, side, queries, BOX)
                self.assertEqual(result["discrepancies"], [])
                self.assertEqual(result["undercoverage"], [])
                for name, ans in data["answers"].items():
                    if side == "phocus":
                        self.assertEqual(ans, {"status": "unknown" if "below" in name else "numeric"})
                    elif "below" in name:
                        self.assertEqual(ans["status"], "violation")
                        self.assertEqual(ans["initial"], ["0", "1", "0", "0", "0"])
                        self.assertEqual(Q(ans["value"]), Q(queries[name][1][0][1])+EPS)
                    else:
                        self.assertEqual(ans, {"status": "inclusion"})

    def test_witness_replay(self):
        queries, data = fixture("periodic", "numspec")
        data["answers"]["5-below"]["site"] = -1
        report = oracle.validate(data, "periodic", "numspec", queries, BOX)
        self.assertIn(["evidence", "5-below"], report["discrepancies"])

    def test_exact_threshold_and_stored_values(self):
        x = adapter.stored(0.1)
        self.assertGreater(x, Q(1, 10))
        # Both thresholds round to the very same binary64 number.
        for bound, want in ((x, "numeric"), (Q(1, 10), "unknown")):
            query = {"test": [1, [["0", str(bound)]]]}
            result = adapter.evaluate([[], [(x, x)]*3], "periodic", query, False)
            self.assertEqual(result["test"], {"status": want})
        high_precision = SimpleNamespace(_mpf_=(1, 2**60+1, -60, 61))
        self.assertEqual(adapter.stored(high_precision), -1-Q(1, 2**60))
        for invalid in (float("nan"), float("inf"), SimpleNamespace(_mpf_=(0, 0, 0, -1))):
            with self.assertRaises((ValueError, OverflowError)):
                adapter.stored(invalid)

    def test_envelope_overrun_and_undercoverage(self):
        rows = oracle.corners(BOX, "periodic")
        queries = oracle.targets(rows, "periodic")
        for amount, expected in ((EPS, "numeric"), (EPS+EPS**2, "unknown")):
            changed = rows[5].copy()
            a, b = changed[-1]
            changed[-1] = (a-amount, b-EPS/2)
            result = adapter.evaluate(rows[:5]+[changed], "periodic", queries, False)
            self.assertEqual(result["envelope"], {"status": expected})
            margins = adapter.slack(changed, queries["envelope"][1])
            self.assertEqual(margins[-1], dict(lower=amount, upper=-EPS/2,
                                               under=True, outside=amount > EPS))
        # A wide numerical enclosure gives no counterexample, even on a true query.
        rows[1][2] = (Q(-1), Q(2))
        self.assertEqual(adapter.evaluate(rows, "periodic", queries, False)["1-above"],
                         {"status": "unknown"})

    def test_reject_malformed(self):
        rows = oracle.corners(BOX, "dirichlet")
        adapter.validate_rows(rows, 5, "dirichlet", True)
        for bad in (rows[:-1], rows[:-1]+[[]], rows[:-1]+[[(Q(1), Q(0))]*5],
                    rows[:-1]+[[(Q(0), Q(1))]*5], rows[:-1]+[[(0., 0.)]*5]):
            with self.assertRaises(ValueError):
                adapter.validate_rows(bad, 5, "dirichlet", True)
        with self.assertRaises(ValueError):
            oracle.corners([(Q(-3), Q(1))] + BOX, "dirichlet")
        with self.assertRaises(ValueError):
            adapter.invariant(Q(-2), Q(2)+EPS, "periodic")
        with self.assertRaises(ValueError):
            adapter.evaluate(rows, "dirichlet", {"envelope": [5, [["0", "1"]]]}, False)


class Processes(unittest.TestCase):
    def test_plan_counts(self):
        items = list(runner.plan())
        self.assertEqual(len(set(p["id"] for p in items)), 8)
        self.assertEqual([p["side"] for p in items[::2]],
                         ["phocus", "numspec", "numspec", "phocus"])
        records = []
        for item in items:
            queries, data = fixture(item["mode"], item["side"])
            self.assertEqual(item["questions"], len(queries))
            statuses = {k: v["status"] for k, v in data["answers"].items()}
            records.append(dict(item, state="ok", answers=statuses))
        records[0]["state"] = "timeout"
        summary = runner.summary(records)
        self.assertEqual(summary["failures"], 1)
        for key, count, missing in (("J", 2, 1), ("sensitivity", 24, 6), ("envelope", 4, 1)):
            group = summary["questions"][key]
            self.assertEqual(group["planned_pairs"], count)
            self.assertEqual(group["supported_pairs"], count-missing)
            for side in runner.SIDES:
                self.assertEqual(sum(group[side].values()), count)

    def test_process_errors(self):
        with tempfile.TemporaryDirectory(dir=runner.SCRATCH) as tmp:
            path = Path(tmp)
            failure = runner.bounded(["/usr/bin/false"], path/"fail", {})
            self.assertEqual((failure["state"], failure["exit"]), ("error", 1))
            timeout = runner.bounded(["/usr/bin/sleep", "1"], path/"slow", {}, 0.01)
            self.assertEqual(timeout["state"], "timeout")
            with patch.object(runner, "sandbox", return_value=["/usr/bin/echo", "broken"]):
                bad = runner.attempt(path, next(runner.plan()), {})
                self.assertEqual(bad["state"], "invalid")
                self.assertGreater(bad["output_bytes"], 0)

    def test_tiny_process_replay(self):
        item = next(runner.plan())
        queries, data = fixture(item["mode"], item["side"])
        with tempfile.TemporaryDirectory(dir=runner.SCRATCH) as tmp:
            cmd = [sys.executable, "-I", "-c", "import sys; print(sys.argv[1])", json.dumps(data)]
            with patch.object(runner, "sandbox", return_value=cmd), patch.object(
                    oracle, "product", return_value=BOX):
                result = runner.attempt(Path(tmp), item, queries)
            self.assertEqual(result["state"], "ok", result)
            self.assertEqual(result["answers"]["5-below"], "unknown")
            self.assertIn("validation", result)


if __name__ == "__main__":
    unittest.main()
