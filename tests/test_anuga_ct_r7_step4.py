"""Round 7 anuga COMPUTED-TRANSCRIBED step 4: the valued forms of the branch-rule entry (PREREG_R7.md, "how the
exact-type run decides branches in the transcription", items 1-4) and its negative controls (item 5).
benchmark/claims_r7/anuga_ct/valued_forms_r7.py, controls_r7.py. None of these needs the anuga venv."""
import os
import sys
from fractions import Fraction

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CT = os.path.join(ROOT, "benchmark", "claims_r7", "anuga_ct")
sys.path.insert(0, CT)

import controls_r7 as C  # noqa: E402
import transcriptions_r7 as T  # noqa: E402
import valued_forms_r7 as VF  # noqa: E402
from physverify.stepmap.forms import ExactNum, LinearForm, Opaque, ProbeRaise, Run  # noqa: E402


def forms(*values):
    run = Run()
    ctx = VF.Ctx(run)
    out = []
    for i, v in enumerate(values):
        b = ("y", i)
        ctx.basis[b] = Fraction(v)
        out.append(VF.ValuedForm({b: Fraction(1)}, run, None, Fraction(v), ctx))
    return run, ctx, out


# ---------------------------------------------------------------- item 1: lockstep values


def test_linear_ops_carry_the_value():
    run, ctx, (x, y) = forms(Fraction(1, 2), Fraction(-3, 4))
    h = ExactNum(Fraction(1, 8), run)
    z = (x + h * y) * 3 - y / 2 + 0
    assert isinstance(z, VF.ValuedForm)
    assert z.coef == {("y", 0): 3, ("y", 1): Fraction(3, 8) - Fraction(1, 2)}
    assert z.value == 3 * (Fraction(1, 2) + Fraction(1, 8) * Fraction(-3, 4)) - Fraction(-3, 8)
    assert VF.lockstep(ctx, [np.array([z, -z], dtype=object)])["ok"]


def test_lockstep_detects_a_wrong_value():
    run, ctx, (x,) = forms(1)
    bad = VF.ValuedForm(x.coef, run, None, Fraction(2), ctx)
    assert not VF.lockstep(ctx, [np.array([bad], dtype=object)])["ok"]


# ---------------------------------------------------------------- item 2: two kinds of comparison


def _with(ctx, src, name, *args):
    fn = VF.instrument(name, src)
    with VF.use(ctx, fn):
        return fn(*args)


def test_constant_compare_is_kind_a_and_reads_no_value():
    run, ctx, _ = forms()
    src = "def g(d):\n    return 1 if d <= 0 else 2\n"
    assert _with(ctx, src, "g", ExactNum(1, run)) == 2
    assert _with(ctx, src, "g", LinearForm({}, run)) == 1      # a basis-free form is the constant 0
    assert [r["kind"] for r in ctx.log] == ["a", "a"]


def test_form_compare_is_kind_b_decided_by_value():
    run, ctx, (x, y) = forms(0, Fraction(1, 2))
    src = "def g(x):\n    return 7 if x == 0 else 7\n"
    _with(ctx, src, "g", x)
    _with(ctx, src, "g", y)
    assert [(r["kind"], r["branch"]) for r in ctx.log] == [("b", True), ("b", False)]
    assert all(r["arms_identical"] for r in ctx.log)


def test_compare_outside_a_transcription_still_stops():
    run, ctx, (x,) = forms(0)
    with pytest.raises(ProbeRaise):
        bool(x == 0)


# ---------------------------------------------------------------- item 3: both arms


def test_both_arms_differ_is_logged():
    run, ctx, (x,) = forms(1)
    src = "def g(x):\n    return x if x == 0 else 2 * x\n"
    r = _with(ctx, src, "g", x)
    assert r.coef == {("y", 0): 2}
    rec = ctx.log[0]
    assert rec["arms_identical"] is False and rec["arm_true"] == "1*y[0]" and rec["arm_false"] == "2*y[0]"


def test_both_arms_with_a_call_fail_closed():
    run, ctx, (x,) = forms(1)
    src = "def g(x):\n    return abs(0) if x == 0 else 0\n"
    _with(ctx, src, "g", x)
    assert ctx.log[0]["arms_identical"] is False


