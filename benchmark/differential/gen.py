"""The generator of the full run (PREREG_FULL.md fixes it; this file is that page's executable half).

    uv run python benchmark/differential/gen.py          # prints the counts per kind and the predicted share

`cases(seed)` is deterministic from the seed: candidate pools are enumerated in a fixed order and sampled with
`random.Random(seed)`. Every case carries its axes, whether a coefficient was moved off its classical value
(`perturbed`), and `expected`: what the sentence should give by a hand derivation written in PREREG_FULL.md
(section 3), or None where we derived nothing. `expected` is a prediction made before the run; it is reported
next to the solvers and never enters the comparison with the checker.

The predictions for linear three-point schemes use the coefficients c_-1, c_0, c_1 of the update as polynomials of
degree <= 2 in nu = a*lam, written down by hand for each family below, NOT computed from the spec text: a
mismatch between the two is a fault of this file and shows as a prediction the solvers contradict.

No spec is stored in a committed file: the specs are rebuilt from the seed (tests of the repository scan every
committed JSON file for emptied ranges and zero denominators, and the emptying cases have them on purpose)."""

from __future__ import annotations

import json
import random
from fractions import Fraction as Q

SEED = 20261201
K = (Q(99, 100), Q(1), Q(101, 100))                   # range ends: bound x (1 - 1/100), bound, bound x (1 + 1/100)
SPEEDS = (Q(-1), Q(2), Q(1, 3))
PERTURBED_SHARE = Q(2, 5)
# cases per kind (and sentence); the emptying spellings are counted apart
N = {("consistent", ""): 40, ("positive_under_cfl", ""): 80, ("local_max_principle_under_cfl", ""): 70,
     ("tvd_under_cfl", "harten_upwind"): 40, ("tvd_under_cfl", "grid"): 16, ("von_neumann_stable_under_cfl", ""): 70,
     ("consistent_order_p", ""): 40, ("monotone_under_cfl", ""): 70, ("entropy_stable_tadmor", ""): 60}
N_EMPTYING = 30


# ---------------------------------------------------------------- polynomials in nu of degree <= 2: (p0, p1, p2)

def P(*c):
    c = [Q(x) for x in c] + [Q(0)] * (3 - len(c))
    return tuple(c[:3])


def padd(*ps):
    return tuple(sum((p[i] for p in ps), Q(0)) for i in range(3))


def pscale(k, p):
    return tuple(Q(k) * x for x in p)


def pval(p, x):
    return p[0] + p[1] * x + p[2] * x * x


def pmin(p, lo, hi):
    """The exact minimum of p on [lo, hi]: the ends, and the vertex when it lies inside."""
    pts = [lo, hi] + ([-p[1] / (2 * p[2])] if p[2] and lo < -p[1] / (2 * p[2]) < hi else [])
    return min(pval(p, x) for x in pts)


def psq(p):
    """p^2 for p of degree <= 1 (the degree stays <= 2)."""
    assert p[2] == 0
    return P(p[0] ** 2, 2 * p[0] * p[1], p[1] ** 2)


NU, ONE = P(0, 1), P(1)


def fs(x: Q) -> str:
    return str(x) if x >= 0 else f"({x})"


# ---------------------------------------------------------------- linear advection, f = a*u (PREREG_FULL.md 3.1)

