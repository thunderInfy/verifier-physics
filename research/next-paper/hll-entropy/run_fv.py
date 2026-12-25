"""Part D: first-order finite volume, forward Euler, one jump, 200 cells, gamma 1.4.

Per step q = min over cells of s_new / min(s over the three old cells).
Rule fixed before any run:
  MATTERS   q < 0.99 at CFL 0.9 or 0.5 in some step after the first.
  GONE      q >= 1 - 1e-10 at CFL 0.9 and 0.5 at every step.
  UNDECIDED anything else.
Also fixed beforehand: a step that makes density or pressure <= 0 counts as q < 0 at that step and ends the run.
CFL = dt/dx * largest |sL|, |sR| used at any face, recomputed every step. The Courant number in exact Riemann
speeds is the largest over the run. Steps: 90/CFL (transmissive ends). Where the estimate gives sR <= sL
(possible for OWN and PVRS) the code does what the usual if-chain does: sL >= 0 takes FL, else sR <= 0 takes FR.
Usage: uv run python run_fv.py
"""
import numpy as np

G = 1.4
N = 200
EST = ("OWN", "DAVIS", "EINFELDT", "PVRS", "PVRS+MIN")


def data():
    """name -> (rhoL, uL, pL, rhoR, uR, pR), gamma = 7/5; exact_examples.py explains the states."""
    a = {"A HLLC-DAVIS, contact at rest": (1, 61 / 140, 5 / 7, 5, 117 / 140, 7.)}
    r1, u1, p1, r2, u2, p2 = a["A HLLC-DAVIS, contact at rest"]
    lo = min(u1 - 1, u2 - 1.4)
    hi = max(u1 + 1, u2 + 1.4)
    c = (lo + hi) / 2
    a["B same, frame |sL|=sR"] = (r1, u1 - c, p1, r2, u2 - c, p2)
    a["C HLL-PVRS symmetric"] = (1, 26 / 25, 5 / 7, 1, -313 / 300, 5 / 7)
    a["D HLL-PVRS rhoR=5/2"] = (1, 49 / 20, 5 / 7, 5 / 2, -31 / 20, 18 / 7)
    a["E collision u=+-2"] = (1, 2., 1, 1, -2., 1)
    return a


def speeds(est, r, u, p):
    rl, ul, pl, rr, ur, pr = r[:-1], u[:-1], p[:-1], r[1:], u[1:], p[1:]
    al, ar = np.sqrt(G * pl / rl), np.sqrt(G * pr / rr)
    if est == "OWN":
        return ul - al, ur + ar
    if est == "DAVIS":
        return np.minimum(ul - al, ur - ar), np.maximum(ul + al, ur + ar)
    if est == "EINFELDT":
        wl, wr = np.sqrt(rl), np.sqrt(rr)
        ub = (wl * ul + wr * ur) / (wl + wr)
        H = lambda r_, u_, p_: G / (G - 1) * p_ / r_ + u_ * u_ / 2
        h = (wl * H(rl, ul, pl) + wr * H(rr, ur, pr)) / (wl + wr)
        ab = np.sqrt((G - 1) * (h - ub * ub / 2))
        return np.minimum(ul - al, ub - ab), np.maximum(ur + ar, ub + ab)
    ps = np.maximum(0, (pl + pr) / 2 - (ur - ul) * (rl + rr) * (al + ar) / 8)
    q = lambda pk: np.sqrt(1 + (G + 1) / (2 * G) * np.maximum(ps / pk - 1, 0))
    sl, sr = ul - al * q(pl), ur + ar * q(pr)
    if est == "PVRS":
        return sl, sr
    return np.minimum(sl, ur - ar * q(pr)), np.maximum(sr, ul + al * q(pl))


def exact_speeds(r, u, p):
    """Outermost speeds of the exact Riemann solution (shock speed or rarefaction head) at every face."""
    al, ar = np.sqrt(G * p[:-1] / r[:-1]), np.sqrt(G * p[1:] / r[1:])

    def f(ps, rk, pk, ak):
        A, B = 2 / (G + 1) / rk, (G - 1) / (G + 1) * pk
        return np.where(ps > pk, (ps - pk) * np.sqrt(A / (ps + B)),
                        2 * ak / (G - 1) * ((ps / pk)**((G - 1) / (2 * G)) - 1))
    lo, hi = np.full(al.shape, -700.), np.full(al.shape, 50.)          # bisection on log p*
    for _ in range(50):
        mid = (lo + hi) / 2
        ps = np.exp(mid)
        up = f(ps, r[:-1], p[:-1], al) + f(ps, r[1:], p[1:], ar) + u[1:] - u[:-1] > 0
        lo, hi = np.where(up, lo, mid), np.where(up, mid, hi)
    ps = np.exp(hi)
    q = lambda pk: np.sqrt(1 + (G + 1) / (2 * G) * np.maximum(ps / pk - 1, 0))
    return u[:-1] - al * q(p[:-1]), u[1:] + ar * q(p[1:])


