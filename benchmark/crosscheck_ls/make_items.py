"""Build the shared item set of the limiter / stencil cross-check (development, not a result).

    uv run python benchmark/crosscheck_ls/make_items.py      # writes items.jsonl, objects.json, items.sha256 here

Standard library only. Deterministic: every random choice comes from random.Random(f"{SEED}:<object>:<op>"), and the
candidate lists are built in a fixed traversal order before the draw.

THE OBJECTS. Limiters (L) are expression trees in the JSON syntax of secondmethod/secondmethod_limiter.py
({"const": text}, {"var": "r"}, {"add"|"sub"|"mul"|"div": [x, y]}, {"neg"|"abs": x}, {"min"|"max": [x, y, ...]});
run.py renders the same tree as text for physverify/phi_box.py. Stencils (S) are {"weights": {k: [c_k0, c_k1, ...]},
"nu_range": [lo, hi]} for u_i^{n+1} = sum_k c_k(nu) u_{i+k}^n, c_k(nu) = sum_j c_kj nu^j (u_t + a u_x = 0, a > 0),
the input layout of both physverify/stencil_box.py and secondmethod/secondmethod_stencil.py. Every constant is
defined exactly (a Fraction); integers are structural (never rounded, never mutated by the digit operators).

THE ITEMS (one JSON line each; `id` names it):
* exact:  every constant as "n" or "p/q";
* short:  the terminating non-integer constants written as their shortest decimal ("0.5", "1.25"), the others as
          "p/q" (how code often prints them; under typed_entry with S = 6 these decimals are exact, so this variant
          is what the RAW-vs-TYPED probe of run.py can flip). Only for objects with such a constant;
* round:  every non-integer constant rounded half-even to 6, 10 and 15 places after the point (only for objects
          with a non-integer constant; the others' "rounded copy" is the exact item itself, counted not_applicable);
* mutant: seeded perturbations of the 15-place copy (of the exact item when nothing rounds), PER_OPERATOR per
          object per operator, using ONLY the operators in OPERATORS_L / OPERATORS_S. A shortfall (fewer eligible
          places than PER_OPERATOR) is counted in objects.json["not_applicable"], never skipped silently.
  - scale:     one decimal constant times (1 + 10^-6), rounded back to its places;
  - typo3/8/12: the digit at place k after the point replaced by another digit;
  - transpose: two adjacent, different digits after the point swapped;
  - sign:      the sign of one nonzero decimal constant flipped;
  - swap:      two decimal constants with different values exchanged, but never two that a linear invariant ties:
               limiters: the two must lie in different arguments of their min/max (a swap inside one affine
               argument a + b r -> b + a r keeps its value at r = 1); stencils: the two must multiply different
               powers of nu (a swap inside one power keeps sum_k c_k, the row sum);
  - L only: bp (move a breakpoint: scale by (1 + 10^-6) a constant that is a whole argument of a min/max, the
            clamp levels, integers included; the moved constant is written with 15 places), slope (change a slope
            constant: a constant multiplying r directly, times (1 + 10^-3), 15 places), clamp (drop one argument of
            one min/max: a syntactic edit; a min/max left with one argument becomes that argument);
  - S only: shift (move one offset row k to k + 1 or k - 1, onto an offset not in the stencil; it keeps sum_k c_k).
  Never generated (reserved for round 2): a last-printed-digit +-1 change ("ulp_1"; any single-constant edit whose
  change is exactly one unit in the last written place is dropped from the candidates), and paired edits that keep
  an invariant (c_j += d, c_k -= d; breakpoint moves that keep phi continuous through a second constant;
  row-sum-preserving weight pairs). tests/test_crosscheck_ls.py checks both on the committed items.
* properties: limiters L1..L4 (physverify/phi_box.py); stencils {"order": p} for p = known, known + 1 and
  known - 1 (>= 1), "positive", "von_neumann", "tvd" (physverify/stencil_box.py).

`key` is the textbook verdict of the exact object (KEYS, derived by hand in the comments) on exact and short items;
on rounded copies only a VERIFIED key carries over (the exact object lies in the box). Mutants have no key.
"""

from __future__ import annotations

