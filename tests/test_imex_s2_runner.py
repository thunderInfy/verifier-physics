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
G2 = "0.29289322"           # (2 - sqrt 2)/2 = 0.2928932188..., the stage 1 SD2 constant g2, rounded to 8 digits
#                             (D = 8 admits 2x^2 - 4x + 1, height 4; 8 digits keep (b) fast)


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
    #4 D: a 2-stage pair at order 2 printed to 8 digits with c_2 = sqrt(2)/2: every root of the six conditions has
       b_E = b_I and c_E = c_I, so the Jacobian is rank-deficient there (n = 7 >= m = 6, UNKNOWN by rank);
    #5 X: no table.
    The stop keys are stop_keys()."""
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
        {"c": "0.70710678", "b1": "0.29289322", "b2": "0.70710678", "u21": "0.40710678", "u22": "0.30000000",
         "w1": "0.29289322", "w2": "0.70710678"},
        [["0", "0"], ["c", "0"]], ["b1", "b2"], [["0", "0"], ["u21", "u22"]], ["w1", "w2"]))
    k5 = key(5, "X", 1, [])
    return [k1, k2, k3, k4, k5]


def stop_keys():
    """Two inputs on which the parsers of (a) and (b) give different variable lists (each must stop the run):
    #6 inline unnamed literals: (a) names a lone one by its entry ("A_E[2][1]") and lists named literals first,
       (b) names it "A_E[2][1]#1" and lists in first-use order;
    #7 a NAMED literal printed 0 on the diagonal of A_I: (a) reads the entry's value 0 as a structural zero (no
       variable), (b) keeps the name as a variable."""
    k6 = key(6, "D", 1, ["a", "b"], literal=lit(
        {"g": G2}, [["0", "0"], ["0.5", "0"]], ["g", "1 - g"], [["0", "0"], ["0", "0.5"]], ["g", "1 - g"]))
    k7 = key(7, "D", 1, ["a", "b"], literal=lit(
        {"g": G2, "z": "0.00"}, [["0", "0"], ["g", "0"]], ["g", "1 - g"], [["z", "0"], ["g", "0"]],
        ["g", "1 - g"]))
    return [k6, k7]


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
    """#4 at its printed values (there b_E = b_I and c_E = c_I exactly): E[E] - E[I] - I[E] + I[I] is stationary,
    so the six order <= 2 conditions have rank 5 in the seven variables."""
    k = population()[3]["literal"]
    d = rank_diag.diagnose(k["literals"], k["A_E"], k["b_E"], k["A_I"], k["b_I"], 2, {}, "printed values")
    assert d["m"] == 6 and d["rank"] == 5
    assert len(d["independent"]) == 5 and len(d["dependent"]) == 1
    assert d["label"].startswith("diagnostic")


# ---------------------------------------------------------------- end to end on the synthetic population

def write_inputs(tmp_path, keys):
    doc = {"schema": "synthetic", "keys": keys, "limit": [], "out": []}
    p = tmp_path / "INPUTS.json"
    p.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    return p, doc


@pytest.fixture(scope="module")
def synthetic_run(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("s2run")
    path, doc = write_inputs(tmp, population())
    out = run_s2.run(1, path, tmp)
    return json.loads(out.read_text(encoding="utf-8")), doc, tmp


def test_run_records_every_key(synthetic_run):
    run, _doc, _tmp = synthetic_run
    assert run["stopped"] is None and run["finished"]
    assert [r["key"] for r in run["keys"]] == [f"{REPO}#{n}" for n in range(1, 6)]
    assert run["main_sha"] and set(run["modules_sha256"]) >= {"imex_box.py", "identify.py", "imex_box_recheck.py"}
    by = {r["key"].split("#")[1]: r for r in run["keys"]}
    # R: the exact path and (a) with no variable
    assert by["1"]["exact"]["verdict"] == "VERIFIED"
    assert (by["1"]["a"]["verdict"], by["1"]["a"]["route"], by["1"]["a"]["n"]) == ("VERIFIED", "exact", 0)
    assert "b" not in by["1"]
    # (b)-identified literal: gamma = (2 - sqrt 2)/2 from 2x^2 - 4x + 1, conditional
    assert by["2"]["b"]["verdict"] == "VERIFIED" and by["2"]["b"]["assumed_coeffs"] == [[1, -4, 2]]
    assert by["2"]["b"]["raw"]["conditional"] is True
    assert by["2"]["a"]["recheck"]["ok"] is True
    # rational-function entry: (a) refused (route "refused"), (b) still reads the key
    a3 = by["3"]["a"]
    assert (a3["verdict"], a3["route"], a3["refused"]) == ("UNKNOWN", "refused", True)
    assert "division by a decimal literal" in a3["reason"]
    assert by["3"]["variables"]["a_read_by"].startswith("imex_box.LitProblem refused")
    assert by["3"]["b"]["verdict"] == "VERIFIED"
    # rank-deficient UNKNOWN: n >= m, the reader's rank 5 < 6, and the float diagnostic
    a4 = by["4"]["a"]
    assert (a4["verdict"], a4["route"], a4["n"], a4["m"], a4["jacobian_rank"]) == ("UNKNOWN", None, 7, 6, 5)
    d = by["4"]["rank_diagnostic"]
    assert d["rank"] == 5 and d["dependent"][0]["condition"] == "I[I]" and "Newton point" in d["point"]
    assert "rank_diagnostic" not in by["2"] and "rank_diagnostic" not in by["3"]
    # X: no reader call
    assert by["5"]["route"] == "refused" and not any(p in by["5"] for p in ("exact", "a", "b"))
    # the two parsers agreed on every key that has a literal form
    for n in "1234":
        assert by[n]["variables"]["a"] == by[n]["variables"]["b"]


def test_grades_of_the_synthetic_run(synthetic_run):
    run, doc, _tmp = synthetic_run
    g = gs.grade_rows(run, predictions(), doc)
    res = {k["key"].split("#")[1]: k for k in g["keys"]}
    assert [res[n]["result"] for n in "12345"] == ["HIT", "MISS", "MISS", "MISS", "MISS"]
    case = {n: res[n]["predictions"][0]["result"] for n in "12345"}
    assert case == {"1": "HIT", "2": "MISS", "3": "MISS", "4": "HIT", "5": "MISS"}     # case letters
    a = {n: next((p for p in res[n]["predictions"] if p["what"].startswith("reading (a)")), None) for n in "234"}
    assert a["2"]["result"] == "HIT"                       # VERIFIED, route exact (m = 0)
    assert a["3"]["result"] == "MISS" and "refused" in a["3"]["why"]
    assert a["4"]["result"] == "MISS" and "n = 7 >= m = 6" in a["4"]["why"]   # as written: UNKNOWN by rank
    # (b): its own column, conditional, never pooled with (a)
    assert res["2"]["b_result"] == "HIT" and res["3"]["b_result"] == "HIT" and res["4"]["b_result"] is None
    assert all(not p["what"].startswith("reading (b)") for k in g["keys"] for p in k["predictions"])
    t = g["totals"]
    assert t["keys_hit"] == "1 of 5" and t["keys_hit_of_frozen"] == "1 of 89"
    assert t["keys_hit_of_in_scope"] == "1 of 63"
    assert t["keys_hit_by_repo"] == {REPO: "1 of 5"}
    assert t["b_conditional_hit"] == "2 of 2"
    assert t["keys_a_refused_rational_function"] == [f"{REPO}#3"]
    assert t["keys_b_decided"] == [f"{REPO}#2", f"{REPO}#3"]
    assert t["keys_verdict_on_b_alone"] == [f"{REPO}#3"]
    assert t["keys_b_limit_field"] == []
    md = gs.render_md(g)
    assert "CONDITIONAL" in md and gs.TRUST_B in md and "1 of 89" in md and "rank diagnostic" in md


def test_no_prediction_places_counted_per_key_and_in_total(synthetic_run):
    """Grading clarifications (8): an '(a1) ... if >= 4 places' row whose key has a literal with fewer than 4 places
    is no prediction; the report counts those rows per key and in total."""
    import copy
    run, doc, _tmp = synthetic_run
    cell = "PASS (a1), witness = the literature table, if every printed literal has >= 4 places"
    rows = predictions()
    rows[f"{REPO}#2"]["a"] = cell                      # g = 0.29289322: 8 places, graded
    rows[f"{REPO}#4"]["a"] = cell                      # u22 printed with 3 places below: no prediction
    doc = copy.deepcopy(doc)
    k4 = next(k for k in doc["keys"] if k["key"] == f"{REPO}#4")
    k4["literal"]["variables"] = [{**v, "text": "0.300"} if v["name"] == "u22" else v
                                  for v in k4["literal"]["variables"]]
    g = gs.grade_rows(run, rows, doc)
    res = {k["key"].split("#")[1]: k for k in g["keys"]}
    assert [res[n]["no_prediction_places"] for n in "12345"] == [0, 0, 0, 1, 0]
    a4 = next(p for p in res["4"]["predictions"] if p["what"].startswith("reading (a)"))
    assert a4["graded"] is False and "u22" in a4["note"]
    a2 = next(p for p in res["2"]["predictions"] if p["what"].startswith("reading (a)"))
    assert a2["graded"] is True
    t = g["totals"]
    assert t["no_prediction_places_per_key"] == {f"{REPO}#4": 1} and t["no_prediction_places_total"] == 1
    assert "1 in total; per key: {'synthetic/imex.jl#4': 1}" in gs.render_md(g)
    # the unmodified predictions have none
    assert gs.grade_rows(run, predictions(), synthetic_run[1])["totals"]["no_prediction_places_total"] == 0


def test_division_counts_both_reported(synthetic_run):
    import copy
    run, doc, _tmp = synthetic_run
    doc = copy.deepcopy(doc)
    doc["keys"][0]["counts"] = {"r_float_division_written": 5, "r_float_division_source_slashes": 4}
    t = gs.grade_rows(run, predictions(), doc)["totals"]
    assert (t["r_float_division_entries_written"], t["r_float_division_source_slashes"]) == (5, 4)
    md = gs.render_md(gs.grade_rows(run, predictions(), doc))
    assert "4 `/` written in the source (each once); 5 table entries that evaluate one" in md


def test_ark2gkc_finding_is_reported_and_never_grades(synthetic_run):
    run, doc, _tmp = synthetic_run
    plain = gs.grade_rows(run, predictions(), doc)
    rows = predictions()
    for r in rows.values():
        r["scheme"] = "ARK2GKC" if r["key"].endswith("#1") or r["key"].endswith("#5") else r["scheme"]
    g = gs.grade_rows(run, rows, doc)
    strip = lambda x: [{k: v for k, v in key.items() if k not in ("findings", "scheme")} for key in x["keys"]]  # noqa
    assert strip(g) == strip(plain)                                  # every grade unchanged
    assert {k: v for k, v in g["totals"].items() if k != "keys_with_findings"} == \
        {k: v for k, v in plain["totals"].items() if k != "keys_with_findings"}
    assert g["totals"]["keys_with_findings"] == [f"{REPO}#1", f"{REPO}#5"]
    by = {k["key"].split("#")[1]: k for k in g["keys"]}
    assert by["1"]["result"] == "HIT" and by["5"]["result"] == "MISS"
    assert "[GKC2013]" in by["1"]["findings"][0] and by["2"]["findings"] == []
    md = gs.render_md(g)
    assert "## Findings beside keys (reported, never a grade)" in md
    assert md.count("FINDING (report only, not a grade)") == 4       # in two table rows and two list lines


def _with_s_key(run, doc):
    """The synthetic run plus a case S key #8 (exact VERIFIED) predicted S, and a key #9 missing from the run."""
    import copy
    run, doc, rows = copy.deepcopy(run), copy.deepcopy(doc), predictions()
    run["keys"].append({"key": f"{REPO}#8", "exact": {"verdict": "VERIFIED", "reason": None}})
    doc["keys"].append(key(8, "S", 2, ["exact"]))
    rows[f"{REPO}#8"] = row(8, "irrational, Q(sqrt 2)", a="PASS by (a1) or (a2) if the certificate's n >= m = 6, "
                            "else UNKNOWN (no square system)", b="PASS (conditional), every literal in Q(sqrt 2)")
    rows[f"{REPO}#9"] = row(9, "decimal", a="UNKNOWN (no square system): n = 2 < m = 4")
    return run, doc, rows


