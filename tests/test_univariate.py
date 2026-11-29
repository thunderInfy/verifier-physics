"""Exact univariate nonnegativity on an interval (square-free decomposition + Sturm), its use in the
positivity check, and the linear TVD / local maximum principle equivalence. Every counterexample is
re-evaluated here from the polynomial or the scheme's own formula, independently of the checker."""
import random
from fractions import Fraction as Fr
from pathlib import Path

from physverify.schemes import check, checks, claims as C, limiters, linear, load, univariate as U

ROOT = Path(__file__).resolve().parent.parent
HALF = Fr(1, 2)


def decide(p, lo, hi):
    d = U.nonneg_on(p, lo, hi)
    if not d["nonneg"]:
        x, v = d["counterexample"]["x"], d["counterexample"]["p(x)"]
        assert U.ev(p, x) == v < 0 and Fr(lo) <= x <= Fr(hi)
    return d


def test_double_root_inside_is_nonnegative():
    d = decide(U.power([-HALF, 1], 2), 0, 1)
    assert d["nonneg"]
    cert = d["certificate"]
    assert cert["factors"] == [{"multiplicity": 2, "factor": "-1/2 + nu"}] and cert["odd_part"] == "1"
    assert cert["sturm_odd_part"]["roots in (lo, hi)"] == 0 and cert["p(sample)"] > 0
    # the Bernstein test on the whole interval cannot certify it
    assert min(checks.bernstein(U.power([-HALF, 1], 2), Fr(0), Fr(1))) < 0


def test_triple_root_inside_is_refuted_exactly():
    d = decide(U.power([-HALF, 1], 3), 0, 1)
    assert not d["nonneg"] and 0 < d["counterexample"]["x"] < HALF


def test_two_double_roots():
    p = U.mul([0, 0, 1], U.power([-2, 1], 2))           # x^2 (x - 2)^2
    assert decide(p, 0, 3)["nonneg"]
    assert not decide(U.add([], p, -1), 0, 3)["nonneg"]    # its negative


def test_positive_without_real_roots():
    assert decide([1, 0, 1], -5, 5)["nonneg"]            # x^2 + 1
    assert decide([3, -2, 1], -1, 4)["nonneg"]           # (x - 1)^2 + 2


def test_endpoint_roots_and_constants():
    assert decide([0, 1], 0, 1)["nonneg"]                # x on [0, 1]: root at lo
    assert decide([1, -1], 0, 1)["nonneg"]               # 1 - x: root at hi
    assert not decide([0, -1], 0, 1)["nonneg"]           # -x: zero at lo, negative inside
    assert decide([], 0, 1)["nonneg"] and decide([0, 0], -1, 1)["nonneg"]
    assert decide([Fr(2)], 0, 1)["nonneg"] and not decide([Fr(-1)], 0, 1)["nonneg"]
    assert decide([1, -1], 1, 1)["nonneg"] and not decide([-1, 1], 0, 0)["nonneg"]


def test_rational_root_of_the_odd_part():
    assert not decide(U.mul([-HALF, 1], [1, 0, 1]), 0, 1)["nonneg"]     # (x - 1/2)(x^2 + 1)
    assert not decide([-2, 0, 1], 0, 3)["nonneg"]                       # irrational root sqrt(2)


def test_squarefree_decomposition_multiplies_back():
    p = U.mul(U.mul(U.power([-1, 1], 3), U.power([2, 0, 1], 2)), [Fr(-3), Fr(1, 7)])
    c, fs = U.squarefree(p)
    assert sorted(i for i, _ in fs) == [1, 2, 3]
    q = [c]
    for i, f in fs:
        q = U.mul(q, U.power(f, i))
    assert q == U.trim(p)


