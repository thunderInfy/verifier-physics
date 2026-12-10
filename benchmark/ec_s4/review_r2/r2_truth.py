"""Ground truth for a flux tree, independent of the reader: the Tadmor residual (v_R - v_L) . F - (psi_R - psi_L) and
the consistency residual F(u, u) - f(u), evaluated from the TREE at seeded random admissible states, with exact
rationals where the formula is rational and mpmath at 60 digits where it has log, sqrt or a log mean.

Entropy pairs (prereg section M3):
  Burgers      U = u^2/2, v = u, psi_n = n1 u^3/6, f_n = n1 u^2/2
  Euler        s = ln p - gamma ln rho, U = -rho s/(gamma - 1), v = ((gamma - s)/(gamma - 1) - rho|w|^2/(2p),
               rho w/p, -rho/p), psi_n = rho w.n, f_n = (rho w.n, rho w w.n + p n, (E + p) w.n),
               E = p/(gamma - 1) + rho|w|^2/2
  Shallow water (flat bottom)  U = h|w|^2/2 + g h^2/2, v = (g h - |w|^2/2, w), psi_n = g h^2 w.n/2,
               f_n = (h w.n, h w w.n + g h^2 n/2)

Label: 'not EC' if any residual exceeds 1e-30 in magnitude; 'EC' if every residual is below 1e-40; otherwise
'undecided'. 'error' if Julia would raise evaluating the text (JuliaError). Points where the formula is undefined
(Undefined) are skipped and counted; if every point is undefined the label is 'undecided'.
"""
from __future__ import annotations

import random
from fractions import Fraction

import mpmath

from r2_tree import DPS, JuliaError, Undefined, _mpf, eval_flux, n_add, n_div, n_log, n_mul, n_sub

N_POINTS = 24
SEED = 7243
NOT_EC = mpmath.mpf("1e-30")
EC_BELOW = mpmath.mpf("1e-40")

SYSTEMS = {"burgers": ("burgers", 1), "euler1d": ("euler", 1), "euler2d": ("euler", 2),
           "swe1d": ("swe", 1), "swe2d": ("swe", 2), "euler3d": ("euler", 3)}


def _rpos(rng):
    return Fraction(rng.randint(1, 400), rng.randint(1, 61))


def _rsig(rng):
    return Fraction(rng.randint(-400, 400), rng.randint(1, 61))


def points(system, direction, n=N_POINTS, seed=SEED):
    """Random admissible states; drawn from a distribution unrelated to the reader's witness grid."""
    kind, d = SYSTEMS[system]
    rng = random.Random(seed)
    pts = []
    for _ in range(n):
        p = {}
        for s in ("ll", "rr"):
            if kind == "euler":
                p[f"rho_{s}"] = _rpos(rng)
                p[f"p_{s}"] = _rpos(rng)
            if kind == "swe":
                p[f"h_{s}"] = _rpos(rng)
            if kind in ("euler", "swe"):
                for i in range(1, d + 1):
                    p[f"v{i}_{s}"] = _rsig(rng)
            if kind == "burgers":
                p[f"ue_{s}"] = _rsig(rng)
        p["$gamma"] = 1 + Fraction(rng.randint(1, 300), rng.randint(1, 97))
        p["$g"] = _rpos(rng)
        while True:
            ns = [_rsig(rng) for _ in range(d)]
            if any(ns):
                break
        for i, v in enumerate(ns, 1):
            p[f"$n{i}"] = v
        pts.append(p)
    return pts


def _side(p, s, kind, d):
    if kind == "euler":
        return {"rho": p[f"rho_{s}"], "p": p[f"p_{s}"], "w": [p[f"v{i}_{s}"] for i in range(1, d + 1)]}
    if kind == "swe":
        return {"h": p[f"h_{s}"], "w": [p[f"v{i}_{s}"] for i in range(1, d + 1)]}
    return {"u": p[f"ue_{s}"]}


def _dot(x, y):
    r = Fraction(0)
    for a, b in zip(x, y):
        r = n_add(r, n_mul(a, b))
    return r


def phys_flux(kind, st, gamma, g, n):
    if kind == "euler":
        rho, w, p = st["rho"], st["w"], st["p"]
        wn = _dot(w, n)
        E = n_add(n_div(p, gamma - 1), n_mul(Fraction(1, 2), n_mul(rho, _dot(w, w))))
        return ([n_mul(rho, wn)] + [n_add(n_mul(n_mul(rho, wi), wn), n_mul(p, ni)) for wi, ni in zip(w, n)]
                + [n_mul(n_add(E, p), wn)])
    if kind == "swe":
        h, w = st["h"], st["w"]
        wn = _dot(w, n)
        q = n_mul(Fraction(1, 2), n_mul(g, n_mul(h, h)))
        return [n_mul(h, wn)] + [n_add(n_mul(n_mul(h, wi), wn), n_mul(q, ni)) for wi, ni in zip(w, n)]
    u = st["u"]
    return [n_mul(n[0], n_mul(Fraction(1, 2), n_mul(u, u)))]


