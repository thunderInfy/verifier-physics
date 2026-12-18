"""Structural schedule checks and tiny synthetic data only."""

from collections import Counter
from copy import deepcopy
from fractions import Fraction as Q
from math import inf, isqrt, nan
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from evidence import check
from plan import schedule
from probes import canonical
from process import attempt
from protocol import decode, digest, encode, estimate, inputs
from report import case_report, changes, difference
from runner import load_run, replays, run

TINY = dict(A=[["0", "0"], ["2", "0"]], b=["3/4", "1/4"])
SINGLE = dict(A=[["0"]], b=["2"])


def returned(data, lo, hi, r, C, binding):
    v, B, P = canonical(data, r)
    a = [[v[i]+P[i][0]] + P[i][1:i] for i in range(1, len(v))]
    b = [B[i][:i] for i in range(1, len(v))]
    ratio = min(x/y for u, w in zip(a, b) for x, y in zip(u, w) if y)
    return decode(encode(dict(method="the method", stages=len(b), binding=[binding], C=C,
                              lo=lo, hi=hi, r=r, witness=None,
                              certificate=dict(r=r, alpha=a, beta=b, ratio=ratio))))


def internal(push):
    result = returned(TINY, Q(1, 2), Q(1), Q(1, 2), Q(1, 2), "v_1")
    w = {"dt/tau": "1", "u0": "1", "F at the stage points": {"1": "-1", "-1": "1"},
         "F elsewhere": "F(x) = -x", "stages": ["1", "-1", "1/2"],
         "negative stage": 1, "is the new step": False, "entry": "v_1"}
    if push:
        w["pushed"] = "F(-1) lowered by 10 (x = -1 < 0 is outside S)"
        w["F at the stage points"]["-1"] = "-9"
        w["stages"][-1] = "-2"
        w["is the new step"] = True
    result["witness"] = w
    return result


class Evidence(unittest.TestCase):
    def test_internal_and_pushed(self):
        for pushed in (False, True):
            evidence = internal(pushed)
            result = check(TINY, evidence)
            self.assertEqual(result["status"], "proved")
            self.assertEqual(result["witness"]["internal"], [1])
            self.assertEqual(result["witness"]["negative_output"], pushed)
            for path, value in [
                (("certificate", "alpha", 1, 0), "-1"), (("certificate", "beta", 0, 0), "3"),
                (("certificate", "ratio"), "2"), (("certificate", "r"), 0.5),
                (("witness", "negative stage"), True), (("witness", "stages", 2), "1"),
                (("witness", "dt/tau"), "2"), (("witness", "is the new step"), not pushed),
                (("witness", "F elsewhere"), "other"), (("witness", "pushed"), "bad"),
                (("witness", "F at the stage points", "1"), "-2"),
                (("witness", "F at the stage points", "1/1"), "-1"),
                (("binding",), ["P_10"]), (("C",), "1/3")]:
                edited = deepcopy(evidence)
                target = edited
                for key in path[:-1]:
                    target = target[key]
                target[path[-1]] = value
                with self.subTest(path=path), self.assertRaises(ValueError):
                    check(TINY, edited)

    def test_loose_with_witness(self):
        q = Q(1, 4)
        loose = returned(SINGLE, q, Q(1), q, q, "v_1")
        loose["witness"] = {"dt/tau": "1", "u0": "1", "F at the stage points": {"1": "-1"},
                            "F elsewhere": "F(x) = -x", "stages": ["1", "-1"],
                            "negative stage": 1, "is the new step": True, "entry": "v_1"}
        self.assertEqual(check(SINGLE, loose)["status"], "unproved")

    def test_zero_and_enclosure(self):
        zero = dict(method="the method", stages=1, C="0", r="0", lo="0", hi="0",
                    witness=None, binding=["P_10"], reason="negative linear term")
        result = check(dict(SINGLE, b=["-2"]), zero)
        self.assertEqual(result["proof"]["immediate"][0]["degree"], 1)
        data = dict(A=[["0", "0"], ["1/8", "0"]], b=["1/2", "1/2"])
        # Output v has first root 8 - 4 sqrt(3).
        d = 2**70
        hi = 8-Q(isqrt(48*d*d), d)
        lo = hi-Q(1, d)
        enclosed = returned(data, lo, hi, Q(1), None, "v_2")
        proof = check(data, enclosed)["proof"]
        self.assertTrue(proof["lower"] and proof["upper"])
        self.assertEqual(proof["kind"], "enclosure")
        self.assertEqual(difference(Q(1), enclosed),
                         dict(signed_interval=[1-hi, 1-lo], distance=lo-1, width=hi-lo))
        self.assertEqual(difference(lo, enclosed)["distance"], 0)

    def test_diagnostic_children(self):
        point = attempt(dict(side="point", data=TINY, settings=dict(r="1/2")))
        self.assertEqual(point["status"], "ok")
        value = point["result"]
        self.assertTrue(value["exact"]["vP"])
        self.assertEqual(value["nodepy_aux"], dict(mixed=[], mismatches=[]))
        self.assertEqual(value["numspec"], dict(mixed=[], mismatches=[]))
        gen = attempt(dict(side="generation", data=TINY))
        self.assertEqual(set(gen["result"]["generation_ns"]), {"shu_osher_certificate", "class_witness"})
        native = attempt(dict(side="numspec", data=TINY))
        self.assertEqual(gen["result"]["result_sha256"], digest(encode(native["result"])))
        request = dict(side="replay", data=TINY, evidence=native["result"])
        self.assertEqual(check(TINY, native["result"])["status"], "proved")
        replay = attempt(request)
        self.assertEqual(replay["status"], "ok", replay)
        self.assertEqual(replay["result"]["status"], "proved")
        del request["evidence"]["certificate"]
        self.assertEqual(attempt(request)["status"], "rejected")


