"""Bench rows for the `stated_identity` claim kind (physverify/schemes/identity.py). Each expected verdict
was fixed before the checker was run on the spec."""

from fractions import Fraction
from pathlib import Path

import pytest

from physverify.schemes import checks, claims as C, identity, load

S = Path(__file__).resolve().parent.parent / "schemes" / "identity"

EXPECTED = {
    # tecno:04's identity (3.3) with ^Q as transcribed (plus sign), and with the minus sign of Lemma 3.2
    "broken-entropy-balance-zero-flux-printed": C.REFUTED,
    "entropy-balance-zero-flux-corrected": C.VERIFIED,
    "broken-entropy-balance-burgers-printed": C.REFUTED,
    "entropy-balance-burgers-corrected": C.VERIFIED,
    "entropy-conservative-burgers": C.VERIFIED,
    "entropy-pair-burgers": C.VERIFIED,
    "broken-entropy-pair-burgers": C.REFUTED,
    "entropy-pair-burgers-exp": C.UNKNOWN,          # a true pair, but exp is outside the rational fragment
    "entropy-pair-burgers-log": C.UNKNOWN,          # a true pair (eta = u log u), but log is outside it too
    "viscosity-lax-friedrichs": C.VERIFIED,
    "broken-viscosity-lax-friedrichs": C.REFUTED,     # Q = lam*a^2 is Lax-Wendroff's
    "amplification-upwind": C.VERIFIED,
    "broken-amplification-upwind": C.REFUTED,
}
# flux_equality: the Burgers milestone claims (research/milestone-burgers/CLAIMS.md), stated in specs/burgers.json
# `identities` and generated as rows into specs/generated/burgers/ (not copied here: schemes/ is read by the paper
# scripts and the Lean store); a BROKEN twin for each
G = S.parent.parent / "specs" / "generated" / "burgers"
FLUX_EQUALITY = {
    "flux-equality-murman-godunov-shock": C.VERIFIED,                      # BA-01 part 1 B
    "flux-equality-stationary-shock-flux": C.VERIFIED,                     # BA-01 part 2
    "broken-flux-equality-stationary-shock-flux": C.REFUTED,
    "flux-equality-murman-godunov-left-state-nonnegative": C.VERIFIED,     # BA-02 part 1 A
    "flux-equality-murman-godunov-right-state-nonpositive": C.VERIFIED,
    "broken-flux-equality-murman-godunov-rarefaction": C.REFUTED,          # BA-02 part 1 B
    "broken-flux-equality-murman-godunov-transonic": C.REFUTED,            # BA-08 part 2: the printed claim
    "broken-flux-equality-murman-godunov-plane": C.REFUTED,
    "broken-flux-equality-hll-single-wave": C.REFUTED,                     # BA-03 A, the full HLL flux
    "flux-equality-hll-godunov-nonnegative-states": C.VERIFIED,
    "flux-equality-roe-average-rankine-hugoniot": C.VERIFIED,              # BA-04 part 1, BA-06 part 1
    "broken-flux-equality-roe-average-rankine-hugoniot": C.REFUTED,
    "flux-equality-roe-single-wave": C.VERIFIED,                           # BA-04 part 2, BA-03 B
    "broken-flux-equality-roe-single-wave": C.REFUTED,
    "flux-equality-one-wave-hll-single-wave": C.VERIFIED,                  # BA-06 part 2
    "broken-flux-equality-one-wave-hll-single-wave": C.REFUTED,
    "flux-equality-hll-middle-state": C.VERIFIED,                          # BA-07
    "broken-flux-equality-hll-middle-state": C.REFUTED,
    "flux-equality-hll-sonic-speeds-middle-state": C.VERIFIED,             # BA-11
    "broken-flux-equality-hll-sonic-speeds-middle-state": C.REFUTED,
    "flux-equality-hll-sonic-speeds-godunov-transonic": C.VERIFIED,        # BA-11 as a solver
    "broken-flux-equality-hll-sonic-speeds-godunov-plane": C.REFUTED,
    "flux-equality-entropy-fix-godunov-transonic": C.VERIFIED,             # BA-09 B, BA-10 part 3
    "broken-flux-equality-entropy-fix-godunov-transonic": C.REFUTED,
    "flux-equality-godunov-max-form": C.VERIFIED,                          # the written forms of Godunov
    "flux-equality-godunov-square-form": C.VERIFIED,
    "flux-equality-godunov-max-form-square-form": C.VERIFIED,
    "broken-flux-equality-godunov-min-form": C.REFUTED,
}


