"""Scalar Burgers Riemann problems: exact cell averages of the entropy solution (physverify/schemes/scalar_riemann.py)."""

import json
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest

from physverify import schemes
from physverify.schemes import checks, convergence, scalar_riemann as sr
from physverify.schemes.scalar_riemann import burgers_riemann_averages as averages

TWIN = "research/milestone/scalar-riemann-l1/specs/"
SMALL = (40, 80, 160)

CASES = [(Q(2), Q(1)), (Q(1), Q(2)), (Q(-1), Q(2)), (Q(1), Q(-1)), (Q(-2), Q(-1)), (Q(3, 2), Q(3, 2))]


def _edges(a, b, n):
    return [a + (b - a) * Q(j, n) for j in range(n + 1)]


@pytest.mark.parametrize("uL,uR", CASES)
def test_averages_integrate_to_the_exact_total(uL, uR):
    """sum_j ubar_j dx_j = integral of u0 - t*(f(u(b)) - f(u(a))): the conservation identity with the boundary
    fluxes, while the waves are inside [a, b]. Exact, on uneven cells too."""
    x0, t, a, b = Q(1, 3), Q(1, 7), Q(-1), Q(2)
    for edges in (_edges(a, b, 37), sorted(set(_edges(a, b, 11) + _edges(a, b, 13)))):
        avg = averages(edges, t, uL, uR, x0)
        assert all(isinstance(v, Q) for v in avg)
        total = sum(v * (r - l) for v, l, r in zip(avg, edges, edges[1:]))
        assert total == uL * (x0 - a) + uR * (b - x0) - t * (uR ** 2 / 2 - uL ** 2 / 2)


def test_the_shock_cell_gets_the_split():
    """(2, 1) from x0 = 0: shock at 3/2 at t = 1; the cell [5/4, 9/4] is 1/4 at uL = 2 and 3/4 at uR = 1."""
    edges = [Q(1, 4), Q(5, 4), Q(9, 4), Q(13, 4)]
    assert averages(edges, Q(1), Q(2), Q(1)) == [Q(2), Q(5, 4), Q(1)]
    # the shock on a cell interface: no cell is split
    assert averages([Q(1, 2), Q(3, 2), Q(5, 2)], Q(1), Q(2), Q(1)) == [Q(2), Q(1)]


def test_fan_edge_cells_by_hand():
    """(1, 2) from x0 = 0 at t = 1, fan on [1, 2]. Cell [3/4, 5/4]: 1/4 of u = 1, then the integral of y from 1 to
    5/4 = (25/16 - 1)/2 = 9/32; total 17/32 over 1/2: 17/16. Cell [7/4, 9/4]: (4 - 49/16)/2 = 15/32 and 1/4 of
    u = 2; total 31/32 over 1/2: 31/16. (-1, 2), fan on [-1, 2]: cell [-3/2, -1/2] is -1/2 plus the integral of y
    from -1 to -1/2 = (1/4 - 1)/2 = -3/8; average -7/8."""
    assert averages([Q(3, 4), Q(5, 4)], Q(1), Q(1), Q(2)) == [Q(17, 16)]
    assert averages([Q(7, 4), Q(9, 4)], Q(1), Q(1), Q(2)) == [Q(31, 16)]
    assert averages([Q(-3, 2), Q(-1, 2)], Q(1), Q(-1), Q(2)) == [Q(-7, 8)]


def test_inside_the_fan_the_average_is_the_midpoint_value():
    """u = (x - x0)/t is linear in the fan, so a cell inside it averages to its midpoint's value."""
    x0, t = Q(1, 2), Q(1, 7)
    edges = _edges(x0 - t, x0 + 2 * t, 9)
    assert averages(edges, t, Q(-1), Q(2), x0) == [((l + r) / 2 - x0) / t for l, r in zip(edges, edges[1:])]


