"""Run centpy 0.1 (PyPI, MIT) UNMODIFIED on the failing data.

    uv run --no-project --with centpy==0.1 --with numpy==2.5.5 python run_centpy.py

centpy is a solver for any 1D system: the user passes flux, spectral radius, data and boundary
conditions, as in its own Euler example.  Slopes are on the conserved vector (solver1d.py:90-99),
dt is dx cfl / max spectral radius of the CELL AVERAGES (solver1d.py:185-188), default cfl 0.9.
The control overrides set_dt alone, from outside, so that it takes the speeds of the face states.
Nothing is clipped anywhere in the package, so a negative depth is seen as it is.
"""
import warnings
import numpy as np
import centpy

warnings.filterwarnings("ignore")
G, GAMMA, N = 9.81, 1.4, 60


class Swe(centpy.Equation1d):
    name = "shallow water"

    def __init__(self, pars, data):
        self.data = data
        super().__init__(pars)

    def initial_data(self):
        h, u, _ = self.data(self.x)
        return np.stack([h, h * u], axis=1)

    def boundary_conditions(self, u):
        u[:2] = u[2]
        u[-2:] = u[-3]

    def flux_x(self, u):
        h, q = u[:, 0], u[:, 1]
        return np.stack([q, q * q / h + G * h * h / 2], axis=1)

    def spectral_radius_x(self, u):
        return np.abs(u[:, 1] / u[:, 0]) + np.sqrt(G * u[:, 0])


class Euler(Swe):
    name = "Euler, gamma 1.4"

    def initial_data(self):
        r, u, p = self.data(self.x)
        return np.stack([r, r * u, p / (GAMMA - 1) + r * u * u / 2], axis=1)

    def _p(self, u):
        return (GAMMA - 1) * (u[:, 2] - u[:, 1] ** 2 / u[:, 0] / 2)

    def flux_x(self, u):
        p, v = self._p(u), u[:, 1] / u[:, 0]
        return np.stack([u[:, 1], u[:, 1] * v + p, (u[:, 2] + p) * v], axis=1)

    def spectral_radius_x(self, u):
        return np.abs(u[:, 1] / u[:, 0]) + np.sqrt(GAMMA * self._p(u) / u[:, 0])