def test_not_applicable_cells_per_key_and_in_total(synthetic_run):
    """Cells that do not apply to the case the source has: (a), (b) on R; all three on S and X; exact on D."""
    run, doc, rows = _with_s_key(*synthetic_run[:2])
    na = gs.grade_rows(run, rows, doc)["not_applicable"]
    by = {k["key"].split("#")[1]: k for k in na["keys"]}
    cols = {n: [(c["column"], c["form"]) for c in k["cells"]] for n, k in by.items()}
    assert cols == {"1": [("a", "a1"), ("b", "pass_rational")],
                    "2": [("exact", "none")], "3": [("exact", "none")], "4": [("exact", "none")],
                    "5": [("exact", "VERIFIED"), ("a", "a1"), ("b", "pass_rational")],
                    "8": [("exact", "none"), ("a", "pass_if_n_ge_m"), ("b", "pass_surd")],
                    "9": [("exact", "none"), ("a", "unknown_no_square"), ("b", "none")]}
    assert by["8"]["cells"][1]["why"] == "not applicable: case S" and by["8"]["predicted_case"] == "S"
    assert by["2"]["cells"][0]["why"] == "not applicable: case D"
    assert by["9"]["case"] is None and "missing" in by["9"]["cells"][0]["why"]
    t = na["totals"]
    assert t["total"] == 14 and t["keys_with_any"] == 7
    assert {c: v["total"] for c, v in t["by_column"].items()} == {"exact": 6, "a": 4, "b": 4}
    assert t["by_column"]["a"]["by_form"] == {
        "PASS (a1), witness = the literature table": 2,
        "PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system)": 1,
        "UNKNOWN (no square system)": 1}
    assert t["by_column"]["a"]["by_case"] == {"R": 1, "S": 1, "X": 1, "missing": 1}
    assert t["by_column"]["exact"]["by_case"] == {"D": 3, "S": 1, "X": 1, "missing": 1}
    assert t["by_column"]["exact"]["by_form"] == {"VERIFIED (exact)": 1, "n/a (no prediction)": 5}
    assert t["by_case_column_form"]["S"] == {
        "exact": {"n/a (no prediction)": 1},
        "a": {"PASS by (a1) or (a2) if the certificate's n >= m, else UNKNOWN (no square system)": 1},
        "b": {"PASS (conditional), every literal in Q(sqrt k)": 1}}
    md = gs.render_md(gs.grade_rows(run, rows, doc))
    assert "## Cells that do not apply (report only)" in md and "14 in total, on 7 keys" in md


