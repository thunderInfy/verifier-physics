"""What does dt from the face states buy on the notch?  Our own plain scheme, floating point, no guards.

    uv run --no-project --with numpy python stall.py

Forward Euler, minmod slopes, HLL with Davis speeds, g = 1, dx = 1, 81 cells, notch M = 16 (middle depth 1).
"cons": slopes of (h, hu).  "prim": slopes of (h, u).  dt from cells or from faces, nu = 0.45.
The second part (M = 16, F = 1) varies nu and prints when the run stalls.
"""
import numpy as np

I = np.arange(81) - 40


def mm(w):
    a, b, s = np.diff(w)[:-1], np.diff(w)[1:], np.zeros_like(w)
    s[1:-1] = np.where(a * b > 0, np.sign(a) * np.minimum(abs(a), abs(b)), 0)
    return s


def step(h, q, slopes, rule, nu):
    u, sh = q / h, mm(h)
    hf = [h + e * sh / 2 for e in (-1, 1)]
    if slopes == "cons":
        sq = mm(q)
        uf = [(q + e * sq / 2) / hh for e, hh in zip((-1, 1), hf)]
    else:
        su = mm(u)
        uf = [u + e * su / 2 for e in (-1, 1)]
    a = max((abs(x) + np.sqrt(y)).max() for x, y in ([(u, h)] if rule == "cell" else zip(uf, hf)))
    hl, ul, hr, ur = hf[1][:-1], uf[1][:-1], hf[0][1:], uf[0][1:]
    sl, sr = np.minimum(ul - hl ** .5, ur - hr ** .5), np.maximum(ul + hl ** .5, ur + hr ** .5)
    sl, sr = np.minimum(sl, 0), np.maximum(sr, 0)
    fl = lambda h, u: np.array([h * u, h * u * u + h * h / 2])
    f = (sr * fl(hl, ul) - sl * fl(hr, ur) + sl * sr * np.array([hr - hl, hr * ur - hl * ul])) / (sr - sl)
    dt = nu / a
    h, q = h.copy(), q.copy()
    h[1:-1] -= dt * np.diff(f[0])
    q[1:-1] -= dt * np.diff(f[1])
    return h, q, dt


for F in (1.0, 2.0):
    for slopes, rule in (("cons", "cell"), ("cons", "face"), ("prim", "cell"), ("prim", "face")):
        h = np.where(I == 0, 1.0, 16.0)
        q, t, note = h * np.sign(I) * F * 4, 0.0, "no failure"
        ref = 0.45 / (4 * (1 + F))              # first step of the cell rule
        log = []
        for k in range(1, 61):
            h, q, dt = step(h, q, slopes, rule, 0.45)
            t += dt
            if k in (1, 2, 3, 5, 10, 20, 60):
                log.append(f"{k}: {h[40]:.2g} at t/dt_cell {t / ref:.3g}")
            if not h.min() > 0:
                note = f"depth {h.min():.3g} at step {k}"
                break
        print(f"F {F:g}, slopes {slopes}, dt from {rule}: {note}; middle depth by step  " + ", ".join(log))
    print(f"   time at which the semi-discrete middle depth 1 - M^1.5 F t reaches 0: t/dt_cell = {1 / (64 * F) / ref:.4g}")

# Is the stall a matter of nu?  M = 16, F = 1; times in units g = dx = 1.
print("\nM = 16, F = 1: slopes of (h, hu), dt from faces, until the middle depth is below 1e-100 (at most 100000 steps)")
print(f"   constant face discharge would empty the middle cell at 1/(M r) = 1/64 = {1 / 64:.6f}")
NUS, END = (0.01, 0.05, 0.25, 0.45), 1.0


def notch():
    h = np.where(I == 0, 1.0, 16.0)
    return h, h * np.sign(I) * 4, 0.0


for nu in NUS:
    h, q, t = notch()
    k, out = 0, []                              # out: (middle depth, net outflow of the middle cell)
    while h[40] >= 1e-100 and h.min() > 0 and k < 100000:
        old = h[40]
        h, q, dt = step(h, q, "cons", "face", nu)
        out.append((old, (old - h[40]) / dt))
        t, k = t + dt, k + 1
    at = lambda d: next(f for x, f in out if x <= d)
    end = "stalls" if 0 < h[40] < 1e-100 else "NO STALL"
    print(f"   nu {nu:<4}: {end} at t = {t:.5f} (step {k}, middle depth {h[40]:.1e}, smallest depth elsewhere "
          f"{np.delete(h, 40).min():.3g}); net outflow {out[0][1]:.4g} at the start, {at(0.1):.4g} once depth <= 0.1, "
          f"{at(1e-3):.4g} once <= 1e-3, never below {min(f for _, f in out):.4g}")

print(f"M = 16, F = 1: slopes of (h, u), run to t = {END:g}, {64 * END:g} times 1/64 (at most 100000 steps)")
for rule in ("face", "cell"):
    for nu in NUS:
        h, q, t = notch()
        k, low = 0, h.min()
        while t < END and low > 0 and k < 100000:
            h, q, dt = step(h, q, "prim", rule, nu)
            t, k, low = t + dt, k + 1, min(low, h.min())
        print(f"   dt from {rule}, nu {nu:<4}: {'reaches the end' if t >= END and low > 0 else 'DOES NOT REACH THE END'}"
              f", t = {t:.4f} after {k} steps; smallest depth on the way {low:.3g}")