import hashlib
import json
import random
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 20261203
DIGITS = (6, 10, 15)
PER_OPERATOR = 3
COMMON_OPS = ("scale", "typo3", "typo8", "typo12", "transpose", "sign", "swap")
OPERATORS_L = COMMON_OPS + ("bp", "slope", "clamp")
OPERATORS_S = COMMON_OPS + ("shift",)
FORBIDDEN_OPS = ("ulp_1", "ulp1", "pair", "paired", "rowsum", "continuous_bp")
PROPS_L = ("L1", "L2", "L3", "L4")


# ---------------------------------------------------------------- exact rounding

def round_places(x: F, d: int) -> str:
    """x rounded half-even to d places after the point, as text with exactly d places (exact)."""
    y = F(x) * 10 ** d
    n = y.numerator // y.denominator
    frac = y - n
    if frac > F(1, 2) or (frac == F(1, 2) and n % 2 == 1):
        n += 1
    sign = "-" if n < 0 else ""
    ip, fp = divmod(abs(n), 10 ** d)
    return f"{sign}{ip}.{str(fp).zfill(d)}"


def exact_text(x: F) -> str:
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def terminates(x: F) -> bool:
    d = F(x).denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1


def short_text(x: F) -> str:
    """The shortest decimal of a terminating non-integer x ("0.5", "-1.25")."""
    k = 1
    while (F(x) * 10 ** k).denominator != 1:
        k += 1
    return round_places(x, k)


def places(t: str) -> int:
    return len(t.split(".")[1]) if "." in t else 0


# ---------------------------------------------------------------- limiter trees

def C(x):
    return {"const": F(x)}


R, A, B = {"var": "r"}, {"var": "a"}, {"var": "b"}


def ADD(x, y): return {"add": [x, y]}            # noqa: E302,E704
def SUB(x, y): return {"sub": [x, y]}            # noqa: E302,E704
def MUL(x, y): return {"mul": [x, y]}            # noqa: E302,E704
def DIV(x, y): return {"div": [x, y]}            # noqa: E302,E704
def ABS(x): return {"abs": x}                    # noqa: E302,E704
def MIN(*xs): return {"min": list(xs)}           # noqa: E302,E704
def MAX(*xs): return {"max": list(xs)}           # noqa: E302,E704


def _2(v):
    return MUL(C(2), v)