def test_time_zero_is_the_step_and_cells_outside_the_waves_are_the_far_field():
    assert averages([Q(-1), Q(-1, 2), Q(1, 2), Q(1)], 0, Q(-1), Q(2)) == [Q(-1), Q(1, 2), Q(2)]
    with pytest.raises(ValueError):
        averages([Q(0), Q(1)], -1, Q(1), Q(2))
    avg = averages(_edges(Q(0), Q(1), 20), Q(1, 7), Q(2), Q(1), Q(1, 2))
    assert avg[:10] == [Q(2)] * 10 and avg[-5:] == [Q(1)] * 5


@pytest.mark.parametrize("uL,uR", CASES[:4])
def test_floats_match_fine_midpoint_quadrature_of_the_point_values(uL, uR):
    """Float inputs give floats; against a fine midpoint rule on the point solution they agree to the rule's error."""
    uL, uR, x0, t, n, sub = float(uL), float(uR), 0.5, 1 / 7, 50, 4000
    edges = np.arange(n + 1) / n
    avg = np.array(averages(edges, t, uL, uR, x0))
    x = (np.arange(n)[:, None] + (np.arange(sub)[None, :] + 0.5) / sub) / n
    xi = (x - x0) / t
    if uL > uR:
        u = np.where(xi < (uL + uR) / 2, uL, uR)
    else:
        u = np.clip(xi, uL, uR)
    assert np.max(np.abs(avg - u.mean(axis=1))) < 2 * abs(uL - uR) / sub


# ---------------------------------------------------------------- the riemann_l1 study

ROOT = Path(__file__).resolve().parent.parent


def _twin(name):
    return schemes.load(ROOT / TWIN / f"{name}.json")


def _row(rep, check="riemann_l1"):
    (r,) = [r for r in rep["checks"] if r["check"] == check]
    return r


def _verdict(rep, claim="converges_to_riemann_solution"):
    (v,) = [v for v in rep["claims"] if v["claim"] == claim]
    return v["verdict"]


def test_the_twin_godunov_not_refuted_roe_without_fix_refuted_empirically():
    """The same study on the same transonic data separates the two fluxes: Godunov's L1 error falls on every case
    and dt/dx; the Roe flux without an entropy fix keeps an expansion shock, and its error settles near T = 1/7."""
    god = schemes.check(_twin("burgers-godunov-riemann"), riemann_grids=SMALL)
    roe = schemes.check(_twin("broken-burgers-roe-no-entropy-fix-riemann"), riemann_grids=SMALL)
    g, r = _row(god), _row(roe)
    assert g["status"] == "NOT_REFUTED" and g["detail"].count("observed order") == 6
    assert r["status"] == "REFUTED_EMPIRICALLY" and r["detail"].count("settled at a non-zero value") == 2
    assert g["guarantee"] == r["guarantee"] == convergence.EMPIRICAL
    assert any("does not prove convergence" in a for a in g["assumptions"])
    assert _verdict(god) == "NOT_REFUTED" and _verdict(roe) == "REFUTED_EMPIRICALLY"
    assert _verdict(god, "conservative") == _verdict(roe, "conservative") == "VERIFIED"
    # the level the preregistration expects for the expansion shock: L1 -> T = 1/7 as dx -> 0
    last = [float(line.split()[3]) for line in r["witness"]["table"] if line.split()[0] == "160"]
    assert len(last) == 2 and all(0.05 < e < 0.2 for e in last)


def test_the_row_is_routed_for_scalar_specs_and_named_after_a_late_exception(monkeypatch):
    spec = _twin("burgers-godunov-riemann")
    assert schemes.rows_of(sr.study, spec) == ["riemann_l1"]

    def boom(*a, **k):
        raise ZeroDivisionError
    monkeypatch.setattr(sr, "run", boom)
    rep = schemes.check(spec, riemann_grids=SMALL)
    assert _row(rep)["status"] == "UNKNOWN" and "study" not in {r["check"] for r in rep["checks"]}
    assert _verdict(rep) == "UNKNOWN"


def _with(spec, **case):
    out = json.loads(json.dumps(spec))
    out["claims"]["riemann"]["cases"] = [{"name": "case", **case}]
    return out


