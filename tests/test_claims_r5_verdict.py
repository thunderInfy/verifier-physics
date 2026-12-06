"""Round 5 verdict function (benchmark/claims_r5/verdict_r5.py; ARTIFACT_PREREG.md s15 15.B1, 15.B4, ANSWERS Q2, Q11,
s14 errata 1 and 3). Synthetic claims and synthetic checker results only; no map is probed."""
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r5"))

import claims_v0 as C  # noqa: E402
import resolve as R  # noqa: E402
import tableaux_r5 as T  # noqa: E402
import verdict_r5 as V  # noqa: E402
from synthetic import claim_obj  # noqa: E402


def rc(**over):
    return R.fill(R.single(C.parse_claim(0, claim_obj(**over)), "A", R.SINGLE_WRITER))


def exact(p, at_least=False):
    return V.Order(p, at_least, True, f"synthetic: 1..{p} VERIFIED")


def within(p, at_least=False):
    return V.Order(p, at_least, False, f"synthetic: 1..{p} COMPUTED-WITHIN-BOUND")


def acc(aut, non, **kw):
    return V.CheckerResult("ACCEPTED", aut, non, contract_observed="STATE", **kw)


PYG_LIKE = acc(exact(3), exact(1))      # autonomous 3, non-autonomous 1 (stage times all 0)


def test_q2_pygimli_like_unstated_is_candidate_order_below():
    v = V.verdict(rc(scheme="RungeKutta order 3", order=3, time_dependence="unstated"), PYG_LIKE)
    assert v.verdict == V.CANDIDATE and v.classes == (V.ORDER_BELOW,) and v.side == "non-autonomous"
    assert any("R5-1" in n for n in v.notes)


def test_q2_pygimli_like_non_autonomous_is_candidate():
    v = V.verdict(rc(scheme="RungeKutta order 3", order=3, time_dependence="non-autonomous"), PYG_LIKE)
    assert v.verdict == V.CANDIDATE and V.ORDER_BELOW in v.classes


def test_q2_pygimli_like_autonomous_with_evidence_no_candidate():
    c = rc(scheme="RungeKutta order 3", order=3, time_dependence="autonomous")
    assert any("time_dependence" in e.fields for _, e in c.evidence)       # docs say autonomous, cited
    v = V.verdict(c, PYG_LIKE)
    assert v.verdict == V.ACCEPTED and v.findings == () and v.side == "autonomous"


@pytest.mark.parametrize("res", [
    V.CheckerResult("UNKNOWN", cause="adapter construction failed"),
    V.CheckerResult("INCONCLUSIVE", cause="layer 2 not run"),
    V.CheckerResult("UNKNOWN", cause="no fixed-dt entry", contract_observed="INCREMENT", not_a_step="adapts dt"),
])
def test_unknown_inconclusive_never_yield_a_class(res):
    v = V.verdict(rc(order=4, contract="STATE"), res)
    assert v.verdict == res.verdict and v.findings == ()


def test_undecided_side_never_yields_an_order_class():
    v = V.verdict(rc(scheme="X", order=4), acc(exact(2), V.Undecided("checker refusal: 10 stages")))
    assert v.verdict == V.INCONCLUSIVE and v.findings == () and "checker refusal" in v.reason


def test_claim_above_decided_range_inconclusive():
    v = V.verdict(rc(scheme="X", order=4), acc(exact(2, at_least=True), exact(2, at_least=True)))
    assert v.verdict == V.INCONCLUSIVE and v.findings == ()


def test_order_above_reported_not_candidate():
    v = V.verdict(rc(scheme="X", order=2), acc(exact(4), exact(4)))
    assert v.verdict == V.ACCEPTED and v.classes == (V.ORDER_ABOVE,) and v.findings[0].status == V.REPORTED


def test_met():
    v = V.verdict(rc(scheme="X", order=3), acc(exact(3), exact(3)))
    assert v.verdict == V.ACCEPTED and v.findings == () and "meets claim 3" in v.lines[0]


def test_order_below_on_within_bound_side_never_says_certified():
    v = V.verdict(rc(scheme="X", order=3), acc(within(2), within(2)))
    assert v.verdict == V.CANDIDATE
    text = "\n".join(V.render(v))
    assert "within the rounding bound, not certified" in text
    assert not re.search(r"(?<!not )certified", text)


def test_contract_mismatch_reported_no_verdict_change():
    v = V.verdict(rc(scheme="X", order=3, contract="INCREMENT"), acc(exact(3), exact(3)))
    assert v.verdict == V.ACCEPTED and v.classes == (V.CONTRACT_MISMATCH,)
    inc = V.CheckerResult("AFFINE-BUT-INCONSISTENT", contract_observed="INCREMENT", cause="INCREMENT-ONLY")
    v = V.verdict(rc(scheme="X", order=3, contract="STATE"), inc)
    assert v.verdict == V.INCONCLUSIVE and v.classes == (V.CONTRACT_MISMATCH,)
    v = V.verdict(rc(scheme="X", order=3, contract="unstated"), inc)
    assert v.findings == ()


