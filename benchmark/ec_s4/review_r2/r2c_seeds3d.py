"""Batch C seeds: 3D compressible Euler, entropy-conservative two-point fluxes written out for d = 3 from the
textbook formulas (our own transcription; no flux source code was read):

Chandrashekar-type (kinetic energy preserving and entropy conservative), with beta = rho / (2 p):
    rho_mean = L(rho_L, rho_R), beta_mean = L(beta_L, beta_R)        (L = logarithmic mean)
    p_hat    = {rho} / (2 {beta})                                     ({x} = arithmetic mean)
    f1 = rho_mean {w.n}
    f_{1+i} = f1 {w_i} + p_hat n_i                                    (i = 1, 2, 3)
    f5 = f1 (1 / (2 (gamma - 1) beta_mean) - {|w|^2} / 2) + sum_i f_{1+i} {w_i}
  where {|w|^2} = (|w_L|^2 + |w_R|^2) / 2.

Ranocha-type (entropy conservative, kinetic energy preserving, pressure equilibrium preserving):
    rho_mean = L(rho_L, rho_R), (rho/p)_mean^-1 = p_L p_R / L(rho_L p_R, rho_R p_L) written as
    p_L p_R * inv_ln_mean(rho_L p_R, rho_R p_L)
    f1 = rho_mean {w.n}                                               ({w.n} = (w_L.n + w_R.n) / 2)
    f_{1+i} = f1 {w_i} + {p} n_i
    f5 = f1 (w_L.w_R / 2 + (rho/p)_mean^-1 / (gamma - 1)) + (p_L w_R.n + p_R w_L.n) / 2

Each in an orientation form (orientation 1, 2, 3: n = e_k) and a normal-vector form. Written out per component
(no loop over d) so that they are an independent transcription of the d-generic seeds in r2_seeds.py; the test
checks that both agree as trees evaluated at random states, and that every seed is 'EC and consistent'.

Binding names follow r2_seeds.py (rho_mean, v1_avg, f1, ...) so that the mutation operators and surface variants
apply unchanged.
"""
from __future__ import annotations

from r2_tree import HALF, V, add, div, gm1, mean, mul, pw, sub


def _a(name):
    return mean("arith", V(f"{name}_ll"), V(f"{name}_rr"))


def _sq3(s):
    return add(add(pw(V(f"v1_{s}"), 2), pw(V(f"v2_{s}"), 2)), pw(V(f"v3_{s}"), 2))


def chandrashekar3d(direction):
    b = [("beta_ll", div(mul(HALF, V("rho_ll")), V("p_ll"))),
         ("beta_rr", div(mul(HALF, V("rho_rr")), V("p_rr"))),
         ("rho_avg", _a("rho")),
         ("rho_mean", mean("log", V("rho_ll"), V("rho_rr"))),
         ("beta_mean", mean("log", V("beta_ll"), V("beta_rr"))),
         ("beta_avg", _a("beta")),
         ("v1_avg", _a("v1")),
         ("v2_avg", _a("v2")),
         ("v3_avg", _a("v3")),
         ("p_mean", div(mul(HALF, V("rho_avg")), V("beta_avg"))),
         ("velocity_square_avg", mean("arith", _sq3("ll"), _sq3("rr"))),
         ("energy_coef", sub(div(HALF, mul(gm1(), V("beta_mean"))), mul(HALF, V("velocity_square_avg"))))]
    v1, v2, v3, f1, pm = V("v1_avg"), V("v2_avg"), V("v3_avg"), V("f1"), V("p_mean")

    def energy():
        return add(add(add(mul(f1, V("energy_coef")), mul(V("f2"), v1)), mul(V("f3"), v2)), mul(V("f4"), v3))

    def out5():
        return [V("f1"), V("f2"), V("f3"), V("f4"), V("f5")]

    if direction == "orientation":
        br = {
            1: {"bindings": [("f1", mul(V("rho_mean"), v1)), ("f2", add(mul(f1, v1), pm)), ("f3", mul(f1, v2)),
                             ("f4", mul(f1, v3)), ("f5", energy())], "out": out5()},
            2: {"bindings": [("f1", mul(V("rho_mean"), v2)), ("f2", mul(f1, v1)), ("f3", add(mul(f1, v2), pm)),
                             ("f4", mul(f1, v3)), ("f5", energy())], "out": out5()},
            3: {"bindings": [("f1", mul(V("rho_mean"), v3)), ("f2", mul(f1, v1)), ("f3", mul(f1, v2)),
                             ("f4", add(mul(f1, v3), pm)), ("f5", energy())], "out": out5()},
        }
    else:
        n1, n2, n3 = ("nrm", 1), ("nrm", 2), ("nrm", 3)
        b.append(("v_dot_n_avg", add(add(mul(v1, n1), mul(v2, n2)), mul(v3, n3))))
        br = {"n": {"bindings": [("f1", mul(V("rho_mean"), V("v_dot_n_avg"))),
                                 ("f2", add(mul(f1, v1), mul(pm, n1))),
                                 ("f3", add(mul(f1, v2), mul(pm, n2))),
                                 ("f4", add(mul(f1, v3), mul(pm, n3))),
                                 ("f5", energy())], "out": out5()}}
    return {"system": "euler3d", "direction": direction, "bindings": b, "branches": br}