def cons(r, u, p):
    return np.array([r, r * u, p / (G - 1) + r * u * u / 2])


def flux(r, u, p):
    return np.array([r * u, r * u * u + p, u * (p * G / (G - 1) + r * u * u / 2)])


def face_flux(solver, r, u, p, sl, sr):
    U, F = cons(r, u, p), flux(r, u, p)
    UL, UR, FL, FR = U[:, :-1], U[:, 1:], F[:, :-1], F[:, 1:]
    with np.errstate(all="ignore"):
        if solver == "HLL":
            mid = (sr * FL - sl * FR + sl * sr * (UR - UL)) / (sr - sl)
        else:
            ml, mr = r[:-1] * (sl - u[:-1]), r[1:] * (sr - u[1:])
            sm = (p[1:] - p[:-1] + ml * u[:-1] - mr * u[1:]) / (ml - mr)

            def star(W, V, s, m, k):
                rk, uk, pk = r[k], u[k], p[k]
                ps = pk + m * (sm - uk)
                rs = m / (s - sm)
                E = ((s - uk) * W[2] - pk * uk + ps * sm) / (s - sm)
                return V + s * (np.array([rs, rs * sm, E]) - W)
            a, b = slice(None, -1), slice(1, None)
            mid = np.where(sm >= 0, star(UL, FL, sl, ml, a), star(UR, FR, sr, mr, b))
    return np.where(sl >= 0, FL, np.where(sr <= 0, FR, mid))


def run(solver, est, W, cfl):
    rl, ul, pl, rr, ur, pr = W
    left = np.arange(N + 2) < N // 2 + 1
    r, u, p = (np.where(left, a, b).astype(float) for a, b in ((rl, rr), (ul, ur), (pl, pr)))
    first, later, at, cex, crossed = np.inf, np.inf, 0, 0., 0
    for k in range(1, int(round(90 / cfl)) + 1):
        sl, sr = speeds(est, r, u, p)
        crossed += int(np.any(sr <= sl))
        lam = cfl / max(np.abs(sl).max(), np.abs(sr).max())
        el, er = exact_speeds(r, u, p)
        cex = max(cex, lam * max(np.abs(el).max(), np.abs(er).max()))
        f = face_flux(solver, r, u, p, sl, sr)
        U = cons(r, u, p)[:, 1:-1] - lam * (f[:, 1:] - f[:, :-1])
        s = p / r**G
        old = np.minimum(np.minimum(s[:-2], s[1:-1]), s[2:])
        rn, un = U[0], U[1] / U[0]
        pn = (G - 1) * (U[2] - U[1]**2 / U[0] / 2)
        if not (np.isfinite(U).all() and rn.min() > 0 and pn.min() > 0):
            return (-1., later, 1, cex, crossed, k) if k == 1 else (first, -1., k, cex, crossed, k)
        q = (pn / rn**G / old).min()
        if k == 1:
            first = q
        elif q < later:
            later, at = q, k
        r, u, p = (np.concatenate(([v[0]], v, [v[-1]])) for v in (rn, un, pn))
    return first, later, at, cex, crossed, 0


def main():
    verdict = {}
    for name, W in data().items():
        print(f"\n{name}: L={tuple(round(v, 5) for v in W[:3])} R={tuple(round(v, 5) for v in W[3:])}")
        print("  solver est       | per CFL 1, 0.9, 0.5:  q step 1 / min q later (step) / exact-speed CFL")
        for solver in ("HLL", "HLLC"):
            for est in EST:
                res = [run(solver, est, W, c) for c in (1., .9, .5)]
                cells = []
                for a, b, k, cex, crossed, neg in res:
                    cells.append(f"{a:.6f} / {b:.6f} ({k:3d}) / {cex:.3f}" + (f" NEG@{neg}" if neg else "")
                                 + (f" X{crossed}" if crossed else ""))
                low = res[1:]
                if min(b for _, b, *_ in low) < .99:
                    v = "MATTERS"
                elif min(min(a, b) for a, b, *_ in low) >= 1 - 1e-10:
                    v = "GONE"
                else:
                    v = "UNDECIDED"
                verdict[solver, est, name[0]] = v
                print(f"  {solver:4} {est:9} | " + " | ".join(cells) + f" | {v}")
    print("\nNEG@k: density or pressure <= 0 at step k, run ended (q printed as -1). Xn: n steps with sR <= sL at a face.")
    print("\nverdict           " + "".join(f"{n[0]:>11}" for n in data()))
    for solver in ("HLL", "HLLC"):
        for est in EST:
            print(f"  {solver:4} {est:9}  " + "".join(f"{verdict[solver, est, n[0]]:>11}" for n in data()))


if __name__ == "__main__":
    main()
