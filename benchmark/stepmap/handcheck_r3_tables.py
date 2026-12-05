"""Round-3 hand check (13.7, PIN 13.9 constant provenance): rebuild each accepted configuration's table from the
constants the source states, in exact arithmetic over the doubles the source computes, and compare it with the table
the run read (out/harvest_run/state.json). Written for HANDCHECK_RESULT.md, after the run; it reads the committed run
state and changes nothing.

The constants below are copied from the repositories at their record commits (out/harvest_env/status.json); the
lines are cited next to each. Float64(p // q) in Julia and p.0 / q.0 in Python are both the correctly rounded double
of p/q, which is what fl() gives. Also: the classical order conditions 1..4 (and one order-5 condition) on the
14-stage LSRK144 table, which the pinned order checker does not decide (more than 8 stages); informational only, not a
verdict.

    uv run python benchmark/stepmap/handcheck_r3_tables.py
"""
import json
import os
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "out", "harvest_run", "state.json")

CTS = "CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u!"
RB = "CliMA/ClimaTimeSteppers.jl:src/solvers/rosenbrock.jl:154:step_u!"
PG = "gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step"
MO = "idaholab/moose:test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py:35:SSPRK.solveStep"


def fl(x):
    """The double nearest x, as an exact Fraction."""
    return F(float(x))


def two_n(a, b, c):
    """2N low-storage recursion (lsrk.jl:61-66; solver.py:2799-2812): du = f(u) + a_j du; u += b_j h du.
    -> Butcher (A, b, c) with c as the source passes it."""
    s = len(a)
    u, du, A = [F(0)] * s, [F(0)] * s, []
    for j in range(s):
        A.append(list(u))
        du = [a[j] * x + (F(1) if i == j else F(0)) for i, x in enumerate(du)]
        u = [x + b[j] * y for x, y in zip(u, du)]
    return A, u, list(c)


def shu_osher(a, beta, c):
    """compute_gold_values.py:35-45: u[i+1] = sum_k a[i][k] u[k] + beta[i] dt f(u[i], t + c[i] dt).
    -> (A, b, c, coefficient of u_old in the output)."""
    s = len(beta)
    U, g = [[F(0)] * s], [F(1)]
    for i in range(s):
        row = [sum(a[i][k] * U[k][j] for k in range(i + 1)) for j in range(s)]
        row[i] += beta[i]
        U.append(row)
        g.append(sum(a[i][k] * g[k] for k in range(i + 1)))
    return U[:s], U[s], list(c), g[s]


# lsrk.jl:118-140 (LSRK54CarpenterKennedy); solver.py:2711-2725 holds the same ratios (rk4a, rk4b, rk4c)
CK_A = [F(0)] + [fl(F(p, q)) for p, q in ((-567301805773, 1357537059087), (-2404267990393, 2016746695238),
                                          (-3550918686646, 2091501179385), (-1275806237668, 842570457699))]
CK_B = [fl(F(p, q)) for p, q in ((1432997174477, 9575080441755), (5161836677717, 13612068292357),
                                 (1720146321549, 2090206949498), (3134564353537, 4481467310338),
                                 (2277821191437, 14882151754819))]
CK_C = [F(0)] + [fl(F(p, q)) for p, q in ((1432997174477, 9575080441755), (2526269341429, 6820363962896),
                                          (2006345519317, 3224310063776), (2802321613138, 2924317926251))]
# lsrk.jl:155-204 (LSRK144NiegemannDiehlBusch), decimal literals
NDB_A = ("0 -0.7188012108672410 -0.7785331173421570 -0.0053282796654044 -0.8552979934029281 -3.9564138245774565 "
         "-1.5780575380587385 -2.0837094552574054 -0.7483334182761610 -0.7032861106563359 0.0013917096117681 "
         "-0.0932075369637460 -0.9514200470875948 -7.1151571693922548").split()
