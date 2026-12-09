"""IMEX stage 2 runner and grader (benchmark/imex_s2/run_s2.py, grade_s2.py, rank_diag.py) on SYNTHETIC inputs only:
stage 1 tables and pairs made up here, with a synthetic predictions table. run_s2.py is never run on the real
out/INPUTS.json here."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmark" / "imex_s2"))

import grade_s2 as gs  # noqa: E402
import rank_diag  # noqa: E402
import run_s2  # noqa: E402

REPO = "synthetic/imex.jl"

# ---------------------------------------------------------------- synthetic population (stage 1 tables)

ARS443_E = [["0", "0", "0", "0", "0"], ["1/2", "0", "0", "0", "0"], ["11/18", "1/18", "0", "0", "0"],
            ["5/6", "-5/6", "1/2", "0", "0"], ["1/4", "7/4", "3/4", "-7/4", "0"]]
ARS443_bE = ["1/4", "7/4", "3/4", "-7/4", "0"]
ARS443_I = [["0", "0", "0", "0", "0"], ["0", "1/2", "0", "0", "0"], ["0", "1/6", "1/2", "0", "0"],
            ["0", "-1/2", "1/2", "1/2", "0"], ["0", "3/2", "-3/2", "1/2", "1/2"]]
ARS443_bI = ["0", "3/2", "-3/2", "1/2", "1/2"]
G2 = "0.2928932188134524"           # (2 - sqrt 2)/2, the stage 1 SD2 constant g2, 16 significant digits


def lit(literals, AE, bE, AI, bI, named=None):
    named = set(literals) if named is None else named
    return {"literals": literals, "A_E": AE, "b_E": bE, "A_I": AI, "b_I": bI, "inlined": [],
            "variables": [{"name": n, "text": t, "named": n in named, "source": "synthetic"}
                          for n, t in literals.items()]}


def key(n, cls, p, runs, exact=None, literal=None):
    return {"key": f"{REPO}#{n}", "repo": REPO, "scheme": f"S{n}", "function": "f", "claim_class": "IMEX order",
            "p": p, "source": f"{REPO}::S{n}", "harvest_status": "HARVESTED", "class": cls, "runs": runs,
            "exact": exact, "literal": literal, "counts": {"r_float_division_written": 0}, "notes": []}


def population():
    """Five graded keys plus one that must stop the run:
    #1 R: ARS443 (stage 1, exact, IMEX order 3);
    #2 D: SSP2(2,2,2)'s implicit side with gamma printed (g2), a (b)-identified literal (Q(sqrt 2));
    #3 D: ARS222 with delta = 1 - 1/(2 gamma) written over the literal: a rational-function entry;
    #4 D: b_E = b_I and c_E = c_I printed to 2 places at order 2: n >= m and a rank-deficient system (UNKNOWN);
    #5 X: no table;
    #6 D: an inline literal next to a named one where the two parsers name the variables differently (a stop)."""
    k1 = key(1, "R", 3, ["exact", "a"], exact={"field": None, "A_E": ARS443_E, "b_E": ARS443_bE,
                                                "A_I": ARS443_I, "b_I": ARS443_bI},
             literal=lit({}, ARS443_E, ARS443_bE, ARS443_I, ARS443_bI))
    k2 = key(2, "D", 2, ["a", "b"], literal=lit(
        {"g": G2}, [["0", "0"], ["1", "0"]], ["1/2", "1/2"], [["g", "0"], ["1 - 2*g", "g"]], ["1/2", "1/2"]))
    k3 = key(3, "D", 2, ["a", "b"], literal=lit(
        {"g": G2}, [["0", "0", "0"], ["g", "0", "0"], ["(1 - 1/(2*g))", "(1 - (1 - 1/(2*g)))", "0"]],
        ["(1 - 1/(2*g))", "(1 - (1 - 1/(2*g)))", "0"], [["0", "0", "0"], ["0", "g", "0"], ["0", "1 - g", "g"]],
        ["0", "1 - g", "g"]))
    k4 = key(4, "D", 2, ["a", "b"], literal=lit(
        {"a21": "0.50", "u21": "0.50", "u22": "0.00", "b1": "0.25", "b2": "0.75", "w1": "0.25", "w2": "0.75"},
        [["0", "0"], ["a21", "0"]], ["b1", "b2"], [["0", "0"], ["u21", "u22"]], ["w1", "w2"]))
    k5 = key(5, "X", 1, [])
    return [k1, k2, k3, k4, k5]


def stop_key():
    return key(6, "D", 1, ["a", "b"], literal=lit(
        {"g": G2}, [["0", "0"], ["0.5", "0"]], ["g", "1 - g"], [["0", "0"], ["0", "0.5"]], ["g", "1 - g"]))


# ---------------------------------------------------------------- synthetic predictions

def row(n, type_, exact="n/a: no prediction", a="no prediction", b="no prediction", lit_="holds"):
    return {"key": f"{REPO}#{n}", "scheme": f"S{n}", "claim": "IMEX order", "source": "-", "literature": lit_,
            "confidence": "-", "type": type_, "exact": exact, "a": a, "b": b, "reason": "-"}


def predictions():
    return {r["key"]: r for r in [
        row(1, "exact rational", exact="VERIFIED (exact)", a="PASS (a1), witness = the literature table",
            b="PASS (conditional), literals read as rationals"),
        row(2, "irrational in A_I only", a="PASS by (a1) or (a2) (route not predicted): n = 3 >= m = 2",
            b="PASS (conditional), every literal in Q(sqrt 2)"),
        row(3, "irrational, Q(sqrt 2)", a="PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no "
            "square system); n not counted", b="PASS (conditional), every literal in Q(sqrt 2)"),
        row(4, "decimal", a="PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system)",
            b="no prediction"),
        row(5, "exact rational", exact="VERIFIED (exact)", a="PASS (a1), witness = the literature table",
            b="PASS (conditional), literals read as rationals"),
    ]}


