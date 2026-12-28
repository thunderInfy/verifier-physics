"""Run amerta (github.com/sandyherho/amerta at a666252c) UNMODIFIED on the failing data.

    uv run --no-project --with numpy --with numba --with tqdm python run_amerta.py /path/to/solver.py

The argument is the downloaded src/amerta_sv/core/solver.py.  Its own compute_dt (cell averages),
_compute_rhs (minmod slopes of h and q, HLLC) and muscl_hllc_ssprk2_step are called as they are; default
cfl 0.9.  The raw depth of a stage is recomputed here from the package's own _compute_rhs, because the
step function resets h < 1e-8 to 1e-8 and q to 0 (_positivity_fix) before returning.
Mass balance: h only changes in cells 1..nx-2 and by differences of fluxes, so what the reset adds is
the sum over reset cells of (1e-8 - raw h), exactly; it is measured stage by stage.
"""
import importlib.util
import os
import sys
import tempfile
import numpy as np

os.environ["NUMBA_CACHE_DIR"] = os.path.join(tempfile.gettempdir(), "amerta-numba-cache")
os.environ.setdefault("NUMBA_NUM_THREADS", "1")       # tiny grids: starting threads costs more than the work

G, DX = 9.81, 1.0
spec = importlib.util.spec_from_file_location("amerta_solver", sys.argv[1])
A = importlib.util.module_from_spec(spec)
sys.modules["amerta_solver"] = A             # numba's on-disk cache looks the module up by name
spec.loader.exec_module(A)


def face_dt(h, q, dx, cfl, g):
    """Control: dt from the speeds of the face states (same slopes as the package)."""
    mm = np.vectorize(A._minmod)
    sh, sq = np.zeros_like(h), np.zeros_like(q)
    sh[1:-1] = mm(np.diff(h)[:-1], np.diff(h)[1:])
    sq[1:-1] = mm(np.diff(q)[:-1], np.diff(q)[1:])
    s = max((np.abs((q + e * sq / 2) / (h + e * sh / 2)) + np.sqrt(g * (h + e * sh / 2))).max() for e in (1, -1))
    return cfl * dx / s


def stages(h, q, dt):
    """Raw depth of both stages (before the reset) and the mass the resets add over the step."""
    rh1, rq1 = A._compute_rhs(h, q, DX, G)
    raw1, q1 = h + dt * rh1, q + dt * rq1
    A._apply_bcs(raw1, q1)
    h1 = raw1.copy()
    A._positivity_fix(h1, q1)
    rh2, _ = A._compute_rhs(h1, q1, DX, G)
    raw2 = 0.5 * (h + h1 + dt * rh2)
    added = 0.5 * (h1 - raw1)[1:-1].sum() + np.maximum(1e-8 - raw2[1:-1], 0).sum()
    return raw1, raw2, added * DX


def run(h, q, cfl=0.9, steps=1, dt_rule=None):
    h, q = h.copy(), q.copy()
    low, added, first, mass0 = np.inf, 0.0, None, h[1:-1].sum() * DX
    for k in range(1, steps + 1):
        dt = float((dt_rule or A.compute_dt)(h, q, DX, cfl, G))
        raw1, raw2, a = stages(h, q, dt)
        m = min(raw1[1:-1].min(), raw2[1:-1].min())
        if m < 0 and first is None:
            first = (k, float(m))
        low, added = min(low, float(m)), added + a
        h, q = A.muscl_hllc_ssprk2_step(h, q, DX, dt, G)
        if not np.isfinite(h).all():
            return dict(first=first, low=low, added=added, frac=added / mass0, end=f"nan at step {k}", h=h)
    return dict(first=first, low=low, added=added, frac=added / mass0, end="ran", h=h)


def notch(M, F, n=61):
    i = np.arange(n) - n // 2
    h = np.where(i == 0, 1.0, float(M))
    return h, h * np.sign(i) * F * np.sqrt(G * M)


def threshold(F, cfl=0.9, dt_rule=None, stage1=False, top=400.0):
    def bad(M):
        h, q = notch(M, F)
        dt = float((dt_rule or A.compute_dt)(h, q, DX, cfl, G))
        raw1, raw2, _ = stages(h, q, dt)
        return raw1[1:-1].min() < 0 or (not stage1 and raw2[1:-1].min() < 0)
    M = 1.0
    while not bad(M):
        M *= 1.02
        if M > top:
            return f"none to {top:g}"
    if M == 1.0:
        return "1.00 (already)"
    lo, hi = M / 1.02, M
    for _ in range(25):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if bad(mid) else (mid, hi)
    return f"{hi:.3f}"


def show(label, o):
    print(f"  {label}: first negative raw depth (step, value) {o['first']}, lowest raw {o['low']:.4g}, "
          f"mass added by the reset {o['added']:.4g} m2 = {100 * o['frac']:.3g} % of the start; {o['end']}")


if __name__ == "__main__":
    for M in (16, 5):
        h, q = notch(M, 1)
        print(f"notch M = {M}, F = 1")
        for cfl in (0.9, 0.45):
            r1 = stages(h, q, float(A.compute_dt(h, q, DX, cfl, G)))[0]
            print(f"  cfl {cfl}: raw first-stage middle depth {r1[30]:.4f}; model 1 - cfl M/2 = {1 - cfl * M / 2:.4f}")
            show(f"cell dt cfl {cfl}, 1 step", run(h, q, cfl))
            show(f"cell dt cfl {cfl}, 20 steps", run(h, q, cfl, 20))
            show(f"control face dt cfl {cfl}, 20 steps", run(h, q, cfl, 20, face_dt))
    print("smallest failing M in one step: default 0.9 | 0.9 first stage only | 0.45 | face dt 0.9 | face dt 0.45")
    for F in (0.5, 0.7, 0.75, 1, 2, 5, 20):
        print(f"  F = {F}:", " | ".join([threshold(F), threshold(F, stage1=True), threshold(F, 0.45),
                                         threshold(F, 0.9, face_dt), threshold(F, 0.45, face_dt)]))
    print("two-state double rarefaction, h = 1, u = -/+ F sqrt(g h), 400 cells, 300 steps (the shipped "
          "'double rarefaction' case is u = 5, F = 1.60)")
    x = np.arange(400) - 199.5
    for F in (0.5, 1.0, 5 / np.sqrt(G), 1.9, 2.5):
        for cfl, rule, name in ((0.9, None, "cell"), (0.9, face_dt, "face"), (0.45, None, "cell"), (0.45, face_dt, "face")):
            show(f"F {F:.2f} {name} dt cfl {cfl}", run(np.ones(400), np.sign(x) * F * np.sqrt(G), cfl, 300, rule))
