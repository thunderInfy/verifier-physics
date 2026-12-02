"""TVD and the local maximum principle from the coefficients of a scheme in incremental form (exact).

The statement implemented is Harten's lemma (A. Harten, "High resolution schemes for hyperbolic conservation
laws", J. Comput. Phys. 49 (1983), Lemma 2.2; R. J. LeVeque, "Numerical Methods for Conservation Laws",
Theorem 16.1, with the letters C and D exchanged): a scheme that can be written

    v_j = u_j + C_{j+1/2} (u_{j+1} - u_j) - D_{j-1/2} (u_j - u_{j-1})

with, at every interface j+1/2,

    C_{j+1/2} >= 0,   D_{j+1/2} >= 0,   C_{j+1/2} + D_{j+1/2} <= 1

has TV(v) <= TV(u). Its maximum-principle companion (the same form, read as a convex combination
v_j = D_{j-1/2} u_{j-1} + (1 - C_{j+1/2} - D_{j-1/2}) u_j + C_{j+1/2} u_{j+1}): with C >= 0, D >= 0 and
C_{j+1/2} + D_{j-1/2} <= 1 at every cell j, min(u_{j-1}, u_j, u_{j+1}) <= v_j <= max(u_{j-1}, u_j, u_{j+1}).
Note the index: TVD bounds the two coefficients of ONE interface, the maximum principle the two coefficients
that act on ONE cell (C of its right interface, D of its left one).

Two claim kinds, each about a CLASS of schemes (the coefficients are functions of per-interface quantities x,
which may depend on the data in any way):

    tvd_incremental_form                  every scheme of the class is TVD
    max_principle_incremental_form        every scheme of the class keeps the local maximum principle

The spec (`claims.<kind>`) gives
    C, D          polynomials in named quantities (the coefficients of interface j+1/2 at its quantities x);
    or Q, nu      the viscosity form v_j = u_j - (nu_{j+1/2} Delta_{j+1/2} + nu_{j-1/2} Delta_{j-1/2})/2
                  + (Q_{j+1/2} Delta_{j+1/2} - Q_{j-1/2} Delta_{j-1/2})/2, nu = lam * (f_{j+1} - f_j)/Delta_{j+1/2}
                  (Harten 1983, eq. (2.4) and following); it IS the incremental form with
                  C = (Q - nu)/2, D = (Q + nu)/2 (expand the two differences; nothing is dropped), so the
                  check maps it to C, D and decides that;
    conditions    polynomial (in)equalities K over the quantities: the class is every choice of a point x_{j+1/2}
                  of K at every interface;
    global        optional: names that take ONE value at every interface (lam, a CFL number fixed per step);
                  every other name is per interface. Only the maximum principle reads it: its target couples two
                  interfaces, which share the global names and have independent copies of the rest.

A member of the class, so the class claim, is decided both ways:
    VERIFIED  when K implies every target at every point (TVD: C >= 0, D >= 0, 1 - C - D >= 0 at x; maximum
              principle: C(x) >= 0, D(x) >= 0, 1 - C(x) - D(y) >= 0 for x, y in K with the global names shared),
              each by an exact certificate: a Farkas certificate over K and products of its affine conditions
              (up to degree 3), replayed as an identity, or, when one quantity is left and K is an interval of
              it, Sturm sequences (harten_class.nonneg_on). VERIFIED also needs one point of K found and checked
              exactly (else the class may be empty and nothing is said).
    REFUTED   only with a member of the class and periodic rational data on which one step raises TV (or puts
              one v_j outside the range of its stencil), recomputed in Fractions from the witness's own fields:
              the member takes the violating point at every interface (TVD: then the scheme is linear with
              weights D, 1 - C - D, C summing to 1, one of them negative, and a step whose plateaus are 5 cells
              wide raises TV by the factor |D| + |1 - C - D| + |C| > 1), or alternates the two points x, y
              (maximum principle, the coupled target); a unit spike under a negative weight then leaves the range.
    UNKNOWN   anything else (no certificate and no violating point found), and malformed input.
    MALFORMED the class is empty (the exact LP relaxation of K is infeasible: harten_class.EMPTY_CLASS).

Direction. The lemma is sufficient: a TVD scheme need not have such coefficients (and the coefficients of one
scheme are not unique). The kinds say "every scheme whose coefficients meet K is TVD"; they do not say "a
scheme is TVD only if...". A sentence "the scheme is TVD iff C, D >= 0, C + D <= 1" has no reading here except
its "if" half; the "only if" half is false in general and no check here decides it.

What a REFUTED means. It refutes the class claim: SOME scheme whose coefficients take values allowed by K is
not TVD. It does not say that a particular nonlinear scheme the class was written for (a limited scheme whose C,
D depend on the data through ratios) is not TVD; that scheme is one member, and the refuting member is a
constant-coefficient one. This is the reading of the existing class kinds (harten_class.py).
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations_with_replacement, product

from ..expr import parse
from . import exactlp, poly as P
from .checks import NOT_APPLICABLE, REFUTED, UNKNOWN, VERIFIED, ill_posed, result, unconfirmed
from .harten_class import (EMPTY_CLASS, INF, _degree, _holds, _lin, _show, _univariate, _value, nonneg_on,
                           parse_condition, total_variation)

LEAN_TVD = "PhysVerify.Harten.tvd_incremental_form_meaning"
LEAN_MAX = "PhysVerify.Harten.max_principle_incremental_form_meaning"
KEYS = {"C", "D", "Q", "nu", "conditions", "global"}
SECOND = "_y"            # suffix of the second interface's copy of a per-interface name (maximum principle)
MAX_DEGREE = 3           # products of affine conditions up to this degree in the Farkas rows
MAX_GRID = 6000          # candidate points evaluated in the search for a violating point
N_CELLS = 10


# ---------------------------------------------------------------- reading the spec

def _poly(text) -> P.Poly:
    try:
        p = P.from_expr(parse(str(text)))
    except Exception as ex:                       # a parse error or an expression outside the polynomial fragment
        raise ValueError(f"{text!r}: {ex}") from ex
    _lin(p)                                       # raises unless a polynomial (no division by a variable)
    return p


def read(cfg: dict) -> dict:
    """{"C", "D": polynomials, "form": "incremental" | "viscosity", "conds": [(p, rel)], "global": set}. Raises
    ValueError on malformed input."""
    if not isinstance(cfg, dict):
        raise ValueError("the claim's entry is an object with C and D (or Q and nu), conditions, global")
    extra = set(cfg) - KEYS
    if extra:
        raise ValueError(f"unknown keys {sorted(extra)}; the keys are {sorted(KEYS)}")
    inc, visc = {"C", "D"} & set(cfg), {"Q", "nu"} & set(cfg)
    if inc and visc:
        raise ValueError("give C and D (incremental form) or Q and nu (viscosity form), not both")
    if inc == {"C", "D"}:
        C, D, form = _poly(cfg["C"]), _poly(cfg["D"]), "incremental"
    elif visc == {"Q", "nu"}:
        Q, nu = _poly(cfg["Q"]), _poly(cfg["nu"])
        half = Fraction(1, 2)
        C, D, form = P.scale(P.add(Q, nu, -1), half), P.scale(P.add(Q, nu), half), "viscosity"
    else:
        raise ValueError("give both C and D (incremental form) or both Q and nu (viscosity form)")
    for k in ("conditions", "global"):
        if k in cfg and (not isinstance(cfg[k], list) or not cfg[k] or not all(isinstance(g, str) for g in cfg[k])):
            raise ValueError(f"{k}, when given, is a non-empty list of strings (leave it out for none)")
    conds = [parse_condition(t) for t in cfg.get("conditions", [])]
    glob = cfg.get("global", [])
    return {"C": C, "D": D, "form": form, "conds": conds, "global": set(glob)}


def _names(m: dict) -> set:
    return set().union(P.variables(m["C"]), P.variables(m["D"]), *(P.variables(p) for p, _ in m["conds"]))


def _rename(p: P.Poly, ren: dict) -> P.Poly:
    return P.subst(p, {v: P.var(w) for v, w in ren.items()}) if ren else p


def second_copy(m: dict) -> dict:
    """old name -> name of the second interface's copy, for every per-interface name (fresh names)."""
    names = _names(m)
    out = {}
    for v in sorted(names - m["global"]):
        w = v + SECOND
        while w in names:
            w += SECOND
        out[v] = w
    return out


