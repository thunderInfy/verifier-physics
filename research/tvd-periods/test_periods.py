"""Small finite checks of the theorem, witness construction and rejection paths."""

import copy
import itertools
import json
import math
import unittest

from discover import detecting_lengths, discover
from replay import MAX_BYTES, MAX_PERIOD, check_upper, parse, replay, scaled_tv


def counter(xs, s):
    return [(x, -1 if x == s else 2) for x in xs]


class PeriodTests(unittest.TestCase):
    def verify(self, xs, h, j):
        proof = discover(xs)
        self.assertEqual(replay(xs, parse(json.dumps(proof).encode())), (h, j))
        return proof

    def test_consecutive(self):
        for k in range(2, 13):
            period = {2: 2, 3: 4}.get(k, 2 * k)
            self.verify(list(range(k)), period, period)

    def test_sparse(self):
        xs = [0, 1, 2, 5]
        proof = self.verify(xs, 6, 8)
        self.assertEqual(proof["H_blocks"], [[4, 2], [5, 1], [4, 2], [6, 3]])
        self.assertEqual(proof["J_lengths"], [2, 1, 2, 3])
        self.assertEqual(proof["H_miss"], 5)
        self.assertEqual(proof["J_misses"][-2:], [0, 2])
        for shift in [-10**70, -3, 11]:
            moved = self.verify([x + shift for x in reversed(xs)], 6, 8)
            self.assertEqual(moved["H_blocks"], proof["H_blocks"])
            self.assertEqual(moved["J_lengths"], proof["J_lengths"])
            self.assertEqual(moved["J_misses"], [s + shift for s in proof["J_misses"]])
        self.verify([-x for x in xs], 6, 8)

    def test_nonmonotone(self):
        xs = [0, 1, 2, 3, 9]
        self.verify(xs, 10, 10)
        for s in xs:
            self.assertIn(5, detecting_lengths(xs, s, 10))
        self.assertFalse(detecting_lengths(xs, 0, 11))
        stencil = counter(xs, 0)
        self.assertGreater(scaled_tv(stencil, 10, 5), 14)
        for d in range(1, 11):
            self.assertLessEqual(scaled_tv(stencil, 11, d), 14)

    def test_fold(self):
        xs = [0, 2]
        self.verify(xs, 3, 3)
        self.assertEqual(scaled_tv(counter(xs, 0), 2, 1), 2)
        self.assertEqual(scaled_tv(counter(xs, 0), 3, 1), 6)

    def test_all_small_supports(self):
        # Every nontrivial subset of 0..5 up to translation. Recover both
        # optima from actual failures, checking even periods beyond J.
        for k in range(2, 7):
            for tail in itertools.combinations(range(1, 6), k - 1):
                xs = [0, *tail]
                first = {}
                sufficient = []
                for n in range(2, 2 * (xs[-1] + 1) + 1):
                    seen = set()
                    for s in xs:
                        failures = {d for d in range(1, n)
                                    if scaled_tv(counter(xs, s), n, d) > 2 * (2 * k - 3)}
                        self.assertEqual(failures, detecting_lengths(xs, s, n), (xs, s, n))
                        for d in range(1, n):
                            if d in failures:
                                check_upper(xs, s, n, d)
                            else:
                                with self.assertRaises(ValueError):
                                    check_upper(xs, s, n, d)
                        if failures:
                            first.setdefault(s, n)
                            seen.add(s)
                    if len(seen) == k:
                        sufficient.append(n)
                self.verify(xs, max(first.values()), min(sufficient))

    def test_signed_grid(self):
        # Include simultaneous negatives, folding, and zero coefficients.
        xs = [-2, -1, 0, 3]
        for n in range(2, 13):
            lengths = [detecting_lengths(xs, s, n) for s in xs]
            for weights in itertools.product(range(-2, 4), repeat=4):
                if sum(weights) != 1:
                    continue
                stencil = list(zip(xs, weights))
                failed = {d for d in range(1, n) if scaled_tv(stencil, n, d) > 2}
                for a, choices in zip(weights, lengths):
                    if a < 0:
                        self.assertTrue(choices <= failed)
                if min(weights) >= 0:
                    self.assertFalse(failed)
                if n == 12:
                    self.assertEqual(6 in failed, min(weights) < 0)

    def test_wide_gaps(self):
        self.verify([0, 10**100 + 1], 2, 2)
        with self.assertRaisesRegex(ValueError, "no sufficient"):
            discover([0, math.lcm(*range(1, MAX_PERIOD + 1))])


class RejectionTests(unittest.TestCase):
    def setUp(self):
        self.xs = [0, 1, 2, 5]
        self.proof = discover(self.xs)

    def reject(self, **changes):
        with self.assertRaises(ValueError):
            replay(self.xs, {**self.proof, **changes})

    def test_forged_upper(self):
        self.reject(H=5, H_blocks=[[4, 2], [5, 1], [4, 2], [5, 2]])
        self.reject(J=7, J_lengths=[2, 1, 2, 3], J_misses=self.proof["J_misses"][:-1])
        self.reject(H_blocks=[[4, 2], [5, 1], [4, 2], [7, 3]])
        self.reject(J_lengths=[2, 1, 2, 0])

    def test_forged_lower(self):
        self.reject(H_miss=0)  # fails at (4,2), passes period 5
        self.reject(J_misses=[0, 0, 1, 0, 0, 5])
        # Valid upper bounds, invalid optimality. All four J lengths also work at 9.
        with self.assertRaisesRegex(ValueError, "fails"):
            replay(self.xs, dict(self.proof, H=7))
        with self.assertRaisesRegex(ValueError, "fails"):
            replay(self.xs, dict(self.proof, J=9, J_misses=self.proof["J_misses"] + [0]))

    def test_schema(self):
        for name in self.proof:
            partial = self.proof.copy()
            del partial[name]
            with self.assertRaises(ValueError):
                replay(self.xs, partial)
        self.reject(extra=0)
        self.reject(offsets=self.xs[::-1])
        self.reject(H=6.0)
        self.reject(J=MAX_PERIOD + 1)
        self.reject(H_miss=4)
        self.reject(H_blocks=[[4, 2]] * 3)
        self.reject(J_lengths=[2, True, 2, 3])
        self.reject(J_misses=[False, 0, 1, 0, 0, 2])
        self.reject(J_misses=[0])
        forged = copy.deepcopy(self.proof)
        forged["H_blocks"][1][1] = True
        with self.assertRaises(ValueError):
            replay(self.xs, forged)
        with self.assertRaises(ValueError):
            replay([1, 2, 3, 6], self.proof)

    def test_inputs(self):
        for bad in [None, {}, "01", [], [1], [0, 0], [False, 1], [0, 1.0],
                    [1, []], ["0", 1], [0, 10**128], list(range(65))]:
            with self.assertRaises(ValueError):
                discover(bad)
            self.reject(offsets=bad)
        for raw in [b'{"J":8,"J":8}', b"1e0", b"NaN", b"Infinity", b"[]x",
                    bytes([255]), b" " * MAX_BYTES + b"0"]:
            with self.assertRaises(ValueError):
                parse(raw)


if __name__ == "__main__":
    unittest.main()
