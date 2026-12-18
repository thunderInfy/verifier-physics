"""Focused discovery and serialization controls, including a failed kernel replay."""

import subprocess
import unittest
from fractions import Fraction as Q
from unittest.mock import patch

import check_rays as rays


class Rays(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = rays.discover()

    def test_discovery_and_kernel(self):
        self.assertEqual(self.data, (
            Q(1, 3), (1, -1, 1), (Q(2, 5), Q(-9, 10), Q(2, 5)),
            (Q(2, 5), Q(-7, 10), Q(2, 5)),
        ))
        with patch.object(subprocess, "run", wraps=subprocess.run) as lean:
            rays.check(self.data)
        source = lean.call_args.kwargs["input"]
        self.assertIn(rays.TARGET.read_bytes(), source)
        self.assertIn(b"""  radius := 1 / 3
  z := (1 / 1, -1 / 1, 1 / 1)
  l := (2 / 5, -9 / 10, 2 / 5)
  r := (2 / 5, -7 / 10, 2 / 5)""", source)

    def test_malformed_slots(self):
        radius, z, l, r = self.data
        with patch.object(subprocess, "run") as lean:
            for bad in (True, 1.0, "1/3", "1) end", None):
                with self.assertRaises(ValueError):
                    rays.check((bad, z, l, r))
                with self.assertRaises(ValueError):
                    rays.check((radius, z, l, (bad, *r[1:])))
            with self.assertRaises(ValueError):
                rays.check((radius, z[:2], l, r))
            lean.assert_not_called()

    def test_missing_report(self):
        with patch.object(subprocess, "run") as lean:
            lean.return_value.stdout = b""
            with self.assertRaisesRegex(ValueError, "unexpected Lean report"):
                rays.check(self.data)

    def test_wrong_radius_reaches_kernel(self):
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            rays.check((Q(1, 4), *self.data[1:]))
        log = failure.exception.stdout.decode()
        self.assertIn("error: Tactic `decide` failed for proposition\n"
                      "  check Paper.localFlux cert = true", log)


if __name__ == "__main__":
    unittest.main()
