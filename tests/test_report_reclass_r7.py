"""Round 7 report plumbing for PREREG_R7.md (benchmark/claims_r7/report_reclass_r7.py), on synthetic input only:
no writer output exists yet, so no real round 7 number is produced here."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r7"))

import report_reclass_r7 as P  # noqa: E402
import rhs_r7 as R  # noqa: E402

LIMIT = "two blind sessions of the same model; errors may be correlated; agreement is weaker than independent review"
TRIXI2 = "trixi-framework/Trixi.jl#2"
XC = [f"mberto79/XCALibre.jl#{i}" for i in range(3, 10)]
PRE = [f"other/Pkg.jl#{i}" for i in range(15)] + XC + [TRIXI2]
METHOD = {XC[0]: "RK2", XC[1]: "RK3", XC[4]: "RK3", XC[2]: "RK4", XC[5]: "RK4", XC[3]: "RK5", XC[6]: "RK5"}
CP = {"a": {"answer": R.FIXED_REASON, "step": {"path": "src/s.jl", "line": 10, "line_end": None, "function": "step!"},
            "stage_operator": {"path": "src/s.jl", "line": 99, "line_end": None, "function": "op!"}},
      "b": {"answer": R.FIXED_REASON, "step": {"path": "src/s.jl", "line": 11, "line_end": None, "function": "step!"},
            "stage_operator": {"path": "src/s.jl", "line": 99, "line_end": 120, "function": "op!"}}}


def us(*ids):
    d = {c: {"class": None, "why": "no open range in the docs the claim cites"} for c in PRE}
    for c in ids:
        d[c] = {"class": P.UNDER_SPECIFIED, "why": "open range, no docs-named member, no reachable example"}
    return d


def rows(moved):
    return [{"claim": c, "method": METHOD[c], "decision": R.MOVED if c in moved else R.KEPT,
             "call_paths": CP, "reason_kept": None if c in moved else "session b output missing"} for c in XC]


def test_rule_constants_agree():
    assert P.MOVED_RHS == R.MOVED and P.LIMITATION == LIMIT
    assert P.EXPECTED == {TRIXI2, *XC}


def test_expected_set_branch():
    rep = P.build(PRE, us(TRIXI2), rows(set(XC)))
    assert rep["denominators"] == {"preregistered": 23, "after_entry": 15}
    assert rep["moved"] == XC + [TRIXI2]
    assert rep["differs_from_expected"] is None
    assert rep["under_specified"]["count"] == 1 and rep["no_injectable_rhs"]["count"] == 7
    md = P.render_md(rep)
    first = md.split("\n\n")[1]
    assert first == "The moved set equals the set expected in PREREG_R7.md item 3."
    assert "preregistered 23" in md and "after the 2026-12-08 entry 15" in md
    assert "UNDER-SPECIFIED: 1: trixi-framework/Trixi.jl#2" in md
    assert ("mberto79/XCALibre.jl#4 [RK3]: session a: step src/s.jl:10 (step!), stage operator src/s.jl:99 (op!); "
            "session b: step src/s.jl:11 (step!), stage operator src/s.jl:99-120 (op!)") in md


def test_differs_branch_first_paragraph():
    rep = P.build(PRE, us(TRIXI2, "other/Pkg.jl#3"), rows({XC[1], XC[4]}))     # RK3 only, plus a surprise
    assert rep["denominators"] == {"preregistered": 23, "after_entry": 23 - 4}
    assert rep["differs_from_expected"] == {"moved_not_expected": ["other/Pkg.jl#3"],
                                            "expected_not_moved": [XC[0], XC[2], XC[3], XC[5], XC[6]]}
    md = P.render_md(rep)
    first = md.split("\n\n")[1]
    assert first.startswith("**The moved set differs from the set expected in PREREG_R7.md item 3**")
    assert "Moved but not expected: other/Pkg.jl#3." in first
    assert "Expected but not moved: " + ", ".join([XC[0], XC[2], XC[3], XC[5], XC[6]]) in first
    assert "no claim was moved by hand" in first
    assert f"- {XC[0]} [RK2]: session b output missing" in md
    assert [k["claim"] for k in rep["kept_not_reached"]] == [XC[0], XC[2], XC[3], XC[5], XC[6]]


def test_nothing_moved_differs_too():
    rep = P.build(PRE, us(), rows(set()))
    assert rep["denominators"]["after_entry"] == 23 and rep["moved"] == []
    md = P.render_md(rep)
    assert "Moved but not expected: none." in md
    assert "OUT OF DOMAIN, no injectable right-hand side: 0 (" + LIMIT + ")." in md


def test_limitation_line_is_next_to_the_rhs_count_always():
    for moved in (set(), {XC[0]}, set(XC)):
        md = P.render_md(P.build(PRE, us(TRIXI2), rows(moved)))
        line = next(x for x in md.splitlines() if x.startswith("OUT OF DOMAIN, no injectable right-hand side:"))
        assert line.startswith(f"OUT OF DOMAIN, no injectable right-hand side: {len(moved)} ({LIMIT})")


def test_claims_outside_the_population_are_not_moved():
    rep = P.build(PRE, dict(us(TRIXI2), **{"x/Y.jl#0": {"class": P.UNDER_SPECIFIED, "why": "w"}}), rows(set(XC)))
    assert "x/Y.jl#0" not in rep["moved"] and rep["ignored_not_in_population"] == ["x/Y.jl#0"]
    assert rep["denominators"]["after_entry"] == 15


def test_baseline_has_23_and_contains_the_expected_set():
    ids = P.baseline_ids()
    assert len(ids) == 23 and P.EXPECTED <= set(ids)