def test_the_boundary_certificate_refuses_before_running(monkeypatch):
    """T = 1/5 at dt/dx = 37/100: the waves (speeds -1 to 2) stay inside [0, 1] (0.3 to 0.9), but ceil(T*N/lam)
    steps of a three-point update can carry the jump further than the N/2 cells on each side, so the run need not
    equal the whole-line run. Refused with the reason, and nothing is run."""
    def boom(*a, **k):
        raise AssertionError("a run started")
    monkeypatch.setattr(sr, "run", boom)
    rep = schemes.check(_with(_twin("burgers-godunov-riemann"), uL="-1", uR="2", T="1/5"), riemann_grids=SMALL)
    r = _row(rep)
    assert r["status"] == "UNKNOWN" and "boundary certificate fails, nothing run" in r["detail"]
    assert "a boundary would be reached" in r["detail"] and _verdict(rep) == "UNKNOWN"


def test_certificate_is_exact_at_its_edge():
    """N = 20, x0 = 1/2: 10 cells a side. 9 steps of a radius-1 update reach 9 cells: certified; 10 do not; a
    radius-2 update reaches twice as far; x0 off the grid's interfaces is refused."""
    lam = Q(2, 5)
    ok = sr.certificate(20, Q(1, 2), Q(9, 50), lam, 1)
    assert ok["ok"] and ok["steps"] == 9 and ok["lam_used"] == lam
    assert not sr.certificate(20, Q(1, 2), Q(1, 5), lam, 1)["ok"]
    assert not sr.certificate(20, Q(1, 2), Q(9, 50), lam, 2)["ok"]
    assert sr.certificate(20, Q(1, 2), Q(2, 25), lam, 2)["ok"]             # 4 steps, 8 cells
    assert not sr.certificate(20, Q(1, 2), Q(1, 10), lam, 2)["ok"]         # 5 steps, 10 cells
    assert "not an interior cell interface" in sr.certificate(25, Q(1, 2), Q(1, 50), lam, 1)["why"]


@pytest.mark.parametrize("name", ["burgers-godunov-riemann", "broken-burgers-roe-no-entropy-fix-riemann"])
def test_a_certified_run_equals_the_whole_line_run_bit_for_bit(name):
    """At the certificate's edge (9 steps, 10 cells a side), the run on [0, 1] equals the same update on a grid
    with 30 more cells on each side, cell for cell, exactly, and its boundary cells are the far-field values."""
    H = checks.update(_twin(name))
    uL, uR, x0, T, lam = Q(-1), Q(2), Q(1, 2), Q(9, 50), Q(2, 5)
    cert = sr.certificate(20, x0, T, lam, sr.radius(H))
    assert cert["ok"]
    got = sr.run(H, uL, uR, x0, T, cert)
    assert got["ends_exact"] and got["finite"]
    f, wide = convergence.evaluator(H), np.where(np.arange(80) < 40, -1.0, 2.0)
    for _ in range(cert["steps"]):
        wide = f(convergence.transmissive(wide).with_lam(float(cert["lam_used"])))
    assert np.array_equal(got["u"], wide[30:50])


def test_refusals_flux_cfl_and_stencil():
    god = _twin("burgers-godunov-riemann")
    advection = {**god, "pde": {"flux": "u"}}
    assert "Burgers' flux u^2/2 only" in sr.study(advection, SMALL)["detail"]
    divides = {**god, "pde": {"flux": "(u^2/2)*(u/u)"}}
    assert "divides by" in sr.study(divides, SMALL)["detail"]
    wide = _with(god, uL="-3", uR="2", T="1/7")               # 2/5 * 3 > 1, the claimed CFL number
    r = sr.study(wide, SMALL)
    assert r["status"] == "UNKNOWN" and "the claimed CFL number" in r["detail"]
    nocfl = json.loads(json.dumps(god))
    del nocfl["claims"]["riemann"]["cfl"]
    assert "no CFL number claimed" in sr.study(nocfl, SMALL)["detail"]
    five = {**god, "scheme": {"update": "u0 - lam*(u0^2/2 - um1^2/2) + 0*um2"}}
    assert sr.radius(checks.update(five)) == 2 and sr.radius(checks.update(god)) == 1
