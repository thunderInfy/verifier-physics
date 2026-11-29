"""A denominator D that vanishes at SOME states only (uR - uL, uR, lam*uR, a negative power of one of them). The
scheme as written is then defined on part of the state space, and a verdict is a statement about that part:

  P1  an exact VERIFIED or REFUTED reached after cancelling or clearing such a denominator carries the line
      "every denominator the spec writes is non-zero: ..." naming the denominators (or the checker answers
      UNKNOWN); a refuting witness lies where they are all non-zero;
  P2  a floating-point study never answers REFUTED_EMPIRICALLY, SUSPICIOUS or NOT_REFUTED from a NaN, an infinity
      or an exception: a study that reaches a state where a written denominator is 0 answers UNKNOWN and says so;
  P3  `schemes.check` raises on no spec whose expressions parse.

tests/test_division_by_zero.py is the neighbouring file (D identically zero: every answer UNKNOWN). The probes
here put `base + 1/D` or `base*(D/D)` into a field of a spec whose claims are otherwise decided; the second is
equal to the base wherever it is defined, so careless algebra (cancel D) and careless arithmetic (0/0 = NaN, read
as a failure) both show.

The open cases. The tests below marked xfail(strict) state what the code answered when this file was first
committed, before any fix; each fix removes its marker.

Only verdicts decided in Python are covered. A claim decided by a Lean certificate states its own hypotheses in
the Lean statement and is not asked here."""

from __future__ import annotations

import pytest

from test_division_by_zero import FLUX, STUDIES, _get, _json, _set

BURGERS, SHALLOW = "schemes/burgers-rusanov.json", "schemes/systems/shallow-water-rusanov.json"
SMOOTH = "schemes/limiters/broken-advection-minmod-second-order.json"
UPDATE_MAP = "benchmark/variational/oscillator-symplectic-euler-map.json"
LINE = "every denominator the spec writes is non-zero: "


def probed(rel: str, path, change, studies: bool = False) -> dict:
    """The spec with change(base) in the field at `path`, without the smooth-problem convergence study (minutes)
    and, unless `studies`, without the blocks that only ask for a grid study."""
    spec = _json(rel)
    spec = {k: v for k, v in _set(spec, path, change(_get(spec, path))).items() if k != "test"}
    if not studies:
        spec["claims"] = {k: v for k, v in spec.get("claims", {}).items() if k not in STUDIES}
    return spec


def plus(term: str):
    return lambda base: f"({base}) + {term}"


def times(factor: str):
    return lambda base: f"({base})*({factor})"


def _row(rep: dict, check: str) -> dict:
    return next(r for r in rep["checks"] if r["check"] == check)


@pytest.mark.xfail(strict=True, reason="depth_positivity answers REFUTED_EMPIRICALLY ('h <= 0 or not finite at N = [100, "
                   "200, 400, 800] (step 1, min h nan)') and the claim positive_depth_under_cfl with it: at step 1 the "
                   "constant regions of the dam break have hR - hL = 0, the flux is 0/0 = NaN there, and "
                   "systems.riemann_studies counts 'not finite' as a failure of positivity")
def test_a_removable_singularity_is_not_refuted_by_a_nan():
    """Shallow water, Rusanov, depth flux B*(D/D) with D = hR - hL: equal to B wherever it is defined, so nothing
    it does on a grid can refute what B satisfies."""
    from physverify import schemes
    rep = schemes.check(probed(SHALLOW, FLUX + (0,), times("(hR - hL)/(hR - hL)"), studies=True))
    row = _row(rep, "depth_positivity")
    assert row["status"] == "UNKNOWN" and "undefined at a state the study reaches" in row["detail"]
    assert {v["claim"]: v["verdict"] for v in rep["claims"]}["positive_depth_under_cfl"] == "UNKNOWN"


@pytest.mark.xfail(strict=True, reason="B*(uR/uR) gets exactly B's rows: consistency, conservation, entropy_stability "
                   "and monotonicity VERIFIED, none with a word about uR. poly.inverse accepts a single variable as "
                   "a Laurent monomial ('assumed non-zero', in its docstring only) and the quotient cancels")
def test_a_cancelled_denominator_is_named_scalar_scheme():
    from physverify import schemes
    rep = schemes.check(probed(BURGERS, FLUX, times("uR/uR")))
    exact = [r for r in rep["checks"] if r["status"] in ("VERIFIED", "REFUTED")]
    assert {r["check"] for r in exact} >= {"consistency", "conservation"}
    assert all(LINE + "uR" in r["assumptions"] for r in exact), [r["check"] for r in exact if LINE + "uR" not in r["assumptions"]]


@pytest.mark.xfail(strict=True, reason="an update map whose step is written p_new*(q/q) keeps update_conserves_order_p "
                   "VERIFIED with the same detail as without the factor: variational._p_inv_monomial inverts the "
                   "monomial q and to_poly cancels it; the Result has no assumption about q")
def test_a_cancelled_denominator_is_named_update_map():
    from physverify import variational as V
    spec = _json(UPDATE_MAP)
    U = V.load(_set(spec, ("update", 0, "p"), f"({spec['update'][0]['p']})*(q/q)"))
    r = V.judge_order(U, U.claims[2])
    assert r.verdict == "UNKNOWN" or LINE + "q" in r.detail, (r.verdict, r.detail)


@pytest.mark.xfail(strict=True, raises=Exception, reason="schemes.check raises poly.Undecided('division by a sum is "
                   "outside the polynomial fragment') from limiters.truncation_smooth_data: the stencil of the "
                   "smooth data is put into the cell polynomial, 1/uR becomes 1/(a polynomial in dx), and the "
                   "P.subst call is outside the try block")
def test_no_crash_truncation_smooth_data():
    from physverify import schemes
    rep = schemes.check(probed(SMOOTH, FLUX, plus("1/uR")))
    assert _row(rep, "truncation_smooth_data")["status"] == "UNKNOWN"


@pytest.mark.xfail(strict=True, raises=Exception, reason="schemes.check raises poly.Undecided('division by a sum is "
                   "outside the polynomial fragment') from checks.entropy_stability: divide_difference(Q, 'uL', "
                   "'uR', 2) substitutes uR = uL + h into 1/uR after the try block has ended")
def test_no_crash_entropy_stability():
    from physverify import schemes
    rep = schemes.check(probed(BURGERS, FLUX, plus("1/uR")))
    assert _row(rep, "entropy_stability")["status"] == "UNKNOWN"


@pytest.mark.xfail(strict=True, raises=Exception, reason="schemes.check raises ZeroDivisionError('Fraction(1, 0)') from "
                   "shock.rh_speed: the PDE flux B + 1/u is evaluated exactly at the Riemann state uR = 0 of the "
                   "shock study, and only poly.Undecided is caught around it")
def test_no_crash_rh_speed():
    from physverify import schemes
    spec = probed(BURGERS, ("pde", "flux"), plus("1/u"), studies=True)
    spec["claims"] = {k: v for k, v in spec["claims"].items() if k != "entropy_rarefaction"}
    rep = schemes.check(spec, (100, 200))
    assert _row(rep, "shock_speed")["status"] == "UNKNOWN"
