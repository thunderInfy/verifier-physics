"""A JSON number in a scheme spec is the decimal it prints (schemes.exact_numbers; docs/FAULTS.md, checker fault of
2026-12-02: a binary float for a printed decimal).

Before the fix every scheme check read its numbers with Fraction(x), which for a JSON 1.1 is the binary float next
to 11/10, so an '=' against an exact C = 11/10 was REFUTED. `exact_numbers` puts the decimal text in its place where
a scheme spec enters the checker (`load`, `check`, `lean_cert.certify`, `all_n`). The pinned spec bundles hold no
JSON float in params or claims (every number is a string), so no recorded verdict reads a different number.
"""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path

from physverify import all_n, schemes
from physverify.schemes import ssp_class

ROOT = Path(__file__).resolve().parent.parent
LATER = ROOT / "benchmark" / "later_readings"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = _load("run_later_for_exact_decimals", ROOT / "benchmark" / "run_later.py")


def ssp_spec(beta: str, value) -> dict:
    """One forward Euler stage scaled by beta: C = 1/beta exactly."""
    return {"named_claims": ["ssp_coefficient"],
            "claims": {"ssp_coefficient": {"method": {"shu_osher": {"alpha": [["1"]], "beta": [[beta]]}},
                                           "relation": "=", "value": value}}}


def verdict(spec: dict) -> str:
    return schemes.check(spec)["claims"][0]["verdict"]


def test_the_fault_a_json_decimal_was_a_binary_float():
    # the check alone, with no entry point in front of it, still reads the float (this is the fault itself)
    assert ssp_class.ssp_coefficient(ssp_spec("10/11", 1.1))["status"] == "REFUTED"
    assert ssp_class.ssp_coefficient(ssp_spec("10/11", "1.1"))["status"] == "VERIFIED"


def test_a_json_decimal_equal_to_c_is_verified():
    assert verdict(ssp_spec("10/11", 1.1)) == "VERIFIED"        # C = 11/10
    assert verdict(ssp_spec("10/11", "1.1")) == "VERIFIED"
    assert verdict(ssp_spec("2/3", "1.5")) == "VERIFIED"         # C = 3/2
    assert verdict(ssp_spec("2/3", 1.5)) == "VERIFIED"
    assert verdict(ssp_spec("10/11", 1.10001)) == "REFUTED"


def test_load_reads_the_number_the_file_prints(tmp_path):
    p = tmp_path / "s.json"
    p.write_text('{"named_claims": ["ssp_coefficient"], "claims": {"ssp_coefficient": {"method": {"shu_osher": '
                 '{"alpha": [["1"]], "beta": [["10/11"]]}}, "relation": "=", "value": 1.1}}}')
    spec = schemes.load(p)
    assert spec["claims"]["ssp_coefficient"]["value"] == "1.1"
    assert ssp_class.ssp_coefficient(spec)["status"] == "VERIFIED"


def test_the_ssp54_value_as_a_json_number_stays_refuted_and_is_printed_rounding():
    """1.508 against C = 1.50818...: not VERIFIED whatever the spelling, and amendment (b) labels it."""
    bundle = json.loads((LATER / "specs_dev_v4_r1.json").read_text())
    name = "ssp-coefficient-5stage-4th-order-printed"
    spec = copy.deepcopy(bundle["specs"][name])
    assert spec["claims"]["ssp_coefficient"]["value"] == "1.508"
    as_float = copy.deepcopy(spec)
    as_float["claims"]["ssp_coefficient"]["value"] = 1.508
    reports = [schemes.check({**s, "named_claims": ["ssp_coefficient"]}) for s in (spec, as_float)]
    assert [r["claims"][0]["verdict"] for r in reports] == ["REFUTED", "REFUTED"]
    assert reports[0]["checks"] == reports[1]["checks"]
    rows = [r for r in reports[1]["checks"] if r["check"] == "ssp_coefficient"]
    # the file as the scorer reads it (numbers kept as their text): 1.508 has 3 places
    body = json.loads(json.dumps(as_float), parse_float=str, parse_int=str)
    assert L.printed_rounding("ssp_coefficient", body, "REFUTED", rows) == L.PRINTED_ROUNDING