NDB_B = ("0.0367762454319673 0.3136296607553959 0.1531848691869027 0.0030097086818182 0.3326293790646110 "
         "0.2440251405350864 0.3718879239592277 0.6204126221582444 0.1524043173028741 0.0760894927419266 "
         "0.0077604214040978 0.0024647284755382 0.0780348340049386 5.5059777270269628").split()
NDB_C = ("0 0.0367762454319673 0.1249685262725025 0.2446177702277698 0.2476149531070420 0.2969311120382472 "
         "0.3978149645802642 0.5270854589440328 0.6981269994175695 0.8190890835352128 0.8527059887098624 "
         "0.8604711817462826 0.8627060376969976 0.8734213127600976").split()


def rosenbrock_j0():
    """rosenbrock.jl:279-292 (SSPKnoth) through 38-57 (A = alpha/Gamma, C = diag(Gamma^-1) - Gamma^-1, m = b/Gamma)
    and step_u! with T_imp! = nothing (dtg = dt since Gamma[1,1] = 1, 168; k_i = dt f(U_i) + sum_j C_ij k_j, 240-249;
    U_i = u + sum_j A_ij k_j, 198-201; u += sum_i m_i k_i, 253-255). Gamma^-1 = [[1,0,0],[0,1,0],[3/4,3/4,1]], so
    A = alpha exactly; m = b Gamma^-1 is computed in Float64 as the source does."""
    al = [[F(0)] * 3, [F(1), F(0), F(0)], [F(1, 4), F(1, 4), F(0)]]
    b = [1 / 6, 1 / 6, 2 / 3]
    gi = [[F(1), F(0), F(0)], [F(0), F(1), F(0)], [F(3, 4), F(3, 4), F(1)]]
    m = [fl(sum(b[k] * float(gi[k][j]) for k in range(3))) for j in range(3)]
    cm = [[(gi[i][i] if i == j else F(0)) - gi[i][j] for j in range(3)] for i in range(3)]
    K = []
    for i in range(3):
        row = [F(1) if j == i else F(0) for j in range(3)]
        for j in range(i):
            row = [x + cm[i][j] * y for x, y in zip(row, K[j])]
        K.append(row)
    A = [[sum(al[i][j] * K[j][col] for j in range(3)) for col in range(3)] for i in range(3)]
    bb = [sum(m[i] * K[i][col] for i in range(3)) for col in range(3)]
    return A, bb, [sum(r) for r in al]


def rebuilt():
    """{(map id, config): (A, b, c[, gamma_out])} from the source constants."""
    s6 = fl(1.0 / 6.0)
    out = {
        (CTS, "ClimaTimeSteppers step_u! LSRKEulerMethod"): two_n([F(0)], [F(1)], [F(0)]),  # lsrk.jl:217
        (CTS, "ClimaTimeSteppers step_u! LSRK54CarpenterKennedy"): two_n(CK_A, CK_B, CK_C),
        (CTS, "ClimaTimeSteppers step_u! LSRK144NiegemannDiehlBusch"): two_n([fl(x) for x in NDB_A],
                                                                              [fl(x) for x in NDB_B],
                                                                              [fl(x) for x in NDB_C]),
        (RB, "ClimaTimeSteppers step_u! RosenbrockCache SSPKnoth"): rosenbrock_j0(),
        (PG, "pyGIMLi RungeKutta.step order=1"): ([[F(0)]], [F(1)], [F(0)]),  # solver.py:2768-2772
        # solver.py:2774-2783: every stage at self.time, so c = (0, 0, 0); the integers 3, 4 and /4, /3 act exactly
        (PG, "pyGIMLi RungeKutta.step order=3"): ([[F(0)] * 3, [F(1), F(0), F(0)], [F(1, 4), F(1, 4), F(0)]],
                                                  [F(1, 6), F(1, 6), F(2, 3)], [F(0)] * 3),
        # solver.py:2785-2795: 1./6. is a double
        (PG, "pyGIMLi RungeKutta.step order=4"): ([[F(0)] * 4, [F(1, 2), F(0), F(0), F(0)],
                                                   [F(0), F(1, 2), F(0), F(0)], [F(0), F(0), F(1), F(0)]],
                                                  [s6, 2 * s6, 2 * s6, s6], [F(0), F(1, 2), F(1, 2), F(1)]),
        (PG, "pyGIMLi RungeKutta.step order=5"): two_n(CK_A, CK_B, CK_C),  # solver.py:2711-2725, 2797-2812
    }
    for name, a, beta, c in (  # compute_gold_values.py:61-68
            ("ssprk11", [[F(1)]], [F(1)], [F(0)]),
            ("ssprk22", [[F(1), F(0)], [F(1, 2), F(1, 2)]], [F(1), F(1, 2)], [F(0), F(1)]),
            ("ssprk33", [[F(1), F(0), F(0)], [F(3, 4), F(1, 4), F(0)], [fl(1.0 / 3.0), F(0), fl(2.0 / 3.0)]],
             [F(1), F(1, 4), fl(2.0 / 3.0)], [F(0), F(1), F(1, 2)])):
        out[(MO, f"moose SSPRK.solveStep {name}")] = shu_osher(a, beta, c)
    return out


