"""Exercise semantic checks after the outer archive seal has been checked."""

import sys
import unittest

import offline


class Replay(unittest.TestCase):
    def setUp(self):
        self.archive = offline.load()
        self.values = self.archive["returns"]

    def reject(self, message):
        with self.assertRaisesRegex(ValueError, message):
            offline.reconstruct(self.archive)

    def test_complete(self):
        offline.reconstruct(self.archive)
        self.assertFalse({"nodepy", "physverify", "pilot"} & sys.modules.keys())

    def test_repeated_attempt(self):
        self.archive["raw"][1] = self.archive["raw"][0]
        self.reject("schedule")

    def test_missing_replay(self):
        self.archive["replay"].pop()
        self.reject("shorter|longer")

    def test_wrong_source(self):
        self.archive["replay"][0][0]["source_index"] = 0
        self.reject("schedule")

    def test_estimate(self):
        self.values["nodepy.7ff0000000000000"]["bits"] = "3ff0000000000000"
        self.reject("estimate")

    def test_different_valid_estimate(self):
        self.archive["raw"][0][1] = "nodepy.3ff0000000000000"
        self.reject("raw.jsonl digest")

    def test_altered_cost(self):
        self.archive["replay"][0][self.archive["columns"].index("rss_kib")] += 1
        self.reject("replay.jsonl digest")

    def test_enclosure(self):
        value = self.values["numspec.boundary_plus"]
        value["hi"] = value["lo"]
        self.reject("enclosure")

    def test_witness(self):
        self.values["numspec.rk4"]["witness"]["stages"][-1] = "0"
        self.reject("stages")

    def test_missing_optional_witness(self):
        self.values["numspec.forward_euler"]["witness"] = None
        self.reject("replay disagreement")

    def test_certificate(self):
        self.values["numspec.forward_euler"]["certificate"]["beta"][0][0] = "2"
        self.reject("canonical form")

    def test_output_claim(self):
        self.values["replay.rk4"]["witness"]["negative_output"] = False
        self.reject("replay disagreement")

    def test_rounded_point(self):
        self.values["point.ssp_12_2.11"]["rounded"]["vB"] = True
        self.reject("point predicates")

    def test_recorded_decision(self):
        self.values["point.ssp_12_2.11"]["native"][0]["accepted"] = False
        self.reject("raw.jsonl digest")

    def test_generation(self):
        self.values["generation.rk4"]["result_sha256"] = "0"*64
        self.reject("generation digest")


if __name__ == "__main__":
    unittest.main()
