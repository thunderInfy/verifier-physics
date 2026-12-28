"""Does ordinary data trigger it?  Same unmodified amerta functions, as in run_amerta.py.

    uv run --no-project --with numpy --with numba --with tqdm python natural.py /path/to/solver.py [group]

Every start is strictly wet.  For each: dt from cell averages and dt from face states, at cfl 0.9 (the
default) and 0.45.  A line is evidence for our failure only if "cell" goes negative and "face" does not.
Groups: twostate, smooth, trough, film, random (default: all).
"""
import sys
import numpy as np
from run_amerta import A, DX, G, stages

NC = 201
X = np.arange(NC) - NC // 2


def face_dt(h, q, dx, cfl, g):
    def slope(w):
        a, b = np.diff(w)[:-1], np.diff(w)[1:]
        s = np.zeros_like(w)
        s[1:-1] = np.where(a * b > 0, np.sign(a) * np.minimum(abs(a), abs(b)), 0)
        return s
    sh, sq = slope(h), slope(q)
    return cfl * dx / max((np.abs((q + e * sq / 2) / (h + e * sh / 2)) + np.sqrt(g * (h + e * sh / 2))).max() for e in (1, -1))


def go(h, u, cfl, rule, steps=250):
    """(step and stage (a, b) of the first negative raw depth or None, its size over the depth before the step, % mass the resets add within 30 more steps)."""
    h = np.asarray(h, float) * np.ones(NC)
    q, m0 = h * u, h.sum()
    first, size, added = None, None, 0.0
    for k in range(1, steps + 1):
        dt = float(rule(h, q, DX, cfl, G))
        r1, r2, a = stages(h, q, dt)
        m = min(r1[1:-1].min(), r2[1:-1].min())
        if first is None and m < 0:
            first, size = f"{k}{chr(97 + int(r1[1:-1].min() >= 0))}", m / h[1:-1][np.argmin(np.minimum(r1, r2)[1:-1])]
            kfirst = k
        added += a
        h, q = A.muscl_hllc_ssprk2_step(h, q, DX, dt, G)
        if first is not None and k > kfirst + 30:
            break
    return first, size or 0.0, 100 * added / m0


def line(name, h, u):
    out, hit = [], ""
    for cfl in (0.9, 0.45):
        c, f = go(h, u, cfl, A.compute_dt), go(h, u, cfl, face_dt)
        out.append(f"cfl {cfl}: cell {c[0]} {c[1]:.2g} +{c[2]:.2g}% / face {f[0]} {f[1]:.2g} +{f[2]:.2g}%")
        hit += f" <-- cell only at {cfl}" if c[0] and not f[0] else ""
    print(f"  {name}: " + " ; ".join(out) + hit)


def groups():
    c = np.sqrt(G)
    S = np.sign(X)
    yield "twostate", [(f"double rarefaction from rest cell in the middle, F {F}", 1.0, S * F * c) for F in (0.5, 1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.9, 2.5, 4)] \
        + [(f"dam break onto depth {d}", np.where(X < 0, 1.0, d), 0 * X) for d in (0.1, 1e-3, 1e-6)] \
        + [(f"double rarefaction, middle depth {d} three cells", np.where(abs(X) <= 1, d, 1.0), S * F * c) for d in (0.5, 0.2) for F in (1,)]
    yield "smooth", [(f"u = {F} c tanh(x/{w})", 1.0, F * c * np.tanh(X / w)) for F in (1, 2, 4) for w in (2, 5, 20)] \
        + [(f"u = {F} c sin(2 pi x/100)", 1.0, F * c * np.sin(2 * np.pi * X / 100)) for F in (0.5, 1, 2)]
    yield "trough", [(f"Gaussian trough to depth {d}, half width {w} cells, u = c_min..tanh F {F}", 1 - (1 - d) * np.exp(-(X / w) ** 2),
                      F * c * np.tanh(X / w)) for d in (0.3, 0.1, 0.02) for w in (1, 2, 4, 8) for F in (1,)]
    yield "film", [(f"two blocks of water at rest on a film {d}, gap {g} cells", np.where(abs(X) <= g // 2, d, 1.0), 0 * X)
                   for d in (0.1, 1e-3) for g in (1, 5)] \
        + [(f"block moving off a film: middle {d}, {g} cells, F 1", np.where(abs(X) <= g // 2, d, 1.0), S * c) for d in (0.1, 0.02) for g in (3, 7, 15)]
    rng = np.random.default_rng(1)
    rows = []
    for amp in (0.2, 0.5, 0.8):
        for F in (0.5, 1, 2):
            kx = np.cumsum(rng.normal(size=(2, NC)), axis=1)
            kx = np.array([np.convolve(k, np.ones(5) / 5, "same") for k in kx])
            kx = (kx - kx.mean(1, keepdims=True)) / np.ptp(kx, axis=1)[:, None] * 2
            rows.append((f"random smooth field, depth 1 +/- {amp}, F up to {F}", np.clip(1 + amp * kx[0], 0.05, None), F * c * kx[1]))
    yield "random", rows


if __name__ == "__main__":
    want = sys.argv[2:] or None
    for name, rows in groups():
        if want and name not in want:
            continue
        print(f"{name}: cell/face = step+stage of first negative raw depth, that depth / depth before the step, mass added in 30 more steps")
        for r in rows:
            line(*r)