def order_conditions(A, b):
    """Residuals of the 8 classical order conditions up to order 4 and of b.c^4 = 1/5 (c = row sums of A)."""
    s = len(b)
    c = [sum(r) for r in A]
    Ac = [sum(A[i][j] * c[j] for j in range(s)) for i in range(s)]
    return {
        "sum b = 1": sum(b) - 1,
        "b.c = 1/2": sum(b[i] * c[i] for i in range(s)) - F(1, 2),
        "b.c^2 = 1/3": sum(b[i] * c[i] ** 2 for i in range(s)) - F(1, 3),
        "b.Ac = 1/6": sum(b[i] * Ac[i] for i in range(s)) - F(1, 6),
        "b.c^3 = 1/4": sum(b[i] * c[i] ** 3 for i in range(s)) - F(1, 4),
        "b.(c Ac) = 1/8": sum(b[i] * c[i] * Ac[i] for i in range(s)) - F(1, 8),
        "b.A c^2 = 1/12": sum(b[i] * sum(A[i][j] * c[j] ** 2 for j in range(s)) for i in range(s)) - F(1, 12),
        "b.A A c = 1/24": sum(b[i] * sum(A[i][j] * Ac[j] for j in range(s)) for i in range(s)) - F(1, 24),
        "(order 5) b.c^4 = 1/5": sum(b[i] * c[i] ** 4 for i in range(s)) - F(1, 5),
    }


def check(state_path=STATE):
    """-> {config: {'table_matches': bool, 'gamma_out_matches': bool or None}}."""
    maps = json.load(open(state_path))["maps"]
    res = {}
    for (mid, name), got in rebuilt().items():
        cfg = next(x for x in maps[mid]["configs"] if x["config"] == name)
        A, b, c = got[:3]
        ok = ([[str(x) for x in r] for r in A] == cfg["A"] and [str(x) for x in b] == cfg["b"]
              and [str(x) for x in c] == cfg["c"])
        res[name] = {"table_matches": ok,
                     "gamma_out_matches": (str(got[3]) == cfg["gamma_out"]) if len(got) == 4 else None}
    return res


def main():
    for name, r in check().items():
        print(f"{name}: table rebuilt from the source constants == table read by the run: {r['table_matches']}"
              + ("" if r["gamma_out_matches"] is None else f"; output coefficient of y_n: {r['gamma_out_matches']}"))
    tabs = rebuilt()
    for key in ((CTS, "ClimaTimeSteppers step_u! LSRK144NiegemannDiehlBusch"),
                (PG, "pyGIMLi RungeKutta.step order=5")):
        A, b, _ = tabs[key]
        print(f"{key[1]}: order-condition residuals")
        for k, v in order_conditions(A, b).items():
            print(f"  {k}: {float(v):.3e}")


if __name__ == "__main__":
    main()
