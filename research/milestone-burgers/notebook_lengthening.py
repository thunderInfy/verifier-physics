"""Lengthened steps on a Burgers rarefaction: the inequalities of NOTEBOOK_RUNS_STATEMENT.md, "Lengthened steps", attacked.

    uv run python research/milestone-burgers/notebook_lengthening.py

TESTED, which proves nothing. Four parts:
1. `scheme_case`: the bounded run of (G) from a random jump a < b with random accepted steps, in exact rationals (dx = 1).
   Only lam_n * s_n <= 1 is asked, so lam_n * M is often far above 1. Asserted: the one-step claims of L1 and
   the comparison with linear upwind, L4, and the squared-error step of L6. Not the exponential bound, which is in Lean.
2. `control_case`: PyClaw's step rule in exact rationals with the factor 1e-14 replaced by a large one, so that lengthened
   steps matter. Asserts the claims of steps L2 and L5 about the rule.
3. `kappa_one`: float runs at cfl_desired = 1 without lengthening, for the size of the L1 error.
4. `lengthened_run`, `late_start`: runs of the vendored PyClaw solver in which its own lengthening fires.
No file is written.
"""
import random
import sys
import types
from fractions import Fraction as Q
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from notebook_control import excesses, replay  # noqa: E402
from notebook_runs import S, params  # noqa: E402


def flux(l, r):  # noqa: E741
    return max(max(l, Q(0)) ** 2, min(r, Q(0)) ** 2) / 2


def fluxes(u):
    """The fluxes at the len(u) + 1 interfaces of the window, ghost cells copied (`extrap`)."""
    p = [u[0], *u, u[-1]]
    return [flux(x, y) for x, y in zip(p, p[1:])]


def step(u, lam):
    f = fluxes(u)
    return [v - lam * (f[i + 1] - f[i]) for i, v in enumerate(u)]


def pos(v):
    return max(v, Q(0))


# ---- 1. the scheme ------------------------------------------------------------------------------------------------------

def random_jump(rng):
    """(a, b, left cells, right cells) with a < b = M = max(|a|, |b|); a may be negative, 0, positive, or -b."""
    b = Q(rng.randint(1, 12), rng.randint(1, 4))
    a = rng.choice([Q(0), -b, b * Q(rng.randint(-11, 11), 12), b * Q(rng.randint(-11, 11), 12)])
    return a, b, rng.randint(1, 4), rng.randint(1, 4)


def ratio(rng, s):
    """An accepted ratio: 0 < lam <= 1/s, half of the time exactly 1/s."""
    return 1 / s if rng.random() < 0.5 else Q(rng.randint(1, 16), 16) / s


def check_right_end(u, new, lam, a, M, nl, eta):
    """Step L1 for one step: the values stay sorted in [a, b], the signs, and the bound on y_i with nu = min(1, .)."""
    assert new == sorted(new) and a <= new[0] and new[-1] <= M
    assert all(v >= 0 for v in new[nl:])
    assert all(v == a for v in new[:nl]) if a > 0 else all(v <= 0 for v in new[:nl])
    w, w1 = [max(a, Q(0)), *u[nl:]], [max(a, Q(0)), *new[nl:]]
    nu = min(Q(1), lam * (M - eta / 2))
    y, y1 = [pos(M - v - eta) for v in w], [pos(M - v - eta) for v in w1]
    for i in range(1, len(w)):
        theta = lam * (w[i] + w[i - 1]) / 2
        assert 0 <= theta <= 1 and w1[i] == w[i] - theta * (w[i] - w[i - 1])
        assert y1[i] <= (1 - nu) * y[i] + nu * y[i - 1]
    return nu


def check_pair(u, v, lam, a, b, M, nl):
    """Step L4 for one step: u takes lam, v takes lam' = min(lam, 1/M). Returns both, and the cost lam - lam'."""
    cut = min(lam, 1 / M)
    fu = fluxes(u)
    cost = (lam - cut) * sum(abs(y - x) for x, y in zip(fu, fu[1:]))
    assert sum(abs(y - x) for x, y in zip(fu, fu[1:])) <= M * (b - a)
    u1, mid, v1 = step(u, lam), step(u, cut), step(v, cut)
    assert sum(abs(x - y) for x, y in zip(u1, mid)) == cost
    gap = [p - q for p, q in zip(fluxes([max(x) for x in zip(u, v)]), fluxes([min(x) for x in zip(u, v)]))]
    for i, (x, y) in enumerate(zip(u, v)):
        assert abs(mid[i] - v1[i]) <= abs(x - y) - cut * (gap[i + 1] - gap[i])
    assert gap[-1] >= 0 and (gap[0] == 0 if a > 0 else gap[0] <= 0)
    assert sum(abs(x - y) for x, y in zip(mid, v1)) <= sum(abs(x - y) for x, y in zip(u, v))
    return u1, v1, lam - cut


