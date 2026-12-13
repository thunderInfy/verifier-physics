"""A stated identity's VERIFIED needs a point of its stated domain (docs/FAULTS.md, the empty-set family,
2026-12-13 addition). `identity.stated_identity` used to answer VERIFIED when LHS - RHS normalises to 0, "for all
states in the stated domain", without asking whether that domain has a state. The domain is the stated conditions,
lam = dt/dx > 0 where the claim involves lam, and every written denominator non-zero. Now: a point found by the
point search, or, when every condition is affine, an exact decision over Q (Fourier-Motzkin elimination, with the
sign cases of N/Dn and D != 0); empty -> MALFORMED with the conflicting conditions named; not decided (a polynomial
condition with no point found, or past the caps) -> UNKNOWN."""

import json

import pytest

from physverify.schemes import check, identity

PAIR = {"name": "t", "pde": {"flux": "u^2/2"}, "scheme": {"numerical_flux": "(uL^2 + uL*uR + uR^2)/6"},
        "named_claims": ["stated_identity"],
        "claims": {"stated_identity": {"form": "entropy_pair", "eta": "u^2/2", "q": "u^3/3"}}}
LF = {"name": "t", "pde": {"flux": "a*u"}, "params": {"a": "1"},
      "scheme": {"numerical_flux": "a*(uL + uR)/2 - (uR - uL)/(2*lam)"}, "named_claims": ["stated_identity"],
      "claims": {"stated_identity": {"form": "viscosity_form", "Q": "1/lam"}}}
AMP = {"name": "t", "pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"numerical_flux": "a*uL"},
       "named_claims": ["stated_identity"],
       "claims": {"stated_identity": {"form": "amplification", "g": "1 - nu + nu*z^-1"}}}


def with_(base, domain=None, **block):
    s = json.loads(json.dumps(base))
    s["claims"]["stated_identity"].update(block)
    if domain is not None:
        s["claims"]["stated_identity"]["domain"] = domain
    return s


def row(s):
    return identity.stated_identity(s)


def test_the_specs_are_verified_without_a_domain():
    for s in (PAIR, LF, AMP):
        assert row(s)["status"] == "VERIFIED", row(s)


@pytest.mark.parametrize("s, named", [
    pytest.param(with_(PAIR, ["u - 1 > 0", "0 - u > 0"]), ["u - 1 > 0", "0 - u > 0"], id="u > 1 and u < 0"),
    pytest.param(with_(PAIR, ["u > 1", "1 - u >= 0"]), ["u > 1", "1 - u >= 0"], id="u > 1 and u <= 1"),
    pytest.param(with_(PAIR, ["u - 1 > 0", "2 - u > 0", "(u - 1)/(u - 2) > 0"]),
                 ["u - 1 > 0", "2 - u > 0", "(u - 1)/(u - 2) > 0"], id="N/Dn with a sign split"),
    pytest.param(with_(LF, ["uL - uR > 0", "uR - uL > 0"]), ["uL - uR > 0", "uR - uL > 0"], id="two variables"),
    pytest.param(with_(LF, ["0 - lam >= 0"]), ["0 - lam >= 0", "lam = dt/dx > 0"], id="lam <= 0 against lam > 0"),
    pytest.param(with_(LF, ["uR - uL >= 0", "uL - uR >= 0"], Q="1/lam + (uR - uL)/(uR - uL) - 1"),
                 ["uR - uL >= 0", "uL - uR >= 0", "uR - uL != 0 (a denominator the spec writes)"],
                 id="a denominator that is 0 on the whole domain"),
    pytest.param(with_(AMP, ["nu - 1 > 0", "0 - nu > 0"]), ["nu - 1 > 0", "0 - nu > 0"], id="amplification, nu"),
])
def test_an_empty_affine_domain_is_malformed(s, named):
    r = row(s)
    assert r["status"] == "MALFORMED" and r["detail"].startswith("ill-posed: empty domain"), r
    assert sorted(r["witness"]["empty domain"]) == sorted(named), r["witness"]
    v = check(s)["claims"][0]
    assert v["verdict"] == "MALFORMED" and "empty domain" in v["detail"], v


def test_only_the_conflicting_conditions_are_named():
    r = row(with_(PAIR, ["u + 5 > 0", "u - 1 > 0", "0 - u > 0", "u + 7 >= 0"]))
    assert r["status"] == "MALFORMED" and r["witness"]["empty domain"] == ["u - 1 > 0", "0 - u > 0"], r


@pytest.mark.parametrize("s, point, how", [
    pytest.param(with_(PAIR, ["u >= 1", "1 - u >= 0"]), {"u": "1"}, "the point search", id="u = 1: one point"),
    pytest.param(with_(PAIR, ["u - 1/7 > 0", "1/6 - u > 0"]), {"u": "13/84"}, "Fourier-Motzkin",
                 id="a narrow interval the search misses"),
    pytest.param(with_(LF, ["uR - uL - 1/7 > 0", "1/6 - uR + uL > 0"]), None, "Fourier-Motzkin",
                 id="two variables, narrow"),
    pytest.param(with_(PAIR, ["(u - 1)/(u - 2) > 0", "0 - u > 0"]), None, "the point search", id="N/Dn, u < 0"),
    pytest.param(with_(PAIR, ["u^2 - 2 > 0"]), {"u": "2"}, "the point search", id="polynomial, with a witness"),
    pytest.param(LF, {"lam": "1"}, "the point search", id="lam > 0 and lam != 0, no stated domain"),
])
def test_a_domain_with_a_point_keeps_verified_and_records_the_point(s, point, how):
    r = row(s)
    assert r["status"] == "VERIFIED", r
    got = r["witness"]["a point of the domain"]
    assert how in got["found by"], got
    if point is not None:
        assert {k: v for k, v in got.items() if k != "found by"} == point, got
    # the recorded point satisfies every condition, read again from the spec
    pt = {k: identity.Fraction(v) for k, v in got.items() if k != "found by"}
    conds = identity._conditions(s, list(identity._sides(s, s["claims"]["stated_identity"]["form"])[:2]), lam=True)
    assert identity._holds(conds, {**{x: identity.Fraction(0) for x in identity._names(conds)}, **pt})


