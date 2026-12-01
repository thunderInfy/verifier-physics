"""The verdict entries of the later-readings runner carry each deciding check's status, detail and witness
(`checks`), beside the claim verdict's fields, which are unchanged (docs/FAULTS.md, the row on a refutation
recorded without its witness). The runner's group path (`run_group`) runs here on specs written in this file, at
the checker of this checkout, with an empty Lean store; no file of benchmark/later_readings is read."""

import copy
import importlib.util
import json
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import reconstruction, reconstruction_lean, schemes
from physverify.schemes import bench, lean_cert

ROOT = Path(__file__).resolve().parent.parent


def _load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


L = _load("run_later_checks_under_test", ROOT / "benchmark" / "run_later.py")
ML = _load("measure_lean_checks_under_test", ROOT / "papers" / "scheme-claims" / "measure_lean.py")
P = {"schemes": schemes, "bench": bench, "lean_cert": lean_cert, "reconstruction": reconstruction,
     "reconstruction_lean": reconstruction_lean, "ML": ML, "store": {"theorems": {}}}

# the classical third-order SSP Runge-Kutta method in Shu-Osher form; its SSP coefficient is C = 1
SSPRK33 = {"shu_osher": {"alpha": [["1"], ["3/4", "1/4"], ["1/3", "0", "2/3"]],
                         "beta": [["1"], ["0", "1/4"], ["0", "0", "2/3"]]}}


def coefficient(value: str) -> dict:
    return {"name": f"SSPRK(3,3): C = {value}",
            "claims": {"ssp_coefficient": {"method": SSPRK33, "relation": "=", "value": value}}}


# every 3-stage Shu-Osher form with |beta_ik| <= alpha_ik: negative betas are let in, so the class is not SSP at c = 1
ABS_RATIO = {"name": "3-stage Shu-Osher forms with |beta_ik| <= alpha_ik",
             "claims": {"ssp_class": {"stages": 3, "c": "1", "families": ["alpha_nonneg", "alpha_row_sums_1", "abs_ratio_c"]}}}
RATIO = {"name": "3-stage Shu-Osher forms with 0 <= beta_ik <= alpha_ik",
         "claims": {"ssp_class": {"stages": 3, "c": "1", "families": ["alpha_nonneg", "beta_nonneg", "alpha_row_sums_1", "ratio_c"]}}}


def group(tmp_path, name: str, spec: dict, kind: str) -> dict:
    return L.run_group(P, {name: spec}, tmp_path, name, [kind])[kind]


def claim_verdict(tmp_path, spec: dict, kind: str) -> dict:
    """The claim verdict as the checker gives it, without the runner: what the entry's own fields were before."""
    (tmp_path / "direct.json").write_text(json.dumps(spec))
    s = bench._spec(tmp_path, "direct.json", {}, [kind])
    (v,) = [c for c in schemes.check(copy.deepcopy(s))["claims"] if c["claim"] == kind]
    return v


@pytest.mark.parametrize("value, verdict", [("2", "REFUTED"), ("1", "VERIFIED")])
def test_ssp_coefficient_entry_carries_the_value_of_c(tmp_path, value, verdict):
    spec = coefficient(value)
    e = group(tmp_path, "c", spec, "ssp_coefficient")
    v = claim_verdict(tmp_path, spec, "ssp_coefficient")
    # the fields the verdict file had before are what they were: the claim's detail is still ""
    assert (e["verdict"], e["guarantee"], e["detail"]) == (v["verdict"], v["guarantee"], v["detail"]) == (verdict, "exact", "")
    assert v["decided_by"] == ["ssp_coefficient"]
    (c,) = e["checks"]
    assert (c["check"], c["status"], c["witness"]["C"]) == ("ssp_coefficient", verdict, "1")
    assert c["detail"].startswith("C = 1 (")
    json.dumps(e)                                    # the entry is JSON as it stands


def test_ssp_class_preserves_entry_carries_the_counterexample(tmp_path):
    e = group(tmp_path, "abs", ABS_RATIO, "ssp_class_preserves")
    v = claim_verdict(tmp_path, ABS_RATIO, "ssp_class_preserves")
    assert (e["verdict"], e["guarantee"], e["detail"]) == (v["verdict"], v["guarantee"], v["detail"]) == ("REFUTED", "exact", "")
    (c,) = e["checks"]
    assert (c["check"], c["status"]) == ("ssp_class", "REFUTED")
    assert c["detail"].startswith("a method in the class violates ") and c["witness"]["counterexample"]
    json.dumps(e)
    # the control: the class with beta >= 0 is verified, and its Farkas certificates are in the entry
    e = group(tmp_path, "ratio", RATIO, "ssp_class_preserves")
    assert (e["verdict"], e["detail"]) == ("VERIFIED", "")
    assert e["checks"][0]["status"] == "VERIFIED" and e["checks"][0]["witness"]["farkas"]


def test_witness_values_are_written_as_exact_text():
    class Exact:                                     # an object JSON has no type for (a symbolic number, say)
        def __str__(self):
            return "sqrt(2)"
    w = {"C": Fraction(3, 2), "x": Exact(), "pts": (Fraction(1), 2.5, None), 3: True}
    assert L.plain(w) == {"C": "3/2", "x": "sqrt(2)", "pts": ["1", 2.5, None], "3": True}
    rows = {"a": {"status": "REFUTED", "detail": "d", "witness": {"C": Fraction(1, 2)}}}
    assert L.deciding_checks({"decided_by": ["a", "absent"]}, rows) == [
        {"check": "a", "status": "REFUTED", "detail": "d", "witness": {"C": "1/2"}}]
    assert L.deciding_checks({}, rows) == []
