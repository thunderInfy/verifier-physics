"""Exact checks for FIRST_ORDER_LIMIT.md: the first-order step for Burgers keeps the three-cell range (R) and the total
variation (T) up to lam = dt/dx max|u| = 1, and not above. Run from the repo root:

    uv run python research/milestone-order2/first_order_limit.py

Fractions throughout. The step is `step` of exact_limit.py with phi = 0; `against_pyclaw` compares it with the vendored
PyClaw code at order 1 and with Godunov's flux. Every function raises AssertionError on a failure. Seeds are fixed."""
from __future__ import annotations

import importlib.util
import itertools
import random
import types
from collections import Counter
from fractions import Fraction as Fr
from pathlib import Path

_spec = importlib.util.spec_from_file_location("order2_exact_limit_for_first_order",
                                               Path(__file__).resolve().with_name("exact_limit.py"))
X = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(X)             # puts nothing on sys.path; X.against_pyclaw would

NUS = (Fr(1001, 1000), Fr(11, 10), Fr(3, 2), Fr(2), Fr(5))
GRID = tuple(Fr(k, 2) for k in range(-4, 5))


def zero(r):
    """The limiter phi = 0: no correction."""
    return 0


def first_order(u, nu, efix):
    return X.step(u, nu, zero, efix)


def flux(l, r):
    """Godunov's flux for u^2/2."""
    return max(max(l, 0) ** 2, min(r, 0) ** 2) / Fr(2)


def godunov(u, nu, G=flux):
    n = len(u)
    g = [G(u[j], u[(j + 1) % n]) for j in range(n)]
    return [u[i] - nu * (g[i] - g[i - 1]) for i in range(n)]


