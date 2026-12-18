"""Offline regression checks on the archive, with in-memory mutations only."""
import json
import unittest
from fractions import Fraction as Q
from unittest.mock import patch

import replay


def load():
    return json.loads((replay.HERE / "primary.json").read_bytes())


class Archive(unittest.TestCase):
    def test_reconstruction(self):
        with patch("subprocess.Popen", side_effect=AssertionError("unexpected process")):
            files, unique, findings = replay.replay(load())
        self.assertEqual(len(files), 38)
        self.assertEqual(sum(g["planned_pairs"] for g in unique.values()), 15)
        self.assertEqual(unique["sensitivity"]["joint_evidence"],
                         {"unknown/violation": 4, "numeric/inclusion": 6, "unknown/inclusion": 2})
        self.assertEqual(len(findings), 4)
        for stem, result in findings.items():
            periodic = "periodic" in stem
            self.assertEqual(result["misses"], [4, 5, 5, 7, 7, 7] if periodic
                             else [4, 4, 3, 4, 4, 5])
            self.assertEqual(result["post_hoc_product_misses"], [0, 6, 6, 8, 12, 11] if periodic
                             else [0, 5, 4, 5, 7, 6])
            self.assertLess(result["peaks"][1]["error"], 0)
            self.assertGreater(result["peaks"][5]["error"], 0)
            self.assertLess(-result["slack_min"][0], result["slack_max"][0])
            self.assertLess(result["slack_max"][0], Q(111, 10**18))
            self.assertEqual(result["post_hoc_limit"], dict(
                site=4, limit=Q(1897028753039137, 2251799813685248),
                specified_excess=Q(111, 1407374883553280000),
                stored_product_excess=Q(53654084520641141, 649037107316853453566312041152512)))

    def test_changed_records(self):
        for path, value, error in [
            (("accounting",), "", "warning"),
            (("provenance", "tree"), "", "freeze"),
            (("originals", "2-periodic-numspec.validation"), "", "manifest"),
            (("attempts", 0, "rep"), 2, "plan"),
            (("setup", "translation", "exit"), 1, "translation"),
            (("phases", "2-periodic-numspec", "proof", 0), -1.0, "duration"),
            (("attempts", 0, "cpu_s"), 10.0, "phase accounting"),
            (("attempts", 7, "validation", "wall_s"), 0.125, "attempts.json"),
            (("counts", "failures"), 1, "counts"),
            (("outputs", "dirichlet-numspec", "diagnostics", "proofs", 0, "status"), "", "proofs"),
            (("outputs", "periodic-phocus", "diagnostics", "cfl"), "", "CFL"),
            (("outputs", "dirichlet-numspec", "answers", "5-below", "initial", 0), "0", "validation"),
            (("outputs", "dirichlet-phocus", "answers", "5-equal", "status"), "numeric", "validation"),
            (("outputs", "periodic-phocus", "envelope_slack", 3, "lower"), "0", "validation"),
            (("outputs", "dirichlet-numspec", "rows", 2, 0, 0), "-1/10", "validation"),
        ]:
            with self.subTest(path=path):
                record = load()
                obj = record
                for key in path[:-1]:
                    obj = obj[key]
                obj[path[-1]] = value
                with self.assertRaisesRegex(ValueError, error):
                    replay.replay(record)

    def test_regenerated_files_are_bound_to_originals(self):
        import oracle

        validate = oracle.validate

        def extra_field(*args):
            return dict(validate(*args), extra=True)

        with patch.object(oracle, "validate", extra_field):
            with self.assertRaisesRegex(ValueError, "phocus.validation"):
                replay.replay(load())


if __name__ == "__main__":
    unittest.main()