def test_not_applicable_is_never_read_by_a_grade(synthetic_run, monkeypatch):
    run, doc, rows = _with_s_key(*synthetic_run[:2])
    plain = gs.grade_rows(run, rows, doc)
    monkeypatch.setattr(gs, "not_applicable", lambda *a: {"forged": True})
    forged = gs.grade_rows(run, rows, doc)
    assert {k: v for k, v in forged.items() if k != "not_applicable"} == \
        {k: v for k, v in plain.items() if k != "not_applicable"}


def test_run1_grades_unchanged_by_the_report_field():
    """Recomputing run 1's grades from the committed run_1.json gives the committed GRADES_run1.json byte for byte,
    once the report-only field is dropped; NOT_APPLICABLE_run1.json is what the grader computes."""
    out = ROOT / "benchmark" / "imex_s2" / "out"
    committed = (out / "GRADES_run1.json").read_text(encoding="utf-8")
    g = gs.grade_file(1, out, write=False)
    assert "not_applicable" not in json.loads(committed)
    g = {k: v for k, v in g.items() if k != "not_applicable"}
    assert json.dumps(g, indent=1, ensure_ascii=False) + "\n" == committed
    na = gs.not_applicable_file(1, out, write=False)
    assert json.dumps(na, indent=1, ensure_ascii=False) + "\n" == \
        (out / "NOT_APPLICABLE_run1.json").read_text(encoding="utf-8")