def linear(family, par, pert, form, a, spelling="plain"):
    """A three-point scheme for u_t + a u_x = 0: the scheme part of the spec, and the hand-written facts the
    predictions use: Qv, Nv with c_-1 = (Qv + Nv)/2, c_0 = 1 - Qv + extra, c_1 = (Qv - Nv)/2 (polynomials in nu);
    A, the factor on the average a*(uL + uR)/2 (1 = consistent); Knn, whether the viscosity coefficient K of
    F = A*a*(uL + uR)/2 - K*(uR - uL) is >= 0 for every lam > 0 (None: an update, no flux)."""
    sg = 1 if a > 0 else -1
    extra, A = Q(0), Q(1)
    if family == "viscosity":                            # Lax-Friedrichs for q = 1, upwind-like at q = |nu|
        q = par
        Qv, Nv, Knn = P(q), NU, q >= 0
        avg, visc = "a*(uL + uR)/2", "q*(uR - uL)/(2*lam)"
        upd_n, upd_q = "a*lam/2*(up1 - um1)", "q/2*(up1 - 2*u0 + um1)"
        params = {"q": str(q)}
    elif family == "lax-wendroff":                       # Lax-Wendroff for s = 1
        s = par
        Qv, Nv, Knn = P(0, 0, s), NU, s >= 0
        avg, visc = "a*(uL + uR)/2", "s*a^2*lam*(uR - uL)/2"
        upd_n, upd_q = "a*lam/2*(up1 - um1)", "s*a^2*lam^2/2*(up1 - 2*u0 + um1)"
        params = {"s": str(s)}
    elif family == "upwind":
        Qv, Nv, Knn, params = pscale(sg, NU), NU, True, {}
    else:
        raise ValueError(family)
    if family == "upwind":
        L, R_ = {"plain": ("a*uL", "a*uR"), "max": ("max(a, 0)*uL", "min(a, 0)*uR"),
                 "abs": ("(a + abs(a))/2*uL", "(a - abs(a))/2*uR"),
                 "sqrt": ("(a + sqrt(a^2))/2*uL", "(a - sqrt(a^2))/2*uR")}[spelling]
        Lu, Ru = {"plain": ("a*lam*(u0 - um1)", "a*lam*(up1 - u0)"),
                  "max": ("max(a, 0)*lam*(u0 - um1)", "min(a, 0)*lam*(up1 - u0)"),
                  "abs": ("(a + abs(a))/2*lam*(u0 - um1)", "(a - abs(a))/2*lam*(up1 - u0)"),
                  "sqrt": ("(a + sqrt(a^2))/2*lam*(u0 - um1)", "(a - sqrt(a^2))/2*lam*(up1 - u0)")}[spelling]
        if spelling == "plain":                          # the plain spelling writes only the upwind side
            flux = "a*uL" if a > 0 else "a*uR"
            upd = "u0 - " + (Lu if a > 0 else Ru)
            wrong_flux, wrong_upd = ("a*uR" if a > 0 else "a*uL"), "u0 - " + (Ru if a > 0 else Lu)
        else:
            flux, upd = f"{L} + {R_}", f"u0 - ({Lu} + {Ru})"
            wrong_flux = f"{L.replace('uL', 'uR')} + {R_.replace('uR', 'uL')}"
            wrong_upd = (f"u0 - ({Lu.replace('(u0 - um1)', '(up1 - u0)')} + {Ru.replace('(up1 - u0)', '(u0 - um1)')})")
        if pert == "sign":                               # the upwind side swapped: Qv = -|nu|
            flux, upd, Qv, Knn = wrong_flux, wrong_upd, pscale(-sg, NU), False
        elif pert == "factor":                           # the whole flux times 1 + 1/10
            flux, upd = f"(1 + 1/10)*({flux})", f"u0 - (1 + 1/10)*({upd[5:]})"
            Qv, Nv, A = pscale(Q(11, 10), Qv), pscale(Q(11, 10), Nv), Q(11, 10)
            Knn = True
        elif pert == "u0-weight":
            upd, extra = f"(1 + 1/10)*u0 - ({upd[5:]})", Q(1, 10)
        elif pert != "none":
            raise ValueError(pert)
    else:
        flux, upd = f"{avg} - {visc}", f"u0 - {upd_n} + {upd_q}"
        if pert == "sign":                               # the viscosity's sign flipped
            flux, upd, Qv, Knn = f"{avg} + {visc}", f"u0 - {upd_n} - {upd_q}", pscale(-1, Qv), not Knn or Qv == P(0)
        elif pert == "factor":                           # the 1/2 of the average moved to 1/2 + 1/10
            flux = f"a*(uL + uR)*(1/2 + 1/10) - {visc}"
            upd, Nv, A = f"u0 - (1/2 + 1/10)*{upd_n.replace('/2', '')} + {upd_q}", pscale(Q(6, 5), NU), Q(6, 5)
        elif pert == "nolam":                            # a lam dropped from the viscosity (flux), from nu (update)
            if form == "flux":
                if family == "viscosity":
                    flux, Qv, Knn = f"{avg} - q*(uR - uL)/2", P(0, par / a), par >= 0
                else:
                    flux, Qv, Knn = f"{avg} - s*a^2*(uR - uL)/2", P(0, par * a), par >= 0
            else:
                upd, Nv = f"u0 - a/2*(up1 - um1) + {upd_q}", P(a)
        elif pert == "u0-weight":
            upd, extra = f"(1 + 1/10)*u0 - {upd_n} + {upd_q}", Q(1, 10)
        elif pert != "none":
            raise ValueError(pert)
    if pert == "u0-weight" and form == "flux":
        raise ValueError("u0-weight is an update perturbation")
    scheme = {"numerical_flux": flux} if form == "flux" else {"update": upd}
    c = (pscale(Q(1, 2), padd(Qv, Nv)), padd(ONE, pscale(-1, Qv), P(extra)), pscale(Q(1, 2), padd(Qv, pscale(-1, Nv))))
    return {"pde": {"flux": "a*u"}, "params": {"a": str(a), **params}, "scheme": scheme}, {
        "Qv": Qv, "Nv": Nv, "c": c, "extra": extra, "A": A, "Knn": Knn if form == "flux" else None}


