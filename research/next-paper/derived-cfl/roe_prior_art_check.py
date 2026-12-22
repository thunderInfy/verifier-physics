"""Numbers quoted in ROE_PRIOR_ART.md: intermediate states against cell averages.

Floating point, no proof. Run: uv run --with numpy python <this file>
Plain Roe schemes, no entropy fix, first order, state CFL = lam * max(|u| + c).
"""
import numpy as np


def roe_sw(L, R, g=1.0):
    """Shallow water Roe flux and the linearised middle depth."""
    (hl, ml), (hr, mr) = L, R
    ul, ur = ml / hl, mr / hr
    a, b = hl ** 0.5, hr ** 0.5
    u, c = (a * ul + b * ur) / (a + b), (g * (hl + hr) / 2) ** 0.5
    dh, dm = hr - hl, mr - ml
    a1 = ((u + c) * dh - dm) / (2 * c)
    a2 = (dm - (u - c) * dh) / (2 * c)
    fl = np.array([ml, ml * ul + g * hl * hl / 2])
    fr = np.array([mr, mr * ur + g * hr * hr / 2])
    d = abs(u - c) * a1 * np.array([1, u - c]) + abs(u + c) * a2 * np.array([1, u + c])
    return (fl + fr - d) / 2, hl + a1


def roe_euler(L, R, gam):
    """1D Euler Roe flux through the eigenvectors of the Roe matrix."""
    def prim(w):
        u = w[1] / w[0]
        p = (gam - 1) * (w[2] - w[1] * u / 2)
        return u, p, (w[2] + p) / w[0]
    (ul, pl, Hl), (ur, pr, Hr) = prim(L), prim(R)
    a, b = L[0] ** 0.5, R[0] ** 0.5
    u, H = (a * ul + b * ur) / (a + b), (a * Hl + b * Hr) / (a + b)
    c = ((gam - 1) * (H - u * u / 2)) ** 0.5
    V = np.array([[1, 1, 1], [u - c, u, u + c], [H - u * c, u * u / 2, H + u * c]])
    al = np.linalg.solve(V, R - L)
    lam = np.abs([u - c, u, u + c])
    fl = np.array([L[1], L[1] * ul + pl, ul * (L[2] + pl)])
    fr = np.array([R[1], R[1] * ur + pr, ur * (R[2] + pr)])
    return (fl + fr - V @ (lam * al)) / 2, L + al[0] * V[:, 0]


def march(w, flux, speed, cfl, steps, bad):
    """Riemann data on a line; stop at the first step with a bad cell."""
    for n in range(1, steps + 1):
        lam = cfl / max(speed(x) for x in w)
        f = np.array([flux(w[i], w[i + 1])[0] for i in range(len(w) - 1)])
        w = w.copy()
        w[1:-1] -= lam * (f[1:] - f[:-1])
        if any(bad(x) for x in w):
            return n, w
    return None, w


def speed_ratio(n=1_000_000):
    """Largest (|u_roe| + c) / S over random pairs; the note proves it is at most 1."""
    r = np.random.default_rng(0)
    a, b = np.exp(r.uniform(-5, 5, (2, n)))          # sqrt(g h) left and right
    v, w = r.normal(size=(2, n)) * np.exp(r.uniform(-5, 5, (2, n)))
    S = np.maximum(abs(v) + a, abs(w) + b)
    return ((abs(a * v + b * w) / (a + b) + ((a * a + b * b) / 2) ** 0.5) / S).max()


def main():
    print(f"largest Roe speed / S on random pairs: {speed_ratio():.6f}")
    for Fr in (1.5, 1.9):
        L, R = np.array([1.0, -Fr]), np.array([1.0, Fr])
        f0, mid = roe_sw(L, R)
        f1, _ = roe_sw(R, R)
        line = [f"{cfl}: {1 - cfl / (Fr + 1) * (f1[0] - f0[0]):.4f}" for cfl in (0.5, 0.8325, 1.0)]
        print(f"shallow water h=1 g=1 u=-+{Fr}: Roe middle depth {mid:.4f}; new depth at CFL", ", ".join(line))
        w = np.array([L] * 60 + [R] * 60)
        n, v = march(w, roe_sw, lambda x: abs(x[1] / x[0]) + x[0] ** 0.5, 0.5, 40, lambda x: not x[0] > 0)
        print(f"  40 steps at CFL 0.5: first nonpositive depth at step {n}, min depth {np.nanmin(v[:, 0]):.2e}")

    gam = 1.4
    L, R = np.array([1.0, -2.0, 3.0]), np.array([1.0, 2.0, 3.0])
    eint = lambda x: x[2] - x[1] ** 2 / (2 * x[0])
    c = lambda x: (gam * (gam - 1) * eint(x) / x[0]) ** 0.5
    _, mid = roe_euler(L, R, gam)
    w = np.array([L] * 10 + [R] * 10)
    n, v = march(w, lambda a, b: roe_euler(a, b, gam), lambda x: abs(x[1] / x[0]) + c(x), 0.5, 5,
                 lambda x: not (x[0] > 0 and eint(x) > 0))
    print(f"Euler 1-2-0-3 gamma={gam} CFL 0.5: Roe middle density {mid[0]:.4f}; first bad step {n}, "
          f"there min density {v[:, 0].min():.4f}, min internal energy density {min(map(eint, v)):.4f}")


if __name__ == "__main__":
    main()
