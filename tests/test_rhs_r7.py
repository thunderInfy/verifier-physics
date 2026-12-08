"""Round 7 two-writer rule for OUT OF DOMAIN, no injectable right-hand side (benchmark/claims_r7/rhs_r7.py,
PREREG_R7.md item 2(a))."""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r7"))

import rhs_r7 as R  # noqa: E402

KNOWN = ["src/Solvers/solver.jl", "src/Solvers/residuals.jl", "src/Other/solver.jl", "src/Pkg.jl"]
METHODS = {"M2": ["org/Pkg.jl#3"], "M3": ["org/Pkg.jl#4", "org/Pkg.jl#7"]}


def no_rhs(method="M3", op_path="src/Solvers/residuals.jl", op_line=100, op_end=None, op_fn="compute_residuals!"):
    return {"schema": R.OUTPUT_SCHEMA, "method": method, "answer": R.FIXED_REASON, "injection_point": None,
            "step": {"path": "src/Solvers/solver.jl", "line": 40, "function": "step!", "what": "the step"},
            "stage_operator": {"path": op_path, "line": op_line, "line_end": op_end, "function": op_fn,
                               "what": "the stage operator"},
            "evidence": [{"path": "src/Solvers/solver.jl", "line": 41, "quote": "compute_residuals!(model)"}],
            "notes": ""}


def inject(method="M3"):
    d = no_rhs(method)
    d.update(answer=R.INJECTION_FOUND, step=None, stage_operator=None,
             injection_point={"path": "src/Solvers/solver.jl", "line": 12, "what": "f keyword"})
    return d


def one(a, b, method="M3"):
    return R.decide_method(method, {"a": a, "b": b}, KNOWN)


def test_agree_moves_every_claim_of_the_method():
    rows = R.decide({"M3": METHODS["M3"]}, {"M3": {"a": no_rhs(), "b": no_rhs()}}, KNOWN)
    assert [r["claim"] for r in rows] == ["org/Pkg.jl#4", "org/Pkg.jl#7"]
    assert all(r["decision"] == R.MOVED and r["reason_kept"] is None for r in rows)
    cp = rows[0]["call_paths"]
    assert cp["a"]["stage_operator"]["path"] == "src/Solvers/residuals.jl"
    assert cp["b"]["step"] == {"path": "src/Solvers/solver.jl", "line": 40, "line_end": None, "function": "step!"}


def test_agree_after_normalising_path_and_function():
    a = no_rhs(op_line=100, op_end=120)
    b = no_rhs(op_path="/work/M3/repo/src/Solvers/./residuals.jl", op_fn="Pkg.Solvers.compute_residuals!(::Model)",
               op_line=105)
    assert one(a, b)["decision"] == R.MOVED


def test_same_name_and_overlapping_spans_agree():
    for (a0, a1), (b0, b1) in [((100, 120), (110, 130)), ((100, 120), (120, None)), ((100, None), (90, 100)),
                               ((100, 120), (100, 120))]:
        a, b = no_rhs(op_line=a0, op_end=a1), no_rhs(op_line=b0, op_end=b1)
        assert R.same_operator(a["stage_operator"], b["stage_operator"], KNOWN), ((a0, a1), (b0, b1))
        assert one(a, b)["decision"] == R.MOVED


def test_same_name_disjoint_spans_disagree():
    # two methods of one function in one file, e.g. compute_residuals!(::A) at 100-120 and (::B) at 140-160
    a = no_rhs(op_line=100, op_end=120, op_fn="compute_residuals!(::A)")
    b = no_rhs(op_line=140, op_end=160, op_fn="compute_residuals!(::B)")
    assert not R.same_operator(a["stage_operator"], b["stage_operator"], KNOWN)
    d = one(a, b)
    assert d["decision"] == R.KEPT
    assert "same function name but disjoint line spans" in d["reason_kept"]
    assert one(no_rhs(op_line=100, op_end=120), no_rhs(op_line=121))["decision"] == R.KEPT   # adjacent, not overlapping


def test_same_span_different_names_disagree():
    # was test_agree_on_span_without_function_name_match: equal spans alone no longer make the same operator
    a = no_rhs(op_line=100, op_end=120, op_fn="compute_residuals!")
    b = no_rhs(op_line=100, op_end=120, op_fn="residual kernel")
    d = one(a, b)
    assert d["decision"] == R.KEPT
    assert "different function names" in d["reason_kept"]


def test_name_without_span_keeps():
    d = no_rhs()
    d["stage_operator"]["line"] = None
    r = one(no_rhs(), d)
    assert r["decision"] == R.KEPT
    assert r["reason_kept"].startswith("session b output malformed: ")
    assert "function name but no line: field 'line' missing" in r["reason_kept"]
    del d["stage_operator"]["line"]
    assert "field 'line' missing" in one(d, no_rhs())["reason_kept"]
    assert not R.same_operator(d["stage_operator"], no_rhs()["stage_operator"], KNOWN)


def test_span_without_name_keeps():
    for fn in (None, "", "  "):
        d = no_rhs()
        d["stage_operator"]["function"] = fn
        r = one(no_rhs(), d)
        assert r["decision"] == R.KEPT
        assert "a line but no function name: field 'function' missing" in r["reason_kept"]
        assert not R.same_operator(d["stage_operator"], no_rhs()["stage_operator"], KNOWN)