@pytest.mark.parametrize("domain", [
    pytest.param(["1/100 - (u^2 - 2)^2 > 0"], id="near sqrt(2), no rational found"),
    pytest.param(["0 - u^2 > 0"], id="empty, not decided"),
])
def test_a_polynomial_domain_with_no_point_found_is_unknown(domain):
    r = row(with_(PAIR, domain))
    assert r["status"] == "UNKNOWN", r
    assert "not shown to have a point (conditions not affine" in r["detail"], r


def test_the_sign_case_cap():
    split = [f"(u - {k})/(u + {k}) >= 0" for k in range(3, 10)]           # 2 cases each, and u + k != 0 two more
    r = row(with_(PAIR, ["u - 1 > 0", "0 - u > 0", *split]))
    assert r["status"] == "UNKNOWN" and "16384 sign cases, more than 64" in r["detail"], r
    assert "not shown to have a point" in r["detail"]


def test_the_elimination_cap(monkeypatch):
    monkeypatch.setattr(identity, "FM_CAP", 1)
    r = row(with_(LF, ["uL - uR > 0", "uR - uL > 0", "uL + uR > 0", "0 - uL - uR > 0"]))
    assert r["status"] == "UNKNOWN" and "more than 1 inequalities" in r["detail"], r


def test_verified_shows_lam_and_the_written_denominators_it_assumed():
    r = row(LF)
    assert r["status"] == "VERIFIED", r
    assert r["assumptions"] == ["every denominator of the stated expressions is non-zero: 2 * lam != 0, lam != 0",
                                "lam = dt/dx > 0"], r


def test_verified_shows_a_denominator_of_the_stated_domain():
    r = row(with_(PAIR, ["(u - 1)/(u - 2) > 0", "0 - u > 0"]))
    assert r["status"] == "VERIFIED", r
    assert r["assumptions"] == ["every denominator of the stated expressions is non-zero: u - 2 != 0",
                                "states in the domain (u - 1)/(u - 2) > 0, 0 - u > 0"], r


def test_no_assumption_is_added_when_the_domain_decision_added_none():
    assert row(PAIR)["assumptions"] == []
    assert row(with_(PAIR, ["u - 1 > 0"]))["assumptions"] == ["states in the domain u - 1 > 0"]


@pytest.mark.parametrize("s, named", [
    pytest.param(with_(PAIR, ["u - 1 > 0", "0 - u > 0"], q="u^3/3 + u"), ["u - 1 > 0", "0 - u > 0"],
                 id="entropy_pair, u > 1 and u < 0"),
    pytest.param(with_(LF, ["0 - lam >= 0"], Q="1/lam + 1"), ["0 - lam >= 0", "lam = dt/dx > 0"],
                 id="viscosity_form, lam <= 0 against lam > 0"),
    pytest.param(with_(AMP, ["nu - 1 > 0", "0 - nu > 0"], g="1 - nu + nu*z^-1 + nu"), ["nu - 1 > 0", "0 - nu > 0"],
                 id="amplification, nu"),
])
def test_a_non_zero_residual_on_an_empty_domain_is_malformed(s, named):
    """Before: no counterexample point exists in an empty domain, so the row was UNKNOWN ("no witness found")."""
    r = row(s)
    assert r["status"] == "MALFORMED" and r["detail"].startswith("ill-posed: empty domain"), r
    assert "no witness found" in r["detail"] and r["witness"]["residual LHS - RHS" if "g" not in
                                                              s["claims"]["stated_identity"] else "residual g - symbol"]
    assert sorted(r["witness"]["empty domain"]) == sorted(named), r["witness"]
    v = check(s)["claims"][0]
    assert v["verdict"] == "MALFORMED" and "empty domain" in v["detail"], v


@pytest.mark.parametrize("s, status", [
    pytest.param(with_(PAIR, ["u - 1 > 0"], q="u^3/3 + u"), "REFUTED", id="a witness in the domain"),
    pytest.param(with_(PAIR, ["1/100 - (u^2 - 2)^2 > 0"], q="u^3/3 + u"), "UNKNOWN",
                 id="non-empty, no rational point found"),
    pytest.param(with_(PAIR, ["0 - u^2 > 0"], q="u^3/3 + u"), "UNKNOWN", id="empty, not decided (not affine)"),
])
def test_a_non_zero_residual_on_a_domain_not_shown_empty_is_unchanged(s, status):
    r = row(s)
    assert r["status"] == status, r
    if status == "UNKNOWN":
        assert r["detail"] == "non-zero residual but no witness found in the domain", r
        assert "empty domain" not in r["witness"]


def test_refuted_is_unchanged_its_counterexample_is_a_point_of_the_domain():
    s = with_(PAIR, ["u - 1/2 > 0"], q="u^3/3 + u")
    r = row(s)
    assert r["status"] == "REFUTED", r
    pt = {k: identity.Fraction(v) for k, v in r["witness"]["counterexample"]["point"].items()}
    assert pt["u"] > identity.Fraction(1, 2)
