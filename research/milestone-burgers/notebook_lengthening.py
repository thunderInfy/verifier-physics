"""The inequalities of NOTEBOOK_RUNS_STATEMENT.md, "The proof" and "The step rule at an output time", attacked.

    uv run python research/milestone-burgers/notebook_lengthening.py

TESTED, which proves nothing. Four parts:
1. `scheme_case`: the bounded run of (G) from a random jump, a < b (fan) or a > b with one sign (shock), with random accepted
   steps, in exact rationals (dx = 1). Only 0 <= lam_n * s_n <= 1 is asked. Three checks, computed in three ways:
   (i) the squared error over the levels grows in one step by no more than the proof allows; (ii) the levels, moved and
   rearranged, are the scheme's step, which is computed from the fluxes; (iii) the L1 error, read along x from the cells and
   the exact solution alone, is below the bound of Statement N, also with x0 off the face and between two steps.
2. `control_case`: PyClaw's step rule in exact rationals with the factor 1e-14 replaced by a large one, so that lengthened
   steps matter. `window_case`: the same rule for any nonincreasing s_n in place of the cells: where a lengthened attempt
   can be rejected.
3. `float_case`: runs of the vendored PyClaw solver, L1 error against the bound.
4. `lengthened_run`, `late_start`: runs of the vendored solver in which its own lengthening fires.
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


def reflect(u):
    """x -> -x, u -> -u."""
    return [-v for v in reversed(u)]


# ---- 1. the scheme ------------------------------------------------------------------------------------------------------

def random_jump(rng):
    """(a, b, left cells, right cells) with a < b = M = max(|a|, |b|); a may be negative, 0, positive, or -b."""
    b = Q(rng.randint(1, 12), rng.randint(1, 4))
    a = rng.choice([Q(0), -b, b * Q(rng.randint(-11, 11), 12), b * Q(rng.randint(-11, 11), 12)])
    return a, b, rng.randint(1, 4), rng.randint(1, 4)


def random_shock(rng):
    """(a, b, left cells, right cells) with a > b >= 0."""
    a = Q(rng.randint(1, 12), rng.randint(1, 4))
    return a, a * Q(rng.randint(0, 11), 12), rng.randint(1, 4), rng.randint(1, 4)


def ratio(rng, s):
    """An accepted ratio 0 <= lam <= 1/s: often exactly 1/s, sometimes 0."""
    x = rng.random()
    return 1 / s if x < 0.45 else Q(0) if x < 0.55 else Q(rng.randint(1, 16), 16) / s


def level_errors(w, w0, t):
    """Fan, dx = 1: (integral of (X - Y)^2, integral of |X - Y|) over the levels v in (w0, M), exact. X(v) = number of
    cells below v, Y(v) = min(v*t, R), for the cells w_1 <= ... <= w_R; the levels above w_R sit at R."""
    M, R, two, one = w[-1], len(w) - 1, Q(0), Q(0)
    for i, (lo, hi) in enumerate(zip([w0, *w], w)):
        cuts = sorted({lo, hi, *(c for c in ((Q(i) / t, Q(R) / t) if t else ()) if lo < c < hi)})
        for p, q in zip(cuts, cuts[1:]):
            x, y = i - min(p * t, R), i - min(q * t, R)  # X - Y is linear between the cuts and keeps its sign
            two, one = two + (q - p) * (x * x + x * y + y * y) / 3, one + (q - p) * abs(x + y) / 2
    return two, one


def check_levels(right, M, w0, t, last, lam):
    """One fan step that ends at time t: the squared error grows by at most lam*(M^2 - w0^2)/2."""
    two, one = level_errors([*right, M], w0, t)
    assert two <= last + lam * (M * M - w0 * w0) / 2 and one * one <= (M - w0) * two
    return two


def shock_errors(right, a, s, t):
    """The same for a > b >= 0, dx = 1: X(v) = number of right cells >= v for v in (b, a), Y(v) = s*t for every v. The last
    right cell must still be b."""
    w = [a, *right]
    steps = [(hi - lo, i - s * t) for i, (hi, lo) in enumerate(zip(w, w[1:]))]
    return sum(m * e * e for m, e in steps), sum(m * abs(e) for m, e in steps)


def check_shock(right, a, b, t, last, lam):
    """One shock step that ends at time t: the squared error grows by at most lam*s*(a - b)."""
    s = (a + b) / 2
    two, one = shock_errors(right, a, s, t)
    assert two <= last + lam * s * (a - b) and one * one <= (a - b) * two
    return two


def moved(intervals, lam, last=None):
    """Mass of the levels by position after the move. `intervals`: (position, lo, hi). Of level v the share lam*v goes one cell
    on, except from position `last`."""
    mass = {}
    for i, lo, hi in intervals:
        assert 0 <= lo <= hi and (lo == hi or i == last or lam * hi <= 1)  # a share is at most 1
        go = Q(0) if i == last else lam * (lo + hi) / 2 * (hi - lo)  # integral of lam*v over (lo, hi)
        mass[i] = mass.get(i, Q(0)) + hi - lo - go
        mass[i + 1] = mass.get(i + 1, Q(0)) + go
    return mass


def rearranged_fan(right, M, w0, lam):
    """The right cells after one step, read back from the moved levels: w_i' - w_0 = mass at positions < i."""
    w = [w0, *right, M]
    mass = moved([(i, w[i], w[i + 1]) for i in range(len(w) - 1)], lam, last=len(right))
    return [w0 + sum(m for j, m in mass.items() if j < i) for i in range(1, len(right) + 1)]