def level_errors(w, w0, t):
    """Step L6, dx = 1: (integral of (X - Y)^2, integral of |X - Y|) over the levels v in (w0, M), exact. X(v) = number of
    cells below v, Y(v) = min(v*t, R), for the cells w_1 <= ... <= w_R; the levels above w_R sit at R."""
    M, R, two, one = w[-1], len(w) - 1, Q(0), Q(0)
    for i, (lo, hi) in enumerate(zip([w0, *w], w)):
        cuts = sorted({lo, hi, *(c for c in ((Q(i) / t, Q(R) / t) if t else ()) if lo < c < hi)})
        for p, q in zip(cuts, cuts[1:]):
            x, y = i - min(p * t, R), i - min(q * t, R)  # X - Y is linear between the cuts and keeps its sign
            two, one = two + (q - p) * (x * x + x * y + y * y) / 3, one + (q - p) * abs(x + y) / 2
    return two, one


def check_levels(right, M, w0, t, last, lam):
    """Step L6 for one step that ends at time t: the squared error grows by at most lam*(M^2 - w0^2)/2."""
    two, one = level_errors([*right, M], w0, t)
    assert two <= last + lam * (M * M - w0 * w0) / 2 and one * one <= (M - w0) * two
    return two


def scheme_case(rng, steps=6):
    """One random jump. Returns the largest lam_n * M and the largest (distance) / (bound of step L4)."""
    a, b, nl, nr = random_jump(rng)
    M, u = b, [a] * nl + [b] * nr
    eta = M * Q(rng.randint(1, 15), 16)
    v, whole = list(u), [a] * (nl + steps + 1) + [b] * (nr + steps + 1)
    upwind, J, excess, top, used = [Q(0)] * nr, pos(M - max(a, Q(0)) - eta), Q(0), Q(0), Q(0)
    t, squares = Q(0), [Q(0), Q(0)]
    for _ in range(steps):
        s = max(map(abs, u))
        lam = ratio(rng, s)
        t += lam
        new = step(u, lam)
        assert max(map(abs, new)) <= s
        nu = check_right_end(u, new, lam, a, M, nl, eta)
        upwind = [(1 - nu) * x + nu * y for x, y in zip(upwind, [J, *upwind])]
        assert all(pos(M - x - eta) <= y for x, y in zip(new[nl:], upwind))
        squares[0] = check_levels(new[nl:], b, max(a, Q(0)), t, squares[0], lam)
        if a < 0:  # the left side, reflected
            squares[1] = check_levels([-x for x in reversed(new[:nl])], -a, Q(0), t, squares[1], lam)
        whole = step(whole, min(lam, 1 / M))
        mirror = step([-x for x in reversed(u)], lam)  # the other side carries M: the same run, reflected
        assert mirror == [-x for x in reversed(new)]
        u, v, more = check_pair(u, v, lam, a, b, M, nl)
        assert u == new and v == whole[steps + 1:steps + 1 + nl + nr]
        excess, top = excess + more, max(top, lam * M)
        dist = sum(abs(x - y) for x, y in zip(u, v))
        assert dist <= M * (b - a) * excess
        if excess:
            used = max(used, dist / (M * (b - a) * excess))
    return top, used


# ---- 2. the step rule ---------------------------------------------------------------------------------------------------

def control_run(u, kappa, rho, targets, first, cmax=Q(1), attempts=30, limit=7):
    """PyClaw's rule in exact arithmetic (dx = 1, cfl_max = cmax, dt_max infinite): propose, cut, lengthen by up to rho*t, accept
    or reject, for each output time in turn. One dict per accepted step, and the outputs that were not reached. Stops
    after `limit` accepted steps, because the exact cells double in length at every step."""
    t, dt, p, log, stuck = Q(0), None, None, [], []
    for k, tend in enumerate(targets):
        fails, t_prev = [], None
        for _ in range(attempts):
            free = first if dt is None else dt * kappa / p
            dt = min(free, tend - t)
            if tend - t - dt < rho * t:
                dt = tend - t
            s = max(map(abs, u))
            p = dt * s
            if p > cmax:
                fails.append((free, dt))
                continue
            log.append({"free": free, "dt": dt, "t": t, "t_prev": t_prev, "s": s, "interval": k, "lands": t + dt == tend,
                        "fails": fails})
            u, t_prev, t, fails = step(u, dt), t, t + dt, []
            if t >= tend or len(log) == limit:
                break
        if t < tend and len(log) == limit:
            break
        if t < tend:
            stuck.append({"output": k, "short": tend - t, "t": t, "s": max(map(abs, u)), "fails": fails})
    return log, stuck