def test_params_and_ranges_given_as_json_numbers_give_the_reports_of_their_text():
    text = {"name": "upwind, a = 0.1", "pde": {"flux": "a*u"}, "params": {"a": "0.1"},
            "scheme": {"numerical_flux": "a*uL"},
            "named_claims": ["positive_under_cfl", "tvd_under_cfl"],
            "claims": {"positive_cfl": ["0", "0.9"], "tvd_cfl": ["0", "0.9"]}}
    num = copy.deepcopy(text)
    num["params"]["a"] = 0.1
    num["claims"] = {"positive_cfl": [0, 0.9], "tvd_cfl": [0.0, 0.9]}
    assert schemes.check(num) == schemes.check(text)


def test_what_is_left_alone():
    plain = {"params": {"a": "1"}, "claims": {"positive_cfl": ["0", "1"]}}
    assert schemes.exact_numbers(plain) is plain                 # no float: the same object
    s = {"params": {"a": 0.25, "n": 3}, "claims": {"order": {"combined": 1.5}, "ssp": {"cfl": 2.0}},
         "test": {"T": 0.5, "lam": 0.4}}
    got = schemes.exact_numbers(s)
    assert got["params"] == {"a": "0.25", "n": 3}
    assert got["claims"] == {"order": {"combined": 1.5}, "ssp": {"cfl": 2}}   # the float study keeps its float
    assert got["test"] is s["test"] and s["params"]["a"] == 0.25          # the caller's dict is not changed


def test_all_n_reads_the_same_numbers():
    spec = {"name": "upwind", "pde": {"flux": "a*u"}, "params": {"a": 1.0}, "scheme": {"numerical_flux": "a*uL"},
            "claims": {"positive_cfl": [0, 0.9]}, "all_n": {"step": "fixed", "claims": ["positive_under_cfl_all_n"]}}
    text = json.loads(json.dumps(spec).replace("1.0", '"1"').replace("0.9", '"0.9"').replace("[0,", '["0",'))
    assert all_n.check(spec)["all_n"] == all_n.check(text)["all_n"]


def _floats(x, where=""):
    if isinstance(x, float):
        yield where
    elif isinstance(x, dict):
        for k, v in x.items():
            yield from _floats(v, f"{where}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _floats(v, f"{where}[{i}]")


def test_no_pinned_spec_has_a_json_float():
    """So the fix changes no number a recorded verdict was computed from (and those runs use the pin's own checker)."""
    pins = [L.load_pin(LATER / "REREAD_PIN.md"), L.load_pin(LATER / "V4_PIN.md"),
            L.load_pin(LATER / "DEV_PIN.md", "v3"), L.load_pin(LATER / "DEV_PIN.md", "v4")]
    seen = 0
    for pin in pins:
        for r in pin["specs"]:
            for rel in [pin["specs"][r]] + ([pin["specs_repaired"][r]] if "specs_repaired" in pin else []):
                p = ROOT / rel
                if not p.is_file():
                    continue
                for name, spec in json.loads(p.read_text()).get("specs", {}).items():
                    seen += 1
                    assert list(_floats(spec)) == [], (rel, name)
    assert seen == 27            # set 3's pin has no spec bundle; set 4: 5 + 2; dev: 3 + 3 + 9 + 5


def test_the_section_11_line_records_the_files_before_the_fix():
    """The line's before-hashes are the files at the parent of the commit that brought in `exact_numbers`."""
    import hashlib
    import subprocess
    text = (ROOT / "benchmark" / "READING_POLICY_PREREG.md").read_text(encoding="utf-8")
    line = " ".join(text.split("**A checker fault, a binary float for a printed")[1].split("\n- ")[0].split())
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, check=True).stdout
    fix = git("log", "--format=%H", "-S", "def exact_numbers", "--", "physverify/schemes/__init__.py").split()[-1].decode()
    from conftest import show_on_history
    for f in ("physverify/schemes/__init__.py", "physverify/schemes/lean_cert.py", "physverify/all_n.py"):
        old = show_on_history(f"{fix}^", f)
        assert hashlib.sha256(old).hexdigest() in line, f
