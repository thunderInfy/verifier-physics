"""Checks for ROE_RUN.md: the two inequalities, certified runs, and PyClaw's own steps.

    uv run --frozen python -B research/milestone-sw/roe_run.py [algebra] [runs] [other] [pyclaw]

With no argument every part runs.
"""

import sys
from fractions import Fraction as Q
from math import isqrt

Q10 = Q(1, 10)                       # q = u2, the velocity (and momentum) of cell 2
F2 = Q10**2 + Q(1, 2)                # momentum flux of cell 2
A, B = (Q(1, 4), Q(-7, 10)), (Q(1), Q(1, 10))
TWO = (A, B)


# --- Part 1: inequalities (i) and (ii), by a Sturm sequence --------------------------------
# Polynomials in s are coefficient lists, lowest degree first. A pair (a, b) is a(s) + b(s) R
# with R = sqrt((1 + s^2)/2), so R^2 = RR below and dR/ds = s R/(1 + s^2).

def trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def add(p, r, k=1):
    n = max(len(p), len(r))
    return trim([(p[i] if i < len(p) else 0) + k * (r[i] if i < len(r) else 0) for i in range(n)])


def mul(p, r):
    out = [Q(0)] * max(len(p) + len(r) - 1, 0)
    for i, a in enumerate(p):
        for j, b in enumerate(r):
            out[i + j] += a * b
    return trim(out)


def der(p):
    return trim([i * a for i, a in enumerate(p)][1:])


def rem(p, r):
    p = trim(p)
    while len(p) >= len(r):
        k, d = p[-1] / r[-1], len(p) - len(r)
        p = trim([a - (k * r[i - d] if i >= d else 0) for i, a in enumerate(p)][:-1])
    return p


def at(p, x):
    y = Q(0)
    for a in reversed(p):
        y = y * x + a
    return y


def roots(p, lo, hi):
    """Number of distinct real roots of p in (lo, hi], by Sturm's theorem (p nonzero at lo and hi)."""
    assert at(p, lo) != 0 and at(p, hi) != 0
    seq = [trim(p), der(p)]
    while seq[-1]:
        seq.append([-a for a in rem(seq[-2], seq[-1])])
    seq.pop()

    def changes(x):
        signs = [v > 0 for v in (at(f, x) for f in seq) if v != 0]
        return sum(a != b for a, b in zip(signs, signs[1:]))
    return changes(lo) - changes(hi)


ONE, S, W2 = [Q(1)], [Q(0), Q(1)], [Q(1), Q(0), Q(1)]      # 1, s, 1 + s^2
RR = [Q(1, 2), Q(0), Q(1, 2)]


def padd(e, f, k=1):
    return add(e[0], f[0], k), add(e[1], f[1], k)


def pmul(e, f):
    return add(mul(e[0], f[0]), mul(mul(e[1], f[1]), RR)), add(mul(e[0], f[1]), mul(e[1], f[0]))


def pder(e):
    """(1 + s^2) d/ds of a pair, again a pair."""
    return mul(W2, der(e[0])), add(mul(W2, der(e[1])), mul(S, e[1]))


def poly(*c):
    return [Q(x) for x in c], []


def inequalities():
    """Pairs that have the sign of P', of -P'' and of the gap in (ii), for 0 < s = sqrt(x) <= 1/2."""
    ratio = padd(([Q10], []), ([], [Q(1), Q(1)]))                     # P/s = q + (1 + s) R
    P = pmul((S, []), ratio)
    W = pder(P)                                                      # P' = W/(2 s (1 + s^2))
    # P'' = [s (1+s^2) W_s - (1 + 3 s^2) W] / (4 s^3 (1 + s^2)^2)
    second = padd(pmul((S, []), pder(W)), pmul(poly(1, 0, 3), W), -1)
    # 2 s (1+s^2) [(P + q) P' - P^2/x - x^2/2 + f2]
    flux = padd(pmul(ratio, ratio), poly(-F2, 0, 0, 0, Q(1, 2)))
    gap = padd(pmul(padd(P, ([Q10], [])), W), pmul(poly(0, 2, 0, 2), flux), -1)
    return {"P' > 0": W, "P'' < 0": ([-a for a in second[0]], [-a for a in second[1]]), "(ii)": gap}


def sign_at_half(e):
    """Sign of a + b R at s = 1/2, where R^2 = 5/8."""
    lo, hi = Q(isqrt(5 * 8 * 10**20), 8 * 10**10), Q(isqrt(5 * 8 * 10**20) + 1, 8 * 10**10)
    assert lo * lo < Q(5, 8) < hi * hi
    a, b = at(e[0], Q(1, 2)), at(e[1], Q(1, 2))
    ends = (a + b * lo, a + b * hi)
    assert min(ends) > 0 or max(ends) < 0
    return 1 if min(ends) > 0 else -1