def test_if_statement_on_a_form_fails_closed():
    run, ctx, (x,) = forms(1)
    src = "def g(x):\n    if x == 0:\n        return 0\n    return 0\n"
    _with(ctx, src, "g", x)
    assert ctx.log[0]["kind"] == "b" and ctx.log[0]["arms_identical"] is False


def test_arm_rule_off_checks_nothing():
    run, ctx, (x,) = forms(1)
    ctx.rules["arm_rule"] = False
    _with(ctx, "def g(x):\n    return x if x == 0 else 2 * x\n", "g", x)
    assert ctx.log[0]["arms_identical"] is None


# ---------------------------------------------------------------- item 4: division


def test_structural_zero_numerator_gives_zero():
    run, ctx, (x,) = forms(0)              # the divisor's VALUE is 0, it is not structurally 0
    assert (0 / x) == 0 and (Fraction(0) / x) == 0 and (LinearForm({}, run) / x) == 0
    assert all(d["numerator"] == "structural 0" for d in ctx.divisions)


def test_value_zero_numerator_is_never_read_as_zero():
    run, ctx, (x, y, z) = forms(Fraction(1, 2), Fraction(1, 2), 3)
    num = x - y                             # value 0, not structurally 0
    assert num.value == 0 and num.coef
    assert isinstance(num / z, Opaque)
    assert not ctx.divisions


def test_value_zero_rule_off_reads_zero():
    run, ctx, (x, y, z) = forms(Fraction(1, 2), Fraction(1, 2), 3)
    ctx.rules["structural_zero"] = False
    assert ((x - y) / z) == 0 and "rule off" in ctx.divisions[0]["result"]


def test_nonzero_number_over_form_is_nonlinear_and_zero_form_divisor_stops():
    run, ctx, (x,) = forms(2)
    assert isinstance(1 / x, Opaque)
    with pytest.raises(ProbeRaise):
        x / LinearForm({}, run)


def test_division_by_a_constant_is_linear():
    run, ctx, (x,) = forms(Fraction(3, 2))
    z = x / ExactNum(3, run)
    assert z.coef == {("y", 0): Fraction(1, 3)} and z.value == Fraction(1, 2)


# ---------------------------------------------------------------- the transcription: instrumented == original


def test_instrumented_update_equals_original_on_doubles():
    import phase_a_r7 as P
    orig = T.load("_update")
    inst = VF.instrument("_update", T.SOURCES["_update"])
    for s in P.HELPER_INPUTS["_update"]:
        outs = []
        for fn in (orig, inst):
            arrs = {n: [float(x) for x in s[n]] for n in ("centroid_values", "explicit_update",
                                                         "semi_implicit_update")}
            with VF.use(VF.Ctx(), inst):
                err = fn(len(arrs["centroid_values"]), float(s["timestep"]), arrs["centroid_values"],
                         arrs["explicit_update"], arrs["semi_implicit_update"])
            outs.append((err, {n: [(type(x).__name__, float(x).hex()) for x in v] for n, v in arrs.items()}))
        assert outs[0] == outs[1], s["id"]


def test_update_631_on_valued_forms_gives_identical_arms():
    run, ctx, (a, b) = forms(0, Fraction(1, 2))
    h = ExactNum(Fraction(1, 8), run)
    cv = [a, b]
    eu = [b * 2, a * 3]
    si = [0, 0]
    fn = VF.instrument("_update", T.SOURCES["_update"])
    with VF.use(ctx, fn):
        assert fn(2, h, cv, eu, si) == 0
    kinds = [(r["site"]["mirrors"], r["kind"]) for r in ctx.log]
    assert kinds == [("quantity_openmp.c:631", "b"), ("quantity_openmp.c:638", "a")] * 2
    assert all(r["arms_identical"] for r in ctx.log if r["kind"] == "b")
    assert si == [0, 0] and cv[0].coef == {("y", 0): 1, ("y", 1): Fraction(1, 4)}


# ---------------------------------------------------------------- item 5: the controls