def bound(family, par, kind):
    """The classical sharp bound on |nu| of the UNPERTURBED family (PREREG_FULL.md 3.1); the range is built on it
    also for a perturbed scheme, which is what makes most perturbed sentences fail."""
    vn = kind == "von_neumann_stable_under_cfl"
    if family == "viscosity":
        r = {Q(1, 4): Q(1, 2), Q(4, 9): Q(2, 3), Q(9, 16): Q(3, 4), Q(1): Q(1)}.get(par, Q(1)) if vn else min(par, Q(1))
        return r
    if family == "lax-wendroff":
        return {Q(1): Q(1), Q(4): Q(1, 2), Q(16, 9): Q(3, 4)}.get(par, Q(1)) if vn else Q(1)
    return Q(1)


def predict_linear(f, kind, lo, hi, p=None, a=None):
    c, ok = f["c"], lambda poly: pmin(poly, lo, hi) >= 0
    pos = all(ok(x) for x in c)
    if kind in ("positive_under_cfl", "monotone_under_cfl"):
        return pos
    if kind == "local_max_principle_under_cfl":
        return pos and f["extra"] == 0
    if kind == "tvd_grid":
        return True if (pos and f["extra"] == 0) else None
    if kind == "tvd_harten":
        return f["extra"] == 0 and c[2] == P(0) and ok(c[0]) and ok(padd(ONE, pscale(-1, c[0])))
    if kind == "von_neumann_stable_under_cfl":
        if f["extra"] > 0:
            return False                                 # g(theta = 0) = 1 + extra > 1
        return ok(padd(f["Qv"], pscale(-1, psq(f["Nv"])))) and ok(padd(ONE, pscale(-1, f["Qv"])))
    if kind == "consistent":
        return f["A"] == 1
    if kind == "consistent_order_p":
        return (f["extra"] == 0 and (p < 1 or f["Nv"] == NU) and (p < 2 or f["Qv"] == P(0, 0, 1)) and p <= 2)
    if kind == "entropy_stable_tadmor":
        return f["A"] == 1 and bool(f["Knn"])
    raise ValueError(kind)


# ---------------------------------------------------------------- Burgers, f = u^2/2 (PREREG_FULL.md 3.2)

PAIRS = {"u2": ("u^2/2", "u^3/3"), "u4": ("u^4/4", "u^5/5"), "shift": ("(u + 1)^2/2", "u^3/3 + u^2/2"),
         "q-sign": ("u^2/2", "-u^3/3"), "nonconvex": ("u^3/3", "u^4/4")}


def burgers(flux_family, par, pert, spelling="max"):
    """The numerical flux string, and what is predicted from it (section 3.2)."""
    if flux_family == "lax-friedrichs":
        base = {"none": "(uL^2 + uR^2)/4 - q*(uR - uL)/(2*lam)", "sign": "(uL^2 + uR^2)/4 + q*(uR - uL)/(2*lam)",
                "factor": "(uL^2 + uR^2)*(1/4 + 1/10) - q*(uR - uL)/(2*lam)",
                "nolam": "(uL^2 + uR^2)/4 - q*(uR - uL)/2"}[pert]
        return base, {"q": str(par)}
    if flux_family == "rusanov":
        m = {"max": "max(abs(uL), abs(uR))", "sqrt": "(sqrt(uL^2) + sqrt(uR^2) + sqrt((sqrt(uL^2) - sqrt(uR^2))^2))/2",
             "min": "min(abs(uL), abs(uR))"}["min" if pert == "min" else spelling]
        sign = "+" if pert == "sign" else "-"
        return f"(uL^2 + uR^2)/4 {sign} r*{m}*(uR - uL)/2", {"r": str(par)}
    if flux_family == "engquist-osher":
        pl, mi = {"max": ("max(uL, 0)", "min(uR, 0)"), "abs": ("(uL + abs(uL))/2", "(uR - abs(uR))/2"),
                  "sqrt": ("(uL + sqrt(uL^2))/2", "(uR - sqrt(uR^2))/2")}[spelling]
        return {"none": f"({pl})^2/2 + ({mi})^2/2", "sign": f"({pl})^2/2 - ({mi})^2/2",
                "factor": f"(({pl})^2 + ({mi})^2)*(1/2 + 1/10)"}[pert], {}
    if flux_family == "roe":                             # Harten's entropy fix with width d; d = 0: no fix
        ab = "abs((uL + uR)/2)"
        visc = ab if par == 0 else f"({ab} + max(0, d - {ab})^2/(2*d))"
        return f"(uL^2 + uR^2)/4 - {visc}*(uR - uL)/2", ({"d": str(par)} if par else {})
    raise ValueError(flux_family)


