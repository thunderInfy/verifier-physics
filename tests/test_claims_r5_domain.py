"""Round 5 domain rule (benchmark/claims_r5/domain.py; ARTIFACT_PREREG.md s15 15.A5, ANSWERS Q5, Q17, Q18).
Synthetic claims only."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r5"))

import claims_v0 as C  # noqa: E402
import domain as D  # noqa: E402
import resolve as R  # noqa: E402
from synthetic import claim_obj  # noqa: E402


def rc(**over):
    return R.fill(R.single(C.parse_claim(0, claim_obj(**over)), "A", R.SINGLE_WRITER))


def test_repo_classes_from_repos_md():
    cls = D.repo_classes()
    assert len(cls) == 26
    assert sum(v == D.IN_SCOPE for v in cls.values()) == 19
    assert cls["flexi-framework/flexi"] == D.COMPILED_ONLY and cls["code-saturne/code_saturne"] == D.IN_SCOPE


def test_reason_codes_exact():
    assert D.REASON_CODES == ("implicit", "imex_implicit_part", "multistep", "compiled", "no_function_named", "other")


def test_in_domain():
    for mc in ("explicit_rk", "low_storage_rk"):
        d = D.classify(rc(method_class=mc), D.IN_SCOPE)
        assert d.status == D.IN_DOMAIN and d.reason is None


@pytest.mark.parametrize("over,cls,reason", [
    ({"method_class": "implicit"}, D.IN_SCOPE, "implicit"),
    ({"method_class": "imex"}, D.IN_SCOPE, "imex_implicit_part"),
    ({"method_class": "multistep"}, D.IN_SCOPE, "multistep"),
    ({"method_class": "other"}, D.IN_SCOPE, "other"),
    ({}, D.COMPILED_ONLY, "compiled"),
    ({"function": None}, D.IN_SCOPE, "no_function_named"),
    ({"function": None, "method_class": "implicit"}, D.COMPILED_ONLY, "implicit"),
])
def test_out_of_domain(over, cls, reason):
    d = D.classify(rc(**over), cls)
    assert d.status == D.OUT_OF_DOMAIN and d.reason == reason and set(d.reasons) <= set(D.REASON_CODES)


def test_q5_method_class_disagreement_is_out_other():
    r = R.resolve_pair(C.parse_claim(0, claim_obj(method_class="explicit_rk", function=None)),
                       C.parse_claim(0, claim_obj(method_class="implicit", function=None)))
    d = D.classify(r, D.IN_SCOPE)
    assert d.status == D.OUT_OF_DOMAIN and d.reason == "other" and d.text == "other: writers disagree on method_class"
    assert d.reasons == ("no_function_named", "other")


def test_q18_spike_line_explicit_argument():
    c = rc(repo="flexi-framework/flexi")
    assert D.classify(c, D.COMPILED_ONLY).reason == "compiled"
    assert D.classify(c, D.COMPILED_ONLY, spike_lines={"flexi-framework/flexi": "2026-12-20 SPIKE ..."}).status \
        == D.IN_DOMAIN
    assert D.classify(c, D.COMPILED_ONLY, spike_lines={"conservation-laws/ryujin": "x"}).reason == "compiled"


def test_stage_b_population_needs_order():
    a, b, c = rc(order=None, scheme="SomeScheme"), rc(order=None, scheme="SSPRK33"), rc(order=None, method_class="imex")
    assert not D.in_stage_b(a, D.classify(a, D.IN_SCOPE))
    assert D.in_stage_b(b, D.classify(b, D.IN_SCOPE)) and b.order_source == R.ORDER_VIA_LIST
    assert not D.in_stage_b(c, D.classify(c, D.IN_SCOPE))


def test_q17_figure():
    cs = [rc(), rc(function=None), rc(method_class="implicit")]
    f = D.q17_figure(cs, D.IN_SCOPE)
    assert (f["k"], f["n"]) == (2, 3) and f["wilson95"][0] < 2 / 3 < f["wilson95"][1]
    assert D.q17_figure(cs, D.COMPILED_ONLY)["k"] == 0


def test_function_and_scheme_both_null_out_no_function_named():
    # s15 CLARIFICATION: such a claim is OUT OF DOMAIN 'no_function_named' (the reported code, others kept)
    for mc, cls in (("explicit_rk", D.IN_SCOPE), ("implicit", D.IN_SCOPE), ("implicit", D.COMPILED_ONLY)):
        d = D.classify(rc(function=None, scheme=None, order=None, method_class=mc), cls)
        assert d.status == D.OUT_OF_DOMAIN and d.reason == "no_function_named" and "no_function_named" in d.reasons
    # a named function with a null scheme is decided as before
    d = D.classify(rc(scheme=None), D.IN_SCOPE)
    assert d.status == D.IN_DOMAIN