h = F(1, 2)
LIMITERS = {
    # P. L. Roe, Characteristic-based schemes for the Euler equations, Annu. Rev. Fluid Mech. 18 (1986) 337-365
    "minmod": dict(form="phi", ref="minmod, Roe (1986)", tree=MAX(C(0), MIN(C(1), R))),
    # P. L. Roe, Some contributions to the modelling of discontinuous flows, Lect. Appl. Math. 22 (1985) 163-193
    "superbee": dict(form="phi", ref="superbee, Roe (1985)", tree=MAX(C(0), MIN(_2(R), C(1)), MIN(R, C(2)))),
    # B. van Leer, Towards the ultimate conservative difference scheme III, J. Comput. Phys. 23 (1977) 263-275
    "mc": dict(form="phi", ref="monotonized central, van Leer (1977)",
               tree=MAX(C(0), MIN(_2(R), MUL(C(h), ADD(C(1), R)), C(2)))),
    # B. van Leer, Towards the ultimate conservative difference scheme II, J. Comput. Phys. 14 (1974) 361-370
    "vanleer": dict(form="phi", ref="van Leer (1974)", tree=DIV(ADD(R, ABS(R)), ADD(C(1), ABS(R)))),
    # G. D. van Albada, B. van Leer, W. W. Roberts, A comparative study of computational methods in cosmic gas
    # dynamics, Astron. Astrophys. 108 (1982) 76-84
    "vanalbada": dict(form="phi", ref="van Albada et al. (1982), classic (r^2 + r)/(r^2 + 1)",
                      tree=DIV(ADD(MUL(R, R), R), ADD(MUL(R, R), C(1)))),
    "vanalbada_clip": dict(form="phi", ref="van Albada et al. (1982), clipped max(0, r)(r + 1)/(r^2 + 1)",
                           tree=DIV(MUL(MAX(C(0), R), ADD(R, C(1))), ADD(MUL(R, R), C(1)))),
    # B. Koren, A robust upwind discretization method for advection, diffusion and source terms (1993), in
    # Numerical Methods for Advection-Diffusion Problems, Vieweg, 117-138
    "koren": dict(form="phi", ref="Koren (1993), min(2r, 1/3 + 2r/3, 2)",
                  tree=MAX(C(0), MIN(_2(R), ADD(C(F(1, 3)), MUL(C(F(2, 3)), R)), C(2)))),
    # N. P. Waterson, H. Deconinck, A unified approach to the design and application of bounded higher-order
    # convection schemes, VKI preprint 1995-21 (1995)
    "ospre": dict(form="phi", ref="ospre, Waterson and Deconinck (1995), 1.5 (r^2 + r)/(r^2 + r + 1)",
                  tree=DIV(MUL(C(F(3, 2)), ADD(MUL(R, R), R)), ADD(ADD(MUL(R, R), R), C(1)))),
    # F. S. Lien, M. A. Leschziner, Upstream monotonic interpolation for scalar transport with application to complex
    # turbulent flows, Int. J. Numer. Meth. Fluids 19 (1994) 527-548
    "umist": dict(form="phi", ref="UMIST, Lien and Leschziner (1994)",
                  tree=MAX(C(0), MIN(_2(R), ADD(C(F(1, 4)), MUL(C(F(3, 4)), R)),
                                     ADD(C(F(3, 4)), MUL(C(F(1, 4)), R)), C(2)))),
    # P. H. Gaskell, A. K. C. Lau, Curvature-compensated convective transport: SMART, a new boundedness-preserving
    # transport algorithm, Int. J. Numer. Meth. Fluids 8 (1988) 617-641
    "smart": dict(form="phi", ref="SMART, Gaskell and Lau (1988), min(2r, 1/4 + 3r/4, 4)",
                  tree=MAX(C(0), MIN(_2(R), ADD(C(F(1, 4)), MUL(C(F(3, 4)), R)), C(4)))),
    # slope forms L(a, b) (normalisation rows): phi(r) = L(r, 1); twins are the phi forms above
    "minmod_slope": dict(form="slope", twin="minmod", ref="minmod slope limiter",
                         tree=ADD(MAX(C(0), MIN(A, B)), MIN(C(0), MAX(A, B)))),
    "mc_slope": dict(form="slope", twin="mc", ref="MC slope limiter",
                     tree=ADD(MAX(C(0), MIN(_2(A), MUL(C(h), ADD(A, B)), _2(B))),
                              MIN(C(0), MAX(_2(A), MUL(C(h), ADD(A, B)), _2(B))))),
    "superbee_slope": dict(form="slope", twin="superbee", ref="superbee slope limiter (maxmod of two minmods)",
                           tree=ADD(MAX(C(0), MIN(_2(A), B), MIN(A, _2(B))),
                                    MIN(C(0), MAX(_2(A), B), MAX(A, _2(B))))),
    "vanleer_slope": dict(form="slope", twin="vanleer", ref="van Leer slope limiter (a|b| + |a|b)/(|a| + |b|)",
                          tree=DIV(ADD(MUL(A, ABS(B)), MUL(ABS(A), B)), ADD(ABS(A), ABS(B)))),
}
V_, R_ = "VERIFIED", "REFUTED"
# Keys of the exact phi forms (L1, L2, L3, L4), by hand:
#   minmod, superbee, MC, van Leer: all four hold (Sweby's region, phi(1) = 1, symmetric, between minmod and
#     superbee); the derivations are those of secondmethod_limiter.py's self-test table.
#   van Albada classic, ospre: (r^2 + r) < 0 on (-1, 0) with a positive denominator, so phi < 0 there: L1, L4
#     fail; phi(1) = 1 (ospre: 1.5 * 2/3); phi(1/r) r = (1 + r)/(1 + r^2) r ... = phi(r): symmetric.
#   van Albada clipped: 0 for r <= 0; on r > 0 (r^2 + r)/(r^2 + 1) <= 2r iff r + 1 <= 2r^2 + 2, <= 2 iff
#     r^2 - r + 2 >= 0; >= r iff r <= 1, <= 1 iff r <= 1, so L4 on both sides; L3 as the classic one.
#   Koren: L3 fails at r = 1/2 (phi(1/2) = 2/3, phi(2)/2 = 5/6); L1, L2, L4 hold (self-test table).
#   UMIST: the argument set {2r, 1/4 + 3r/4, 3/4 + r/4, 2} is mapped to itself by r phi(1/r): symmetric; every
#     argument is >= r and the two affine ones <= 1 on (0, 1], all >= 1 and 3/4 + r/4 <= r on [1, inf): L1..L4 hold.
#   SMART: phi = 4 for r >= 5 > 2: L1, L4 fail; phi(1) = min(2, 1, 4) = 1; L3 fails at r = 10 (phi(10) = 4,
#     10 phi(1/10) = min(2, 3.25, 40) = 2).
KEYS_L = {"minmod": "VVVV", "superbee": "VVVV", "mc": "VVVV", "vanleer": "VVVV", "vanalbada": "RVVR",
          "vanalbada_clip": "VVVV", "koren": "VVRV", "ospre": "RVVR", "umist": "VVVV", "smart": "RVRR"}

