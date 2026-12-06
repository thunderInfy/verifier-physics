"""Round 5 matching, agreement, resolution and closed-list fill (benchmark/claims_r5/resolve.py; ARTIFACT_PREREG.md
s15 15.A4, R5-2, ANSWERS Q3-Q7, Q15). Synthetic claims only."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r5"))

import claims_v0 as C  # noqa: E402
import resolve as R  # noqa: E402  (puts benchmark/stepmap on sys.path)
import report_r4  # noqa: E402
from synthetic import claim_obj  # noqa: E402


def cl(**over):
    return C.parse_claim(0, claim_obj(**over))


def test_list_is_report_r4s():
    assert R.report_r4.STANDARD_METHOD_NAMES is report_r4.STANDARD_METHOD_NAMES


def test_match_by_function_and_scheme():
    a = [cl(function="f", scheme="SSPRK33"), cl(function="g", scheme="RK4")]
    b = [cl(function="g", scheme="RK4"), cl(function="f", scheme="SSPRK22", order=2)]
    pairs, la, lb = R.match(a, b)
    assert [(x.function, y.function) for x, y in pairs] == [("g", "g")]
    assert [c.scheme for c in la] == ["SSPRK33"] and [c.scheme for c in lb] == ["SSPRK22"]


def test_q6_null_function_matches_on_scheme():
    a = [cl(function=None, scheme="SSPRK33")]
    b = [cl(function="SSPRK33()", scheme="SSPRK33")]
    pairs, la, lb = R.match(a, b)
    assert len(pairs) == 1 and not la and not lb
    rr = R.resolve_repo("example-org/Example.jl", a, b)
    assert rr.claims[0].function is None and rr.claims[0].provenance == R.BOTH
    assert R.match([cl(function=None, scheme="X1")], [cl(function=None, scheme="X1")])[0]


def test_q7_agreement_on_raw_values_before_fill():
    # Both writers leave order null; the scheme is a list name. Raw values agree (null == null) although the fill then
    # sets order 3; and a pair (null, 3) disagrees on raw values although after resolution + fill both would read 3.
    a = [cl(function="f", scheme="SSPRK33", order=None), cl(function="g", scheme="SSPRK33", order=None)]
    b = [cl(function="f", scheme="SSPRK33", order=None), cl(function="g", scheme="SSPRK33", order=3)]
    rr = R.resolve_repo("example-org/Example.jl", a, b)
    assert (rr.agreeing, rr.union, rr.agreement) == (1, 2, 0.5)
    assert [c.order for c in rr.claims] == [3, 3]
    assert [c.order_source for c in rr.claims] == [R.ORDER_VIA_LIST, R.ORDER_VIA_LIST]   # Q3: null + 3 -> null -> fill


def test_q7_agreement_before_r5_1():
    a = [cl(time_dependence="unstated")]
    b = [cl(time_dependence="non-autonomous")]
    rr = R.resolve_repo("example-org/Example.jl", a, b)
    assert rr.agreement == 0.0 and rr.claims[0].time_dependence == "unstated"


def test_union_counts_unmatched():
    a = [cl(function="f"), cl(function="h")]
    b = [cl(function="f"), cl(function="k"), cl(function="m")]
    rr = R.resolve_repo("example-org/Example.jl", a, b)
    assert (rr.matched, rr.union, rr.agreeing) == (1, 4, 1)
    assert sorted(c.provenance for c in rr.claims) == [R.BOTH] + [R.SINGLE_WRITER] * 3


def test_conservative_unstated_over_value():
    rc = R.resolve_pair(cl(contract="STATE", order=3), cl(contract="unstated", order=None))
    assert rc.contract == "unstated" and rc.order is None and rc.order_source is None


def test_lower_order_when_both_cite():
    rc = R.resolve_pair(cl(order=4), cl(order=3))
    assert rc.order == 3 and rc.order_source == R.ORDER_STATED


def test_q5_two_different_stated_values_unstated():
    rc = R.resolve_pair(cl(contract="STATE", time_dependence="autonomous", eltype="Float64"),
                        cl(contract="INCREMENT", time_dependence="non-autonomous", eltype="Float32"))
    assert (rc.contract, rc.time_dependence, rc.eltype) == ("unstated", "unstated", "unstated")
    assert rc.method_class == "explicit_rk" and rc.method_class_reason is None


def test_q5_method_class_disagreement_other():
    rc = R.resolve_pair(cl(method_class="explicit_rk"), cl(method_class="low_storage_rk"))
    assert rc.method_class == "other" and rc.method_class_reason == "other: writers disagree on method_class"


def test_tableau_source_disagreement_unstated():
    rc = R.resolve_pair(cl(tableau_source={"kind": "cited", "text": "A"}),
                        cl(tableau_source={"kind": "cited", "text": "B"}))
    assert rc.tableau_source == C.TableauSource("unstated", None)


def test_fill_single_name():
    rc = R.fill(R.single(cl(scheme="the SSPRK33 method", order=None), "A", R.SINGLE_WRITER))
    assert rc.order == 3 and rc.order_source == R.ORDER_VIA_LIST


def test_fill_classical_rk4_counts_once():
    rc = R.fill(R.single(cl(scheme="classical RK4", order=None), "A", R.SINGLE_WRITER))
    assert rc.order == 4 and rc.order_source == R.ORDER_VIA_LIST


def test_q4_two_names_no_fill():
    for s in ("SSPRK22 or SSPRK33", "Heun's method / SSPRK22", "explicit midpoint method"):
        rc = R.fill(R.single(cl(scheme=s, order=None), "A", R.SINGLE_WRITER))
        assert rc.order is None and rc.order_source is None and "no fill" in rc.fill_note, s


def test_fill_needs_whole_token():
    rc = R.fill(R.single(cl(scheme="SSPRK332", order=None), "A", R.SINGLE_WRITER))
    assert rc.order is None


def test_fill_never_overrides_stated_order():
    rc = R.fill(R.single(cl(scheme="SSPRK33", order=2), "A", R.SINGLE_WRITER))
    assert rc.order == 2 and rc.order_source == R.ORDER_STATED


def test_q15_single_writer_and_excluded():
    rr = R.resolve_repo("example-org/Example.jl", None, [cl(order=None)])
    assert rr.status == R.SINGLE_WRITER_REPO and rr.agreement is None
    assert rr.claims[0].provenance == R.SINGLE_WRITER_REPO and rr.claims[0].writers == ("B",)
    assert rr.claims[0].order == 3     # filled after resolution as well
    rr = R.resolve_repo("example-org/Example.jl", None, None)
    assert rr.status == R.EXCLUDED_REPO and rr.claims == ()


# ---------------------------------------------------------------- s15 CLARIFICATION: null scheme

def test_null_scheme_is_a_matching_value():
    a = [cl(function="f", scheme=None, order=2), cl(function="g", scheme="SSPRK33")]
    b = [cl(function="g", scheme="SSPRK33"), cl(function="f", scheme=None, order=2)]
    pairs, la, lb = R.match(a, b)
    assert sorted((x.function, x.scheme) for x, _ in pairs) == [("f", None), ("g", "SSPRK33")]
    assert not la and not lb
    # a null scheme does not match a named one
    pairs, la, lb = R.match([cl(function="f", scheme=None)], [cl(function="f", scheme="SSPRK33")])
    assert not pairs and len(la) == 1 and len(lb) == 1
    # Q6 unchanged for a named scheme (with a null scheme a null-function claim is unmatchable, next test)
    pairs, la, lb = R.match([cl(function=None, scheme="X1")], [cl(function="f", scheme="X1")])
    assert len(pairs) == 1


def test_function_and_scheme_both_null_never_matched():
    a = [cl(function=None, scheme=None, order=None)]
    b = [cl(function=None, scheme=None, order=None), cl(function="f", scheme=None, order=None)]
    pairs, la, lb = R.match(a, b)
    assert not pairs and len(la) == 1 and len(lb) == 2
    rr = R.resolve_repo("example-org/Example.jl", a, b)
    assert rr.matched == 0 and rr.union == 3
    assert all(c.provenance == R.SINGLE_WRITER for c in rr.claims)


def test_fill_skips_null_scheme():
    r = R.fill(R.single(cl(function="f", scheme=None, order=None), "A", R.SINGLE_WRITER))
    assert r.order is None and r.order_source is None and r.fill_note == R.NULL_SCHEME_NO_FILL
    # a stated order on a null scheme stays as stated
    r = R.fill(R.single(cl(function="f", scheme=None, order=2), "A", R.SINGLE_WRITER))
    assert r.order == 2 and r.order_source == R.ORDER_STATED