def _verdict(report):
    (v,) = report["claims"]
    return v


@pytest.mark.parametrize("path, want", [(S / f"{n}.json", v) for n, v in EXPECTED.items()]
                         + [(G / f"{n}.json", v) for n, v in FLUX_EQUALITY.items()], ids=lambda x: getattr(x, "stem", x))
def test_bench_row(path, want, checked):
    v = _verdict(checked(load(path)))
    assert v["verdict"] == want, v
    if v["verdict"] in (C.VERIFIED, C.REFUTED):
        assert v["guarantee"].startswith("exact")


def test_every_spec_is_a_row():
    assert sorted(p.stem for p in S.glob("*.json")) == sorted(EXPECTED)
    assert sorted(p.stem for p in G.glob("*flux-equality*.json")) == sorted(FLUX_EQUALITY)


def _check(name, checked):
    return next(r for r in checked(load(S / f"{name}.json"))["checks"] if r["check"] == "stated_identity")


def test_tecno04_witness_and_residual(checked):
    """The item's own witness: f = 0, eta = u^2/2, D = 1, (u_{i-1}, u_i, u_{i+1}) = (0, 0, 1). The scheme gives
    dx * d/dt eta(u_i) = 0, the printed right side -(^Q_{i+1/2} - ^Q_{i-1/2}) + D-term = -1/2."""
    r = _check("broken-entropy-balance-zero-flux-printed", checked)
    assert r["witness"]["counterexample"] == {"point": {"u0": "0", "um1": "0", "up1": "1"}, "LHS - RHS": "1/2"}


def test_residual_is_the_sign_flip(checked):
    """Plus instead of minus adds v_bar*D*[v] = (uR^2 - uL^2)/2 to ^Q, so the residual is its difference across
    the cell, (up1^2 - 2 u0^2 + um1^2)/2, whatever the flux."""
    from physverify.expr import parse
    from physverify.schemes import poly as P
    want = P.show(P.from_expr(parse("(up1^2 - 2*u0^2 + um1^2)/2")))
    for spec in ("broken-entropy-balance-zero-flux-printed", "broken-entropy-balance-burgers-printed"):
        assert _check(spec, checked)["witness"]["residual LHS - RHS"] == want


@pytest.mark.parametrize("name", ["entropy-pair-burgers-exp", "entropy-pair-burgers-log"])
def test_unknown_names_its_reason(name, checked):
    r = _check(name, checked)
    assert r["status"] == C.UNKNOWN and "app" in r["detail"]


def test_amplification_witness_is_on_the_unit_circle(checked):
    w = _check("broken-amplification-upwind", checked)["witness"]["counterexample"]
    re, im = (Fraction(x.strip("()i ")) for x in w["z"].split(" + "))
    assert re * re + im * im == 1


def test_rational_handles_division_by_a_sum():
    from physverify.expr import parse
    from physverify.schemes import poly as P
    n, d = identity.rational(parse("1/(uL + uR) - 1/(uR + uL)"))
    assert not n and d
    n, d = identity.rational(parse("(uL^2 - uR^2)/(uL - uR)"))
    assert P.add(n, P.mul(P.from_expr(parse("uL + uR")), d), -1) == {}


def test_missing_block_is_not_applicable():
    spec = load(S / "entropy-pair-burgers.json")
    del spec["claims"]["stated_identity"]
    assert identity.stated_identity(spec)["status"] == checks.NOT_APPLICABLE