def test_mismatch_stops_the_run_with_a_partial_file(tmp_path):
    pop = population()
    keys = pop[:2] + [stop_keys()[0]] + pop[2:]
    path, _ = write_inputs(tmp_path, keys)
    with pytest.raises(SystemExit, match="STOPPED"):
        run_s2.run(1, path, tmp_path)
    run = json.loads((tmp_path / "run_1.json").read_text(encoding="utf-8"))
    assert "different variable lists" in run["stopped"]
    assert [r["key"] for r in run["keys"]] == [f"{REPO}#1", f"{REPO}#2", f"{REPO}#6"]
    assert not any(p in run["keys"][-1] for p in ("exact", "a", "b"))      # no verdict recorded for the key


def test_structural_named_zero_mismatch_stops(tmp_path):
    path, _ = write_inputs(tmp_path, [stop_keys()[1]])
    with pytest.raises(SystemExit, match="STOPPED"):
        run_s2.run(1, path, tmp_path)
    run = json.loads((tmp_path / "run_1.json").read_text(encoding="utf-8"))
    assert run["keys"][0]["variables"]["b"] == [["g", G2], ["z", "0.00"]]
    assert run["keys"][0]["variables"]["a"] == [["g", G2]]


def test_recheck_failure_stops(tmp_path, monkeypatch):
    monkeypatch.setattr(run_s2.imex_box_recheck, "recheck", lambda v: (False, "forged"))
    path, _ = write_inputs(tmp_path, population()[:2])
    with pytest.raises(SystemExit, match="failed imex_box_recheck: forged"):
        run_s2.run(1, path, tmp_path)
    run = json.loads((tmp_path / "run_1.json").read_text(encoding="utf-8"))
    assert run["keys"][0]["a"]["recheck"] == {"ok": False, "why": "forged"}