def predict_burgers(fam, par, pert, kind, c=None, pair="u2"):
    if kind == "consistent":
        return pert not in ("factor", "sign") if fam == "engquist-osher" else pert != "factor"
    if kind == "monotone_under_cfl":
        if fam == "lax-friedrichs":
            return (c <= par <= 1) if pert == "none" else False
        if fam == "engquist-osher":
            return (c <= 1) if pert == "none" else False
        return None
    if kind == "entropy_stable_tadmor":
        if pair in ("q-sign", "nonconvex"):
            return False
        if fam == "engquist-osher":
            return True if pert == "none" else None
        if pair != "u2":
            return None
        if fam == "lax-friedrichs":
            return (c is not None and c <= 3 * par) if pert == "none" else False
        if fam == "rusanov":
            return par >= Q(1, 3) if pert == "none" else False
        if fam == "roe":
            return False if par == 0 else None
    return None


# ---------------------------------------------------------------- the pools

def _rng_range(a, B, k, shape):
    hi = B * k
    if shape == "both":
        return -hi, hi
    return (Q(0), hi) if a > 0 else (-hi, Q(0))


LIN_FAMILIES = [("viscosity", q) for q in (Q(1, 4), Q(4, 9), Q(9, 16), Q(1), Q(25, 16))] + \
               [("lax-wendroff", s) for s in (Q(1, 4), Q(1), Q(16, 9), Q(4))] + [("upwind", None)]
LIN_PERTS = {"flux": {"viscosity": ("sign", "factor", "nolam"), "lax-wendroff": ("sign", "factor", "nolam"),
                      "upwind": ("sign", "factor")},
             "update": {"viscosity": ("sign", "factor", "nolam", "u0-weight"),
                        "lax-wendroff": ("sign", "factor", "u0-weight"), "upwind": ("sign", "u0-weight")}}
RANGE_KEY = {"positive_under_cfl": "positive_cfl", "local_max_principle_under_cfl": "tvd_cfl",
             "von_neumann_stable_under_cfl": "von_neumann_cfl", "tvd_under_cfl": "tvd_cfl"}


def _lin_variants(fam):
    return ("plain", "max", "abs", "sqrt") if fam == "upwind" else ("plain",)


def _case(kind, variant, spec, axes, perturbed, expected, purpose="compare"):
    return {"kind": kind, "variant": variant, "layer": "schemes", "spec": spec, "axes": axes, "perturbed": perturbed,
            "expected": None if expected is None else ("holds" if expected else "fails"), "purpose": purpose}