def test_random_cross_check_against_sampling_and_bernstein():
    """On small random polynomials (products of random linear factors with random multiplicities):
    a VERIFIED never meets a negative value on a dense rational grid, and agrees with Bernstein
    wherever Bernstein certifies; a REFUTED comes with an exact negative value (checked in decide)."""
    rng = random.Random(48)
    seen = {True: 0, False: 0}
    for _ in range(300):
        p = [Fr(rng.choice((-3, -1, 1, 2)), rng.choice((1, 2, 3)))]
        for _ in range(rng.randint(0, 3)):
            root = Fr(rng.randint(-8, 8), rng.choice((2, 3, 4)))
            p = U.mul(p, U.power([-root, 1], rng.randint(1, 3)))
        if rng.random() < 0.3:
            p = U.mul(p, [Fr(rng.randint(1, 3)), 0, 1])                 # a factor with no real root
        lo = Fr(rng.randint(-6, 2), 2)
        hi = lo + Fr(rng.randint(1, 8), 2)
        d = decide(p, lo, hi)
        seen[d["nonneg"]] += 1
        grid = [lo + (hi - lo) * Fr(j, 240) for j in range(241)]
        if d["nonneg"]:
            assert all(U.ev(p, x) >= 0 for x in grid), U.show(p)
        if min(checks.bernstein(list(p), lo, hi)) >= 0:
            assert d["nonneg"], U.show(p)
        if any(U.ev(p, x) < 0 for x in grid):
            assert not d["nonneg"], U.show(p)
    assert seen[True] > 50 and seen[False] > 50


# ---------------------------------------------------------------- the checks that use it

def _report(path, tvd=None):
    spec = load(ROOT / path)
    if tvd is not None:
        spec["claims"] = {**spec.get("claims", {}), "tvd_cfl": tvd}
        spec["named_claims"] = list(dict.fromkeys(spec.get("named_claims", []) + ["tvd_under_cfl",
                                                                                 "local_max_principle_under_cfl"]))
    return spec, check(spec)


def _raw(rep, name):
    return next(r for r in rep["checks"] if r["check"] == name)


def _verdicts(rep):
    return {v["claim"]: v["verdict"] for v in rep["claims"]}


def test_harten_quadratic_viscosity_decides():
    spec, rep = _report("benchmark/outside/specs/harten-q-quadratic-advection.json")
    assert _verdicts(rep) == {"positive_under_cfl": C.VERIFIED, "tvd_under_cfl": C.VERIFIED}
    pos = _raw(rep, "positivity")
    assert list(pos["witness"]["exact_decision"]) == ["up1"]
    assert pos["witness"]["coefficients"]["up1"] and "lean" in pos["witness"]
    assert _raw(rep, "tvd_linear")["status"] == C.VERIFIED
    tvd = _raw(rep, "tvd_harten")                                  # the upwind split does not apply; the flux split does
    assert tvd["status"] == C.VERIFIED and tvd["witness"]["incremental_form"]["form"] == "flux"


def test_linear_tvd_lax_friedrichs_and_upwind():
    for path in ("schemes/advection-lax-friedrichs.json", "schemes/advection-upwind.json"):
        _, rep = _report(path, ["0", "1"])
        assert _raw(rep, "tvd_linear")["status"] == C.VERIFIED, path
        assert _raw(rep, "max_principle_linear")["status"] == C.VERIFIED, path
        v = _verdicts(rep)
        assert v["tvd_under_cfl"] == v["local_max_principle_under_cfl"] == C.VERIFIED, path


def test_linear_tvd_lax_wendroff_refuted_with_box_data():
    spec, rep = _report("schemes/advection-lax-wendroff.json", ["0", "1"])
    r = _raw(rep, "tvd_linear")
    assert r["status"] == C.REFUTED
    box = r["witness"]["counterexample"]
    nu, u = Fr(box["nu"]), [Fr(x) for x in box["periodic state u^n"]]
    assert 0 < nu < 1 and len(u) == 2 * box["stencil width w"]
    # replay with the scheme's own update, independently of the coefficient extraction
    v = limiters._step(checks.update(spec), u, Fr(box["lam"]), checks.numerical_flux(spec))
    tv0, tv1 = limiters.total_variation(u), limiters.total_variation(v)
    assert (str(tv0), str(tv1)) == (box["TV(u^n)"], box["TV(u^{n+1})"]) and tv1 > tv0
    # TV(u^{n+1}) = 2 sum_k |c_k(nu)| on the box data
    (_, c), _ = linear.coefficients(spec, "x", "x")
    assert tv1 == 2 * sum(abs(checks._horner(checks.nu_coefficients(p), nu)) for p in c.values())
    mp = _raw(rep, "max_principle_linear")
    assert mp["status"] == C.REFUTED and Fr(mp["witness"]["counterexample"]["u_i^{n+1}"]) < 0
    v = _verdicts(rep)
    assert v["tvd_under_cfl"] == v["local_max_principle_under_cfl"] == C.REFUTED