def test_a_run_file_is_never_overwritten(tmp_path):
    path, _ = write_inputs(tmp_path, [population()[4]])
    run_s2.run(1, path, tmp_path)
    before = (tmp_path / "run_1.json").read_text(encoding="utf-8")
    with pytest.raises(SystemExit, match="never overwritten"):
        run_s2.run(1, path, tmp_path)
    assert (tmp_path / "run_1.json").read_text(encoding="utf-8") == before


@pytest.mark.parametrize("dirty", [False, True])
def test_tree_clean_is_taken_before_the_run_writes(tmp_path, monkeypatch, dirty):
    """In a temporary git repo whose out/ is inside the tree: a clean tree records tree_clean = true even though the
    run then writes out/run_1.json there; an untracked file at launch records false. main_sha is that repo's HEAD."""
    import subprocess
    repo = tmp_path / "repo"
    repo.mkdir()

    def git(*a):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a], cwd=repo,
                              capture_output=True, text=True, check=True).stdout.strip()
    git("init", "-q")
    (repo / "README").write_text("x\n", encoding="utf-8")
    git("add", "README")
    git("commit", "-q", "-m", "init")
    if dirty:
        (repo / "stray.txt").write_text("y\n", encoding="utf-8")
    monkeypatch.setattr(run_s2, "ROOT", repo)
    path, _ = write_inputs(tmp_path, [population()[4]])          # INPUTS outside the repo
    run = json.loads(run_s2.run(1, path, repo / "out").read_text(encoding="utf-8"))
    assert run["tree_clean"] is (not dirty)
    assert run["main_sha"] == git("rev-parse", "HEAD")
    assert git("status", "--porcelain")                            # the run file itself is now untracked


def test_s_key_through_the_exact_field_path():
    """Case S end to end on stage 1's ARS222 (gamma = 1 - sqrt(2)/2, delta = 1 - 1/(2 gamma); stage 1 run 2: IMEX
    order 2 VERIFIED, order 3 REFUTED), written as harvest sympy forms and turned into Q(sqrt 2) coordinates by
    make_inputs; never read by (a) or (b)."""
    import importlib.util
    name = "imex_s2_make_inputs"           # not "make_inputs": benchmark/claims_r7/writer_rhs/ has one too
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, ROOT / "benchmark" / "imex_s2" / "make_inputs.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    mi = sys.modules[name]
    g, d = "(1 - sqrt(2)/2)", "(1 - 1/(2*(1 - sqrt(2)/2)))"

    def S(sym):
        return {"class": "S" if "sqrt" in sym else "R", "expr": sym, "sympy": sym, "origin": "literal"}
    z = S("0")
    t = {"A_E": {"entries": [[z, z, z], [S(g), z, z], [S(d), S(f"(1 - {d})"), z]]},
         "b_E": {"entries": [S(d), S(f"(1 - {d})"), z]},
         "A_I": {"entries": [[z, z, z], [z, S(g), z], [z, S(f"(1 - {g})"), S(g)]]},
         "b_I": {"entries": [z, S(f"(1 - {g})"), S(g)]}}
    k = mi.surd_of(t)
    ex = {"field": mi.FIELDS[k], **mi.exact_tables(t, k)}
    assert ex["b_E"] == [["0", "-1/2"], ["1", "1/2"], "0"]
    for p, want in ((2, "VERIFIED"), (3, "REFUTED")):
        r = run_s2.run_key(key(8, "S", p, ["exact"], exact=ex))
        assert r["exact"]["verdict"] == want and "a" not in r and "b" not in r and "variables" not in r


def test_preflight_passes_on_the_real_readers():
    assert run_s2.preflight() == []
