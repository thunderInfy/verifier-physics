"""The flux_equality form of stated_identity (physverify/schemes/flux_equality.py): the generated Godunov branches,
the per-branch decision on sign cells, the cover check (a gap is MALFORMED, not REFUTED), written denominators, and
the refusals. Each expected verdict was worked out by hand before the checker ran."""

from fractions import Fraction

import pytest

from physverify.expr import parse, to_str
from physverify.schemes import checks, flux_equality as FE, identity

MURMAN = "(uL^2 + uR^2)/4 - sqrt(((uL + uR)/2)^2)*(uR - uL)/2"
MAX_FORM = ("(((uL + sqrt(uL^2))/2)^2/2 + ((uR - sqrt(uR^2))/2)^2/2 + sqrt((((uL + sqrt(uL^2))/2)^2/2 - "
            "((uR - sqrt(uR^2))/2)^2/2)^2))/2")


def square_form(a="uL", b="uR"):
    return f"((max({a}, 0) - min({b}, 0) + abs(max({a}, 0) + min({b}, 0)))/2)^2/2"


def row(block, flux=MURMAN, pde="u^2/2"):
    return {"name": "t", "pde": {"flux": pde}, "scheme": {"numerical_flux": flux}, "named_claims": ["stated_identity"],
            "claims": {"stated_identity": {"form": "flux_equality", **block}}}


def run(block, **kw):
    return identity.stated_identity(row(block, **kw))


SINGLE_WAVE = [{"when": ["uL + uR >= 0"], "target": "uL^2/2"}, {"when": ["0 >= uL + uR"], "target": "uR^2/2"}]


def test_the_godunov_branches_of_burgers():
    got = [(w, to_str(t)) for w, t in FE.godunov_branches(parse("u^2/2"))]
    assert got == [(["uR >= uL", "uL >= 0"], to_str(parse("(uL)^2/2"))),
                   (["uR >= uL", "0 >= uR"], to_str(parse("(uR)^2/2"))),
                   (["0 > uL", "uR > 0"], "0"),
                   (["uL > uR", "uL + uR >= 0"], to_str(parse("(uL)^2/2"))),
                   (["uL > uR", "0 > uL + uR"], to_str(parse("(uR)^2/2")))]


@pytest.mark.parametrize("pde, flux", [
    ("-u^2/2", f"-({square_form('(-uL)', '(-uR)')})"),           # concave: F(uL, uR) = -F_B(-uL, -uR)
    ("u^2/2 + u", f"{square_form('(uL + 1)', '(uR + 1)')} - 1/2"),  # shifted sonic point -1: v = u + 1
    ("3*u^2", f"6*({square_form()})"),                               # scaled: F = 6 F_B
])
def test_the_generated_godunov_flux_of_other_quadratic_fluxes(pde, flux):
    assert run({"target": "godunov"}, flux=flux, pde=pde)["status"] == checks.VERIFIED


@pytest.mark.parametrize("pde", ["u^3/3", "u", "a*u^2", "u^3/u", "sqrt(u^4)"])   # u^3/u: no value at 0
def test_godunov_refuses_a_flux_whose_sonic_point_it_cannot_state(pde):
    r = run({"target": "godunov"}, pde=pde)
    assert r["status"] == checks.UNKNOWN and "quadratic" in r["detail"]


def test_murman_is_godunov_away_from_the_transonic_rarefaction():
    for domain in (["uL >= 0"], ["0 >= uR"], ["uL > uR"]):
        assert run({"target": "godunov", "domain": domain})["status"] == checks.VERIFIED, domain


def test_murman_on_the_plane_is_refuted_at_a_transonic_rarefaction():
    r = run({"target": "godunov"})
    assert r["status"] == checks.REFUTED and r["guarantee"].startswith("exact")
    cx = r["witness"]["counterexample"]
    pt = {k: Fraction(v) for k, v in cx["point"].items()}
    assert pt["uL"] < 0 < pt["uR"] and cx["branch"] == ["0 > uL", "uR > 0"] and cx["target value"] == "0"
    assert [b["result"] for b in r["witness"]["branches"]] == ["holds", "holds", "refuted", "holds", "holds"]


def test_an_empty_branch_is_listed_with_its_conflicting_conditions():
    r = run({"target": "godunov", "domain": ["uL > uR"]})
    assert r["witness"]["branches"][0]["result"] == "empty: no state satisfies all of: uL > uR; uR >= uL"


def test_both_godunov_written_forms_are_godunov_and_equal():
    assert run({"target": "godunov"}, flux=MAX_FORM)["status"] == checks.VERIFIED
    assert run({"target": "godunov"}, flux=square_form())["status"] == checks.VERIFIED
    assert run({"target": square_form()}, flux=MAX_FORM)["status"] == checks.VERIFIED


def test_a_gap_is_malformed_with_a_replayed_point_not_refuted():
    shock_only = [{"when": ["uL > uR", "uL + uR >= 0"], "target": "uL^2/2"},
                  {"when": ["uL > uR", "0 > uL + uR"], "target": "uR^2/2"}]
    r = run({"branches": shock_only})
    assert r["status"] == checks.MALFORMED and "gap" in r["detail"]
    pt = {k: Fraction(v) for k, v in r["witness"]["gap"]["point"].items()}
    assert pt["uL"] <= pt["uR"]
    assert run({"branches": shock_only, "domain": ["uL > uR"]})["status"] == checks.VERIFIED


