"""Seed fluxes, written from the published formulas (Tadmor's condition; the Burgers EC flux; Chandrashekar's and
Ranocha's EC Euler fluxes; the Fjordholm-Mishra-Tadmor energy-conservative shallow-water flux, flat bottom), as
trees in the primitive variables. Our own transcription from the printed formulas; no flux source code was read.

Leaves: rho_S, v<i>_S, p_S (Euler), h_S, v<i>_S (shallow water), ue_S (Burgers), S in {ll, rr}; ('param', ...) and
('nrm', i). The printer binds the primitive names from the conserved inputs u_ll, u_rr.
"""
from __future__ import annotations

from fractions import Fraction

from r2_tree import (C, GAMMA, GRAV, HALF, V, add, div, gm1, mean, mul, neg, pw, sub)  # noqa: F401


def _sum(xs):
    r = xs[0]
    for x in xs[1:]:
        r = add(r, x)
    return r


def burgers(direction):
    uL, uR = V("ue_ll"), V("ue_rr")
    F = div(add(add(pw(uL, 2), mul(uL, uR)), pw(uR, 2)), C(6))
    if direction == "orientation":
        return {"system": "burgers", "direction": direction, "bindings": [],
                "branches": {1: {"bindings": [], "out": [F]}}}
    return {"system": "burgers", "direction": direction, "bindings": [],
            "branches": {"n": {"bindings": [], "out": [mul(F, ("nrm", 1))]}}}


def _avg(name):
    return mean("arith", V(f"{name}_ll"), V(f"{name}_rr"))


def chandrashekar(d, direction):
    b = []
    b.append(("beta_ll", div(mul(HALF, V("rho_ll")), V("p_ll"))))
    b.append(("beta_rr", div(mul(HALF, V("rho_rr")), V("p_rr"))))
    b.append(("rho_avg", _avg("rho")))
    b.append(("rho_mean", mean("log", V("rho_ll"), V("rho_rr"))))
    b.append(("beta_mean", mean("log", V("beta_ll"), V("beta_rr"))))
    b.append(("beta_avg", _avg("beta")))
    for i in range(1, d + 1):
        b.append((f"v{i}_avg", _avg(f"v{i}")))
    b.append(("p_mean", div(mul(HALF, V("rho_avg")), V("beta_avg"))))
    sq = [_sum([pw(V(f"v{i}_{s}"), 2) for i in range(1, d + 1)]) for s in ("ll", "rr")]
    b.append(("velocity_square_avg", mean("arith", sq[0], sq[1])))
    b.append(("energy_coef", sub(div(HALF, mul(gm1(), V("beta_mean"))), mul(HALF, V("velocity_square_avg")))))
    avgs = [V(f"v{i}_avg") for i in range(1, d + 1)]

    def outs(vn, nvec):
        bb = [("f1", mul(V("rho_mean"), vn))]
        for i in range(1, d + 1):
            t = mul(V("f1"), avgs[i - 1])
            if nvec[i - 1] is not None:
                t = add(t, nvec[i - 1](V("p_mean")))
            bb.append((f"f{i + 1}", t))
        e = mul(V("f1"), V("energy_coef"))
        for i in range(1, d + 1):
            e = add(e, mul(V(f"f{i + 1}"), avgs[i - 1]))
        bb.append((f"f{d + 2}", e))
        return {"bindings": bb, "out": [V(f"f{k}") for k in range(1, d + 3)]}

    if direction == "orientation":
        br = {}
        for o in range(1, d + 1):
            nvec = [(lambda x: x) if i == o else None for i in range(1, d + 1)]
            br[o] = outs(avgs[o - 1], nvec)
    else:
        nvec = [(lambda x, i=i: mul(x, ("nrm", i))) for i in range(1, d + 1)]
        b.append(("v_dot_n_avg", _sum([mul(avgs[i - 1], ("nrm", i)) for i in range(1, d + 1)])))
        br = {"n": outs(V("v_dot_n_avg"), nvec)}
    return {"system": f"euler{d}d", "direction": direction, "bindings": b, "branches": br}


