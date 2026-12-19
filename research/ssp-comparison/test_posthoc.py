"""Check the deduction and its premises after archive validation."""

from copy import deepcopy
from fractions import Fraction as Q
from math import inf, nextafter
import unittest

import posthoc


class PostHoc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = posthoc.sealed_case()

    def setUp(self):
        self.pairs = deepcopy(self.case["pairs"])
        self.points = deepcopy(self.case["points"])
        self.primary = self.pairs[0]["primary"]

    def test_sealed(self):
        posthoc.check_returns(self.pairs)
        posthoc.check_points(self.points)
        self.assertEqual(posthoc.MID, Q(2883575, 262144))
        self.assertLess(posthoc.MID, Q(float(11 - Q(1, 10**12))))

    def test_repetition_coverage(self):
        self.pairs[-1]["rep"] = 0
        with self.assertRaisesRegex(ValueError, "repetitions"):
            posthoc.check_returns(self.pairs)
        self.pairs.pop()
        with self.assertRaisesRegex(ValueError, "repetitions"):
            posthoc.check_returns(self.pairs)

    def test_accuracy_coverage(self):
        cells = self.pairs[-1]["sensitivity"]
        tight = next(c for c in cells if c["settings"]["tol"] == 3e-16)
        tight["settings"]["acc"] = 1e-10
        with self.assertRaisesRegex(ValueError, "accuracies"):
            posthoc.check_returns(self.pairs)
        cells.remove(tight)
        with self.assertRaisesRegex(ValueError, "accuracies"):
            posthoc.check_returns(self.pairs)

    def test_search_premises(self):
        for change, error in [({"settings": dict(self.primary["settings"], rmax=100)}, "bounds"),
                              ({"status": "cap-censored"}, "censored"),
                              ({"raw": "inf"}, "finite"),
                              ({"binary": "11"}, "binary")]:
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, error):
                pairs = deepcopy(self.pairs)
                pairs[0]["primary"].update(change)
                posthoc.check_returns(pairs)

    def test_open_grid_cell(self):
        for index, direction in [(115342, inf), (115343, -inf)]:
            edge = index * 200 / 2**21
            for x in (edge, nextafter(edge, -direction)):
                self.primary.update(raw=repr(x), binary=str(Q(x)))
                with self.assertRaisesRegex(ValueError, "interior"):
                    posthoc.check_returns(self.pairs)
            inside = nextafter(edge, direction)
            self.primary.update(raw=repr(inside), binary=str(Q(inside)))
            posthoc.check_returns(self.pairs)

    def test_near_requires_strict_acceptance(self):
        native = self.points[0]["native"]
        native[0]["accepted"] = False
        with self.assertRaisesRegex(ValueError, "acceptance"):
            posthoc.check_points(self.points)
        native.pop(0)
        with self.assertRaisesRegex(ValueError, "acceptance"):
            posthoc.check_points(self.points)

    def test_endpoint_separate(self):
        self.points[1]["predicates"]["rounded"][1] = True
        with self.assertRaisesRegex(ValueError, "predicates"):
            posthoc.check_points(self.points)
        self.points.pop(1)
        with self.assertRaisesRegex(ValueError, "point record"):
            posthoc.check_points(self.points)


if __name__ == "__main__":
    unittest.main()