def targets(m: dict, prop: str) -> tuple[list, list]:
    """(the conditions the targets are decided under, [(label, p)]: each p >= 0 is a hypothesis of the lemma)."""
    one = P.const(1)
    if prop == "tvd":
        return m["conds"], [("C >= 0", m["C"]), ("D >= 0", m["D"]),
                            ("C + D <= 1", P.add(P.add(one, m["C"], -1), m["D"], -1))]
    ren = second_copy(m)
    conds = m["conds"] + [(_rename(p, ren), r) for p, r in m["conds"]]
    return conds, [("C >= 0", m["C"]), ("D >= 0", m["D"]),
                   ("C(x) + D(y) <= 1 (x, y: the interfaces j+1/2 and j-1/2)",
                    P.add(P.add(one, m["C"], -1), _rename(m["D"], ren), -1))]


# ---------------------------------------------------------------- the exact decision of "K implies p >= 0"

def rows(conds: list, degree: int) -> list[tuple[str, P.Poly, str]]:
    """The conditions and the products of up to `degree` affine conditions, as (label, poly, rel): a product of
    non-negative quantities is non-negative, and a product with an equality is an equality. An equality is also
    multiplied by each variable."""
    out = [(_show(p, r), p, r) for p, r in conds]
    aff = [(p, r) for p, r in conds if _degree(p) <= 1]
    for k in range(2, max(degree, 2) + 1):
        for combo in combinations_with_replacement(range(len(aff)), k):
            p, rel = P.const(1), ">="
            for i in combo:
                p = P.mul(p, aff[i][0])
                rel = "=" if aff[i][1] == "=" else rel
            out.append((" * ".join(f"({P.show(aff[i][0])})" for i in combo) + f" {rel} 0", p, rel))
    for p, r in aff:
        if r == "=":
            for v in sorted(set().union(*(P.variables(q) for q, _ in conds))):
                out.append((f"({P.show(p)}) * {v} = 0", P.mul(p, P.var(v)), "="))
    return out