def test_linear_rows_stay_out_of_nonlinear_schemes():
    _, rep = _report("schemes/limiters/advection-minmod.json")
    assert _raw(rep, "tvd_linear")["status"] == checks.NOT_APPLICABLE


# ---- exact witnesses for holes found by the mutation run (benchmark/mutation/survivors_posthoc.json, post hoc)

def test_mutation_coefficient_with_a_free_symbol_is_not_a_polynomial_in_nu():
    """The update u0 - c*lam*(u0 - um1) with a = 1 has the coefficients 1 - c*nu (u0) and c*nu (um1), where c is
    a symbol the spec does not fix. Derived: at c = 2, nu = 1 the step is -u0 + 2*um1, which sends the
    non-negative state u0 = 1, um1 = 0 to -1; at c = 1 it is the upwind step, positive on [0, 1]. So "positive
    for nu in [0, 1]" is neither true nor false of the spec as written, and the only sound verdict is UNKNOWN;
    VERIFIED (what reading c as 1 gives) would be wrong. On the helper: c*nu, c and 1/nu are not polynomials in
    nu alone (None), and 1 - nu + 3 nu^2 has the coefficients [1, -1, 3]."""
    from physverify.expr import parse
    from physverify.schemes import poly
    coeffs = lambda text: checks.nu_coefficients(poly.from_expr(parse(text)))
    assert coeffs("c*nu") is None and coeffs("c") is None and coeffs("1 - c*nu") is None and coeffs("1/nu") is None
    assert coeffs("1 - nu + 3*nu^2") == [1, -1, 3]
    step = lambda c, nu, u0, um1: u0 - c * nu * (u0 - um1)
    assert step(2, 1, 1, 0) == -1 and all(step(1, Fr(j, 8), 1, 0) >= 0 and step(1, Fr(j, 8), 0, 1) >= 0 for j in range(9))
    spec = {"name": "free symbol in the update", "pde": {"flux": "a*u"}, "params": {"a": "1"},
            "scheme": {"update": "u0 - c*lam*(u0 - um1)"}, "claims": {"positive_cfl": ["0", "1"]}}
    r = checks.positivity(spec)
    assert r["status"] == checks.UNKNOWN and "not a polynomial in nu" in r["detail"]


# ---- exact witnesses for holes found in the second batch of the mutation run's survivors
# (benchmark/mutation/survivors_posthoc.json, post hoc)


def _f2_sweby(slope):
    return {"name": "t", "pde": {"flux": "a*u"}, "params": {"a": "1"},
            "scheme": {"numerical_flux": f"a*uL + a/2*(1 - a*lam)*({slope})"}, "claims": {"tvd_cfl": ["0", "1"]}}


def test_mutation_van_leer_written_with_a_negative_power_is_verified():
    """van Leer's slope with its quotient written as N * D^(-1) instead of N / D is the same function, phi(r) =
    2r/(1 + r) for r > 0: 0 <= phi <= 2 and phi/r <= 2, inside the Sweby region, so the scheme is TVD for nu in
    [0, 1] and the Harten form verifies it with L/q, L/p in [0, 1] (L is half the slope). Derived: the same
    values as for the N / D spelling, which tests/test_harten_form.py pins."""
    from physverify.schemes import checks, limiters
    slope = "((uR - uL)*abs(uL - uLL) + abs(uR - uL)*(uL - uLL))*(abs(uL - uLL) + abs(uR - uL))^(-1)"
    r = limiters.tvd_harten(_f2_sweby(slope))
    inc = r["witness"]["incremental_form"]
    assert r["status"] == checks.VERIFIED and inc["verified"] and inc["form"] == "upwind"
    assert all(inc["ranges"][fam] == ["0", "1"] for fam in ("phi+", "phi-", "xi+", "xi-"))


