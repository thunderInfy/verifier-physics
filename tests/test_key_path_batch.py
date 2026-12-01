"""The key-path batch of 2026-12-01 (benchmark/differential/fix1/PREREG_FIX1.md): Tadmor's check on Q, ill-posed
entropy pairs with a witness, witnesses off vanishing denominators, the empty-set family, and the checker's size
bounds (physverify/limits.py). One test per change; the specs are small and written here."""

from __future__ import annotations

import json
from fractions import Fraction

import pytest

from physverify import expr, limits
from physverify.schemes import check, checks, linear, poly as P

BURGERS_EO = "((uL + abs(uL))/2)^2/2 + ((uR - abs(uR))/2)^2/2"
LF = "(uL^2 + uR^2)/4 - q*(uR - uL)/(2*lam)"


def _entropy(flux: str, eta: str, q: str, cfl=None, params=None) -> dict:
    claim = {"eta": eta, "q": q, **({"cfl": cfl} if cfl else {})}
    return checks.entropy_stability({"pde": {"flux": "u^2/2"}, "params": params or {},
                                     "scheme": {"numerical_flux": flux}, "claims": {"entropy_stability": claim}})


# ---------------------------------------------------------------- 1. Tadmor on Q

def test_a_quartic_entropy_is_decided_without_dividing_by_the_jump_of_v():
    """eta = u^4/4: [v] = uR^3 - uL^3, and [v]/(uR - uL) = uL^2 + uL uR + uR^2 is no monomial, so F* was never
    formed (UNKNOWN: 'division by a sum'). Engquist-Osher is an E-flux: VERIFIED on Q itself."""
    r = _entropy(BURGERS_EO, "u^4/4", "u^5/5")
    assert r["status"] == checks.VERIFIED, r["detail"]
    assert r["witness"]["F_star = [psi]/[v]"].startswith("not written")


def test_the_line_decision_certifies_lax_friedrichs_with_a_quartic_entropy_under_a_bound():
    """In w = lam*u, lam^3 * D is a quadratic plus a cubic on the box |w| <= c: decided on lines through 0."""
    r = _entropy(LF, "u^4/4", "u^5/5", cfl="3/2", params={"q": "1/2"})
    assert r["status"] == checks.VERIFIED, r["detail"]
    cert = r["witness"]["cells"][0]["certificate"]
    assert cert["method"].startswith("lines through 0") and cert["box"] == "|uL|, |uR| <= 3/2"


def test_the_line_decision_refutes_with_a_point_the_replay_confirms():
    """Lax-Friedrichs with too little viscosity for the bound: a point with Q < 0, replayed from the spec."""
    r = _entropy(LF, "u^4/4", "u^5/5", cfl="6", params={"q": "1/2"})
    assert r["status"] == checks.REFUTED, r["detail"]
    pt = {k: Fraction(v) for k, v in r["witness"]["counterexample"]["point"].items()}
    assert Fraction(r["witness"]["counterexample"]["Q"]) < 0 and pt


def test_box_decide_on_a_polynomial_of_two_degrees():
    T = P.from_expr(expr.parse("uL^2 + uL*uR + uR^2 + (uR^3 - uL^3)/20"))
    box = [P.from_expr(expr.parse(s)) for s in ("1 - uL", "1 + uL", "1 - uR", "1 + uR")]
    assert checks.box_decide(T, box)["nonneg"]
    wide = [P.from_expr(expr.parse(s)) for s in ("100 - uL", "100 + uL", "100 - uR", "100 + uR")]
    got = checks.box_decide(T, wide)
    assert not got["nonneg"] and any(P.evaluate(T, p) < 0 for p in got["points"])


def test_the_previous_verdicts_and_witnesses_of_the_quadratic_entropy_are_kept():
    """Q = -[v](F - F*) and [psi] - [v] F are the same normal form wherever F* was formed: Roe without a fix is
    refuted at the same point with the same Q (tests/test_schemes.py pins it too)."""
    r = _entropy("(uL^2 + uR^2)/4 - abs(uL + uR)/4*(uR - uL)", "u^2/2", "u^3/3")
    assert r["status"] == checks.REFUTED
    assert r["witness"]["counterexample"]["point"] == {"uL": "-1", "uR": "1"}


# ---------------------------------------------------------------- 2. ill-posed entropy pairs

def test_an_invalid_entropy_pair_is_ill_posed_with_a_rational_witness():
    r = _entropy(BURGERS_EO, "u^2/2", "-u^3/3")
    assert r["status"] == checks.MALFORMED and r["detail"].startswith("ill-posed: entropy pair")
    w = r["witness"]["ill_posed"]
    assert w["point"] == {"u": "1"} and Fraction(w["q'"]) != Fraction(w["eta'*f'"])


def test_a_non_convex_entropy_is_ill_posed_with_a_rational_witness():
    r = _entropy(BURGERS_EO, "u^3/3", "u^4/4")
    assert r["status"] == checks.MALFORMED and "is not convex" in r["detail"]
    assert Fraction(r["witness"]["ill_posed"]["eta''"]) < 0


def test_convexity_is_decided_where_the_form_does_not_show_it():
    assert checks._convexity(expr.parse("u^4/12 - u^3/3 + u^2/2")) is True        # eta'' = (u - 1)^2
    bad = checks._convexity(expr.parse("u^4/12 - u^2"))                            # eta'' = u^2 - 2
    assert bad[0] == "negative" and bad[2] < 0 and bad[1] ** 2 - 2 == bad[2]


# ---------------------------------------------------------------- 3. witnesses off vanishing denominators (audit)