def farkas(conds: list, target: P.Poly, degree: int = 2) -> dict | None:
    """A Farkas certificate for target >= 0 over the rows of `conds` (products up to `degree`), replayed; None if
    there is none."""
    rs = rows(conds, degree)
    lp = [(*_lin(p), rel) for _, p, rel in rs]
    tgt = _lin(target)
    names = sorted({k for _, lin, _ in lp for k in lin} | set(tgt[1]))
    cert = exactlp.farkas(lp, tgt, names)
    if cert is None or exactlp.replay(lp, tgt, names, cert["multipliers"]) is None:
        return None
    return {"method": "Farkas", "remainder": str(cert["remainder"]),
            "multipliers": {row[0]: str(y) for row, y in zip(rs, cert["multipliers"]) if y}}


def _interval(conds: list, v: str) -> tuple | None:
    """K as an interval of the one name v, when every condition is affine in v: (lo, lo_closed, hi, hi_closed),
    INF for an infinite end; None when some condition is not of that shape or K is empty."""
    lo, lc, hi, hc = INF, False, INF, False
    for p, rel in conds:
        u = _univariate(p, v)
        if len(u) > 2:
            return None
        a, b = (u + [Fraction(0), Fraction(0)])[:2]          # a + b v rel 0
        if b == 0:
            if not (a > 0 if rel == ">" else a >= 0 if rel == ">=" else a == 0):
                return None
            continue
        x = -a / b
        if rel == "=":
            new = [(x, True, ">="), (x, True, "<=")]
        else:
            new = [(x, rel == ">=", ">=" if b > 0 else "<=")]
        for y, closed, side in new:
            if side == ">=" and (lo is INF or y > lo or (y == lo and not closed)):
                lo, lc = y, closed
            if side == "<=" and (hi is INF or y < hi or (y == hi and not closed)):
                hi, hc = y, closed
    if lo is not INF and hi is not INF and (lo > hi or (lo == hi and not (lc and hc))):
        return None
    return lo, lc, hi, hc