def notch(M, F, kind, isobaric=True):
    """Outer cells depth (density) M, Froude (Mach) F, diverging; one middle cell of 1 at rest.

    Euler pressure: 1 everywhere (isobaric), or rho^gamma (uniform entropy, the shallow water analogue).
    """
    def data(x):
        i = np.arange(len(x)) - (len(x) // 2)
        h = np.where(i == 0, 1.0, float(M))
        if kind is Swe:
            return h, np.sign(i) * F * np.sqrt(G * M), None
        p = np.ones_like(h) if isobaric else h ** GAMMA
        return h, np.sign(i) * F * np.sqrt(GAMMA * p[0] / M), p
    return data


def run(kind, scheme, data, cfl=None, steps=1, face_dt=False, cells=N):
    """Step the package's own solver.  Returns a dict: bad step (or None), why, smallest values."""
    kw = {} if cfl is None else {"cfl": cfl}
    pars = centpy.Pars1d(x_init=0.0, x_final=1.0, t_final=1.0, dt_out=1.0, J=cells + 1, scheme=scheme, **kw)
    s = centpy.Solver1d(kind(pars, data))
    out = {"bad": None, "why": "ok", "low": np.inf, "stage1": None, "where": None, "face_p": None}
    if face_dt:
        def set_dt():
            s.boundary_conditions(s.u)
            E, W = s.reconstruction_sd2(s.u)
            return s.dx * s.cfl / max(s.spectral_radius_x(E).max(), s.spectral_radius_x(W).max())
        s.set_dt = set_dt
    c_flux = s.c_flux

    def record(E, W):                        # read-only: the first stage of the first step
        c = c_flux(E, W)
        if out["stage1"] is None:
            h = s.u[2:-2, 0] + c[:, 0]
            out["stage1"] = float(np.nanmin(h)) if np.isfinite(h).any() else float("nan")
            j = int(np.nanargmin(h)) + 2 - len(s.u) // 2 if np.isfinite(h).any() else None
            out["where"] = {None: "all nan", 0: "middle", 1: "neighbour", -1: "neighbour"}.get(j, f"cell {j}")
            if kind is Euler:
                out["face_p"] = float(min(s._p_(E).min(), s._p_(W).min()))
        return c
    if kind is Euler:
        s._p_ = lambda u: (GAMMA - 1) * (u[:, 2] - u[:, 1] ** 2 / u[:, 0] / 2)
    s.c_flux = record
    for k in range(1, steps + 1):
        s.dt = s.set_dt()
        s.u = s.step(s.u)
        h = s.u[2:-2, 0]
        if np.isfinite(h).any():
            out["low"] = min(out["low"], float(np.nanmin(h)))
        if not np.isfinite(s.u).all() or h.min() <= 0:
            out["bad"], out["why"] = k, "negative" if out["low"] <= 0 else "nan"
            break
    return out


def threshold(kind, scheme, F, key, top=400.0, **kw):
    """Smallest M (scan up by 2%, then bisect) that fails; key 'stage1' (first-stage depth) or 'bad'."""
    def bad(M):
        o = run(kind, scheme, notch(M, F, kind), **kw)
        return o["bad"] is not None if key == "bad" else o["stage1"] is not None and not o["stage1"] > 0
    M = 1.02
    while not bad(M):
        M *= 1.02
        if M > top:
            return f"none to {top:g}"
    if M == 1.02:
        return "<=1.02"
    lo, hi = M / 1.02, M
    for _ in range(20):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if bad(mid) else (mid, hi)
    return f"{hi:.2f}"


def show(label, o):
    st = "-" if o["stage1"] is None else f"{o['stage1']:.4g} ({o['where']})"
    fp = "" if o["face_p"] is None else f", smallest face pressure {o['face_p']:.4g}"
    print(f"  {label}: first stage {st}{fp}; run: {o['why']}, bad step {o['bad']}, smallest finite {o['low']:.4g}")


if __name__ == "__main__":
    d = centpy.Pars1d()
    print(f"centpy 0.1: default cfl {d.cfl}, default scheme {d.scheme}")
    for M in (16, 10):
        print(f"\nshallow water, M = {M}, F = 1, one step")
        for scheme in ("sd3", "sd2", "fd2"):
            for cfl in (None, 0.75, 0.45):
                show(f"{scheme} cfl {cfl or 'default'}", run(Swe, scheme, notch(M, 1, Swe), cfl))
        for cfl in (None, 0.45):
            show(f"control sd2, face-speed dt, cfl {cfl or 'default'}, 200 steps",
                 run(Swe, "sd2", notch(M, 1, Swe), cfl, 200, True))
    print("\nshallow water, smallest failing M: first-stage depth <= 0 | one full step bad | bad within 20 steps")
    for F in (0.5, 0.75, 1, 2, 20):
        for scheme in ("sd3", "sd2", "fd2"):
            t = [threshold(Swe, scheme, F, "stage1"), threshold(Swe, scheme, F, "bad"),
                 threshold(Swe, scheme, F, "bad", steps=20)]
            print(f"  F = {F}, {scheme}: " + " | ".join(t))
    print("same at cfl 0.45 | control sd2 with face-speed dt within 20 steps, cfl 0.9 | cfl 0.45")
    for F in (0.75, 1, 2):
        for scheme in ("sd3", "sd2"):
            print(f"  F = {F}, {scheme}: " + " | ".join(
                [threshold(Swe, scheme, F, "stage1", cfl=0.45), threshold(Swe, scheme, F, "bad", cfl=0.45),
                 threshold(Swe, scheme, F, "bad", steps=20, cfl=0.45)]
                + [threshold(Swe, "sd2", F, "bad", steps=20, cfl=c, face_dt=True) for c in (0.9, 0.45) if scheme == "sd2"]))
    for iso in (True, False):
        print("\nEuler, p =", "1 everywhere" if iso else "rho^gamma", "F = 1, one step")
        for M in (10, 14):
            for scheme in ("sd3", "sd2"):
                show(f"M {M} {scheme} cfl default", run(Euler, scheme, notch(M, 1, Euler, iso)))
            show(f"M {M} control sd2 face-speed dt, cfl 0.45, 200 steps",
                 run(Euler, "sd2", notch(M, 1, Euler, iso), 0.45, 200, True))
    print("\nEuler isobaric, sd2, F = 1, smallest M that fails in one step | in 20 steps")
    for cfl in (0.9, 0.75, 0.45):
        for rule in (False, True):
            print(f"  cfl {cfl}, dt from {'faces' if rule else 'cells'}:",
                  " | ".join(threshold(Euler, "sd2", 1, "bad", top=14.0, cfl=cfl, face_dt=rule, steps=n) for n in (1, 20)))
    print("\nshallow water, uniform depth 1, u = -F c / one cell at rest / +F c, 100 steps, sd2")
    for F in (1, 1.6, 2.5):
        def data(x, F=F):
            i = np.arange(len(x)) - len(x) // 2
            return np.ones(len(x)), np.sign(i) * F * np.sqrt(G), None
        for cfl in (0.9, 0.45):
            for rule in (False, True):
                show(f"F {F} cfl {cfl} dt from {'faces' if rule else 'cells'}", run(Swe, "sd2", data, cfl, 100, rule, 200))