def rearranged_shock(right, a, b, lam):
    """The same for a > b >= 0: u_i' - b = mass at positions >= i."""
    w = [a, *right, b]
    mass = moved([(i, w[i + 1], w[i]) for i in range(len(w) - 1)], lam)
    return [b + sum(m for j, m in mass.items() if j >= i) for i in range(1, len(right) + 1)]


def l1_along_x(cells, nl, a, b, t, dx=Q(1), x0=0):
    """Integral over the window of |cells - entropy solution at time t|. The face between left and right cells is x = 0, the
    exact solution starts from the jump at x0. Uses the cells and the exact solution only: no levels."""
    knots = [x0 + a * t, x0 + b * t] if a < b else [x0 + (a + b) * t / 2]

    def exact(x):  # only asked at midpoints, never at a jump
        if a > b or t == 0:
            return a if x < knots[0] else b
        return min(max((x - x0) / t, a), b)
    total = 0
    for i, w in enumerate(cells):
        lo, hi = (i - nl) * dx, (i - nl + 1) * dx
        inside = sorted(c for c in (*knots, x0 + w * t) if lo < c < hi)
        for p, q in zip([lo, *inside], [*inside, hi]):
            total += (q - p) * abs(w - exact((p + q) / 2))  # linear and of one sign: the midpoint is exact
    return total


def below_bound(err, jump, M, t, dx=1, extra=Q(3, 2)):
    """err <= jump * (sqrt(M*t*dx) + extra*dx), decided by squares."""
    rest = err / jump - extra * dx
    return rest <= 0 or rest * rest <= M * t * dx