def sturm(conds: list, target: P.Poly) -> dict | None:
    """When K and the target involve one name and K is an interval of it: the exact answer by Sturm sequences on
    its closure, {"nonneg": bool, "certificate", "counterexample"?}; None when that shape does not hold. A
    polynomial >= 0 on the closure is >= 0 on the interval; a counterexample on the closure is moved inside it
    by `_inside`."""
    names = set(P.variables(target)).union(*(P.variables(p) for p, _ in conds))
    if len(names) != 1:
        return None
    (v,) = names
    try:
        I = _interval(conds, v)
        p = _univariate(target, v)
    except ValueError:
        return None
    if I is None:
        return None
    out = nonneg_on(p, I)
    return {**out, "name": v, "interval": I}


def _inside(x: Fraction, I: tuple, holds) -> Fraction | None:
    """x, or a point between x and the middle of I that meets `holds` (a strict end excludes x itself)."""
    if holds(x):
        return x
    lo, _, hi, _ = I
    mid = (lo + hi) / 2 if lo is not INF and hi is not INF else (lo + 1 if lo is not INF else
                                                              hi - 1 if hi is not INF else Fraction(0))
    for k in range(1, 40):
        y = x + (mid - x) / 2 ** k
        if holds(y):
            return y
    return None


# ---------------------------------------------------------------- points of K

def _candidates(conds: list, names: list, extra: list) -> list[dict]:
    """Rational candidate points: per name, the constants that affine one-name conditions put on it, their
    midpoints and neighbours, and small numbers; plus the given points. Candidates only: each is checked exactly."""
    per = {v: {Fraction(0), Fraction(1), Fraction(-1), Fraction(1, 2), Fraction(2), Fraction(-1, 2)} for v in names}
    for p, _ in conds:
        vs = P.variables(p)
        if len(vs) == 1 and _degree(p) == 1:
            (v,) = vs
            a, b = (_univariate(p, v) + [Fraction(0), Fraction(0)])[:2]
            if b:
                c = -a / b
                per[v] |= {c, c + Fraction(1, 2), c - Fraction(1, 2), c + 1, c - 1}
    for v in names:
        vals = sorted(per[v])
        per[v] |= {(a + b) / 2 for a, b in zip(vals, vals[1:])}
    for x in extra:
        for v in names:
            if v in x:
                per[v].add(x[v])
    k = max(2, int(MAX_GRID ** (1 / max(1, len(names)))))
    pts = list(extra)
    choice = {v: sorted(per[v], key=lambda q: (abs(q), q))[:k] for v in names}
    for combo in product(*(choice[v] for v in names)):
        pts.append(dict(zip(names, combo)))
        if len(pts) > MAX_GRID:
            break
    return pts


def _lp_points(conds: list, target: P.Poly, names: list) -> list[dict]:
    """The LP point of the relaxation (monomials as variables) minimising the target, and points along its ray."""
    rs = rows(conds, 2)
    lp = [(*_lin(p), rel) for _, p, rel in rs]
    tgt = _lin(target)
    lin_names = sorted({k for _, lin, _ in lp for k in lin} | set(tgt[1]))
    m = exactlp.minimize_affine(lp, tgt, lin_names)
    if m["status"] == "infeasible":
        return []
    pts = [m["point"]]
    if m["status"] == "unbounded":
        pts += [{k: m["point"][k] + L * m["ray"][k] for k in m["point"]} for L in (1, 4, 16)]
    return [{v: x.get(v, Fraction(0)) for v in names} for x in pts]


def empty(conds: list) -> bool:
    """K has no point: its exact LP relaxation (with the pairwise products) is infeasible."""
    if not conds:
        return False
    rs = rows(conds, 2)
    lp = [(*_lin(p), rel) for _, p, rel in rs]
    names = sorted({k for _, lin, _ in lp for k in lin})
    return exactlp.minimize_affine(lp, (Fraction(0), {}), names)["status"] == "infeasible"