# ---------------------------------------------------------------- stencils


def _w(**rows):
    return {str(int(k.replace("m", "-").replace("p", ""))): [F(x) for x in v] for k, v in rows.items()}


q = F(1, 4)
STENCILS = {
    # first-order upwind (Courant, Isaacson, Rees 1952); R. J. LeVeque, Finite Volume Methods for Hyperbolic
    # Problems (CUP 2002), section 4.8
    "upwind": dict(ref="upwind, LeVeque (2002) 4.8", known=1, nu=[0, 1], w=_w(m1=[0, 1], p0=[1, -1])),
    # P. Lax, B. Wendroff, Systems of conservation laws, Comm. Pure Appl. Math. 13 (1960) 217-237;
    # LeVeque (2002) 6.1: c_{-1} = (nu + nu^2)/2, c_0 = 1 - nu^2, c_1 = (nu^2 - nu)/2
    "lw": dict(ref="Lax-Wendroff on [0, 1]", known=2, nu=[0, 1],
               w=_w(m1=[0, h, h], p0=[1, 0, -1], p1=[0, -h, h])),
    "lw_11": dict(ref="Lax-Wendroff on [0, 11/10] (beyond its CFL limit)", known=2, nu=[0, F(11, 10)],
                  w=_w(m1=[0, h, h], p0=[1, 0, -1], p1=[0, -h, h])),
    # forward time, centred space; LeVeque (2002) 4.6 (unstable for every nu > 0)
    "ftcs": dict(ref="FTCS, LeVeque (2002) 4.6", known=1, nu=[0, 1], w=_w(m1=[0, h], p0=[1], p1=[0, -h])),
    # P. Lax, Weak solutions of nonlinear hyperbolic equations and their numerical computation, CPAM 7 (1954);
    # LeVeque (2002) 4.6: c_{-1} = (1 + nu)/2, c_1 = (1 - nu)/2
    "lf": dict(ref="Lax-Friedrichs, LeVeque (2002) 4.6", known=1, nu=[0, 1], w=_w(m1=[h, h], p1=[h, -h])),
    # R. M. Beam, R. F. Warming, An implicit finite-difference algorithm for hyperbolic systems in
    # conservation-law form, J. Comput. Phys. 22 (1976) 87-110; LeVeque (2002) 6.1:
    # c_{-2} = (nu^2 - nu)/2, c_{-1} = 2 nu - nu^2, c_0 = 1 - 3 nu/2 + nu^2/2
    "bw": dict(ref="Beam-Warming on [0, 2]", known=2, nu=[0, 2],
               w=_w(m2=[0, -h, h], m1=[0, 2, -1], p0=[1, F(-3, 2), h])),
    # J. E. Fromm, A method for reducing dispersion in convective difference schemes, J. Comput. Phys. 3 (1968)
    # 176-189; LeVeque (2002) 6.1 (the average of Lax-Wendroff and Beam-Warming)
    "fromm": dict(ref="Fromm on [0, 1]", known=2, nu=[0, 1],
                  w=_w(m2=[0, -q, q], m1=[0, F(5, 4), -q], p0=[1, F(-3, 4), -q], p1=[0, -q, q])),
    # downwind: u_i - nu (u_{i+1} - u_i); unstable for nu > 0 (LeVeque (2002) 4.8, the wrong-way upwind)
    "downwind": dict(ref="downwind", known=1, nu=[0, 1], w=_w(p0=[1, 1], p1=[0, -1])),
}
# Keys of the exact stencils ({"order": p} from `known`; positive, von_neumann, tvd), by hand:
#   upwind, LF on [0, 1]: convex combinations (c_k >= 0, sum 1): positive, TVD; |g| <= 1 (CFL): von Neumann.
#   LW [0, 1]: c_1 = (nu^2 - nu)/2 < 0 on (0, 1): not positive, not TVD; |g|^2 = 1 - 4 nu^2 (1 - nu^2) s^4 <= 1.
#   LW [0, 11/10]: |g|^2 > 1 at theta = pi for nu > 1: not stable; not positive, not TVD.
#   FTCS: |g|^2 = 1 + nu^2 sin^2 > 1; c_1 = -nu/2 < 0.  downwind: |g(pi)| = 1 + 2 nu > 1; c_1 = -nu < 0.
#   BW [0, 2]: stable for 0 <= nu <= 2; c_{-2} = (nu^2 - nu)/2 < 0 on (0, 1): not positive, not TVD.
#   Fromm [0, 1]: stable for 0 <= nu <= 1; c_1 = (nu^2 - nu)/4 < 0 on (0, 1): not positive, not TVD.
KEYS_S = {"upwind": "VVV", "lw": "RVR", "lw_11": "RRR", "ftcs": "RRR", "lf": "VVV", "bw": "RVR",
          "fromm": "RVR", "downwind": "RRR"}


