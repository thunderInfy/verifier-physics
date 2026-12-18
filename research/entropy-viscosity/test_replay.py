"""Run from the repository root with python3 -B -S research/entropy-viscosity/test_replay.py."""

from copy import deepcopy
from fractions import Fraction as Q
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import unittest

from replay import POWERS, jump, replay


def batch(*args):
    program = Path(__file__).with_name("entropy_discovery.py")
    return json.loads(subprocess.check_output([sys.executable, "-B", "-S", program, *args]))


def check(data, failures=False):
    replay(StringIO(json.dumps(data)), failures)


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.default = batch()
        cls.failing = batch("--r", "1/6")

    def test_batches(self):
        check(self.default)
        check(self.failing, True)

    def test_scope(self):
        for data, mode in [(self.default[:-1], False), (self.default[::-1], False),
                           (self.default, True), (self.failing, False),
                           (batch("--r", "1/5"), True)]:
            with self.subTest(mode=mode, size=len(data)), self.assertRaises(ValueError):
                check(data, mode)
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            replay(StringIO(json.dumps(self.default).replace('"p": 2', '"p": 2, "p": 2')))

    def test_substituted_witness(self):
        data = deepcopy(self.failing)
        query = data[2]["parameter"]
        query["R"] = "1/4"
        residual = jump(6, query["L"], query["R"], query["r"])
        self.assertLess(residual, 0)
        query["residual"] = str(residual)
        with self.assertRaisesRegex(ValueError, "failure evidence"):
            check(data, True)

    def test_corruptions(self):
        for path, replacement in [
            ((2,), self.default[1]),
            ((2, "p"), 8),
            ((0, "p"), 2.0),
            ((0, "N", 0), True),
            ((1, "D", 1), 9),
            ((2, "N", 2), 2),
            ((2, "W", 1), 29),
            ((1, "negative_transform", 1), -99),
            ((1, "first_positive_index"), True),
            ((1, "endpoint"), "1/4"),
            ((0, "least_r_decimal", 0), "0.333333333333332"),
            ((1, "interior_decimal", 1), "0.106767094779486"),
            ((2, "a_decimal", 0), 0),
            ((2, "a_bracket"), self.default[1]["a_bracket"]),
            ((2, "a_bracket"), ["-1", "0"]),
            ((2, "a_bracket"), ["1/3", "1/0"]),
            ((2, "winners", 0, "orientation"), "increasing"),
            ((1, "winners", 0, "threshold"), "-h(a)"),
            ((2, "parameter", "residual"), "-1"),
            ((2, "parameter", "R"), "1/4"),  # Also violates, but changes the witness.
            ((1, "parameter", "satisfies"), 0),
            ((0, "parameter", "r"), "0"),
            ((0, "unknown"), 0),
        ]:
            with self.subTest(path=path, replacement=replacement):
                data = deepcopy(self.failing)
                parent = data
                for key in path[:-1]:
                    parent = parent[key]
                parent[path[-1]] = replacement
                with self.assertRaises(ValueError):
                    check(data, True)


class Jump(unittest.TestCase):
    def test_symmetries(self):
        for p in POWERS:
            for r in (Q(-3), Q(0), Q(2, 7)):
                for u in (-1, 0, Q(1, 2), 2):
                    self.assertEqual(jump(p, u, u, r), 0)
                for t in (Q(-1), Q(-1, 3), Q(0), Q(1, 4), Q(7, 8)):
                    b = (1-t)*(1-t**(p-1))/2
                    mean = Q(p-1, p+1)*(1-t**(p+1))/(1-t**(p-1))
                    h = (mean - (1+t*t)/2)/(1-t)
                    for L, R, threshold in [(1, t, h), (t, 1, -h)]:
                        self.assertEqual(jump(p, L, R, threshold), 0)
                        self.assertEqual(jump(p, L, R, r), b*(r-threshold))
                        self.assertEqual(jump(p, -L, -R, r), b*(r+threshold))
                        self.assertEqual(jump(p, -2*R, -2*L, r), 2**(p+1)*b*(r-threshold))

    def test_violations(self):
        for p in POWERS:
            self.assertEqual(jump(p, -1, 1, Q(1, p+1)), 0)
            self.assertGreater(jump(p, 1, -1, Q(1, p+1)), 0)
        self.assertEqual(jump(2, -1, 1, Q(1, 6)), Q(-1, 3))
        self.assertEqual(jump(4, -1, 1, Q(1, 6)), Q(-1, 15))
        self.assertGreater(jump(6, -1, 1, Q(1, 5)), 0)
        self.assertEqual(jump(6, 1, Q(1, 4), Q(1, 5)), Q(-38601, 2293760))

    def test_tight_six(self):
        # Differentiate the uncancelled a/b from the proof.
        def b(t):
            return (1-t)*(1-t**5)

        def stationary(t):
            a = 3-7*t**2+7*t**5-3*t**7
            return (-14*t+35*t**4-21*t**6)*b(t) + a*(1+5*t**4-6*t**5)

        # Check the displayed factorization through degree twelve.
        for t in range(13):
            poly = 3-2*t-19*t**2-52*t**3-55*t**4-28*t**5-13*t**6-6*t**7-3*t**8
            self.assertEqual(stationary(t), (1-t)**4 * poly)

        lo, hi = Q(0), Q(1)
        for _ in range(60):
            mid = (lo+hi)/2
            if stationary(mid) > 0:
                lo = mid
            else:
                hi = mid
        self.assertTrue(stationary(lo) > 0 > stationary(hi))
        low = (3-7*hi**2+7*lo**5-3*hi**7)/(14*b(lo))
        high = (3-7*lo**2+7*hi**5-3*lo**7)/(14*b(hi))
        self.assertTrue(Q("0.259721745275253") < lo < hi < Q("0.259721745275254"))
        self.assertTrue(Q("0.244970250757065") < low < high < Q("0.244970250757066"))


if __name__ == "__main__":
    unittest.main()
