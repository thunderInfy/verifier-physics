"""Focused controls for the combined stdin replay."""

import subprocess
import unittest
from fractions import Fraction as Q
from unittest.mock import patch

import check_sharp as sharp


class Sharp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = sharp.rays.discover()

    def test_kernel_and_reports(self):
        self.assertEqual(self.data[0], Q(1, 3))
        with patch.object(subprocess, "run", wraps=subprocess.run) as lean:
            report = sharp.check(self.data)
        source = lean.call_args.kwargs["input"]
        self.assertTrue(source.startswith(sharp.rays.source(*self.data)))
        self.assertEqual(source.count(b"def cert : Certificate"), 1)
        for name in ("sharp", "step_iff", "Local.certified", "Local.target_i", "Local.target_ii"):
            line = (f"'NumSpec.Sectors.{name}' depends on axioms: "
                    "[propext, Classical.choice, Quot.sound]")
            self.assertIn(line, report.splitlines())
            with self.subTest(name=name), patch.object(subprocess, "run") as lean:
                for replacement in ("", line + " extra", line + "\nextra"):
                    lean.return_value.stdout = report.replace(line, replacement).encode()
                    with self.assertRaisesRegex(ValueError, "unexpected Lean report"):
                        sharp.check(self.data)

    def test_malformed_slots_never_reach_lean(self):
        radius, z, l, r = self.data
        with patch.object(subprocess, "run") as lean:
            for bad in ((float(radius), z, l, r), (radius, z[:2], l, r),
                        (radius, z, l, ("1/2", *r[1:]))):
                with self.assertRaises(ValueError):
                    sharp.check(bad)
            lean.assert_not_called()

    def test_wrong_radius_fails_combined_acceptance(self):
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            sharp.check((Q(1, 4), *self.data[1:]))
        self.assertIn("error: Tactic `decide` failed for proposition\n"
                      "  certify Paper.localFlux cert = true", failure.exception.stdout.decode())


if __name__ == "__main__":
    unittest.main()
