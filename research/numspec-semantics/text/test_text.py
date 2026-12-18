"""Focused file binding and kernel checks, with the same LEAN_PATH as check.py."""

import json
import subprocess
import unittest
from unittest.mock import patch

import check


class Text(unittest.TestCase):
    data = check.PAPER.read_text(encoding="utf-8")
    obj = json.loads(data)
    raw = obj["scheme"]["numerical_flux"]

    def test_paper(self):
        raw = check.extract(self.data)
        self.assertEqual(raw, self.raw)
        with patch.object(subprocess, "run", wraps=subprocess.run) as lean:
            check.replay(raw)
        source = lean.call_args.kwargs["input"].decode()
        self.assertIn(f"def codes : List ℕ := {list(raw.encode('ascii'))}\n", source)

    def test_shape(self):
        for change in [
            {"extra": 0}, {"pde": {"flux": "u"}}, {"claims": {}}, {"name": "changed"},
            {"named_claims": []}, {"scheme": None}, {"scheme": {}},
            {"scheme": {"numerical_flux": self.raw, "restriction": "positive"}},
            {"scheme": {"numerical_flux": 2}}, {"scheme": {"numerical_flux": "uℒ"}},
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                check.extract(json.dumps({**self.obj, **change}))

    def test_duplicates(self):
        for data in [
            self.data.replace("{", '{"name":"ignored",', 1),
            self.data.replace('"numerical_flux":', r'"numerical_\u0066lux":"uL","numerical_flux":'),
        ]:
            with self.assertRaisesRegex(ValueError, "duplicate"):
                check.extract(data)

    def test_data_only(self):
        raw = 'uL"]\nend\n#exit --'
        self.assertEqual(check.extract(json.dumps({
            **self.obj, "scheme": {"numerical_flux": raw},
        })), raw)
        self.assertNotIn(raw.encode(), check.source(raw))
        self.assertIn(str(list(raw.encode())).encode(), check.source(raw))

    def test_missing_reports(self):
        with patch.object(subprocess, "run") as lean:
            lean.return_value.stdout = b""
            with self.assertRaisesRegex(ValueError, "unexpected Lean report"):
                check.replay(self.raw)

    def test_wrong_binding_reaches_lean(self):
        # Same compiled Flux, different spelling. Only exact_codes should fail.
        changed = self.data.replace(self.raw, f"({self.raw})")
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            check.replay(check.extract(changed))
        log = failure.exception.stdout.decode()
        self.assertEqual(log.count("error:"), 1, log)
        self.assertIn("error: Tactic `decide` proved that the proposition\n"
                      "  codes = List.map Char.toNat original\nis false", log)


if __name__ == "__main__":
    unittest.main()