def algebra(show=print):
    for name, e in inequalities().items():
        a, b = e
        norm = add(mul(a, a), mul(mul(b, b), RR), -1)                # (a + b R)(a - b R)
        if roots(norm, Q(0), Q(1, 2)) == 0:                          # then a + b R has no root either
            how = f"a^2 - b^2 R^2 (degree {len(norm) - 1}) has no root"
        else:                                                        # a - b R has a root; use a, b > 0
            assert at(a, Q(0)) > 0 and at(b, Q(0)) > 0
            assert roots(a, Q(0), Q(1, 2)) == roots(b, Q(0), Q(1, 2)) == 0
            how = f"a (degree {len(a) - 1}) and b (degree {len(b) - 1}) have no root"
        assert sign_at_half(e) == 1
        show(f"{name}: {how} in [0, 1/2], positive at s = 1/2")


# --- Part 2: runs with outward-rounded intervals -------------------------------------------
# An interval is a pair of integers (lo, hi) in units of 1/U.

U = 10**300


def precision(cfl):
    """Set U. Interval widths grow fast once the depth collapses, so small CFL needs more digits. Too few
    digits cannot give a wrong answer: an assertion fails instead."""
    global U
    U = 10**(300 if cfl >= Q(1, 10) else 600 if cfl >= Q(1, 20) else 1800)


def const(x):
    x = Q(x)
    return x.numerator * U // x.denominator, -(-x.numerator * U // x.denominator)


def iadd(a, b): return a[0] + b[0], a[1] + b[1]
def isub(a, b): return a[0] - b[1], a[1] - b[0]
def half(a): return a[0] // 2, -(-a[1] // 2)
def neg_part(a): return min(a[0], 0), min(a[1], 0)
def pos_part(a): return max(a[0], 0), max(a[1], 0)


def imul(a, b):
    c = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return min(c) // U, -(-max(c) // U)