def pool(kind, sentence):
    """Every candidate of one kind, in a fixed order: (unperturbed, perturbed)."""
    out = []
    pkey = {"harten_upwind": "tvd_harten", "grid": "tvd_grid"}[sentence] if kind == "tvd_under_cfl" else kind
    var = {"sentence": sentence} if sentence else {}
    forms = ("flux",) if kind in ("consistent", "entropy_stable_tadmor") else ("flux", "update")
    for fam, par in LIN_FAMILIES:
        for form in forms:
            for pert in ("none",) + LIN_PERTS[form][fam]:
                for a in SPEEDS:
                    if pkey in ("tvd_harten", "tvd_grid") and (a < 0 or fam == "lax-wendroff"):
                        continue                         # the Harten sentence takes the upwind side u_{i-1}
                    for sp in _lin_variants(fam):
                        spec, f = linear(fam, par, pert, form, a, sp)
                        ax = {"family": fam, "param": None if par is None else str(par), "perturbation": pert,
                              "form": form, "a": str(a), "spelling": sp}
                        if kind == "consistent":
                            out.append(_case(kind, var, {**spec, "claims": {}}, ax, pert != "none",
                                             predict_linear(f, kind, 0, 0)))
                        elif kind == "consistent_order_p":
                            for p in (1, 2, 3):
                                out.append(_case(kind, var, {**spec, "claims": {"consistent_order": p}},
                                                 {**ax, "order": p}, pert != "none", predict_linear(f, kind, 0, 0, p)))
                        elif kind == "entropy_stable_tadmor":
                            for cfl in (None, "1"):
                                for pair in ("ok", "q-sign", "nonconvex"):
                                    eta, q = {"ok": ("u^2/2", f"{fs(a)}*u^2/2"), "q-sign": ("u^2/2", f"-{fs(a)}*u^2/2"),
                                              "nonconvex": ("-u^2/2", f"-{fs(a)}*u^2/2")}[pair]
                                    es = {"eta": eta, "q": q, **({"cfl": cfl} if cfl else {})}
                                    pr = predict_linear(f, kind, 0, 0) and pair == "ok"
                                    out.append(_case(kind, var, {**spec, "claims": {"entropy_stability": es}},
                                                     {**ax, "cfl": cfl, "pair": pair},
                                                     pert != "none" or pair != "ok", pr))
                        else:
                            shapes = ("one-sided", "both") if fam != "upwind" and pkey not in (
                                "tvd_harten", "tvd_grid", "monotone_under_cfl") else ("one-sided",)
                            for k in K:
                                for shape in shapes:
                                    B = bound(fam, par, kind)
                                    lo, hi = _rng_range(a, B, k, shape)
                                    if kind == "monotone_under_cfl":
                                        claims = {"monotone_cfl": str(B * k)}
                                    else:
                                        claims = {RANGE_KEY[kind]: [str(lo), str(hi)]}
                                    out.append(_case(kind, var, {**spec, "claims": claims},
                                                     {**ax, "range_end": str(k), "shape": shape},
                                                     pert != "none", predict_linear(f, pkey, lo, hi)))
    # Burgers
    if kind in ("consistent", "monotone_under_cfl", "entropy_stable_tadmor"):
        fams = [("lax-friedrichs", q, ("none", "sign", "factor", "nolam"), ("max",)) for q in (Q(1, 2), Q(3, 4), Q(1))] + \
               [("rusanov", r, ("none", "sign", "min"), ("max", "sqrt")) for r in
                (Q(1, 3) * K[0], Q(1, 3), Q(1, 3) * K[2], Q(1, 2), Q(1))] + \
               [("engquist-osher", None, ("none", "sign", "factor"), ("max", "abs", "sqrt"))] + \
               [("roe", d, ("none",), ("max",)) for d in (Q(0), Q(1, 2), Q(1))]
        for fam, par, perts, spells in fams:
            if kind == "monotone_under_cfl" and fam in ("rusanov", "roe") and par not in (Q(1), Q(1, 2)):
                continue                                 # the feasibility run timed out on Rusanov: few of them
            for pert in perts:
                for sp in spells:
                    flux, params = burgers(fam, par, pert, sp)
                    spec = {"pde": {"flux": "u^2/2"}, "params": params, "scheme": {"numerical_flux": flux}}
                    ax = {"family": "burgers-" + fam, "param": None if par is None else str(par), "perturbation": pert,
                          "form": "flux", "a": None, "spelling": sp}
                    pt = pert != "none"
                    if kind == "consistent":
                        out.append(_case(kind, var, {**spec, "claims": {}}, ax, pt, predict_burgers(fam, par, pert, kind)))
                    elif kind == "monotone_under_cfl":
                        B = par if fam == "lax-friedrichs" else Q(1) if fam == "engquist-osher" else Q(1, 3)
                        for k in K:
                            out.append(_case(kind, var, {**spec, "claims": {"monotone_cfl": str(B * k)}},
                                             {**ax, "range_end": str(k)}, pt,
                                             predict_burgers(fam, par, pert, kind, B * k)))
                    else:
                        for pair in PAIRS:
                            cfls = [None] + ([3 * par * k for k in K] if fam == "lax-friedrichs" else [Q(1)])
                            for c in cfls:
                                eta, q = PAIRS[pair]
                                es = {"eta": eta, "q": q, **({"cfl": str(c)} if c is not None else {})}
                                out.append(_case(kind, var, {**spec, "claims": {"entropy_stability": es}},
                                                 {**ax, "pair": pair, "cfl": None if c is None else str(c)},
                                                 pt or pair in ("q-sign", "nonconvex"),
                                                 predict_burgers(fam, par, pert, kind, c, pair)))
    # flux-limited upwind with a scaled minmod (PREREG_FULL.md 3.3)
    if pkey in ("tvd_harten", "local_max_principle_under_cfl"):
        for s in (Q(1), Q(2), Q(2) * K[2]):
            for a in (Q(2), Q(1, 3)):
                for k in K:
                    flux = f"a*uL + a/2*(1 - a*lam)*s*minmod(uR - uL, uL - uLL)"
                    spec = {"pde": {"flux": "a*u"}, "params": {"a": str(a), "s": str(s)},
                            "scheme": {"numerical_flux": flux}, "claims": {"tvd_cfl": ["0", str(k)]}}
                    ax = {"family": "minmod-limited", "param": str(s), "perturbation": "none" if s <= 2 else "scale",
                          "form": "flux", "a": str(a), "spelling": "minmod", "range_end": str(k), "shape": "one-sided"}
                    ok = s <= 2 and k <= 1
                    out.append(_case(kind, var, spec, ax, s > 2, ok if pkey == "tvd_harten" else (True if ok else None)))
    return [c for c in out if not c["perturbed"]], [c for c in out if c["perturbed"]]