def test_disagree_on_the_operator_keeps():
    d = one(no_rhs(), no_rhs(op_fn="refresh_stage!", op_line=300))
    assert d["decision"] == R.KEPT
    assert "different stage operators (different function names)" in d["reason_kept"]
    assert "refresh_stage!" in d["reason_kept"]


def test_same_function_in_another_file_keeps():
    d = one(no_rhs(), no_rhs(op_path="src/Other/solver.jl"))
    assert d["decision"] == R.KEPT
    assert "(different files)" in d["reason_kept"]


def test_one_injection_point_keeps():
    d = one(no_rhs(), inject())
    assert d["decision"] == R.KEPT
    assert d["reason_kept"] == "session b returned an injection point at src/Solvers/solver.jl:12"
    assert d["call_paths"]["b"]["injection_point"]["line"] == 12


def test_undetermined_keeps():
    d = no_rhs()
    d.update(answer=R.UNDETERMINED, step=None, stage_operator=None)
    assert R.validate(d, "M3", KNOWN) == []
    r = one(d, no_rhs())
    assert r["decision"] == R.KEPT and r["reason_kept"] == "session a answered undetermined"


def test_missing_output_keeps():
    d = one(no_rhs(), None)
    assert d["decision"] == R.KEPT and d["reason_kept"] == "session b output missing"
    rows = R.decide(METHODS, {"M3": {"a": no_rhs(), "b": no_rhs()}}, KNOWN)     # M2 has no outputs at all
    assert {r["claim"]: r["decision"] for r in rows} == {
        "org/Pkg.jl#3": R.KEPT, "org/Pkg.jl#4": R.MOVED, "org/Pkg.jl#7": R.MOVED}


def test_malformed_outputs_keep():
    cases = []
    d = no_rhs(); d["answer"] = "No injectable right-hand side."; cases.append(d)        # not the exact string
    d = no_rhs(); d["evidence"] = []; cases.append(d)                                     # no evidence
    d = no_rhs(); d["stage_operator"]["path"] = "src/Nowhere.jl"; cases.append(d)        # not an input file
    d = no_rhs(); d["stage_operator"]["path"] = "solver.jl"; cases.append(d)             # ambiguous path
    d = no_rhs(); d["stage_operator"]["function"] = ""; cases.append(d)                  # no function
    d = no_rhs(); d["step"] = None; cases.append(d)                                       # no step call path
    d = no_rhs(); d["method"] = "M2"; cases.append(d)                                     # wrong method
    d = no_rhs(); d["schema"] = "v0"; cases.append(d)
    d = no_rhs(); d["stage_operator"]["line"] = "100"; cases.append(d)
    d = no_rhs(); d["injection_point"] = {"path": "src/Pkg.jl", "line": 1}; cases.append(d)
    d = no_rhs(); del d["notes"]; cases.append(d)                                        # missing field
    d = no_rhs(); d["confidence"] = "high"; cases.append(d)                               # field not in the schema
    cases += ["a string", [], {"__problem__": "not JSON (JSONDecodeError)"}]
    for c in cases:
        r = one(no_rhs(), c)
        assert r["decision"] == R.KEPT, c
        assert r["reason_kept"].startswith("session b output malformed: "), r["reason_kept"]


def test_validate_accepts_both_well_formed_answers():
    assert R.validate(no_rhs(), "M3", KNOWN) == []
    assert R.validate(inject(), "M3", KNOWN) == []


def test_extra_session_keeps():
    d = R.decide_method("M3", {"a": no_rhs(), "b": no_rhs(), "c": no_rhs()}, KNOWN)
    assert d["decision"] == R.KEPT


def test_norm_path():
    assert R.norm_path("src/Solvers/residuals.jl", KNOWN) == "src/Solvers/residuals.jl"
    assert R.norm_path("/work/x/repo/src/Pkg.jl", KNOWN) == "src/Pkg.jl"
    assert R.norm_path("Solvers/residuals.jl", KNOWN) == "src/Solvers/residuals.jl"
    assert R.norm_path("solver.jl", KNOWN) is None
    assert R.norm_path("", KNOWN) is None


def test_load_session_outputs(tmp_path):
    (tmp_path / "M3" / "a").mkdir(parents=True)
    (tmp_path / "M3" / "b").mkdir(parents=True)
    (tmp_path / "M3" / "a" / "rhs_r7.json").write_text(json.dumps(no_rhs()))
    (tmp_path / "M3" / "b" / "rhs_r7.json").write_text("{not json")
    got = R.load_session_outputs(str(tmp_path), ["M2", "M3"])
    assert got["M2"] == {"a": None, "b": None}
    assert got["M3"]["a"] == no_rhs() and "__problem__" in got["M3"]["b"]
    assert R.decide_method("M3", got["M3"], KNOWN)["decision"] == R.KEPT


def test_candidates_are_the_seven_xcalibre_claims_in_four_methods():
    c = R.candidates()
    assert sorted(c) == [("mberto79/XCALibre.jl", f) for f in ("RK2", "RK3", "RK4", "RK5")]
    assert sorted(x for v in c.values() for x in v) == sorted(f"mberto79/XCALibre.jl#{i}" for i in range(3, 10))
    assert c[("mberto79/XCALibre.jl", "RK3")] == ["mberto79/XCALibre.jl#4", "mberto79/XCALibre.jl#7"]


def test_decision_does_not_mutate_outputs():
    a, b = no_rhs(), no_rhs()
    keep = copy.deepcopy((a, b))
    one(a, b)
    assert (a, b) == keep