# ---------------------------------------------------------------- the forms

def test_every_form_of_the_real_predictions_entry_is_known():
    rows = gs.read_predictions((ROOT / gs.PREDICTIONS).read_text(encoding="utf-8"))
    assert len(rows) == 59
    forms = {(gs.letter(r["type"]), gs.form_exact(r["exact"]), gs.form_a(r["a"]), gs.form_b(r["b"])[0])
             for r in rows.values()}
    assert {f[2] for f in forms} == {"a1", "a1_if_4_places", "pass_any", "pass_if_n_ge_m", "unknown_no_square",
                                     "none"}
    assert {f[3] for f in forms} == {"pass_rational", "pass_surd", "none"}
    assert {f[1] for f in forms} == {"VERIFIED", "none"}


def test_unknown_cell_stops_the_grader():
    with pytest.raises(gs.GradeError):
        gs.form_a("PASS somehow")


@pytest.mark.parametrize("a,want", [
    ({"verdict": "VERIFIED", "route": "exact_witness", "n": 3, "m": 2}, "HIT"),
    ({"verdict": "VERIFIED", "route": "krawczyk", "n": 3, "m": 2}, "HIT"),
    ({"verdict": "UNKNOWN", "route": None, "n": 3, "m": 2}, "MISS"),
    ({"verdict": "UNKNOWN", "route": "refused", "n": None, "m": None}, "MISS"),
])
def test_pass_any(a, want):
    assert gs.grade_a("pass_any", "PASS by (a1) or (a2) (route not predicted)", a, {})["result"] == want


@pytest.mark.parametrize("a,want", [
    ({"verdict": "VERIFIED", "route": "krawczyk", "n": 7, "m": 6}, "HIT"),
    ({"verdict": "UNKNOWN", "route": None, "n": 7, "m": 6}, "MISS"),          # n >= m, rank: a miss as written
    ({"verdict": "UNKNOWN", "route": None, "n": 3, "m": 6}, "HIT"),
    ({"verdict": "VERIFIED", "route": "exact_witness", "n": 3, "m": 6}, "MISS"),
])
def test_pass_if_n_ge_m(a, want):
    cell = "PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system)"
    assert gs.grade_a("pass_if_n_ge_m", cell, a, {})["result"] == want


def test_stated_m_differing_is_a_note_not_a_miss():
    cell = "PASS by (a1) or (a2) if the certificate's n >= m = 6, else UNKNOWN (no square system)"
    g = gs.grade_a("pass_if_n_ge_m", cell, {"verdict": "VERIFIED", "route": "krawczyk", "n": 5, "m": 4}, {})
    assert g["result"] == "HIT" and "m = 6" in g["note"]


@pytest.mark.parametrize("a,want", [
    ({"verdict": "UNKNOWN", "route": None, "n": 18, "m": 20}, "HIT"),
    ({"verdict": "UNKNOWN", "route": None, "n": 20, "m": 20}, "MISS"),         # UNKNOWN, but not for n < m
    ({"verdict": "VERIFIED", "route": "exact_witness", "n": 18, "m": 20}, "MISS"),
])
def test_unknown_no_square(a, want):
    assert gs.grade_a("unknown_no_square", "UNKNOWN (no square system)", a, {})["result"] == want


def test_a1_condition_on_places():
    cell = "PASS (a1), witness = the literature table, if every printed literal has >= 4 places"
    v = {"verdict": "VERIFIED", "route": "exact_witness", "n": 1, "m": 1}
    short = {"literal": {"variables": [{"text": "0.500"}]}}
    long_ = {"literal": {"variables": [{"text": "0.5000"}]}}
    assert gs.grade_a("a1_if_4_places", cell, v, short)["graded"] is False
    assert gs.grade_a("a1_if_4_places", cell, v, long_)["result"] == "HIT"
    assert gs.grade_a("a1", cell, {**v, "route": "krawczyk"}, long_)["result"] == "MISS"


def test_b_forms():
    ok = {"verdict": "VERIFIED", "route": "b", "assumed_degrees": [2], "assumed_coeffs": [["1", "-4", "2"]]}
    assert gs.grade_b("pass_surd", 2, "", ok)["result"] == "HIT"
    assert gs.grade_b("pass_surd", 3, "", ok)["result"] == "MISS"
    assert gs.grade_b("pass_rational", None, "", ok)["result"] == "MISS"
    rat = {"verdict": "VERIFIED", "route": "b", "assumed_degrees": [1], "assumed_coeffs": [["-1", "2"]]}
    assert gs.grade_b("pass_rational", None, "", rat)["result"] == "HIT"
    assert gs.grade_b("pass_surd", 2, "", {"verdict": "UNKNOWN", "route": "b"})["result"] == "MISS"
    assert gs.grade_b("none", None, "no prediction", None)["graded"] is False


# ---------------------------------------------------------------- the rank diagnostic

def test_rank_diag_on_coupled_order_2():
    """b_E = b_I and c_E = c_I: E[E] - E[I] - I[E] + I[I] is stationary; the six order <= 2 conditions have rank 5
    in the seven variables of #4 (I and E tie through b1 + b2 = w1 + w2 only at the point, not as functions)."""
    k = population()[3]["literal"]
    d = rank_diag.diagnose(k["literals"], k["A_E"], k["b_E"], k["A_I"], k["b_I"], 2, {}, "printed values")
    assert d["m"] == 6 and d["rank"] == 5
    assert len(d["independent"]) == 5 and len(d["dependent"]) == 1
    assert d["label"].startswith("diagnostic")