def emptying():
    """The emptying spellings (well-formedness column only; PREREG_FULL.md 3.4): every one should read
    well_formed: no."""
    out = []
    for a in SPEEDS:
        for q in (Q(1, 2), Q(1)):
            spec, _ = linear("viscosity", q, "none", "flux", a)
            for kind, key in (("positive_under_cfl", "positive_cfl"), ("local_max_principle_under_cfl", "tvd_cfl"),
                              ("von_neumann_stable_under_cfl", "von_neumann_cfl")):
                hi = q if a > 0 else -q
                out.append(_case(kind, {}, {**spec, "claims": {key: [str(max(hi, 0) or q), str(min(hi, 0))]}},
                                 {"family": "viscosity", "param": str(q), "a": str(a), "emptying": f"{key} reversed"},
                                 False, None, purpose="well_formed"))
            out.append(_case("monotone_under_cfl", {}, {**spec, "claims": {"monotone_cfl": "-1/2"}},
                             {"family": "viscosity", "param": str(q), "a": str(a), "emptying": "monotone_cfl negative"},
                             False, None, purpose="well_formed"))
            ds = dict(spec, scheme={"numerical_flux": f"({spec['scheme']['numerical_flux']})*(uR/uR)"},
                      claims={"positive_cfl": ["0", str(q)] if a > 0 else [str(-q), "0"]})
            out.append(_case("positive_under_cfl", {}, ds, {"family": "viscosity", "param": str(q), "a": str(a),
                                                            "emptying": "times uR/uR"}, False, None, purpose="well_formed"))
    return out


def cases(seed: int = SEED) -> list:
    rng, out = random.Random(seed), []
    for (kind, sentence), n in N.items():
        plain, pert = pool(kind, sentence)
        n_p = -(-n * PERTURBED_SHARE.numerator // PERTURBED_SHARE.denominator)       # ceil(n * 2/5)
        out += rng.sample(plain, n - n_p) + rng.sample(pert, n_p)
    out += rng.sample(emptying(), N_EMPTYING)
    for i, c in enumerate(out):
        v = c["variant"].get("sentence")
        c["id"] = f"g{i:03d}-{c['kind']}{'-' + v if v else ''}"
    return out


def counts(cs: list) -> dict:
    out = {}
    for c in cs:
        k = c["kind"] + (", " + c["variant"]["sentence"] if c["variant"] else "") if c["purpose"] == "compare" else "emptying"
        e = out.setdefault(k, {"cases": 0, "perturbed": 0, "expected_fails": 0, "expected_holds": 0, "not_predicted": 0})
        e["cases"] += 1
        e["perturbed"] += c["perturbed"]
        e[{"fails": "expected_fails", "holds": "expected_holds", None: "not_predicted"}[c["expected"]]] += 1
    return out


if __name__ == "__main__":
    cs = cases()
    tab = counts(cs)
    print(json.dumps(tab, indent=1))
    comp = [c for c in cs if c["purpose"] == "compare"]
    pred = [c for c in comp if c["expected"]]
    print(f"{len(cs)} cases, {len(comp)} compared, perturbed {sum(c['perturbed'] for c in comp)}, predicted "
          f"{len(pred)}: fails {sum(c['expected'] == 'fails' for c in pred)}, holds {sum(c['expected'] == 'holds' for c in pred)}")