def test_mutation_limiters_zeroth_power_of_zero_is_one_in_the_exact_step():
    """Pins behaviour (found by the mutation run, post hoc): the exact evaluator gives x^0 = 1 also at x = 0,
    as the polynomial normal form does (P.power(p, 0) = 1), so a factor (...)^0 in a flux does not hide states
    from the refutation searches. Witness: the downwind flux F = a*uR*(uL - uL)^0 = a*uR. Derived by hand: on
    the periodic state [0, 0, 0, 0, 0, 1] at nu = 1/2 the step v_i = u_i - (u_i+1 - u_i)/2 gives
    [0, 0, 0, 0, -1/2, 3/2], total variation 4 against 2: TVD on [0, 1] is REFUTED."""
    from fractions import Fraction
    from physverify.expr import intern, parse
    from physverify.schemes import limiters
    assert limiters.evaluate(intern(parse("uL^0")), {"uL": Fraction(0)}) == 1
    spec = {"name": "downwind with a zeroth power", "pde": {"flux": "a*u"}, "params": {"a": "1"},
            "scheme": {"numerical_flux": "a*uR*(uL - uL)^0"}, "claims": {"tvd_cfl": ["0", "1"]}}
    u = [Fraction(x) for x in (0, 0, 0, 0, 0, 1)]
    v = limiters._step(None, u, Fraction(1, 2), intern(parse("uR*(uL - uL)^0")))
    assert v == [0, 0, 0, 0, Fraction(-1, 2), Fraction(3, 2)]
    assert (limiters.total_variation(u), limiters.total_variation(v)) == (2, 4)
    assert limiters.tv_increase(spec)["status"] == "REFUTED"


def test_mutation_limiters_tv_search_tries_the_step_with_a_shoulder():
    """Pins behaviour (found by the mutation run, post hoc): the TV-increase search tries the periodic state
    [0, 0, 0, 0, 1, 2]. Witness: upwind plus a bump B = 4 that is switched on only where the four flux
    arguments (uLL, uL, uR, uRR) are exactly (0, 1, 2, 0), written with Lagrange polynomials on the values
    -2..2 that the search's states take; on every other state of the search the scheme is upwind, which is
    TVD for 0 <= nu <= 1. Derived by hand at nu = 1/2 (the first nu tried): on u = [0, 0, 0, 0, 1, 2] the
    upwind step gives [1, 0, 0, 0, 1/2, 3/2]; the bump sits at the interface between cells 4 and 5 only, so
    cell 4 loses nu*B = 2 and cell 5 gains 2: v = [1, 0, 0, 0, -3/2, 7/2], with total variation
    1 + 0 + 0 + 3/2 + 5 + 5/2 = 10 against 4. So TVD on [0, 1] is REFUTED, on this state."""
    from fractions import Fraction
    from physverify.schemes import limiters
    delta = lambda x, c: "*".join(f"({x} - ({k}))/({c - k})" for k in range(-2, 3) if k != c)
    bump = "*".join(f"({delta(x, c)})" for x, c in (("uLL", 0), ("uL", 1), ("uR", 2), ("uRR", 0)))
    spec = {"name": "upwind with a bump on one stencil pattern", "pde": {"flux": "a*u"}, "params": {"a": "1"},
            "scheme": {"numerical_flux": f"a*uL + 4*{bump}"}, "claims": {"tvd_cfl": ["0", "1"]}}
    r = limiters.tv_increase(spec)
    assert r["status"] == "REFUTED"
    w = r["witness"]
    assert (w["periodic state u^n"], w["nu"]) == (["0", "0", "0", "0", "1", "2"], "1/2")
    assert w["u^{n+1}"] == ["1", "0", "0", "0", "-3/2", "7/2"] and (w["TV(u^n)"], w["TV(u^{n+1})"]) == ("4", "10")


