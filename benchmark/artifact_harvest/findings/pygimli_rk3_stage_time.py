"""EXPLORATORY: convergence study of pyGIMLi's RungeKutta stepper (possible finding, not a round-2 result).

Usage (venv and source as in pygimli_rk3_stage_time.md):
    <venv>/bin/python -I pygimli_rk3_stage_time.py <pyGIMLi source tree at the record commit>

Runs pyGIMLi's own pygimli.solver.solver.RungeKutta.run(u0, dt, tMax) unedited. The only thing we supply is the
`solver` object, whose explicitRHS(u, t) is the right-hand side; this is the interface step() calls
(solver.py:2770-2802 at pyGIMLi revision 70fbea8f), and the one the exec spike's adapter used.
"""
import math
import sys
import types

import numpy as np

sys.path.insert(0, sys.argv[1])
from pygimli.solver.solver import RungeKutta  # noqa: E402

T = 1.0
DTS = [1 / 10, 1 / 20, 1 / 40, 1 / 80, 1 / 160]
ORDERS = [1, 3, 4, 5]

PROBLEMS = [
    # name, rhs(u, t), y0, exact y(T)
    ("a: y' = -y, y(0) = 1", lambda u, t: -u, 1.0, math.exp(-1.0)),
    ("b1: y' = cos(t), y(0) = 0", lambda u, t: np.cos(t) + 0.0 * u, 0.0, math.sin(1.0)),
    ("b2: y' = -y + t, y(0) = 1", lambda u, t: -u + t, 1.0, 2.0 * math.exp(-1.0)),
]


def stage_times(order, dt=0.1):
    """Times passed to explicitRHS during the first step from t = 0."""
    seen = []

    def rhs(u, t):
        seen.append(float(t))
        return -u

    rk = RungeKutta(types.SimpleNamespace(explicitRHS=rhs))
    rk.order = order
    rk.start(np.array([1.0]), dt, T)
    rk.step()
    return [t / dt for t in seen]


def solve(order, rhs, y0, dt):
    rk = RungeKutta(types.SimpleNamespace(explicitRHS=rhs))
    rk.order = order
    u = rk.run(np.array([y0], dtype=np.float64), dt, T)
    return float(u[0]), rk.time, rk.nSteps


def main():
    print("numpy", np.__version__, "python", sys.version.split()[0])
    print("\nstage times c (as fractions of dt, first step from t=0, dt=0.1)")
    for order in ORDERS:
        print("  order=%d: %s" % (order, ", ".join("%.6g" % c for c in stage_times(order))))
    for name, rhs, y0, exact in PROBLEMS:
        print("\n%s, T = %g, exact y(T) = %.17g" % (name, T, exact))
        for order in ORDERS:
            print("  order=%d" % order)
            print("    %-8s %-6s %-20s %-24s %s" % ("dt", "steps", "final time", "|error at T|", "observed order"))
            prev = None
            for dt in DTS:
                y, tend, n = solve(order, rhs, y0, dt)
                err = abs(y - exact)
                p = "" if prev is None or err == 0 else "%.3f" % math.log2(prev / err)
                print("    1/%-6d %-6d %-20.17g %-24.6e %s" % (round(1 / dt), n, tend, err, p))
                prev = err


if __name__ == "__main__":
    main()