def _in_K(conds: list, x: dict) -> bool:
    try:
        return all(_holds(p, r, x) for p, r in conds)
    except ValueError:
        return False


def violating_point(conds: list, target: P.Poly, names: list) -> dict | None:
    """A rational point of K where the target is < 0, checked exactly; None if none of the candidates is one."""
    for x in _candidates(conds, names, _lp_points(conds, target, names)):
        if _in_K(conds, x) and _value(target, x) < 0:
            return x
    return None


def member_of_K(conds: list, names: list) -> dict | None:
    """A rational point of K (checked exactly), or None."""
    for x in _candidates(conds, names, _lp_points(conds, P.const(0), names)):
        if _in_K(conds, x):
            return x
    return None


# ---------------------------------------------------------------- members and data, in Fractions

def step(Cs: list, Ds: list, u: list) -> list:
    """v_i = u_i + C_{i+1/2} (u_{i+1} - u_i) - D_{i-1/2} (u_i - u_{i-1}) on the periodic grid; Cs[i], Ds[i] are
    the coefficients of interface i+1/2."""
    n = len(u)
    return [u[i] + Cs[i] * (u[(i + 1) % n] - u[i]) - Ds[i - 1] * (u[i] - u[i - 1]) for i in range(n)]


def stencil_violation(u: list, v: list) -> int | None:
    n = len(u)
    for i in range(n):
        st = (u[i - 1], u[i], u[(i + 1) % n])
        if not min(st) <= v[i] <= max(st):
            return i
    return None


def _data() -> list[list]:
    """A step up and down with plateaus of 5 cells, its negative, and unit spikes at each cell."""
    h = N_CELLS // 2
    out = [[Fraction(0)] * h + [Fraction(1)] * h, [Fraction(0)] * h + [Fraction(-1)] * h]
    for k in range(N_CELLS):
        out.append([Fraction(int(i == k)) for i in range(N_CELLS)])
    return out


def _coef(m: dict, x: dict) -> tuple[Fraction, Fraction]:
    return _value(m["C"], x), _value(m["D"], x)


def counterexample(m: dict, prop: str, x: dict, y: dict | None) -> dict | None:
    """A member of the class (constant at x, at y, or x and y alternating) and data on which one step raises TV
    (tvd) or leaves the range of a stencil (max), or None."""
    pts = [("x", x)] + ([("y", y)] if y is not None else [])
    members = [[name] * N_CELLS for name, _ in pts]
    if y is not None:
        members.append(["x" if i % 2 == 0 else "y" for i in range(N_CELLS)])
    vals = {name: _coef(m, p) for name, p in pts}
    for at in members:
        Cs = [vals[a][0] for a in at]
        Ds = [vals[a][1] for a in at]
        for u in _data():
            v = step(Cs, Ds, u)
            bad = total_variation(v) > total_variation(u) if prop == "tvd" else stencil_violation(u, v) is not None
            if bad:
                ce = {"points": {name: {k: str(q) for k, q in sorted(p.items())} for name, p in pts},
                      "point at interface i+1/2": at,
                      "C at the points": {name: str(c) for name, (c, _) in vals.items()},
                      "D at the points": {name: str(d) for name, (_, d) in vals.items()},
                      "u": [str(q) for q in u], "v": [str(q) for q in v]}
                if prop == "tvd":
                    ce.update({"TV(u)": str(total_variation(u)), "TV(v)": str(total_variation(v))})
                else:
                    i = stencil_violation(u, v)
                    st = (u[i - 1], u[i], u[(i + 1) % len(u)])
                    ce.update({"i": i, "v_i": str(v[i]), "stencil min": str(min(st)), "stencil max": str(max(st)),
                               "outside [min u, max u] too": not min(u) <= v[i] <= max(u)})
                return ce
    return None


