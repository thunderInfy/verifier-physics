"""physverify/identify_recheck.py: independence, hand-built known answers, tampered certificates, the run 1 file."""
import ast
import copy
import json
import math
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import identify, identify_recheck as R

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "benchmark" / "imex_s2" / "out"
FORBIDDEN = {"identify", "irk", "irk_imex", "imex_box"}

SSP433 = {"literals": {"α": "0.24169426078821", "β": "0.06042356519705", "η": "0.12915286960590"},
          "A_E": [["0", "0", "0", "0"], ["0", "0", "0", "0"], ["0", "1", "0", "0"], ["0", "1/4", "1/4", "0"]],
          "b_E": ["0", "1/6", "1/6", "2/3"],
          "A_I": [["α", "0", "0", "0"], ["-α", "α", "0", "0"], ["0", "(1-α)", "α", "0"],
                  ["β", "η", "(1/2-α-β-η)", "α"]],
          "b_I": ["0", "1/6", "1/6", "2/3"]}


def _decide(inp, p=3):
    return identify.decide_imex_b(inp["literals"], inp["A_E"], inp["b_E"], inp["A_I"], inp["b_I"], p)


@pytest.fixture(scope="module")
def verified():
    v = _decide(SSP433)
    assert v["verdict"] == "VERIFIED"
    return v


@pytest.fixture(scope="module")
def refuted():
    inp = copy.deepcopy(SSP433)
    inp["A_E"][3][1] = "1/5"                      # a rational perturbation of one entry
    v = _decide(inp)
    assert v["verdict"] == "REFUTED"
    return inp, v


def test_imports_independent():
    """Only the standard library, no relative import, none of identify / irk / irk_imex / imex_box."""
    tree = ast.parse((ROOT / "physverify" / "identify_recheck.py").read_text())
    mods = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            mods |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            assert n.level == 0, "relative import"
            mods.add(n.module)
    assert mods <= {"__future__", "ast", "re", "unicodedata", "fractions"}, mods
    assert not any(m.split(".")[-1] in FORBIDDEN or m.startswith("physverify") for m in mods)


def test_tree_counts():
    by = {}
    for n, _lab, _t in R.coloured_trees(3):
        by[n] = by.get(n, 0) + 1
    assert by == {1: 2, 2: 4, 3: 14}


def test_verified_quadratic_field(verified):
    out = R.recheck(SSP433, verified)
    assert out["status"] == "RECHECKED", out
    assert any("Q(sqrt 57)" in c for c in out["checked"])


def test_refuted_rational_perturbation(refuted):
    inp, v = refuted
    out = R.recheck(inp, v)
    assert out["status"] == "RECHECKED", out
    assert v["certificate"]["imex_order"]["certificate"]["failing"] in out["checked"][-1]


def _tamper(v, f):
    w = copy.deepcopy(v)
    f(w["certificate"])
    return w


def _assumed(c, name):
    return next(a for a in c["assumed"] if a["variable"] == name)


def _two_roots(c):
    # x^2 - 2 v x + v^2 - 2e-30: roots v +- sqrt(2) 1e-15, both in the box of half-width 5e-15; irreducible
    v = Fraction("0.24169426078821")
    q = [v * v - Fraction(2, 10 ** 30), -2 * v, Fraction(1)]
    den = 1
    for x in q:
        den = den * x.denominator // math.gcd(den, x.denominator)
    a = _assumed(c, "α")
    a["coeffs"] = [int(x * den) for x in q]
    a["root_index"] = 1


TAMPER = {
    "wrong root index": (lambda c: _assumed(c, "η").update(root_index=1), "root index"),
    "wrong polynomial": (lambda c: _assumed(c, "α").update(coeffs=[2, -9, 5]), "real roots in the printed box"),
    "two roots in the box": (_two_roots, "2 real roots"),
    "reducible": (lambda c: _assumed(c, "α").update(coeffs=[-2, 11, -12, 3]), "reducible"),
    "interval elsewhere": (lambda c: _assumed(c, "β").update(isolating_interval=["0", "1/20"]), "isolating"),
    "wrong member": (lambda c: c["field"]["members"][0].update(coordinates=["0", "1/3"]), "member"),
    "wrong literal text": (lambda c: _assumed(c, "β").update(literal="0.06042356519706"), "literal"),
    "missing literal": (lambda c: c["assumed"].pop(), "assumes"),
}