def ranocha3d(direction):
    b = [("rho_mean", mean("log", V("rho_ll"), V("rho_rr"))),
         ("inv_rho_p_mean", mul(mul(V("p_ll"), V("p_rr")),
                                mean("ilog", mul(V("rho_ll"), V("p_rr")), mul(V("rho_rr"), V("p_ll"))))),
         ("v1_avg", _a("v1")),
         ("v2_avg", _a("v2")),
         ("v3_avg", _a("v3")),
         ("p_avg", _a("p")),
         ("velocity_square_avg", mul(HALF, add(add(mul(V("v1_ll"), V("v1_rr")), mul(V("v2_ll"), V("v2_rr"))),
                                                mul(V("v3_ll"), V("v3_rr")))))]
    v1, v2, v3, f1, pa = V("v1_avg"), V("v2_avg"), V("v3_avg"), V("f1"), V("p_avg")

    def branch(vn_ll, vn_rr, pn):
        """pn: the pressure term of the momentum components 1..3 (None where n_i = 0)."""
        mom = []
        for i, vi in enumerate((v1, v2, v3)):
            t = mul(f1, vi)
            if pn[i] is not None:
                t = add(t, pn[i])
            mom.append((f"f{i + 2}", t))
        e = add(mul(f1, add(V("velocity_square_avg"), div(V("inv_rho_p_mean"), gm1()))),
                mul(HALF, add(mul(V("p_ll"), vn_rr), mul(V("p_rr"), vn_ll))))
        return {"bindings": [("f1", mul(V("rho_mean"), mean("arith", vn_ll, vn_rr)))] + mom + [("f5", e)],
                "out": [V("f1"), V("f2"), V("f3"), V("f4"), V("f5")]}

    if direction == "orientation":
        br = {1: branch(V("v1_ll"), V("v1_rr"), [pa, None, None]),
              2: branch(V("v2_ll"), V("v2_rr"), [None, pa, None]),
              3: branch(V("v3_ll"), V("v3_rr"), [None, None, pa])}
    else:
        n1, n2, n3 = ("nrm", 1), ("nrm", 2), ("nrm", 3)
        for s in ("ll", "rr"):
            b.append((f"v_dot_n_{s}", add(add(mul(V(f"v1_{s}"), n1), mul(V(f"v2_{s}"), n2)), mul(V(f"v3_{s}"), n3))))
        br = {"n": branch(V("v_dot_n_ll"), V("v_dot_n_rr"), [mul(pa, n1), mul(pa, n2), mul(pa, n3)])}
    return {"system": "euler3d", "direction": direction, "bindings": b, "branches": br}


def all_seeds():
    """name -> flux. Each must come out 'EC and consistent' from r2_truth.label (tested)."""
    return {
        "chandrashekar3d_o": chandrashekar3d("orientation"),
        "chandrashekar3d_n": chandrashekar3d("normal"),
        "ranocha3d_o": ranocha3d("orientation"),
        "ranocha3d_n": ranocha3d("normal"),
    }