def props_s(known):
    return [{"order": p} for p in (known, known + 1, known - 1) if p >= 1] + ["positive", "von_neumann", "tvd"]


def key_s(name, prop):
    if isinstance(prop, dict):
        return V_ if prop["order"] <= STENCILS[name]["known"] else R_
    return {"V": V_, "R": R_}[KEYS_S[name][("positive", "von_neumann", "tvd").index(prop)]]


def key_l(name, prop):
    base = LIMITERS[name].get("twin", name)
    return {"V": V_, "R": R_}[KEYS_L[base][PROPS_L.index(prop)]]


def prop_tag(prop):
    return f"order{prop['order']}" if isinstance(prop, dict) else prop


# ---------------------------------------------------------------- rendering an object at a variant

def render_tree(t, how):
    """The tree with every constant as text: how(Fraction) -> text."""
    (k, v), = t.items()
    if k == "const":
        return {"const": how(v)}
    if k == "var":
        return {"var": v}
    if k in ("neg", "abs"):
        return {k: render_tree(v, how)}
    return {k: [render_tree(x, how) for x in v]}


def render_weights(w, how):
    return {k: [how(x) for x in row] for k, row in w.items()}


def consts_of(obj_exact):
    """Every exact constant of an object."""
    if "tree" in obj_exact:
        out = []

        def walk(t):
            (k, v), = t.items()
            if k == "const":
                out.append(v)
            elif k in ("neg", "abs"):
                walk(v)
            elif k != "var":
                for x in v:
                    walk(x)
        walk(obj_exact["tree"])
        return out
    return [x for row in obj_exact["w"].values() for x in row]


def how_exact(x):
    return exact_text(x)


def how_short(x):
    return short_text(x) if x.denominator != 1 and terminates(x) else exact_text(x)


def how_round(d):
    return lambda x: exact_text(x) if x.denominator == 1 else round_places(x, d)


# ---------------------------------------------------------------- leaves, paths, edits

def leaves(t, path=(), group=()):
    """[(path, text, group, role)] of the const leaves in traversal order. group = the path to the nearest min/max
    argument above the leaf (or () ), role: "clamp" if the leaf is a whole min/max argument, "slope" if it multiplies
    the variable r (or a, b) directly, else ""."""
    (k, v), = t.items()
    if k == "const":
        return [(path, v, group, "")]
    if k == "var":
        return []
    if k in ("neg", "abs"):
        return leaves(v, path + (k,), group)
    out = []
    for i, x in enumerate(v):
        sub = path + (k, i)
        g = sub if k in ("min", "max") else group
        if k in ("min", "max") and "const" in x:
            out.append((sub, x["const"], g, "clamp"))
        elif k == "mul" and "const" in x and "var" in v[1 - i]:
            out.append((sub, x["const"], g, "slope"))
        else:
            out += leaves(x, sub, g)
    return out


def get_at(t, path):
    for p in path:
        t = t[p]
    return t


def set_at(t, path, new):
    t = json.loads(json.dumps(t))
    if not path:
        return new
    parent = get_at(t, path[:-1])
    parent[path[-1]] = new
    return t


def minmax_nodes(t, path=()):
    (k, v), = t.items()
    out = []
    if k in ("min", "max"):
        out.append((path, len(v)))
    if k in ("neg", "abs"):
        out += minmax_nodes(v, path + (k,))
    elif k not in ("const", "var"):
        for i, x in enumerate(v):
            out += minmax_nodes(x, path + (k, i))
    return out