def scheme_case(rng, steps=6, shock=False):
    """One random jump, half of the time reflected. Returns the largest lam_n*M and the largest err / (|a - b| sqrt(M*t*dx))."""
    a, b, nl, nr = (random_shock if shock else random_jump)(rng)
    flip = rng.random() < 0.5
    A, B, NL = (-b, -a, nr) if flip else (a, b, nl)  # the data the run really has
    M, u = max(abs(a), abs(b)), [A] * NL + [B] * (nl + nr - NL)
    line = [a] + [b] * (nr + steps + 1)  # shock: a right side long enough to be the whole line
    t, squares, top, near = Q(0), [Q(0), Q(0)], Q(0), 0.0
    for _ in range(steps):
        s = max(map(abs, u))
        lam = ratio(rng, s)
        x0, now = Q(rng.randint(-8, 8), 16), t + lam * Q(rng.randint(0, 15), 16)
        assert below_bound(l1_along_x(u, NL, A, B, now, x0=x0), abs(a - b), M, now)  # Statement N, inside the step
        old, u = u, step(u, lam)
        t, top = t + lam, max(top, lam * M)
        assert max(map(abs, u)) <= s
        v, w = (reflect(old), reflect(u)) if flip else (old, u)
        err = l1_along_x(u, NL, A, B, t)
        if shock:
            assert s == M and all(x == a for x in w[:nl])
            before, line = line[1:], step(line, lam)
            assert w[nl:] == line[1:nr + 1]                               # the window run is the whole-line run
            assert rearranged_shock(before, a, b, lam) == line[1:]        # (ii)
            squares[0] = check_shock(line[1:], a, b, t, squares[0], lam)  # (i)
            whole = l1_along_x(line, 1, a, b, t)
            assert whole == shock_errors(line[1:], a, (a + b) / 2, t)[1] and err <= whole
        else:
            w0, both = max(a, Q(0)), Q(0)
            assert w == sorted(w) and a <= w[0] and all(x >= 0 for x in w[nl:])
            assert all(x == a for x in w[:nl]) if a > 0 else all(x <= 0 for x in w[:nl])
            sides = [(v[nl:], w[nl:], b, w0)] + ([(reflect(v[:nl]), reflect(w[:nl]), -a, Q(0))] if a < 0 else [])
            for k, (was, new, high, low) in enumerate(sides):
                assert rearranged_fan(was, high, low, lam) == new              # (ii)
                squares[k] = check_levels(new, high, low, t, squares[k], lam)  # (i)
                both += level_errors([*new, high], low, t)[1]
            assert err == both                                                 # along x = along the levels
        assert below_bound(err, abs(a - b), M, t, extra=0)                # (iii) from the face, at the end of a step
        if t:
            near = max(near, float(err / abs(a - b)) / float(M * t) ** 0.5)
    return top, near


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
        if len(log) == limit:
            break
        if t < tend:
            stuck.append({"output": k, "short": tend - t, "t": t, "s": max(map(abs, u)), "fails": fails})
    return log, stuck


def control_case(rng):
    """The claims of "The step rule at an output time" on one random run. Returns (accepted lengthened steps, stuck outputs, largest lam*M)."""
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
            assert rho * e["t_prev"] <= e["dt"] <= cmax / e["s"]  # the landing condition
    for e in stuck:  # ... because the retry is lengthened to the same step, for ever
        assert len({dt for _, dt in e["fails"][1:]}) == 1 and e["fails"][-1][1] == e["short"]
        assert e["short"] * e["s"] > cmax and e["short"] < rho * e["t"] + kappa / e["s"]
    return len(longer), len(stuck), max(e["dt"] * b for e in log)


def window_case(rng, outputs=4, attempts=60):
    """The step rule (dx = 1, M = 1) with s_0 = 1 and s_n random, positive, nonincreasing, in place of the scheme. After step 0
    a lengthened attempt is rejected exactly when cmax/s_n < tend - t (and tend - t < kappa/s_n + rho*t always holds for
    it). Asserts: no other attempt is rejected after step 0; nothing is rejected there and every output is reached if
    kappa < cmax and 1 >= rho*T/(cmax - kappa). Returns (rejected lengthened attempts, outputs missed, kind), kind "equal"
    for kappa = cmax, else "above" or "below" that threshold on dx."""
    cmax, rho = rng.choice([Q(1), Q(4, 5)]), rng.choice([Q(1, 200), Q(1, 50), Q(1, 10)])
    kappa = cmax * rng.choice([Q(1, 2), Q(9, 10), Q(19, 20), Q(1)])
    gap = Q(rng.randint(4, 24), 8)
    targets, falls = [gap * k for k in range(1, outputs + 1)], rng.choice([0.1, 0.5])
    kind = "equal" if kappa == cmax else "above" if cmax - kappa >= rho * targets[-1] else "below"
    t, dt, p, s, rejected, missed = Q(0), None, None, Q(1), 0, 0
    for tend in targets:
        for _ in range(attempts):
            free = Q(rng.randint(1, 40), 10) if dt is None else dt * kappa / p
            dt = min(free, tend - t)
            longer = tend - t - dt < rho * t and tend - t > dt
            dt = tend - t if longer else dt
            p = dt * s
            if longer:
                assert t > 0 and tend - t < kappa / s + rho * t
                assert (p > cmax) == (cmax / s < tend - t)
            if p > cmax:
                assert t == 0 or longer and rho * t * s > cmax - kappa  # the window is not empty
                rejected += longer
                continue
            t += dt
            if rng.random() < falls:
                s *= Q(rng.randint(12, 16), 16)
            if t >= tend:
                break
        missed += t < tend
    assert kind != "above" or rejected == missed == 0
    return rejected, missed, kind