def replay_counterexample(cfg: dict, prop: str, ce: dict) -> bool:
    """From the claim's own entry and the witness's fields alone: every point meets K (per-interface copies: the
    points are read in the original names; the global names must agree between them), C and D at the points are
    the stated values, the step is recomputed in Fractions and raises TV (tvd) or puts v_i outside the range of
    its stencil (max)."""
    try:
        m = read(cfg)
        pts = {name: {k: Fraction(q) for k, q in p.items()} for name, p in ce["points"].items()}
        for p in pts.values():
            if set(p) != _names(m) or not _in_K(m["conds"], p):
                return False
        if any(pts["x"][g] != p[g] for p in pts.values() for g in m["global"] if g in p):
            return False
        vals = {name: _coef(m, p) for name, p in pts.items()}
        if any(str(vals[n][0]) != ce["C at the points"][n] or str(vals[n][1]) != ce["D at the points"][n]
               for n in pts):
            return False
        at = ce["point at interface i+1/2"]
        if len(at) != len(ce["u"]) or not set(at) <= set(pts):
            return False
        u = [Fraction(q) for q in ce["u"]]
        v = step([vals[a][0] for a in at], [vals[a][1] for a in at], u)
        if [str(q) for q in v] != ce["v"]:
            return False
        if prop == "tvd":
            return total_variation(v) > total_variation(u) and str(total_variation(v)) == ce["TV(v)"]
        i = int(ce["i"])
        st = (u[i - 1], u[i], u[(i + 1) % len(u)])
        return not min(st) <= v[i] <= max(st) and str(v[i]) == ce["v_i"]
    except (KeyError, ValueError, TypeError, ZeroDivisionError):
        return False


# ---------------------------------------------------------------- the checks

_PROPS = {
    "tvd": ("incremental_form_tvd", "tvd_incremental_form", LEAN_TVD, "is TVD (TV(v) <= TV(u))",
            "Harten's lemma: TV(v) <= TV(u)"),
    "max": ("incremental_form_max_principle", "max_principle_incremental_form", LEAN_MAX,
            "keeps the local maximum principle min(u_j-1, u_j, u_j+1) <= v_j <= max(u_j-1, u_j, u_j+1)",
            "v_j is a convex combination of u_j-1, u_j, u_j+1"),
}


def _claim(cfg, says: str) -> str:
    if isinstance(cfg, dict) and {"Q", "nu"} <= set(cfg):
        coef = f"viscosity form with Q = {cfg['Q']}, nu = {cfg['nu']} (C = (Q - nu)/2, D = (Q + nu)/2)"
    elif isinstance(cfg, dict):
        coef = f"C_{{j+1/2}} = {cfg.get('C', '?')}, D_{{j+1/2}} = {cfg.get('D', '?')}"
    else:
        coef = "?"
    conds = ", ".join(cfg.get("conditions", [])) if isinstance(cfg, dict) else ""
    glob = cfg.get("global") if isinstance(cfg, dict) else None
    g = f"; {', '.join(glob)} one value at every interface" if glob else ""
    return (f"every scheme v_j = u_j + C_{{j+1/2}} (u_j+1 - u_j) - D_{{j-1/2}} (u_j - u_j-1) on the periodic grid "
            f"with {coef} at quantities meeting {conds or '(no conditions)'} at each interface{g}, {says}")


ASSUMES = ("one explicit step on the periodic grid (Harten's lemma holds as well for data of compact support, by "
           "embedding them in a periodic grid larger than their support plus the stencil); at each interface the "
           "quantities are any point of the stated conditions, chosen in any way (they may depend on the data)")


def tvd_check(spec: dict) -> dict:
    """tvd_incremental_form: every scheme of the class is TVD (Harten's lemma)."""
    return _decide(spec, "tvd")


def max_check(spec: dict) -> dict:
    """max_principle_incremental_form: every scheme of the class keeps the local maximum principle."""
    return _decide(spec, "max")