def test_function_not_a_step_reported():
    res = V.CheckerResult("REJECTED", cause="implicit solve", not_a_step="calls a nonlinear solver per step")
    v = V.verdict(rc(order=3), res)
    assert v.verdict == V.INCONCLUSIVE and v.classes == (V.NOT_A_STEP,) and v.findings[0].status == V.REPORTED


def _table(t):
    return T.as_strings(t)


def test_tableau_match_and_mismatch_only_for_list_names():
    ok = acc(exact(3), exact(3), table=_table(T.SSPRK33), table_exact=True)
    v = V.verdict(rc(scheme="SSPRK33", order=3), ok)
    assert v.verdict == V.ACCEPTED and v.findings == () and any("equals the defining tableau" in x for x in v.lines)
    heun = acc(exact(2), exact(2), table=_table(T.HEUN2), table_exact=True)
    v = V.verdict(rc(scheme="SSPRK22", order=2), acc(exact(2), exact(2), table=_table(T.MIDPOINT), table_exact=True))
    assert v.verdict == V.CANDIDATE and v.classes == (V.TABLEAU_MISMATCH,)
    assert V.verdict(rc(scheme="Heun's method", order=2), heun).findings == ()
    # not a list name (bare 'Heun' is left out of the list): no tableau comparison at all
    v = V.verdict(rc(scheme="Heun", order=2), acc(exact(2), exact(2), table=_table(T.MIDPOINT), table_exact=True))
    assert v.findings == ()
    # two list names in the scheme: no comparison
    v = V.verdict(rc(scheme="SSPRK22 / explicit midpoint", order=2),
                  acc(exact(2), exact(2), table=_table(T.RK4), table_exact=True))
    assert v.findings == ()


def test_tableau_not_compared_when_table_not_exact():
    t = _table(T.SSPRK33)
    t["b"] = ["6004799503160661/36028797018963968", "6004799503160661/36028797018963968",
              "6004799503160661/9007199254740992"]
    v = V.verdict(rc(scheme="SSPRK33", order=3), acc(within(3), within(3), table=t, table_exact=False))
    assert v.findings == () and any("not table-exact" in x for x in v.lines)


def test_tableau_mismatch_applies_to_list_filled_order():
    c = rc(scheme="SSPRK33", order=None)
    assert c.order_source == R.ORDER_VIA_LIST
    v = V.verdict(c, acc(exact(3), exact(3), table=_table(T.HEUN2), table_exact=True))
    assert V.TABLEAU_MISMATCH in v.classes and any("closed list" in n for n in v.notes)


def test_explicit_as_run_errata_3():
    v = V.verdict(rc(scheme="SSPKnoth Rosenbrock", order=2), acc(within(3), within(3), explicit_as_run=True))
    assert v.name == V.EXPLICIT_AS_RUN and v.findings == () and "SSPKnoth" not in "\n".join(V.render(v))


def test_null_order_refused():
    with pytest.raises(ValueError):
        V.verdict(rc(scheme="X", order=None), PYG_LIKE)


# ---------------------------------------------------------------- from a harvest configuration record (synthetic)

def _cfg(aut, non, ext=None, verdict="ACCEPTED", **kw):
    orders = {str(i + 1): {"autonomous": a, "nonautonomous": n} for i, (a, n) in enumerate(zip(aut, non))}
    rk = {"orders": orders}
    if ext:
        rk.update(nonautonomous_exact_order=ext[0], nonautonomous_within_bound_order=ext[1])
    return {"config": "synthetic", "verdict": verdict, "rk_round2": rk, "table_kind": "COMPUTED",
            "A": [["0", "0", "0"], ["1", "0", "0"], ["1/4", "1/4", "0"]], "b": ["1/6", "1/6", "2/3"],
            "c": ["0", "0", "0"], **kw}


def test_from_config_pygimli_like():
    cfg = _cfg(["VERIFIED"] * 3 + ["REFUTED"], ["NOT-CERTIFIED"] * 4, ext=(1, 1))
    res = V.from_config(cfg)
    assert res.autonomous == V.Order(3, False, True, res.autonomous.basis)
    assert (res.nonautonomous.order, res.nonautonomous.at_least, res.nonautonomous.certified) == (1, False, True)
    assert res.table_exact is True and res.old_state_exact is True and res.contract_observed == "STATE"
    v = V.verdict(rc(scheme="RungeKutta order 3", order=3, time_dependence="unstated"), res)
    assert v.verdict == V.CANDIDATE and v.classes == (V.ORDER_BELOW,)