def ranocha(d, direction):
    b = []
    b.append(("rho_mean", mean("log", V("rho_ll"), V("rho_rr"))))
    b.append(("inv_rho_p_mean", mul(mul(V("p_ll"), V("p_rr")),
                                     mean("ilog", mul(V("rho_ll"), V("p_rr")), mul(V("rho_rr"), V("p_ll"))))))
    for i in range(1, d + 1):
        b.append((f"v{i}_avg", _avg(f"v{i}")))
    b.append(("p_avg", _avg("p")))
    b.append(("velocity_square_avg", mul(HALF, _sum([mul(V(f"v{i}_ll"), V(f"v{i}_rr")) for i in range(1, d + 1)]))))
    avgs = [V(f"v{i}_avg") for i in range(1, d + 1)]

    def outs(vn_ll, vn_rr, nvec):
        bb = [("f1", mul(V("rho_mean"), mean("arith", vn_ll, vn_rr)))]
        for i in range(1, d + 1):
            t = mul(V("f1"), avgs[i - 1])
            if nvec[i - 1] is not None:
                t = add(t, nvec[i - 1](V("p_avg")))
            bb.append((f"f{i + 1}", t))
        e = add(mul(V("f1"), add(V("velocity_square_avg"), div(V("inv_rho_p_mean"), gm1()))),
                mul(HALF, add(mul(V("p_ll"), vn_rr), mul(V("p_rr"), vn_ll))))
        bb.append((f"f{d + 2}", e))
        return {"bindings": bb, "out": [V(f"f{k}") for k in range(1, d + 3)]}

    if direction == "orientation":
        br = {}
        for o in range(1, d + 1):
            nvec = [(lambda x: x) if i == o else None for i in range(1, d + 1)]
            br[o] = outs(V(f"v{o}_ll"), V(f"v{o}_rr"), nvec)
    else:
        nvec = [(lambda x, i=i: mul(x, ("nrm", i))) for i in range(1, d + 1)]
        for s in ("ll", "rr"):
            b.append((f"v_dot_n_{s}", _sum([mul(V(f"v{i}_{s}"), ("nrm", i)) for i in range(1, d + 1)])))
        br = {"n": outs(V("v_dot_n_ll"), V("v_dot_n_rr"), nvec)}
    return {"system": f"euler{d}d", "direction": direction, "bindings": b, "branches": br}


def shallow_water(d, direction):
    b = [("h_avg", _avg("h"))]
    for i in range(1, d + 1):
        b.append((f"v{i}_avg", _avg(f"v{i}")))
    b.append(("h2_avg", mean("arith", pw(V("h_ll"), 2), pw(V("h_rr"), 2))))
    b.append(("p_avg", mul(mul(HALF, GRAV), V("h2_avg"))))
    avgs = [V(f"v{i}_avg") for i in range(1, d + 1)]

    def outs(vn, nvec):
        bb = [("f1", mul(V("h_avg"), vn))]
        for i in range(1, d + 1):
            t = mul(V("f1"), avgs[i - 1])
            if nvec[i - 1] is not None:
                t = add(t, nvec[i - 1](V("p_avg")))
            bb.append((f"f{i + 1}", t))
        return {"bindings": bb, "out": [V(f"f{k}") for k in range(1, d + 2)]}

    if direction == "orientation":
        br = {}
        for o in range(1, d + 1):
            nvec = [(lambda x: x) if i == o else None for i in range(1, d + 1)]
            br[o] = outs(avgs[o - 1], nvec)
    else:
        nvec = [(lambda x, i=i: mul(x, ("nrm", i))) for i in range(1, d + 1)]
        b.append(("v_dot_n_avg", _sum([mul(avgs[i - 1], ("nrm", i)) for i in range(1, d + 1)])))
        br = {"n": outs(V("v_dot_n_avg"), nvec)}
    return {"system": f"swe{d}d", "direction": direction, "bindings": b, "branches": br}


def all_seeds():
    """name -> flux. Each must come out 'EC and consistent' from r2_truth.label (tested)."""
    return {
        "burgers_o": burgers("orientation"),
        "burgers_n": burgers("normal"),
        "chandrashekar1d_o": chandrashekar(1, "orientation"),
        "chandrashekar2d_o": chandrashekar(2, "orientation"),
        "chandrashekar2d_n": chandrashekar(2, "normal"),
        "ranocha1d_o": ranocha(1, "orientation"),
        "ranocha2d_o": ranocha(2, "orientation"),
        "ranocha2d_n": ranocha(2, "normal"),
        "swe1d_o": shallow_water(1, "orientation"),
        "swe2d_o": shallow_water(2, "orientation"),
        "swe2d_n": shallow_water(2, "normal"),
    }


_ = Fraction, neg   # re-exported names used by other modules' tests