def is_ulp1(old: str, new: str) -> bool:
    """A last-printed-digit +-1 change: the values differ by exactly one unit in old's last written place."""
    try:
        d = places(old)
        return abs(F(new) - F(old)) == F(1, 10 ** d) and places(new) == d
    except (ValueError, ZeroDivisionError):
        return False


def digit_edit(txt, op, rng):
    """The edited text of a decimal under typo<k> / transpose / scale, or None when op does not apply."""
    neg = txt.startswith("-")
    body = txt[1:] if neg else txt
    ip, fr = body.split(".")
    if op.startswith("typo"):
        k = int(op[4:])
        if len(fr) < k:
            return None
        d = rng.choice([c for c in "0123456789" if c != fr[k - 1]])
        new = f"{ip}.{fr[:k - 1]}{d}{fr[k:]}"
    elif op == "transpose":
        js = [j for j in range(len(fr) - 1) if fr[j] != fr[j + 1]]
        if not js:
            return None
        j = rng.choice(js)
        new = f"{ip}.{fr[:j]}{fr[j + 1]}{fr[j]}{fr[j + 2:]}"
    else:
        raise ValueError(op)
    return ("-" if neg else "") + new


def eligible_digit(txt, op):
    if "." not in txt:
        return False
    fr = txt.lstrip("-").split(".")[1]
    if op.startswith("typo"):
        return len(fr) >= int(op[4:])
    if op == "transpose":
        return any(fr[j] != fr[j + 1] for j in range(len(fr) - 1))
    if op == "scale":
        new = round_places(F(txt) * (1 + F(1, 10 ** 6)), len(fr))
        return F(txt) != 0 and new != txt and not is_ulp1(txt, new)
    if op == "sign":
        return F(txt) != 0
    return False


def scaled(txt, factor, nplaces):
    return round_places(F(txt) * factor, nplaces)


# ---------------------------------------------------------------- mutants

def mutate_tree(tree, op, rng):
    """Up to PER_OPERATOR mutants of a limiter tree: ([(new tree, record)], shortfall)."""
    lv = leaves(tree)
    dec = [(p, t, g) for p, t, g, _ in lv if "." in t]
    out = []
    if op in ("scale", "typo3", "typo8", "typo12", "transpose", "sign"):
        cands = [(p, t) for p, t, g in dec if eligible_digit(t, op)]
        for p, t in rng.sample(cands, min(PER_OPERATOR, len(cands))):
            if op == "sign":
                new_node = {"neg": {"const": t}}
                rec = {"op": op, "where": list(p), "from": t, "to": f"-({t})"}
            else:
                nt = scaled(t, 1 + F(1, 10 ** 6), places(t)) if op == "scale" else digit_edit(t, op, rng)
                if is_ulp1(t, nt):
                    raise AssertionError("ulp_1 edit generated")
                new_node = {"const": nt}
                rec = {"op": op, "where": list(p), "from": t, "to": nt}
            out.append((set_at(tree, p, new_node), rec))
    elif op == "swap":
        cands = [(a, b) for i, a in enumerate(dec) for b in dec[i + 1:] if F(a[1]) != F(b[1]) and a[2] != b[2]]
        for (pa, ta, _), (pb, tb, _) in rng.sample(cands, min(PER_OPERATOR, len(cands))):
            t2 = set_at(set_at(tree, pa, {"const": tb}), pb, {"const": ta})
            out.append((t2, {"op": op, "where": [list(pa), list(pb)], "from": [ta, tb], "to": [tb, ta]}))
    elif op in ("bp", "slope"):
        factor, role = (1 + F(1, 10 ** 6), "clamp") if op == "bp" else (1 + F(1, 10 ** 3), "slope")
        cands = [(p, t) for p, t, g, r in lv if r == role and F(t) != 0
                 and scaled(t, factor, 15) != t and not is_ulp1(t, scaled(t, factor, 15))]
        for p, t in rng.sample(cands, min(PER_OPERATOR, len(cands))):
            nt = scaled(t, factor, 15)
            out.append((set_at(tree, p, {"const": nt}), {"op": op, "where": list(p), "from": t, "to": nt}))
    elif op == "clamp":
        cands = [(p, i) for p, n in minmax_nodes(tree) for i in range(n)]
        for p, i in rng.sample(cands, min(PER_OPERATOR, len(cands))):
            node = get_at(tree, p)
            (k, args), = node.items()
            rest = [a for j, a in enumerate(args) if j != i]
            new = rest[0] if len(rest) == 1 else {k: rest}
            out.append((set_at(tree, p, new), {"op": op, "where": list(p), "dropped": i, "from": node, "to": new}))
    else:
        raise ValueError(op)
    return out, PER_OPERATOR - len(out)