class Structure(unittest.TestCase):
    def test_plan(self):
        jobs = list(schedule(inputs(), False))
        self.assertEqual(Counter(j["budget"] for j in jobs),
                         dict(primary=96, cap=8, point=36, generation=12, sensitivity=144))
        self.assertEqual(len(list(replays([dict(job=j) for j in jobs]))), 48)
        for i, name in enumerate(inputs()):
            starts = []
            for rep in range(4):
                block = [j for j in jobs if j["case"] == name and j["rep"] == rep
                         and j["budget"] != "cap"]
                starts.append(block[0]["side"])
                self.assertEqual(starts[-1], ("nodepy", "numspec")[(rep+i)%2])
                self.assertEqual(set(j["side"] for j in block[:2]), {"nodepy", "numspec"})
                cells = [dict(j, binary=str(k), status="estimate")
                         for k, j in enumerate(block) if j["side"] == "nodepy"]
                self.assertEqual(len(list(changes(cells))), 4)
            self.assertEqual(starts.count("numspec"), 2)

    def test_denominators_and_changes(self):
        block = [j for j in schedule({"tiny": TINY}, False)
                 if j["rep"] == 0 and j["case"] == "tiny"]
        result = internal(False)
        replay, = replays([dict(job=j) for j in block])
        cells = iter((0.5, 0.25, 0., inf))
        rows = [dict(job=j, status="ok", result=result if j["side"] == "numspec"
                     else decode(encode(estimate(next(cells), 200)))) for j in block]
        rows.append(dict(job=replay, status="ok", result=check(TINY, result)))
        case = case_report(rows)
        self.assertEqual(case["comparable"], 1)
        pair = case["pairs"][0]
        self.assertEqual(pair["primary"]["difference"]["absolute"], 0)
        self.assertEqual([x["second_minus_first"] for x in pair["changes"]],
                         [Q(-1, 4), None, Q(-1, 2), None])
        rows[1] = dict(job=block[1], status="timeout")
        rows[-1] = dict(job=replay, status="missing")
        case = case_report(rows)
        self.assertEqual((case["attempted"], case["completed"], case["comparable"]), (1, 0, 0))
        self.assertEqual(case["pairs"][0]["exclusions"], [["missing-baseline", "timeout"]])

    def test_codec(self):
        for invalid in (b'{"a":0,"a":1}', b'NaN', b'Infinity', b'1e400'):
            with self.assertRaises(ValueError):
                decode(invalid)
        for value, status in ((inf, "cap-censored"), (-inf, "nonfinite"), (nan, "nonfinite"),
                              (0, "estimate"), (-0., "estimate"), (-1., "invalid")):
            self.assertEqual(decode(encode(estimate(value, 2)))["status"], status)
        self.assertEqual(estimate(-0., 2)["bits"], "8000000000000000")

    def test_failures(self):
        for cmd, status in [
            (["./absent"], "spawn"),
            ([sys.executable, "-c", "print('broken')"], "transport"),
            ([sys.executable, "-c", "exit(7)"], "exit"),
            ([sys.executable, "-c", "import time; print('partial', flush=True); time.sleep(5)"], "timeout")]:
            row = attempt(dict(side="nodepy"), command=cmd, limit=1)
            self.assertEqual(row["status"], status)
            self.assertEqual(sum(row["cost"]["phase_ns"].values()), row["cost"]["wall_ns"])
            if status == "timeout":
                self.assertGreater(row["cost"]["output_bytes"], 0)
                self.assertGreater(row["cost"]["rss_kib"], 0)

    def test_ledger(self):
        failure = attempt(dict(side="nodepy"), command=["./absent"])
        with TemporaryDirectory() as tmp, patch("runner.preflight", return_value=dict(status="ok")), \
                patch("runner.attempt", return_value=failure):
            folder = Path(tmp)/"smoke"
            run(folder, inputs(), True)
            with self.assertRaises(FileExistsError):
                run(folder, inputs(), True)
            path = folder/"raw.jsonl"
            _, rows, _, _ = load_run(folder, inputs())
            self.assertEqual(len(rows), 6)
            lines = path.read_bytes().splitlines(keepends=True)
            path.write_bytes(b"".join(lines[:-1]))
            with self.assertRaises(ValueError):
                load_run(folder, inputs())
            for edited in (lines[:2]+lines[3:], lines[:2]+lines[1:2]+lines[3:],
                           lines[:1]+lines[2:3]+lines[1:2]+lines[3:]):
                data = b"".join(edited)
                path.write_bytes(data)
                path.with_suffix(".sha256").write_text(digest(data)+"\n")
                with self.assertRaises(ValueError):
                    load_run(folder, inputs())