def test_mutation_stated_total_change_has_the_right_sign():
    """Exact witness for a hole of the mutation run (benchmark/mutation/survivors_posthoc.json, post hoc). It
    tests checks.periodic_change and the number a REFUTED conservation result states; it sits here because
    this is the cheapest file that runs that line. The update u0 + lam*um1 adds lam*u_{i-1} to cell i, so on a
    periodic grid the total changes by lam * sum(u). Derived: state (1, 2, 3), lam = 1/2 gives +3, and (-1, 0)
    with lam = 2 gives -2. The update is not in flux form, so conservation is REFUTED, and the `sum_change` it
    states must be lam * sum(state) for the state and lam it reports, sign included."""
    from physverify.expr import parse
    from physverify.schemes import poly
    H = poly.from_expr(parse("u0 + lam*um1"))
    assert checks.periodic_change(H, [Fraction(1), Fraction(2), Fraction(3)], Fraction(1, 2)) == 3
    assert checks.periodic_change(H, [Fraction(-1), Fraction(0)], Fraction(2)) == -2
    r = checks.conservation({"name": "source term", "pde": {"flux": "u"}, "scheme": {"update": "u0 + lam*um1"}})
    w = r["witness"]
    assert r["status"] == checks.REFUTED
    total = Fraction(w["lam"]) * sum(Fraction(x) for x in w["state"])
    assert Fraction(w["sum_change"]) == total != 0 and f"total changes by {total} " in r["detail"]


# ---- exact witnesses for holes found in the second batch of the mutation run's survivors
# (benchmark/mutation/survivors_posthoc.json, post hoc)


def test_mutation_wide_update_that_does_not_telescope_is_refuted():
    """u_i^{n+1} = u_i + lam*u_{i-2} reads the five-point stencil and is not in flux form: summed over a periodic
    grid the change is lam * sum_i u_i (each u_i appears once as u_{i-2}), e.g. 1 for the state (1, 0, 0) at
    lam = 1. So conservation is REFUTED. Derived by hand, not read off the code; the reported witness is
    replayed against the same formula."""
    from fractions import Fraction
    from physverify.schemes import checks
    r = checks.conservation({"name": "t", "pde": {"flux": "u"}, "scheme": {"update": "u0 + lam*um2"}})
    assert r["status"] == checks.REFUTED
    w = r["witness"]
    assert Fraction(w["sum_change"]) == Fraction(w["lam"]) * sum(Fraction(s) for s in w["state"]) != 0


def test_mutation_consistency_search_never_divides_by_lam_zero():
    """F(uL, uR) = uL + prod_c (uL - c) / lam against f(u) = u: F(u, u) - f(u) = prod_c (u - c) / lam, which is
    not the zero function (at u = 0, lam = 1 it is the product of the eleven non-zero numbers -c), so the scheme
    is inconsistent and the verdict is REFUTED. Derived by hand. The roots c are chosen so that a search whose
    random points may have lam = 0 meets such a point before any point where the residual is non-zero, and
    divides by zero there; the reported point is replayed against the formula."""
    from fractions import Fraction
    from physverify.schemes import checks
    roots = [Fraction(x) for x in ("-9/2", "-5/2", "-2", "-1", "-1/4", "1", "5/4", "3/2", "8/3", "3", "8")]
    flux = "uL + " + "*".join(f"(uL - ({c}))" for c in roots) + "/lam"
    r = checks.consistency({"name": "t", "pde": {"flux": "u"}, "scheme": {"numerical_flux": flux}})
    assert r["status"] == checks.REFUTED
    u, lam = Fraction(r["witness"]["point"]["u"]), Fraction(r["witness"]["point"]["lam"])
    value = Fraction(1)
    for c in roots:
        value *= u - c
    assert lam != 0 and Fraction(r["witness"]["residual_value"]) == value / lam != 0


def test_mutation_a_float_study_never_gives_an_exact_verdict():
    """The claims table fixes the strength of each check itself and does not take it from the check's result:
    entropy_rarefaction is a finite-grid float study, so whatever status a result of that check carries, the
    claim it bears on can at most be REFUTED_EMPIRICALLY. Derived from the table's rule, not from the code's
    output. (The check itself never returns REFUTED; the result here is made by hand.)"""
    from physverify.schemes import claims as C
    forged = [{"check": "entropy_rarefaction", "status": "REFUTED", "guarantee": "exact"}]
    v = C.judge_one("selects_entropy_solution", forged)
    assert (v["verdict"], v["guarantee"]) == (C.REFUTED_EMPIRICALLY, C.EMPIRICAL)
    assert C.strength("entropy_rarefaction", "VERIFIED") == C.EMPIRICAL