def mutate_weights(w, op, rng):
    pos = [(k, j, t) for k in sorted(w, key=int) for j, t in enumerate(w[k]) if "." in t]
    out = []

    def setw(k, j, v, base=None):
        n = json.loads(json.dumps(base or w))
        n[k][j] = v
        return n
    if op in ("scale", "typo3", "typo8", "typo12", "transpose", "sign"):
        cands = [(k, j, t) for k, j, t in pos if eligible_digit(t, op)]
        for k, j, t in rng.sample(cands, min(PER_OPERATOR, len(cands))):
            if op == "sign":
                nt = t[1:] if t.startswith("-") else "-" + t
            elif op == "scale":
                nt = scaled(t, 1 + F(1, 10 ** 6), places(t))
            else:
                nt = digit_edit(t, op, rng)
            if is_ulp1(t, nt):
                raise AssertionError("ulp_1 edit generated")
            out.append((setw(k, j, nt), {"op": op, "where": [k, j], "from": t, "to": nt}))
    elif op == "swap":
        cands = [(a, b) for i, a in enumerate(pos) for b in pos[i + 1:] if a[1] != b[1] and F(a[2]) != F(b[2])]
        for (ka, ja, ta), (kb, jb, tb) in rng.sample(cands, min(PER_OPERATOR, len(cands))):
            n = setw(kb, jb, ta, setw(ka, ja, tb))
            out.append((n, {"op": op, "where": [[ka, ja], [kb, jb]], "from": [ta, tb], "to": [tb, ta]}))
    elif op == "shift":
        cands = [(k, s) for k in sorted(w, key=int) for s in (-1, 1) if str(int(k) + s) not in w]
        for k, s in rng.sample(cands, min(PER_OPERATOR, len(cands))):
            n = {kk: v for kk, v in w.items() if kk != k}
            n[str(int(k) + s)] = w[k]
            n = {kk: n[kk] for kk in sorted(n, key=int)}
            out.append((n, {"op": op, "where": k, "from": k, "to": str(int(k) + s)}))
    else:
        raise ValueError(op)
    return out, PER_OPERATOR - len(out)


# ---------------------------------------------------------------- build

