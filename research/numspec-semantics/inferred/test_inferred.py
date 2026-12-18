"""Focused integration tests. Run with the same LEAN_PATH as check.py."""

import subprocess
import unittest
from copy import deepcopy
from fractions import Fraction as Q
from unittest.mock import patch

import check


class Inferred(unittest.TestCase):
    c, lam = Q(17, 50), Q(7, 3)

    @classmethod
    def setUpClass(cls):
        cls.source = check.read(check.PAPER)
        cls.spec = check.remove_bound(cls.source)
        cls.cert = check.infer.infer(cls.spec)
        cls.result = check.verify.verify(cls.spec, cls.cert)
        cls.pair = check.verify.witness(cls.spec, cls.cert, cls.c, cls.lam)

    def test_requests(self):
        for c, lam in [(self.c, self.lam), (Q(2, 5), Q(5, 11))]:
            with self.subTest(c=c, lam=lam):
                pair = check.verify.witness(self.spec, self.cert, c, lam)
                with patch.object(subprocess, "run", wraps=subprocess.run) as lean:
                    check.check_pair(self.spec, pair, c, lam)
                source = lean.call_args.kwargs["input"].decode()
                self.assertIn(check.TARGET.read_text(), source)
                self.assertIn(f"def bound : ℚ := {c.numerator} / {c.denominator}", source)
                self.assertIn(f"def ratio : ℚ := {lam.numerator} / {lam.denominator}", source)
                for name in ("u", "v"):
                    coords = ", ".join(f"{x.numerator} / {x.denominator}" for x in map(Q, pair[name]))
                    self.assertIn(f"def {name} : Triple ℚ := ({coords})", source)

    def test_source(self):
        self.assertEqual(self.spec["claims"], {})
        for change in [
            {"scheme": {"numerical_flux": check.FLUX + "+0"}},
            {"scheme": {**self.spec["scheme"], "restriction": "positive"}},
            {"pde": {"flux": "u^2/2", "domain": "positive"}},
            {"named_claims": []}, {"claims": {}}, {"claims": {"monotone_cfl": "2/4"}},
            {"restrictions": []},
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                check.remove_bound({**self.source, **change})

    def test_replay_and_boundary(self):
        for change in [{"flux": check.FLUX + "+0"}, {"radius": "0"}, {"cells": {}}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                check.verify.verify(self.spec, {**self.cert, **change})
        with self.assertRaisesRegex(ValueError, "above a finite radius"):
            check.verify.witness(self.spec, self.cert, self.result.radius, self.lam)
        for lam in [Q(0), Q(-1)]:
            with self.subTest(lam=lam), self.assertRaises(ValueError):
                check.verify.witness(self.spec, self.cert, self.c, lam)

    def test_invalid_request(self):
        for s in ["34/100", "01", "-0", "2/1", "1.0", "1/0", "1 ", "3) end", 1, True]:
            with self.subTest(s=s), self.assertRaises(ValueError):
                check.canonical(s)

    def test_bad_evidence_before_lean(self):
        u = self.pair["u"]
        changes = [
            {"c": "1/2"}, {"lambda": "1"}, {"c": "34/100"}, {"lambda": "14/6"},
            {"flux": check.FLUX}, {"target": "other"}, {"H": ["0", "0"]},
            {"u": u[:2]}, {"v": None},
        ]
        for x in [0.5, False, "0" + u[0], u[0] + ") end", "1/0"]:
            changes.append({"u": [x, *u[1:]]})
        with patch.object(subprocess, "run") as lean:
            for change in changes:
                with self.subTest(change=change), self.assertRaises(ValueError):
                    check.check_pair(self.spec, {**self.pair, **change}, self.c, self.lam)
            lean.assert_not_called()

    def test_missing_lean_report(self):
        with patch.object(subprocess, "run") as lean:
            lean.return_value.stdout = b""
            with self.assertRaisesRegex(ValueError, "unexpected Lean report"):
                check.check_pair(self.spec, self.pair, self.c, self.lam)

    def test_no_drop_reaches_kernel(self):
        equal = deepcopy(self.pair)
        equal["v"] = equal["u"].copy()
        equal["H"][1] = equal["H"][0]
        with self.assertRaisesRegex(ValueError, "unconfirmed drop"):
            check.check_pair(self.spec, equal, self.c, self.lam)
        with patch.object(check.verify, "replay_pair"):
            with self.assertRaises(subprocess.CalledProcessError) as failure:
                check.check_pair(self.spec, equal, self.c, self.lam)
        log = failure.exception.stdout.decode()
        self.assertEqual(log.count("error:"), 1, log)
        self.assertIn("error: Tactic `decide` failed for proposition\n"
                      "  check { flux := Paper.localFlux, bound := bound } "
                      "{ lam := ratio, u := u, v := v } = true", log)


if __name__ == "__main__":
    unittest.main()
