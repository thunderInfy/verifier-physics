"""Structural checks on known inputs and point tests on synthetic data only."""

import json
import unittest
from fractions import Fraction as Q
from pathlib import Path

from nodepy import rk
from sympy import Rational
from physverify.schemes import ssp

from pilot import check_environment, conversion_errors, prepare
from probes import canonical, nonnegative

CASES = json.loads(Path(__file__).with_name("known-pilot.json").read_text())
SIZES = (3, 4, 6, 8, 12)


class Inputs(unittest.TestCase):
    def test_inputs_and_cast(self):
        self.assertEqual(list(CASES), [
            "forward_euler", "ssprk22", "ssprk33", "explicit_midpoint", "rk4",
            *(f"ssp_{s}_2" for s in SIZES), "boundary_plus", "boundary_minus"])
        for name, data in CASES.items():
            with self.subTest(name=name):
                self.assertEqual(set(data), {"A", "b"})
                method, node = prepare(data)
                self.assertEqual(sum(map(Q, data["b"])), 1)
                if name in ssp.METHODS:
                    self.assertEqual(ssp.method_K(method)[0], ssp.method_K(name)[0])
                dA, db = conversion_errors(node)
                for label, errors in (("A", sum(dA, [])), ("b", db)):
                    peak = max(map(abs, errors))
                    self.assertLessEqual(peak, Q(1, 2**53))
                    if peak:
                        print(name, label, "max absolute cast error", peak)

    def test_family(self):
        for s in SIZES:
            data = CASES[f"ssp_{s}_2"]
            _, node = prepare(data)
            native = rk.SSPRK2(s)
            self.assertTrue(all(x.is_Rational for x in (*native.A.flat, *native.b.flat)))
            self.assertEqual(node.A.tolist(), native.A.tolist())
            self.assertEqual(node.b.tolist(), native.b.tolist())
            self.assertEqual(data["A"], [[str(Q(int(j < i), s - 1)) for j in range(s)]
                                         for i in range(s)])
            self.assertEqual(data["b"], [str(Q(1, s))] * s)
            self.assertEqual(sum(Q(x) * Q(y) for x, y in zip(node.b, node.c)), Q(1, 2))

    def test_perturbations(self):
        self.assertEqual(CASES["explicit_midpoint"],
                         {"A": [["0", "0"], ["1/2", "0"]], "b": ["0", "1"]})
        for name, sign in (("boundary_plus", 1), ("boundary_minus", -1)):
            t = Q(sign, 10**10)
            self.assertEqual(CASES[name]["A"], [["0", "0"], ["1/2", "0"]])
            self.assertEqual(CASES[name]["b"], [str(t), str(1 - t)])

    def test_reject_float_and_implicit(self):
        with self.assertRaises(ValueError):
            prepare({"A": [["0"]], "b": [1.0]})
        with self.assertRaises(ValueError):
            prepare({"A": [["1"]], "b": ["1"]})


class Synthetic(unittest.TestCase):
    def test_internal_stage(self):
        data = {"A": [["0", "0"], ["2", "0"]], "b": ["3/4", "1/4"]}
        method, node = prepare(data)
        for r in (Q(3, 8), Q(1, 2), Q(5, 8)):
            v, B, P = canonical(data, r)
            self.assertEqual(v, [1, 1 - 2*r, 1 - r + r*r/2])
            self.assertEqual(B[-1], [Q(3, 4) - r/2, Q(1, 4), 0])
            self.assertEqual(nonnegative(v, P), r <= Q(1, 2))
            self.assertEqual((v, P), ssp.am_at(ssp.method_K(method)[0], r))
            d, alpha = node.canonical_shu_osher_form(Rational(r.numerator, r.denominator))
            self.assertTrue(all(x.is_Rational for x in (*d.flat, *alpha.flat)))
            self.assertEqual((v, P), (d.tolist(), alpha.tolist()))

    def test_point_tolerance(self):
        data = {"A": [["0", "0"], ["2", "0"]], "b": ["3/4", "1/4"]}
        _, node = prepare(data)
        r = Q(1, 2) + Q(1, 2**35)
        v, B, P = canonical(data, r)
        self.assertEqual(v[1], -Q(1, 2**34))
        self.assertFalse(nonnegative(v, P))
        self.assertEqual(node._is_absolutely_monotonic(float(r), 3e-16), 0)
        self.assertEqual(node._is_absolutely_monotonic(float(r), 1e-9), 1)

    def test_output_and_origin(self):
        data = {"A": [["0", "0"], ["1/4", "0"]], "b": ["1/8", "7/8"]}
        v, B, P = canonical(data, Q(1))
        self.assertEqual(P[-1][0], Q(-3, 32))
        self.assertFalse(nonnegative(v, P))
        data["b"] = ["-1/8", "9/8"]
        v, B, P = canonical(data, Q(0))
        self.assertTrue(nonnegative(v, P))
        self.assertFalse(nonnegative(v, B))


if __name__ == "__main__":
    check_environment()
    unittest.main(verbosity=2)