def build():
    items, na, objs = [], [], []

    def add_l(name, variant, digits, op, mut, tree, k=0):
        L = LIMITERS[name]
        tag = variant if variant in ("exact", "short") else f"r{digits}"
        if op != "none":
            tag += f"/{op}#{k}"
        objs.append({"type": "L", "name": name, "variant": variant, "digits": digits, "operator": op,
                     "object_id": f"L/{name}/{tag}"})
        for prop in PROPS_L:
            key = None
            if op == "none":
                kk = key_l(name, prop)
                key = kk if variant in ("exact", "short") or kk == V_ else None
            items.append({"id": f"L/{name}/{tag}/{prop}", "type": "L", "source": name, "form": L["form"],
                          "twin": L.get("twin"), "variant": variant, "digits": digits, "operator": op,
                          "mutation": mut, "property": prop, "key": key,
                          "raw": {"phi": tree, "form": L["form"]}})

    def add_s(name, variant, digits, op, mut, w, k=0):
        S = STENCILS[name]
        tag = variant if variant in ("exact", "short") else f"r{digits}"
        if op != "none":
            tag += f"/{op}#{k}"
        objs.append({"type": "S", "name": name, "variant": variant, "digits": digits, "operator": op,
                     "object_id": f"S/{name}/{tag}"})
        for prop in props_s(S["known"]):
            key = None
            if op == "none":
                kk = key_s(name, prop)
                key = kk if variant in ("exact", "short") or kk == V_ else None
            items.append({"id": f"S/{name}/{tag}/{prop_tag(prop)}", "type": "S", "source": name, "variant": variant,
                          "digits": digits, "operator": op, "mutation": mut, "property": prop, "key": key,
                          "known_order": S["known"] if op == "none" and variant in ("exact", "short") else None,
                          "raw": {"weights": w, "nu_range": [exact_text(F(x)) for x in S["nu"]]}})

    for name, L in LIMITERS.items():
        cs = consts_of(L)
        nonint = any(c.denominator != 1 for c in cs)
        add_l(name, "exact", None, "none", None, render_tree(L["tree"], how_exact))
        if any(c.denominator != 1 and terminates(c) for c in cs):
            add_l(name, "short", None, "none", None, render_tree(L["tree"], how_short))
        else:
            na.append({"object": f"L/{name}", "what": "short", "why": "no terminating non-integer constant"})
        if nonint:
            for d in DIGITS:
                add_l(name, "round", d, "none", None, render_tree(L["tree"], how_round(d)))
        else:
            na.append({"object": f"L/{name}", "what": "rounded copies (6, 10, 15)",
                       "why": "integer constants only: the rounded copy is the exact item"})
        if L["form"] == "slope":
            na.append({"object": f"L/{name}", "what": "mutants",
                       "why": "slope forms are normalisation rows only (exact, short, rounded)"})
            continue
        base = render_tree(L["tree"], how_round(15))
        for op in OPERATORS_L:
            rng = random.Random(f"{SEED}:L/{name}:{op}")
            muts, short = mutate_tree(base, op, rng)
            for k, (t, rec) in enumerate(muts):
                add_l(name, "mutant", 15, op, rec, t, k)
            if short:
                na.append({"object": f"L/{name}", "what": f"{op} mutants", "missing": short,
                           "why": "fewer eligible places than PER_OPERATOR"})
    for name, S in STENCILS.items():
        cs = consts_of(S)
        add_s(name, "exact", None, "none", None, render_weights(S["w"], how_exact))
        if any(c.denominator != 1 and terminates(c) for c in cs):
            add_s(name, "short", None, "none", None, render_weights(S["w"], how_short))
        else:
            na.append({"object": f"S/{name}", "what": "short", "why": "no terminating non-integer weight"})
        if any(c.denominator != 1 for c in cs):
            for d in DIGITS:
                add_s(name, "round", d, "none", None, render_weights(S["w"], how_round(d)))
        else:
            na.append({"object": f"S/{name}", "what": "rounded copies (6, 10, 15)",
                       "why": "integer weights only: the rounded copy is the exact item"})
        base = render_weights(S["w"], how_round(15))
        for op in OPERATORS_S:
            rng = random.Random(f"{SEED}:S/{name}:{op}")
            muts, short = mutate_weights(base, op, rng)
            for k, (w, rec) in enumerate(muts):
                add_s(name, "mutant", 15, op, rec, w, k)
            if short:
                na.append({"object": f"S/{name}", "what": f"{op} mutants", "missing": short,
                           "why": "fewer eligible places than PER_OPERATOR"})
    return items, na, objs


def jsonable(x):
    if isinstance(x, F):
        return exact_text(x)
    if isinstance(x, dict):
        return {k: jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    return x


def main():
    items, na, objs = build()
    ids = [it["id"] for it in items]
    assert len(ids) == len(set(ids)), "duplicate item ids"
    text = "".join(json.dumps(it, sort_keys=True) + "\n" for it in items)
    (HERE / "items.jsonl").write_text(text)
    sha = hashlib.sha256(text.encode()).hexdigest()
    (HERE / "items.sha256").write_text(f"{sha}  items.jsonl\n")
    meta = {"seed": SEED, "digits": DIGITS, "operators_L": OPERATORS_L, "operators_S": OPERATORS_S,
            "per_operator": PER_OPERATOR, "limiters": {k: jsonable(v) for k, v in LIMITERS.items()},
            "stencils": {k: jsonable({kk: vv for kk, vv in v.items()}) for k, v in STENCILS.items()},
            "keys_L": KEYS_L, "keys_S": KEYS_S, "not_applicable": na, "n_items": len(items),
            "n_objects": len(objs), "items_sha256": sha}
    (HERE / "objects.json").write_text(json.dumps(meta, indent=1, sort_keys=True) + "\n")
    print(f"{len(items)} items, {len(objs)} objects; sha256 {sha}; not applicable: "
          f"{sum(x.get('missing', 1) for x in na)} ({len(na)} records)")


if __name__ == "__main__":
    main()