def _linear_spec(flux: str, params: dict, claims: dict) -> dict:
    return {"name": "audit", "pde": {"flux": "a*u"}, "params": params, "scheme": {"numerical_flux": flux},
            "claims": claims}


def test_positivity_is_refuted_away_from_nu_0_where_the_flux_divides_by_lam():
    spec = _linear_spec("a*(uL + uR)/2 - q*(uR - uL)/(2*lam)", {"a": "1/3", "q": "25/16"},
                        {"positive_cfl": ["0", "101/100"]})
    r = checks.positivity(spec)
    assert r["status"] == checks.REFUTED and Fraction(r["witness"]["violating_nu"]) != 0, r["detail"]


def test_von_neumann_is_refuted_away_from_nu_0():
    """1 - |g|^2 < 0 only for small nu here; nu = 0 (lam = 0) is no state of a flux written with /lam."""
    spec = _linear_spec("a*(uL + uR)/2 - q*(uR - uL)/(2*lam) + s*a^2*lam*(uR - uL)/2",
                        {"a": "1", "q": "11/10", "s": "1"}, {"von_neumann_cfl": ["0", "1/2"]})
    r = linear.von_neumann(spec)
    assert r["status"] == checks.REFUTED and Fraction(r["witness"]["counterexample"]["nu"]) != 0, r["detail"]


@pytest.mark.parametrize("f", [linear.tvd_linear, linear.max_principle_linear])
def test_the_linear_tvd_and_maximum_principle_are_refuted_away_from_nu_0(f):
    """The Sturm bisection on a symmetric range can end at nu = 0: the witness is moved off it."""
    spec = _linear_spec("a*(uL + uR)/2 - q*(uR - uL)/(2*lam) - s*a^2*lam*(uR - uL)/2",
                        {"a": "1", "q": "-1/10", "s": "1"}, {"tvd_cfl": ["-1/2", "1/2"]})
    r = f(spec)
    assert r["status"] == checks.REFUTED and Fraction(r["witness"]["negative"]["nu"]) != 0, r["detail"]


# ---------------------------------------------------------------- 4. the empty-set family

@pytest.mark.parametrize("claims, named, row", [
    ({"positive_cfl": ["1", "0"]}, "positive_under_cfl", "positivity"),
    ({"tvd_cfl": ["1/2", "0"]}, "local_max_principle_under_cfl", "tvd_harten"),
    ({"monotone_cfl": "-1/2"}, "monotone_under_cfl", "monotonicity"),
    ({"entropy_stability": {"cfl": "-1"}}, "entropy_stable_tadmor", "entropy_stability"),
])
def test_an_empty_range_or_a_negative_bound_is_ill_posed_on_a_flux_with_lam(claims, named, row):
    spec = {"pde": {"flux": "a*u"}, "params": {"a": "2", "q": "1/2"},
            "scheme": {"numerical_flux": "a*(uL + uR)/2 - q*(uR - uL)/(2*lam)"}, "claims": claims,
            "named_claims": [named]}
    if named == "entropy_stable_tadmor":
        spec["claims"]["entropy_stability"].update(eta="u^2/2", q="a*u^2/2")
    rep = check(json.loads(json.dumps(spec)))
    r = next(x for x in rep["checks"] if x["check"] == row)
    assert r["status"] == checks.MALFORMED and r["detail"].startswith("ill-posed: "), r
    assert next(v for v in rep["claims"] if v["claim"] == named)["verdict"] == "MALFORMED"


# ---------------------------------------------------------------- 5. the checker's bounds

BOUNDS = [("1e301", "MAX_DECIMAL_EXPONENT"), ("x^33", "MAX_POWER_EXPONENT"), ("(1+x)^30*(1+y)^30*(1+z)^30",
                                                                          "MAX_EXPANSION_TERMS"),
          ("max(" * 9 + "x" + ",1)" * 9, "MAX_PIECEWISE_DEPTH")]


@pytest.mark.parametrize("text, constant", BOUNDS)
def test_each_refusal_names_its_bound_and_says_it_is_a_policy_limit(text, constant):
    with pytest.raises(limits.OutsideBounds) as got:
        P.from_expr(expr.parse(text))
    msg = str(got.value)
    assert msg.startswith("outside the checker's bounds: ") and f"physverify/limits.py {constant} = " in msg
    assert "a policy limit of the checker, not a mathematical claim about the input" in msg
    assert str(getattr(limits, constant)) in msg


def test_the_bounds_are_the_ones_the_team_fixed_and_the_repository_is_far_below_them():
    assert (limits.MAX_DECIMAL_EXPONENT, limits.MAX_POWER_EXPONENT, limits.MAX_EXPANSION_TERMS,
            limits.MAX_COEFFICIENT_BITS, limits.MAX_PIECEWISE_DEPTH) == (300, 32, 20_000, 20_000, 7)
    assert expr.parse("1e300").q == Fraction(10) ** 300 and expr.parse("x^32").q == 32
    expr.parse("max(" * 7 + "x" + ",1)" * 7)     # 7: benchmark/differential/fix1/nesting_after.json (8 until then)


def test_a_coefficient_past_the_bit_bound_is_refused_while_multiplying():
    big = P.const(Fraction(2) ** 15000)
    with pytest.raises(limits.OutsideBounds, match="MAX_COEFFICIENT_BITS"):
        P.mul(big, big)


def test_a_number_too_long_to_print_is_a_refusal():
    with pytest.raises(limits.OutsideBounds, match="PRINT_LIMIT_MESSAGE"):
        limits.printable(10 ** 5000)
    with pytest.raises(limits.OutsideBounds):
        limits.refuse_unprintable(ValueError("Exceeds the limit (4300 digits) for integer string conversion"))