@pytest.mark.parametrize("name", list(TAMPER))
def test_tampered_fails(verified, name):
    f, why = TAMPER[name]
    out = R.recheck(SSP433, _tamper(verified, f))
    assert out["status"] == "FAILED", out
    assert why in out["reason"], out["reason"]


def test_wrong_verdict_fails(verified, refuted):
    w = copy.deepcopy(verified)
    w["verdict"] = "REFUTED"
    assert R.recheck(SSP433, w)["status"] == "FAILED"
    inp, v = refuted
    w = copy.deepcopy(v)
    w["verdict"] = "VERIFIED"
    out = R.recheck(inp, w)
    assert out["status"] == "FAILED" and "recomputed REFUTED" in out["reason"]
    w = copy.deepcopy(v)
    w["certificate"]["imex_order"]["certificate"]["failing"] = "I"
    assert R.recheck(inp, w)["status"] == "FAILED"


def test_input_not_the_certificates(verified):
    inp = copy.deepcopy(SSP433)
    inp["b_I"] = ["0", "1/6", "1/6", "2/3 + 0*η"]
    assert R.recheck(inp, verified)["status"] == "RECHECKED"   # same value, same variables
    inp["A_I"][3][0] = "β + 1/100"
    out = R.recheck(inp, verified)
    assert out["status"] == "FAILED" and "embedded" in out["reason"]


def test_cubic_field_not_rechecked():
    g3 = "0.4358665215084590"            # stage 1 g3 at 16 digits (B_PRERUN's known answer), a cubic
    v = identify.decide_imex_b({"g": g3}, [["0"]], ["1"], [["g"]], ["1"], 1)
    assert v["verdict"] == "VERIFIED"
    out = R.recheck({"literals": {"g": g3}, "A_E": [["0"]], "b_E": ["1"], "A_I": [["g"]], "b_I": ["1"]}, v)
    assert out["status"] == "NOT RECHECKED" and "cubic" in out["reason"], out


def test_rational_and_inline_literals():
    inp = {"literals": {}, "A_E": [["0", "0"], ["0.500000", "0"]], "b_E": ["0", "1"],
           "A_I": [["0", "0"], ["0", "0.5000000"]], "b_I": ["0", "1.0000000 - 0*0.5000000"]}
    v = _decide(inp, 2)
    out = R.recheck(inp, v)
    assert v["verdict"] in ("VERIFIED", "REFUTED") and out["status"] == "RECHECKED", (v.get("reason"), out)


def test_unknown_not_rechecked():
    v = _decide({**SSP433, "literals": {**SSP433["literals"], "α": "0.2416"}})
    assert v["verdict"] == "UNKNOWN"
    assert R.recheck(SSP433, v)["status"] == "NOT RECHECKED"


def test_sign_exact():
    F = R.Quad(57)
    x = (Fraction(3, 2), Fraction(-1, 6))           # 3/2 - sqrt(57)/6 = 0.2416942607882...
    assert F.sign_minus(x, Fraction("0.24169426078820")) == 1
    assert F.sign_minus(x, Fraction("0.24169426078822")) == -1


def test_b_recheck_run1_file():
    d = json.loads((OUT / "B_RECHECK_run1.json").read_text(encoding="utf-8"))
    run = json.loads((OUT / "run_1.json").read_text(encoding="utf-8"))
    want = {k["key"]: k["b"]["verdict"] for k in run["keys"] if "b" in k}
    assert {k["key"]: k["b_verdict"] for k in d["keys"]} == want
    decided = [k for k in d["keys"] if k["b_verdict"] != "UNKNOWN"]
    assert decided and all(k["status"] == "RECHECKED" for k in decided)
    assert all(k["status"] == "NOT RECHECKED" for k in d["keys"] if k["b_verdict"] == "UNKNOWN")
    inputs = {k["key"]: k for k in json.loads((OUT / "INPUTS.json").read_text(encoding="utf-8"))["keys"]}
    for k in run["keys"]:
        if "b" in k and k["b"]["verdict"] != "UNKNOWN":
            assert R.recheck(inputs[k["key"]]["literal"], k["b"]["raw"])["status"] == "RECHECKED"
