"""Focused snapshot, transport and Lean checks for the two inputs."""

import json
import subprocess
import unittest
from fractions import Fraction as Q
from unittest.mock import patch

import check_file as file


class File(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(file, "PAPER", wraps=file.PAPER) as path, \
                patch.object(file, "infer", wraps=file.infer) as infer:
            cls.paper, cls.synthetic = file.inputs()
        cls.read = path.read_bytes
        cls.searches = infer.call_args_list

    def test_snapshot(self):
        self.read.assert_called_once_with()
        raw, word, cert = self.paper
        self.assertEqual(raw, file.PAPER.read_bytes())
        self.assertTrue(raw.endswith(b"}\n"))
        self.assertEqual(cert[0], Q(1, 3))
        altered = word + b"+(uL+abs(uL))*(uL-uR)/8"
        self.assertEqual(self.synthetic[:2], (raw.replace(word, altered), altered))
        self.assertEqual(self.synthetic[2][0], Q(4, 15))
        for call, (data, candidate, _) in zip(self.searches, (self.paper, self.synthetic), strict=True):
            obj = json.loads(data)
            self.assertEqual(candidate, obj["scheme"]["numerical_flux"].encode("ascii"))
            del obj["claims"]["monotone_cfl"]
            self.assertEqual(call.args, (obj,))
            self.assertEqual(call.kwargs, {})

    def test_duplicate(self):
        raw = self.paper[0].replace(b"{", b'{"na\\u006de":"duplicate",', 1)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            file.discover(raw)

    def test_data_only(self):
        raw, word, cert = self.paper
        attack = b'"]\nend\n#exit --\x00\xff'
        block = file.data(raw + attack, attack, cert)
        self.assertNotIn(attack, block)
        self.assertIn(str(list(raw + attack)).encode(), block)
        self.assertIn(str(list(attack)).encode(), block)
        _, z, left, right = cert
        with patch.object(subprocess, "run") as lean:
            for bad in (None, True, 1, 0.5, "1 / 3", attack, attack.decode("latin1")):
                for invalid in ((bad, z, left, right), (cert[0], z, left, (*right[:2], bad))):
                    with self.assertRaises(ValueError):
                        file.replay((raw, word, invalid), self.synthetic)
            for inputs in ((raw, list(word), cert), (bytearray(raw), word, cert),
                           (raw, word, cert[:3]), (raw, word, (cert[0], z[:2], left, right))):
                with self.assertRaises(ValueError):
                    file.replay(inputs, self.synthetic)
            lean.assert_not_called()

    def test_kernel(self):
        with patch.object(subprocess, "run", wraps=subprocess.run) as lean:
            report = file.replay(self.paper, self.synthetic)
        source = lean.call_args.kwargs["input"]
        for path in ("Checker.lean", *file.FILES, "Bridge.lean", file.TARGET):
            self.assertEqual(source.count((file.HERE.parent / path).read_bytes()), 1)
        for raw, word, cert in (self.paper, self.synthetic):
            self.assertIn(f"def bytes : List ℕ := {list(raw)}\n".encode(), source)
            self.assertIn(f"def word : List ℕ := {list(word)}\n".encode(), source)
            self.assertIn(f"  radius := {cert[0].numerator} / {cert[0].denominator}\n".encode(), source)
        with patch.object(subprocess, "run") as lean:
            for bad in ("", report + report, report.replace("File.sound", "missing"),
                        report.replace("Quot.sound", "extra")):
                lean.return_value.stdout = bad.encode()
                with self.assertRaisesRegex(ValueError, "unexpected Lean report"):
                    file.replay(self.paper, self.synthetic)

    def test_kernel_rejects_wrong_binding_and_invalid_radius(self):
        # Keep the parsed spelling and valid paper certificate. Change only the claim bytes.
        raw, word, cert = self.paper
        changed = raw.replace(b'"1/2"', b'"1/4"')
        self.assertNotEqual(changed, raw)
        other, flux, second = self.synthetic
        corrupt = (Q(1, 4), *second[1:])
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            file.replay((changed, word, cert), (other, flux, corrupt))
        log = failure.exception.stdout.decode()
        rejected = "error: Tactic `decide` proved that the proposition\n  check bytes word cert = true\nis false"
        invalid = "error: Tactic `decide` failed for proposition\n  check bytes word cert = true"
        self.assertIn(rejected, log)
        self.assertIn(invalid, log)
        self.assertLess(log.index(rejected), log.index(invalid))


if __name__ == "__main__":
    unittest.main()