def test_from_config_within_bound_not_certified():
    cfg = _cfg(["VERIFIED", "COMPUTED-WITHIN-BOUND", "COMPUTED-WITHIN-BOUND", "COMPUTED-OUTSIDE-BOUND"],
               ["VERIFIED", "COMPUTED-WITHIN-BOUND", "COMPUTED-WITHIN-BOUND", "COMPUTED-OUTSIDE-BOUND"], ext=(1, 3))
    res = V.from_config(cfg)
    assert res.autonomous.order == 3 and not res.autonomous.certified and res.table_exact is False
    assert res.nonautonomous.order == 3 and not res.nonautonomous.certified
    v = V.verdict(rc(scheme="X", order=4), res)
    text = "\n".join(V.render(v))
    assert v.verdict == V.CANDIDATE and not re.search(r"(?<!not )certified", text)


def test_from_config_unknown_and_increment_only():
    res = V.from_config({"config": "x", "verdict": "UNKNOWN", "cause": "crash"})
    assert res.verdict == "UNKNOWN" and res.cause == "crash" and res.autonomous is None
    res = V.from_config({"config": "x", "verdict": "AFFINE-BUT-INCONSISTENT", "flag": "INCREMENT-ONLY"})
    assert res.contract_observed == "INCREMENT"


def test_null_scheme_never_tableau_mismatch():
    # s15 CLARIFICATION: TABLEAU-MISMATCH never applies to a null scheme, whatever table is read
    v = V.verdict(rc(scheme=None, order=2), acc(exact(2), exact(2), table=_table(T.MIDPOINT), table_exact=True))
    assert V.TABLEAU_MISMATCH not in v.classes and v.verdict == V.ACCEPTED
    assert any("null scheme" in x for x in v.lines)
    assert V.compare_tableau(None, _table(T.RK4), True)[0] is None


# ------------------------------------------------------------------ s15 ADAPTER RULES, DEFAULT-CONFIG

def test_default_config_agreement_counts_labelled():
    v = V.verdict(rc(scheme="Some method", order=2), acc(exact(2), exact(2)), default_config=True)
    assert v.verdict == V.ACCEPTED and v.default_config and V.DEFAULT_CONFIG in v.notes and not v.dc_unchecked
    assert V.DEFAULT_CONFIG in V.render(v)[0]
    # ORDER-ABOVE stays reported and the verdict ACCEPTED
    v = V.verdict(rc(scheme="Some method", order=2), acc(exact(3), exact(3)), default_config=True)
    assert v.verdict == V.ACCEPTED and v.classes == (V.ORDER_ABOVE,) and v.findings[0].status == V.REPORTED


def test_default_config_order_below_unchecked_not_candidate():
    claim = rc(scheme="RungeKutta order 3", order=3, time_dependence="unstated")
    assert V.verdict(claim, PYG_LIKE).verdict == V.CANDIDATE          # without the flag: unchanged
    v = V.verdict(claim, PYG_LIKE, default_config=True)
    assert v.verdict == V.INCONCLUSIVE and v.reason == V.DC_UNCHECKED and v.dc_unchecked
    assert v.classes == (V.ORDER_BELOW,) and v.findings[0].status == V.DC_UNCHECKED
    assert not any(f.status == V.CANDIDATE for f in v.findings)
    assert any(V.DC_UNCHECKED in x for x in V.render(v))


def test_default_config_tableau_mismatch_unchecked_then_hand_checked():
    res = acc(exact(2), exact(2), table=_table(T.MIDPOINT), table_exact=True)
    v = V.verdict(rc(scheme="SSPRK22", order=2), res, default_config=True)
    assert v.verdict == V.INCONCLUSIVE and v.reason == V.DC_UNCHECKED and v.classes == (V.TABLEAU_MISMATCH,)
    h = V.verdict(rc(scheme="SSPRK22", order=2), res, default_config=True, hand_checked=True)
    assert h.verdict == V.CANDIDATE and h.hand_checked and h.findings[0].status == V.CANDIDATE
    assert any(V.HAND_CHECK_LABEL in n for n in h.notes) and V.DEFAULT_CONFIG in h.notes


def test_hand_check_needs_default_config():
    with pytest.raises(ValueError, match="DEFAULT-CONFIG"):
        V.verdict(rc(scheme="X", order=2), acc(exact(2), exact(2)), hand_checked=True)


def test_default_config_unknown_unchanged():
    v = V.verdict(rc(scheme="X", order=2), V.CheckerResult("UNKNOWN", cause="no fixed-dt entry"), default_config=True)
    assert v.verdict == V.UNKNOWN and v.findings == () and v.default_config and not v.dc_unchecked