def test_mutation_limiters_tv_search_random_states_are_the_seeded_ones():
    """Pins behaviour (found by the mutation run, post hoc): the seeded random states of the TV-increase search
    keep their lengths (5 to 8). Witness: upwind plus a bump B = 40 switched on only where the flux arguments
    (uLL, uL, uR, uRR) are exactly (-2, 2, -2, -2) (Lagrange polynomials on -2..2), a pattern of the search's
    state [-2, -1, -2, 2, 1, -2, 2, -2]. Elsewhere the scheme is upwind (TVD for 0 <= nu <= 1). The expected
    step is recomputed here in Fractions from the definition, not read from the checker: upwind, then nu*B
    moved across the one interface that shows the pattern. The state itself is pinned from the code's list."""
    from fractions import Fraction
    from physverify.schemes import limiters
    pattern, B, nu = (-2, 2, -2, -2), 40, Fraction(1, 2)
    delta = lambda x, c: "*".join(f"({x} - ({k}))/({c - k})" for k in range(-2, 3) if k != c)
    bump = "*".join(f"({delta(x, c)})" for x, c in zip(("uLL", "uL", "uR", "uRR"), pattern))
    spec = {"name": "upwind with a bump on one stencil pattern", "pde": {"flux": "a*u"}, "params": {"a": "1"},
            "scheme": {"numerical_flux": f"a*uL + {B}*{bump}"}, "claims": {"tvd_cfl": ["0", "1"]}}
    u = [Fraction(x) for x in (-2, -1, -2, 2, 1, -2, 2, -2)]
    n = len(u)
    flux = [u[i] + (B if (u[i - 1], u[i], u[(i + 1) % n], u[(i + 2) % n]) == pattern else 0) for i in range(n)]
    v = [u[i] - nu * (flux[i] - flux[i - 1]) for i in range(n)]
    tv = lambda w: sum(abs(w[(i + 1) % n] - w[i]) for i in range(n))
    assert sum(f != x for f, x in zip(flux, u)) == 1 and tv(v) > tv(u)
    r = limiters.tv_increase(spec)
    assert r["status"] == "REFUTED"
    w = r["witness"]
    assert (w["periodic state u^n"], w["nu"]) == ([str(x) for x in u], "1/2")
    assert w["u^{n+1}"] == [str(x) for x in v] and (w["TV(u^n)"], w["TV(u^{n+1})"]) == (str(tv(u)), str(tv(v)))


def test_mutation_limiters_tv_search_tries_nu_at_five_eighths_of_the_range():
    """Pins behaviour (found by the mutation run, post hoc): the TV-increase search samples nu at 5/8 of the
    claimed range. Witness: F = a*uL - g(lam)/144 * (uR - uL) with g = prod (8*lam - t) over t = 1, 2, 3, 4, 6,
    7, 8 (a = 1, so nu = lam). Derived by hand: g vanishes at the other seven samples k/8, where the scheme is
    upwind (TVD); at nu = 5/8, g = 4*3*2*1*(-1)*(-2)*(-3) = -144, so F = uR, the downwind flux: on
    u = [0, 0, 0, 0, 0, 1] the step v_i = u_i - 5/8 (u_i+1 - u_i) gives [0, 0, 0, 0, -5/8, 13/8], total
    variation 5/8 + 9/4 + 13/8 = 9/2 against 2. So TVD on [0, 1] is REFUTED, at nu = 5/8."""
    from physverify.schemes import limiters
    g = "*".join(f"(8*lam - {t})" for t in (1, 2, 3, 4, 6, 7, 8))
    spec = {"name": "upwind except at nu = 5/8", "pde": {"flux": "a*u"}, "params": {"a": "1"},
            "scheme": {"numerical_flux": f"a*uL - {g}/144*(uR - uL)"}, "claims": {"tvd_cfl": ["0", "1"]}}
    r = limiters.tv_increase(spec)
    assert r["status"] == "REFUTED"
    w = r["witness"]
    assert (w["periodic state u^n"], w["nu"]) == (["0", "0", "0", "0", "0", "1"], "5/8")
    assert w["u^{n+1}"] == ["0", "0", "0", "0", "-5/8", "13/8"] and (w["TV(u^n)"], w["TV(u^{n+1})"]) == ("2", "9/2")