def test_a_state_where_lhs_has_no_value_is_no_gap():
    """The HLL middle state divides by s2 - s1 = |uR - uL|: the line uL = uR, which neither branch covers, has no
    value there."""
    block = {"let": {"s1": "min(uL, uR)", "s2": "max(uL, uR)"}, "lhs": "(s2*uR - s1*uL - (uR^2/2 - uL^2/2))/(s2 - s1)",
             "branches": [{"when": ["uL > uR"], "target": "(uL + uR)/2"}, {"when": ["uR > uL"], "target": "(uL + uR)/2"}]}
    r = run(block)
    assert r["status"] == checks.VERIFIED
    assert any(a.startswith(identity.DENOMINATORS) for a in r["assumptions"])


def test_written_denominators_and_branches():
    """The one-wave solver with s written as the divided difference (f(uR) - f(uL))/(uR - uL) is the single-wave
    flux, branch by branch; the same with the branches swapped is refuted inside a branch."""
    block = {"let": {"s": "(uR^2/2 - uL^2/2)/(uR - uL)"}, "lhs": "uL^2/2 + min(s, 0)*(uR - uL)"}
    assert run({**block, "branches": SINGLE_WAVE})["status"] == checks.VERIFIED
    swapped = [{"when": b["when"], "target": t["target"]} for b, t in zip(SINGLE_WAVE, SINGLE_WAVE[::-1])]
    r = run({**block, "branches": swapped})
    assert r["status"] == checks.REFUTED and r["witness"]["counterexample"]["point"]["uL"] != \
        r["witness"]["counterexample"]["point"]["uR"]


def test_an_identity_on_a_line_is_decided_on_its_affine_hull():
    """f(uL) = f(uR) on the stationary shocks uL = -uR > 0: N = (uL^2 - uR^2)/2 is not 0, but vanishes on the
    hull of the domain."""
    stationary = ["uL > uR", "uL + uR >= 0", "0 >= uL + uR"]
    assert run({"lhs": "uL^2/2", "target": "uR^2/2", "domain": stationary})["status"] == checks.VERIFIED
    assert run({"lhs": "uL^2/2", "target": "uR^2/2", "domain": stationary[:1]})["status"] == checks.REFUTED


def test_lam_is_positive_at_a_counterexample():
    r = run({"target": "godunov"}, flux="(uL^2 + uR^2)/4 - (uR - uL)/(2*lam)")
    assert r["status"] == checks.REFUTED and Fraction(r["witness"]["counterexample"]["point"]["lam"]) > 0


def test_an_empty_domain_is_malformed():
    r = run({"target": "godunov", "domain": ["uL > 1", "0 > uL"]})
    assert r["status"] == checks.MALFORMED and "empty domain" in r["detail"]


@pytest.mark.parametrize("block, why", [
    ({"target": "uL", "branches": SINGLE_WAVE}, "exactly one of target and branches"),
    ({}, "exactly one of target and branches"),
    ({"branches": []}, "branches is empty"),
    ({"branches": [{"when": "uL > 0", "target": "uL"}]}, "expected"),
    ({"branches": [{"when": ["uL < 0"], "target": "uL"}]}, "is not 'p > q'"),
    ({"target": "uL", "lhs": "abs(uL^2 + uR - 1)"}, "no affine factor"),
    ({"target": "uL", "domain": ["uL^2 > 1"]}, "not affine"),
])
def test_what_the_form_cannot_say_is_unknown(block, why):
    r = run(block)
    assert r["status"] == checks.UNKNOWN and why in r["detail"], r["detail"]


def test_the_exact_division_behind_the_sign_of_a_product():
    x = {**FE.P.mul(FE.P.add(FE.P.var("uL"), FE.P.var("uR")), FE.P.add(FE.P.var("uL"), FE.P.var("uR"), -1))}
    L = FE.P.add(FE.P.var("uL"), FE.P.var("uR"))
    q = FE._quotient(x, L, identity._linear(L))
    assert q == FE.P.add(FE.P.var("uL"), FE.P.var("uR"), -1)
    assert FE._quotient(FE.P.add(x, FE.P.const(1)), L, identity._linear(L)) is None


# ---------------------------------------------------------------- found in review (codex exec, 2026-12-16)

def test_a_let_may_not_rename_a_variable():
    """A let uL = 1 rewrote the generated Godunov conditions but not their targets: a false VERIFIED."""
    r = run({"target": "godunov", "let": {"uL": "1", "uR": "1"}}, flux="uL^2/2")
    assert r["status"] == checks.UNKNOWN and "may not be named like a variable" in r["detail"]


def test_a_cancelled_denominator_of_a_when_condition_is_kept():
    """1/(1/uL) normalises to uL; the only state of the domain, uL = 0, gives the condition no value."""
    r = run({"lhs": "0", "domain": ["uL >= 0", "0 >= uL"], "branches": [{"when": ["1/(1/uL) >= 0"], "target": "0"}]})
    assert r["status"] == checks.MALFORMED and "empty domain" in r["detail"]


def test_a_counterexample_gives_every_written_denominator_a_value():
    """The claim is about the states where every denominator is non-zero, the other branches' targets' too: the
    only state of the first branch, uL = 0, is no state of the claim."""
    r = run({"lhs": "0", "branches": [{"when": ["uL >= 0", "0 >= uL"], "target": "1"}, {"when": [], "target": "0/uL"}]})
    assert r["status"] == checks.VERIFIED, r["detail"]