def control_case(rng):
    """The claims of steps L2 and L5 on one random run. Returns (accepted lengthened steps, stuck outputs, largest lam*M)."""
    a, b, nl, nr = random_jump(rng)
    kappa, rho = rng.choice([Q(3, 10), Q(1, 2), Q(9, 10), Q(1)]), rng.choice([Q(1, 100), Q(1, 10), Q(1, 3)])
    cmax = rng.choice([Q(1), kappa])
    t1 = Q(rng.randint(8, 48), 8) / b
    log, stuck = control_run([a] * nl + [b] * nr, kappa, rho, [t1, 2 * t1], Q(rng.randint(1, 40), 10) / b, cmax)
    longer = [e for e in log[1:] if e["dt"] > e["free"]]
    assert log[0]["dt"] * b <= 1  # step 0: s_0 = M, and t = 0 so nothing is lengthened
    for e in log[1:]:
        if e["dt"] <= e["free"]:
            assert e["dt"] * e["s"] <= kappa
        else:
            assert e["lands"] and e["dt"] - e["free"] < rho * e["t"] and e["dt"] * e["s"] <= cmax
    assert len({e["interval"] for e in longer}) == len(longer)  # at most one an output interval
    for e in log[1:]:
        assert not e["fails"]  # after step 0 no rejected attempt is followed by an accepted one in the same interval ...
        if e["lands"] and e["t_prev"]:
            assert rho * e["t_prev"] <= e["dt"] <= cmax / e["s"]  # the landing condition of step L5
    for e in stuck:  # ... because the retry is lengthened to the same step, for ever
        assert len({dt for _, dt in e["fails"][1:]}) == 1 and e["fails"][-1][1] == e["short"]
        assert e["short"] * e["s"] > cmax and e["short"] < rho * e["t"] + kappa / e["s"]
    return len(longer), len(stuck), max(e["dt"] * b for e in log)


# ---- 3. cfl_desired = 1 -------------------------------------------------------------------------------------------------