def pyclaw_order1(cells, lam, efix):
    """One order-1 step of the vendored ClawSolver1D on fractions: the set-up of physverify.solvers.order2.exact_step
    with order = 1 (copied ends)."""
    from physverify.solvers.pyclaw_step import Exact as E
    from physverify.solvers.pyclaw_step import pyclaw
    P, n = pyclaw(True), len(cells)
    dx = E(1, n)
    grid = types.SimpleNamespace(num_cells=[n], delta=[dx], dimensions=["x"], on_lower_boundary=[True],
                                 on_upper_boundary=[True], gauges=[])
    solver = P["ClawSolver1D"](riemann_solver=P["rp"], claw_package="clawpack.pyclaw")
    solver.kernel_language, solver.order, solver.dt_variable = "Python", 1, False
    solver.cfl_max = float(lam * max(map(abs, cells))) * 2 + 1      # so that PyClaw accepts the step; changes no value
    solver.dt_initial = solver.dt = E(lam) * dx
    solver.bc_lower[0] = solver.bc_upper[0] = P["BC"].extrap
    state = P["State"](types.SimpleNamespace(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data["efix"] = efix
    state.q[0, :] = [E(c) for c in cells]
    solution = types.SimpleNamespace(state=state, states=[state], t=state.t, num_aux=state.num_aux)
    solver.evolve_to_time(solution, E(lam) * dx)
    out = list(state.q[0])
    assert all(type(v) is E for v in out), "a cell left exact arithmetic"
    return [Fr(v) for v in out]


def against_pyclaw(samples=200, seed=11) -> dict:
    """{efix: cells compared}. first_order == PyClaw's order-1 step (three wrapped cells on each side make the data
    periodic); with the fix on it is also Godunov's scheme, and with the fix off it is not."""
    rng, cells = random.Random(seed), {}
    for efix in (False, True):
        cells[efix] = differs = 0
        for nu in (Fr(3, 4), Fr(1), Fr(7, 5)):
            data = [X.sample(rng, Fr(1)) for _ in range(samples)]
            assert any(x < 0 < y for u in data for x, y in zip(u, u[1:]))
            out, at = pyclaw_order1([x for u in data for x in u[-3:] + u + u[:3]], nu, efix), 0
            for u in data:
                v = first_order(u, nu, efix)
                assert out[at + 3:at + 3 + len(u)] == v, (efix, nu, u)
                assert not efix or v == godunov(u, nu), (nu, u)
                differs += v != godunov(u, nu)
                at += len(u) + 6
                cells[efix] += len(u)
        assert efix or differs
    pair = [Fr(-1), Fr(1)]
    assert first_order(pair, Fr(1), False) == pair != first_order(pair, Fr(1), True)
    return cells


def range_case(x, y, z, lam, efix):
    """The cell y between x and z: (case, bound on C_i + D_{i-1})."""
    if efix and (y < 0 < z or x < 0 < y):
        return "fix", lam / 2
    left, right = x + y > 0, y + z <= 0
    return ("speeds meet", lam) if left and right else ("one speed", lam) if left or right else ("speeds part", Fr(0))


def sufficiency(samples=3000, seed=12) -> Counter:
    """At lam = 1: the incremental form, C, D >= 0, every bound of part 1, (R) and (T)."""
    rng, seen = random.Random(seed), Counter()
    for _ in range(samples):
        nu = Fr(rng.randint(1, 30), 10)
        u = X.sample(rng, 1 / nu)
        n = len(u)
        for efix in (False, True):
            v, (C, D) = first_order(u, nu, efix), X.coefficients(u, nu, zero, efix)
            assert min(C) >= 0 and min(D) >= 0, u
            for i in range(n):
                x, y, z = u[i - 1], u[i], u[(i + 1) % n]
                assert v[i] == y + C[i] * (z - y) - D[i - 1] * (y - x), u
                case, bound = range_case(x, y, z, Fr(1), efix)
                assert C[i] + D[i - 1] <= bound, (case, u)
                seen["R", efix, case] += 1
                fixed = efix and y < 0 < z
                assert C[i] + D[i] <= (Fr(1, 2) if fixed else 1), u
                seen["T", efix, "fix" if fixed else "one speed"] += 1
            assert X.in_range(u, v) and X.tv(v) <= X.tv(u), u
    return seen


def above(nu, e):
    """Part 2's data: (old, new) cells; the same with the fix off and on."""
    u = [Fr(1), Fr(1), 1 - e, Fr(0), Fr(0), Fr(0)]
    v = first_order(u, nu, False)
    assert v == first_order(u, nu, True) == godunov(u, nu)
    assert v[2] == 1 + e * (nu - 1 - nu * e / 2) and v[4] == v[5] == 0
    return u, v


def sharpness() -> list:
    """Part 2 at NUS with e half its upper bound: rows (nu, e, third cell - 1, rise of TV). At nu = 1 nothing fails."""
    rows = []
    for nu in NUS:
        e = min(Fr(1), 2 * (nu - 1) / nu) / 2
        u, v = above(nu, e)
        assert max(map(abs, u)) == 1 < v[2] and not X.in_range(u, v) and X.tv(v) > X.tv(u) == 2, nu
        rows.append((nu, e, v[2] - 1, X.tv(v) - X.tv(u)))
    for k in range(1, 100):
        u, v = above(Fr(1), Fr(k, 100))
        assert X.in_range(u, v) and X.tv(v) <= X.tv(u), k
    return rows


def edge_speed(l, r):
    """Largest speed of the wave between l and r: a rarefaction (l < r) by its edges, a shock (l > r) by its speed."""
    return max(abs(l), abs(r)) if l < r else abs(l + r) / 2


def mean_speed(l, r):
    return abs(l + r) / 2


def count(n=5, grid=GRID) -> dict:
    """Godunov's scheme on all n-cell periodic data from `grid`, nu chosen so that the Courant number is 1:
    {measure: (data sets, (R) fails, (T) fails)}. Only jumps (l != r) carry a wave; sets with largest speed 0 are skipped.
    Rotating periodic data changes nothing, so one data set per rotation class is run, with the class size as weight."""
    pairs = list(itertools.product(grid, repeat=2))
    G = {p: flux(*p) for p in pairs}
    out = {}
    for name, speed in (("edge speeds", edge_speed), ("mean speed", mean_speed)):
        S = {(l, r): speed(l, r) if l != r else Fr(0) for l, r in pairs}
        sets = r_fails = t_fails = 0
        for u in itertools.product(grid, repeat=n):
            turns = {u[k:] + u[:k] for k in range(n)}
            if u != min(turns):
                continue
            top = max(S[u[j - 1], u[j]] for j in range(n))
            if not top:
                continue
            v = godunov(u, 1 / top, lambda l, r: G[l, r])
            bad_r, bad_t = not X.in_range(u, v), X.tv(v) > X.tv(u)
            lam = max(map(abs, u)) / top
            assert lam == 1 if name == "edge speeds" else lam >= 1, u
            assert lam > 1 or not (bad_r or bad_t), u               # part 1
            w = len(turns)
            sets, r_fails, t_fails = sets + w, r_fails + w * bad_r, t_fails + w * bad_t
        out[name] = (sets, r_fails, t_fails)
    return out


def main() -> None:
    cells = against_pyclaw()
    print(f"first-order step = PyClaw's order-1 step: {cells[False]} cells fix off, {cells[True]} fix on")
    print("fix on: = Godunov's scheme on the same cells; fix off: not, and [-1, 1] is kept")
    print("at lam = 1: form, C, D >= 0, bounds, (R) and (T) hold. Cases met:")
    for (what, efix, case), k in sorted(sufficiency().items()):
        print(f"  ({what}) fix {'on ' if efix else 'off'} {case}: {k}")
    for nu, e, up, rise in sharpness():
        print(f"above 1: nu = {nu}, e = {e}: third cell 1 + {up}, TV 2 + {rise}")
    print("nu = 1, e = 1/100, ..., 99/100: no failure")
    for n in (4, 5):
        for name, (sets, r, t) in count(n).items():
            print(f"{n} cells, Courant number 1 by {name}: {sets} data sets, (R) fails in {r}, (T) in {t}")


if __name__ == "__main__":
    main()