# ---- 3. and 4. the vendored solver --------------------------------------------------------------------------------------

def float_case(a, b, n, t_end=0.5, kappa=0.9):
    """The notebook's setup, floats. Returns (largest lam*M, L1 error at t_end, largest L1 error over the steps if n <= 200, the
    bound at t_end)."""
    run = S.logged_run(dict(params(a, b, n, t_end), cfl_desired=kappa), keep_cells=True)
    assert run["complete"]
    dx, M, t, worst = float(run["dx"]), max(abs(a), abs(b)), 0.0, 0.0
    if n <= 200:
        for (dt, _), cells in zip(run["log"], run["cells"]):
            worst = max(worst, l1_along_x([float(v) for v in cells], n // 2, a, b, t, dx))
            t += float(dt)
    err = l1_along_x([float(v) for v in run["final"]], n // 2, a, b, t_end, dx)
    return (max(float(dt) for dt, _ in run["log"]) / dx * M, err, max(worst, err),
            abs(a - b) * ((M * t_end * dx) ** 0.5 + 1.5 * dx))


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
    for shock in (False, True):
        rng = random.Random(1)
        got = [scheme_case(rng, shock=shock) for _ in range(400)]
        print(f"1. {'shock' if shock else 'fan'}: {len(got)} random jumps, 6 accepted steps each, exact: every check holds. "
              f"lam*M > 1 in {sum(t > 1 for t, _ in got)} cases, at most {float(max(t for t, _ in got)):.3g}; "
              f"largest err / (|a - b| sqrt(M t dx)): {max(u for _, u in got):.3f}")
    rng = random.Random(1)
    got = [control_case(rng) for _ in range(1000)]
    print(f"2. {len(got)} runs of the step rule, factor 1/100 to 1/3 for 1e-14, exact: every claim holds. "
          f"{sum(g[0] for g in got)} accepted lengthened steps, {sum(g[1] for g in got)} outputs never reached, "
          f"lam*M at most {float(max(g[2] for g in got)):.3g}")
    rng = random.Random(1)
    got = [window_case(rng) for _ in range(3000)]
    print(f"   {len(got)} runs of the rule with a random nonincreasing s_n, 4 outputs, 60 attempts each, exact: every rejected "
          "lengthened attempt is in the window")
    for kind, name in (("above", "cfl_desired < cfl_max, dx at or above the threshold"),
                       ("below", "cfl_desired < cfl_max, dx below it"), ("equal", "cfl_desired = cfl_max")):
        part = [g for g in got if g[2] == kind]
        print(f"   {name}: {len(part)} runs, {sum(g[0] for g in part)} rejected lengthened attempts, "
              f"{sum(g[1] > 0 for g in part)} runs that miss an output")
    print("3. vendored solver: data, T, cfl_desired, N, max lam*M, L1 error at T, largest over the steps (N = 200), bound at T")
    for a, b, t_end, kappa in ((2, 1, 0.5, 0.9), (1, 2, 0.5, 0.9), (-1, 2, 0.5, 0.9), (1, 2, 1.0, 1.0)):
        for n in (200, 1600) if kappa < 1 else (200,):
            top, err, worst, bound = float_case(a, b, n, t_end, kappa)
            print(f"   ({a}, {b}) {t_end} {kappa} {n:5d}  {top:.4f}  {err:.5f}  {worst:.5f}  {bound:.4f}")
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