def kappa_one(a, b, n, t_end=0.5, kappa=1.0, outputs=10):
    """Floats, window [-1, 1], x0 = 0, first step 0.1*dx, then kappa*dx/s_(n-1), cut at the output times. Returns (max lam*M,
    the sum X of step L3, the L1 distance at t_end to the cell averages of the exact fan)."""
    dx, t, over = 2 / n, 0.0, 0.0
    u = np.where(np.arange(n) < n // 2, float(a), float(b))
    M = max(abs(a), abs(b))
    prev, top, k = None, 0.0, 1
    while t < t_end:
        tend = t_end * k / outputs
        lam = min(0.1 if prev is None else kappa / prev, (tend - t) / dx)
        prev = np.abs(u).max()
        p = np.concatenate([u[:1], u, u[-1:]])
        f = np.maximum(np.maximum(p[:-1], 0) ** 2, np.minimum(p[1:], 0) ** 2) / 2
        u = u - lam * np.diff(f)
        top, over = max(top, lam * M), over + max(lam - 1 / M, 0) * dx
        t, k = (tend, k + 1) if lam * dx >= tend - t else (t + lam * dx, k)
    face = np.linspace(-1, 1, n + 1) / t_end
    knot = lambda x: np.where(x < a, a * x, np.where(x > b, b * x - (b * b - a * a) / 2, (x * x + a * a) / 2))  # noqa: E731
    return top, over, float(dx * np.abs(u - np.diff(knot(face)) * t_end / dx).sum())


# ---- 4. the vendored solver ---------------------------------------------------------------------------------------------

def lengthened_run(a=1, b=2, n=200, at=100, ulps=10):
    """The notebook's setup with one output, T moved so that step `at` would end `ulps` floats short of T: PyClaw lengthens
    it. Returns (p, run, e, k): k the step, e = notebook_control.excesses."""
    probe = dict(params(a, b, n), outputs=1)
    run = S.logged_run(probe, keep_cells=True)
    t = replay(probe, run)[0][at][1] + float(run["log"][at][0])
    p = dict(probe, t_end=t + ulps * float(np.spacing(t)))
    run = S.logged_run(p, keep_cells=True)
    e = excesses(p, run)
    assert e["longer"] == [at] and len(run["log"]) == at + 1
    return p, run, e, at


def late_start(a, b, dx, tend, cells=200, max_steps=1000, kappa=0.9):
    """The vendored solver from t = 1 on `cells` cells of width dx, the jump in the middle. 1e-14*t is then not small
    against the steps when dx is near 1e-14. Returns the accepted steps [(t, dt, s)], the attempts, the end time."""
    P = S.pyclaw(False)
    grid = types.SimpleNamespace(num_cells=[cells], delta=[dx], dimensions=["x"], on_lower_boundary=[True],
                                 on_upper_boundary=[True], gauges=[])
    solver = P["ClawSolver1D"](riemann_solver=P["rp"], claw_package="clawpack.pyclaw")
    solver.kernel_language, solver.order, solver.dt_variable = "Python", 1, True
    solver.cfl_max, solver.cfl_desired, solver.max_steps = 1.0, kappa, max_steps
    solver.dt_initial = solver.dt = 0.1 * dx
    solver.bc_lower[0] = solver.bc_upper[0] = P["BC"].extrap
    state = P["State"](types.SimpleNamespace(num_dim=1, grid=grid), solver.num_eqn)
    state.problem_data["efix"] = True
    state.q[0, :] = [float(a)] * (cells // 2) + [float(b)] * (cells - cells // 2)
    solution = types.SimpleNamespace(state=state, states=[state], t=1.0, num_aux=state.num_aux)
    log, tries, seen = [], [0], [None]

    def before(_, st):
        tries[0] += 1
        seen[0] = solution.t, float(np.abs(st.q[0]).max())

    def accepted(sol, _write=solver.write_gauge_values):
        log.append((seen[0][0], float(solver.dt), seen[0][1]))
        return _write(sol)
    solver.before_step, solver.write_gauge_values = before, accepted
    solver.evolve_to_time(solution, tend)
    return log, tries[0], float(solution.t)


def big_accepted(dx=1e-13, at=110):
    """Data (1, 2) from t = 1: the end time is moved so that step `at` is lengthened by most of what acceptance allows.
    Returns (step, dt / proposed dt, lam*s, lam*M)."""
    free = late_start(1, 2, dx, 1 + 1.2e-11)[0]
    t, dt, s = free[at]
    tend = t + 0.98 * dx / s
    log, _, end = late_start(1, 2, dx, tend)
    k, (_, last, s) = len(log) - 1, log[-1]
    assert end == tend and k == at
    return k, last / dt, last / dx * s, last / dx * 2


def main():
    rng = random.Random(1)
    got = [scheme_case(rng) for _ in range(1500)]
    print(f"1. {len(got)} random jumps, 6 accepted steps each, exact: every inequality holds. "
          f"lam*M > 1 in {sum(t > 1 for t, _ in got)} cases, at most {float(max(t for t, _ in got)):.3g}; "
          f"largest distance / bound of step L4: {float(max(u for _, u in got)):.3f}")
    got = [control_case(rng) for _ in range(3000)]
    print(f"2. {len(got)} runs of the step rule, factor 1/100 to 1/3 for 1e-14, exact: every claim holds. "
          f"{sum(g[0] for g in got)} accepted lengthened steps, {sum(g[1] for g in got)} outputs never reached, "
          f"lam*M at most {float(max(g[2] for g in got)):.3g}")
    print("3. cfl_desired = 1, window [-1, 1], floats: T, N, max lam*M, X, L1 error to the fan's cell averages, bound of L6")
    for a, b, t_end in ((1, 2, 0.5), (-1, 2, 0.5), (1, 2, 1.0), (-1, 2, 1.0)):
        for n in (200, 1600):
            top, over, err = kappa_one(a, b, n, t_end)
            bound = (b - a) * ((b * t_end * 2 / n) ** 0.5 + 3 / n)
            print(f"   ({a}, {b}) T = {t_end} {n:5d}  {top:.4f}  {over:.2e}  {err:.4f}  {bound:.4f}")
    p, run, e, k = lengthened_run()
    dt, s = run["log"][k]
    first, t = replay(p, run)[0][k]
    lam = dt / run["dx"]
    show = lambda v: f"{float(v):.3g}"  # noqa: E731
    print(f"4. vendored solver, (1, 2), N = 200, one output at T = {p['t_end']!r}: step {k} of {len(run['log'])}, t = {t!r}")
    print(f"   proposed {first!r}, taken {float(dt)!r}: longer by {show(dt - Q(first))} = {show((dt - Q(first)) / Q(t))} t")
    print(f"   at this step: lam*s_k - 1 = {show(lam * s - 1)}, lam*s_(k-1) - 9/10 = {show(lam * run['log'][k - 1][1] - Q(9, 10))}"
          f" (of it lengthening {show(e['from lengthening'])}), sum - T = {show(e['time'])}, lam*M = {float(lam * 2):.4f}")
    print("   from t = 1, dx = 1e-13, (1, 2): step %d taken at %.3f times the proposal, lam*s = %.4f, lam*M = %.4f"
          % big_accepted())
    for a, b in ((1, 2), (2, 1)):
        log, tries, end = late_start(a, b, 1e-14, 1 + 4e-13)
        print(f"   from t = 1, dx = 1e-14, ({a}, {b}), end time 1 + 4e-13: {len(log)} steps accepted in {tries} attempts, "
              f"stops {1 + 4e-13 - end:.3g} short, no error")


if __name__ == "__main__":
    main()