def idiv(a, b):
    assert b[0] > 0
    c = [(n, d) for n in a for d in b]
    return min(n * U // d for n, d in c), max(-(-n * U // d) for n, d in c)


def root(a):
    assert a[0] >= 0
    return isqrt(a[0] * U), isqrt(a[1] * U) + 1


ZERO = (0, 0)


def face(left, right):
    """Roe speeds and the two fluctuations, from shallow_1D_py.py lines 69-95 with g = 1."""
    (hl, ml, cl), (hr, mr, cr) = left, right
    w = idiv(iadd(idiv(ml, cl), idiv(mr, cr)), iadd(cl, cr))
    b = root(half(iadd(hl, hr)))
    s1, s2 = isub(w, b), iadd(w, b)
    if left is right:                # a ghost cell and the cell it copies: both jumps are exactly 0
        return (s1, s2), (ZERO, ZERO), (ZERO, ZERO)
    dh, dm = isub(hr, hl), isub(mr, ml)
    a1 = idiv(half(isub(imul(s2, dh), dm)), b)
    a2 = idiv(half(isub(dm, imul(s1, dh))), b)
    out = []
    for part in (neg_part, pos_part):
        z1, z2 = imul(part(s1), a1), imul(part(s2), a2)
        out.append((iadd(z1, z2), iadd(imul(z1, s1), imul(z2, s2))))
    return (s1, s2), out[0], out[1]


def size(a):
    return max(-a[0], a[1])


def certified(cells, cfl, bc="extrap", limit=2000):
    """Run until a depth is proved negative. Every step is rational with state CFL proved <= cfl on its
    own input, and within one part in 10^12 of it. Returns a dict about the run."""
    precision(cfl)
    grid, cfl, n = [(const(h), const(m)) for h, m in cells], Q(cfl), len(cells)
    not_wet, steps, time = None, [], Q(0)
    for k in range(1, limit + 1):
        full = [(h, m, root(h)) for h, m in grid]
        if bc == "extrap":
            full = [full[0]] + full + [full[-1]]
        else:
            full = [full[-1]] + full + [full[0]]
        faces = [face(full[i], full[i + 1]) for i in range(n + 1)]
        speed = []
        for h, m, c in full[1:-1]:
            u = idiv(m, h)
            speed.append((max(-u[1], u[0], 0) + c[0], size(u) + c[1]))
        low, high = max(v[0] for v in speed), max(v[1] for v in speed)
        lam = Q(cfl.numerator * U * U // (cfl.denominator * high), U)
        assert lam * Q(high, U) <= cfl and lam * Q(low, U) > cfl * (1 - Q(1, 10**12))
        for i in range(n + 1):
            (hl, ml, cl), (hr, mr, cr) = full[i], full[i + 1]
            if full[i] is full[i + 1]:
                continue
            gap = isub(isub(idiv(mr, hr), idiv(ml, hl)), tuple(2 * v for v in iadd(cl, cr)))
            assert gap[1] < 0 or gap[0] > 0, "wetness undecided"
            if gap[0] > 0 and not_wet is None:
                not_wet = (k, i)
        ilam = const(lam)
        new = []
        for i in range(n):
            new.append(tuple(isub(grid[i][c], imul(ilam, iadd(faces[i][2][c], faces[i + 1][1][c]))) for c in (0, 1)))
        steps.append({"lam": lam, "speeds": [f[0] for f in faces], "cells": grid})
        grid, time = new, time + lam
        signs = [h[0] > 0 for h, _ in grid]
        if not all(signs):
            bad = [i for i, ok in enumerate(signs) if not ok]
            assert all(grid[i][0][1] < 0 for i in bad), "depth sign undecided"
            return {"step": k, "cells": bad, "depth": grid[bad[0]][0], "not_wet": not_wet, "steps": steps,
                    "last": grid, "time": time}
    return {"step": None, "not_wet": not_wet, "steps": steps, "last": grid, "time": time}


def sci(a):
    """Four significant digits of an interval, checked to be the same at both ends."""
    from decimal import Decimal, localcontext
    with localcontext() as ctx:
        ctx.prec = 60
        ends = {f"{Decimal(v) / Decimal(U):.3e}" for v in a}
    assert len(ends) == 1, ends
    return ends.pop()


def two_cell(cfl):
    run = certified(TWO, cfl)
    top = [size(step["speeds"][0][0]) for step in run["steps"]]
    assert all(a < b for a, b in zip(top, top[1:]))                            # the largest speed grows
    for step in run["steps"]:
        left, middle, right = step["speeds"]
        assert max(left[0][1], left[1][1], middle[0][1], middle[1][1]) < 0     # both speeds negative
        assert step["cells"][1] == (const(1), const(Q10))                      # cell 2 never changes
        # the outer-left face has the largest speed on the grid, so wave CFL = state CFL
        assert size(left[0]) >= max(size(v) for f in (middle, right) for v in f)
    assert run["cells"] == [0]
    return run


def runs(show=print):
    show("two cells, extrapolation: state CFL, first negative step, its depth, time, first step whose input is not wet")
    for cfl in (Q(1, 2), Q(1, 10), Q(1, 50)):
        r = two_cell(cfl)
        show(f"  {cfl}: step {r['step']}, h1 = {sci(r['depth'])}, t = {float(r['time']):.4f}, step {r['not_wet'][0]}")


def other(show=print):
    show("same Riemann problem, five cells on each side (cell 4 is the old cell 1)")
    for cfl in (Q(1, 2), Q(1, 10)):
        same = certified(TWO, cfl)
        r = certified((A,) * 5 + (B,) * 5, cfl)
        for step in r["steps"]:
            assert all(v[1] < 0 for f in step["speeds"][:6] for v in f)
            for h, m in step["cells"][:5]:      # the region of the proof: -m >= (9/5) h + 2 h^(3/2)
                bound = iadd(imul(const(Q(9, 5)), h), imul(const(2), imul(h, root(h))))
                assert iadd(m, bound)[1] < U // 10**20
        assert r["cells"] == [4] and r["step"] == same["step"]
        show(f"  {cfl}: step {r['step']}, cell {r['cells'][0]}, h = {sci(r['depth'])}")
    show("three periodic cells, h = (1, 1, 3), m = (0, -4, 4)")
    for cfl in (Q(2, 5), Q(1, 10), Q(1, 20), Q(1, 50)):
        r = certified(((1, 0), (1, -4), (3, 4)), cfl, "periodic")
        show(f"  {cfl}: step {r['step']}, cell {r['cells'][0]}, h = {sci(r['depth'])}, not wet from step {r['not_wet'][0]}")
    show("three periodic cells, h = (1, 1/4, 1), m = (0, -7/10, 1/10)")
    for cfl in (Q(1, 2), Q(1, 10)):
        r = certified(((1, 0), A, B), cfl, "periodic", limit=100)
        assert r["step"] is None
        show(f"  {cfl}: no negative depth in 100 steps, smallest depth then {min(Q(h[0], U) for h, _ in r['last']).__float__():.4f}")


# --- Part 3: PyClaw's own order-1 step in binary64 -----------------------------------------

def pyclaw_solver(cells):
    from types import SimpleNamespace
    import numpy as np
    from physverify.solvers import pyclaw_step as bridge

    class Solution(SimpleNamespace):
        t = property(lambda self: self.state.t, lambda self, v: setattr(self.state, "t", v))

    api = bridge.pyclaw(exact=False)
    sw = bridge._exec("riemann/shallow_1D_py.py", {"numpy": np}, "clawpack.riemann.shallow_1D_py")
    solver = api["ClawSolver1D"](claw_package="clawpack.pyclaw")
    solver.rp = sw.shallow_roe_1D
    solver.num_eqn, solver.num_waves, solver.fwave = sw.num_eqn, sw.num_waves, False
    solver.kernel_language, solver.order = "Python", 1
    solver.bc_lower[0] = solver.bc_upper[0] = api["BC"].extrap
    grid = SimpleNamespace(num_cells=[len(cells)], delta=[1.0], dimensions=["x"], gauges=[],
                           on_lower_boundary=[True], on_upper_boundary=[True])
    state = api["State"](SimpleNamespace(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data.update(grav=1.0, efix=False)
    state.q[:] = [[float(c[k]) for c in cells] for k in (0, 1)]
    return solver, Solution(state=state, states=[state], num_aux=state.num_aux)


def prescribed(cfl, limit=2000):
    """PyClaw steps with the dt of the certified run, one at a time. Largest relative gap of cell 1 in
    depth and momentum over the steps before the last, the largest relative gap of PyClaw's own wave CFL, and
    the first step with a negative depth."""
    ref = certified(TWO, cfl)
    lost = None                      # last certified depth before the gap passes 1 percent
    solver, solution = pyclaw_solver(TWO)
    solver.dt_variable, gap, drift, first = False, 0.0, 0.0, None
    for k, step in enumerate(ref["steps"], 1):
        solver.dt = float(step["lam"])
        solver.evolve_to_time(solution)
        wave = solver.cfl.get_cached_max()
        drift = max(drift, abs(wave / float(cfl) - 1))
        after = ref["steps"][k]["cells"] if k < len(ref["steps"]) else ref["last"]
        q = solution.state.q
        assert q[0, 1] == 1.0 and q[1, 1] == 0.1
        if k < len(ref["steps"]):
            for c in (0, 1):
                exact = float(Q(after[0][c][0], U))
                gap = max(gap, abs(float(q[c, 0]) / exact - 1))
            if gap > 0.01 and lost is None:
                lost = k, float(Q(step["cells"][0][0][0], U))
        if q[0, 0] < 0 and first is None:
            first = k
            break
    return ref["step"], first, gap, drift, float(q[0, 0]), lost


def controller(desired, largest, dt_initial=0.1, limit=2000):
    """PyClaw chooses every step. Returns the first step after which cell 1 has depth <= 0, that depth, and
    the smallest and largest wave CFL accepted after the first step."""
    solver, solution = pyclaw_solver(TWO)
    solver.dt_variable, solver.cfl_desired, solver.cfl_max = True, desired, largest
    solver.dt_initial = solver.dt = dt_initial
    count, seen = 0, []
    while count < limit:
        solver.max_steps = 2                       # a rejected attempt uses one
        before = solver.status["numsteps"]
        solver.evolve_to_time(solution)
        if solver.status["numsteps"] == before:    # rejected: the next call retries
            continue
        count += 1
        if count > 1:
            seen.append(solver.cfl.get_cached_max())
        if solution.state.q[0, 0] <= 0:
            return count, float(solution.state.q[0, 0]), min(seen), max(seen), solution.t
    return None


def pyclaw(show=print):
    show("PyClaw step, certified dt: state CFL, certified step, binary64 step, largest relative gaps (cell 1, wave CFL), depth")
    for cfl in (Q(1, 2), Q(1, 10), Q(1, 50)):
        want, got, gap, drift, depth, lost = prescribed(cfl)
        show(f"  {cfl}: {want}, {got}, {gap:.1e}, {drift:.1e}, {depth:.3e}"
             + (f"; gap above 1% from step {lost[0]}, at depth {lost[1]:.1e}" if lost else ""))
    show("PyClaw chooses dt: cfl_desired, cfl_max, first step with depth <= 0, depth, accepted wave CFL range, t")
    for desired, largest in ((0.45, 0.5), (0.1, 0.5), (0.1, 0.12), (0.02, 0.5), (0.9, 1.0)):
        k, depth, lo, hi, t = controller(desired, largest)
        show(f"  {desired}, {largest}: step {k}, {depth:.3e}, [{lo:.4f}, {hi:.4f}], t = {t:.4f}")


if __name__ == "__main__":
    parts = {"algebra": algebra, "runs": runs, "other": other, "pyclaw": pyclaw}
    for name in sys.argv[1:] or parts:
        parts[name]()
    print("PASS")