def test_mutation_limiters_max_principle_search_never_uses_a_step_of_length_zero():
    """Pins behaviour (found by the mutation run, post hoc): the maximum-principle search only tries nu with
    dt/dx = nu/a > 0. Witness: the update u0 - a*lam*(u0 - um1) + (up1 - 2*u0 + um1), which is not the identity
    at lam = 0, with the range [-1, 0] claimed and a = 1. Derived by hand: the samples of the range are
    -1 + t/8 for t = 1..8, all <= 0, so no nu has dt > 0 and the search has nothing to try: UNKNOWN. (At
    nu = 0 the 'step' would be v_i = u_i+1 - u_i + u_i-1, which on [0, 0, 0, 0, 0, 1] gives v_5 = -1, outside
    [0, 1]; a refutation built on it would rest on a step of length zero.)"""
    from physverify.schemes import limiters
    spec = {"name": "an update that is not the identity at dt = 0", "pde": {"flux": "a*u"}, "params": {"a": "1"},
            "scheme": {"update": "u0 - a*lam*(u0 - um1) + (up1 - 2*u0 + um1)"}, "claims": {"tvd_cfl": ["-1", "0"]}}
    r = limiters.max_principle_violation(spec)
    assert (r["status"], r["detail"]) == ("UNKNOWN", "no violation found; a failed search proves nothing")


def test_mutation_limiters_tv_search_first_random_state_has_five_cells():
    """Pins behaviour (found by the mutation run, post hoc): the first seeded random state of the TV-increase
    search is [2, -1, -2, -2, 1] (five cells; the lengths are drawn from 5 to 8). Witness: upwind plus a bump
    B = 4 switched on only where the flux arguments (uLL, uL, uR, uRR) are exactly (-2, -2, 1, 2), written with
    Lagrange polynomials on the values -2..2 that the search's states take; that pattern is in this state and
    in no state tried before it, and elsewhere the scheme is upwind, which is TVD at nu = 1/2. Derived by
    hand at nu = 1/2 (the only nu of the claimed range [1/2, 1/2]): on u = [2, -1, -2, -2, 1] the upwind step
    v_i = (u_i + u_i-1)/2 gives [3/2, 1/2, -3/2, -2, -1/2]; the pattern sits at the interface between cells 3 and 4 only
    ((u_2, u_3, u_4, u_0) = (-2, -2, 1, 2)), so cell 3 loses nu*B = 2 and cell 4 gains 2:
    v = [3/2, 1/2, -3/2, -4, 3/2], with total variation 1 + 2 + 5/2 + 11/2 + 0 = 11 against
    3 + 1 + 0 + 3 + 1 = 8. So TVD at nu = 1/2 is REFUTED, on this state. (The state is pinned from the code's
    seeded list; the step and both total variations are derived.)"""
    from physverify.schemes import limiters
    delta = lambda x, c: "*".join(f"({x} - ({k}))/({c - k})" for k in range(-2, 3) if k != c)
    bump = "*".join(f"({delta(x, c)})" for x, c in (("uLL", -2), ("uL", -2), ("uR", 1), ("uRR", 2)))
    spec = {"name": "upwind with a bump on one stencil pattern", "pde": {"flux": "a*u"}, "params": {"a": "1"},
            "scheme": {"numerical_flux": f"a*uL + 4*{bump}"}, "claims": {"tvd_cfl": ["1/2", "1/2"]}}
    r = limiters.tv_increase(spec)
    assert r["status"] == "REFUTED"
    w = r["witness"]
    assert (w["periodic state u^n"], w["nu"]) == (["2", "-1", "-2", "-2", "1"], "1/2")
    assert w["u^{n+1}"] == ["3/2", "1/2", "-3/2", "-4", "3/2"] and (w["TV(u^n)"], w["TV(u^{n+1})"]) == ("8", "11")