def test_controls_behave_and_fail_with_their_rule_off():
    doc = C.build()
    v = {x["toy"]: x for x in doc["verdicts"]}
    assert v["ARMS_DIFFER"]["behaves_with_rules_on"] and v["ARMS_DIFFER"]["fails_with_rule_off"]
    assert v["VALUE_ZERO"]["behaves_with_rules_on"] and v["VALUE_ZERO"]["fails_with_rule_off"]
    assert v["STRUCT_ZERO"]["behaves"] and v["CONST_CMP"]["behaves"]
    assert doc["all_controls_behave"]


def test_controls_generator_check():
    if not os.path.isfile(C.OUT_JSON):
        pytest.skip("CONTROLS_R7.json not generated yet")
    assert C.main(["--check"]) == 0


# ---------------------------------------------------------------- the step 4 rows of REPORT_ANUGA_CT_R7


def _report():
    import json
    import phase_b_r7 as B
    with open(B.OUT_JSON) as fh:
        return B, json.load(fh)


def test_report_step4_rows():
    B, d = _report()
    assert d["controls"]["ok"] and d["valued_forms_sha256"] == d["controls"]["valued_forms_sha256"]
    for r in d["grades"]:
        va = d["methods"][r["method"]]["exact"]["valued"]
        line = B.row_line(r)
        assert B.LIMIT in line and B.EQUIV_CLAUSE in line and "trusted step:" in line
        assert r["claim"].endswith(("#3", "#4")) == (B.NOT_REACHED_DE in line)
        assert va["summary"]["rules"] == VF.RULES_DEFAULT
        if r["grade"].startswith("COMPUTED-TRANSCRIBED"):
            assert va["gradable"] and va["summary"]["all_b_arms_identical"] and va["summary"]["lockstep"]["ok"]
            assert "does not depend on the path" in r["grade"]
            assert all(b["arms_identical"] is True for b in va["b_rows"])
            assert len(va["b_rows"]) == va["summary"]["counts"]["b"] > 0
            pa = va["phase_a_point"]
            assert pa["y1_values_equal_fraction_run"] and pa["branches_equal_doubles"]


def test_report_radius_clause_on_grade_rows():
    from fractions import Fraction
    B, d = _report()
    with open(B.OUT_MD) as fh:
        lines = fh.read().splitlines()
    for r in d["grades"]:
        a = d["methods"][r["method"]]["exact"]["valued"]["analyse"]
        row = [ln for ln in lines if ln.startswith(f"- **{r['claim']}**")]
        assert len(row) == 1 and row[0] == B.row_line(r)
        if r["method"] == "rk2":
            assert all(x == "0" for k in ("A", "b", "c") for x in B._flat(a["radius"][k]))
            assert "the rk2 table is exact (all radii 0" in row[0]
        else:
            mx = max(Fraction(x) for x in a["radius"]["b"])
            assert mx > 0 and all(x == "0" for k in ("A", "c") for x in B._flat(a["radius"][k]))
            assert all(y["kind"] == "EXACT" for y in a["y_rule"])
            assert (f"b carries a radius of at most {mx} (about {float(mx):.3g}) from the double constant 3.0 at "
                    "generic_domain.py:2415") in row[0]
            assert "A, c and y-coefficients exact" in row[0] and "physverify/stepmap/forms.py:136" in row[0]
            assert "not exact" not in row[0] and "the rk2 table is exact" not in row[0]


def test_radius_cause_is_the_division_not_the_constant():
    # 3.0 enters exact; the division of a 1/2-coefficient by it is counted as one rounding (forms.py:136)
    from fractions import Fraction
    from physverify.stepmap import forms as F
    three = F.float_meta(Fraction(3))
    assert not three.floating and three.fp
    q = F.meta_div(F.exact_meta(Fraction(1, 2)), three, Fraction(3), Fraction(1, 6))
    assert q.n == 1 and F.bound(q) == Fraction(1, 54043195528445946)


def test_report_b_rows_rendered():
    B, d = _report()
    with open(B.OUT_MD) as fh:
        text = fh.read()
    n = sum(len(m["exact"]["valued"]["b_rows"]) for m in d["methods"].values())
    rows = [ln for ln in text.splitlines() if ln.startswith("| ") and "(quantity_openmp.c:631)" in ln]
    assert len(rows) == n