def _decide(spec: dict, prop: str) -> dict:
    check, key, lean, says, why = _PROPS[prop]
    cfg = spec.get("claims", {}).get(key)
    if cfg is None:
        return result(check, NOT_APPLICABLE, f"incremental form ({key})", f"no class claim (claims.{key})")
    claim = _claim(cfg, says)
    try:
        m = read(cfg)
    except ValueError as ex:
        return result(check, UNKNOWN, claim, f"malformed class: {ex}")
    conds, tg = targets(m, prop)
    if empty(m["conds"]):
        return ill_posed(check, claim, "empty class: the conditions have no solution (exact LP relaxation with the "
                                       "pairwise products infeasible), so the claim is about no scheme",
                         {"empty_class": "exact LP infeasible"}, [ASSUMES])
    names = sorted(_names(m) | set().union(*(P.variables(p) for p, _ in conds)))
    certs, failed = {}, []
    for label, p in tg:
        cert = farkas(conds, p)
        if cert is None:
            s = sturm(conds, p)
            if s is not None and s["nonneg"]:
                cert = {"method": "Sturm", "name": s["name"], "polynomial >= 0": P.show(p),
                        "certificate": _jsonable(s["certificate"])}
            elif s is not None:
                x0 = s["counterexample"]["x"]
                x = _inside(x0, s["interval"], lambda q: _in_K(conds, {s["name"]: q}) and _value(p, {s["name"]: q}) < 0)
                failed.append((label, p, {s["name"]: x} if x is not None else None))
                continue
        if cert is None:
            # a violating point first: when there is one no certificate exists, and the degree-3 rows are costly
            z = violating_point(conds, p, names)
            if z is None and MAX_DEGREE >= 3 and _degree(p) >= 2:
                cert = farkas(conds, p, MAX_DEGREE)
            if cert is None:
                failed.append((label, p, z))
                continue
        certs[label] = cert
    if not failed:
        x = member_of_K(m["conds"], sorted(_names(m)))
        if x is None:
            return result(check, UNKNOWN, claim, "every target has a certificate, but no point of the conditions was "
                          "found, so the class may be empty (then the claim is vacuous)", {"certificates": certs},
                          [ASSUMES])
        return result(check, VERIFIED, claim,
                      f"the conditions imply every hypothesis of {lean} ({len(certs)} targets: "
                      f"{', '.join(certs)}; each certified exactly: "
                      + ", ".join(f"{k} by {c['method']}" for k, c in certs.items())
                      + f"), so {why}; a point of the class: "
                      + ", ".join(f"{k} = {q}" for k, q in sorted(x.items())),
                      {"certificates": certs, "member": {k: str(q) for k, q in sorted(x.items())}}, [ASSUMES])
    ren = second_copy(m) if prop == "max" else {}
    for label, p, z in failed:
        if z is None:
            continue
        x = {v: z[v] for v in _names(m) if v in z}
        x = {v: x.get(v, Fraction(0)) for v in _names(m)}
        y = None
        if prop == "max" and any(w in z for w in ren.values()):
            y = {v: (z.get(ren[v], Fraction(0)) if v in ren else x[v]) for v in _names(m)}
        ce = counterexample(m, prop, x, y)
        if ce is None:
            continue
        if not replay_counterexample(cfg, prop, ce):
            return unconfirmed(check, "replay_counterexample does not reproduce the points, the coefficients or the "
                               "step", claim, {"certificates": certs}, [ASSUMES])
        at = ", ".join(f"{k} = {q}" for k, q in sorted(z.items()))
        tail = (f"raises TV in one step: {ce['TV(u)']} -> {ce['TV(v)']}" if prop == "tvd" else
                f"puts v_{ce['i']} = {ce['v_i']} outside [{ce['stencil min']}, {ce['stencil max']}], the range of its "
                "stencil, in one step")
        return result(check, REFUTED, claim,
                      f"{label} fails at {at} (a point of the conditions), and the member of the class with those "
                      f"coefficients ({'constant' if y is None else 'the two points alternating'}) {tail}",
                      {"counterexample": ce, "certificates": certs}, [ASSUMES])
    return result(check, UNKNOWN, claim,
                  f"not implied by a certificate found here: {', '.join(lab for lab, _, _ in failed)}; no exact "
                  "violating point of the conditions found on the candidates tried (the lemma is sufficient only: "
                  "this alone refutes nothing)", {"certificates": certs}, [ASSUMES])


def _jsonable(x):
    if isinstance(x, Fraction):
        return str(x)
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    return x