def entropy_vars(kind, st, gamma, g):
    if kind == "euler":
        rho, w, p = st["rho"], st["w"], st["p"]
        s = n_sub(n_log(p), n_mul(gamma, n_log(rho)))
        v1 = n_sub(n_div(n_sub(gamma, s), gamma - 1), n_div(n_mul(rho, _dot(w, w)), n_mul(Fraction(2), p)))
        return [v1] + [n_div(n_mul(rho, wi), p) for wi in w] + [n_div(-rho, p)]
    if kind == "swe":
        h, w = st["h"], st["w"]
        return [n_sub(n_mul(g, h), n_mul(Fraction(1, 2), _dot(w, w)))] + list(w)
    return [st["u"]]


def potential(kind, st, g, n):
    if kind == "euler":
        return n_mul(st["rho"], _dot(st["w"], n))
    if kind == "swe":
        h = st["h"]
        return n_mul(n_mul(Fraction(1, 2), n_mul(g, n_mul(h, h))), _dot(st["w"], n))
    u = st["u"]
    return n_mul(n[0], n_mul(Fraction(1, 6), n_mul(u, n_mul(u, u))))


def residuals_at(flux, p):
    """[(check, direction, component, value)] at one point."""
    kind, d = SYSTEMS[flux["system"]]
    gamma, g = p["$gamma"], p["$g"]
    out = []
    dirs = list(flux["branches"])
    for o in dirs:
        n = [p[f"$n{i}"] for i in range(1, d + 1)] if o == "n" else [Fraction(int(i == o)) for i in range(1, d + 1)]
        # consistency: R atoms set to the L atoms
        pc = dict(p)
        for k in list(p):
            if k.endswith("_rr"):
                pc[k] = p[k[:-3] + "_ll"]
        stL = _side(p, "ll", kind, d)
        Fc = eval_flux(flux, pc, o)
        f = phys_flux(kind, stL, gamma, g, n)
        if len(Fc) != len(f):
            raise JuliaError(f"flux has {len(Fc)} components, system {len(f)}")
        for k, (a, b) in enumerate(zip(Fc, f), 1):
            out.append(("consistency", o, k, n_sub(a, b)))
        stR = _side(p, "rr", kind, d)
        F = eval_flux(flux, p, o)
        vL, vR = entropy_vars(kind, stL, gamma, g), entropy_vars(kind, stR, gamma, g)
        acc = Fraction(0)
        for a, b, Fk in zip(vL, vR, F):
            acc = n_add(acc, n_mul(n_sub(b, a), Fk))
        out.append(("tadmor", o, None, n_sub(acc, n_sub(potential(kind, stR, g, n), potential(kind, stL, g, n)))))
    return out


def label(flux, n=N_POINTS, seed=SEED):
    """{'label': 'EC'|'not EC'|'undecided'|'error', 'max': str, 'undefined': k, 'consistent': bool|None,
    'tadmor': bool|None, 'why': str}."""
    with mpmath.workdps(DPS):
        mx_c = mpmath.mpf(0)
        mx_t = mpmath.mpf(0)
        undefined = 0
        used = 0
        for p in points(flux["system"], flux["direction"], n, seed):
            try:
                rs = residuals_at(flux, p)
            except Undefined:
                undefined += 1
                continue
            except JuliaError as e:
                return {"label": "error", "max": None, "undefined": undefined, "consistent": None,
                        "tadmor": None, "why": str(e)}
            used += 1
            for check, _o, _k, v in rs:
                a = abs(_mpf(v))
                if check == "consistency":
                    mx_c = max(mx_c, a)
                else:
                    mx_t = max(mx_t, a)
        if used == 0:
            return {"label": "undecided", "max": None, "undefined": undefined, "consistent": None,
                    "tadmor": None, "why": "undefined at every point"}
        mx = max(mx_c, mx_t)
        cons = None if EC_BELOW <= mx_c <= NOT_EC else mx_c < EC_BELOW
        tad = None if EC_BELOW <= mx_t <= NOT_EC else mx_t < EC_BELOW
        if mx > NOT_EC:
            lab = "not EC"
        elif mx < EC_BELOW:
            lab = "EC"
        else:
            lab = "undecided"
        return {"label": lab, "max": mpmath.nstr(mx, 5), "undefined": undefined, "consistent": cons,
                "tadmor": tad, "why": ""}
