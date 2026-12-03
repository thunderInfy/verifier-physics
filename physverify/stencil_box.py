"""Front door for a linear one-dimensional stencil harvested from code, read with box semantics, against one property.
Three verdicts, each certified and re-checked.

INPUT. {"weights": {k: [w_k0, w_k1, ...]}, "nu_range": [lo, hi], "property": {"order": p} | "positive" |
"von_neumann" | "tvd"}: the scheme u_i^{n+1} = sum_k c_k(nu) u_{i+k}^n for u_t + a u_x = 0, nu = a dt/dx, with
c_k(nu) = sum_j w_kj nu^j. Offsets k in -3..3 (OFFSETS; anything else is UNKNOWN, KERNEL-REACH). Each weight is text
(read by typed_entry with S = 6, as for Runge-Kutta tableaux: 6 or more significant digits make a box), an int
or a Fraction; a float is refused. nu_range is exact (a box end is refused) and lo <= hi.

THE PROPERTIES and the exact check each one is routed to, at an exact point (the input, or a witness). For offsets
in -2..2 (the kernel's STENCIL5) the point is handed to the kernel as a scheme spec (flux "u", so a = 1 and nu = lam;
the update is the weighted sum written out exactly); a stencil with an offset at -3 or 3 cannot be written in the
kernel's five names, so it goes through the same kernel mathematics called on the coefficients directly:
  {"order": p}  consistent of order at least p: e_j(nu) = 0 identically for j <= p, where
                e_j = a/(nu j!) ((-nu)^j - sum_k c_k(nu) k^j)   -> linear.truncation_order (claim consistent_order_p);
                offset +-3: the polynomial identities (-nu)^j = sum_k c_k(nu) k^j, j <= p, decided here (exact)
  "positive"    every c_k(nu) >= 0 for nu in [lo, hi]           -> checks.positivity (positive_under_cfl);
                offset +-3: univariate.nonneg_on on each c_k (square-free decomposition + Sturm)
  "von_neumann" |g(theta)|^2 <= 1 for nu in [lo, hi], all theta  -> linear.von_neumann (von_neumann_stable_under_cfl);
                offset +-3: linear's own amplification_squared / _strip / _certify_box (Bernstein boxes) on the
                coefficients, and a rational (nu, z) grid search for a point with |g|^2 > 1
  "tvd"         TV(u^{n+1}) <= TV(u^n) for every periodic u^n and nu in [lo, hi]
                                                                -> tvd_exact below, every offset (tvd_under_cfl)

TVD, THE EXACT CRITERION (since 2026-12-03; before, VERIFIED used only the convex-combination direction, sum c_k = 1
and every c_k >= 0, through linear.tvd_linear). This change was designed AFTER the development cross-check
benchmark/crosscheck_ls had shown us 18 items the second method decided and we left UNKNOWN (12 with an offset at
-3, 6 TVD items with weights not summing to 1); their ids are in benchmark/crosscheck_ls/designed_after.json.
  Theorem. For the linear stencil H u_i = sum_j c_j u_{i+j} (real constants c_j, offsets in [m, M], width
  W = M - m + 1) on a periodic grid of N cells: TV(Hu) <= ||c||_1 TV(u) for every u and every N; and on every grid
  with N >= 2W + 2 there is a u with TV(u) = 2 and TV(Hu) = 2 ||c||_1. So H is TVD (on all such grids) iff
  ||c||_1 = sum_j |c_j| <= 1.
  Proof. Let Du_i = u_{i+1} - u_i. H commutes with shifts, so D(Hu) = H(Du) = sum_j c_j S_j Du (S_j the shift by j),
  and TV(Hu) = ||D(Hu)||_1 <= sum_j |c_j| ||S_j Du||_1 = ||c||_1 TV(u) (triangle inequality; a shift keeps the l1
  norm). Sufficiency follows. Necessity: Du always sums to 0 on a periodic grid, so take Du = delta_0 - delta_K, i.e.
  the single bump u = 1 on cells 1..K, 0 elsewhere, with K = W + 1 and N = 2W + 2 (TV(u) = 2). Then
  D(Hu)_i = c_{-i} - c_{K-i}: the first term lives on i in [-M, -m], the second on [K - M, K - m], and these
  supports are disjoint modulo N because K = W + 1 > W - 1 and N - K = W + 1 > W - 1. Hence
  TV(Hu) = 2 ||c||_1, which exceeds TV(u) = 2 exactly when ||c||_1 > 1.
  Consistency plays no part: an inconsistent stencil (sum_j c_j != 1, e.g. 0.99 times upwind) can be TVD. Every TVD
  verdict therefore carries "consistent": true|false (sum_j c_j(nu) = 1 identically in nu, exact), and a VERIFIED
  on an inconsistent stencil is labelled '... is TVD (total variation does not grow), but the scheme is not
  consistent (weights do not sum to 1) ...'.
  Deciding sum_j |c_j(nu)| <= 1 for all nu in [lo, hi] exactly (tvd_exact). For any sign pattern s in {+1, -1}^n,
  s . c(nu) <= sum_j |c_j(nu)|, with equality when s_j = sign c_j(nu) (any sign where c_j(nu) = 0). So on a closed
  interval J: sum |c_j| <= 1 on J iff 1 - s . c(nu) >= 0 on J for every pattern s in a set that contains, for every
  nu in J, a sign pattern of c(nu). We split [lo, hi] into rational closed pieces with at most one distinct real
  root of prod_j c_j inside each (Sturm isolation on the square-free part, split points never roots), record per
  piece and per c_j the signs it takes ('+' or '-' when c_j has no root inside the open piece, read at an interior
  point; '+-' otherwise) and decide each polynomial inequality 1 - s . c >= 0 on the piece with univariate.nonneg_on
  (square-free decomposition + Sturm, exact). All hold: VERIFIED, the certificate being the pieces with their signs.
  One fails: nonneg_on gives a rational nu0 inside the piece with s . c(nu0) > 1, hence sum |c_j(nu0)| > 1 (a strict
  violation, so always at a rational point; equality, a touching point, is not a violation); REFUTED with the bump
  state above at nu0, its TV after one step evaluated exactly.

BOX SEMANTICS: the printed stencil has the property iff SOME exact stencil in its box (every weight in its own
interval) has it.
* REFUTED, by an interval enclosure over the WHOLE box (exact rational interval arithmetic):
    order: a coefficient of nu^i in (-nu)^j - sum_k c_k(nu) k^j (j <= p), affine in the weights, excludes 0;
    positive: at an exact nu0 in [lo, hi] some c_k(nu0) is < 0 over the box;
    von_neumann: at exact nu0 in [lo, hi] and z0 = cos(theta) in [-1, 1], 1 - |g|^2 = 1 - sum_k c_k^2
      - 2 sum_{k<l} c_k c_l T_{l-k}(z0) is < 0 over the box;
    tvd: at an exact nu0, the bump state's TV after one step (u = 1 on cells 1..W+1 of N = 2W + 2), bounded below
      by sum_i min |enclosure of the i-th difference|, exceeds TV(u) = 2. For an exact stencil the enclosure is the
      exact value 2 sum_k |c_k(nu0)|.
  Candidate points: the counterexamples the exact checks give at the printed values and at the witness candidates,
  then a grid (nu: lo + (hi - lo) j/8; z: -1, -1/2, 0, 1/2, 1).
* VERIFIED: an exact witness, chosen as in rk_box (MAX_WITNESS_CANDIDATES simplest rationals per box weight, then
  its written decimal; at most MAX_WITNESS_POINTS points, rk_box's constants), on which the exact check says
  VERIFIED.
* Otherwise UNKNOWN with the reason (the kernel's reason when there is no box).
"consistent" for a box: the witness's for a VERIFIED; otherwise whether SOME stencil of the box has weights summing
to 1 identically (each power of nu separately: the enclosure of sum_k w_kj contains 1 for j = 0, 0 for j > 0).

THE RE-CHECK. Every VERIFIED and REFUTED certificate is re-checked by physverify/stencil_box_recheck.py (its own
reading of the weights, its own e_j, its own |g|^2 and Bernstein coefficients on the kernel's boxes, its own interval
arithmetic and TV step on the bump state, its own validation of the TVD pieces and patterns); only then is the
verdict printed, else UNKNOWN('certificate failed re-check: ...').

LABELS: "VERIFIED: a stencil in the box has order 2 (witness: c_1[1] = 1/2)", "REFUTED: no stencil in the box is
positive on [0, 1] (...; box per entry: ...)", "VERIFIED: this stencil is TVD on [0, 1]", "UNKNOWN: <reason>".
"""

from __future__ import annotations

import itertools
import time
from fractions import Fraction

from .rk_box import MAX_WITNESS_CANDIDATES, MAX_WITNESS_POINTS, _candidates, _points, _widths
from .schemes import checks, linear
from .schemes import poly as P
from .schemes import univariate as U
from .schemes.checks import NOT_APPLICABLE, REFUTED, UNKNOWN, VERIFIED, result
from .schemes.univariate import jsonable
from .typed_entry import typed_entry

S_DIGITS = 6
NAMES = {-2: "um2", -1: "um1", 0: "u0", 1: "up1", 2: "up2"}       # the kernel's STENCIL5
OFFSETS = range(-3, 4)
MAX_ORDER = 8
# the scheme kind each property is (physverify/claimkinds.py; the door itself is not registered yet)
KINDS = {"order": "consistent_order_p", "positive": "positive_under_cfl",
         "von_neumann": "von_neumann_stable_under_cfl", "tvd": "tvd_under_cfl"}
MAX_SECONDS = 120.0
GRID = 8                     # nu candidates lo + (hi - lo) j / GRID
Z_GRID = tuple(Fraction(x) for x in ("-1", "-1/2", "0", "1/2", "1"))
ZERO, ONE = Fraction(0), Fraction(1)


class Unsupported(ValueError):
    pass


# ---------------------------------------------------------------- reading

def _entry(x, S):
    """(value, lo, hi) of one written weight."""
    if isinstance(x, (bool, float)) or not isinstance(x, (str, int, Fraction)):
        raise Unsupported(f"weight {x!r}: give it as text, an int or a Fraction (a float has no written digits)")
    if not isinstance(x, str):
        return Fraction(x), Fraction(x), Fraction(x)
    try:
        t = typed_entry(x, S)
    except ValueError as ex:
        raise Unsupported(str(ex)) from None
    return (t[1], t[1], t[1]) if t[0] == "exact" else ((t[1] + t[2]) / 2, t[1], t[2])


def read(item: dict, S: int = S_DIGITS) -> dict:
    """{"c": {k: [entries]}, "boxes": [{name, k, j, value, lo, hi, printed}], "lo", "hi", "property"}; an entry
    of c is a Fraction (exact) or the name of a box variable."""
    w = item.get("weights")
    if not isinstance(w, dict) or not w:
        raise Unsupported("weights: a non-empty {offset: [coefficients of nu^0, nu^1, ...]}")
    c, boxes = {}, []
    for key in sorted(w, key=lambda s: int(s)):
        k = int(key)
        if k not in OFFSETS:
            raise Unsupported(f"offset {k}: this door decides offsets -3..3 (KERNEL-REACH)")
        if not isinstance(w[key], list) or not w[key]:
            raise Unsupported(f"weights[{key}]: a non-empty list")
        row = []
        for j, x in enumerate(w[key]):
            v, lo, hi = _entry(x, S)
            if lo == hi:
                row.append(v)
            else:
                name = f"c_{k}[{j}]"
                boxes.append({"name": name, "k": k, "j": j, "value": v, "lo": lo, "hi": hi, "printed": x})
                row.append(name)
        c[k] = row
    r = item.get("nu_range")
    if not isinstance(r, list) or len(r) != 2:
        raise Unsupported("nu_range: [lo, hi]")
    ends = [_entry(x, S) for x in r]
    if any(lo != hi for _, lo, hi in ends):
        raise Unsupported("nu_range: the ends must be exact (a printed box end is not decided)")
    lo, hi = ends[0][0], ends[1][0]
    if lo > hi:
        raise Unsupported(f"nu_range [{lo}, {hi}] is empty")
    prop = item.get("property")
    if isinstance(prop, dict):
        p = prop.get("order")
        if set(prop) != {"order"} or not isinstance(p, int) or isinstance(p, bool) or not 1 <= p <= MAX_ORDER:
            raise Unsupported(f"property {prop!r}: {{'order': p}}, 1 <= p <= {MAX_ORDER}")
    elif prop not in ("positive", "von_neumann", "tvd"):
        raise Unsupported(f"property {prop!r}: {{'order': p}}, 'positive', 'von_neumann' or 'tvd'")
    return {"c": c, "boxes": boxes, "lo": lo, "hi": hi, "property": prop}


def at(c: dict, env: dict) -> dict:
    """The exact weights {k: [Fraction]} with the box variables at env."""
    return {k: [env[x] if isinstance(x, str) else x for x in row] for k, row in c.items()}


# ---------------------------------------------------------------- the kernel at an exact point

def spec_of(cw: dict, lo: Fraction, hi: Fraction, prop) -> dict:
    """A scheme spec of the kernel for u_i^{n+1} = sum_k c_k(nu) u_{i+k}, flux u (a = 1, nu = lam)."""
    terms = []
    for k, row in sorted(cw.items()):
        poly = " + ".join(f"({q})" if j == 0 else f"({q})*lam^{j}" for j, q in enumerate(row) if q)
        if poly:
            terms.append(f"({poly})*{NAMES[k]}")
    claims = ({"consistent_order": prop["order"]} if isinstance(prop, dict) else
              {{"positive": "positive_cfl", "von_neumann": "von_neumann_cfl", "tvd": "tvd_cfl"}[prop]:
               [str(lo), str(hi)]})
    return {"name": "stencil artifact", "pde": {"flux": "u"}, "scheme": {"update": " + ".join(terms) or "0*u0"},
            "claims": claims}


def kernel(cw: dict, lo: Fraction, hi: Fraction, prop) -> dict:
    """The exact check at an exact stencil (module docstring: which one, by property and offsets)."""
    if prop == "tvd":
        return tvd_exact(cw, lo, hi)
    if any(k not in NAMES for k in cw):
        if isinstance(prop, dict):
            return order_wide(cw, prop["order"])
        return {"positive": positive_wide, "von_neumann": von_neumann_wide}[prop](cw, lo, hi)
    spec = spec_of(cw, lo, hi, prop)
    if isinstance(prop, dict):
        return linear.truncation_order(spec)
    return {"positive": checks.positivity, "von_neumann": linear.von_neumann}[prop](spec)


# ---------------------------------------------------------------- offset +-3: the kernel's mathematics, called directly

def _rows(cw: dict) -> dict:
    return {k: U.trim([Fraction(x) for x in row]) for k, row in cw.items()}


def order_wide(cw: dict, p: int) -> dict:
    """Order >= p iff (-nu)^j - sum_k c_k(nu) k^j = 0 identically for j <= p (linear.py's e_j, times nu j!/a)."""
    claim = f"consistent of order {p} (e_j(nu) = 0 for j <= {p})"
    rows = _rows(cw)
    for j in range(p + 1):
        d = U.power([Fraction(0), Fraction(-1)], j)
        for k, row in rows.items():
            d = U.add(d, [x * Fraction(k) ** j for x in row], -1)
        if U.trim(d):
            return result("order_wide", REFUTED, claim, f"(-nu)^{j} - sum_k c_k k^{j} = {U.show(d)} is not 0",
                          {"j": j, "polynomial": U.show(d)})
    return result("order_wide", VERIFIED, claim, f"(-nu)^j - sum_k c_k k^j = 0 identically for j <= {p}")


def positive_wide(cw: dict, lo: Fraction, hi: Fraction) -> dict:
    claim = f"every c_k(nu) >= 0 for nu in [{lo}, {hi}]"
    certs = {}
    for k, row in sorted(_rows(cw).items()):
        d = U.nonneg_on(row, lo, hi)
        certs[f"c_{k}"] = jsonable(d["certificate"])
        if not d["nonneg"]:
            x = d["counterexample"]["x"]
            return result("positive_wide", REFUTED, claim, f"c_{k}({x}) = {U.ev(row, x)} < 0",
                          {"negative": {"k": k, "nu": str(x), "c_k(nu)": str(U.ev(row, x))}})
    return result("positive_wide", VERIFIED, claim, "every c_k >= 0 on the range (square-free + Sturm)",
                  {"nonnegativity": certs})


def von_neumann_wide(cw: dict, lo: Fraction, hi: Fraction) -> dict:
    """linear.von_neumann's certificate and point search on the coefficients themselves (no scheme spec)."""
    claim = f"von Neumann stable: |g(theta)|^2 <= 1 for every theta and every nu in [{lo}, {hi}]"
    c = {}
    for k, row in _rows(cw).items():
        pk: P.Poly = {}
        for j, x in enumerate(row):
            pk = P.add(pk, P.scale(P.power(linear.NU, j), x))
        c[k] = pk
    G = P.add(P.const(1), linear.amplification_squared(c), -1)
    grid = linear._grid(G)
    if grid is None:
        return result("von_neumann_wide", UNKNOWN, claim, "1 - |g|^2 is not a polynomial in nu and z")
    q, factored, _ = linear._strip(grid)
    boxes, failing = linear._certify_box(q, (lo, hi), (Fraction(-1), Fraction(1)))
    wit = {"1 - |g|^2": P.show(G), "factored": factored}
    if boxes is not None:
        wit["certificate"] = {"boxes": boxes, "rule": "every tensor Bernstein coefficient of Q on each box is >= 0, "
                              "and the boxes cover [lo, hi] x [-1, 1]; the stripped factors are >= 0 for z in [-1, 1]"}
        return result("von_neumann_wide", VERIFIED, claim, f"1 - |g|^2 = {factored} with Q >= 0 on "
                      f"{len(boxes)} box(es)", wit)
    nus = list(dict.fromkeys([hi, lo, (lo + hi) / 2] + [lo + (hi - lo) * Fraction(t, 32) for t in range(33)]))
    zs = list(dict.fromkeys([Fraction(0), Fraction(1, 2), Fraction(-1, 2)] + [Fraction(t, 16) for t in range(-16, 17)]))
    pts = [(n, z) for n in nus for z in zs] + [((bn[0] + bn[1]) / 2, (bz[0] + bz[1]) / 2) for bn, bz in failing]
    for n, z in pts:
        v = linear._value(grid, n, z)
        if v < 0:
            wit["counterexample"] = {"nu": str(n), "z = cos(theta)": str(z), "1 - |g|^2": str(v)}
            return result("von_neumann_wide", REFUTED, claim, f"|g|^2 = {1 - v} > 1 at nu = {n}, cos(theta) = {z}",
                          wit)
    return result("von_neumann_wide", UNKNOWN, claim, f"no Bernstein certificate within {linear.MAX_BOXES} boxes "
                  "and no rational point with |g|^2 > 1 found", wit)


# ---------------------------------------------------------------- TVD, the exact criterion sum_k |c_k| <= 1

def consistent(cw: dict) -> bool:
    """sum_k c_k(nu) = 1 identically in nu (exact)."""
    total: list = []
    for row in _rows(cw).values():
        total = U.add(total, row)
    return U.trim(total) == [Fraction(1)]


def consistent_box(c: dict, box: dict) -> bool:
    """Some stencil of the box has sum_k c_k = 1 identically: per power j of nu, the enclosure of sum_k w_kj (each
    weight is in exactly one sum, so the j are independent) contains 1 for j = 0 and 0 for j > 0."""
    width = max((len(row) for row in c.values()), default=0)
    for j in range(max(width, 1)):
        acc = (ZERO, ZERO)
        for row in c.values():
            if j < len(row):
                acc = _iadd(acc, _ival(row[j], box))
        want = ONE if j == 0 else ZERO
        if not acc[0] <= want <= acc[1]:
            return False
    return True


def _squarefree_part(p: list) -> list:
    out = [Fraction(1)]
    for _, f in U.squarefree(p)[1]:
        out = U.mul(out, f)
    return out


def signs_on(row: list, a: Fraction, b: Fraction) -> str:
    """'+', '-' or '+-': the signs c (not the zero polynomial) can have on [a, b] ('+' or '-' when c has no root in
    the open interval (a, b), read at an interior point; a zero at an end takes either sign)."""
    if a == b:
        return "+" if U.ev(row, a) >= 0 else "-"
    if U.deg(row) <= 0:
        return "+" if row[0] > 0 else "-"
    if U.roots_open(U.sturm_sequence(_squarefree_part(row)), a, b):
        return "+-"
    x = U._interior_sample(row, a, b)
    return "+" if U.ev(row, x) > 0 else "-"


def pieces(rows: list, lo: Fraction, hi: Fraction) -> list:
    """Rational closed pieces [a, b] covering [lo, hi], in order, each with at most one distinct real root of
    prod rows in its open interior; split points are never roots."""
    if lo == hi:
        return [(lo, hi)]
    s = [Fraction(1)]
    for p in rows:
        if U.deg(p) > 0:
            s = U.mul(s, _squarefree_part(p))
    if U.deg(s) <= 0:
        return [(lo, hi)]
    s = _squarefree_part(s)
    seq = U.sturm_sequence(s)
    out, todo = [], [(lo, hi)]
    while todo:
        a, b = todo.pop()
        if U.roots_open(seq, a, b) <= 1:
            out.append((a, b))
            continue
        m, t = (a + b) / 2, 3
        while U.ev(s, m) == 0:
            m, t = (a + b) / 2 + (b - a) / 2 ** t, t + 1
        todo += [(m, b), (a, m)]
    return sorted(out)


def bump_state(width: int) -> list[Fraction]:
    """u = 1 on cells 1..K, 0 on the rest of N = 2W + 2 periodic cells, K = W + 1 (module docstring); TV(u) = 2."""
    K = width + 1
    return [Fraction(1 if 1 <= i <= K else 0) for i in range(2 * width + 2)]


def _tv(u: list) -> Fraction:
    n = len(u)
    return sum((abs(u[(i + 1) % n] - u[i]) for i in range(n)), Fraction(0))


def tvd_exact(cw: dict, lo: Fraction, hi: Fraction) -> dict:
    """Decide sum_k |c_k(nu)| <= 1 for every nu in [lo, hi] (module docstring), exactly."""
    from .schemes.limiters import tvd_claim
    claim = tvd_claim((lo, hi))
    rows = _rows(cw)
    nz = {k: p for k, p in sorted(rows.items()) if p}
    cons = consistent(cw)
    out = []
    for a, b in pieces(list(nz.values()), lo, hi):
        sg = {k: signs_on(p, a, b) for k, p in nz.items()}
        free = [k for k in nz if sg[k] == "+-"]
        for choice in itertools.product((1, -1), repeat=len(free)):
            s = {k: 1 if sg[k] == "+" else -1 for k in nz}
            s.update(zip(free, choice))
            d = [Fraction(1)]
            for k, p in nz.items():
                d = U.add(d, p, -s[k])
            r = U.nonneg_on(d, a, b)
            if not r["nonneg"]:
                nu0 = r["counterexample"]["x"]
                cv = {k: U.ev(p, nu0) for k, p in nz.items()}
                width = max(cw) - min(cw) + 1
                u = bump_state(width)
                n = len(u)
                new = [sum((cv[k] * u[(i + k) % n] for k in cv), Fraction(0)) for i in range(n)]
                l1 = sum((abs(x) for x in cv.values()), Fraction(0))
                assert _tv(new) == 2 * l1 > 2, "the bump identity TV(Hu) = 2 sum |c_k| failed"
                return result("tvd_exact", REFUTED, claim,
                              f"sum_k |c_k(nu)| = {l1} > 1 at nu = {nu0}: the bump state on N = {n} periodic cells "
                              f"has TV 2 before and {_tv(new)} after one step",
                              {"violating_nu": str(nu0), "sum_k |c_k(nu)|": str(l1), "consistent": cons,
                               "pattern": {str(k): s[k] for k in nz}, "piece": [str(a), str(b)],
                               "bump": {"N": n, "K": width + 1, "u^n": [str(x) for x in u],
                                        "u^{n+1}": [str(x) for x in new], "TV(u^n)": "2",
                                        "TV(u^{n+1})": str(_tv(new))}})
        out.append({"nu": [str(a), str(b)], "signs": {str(k): v for k, v in sg.items()},
                    "patterns": 2 ** len(free)})
    return result("tvd_exact", VERIFIED, claim,
                  f"sum_k |c_k(nu)| <= 1 on [{lo}, {hi}] ({len(out)} piece(s), every sign pattern decided by Sturm)"
                  + ("" if cons else "; the weights do not sum to 1 (not consistent)"),
                  {"pieces": out, "consistent": cons,
                   "rule": "on each piece, c_k has the listed sign ('+-': either); 1 - sum_k s_k c_k >= 0 for every "
                           "sign pattern s allowed, so sum_k |c_k| <= 1; TV(Hu) <= sum_k |c_k| TV(u)"})


def _kernel_points(res: dict) -> tuple[list, list]:
    """(nu candidates, (nu, z) candidates) from a kernel REFUTED witness."""
    w, nus, nz = res.get("witness", {}), [], []
    if res.get("status") != REFUTED:
        return nus, nz
    if "violating_nu" in w:
        nus.append(Fraction(w["violating_nu"]))
    if "negative" in w:
        nus.append(Fraction(w["negative"]["nu"]))
    if "counterexample" in w and "z = cos(theta)" in w["counterexample"]:
        nz.append((Fraction(w["counterexample"]["nu"]), Fraction(w["counterexample"]["z = cos(theta)"])))
    return nus, nz


# ---------------------------------------------------------------- enclosures over the box

def _imul(x, y):
    p = (x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1])
    return (min(p), max(p))


def _iadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def _isq(x):
    lo, hi = x[0] * x[0], x[1] * x[1]
    return (ZERO, max(lo, hi)) if x[0] <= 0 <= x[1] else (min(lo, hi), max(lo, hi))


def _ival(x, box):
    return box[x] if isinstance(x, str) else (x, x)


def coeff_at(row: list, nu: Fraction, box: dict) -> tuple:
    """Enclosure of c_k(nu) = sum_j w_kj nu^j over the box (exact: affine in the weights)."""
    acc = (ZERO, ZERO)
    for j, x in enumerate(row):
        acc = _iadd(acc, _imul(_ival(x, box), (nu ** j, nu ** j)))
    return acc


def chebyshev(n: int, z: Fraction) -> Fraction:
    t0, t1 = ONE, z
    for _ in range(n):
        t0, t1 = t1, 2 * z * t1 - t0
    return t0


def order_conditions(c: dict, p: int, box: dict):
    """(j, i, enclosure) of the coefficient of nu^i in (-nu)^j - sum_k c_k(nu) k^j, for j <= p."""
    for j in range(p + 1):
        width = max(max(len(row) for row in c.values()), j + 1)
        for i in range(width):
            acc = (Fraction((-1) ** j), Fraction((-1) ** j)) if i == j else (ZERO, ZERO)
            for k, row in c.items():
                if i < len(row):
                    kj = Fraction(k) ** j
                    acc = _iadd(acc, _imul(_ival(row[i], box), (-kj, -kj)))
            yield j, i, acc


def growth_enclosure(c: dict, nu: Fraction, z: Fraction, box: dict) -> tuple:
    """Enclosure of 1 - |g|^2 at (nu, z = cos theta): |g|^2 = sum_k c_k^2 + 2 sum_{k<l} c_k c_l T_{l-k}(z)."""
    ks = sorted(c)
    cs = {k: coeff_at(c[k], nu, box) for k in ks}
    g2 = (ZERO, ZERO)
    for a, k in enumerate(ks):
        g2 = _iadd(g2, _isq(cs[k]))
        for l in ks[a + 1:]:
            t = 2 * chebyshev(l - k, z)
            g2 = _iadd(g2, _imul(_imul(cs[k], cs[l]), (t, t)))
    return (1 - g2[1], 1 - g2[0])


def box_data(c: dict) -> list[Fraction]:
    """The bump state: 1 on cells 1..W+1, 0 on the rest of N = 2W + 2 periodic cells, W the stencil width."""
    return bump_state(max(c) - min(c) + 1)


def tv_enclosure(c: dict, nu: Fraction, box: dict) -> tuple[list, Fraction]:
    """(enclosures of the differences u'_{i+1} - u'_i, lower bound of TV(u')) for the box data, one step."""
    u = box_data(c)
    n = len(u)
    cs = {k: coeff_at(c[k], nu, box) for k in c}
    diffs, low = [], ZERO
    for i in range(n):
        # u'_{i+1} - u'_i = sum_k c_k (u_{i+1+k} - u_{i+k})
        acc = (ZERO, ZERO)
        for k, iv in cs.items():
            d = u[(i + 1 + k) % n] - u[(i + k) % n]
            acc = _iadd(acc, _imul(iv, (d, d)))
        diffs.append(acc)
        low += ZERO if acc[0] <= 0 <= acc[1] else min(abs(acc[0]), abs(acc[1]))
    return diffs, low


def _refute(st: dict, nus: list, nzs: list) -> dict | None:
    c, prop, lo, hi = st["c"], st["property"], st["lo"], st["hi"]
    box = {b["name"]: (b["lo"], b["hi"]) for b in st["boxes"]}
    if isinstance(prop, dict):
        for j, i, enc in order_conditions(c, prop["order"], box):
            if not enc[0] <= 0 <= enc[1]:
                return {"condition": f"coefficient of nu^{i} in (-nu)^{j} - sum_k c_k(nu) k^{j}", "j": j, "i": i,
                        "enclosure": [str(enc[0]), str(enc[1])]}
        return None
    nus = [x for x in dict.fromkeys(nus + [lo + (hi - lo) * Fraction(t, GRID) for t in range(GRID + 1)])
           if lo <= x <= hi]
    if prop == "positive":
        for nu in nus:
            for k in sorted(c):
                enc = coeff_at(c[k], nu, box)
                if enc[1] < 0:
                    return {"condition": f"c_{k}(nu) >= 0", "k": k, "nu": str(nu),
                            "enclosure": [str(enc[0]), str(enc[1])]}
    elif prop == "von_neumann":
        for nu, z in list(dict.fromkeys(nzs + [(nu, z) for nu in nus for z in Z_GRID])):
            if lo <= nu <= hi and -1 <= z <= 1:
                enc = growth_enclosure(c, nu, z, box)
                if enc[1] < 0:
                    return {"condition": "1 - |g|^2 >= 0", "nu": str(nu), "z": str(z),
                            "enclosure": [str(enc[0]), str(enc[1])]}
    else:
        for nu in nus:
            diffs, low = tv_enclosure(c, nu, box)
            if low > 2:
                return {"condition": "TV(u^{n+1}) <= TV(u^n)", "nu": str(nu),
                        "data": [str(x) for x in box_data(c)], "TV(u^n)": "2", "TV(u^{n+1}) at least": str(low),
                        "differences": [[str(a), str(b)] for a, b in diffs]}
    return None


# ---------------------------------------------------------------- the verdict

def _say(prop, lo, hi) -> str:
    if isinstance(prop, dict):
        return f"has order {prop['order']}"
    return {"positive": "is positive", "von_neumann": "is von Neumann stable", "tvd": "is TVD"}[prop] + f" on [{lo}, {hi}]"


def text(verdict, prop, lo, hi, *, exact: bool, certificate=None, reason=None) -> str:
    if verdict not in (VERIFIED, REFUTED):
        return f"UNKNOWN: {reason}"
    c, say = certificate or {}, _say(prop, lo, hi)
    if verdict == VERIFIED:
        w = ", ".join(f"{k} = {v}" for k, v in c["witness"].items())
        if prop == "tvd" and c.get("consistent") is False:
            say = (f"is TVD (total variation does not grow), but the scheme is not consistent (weights do not sum "
                   f"to 1), for nu in [{lo}, {hi}]")
        if exact:
            return f"VERIFIED: this stencil {say}"
        return f"VERIFIED: a stencil in the box {say} (witness: {w})"
    if verdict == REFUTED:
        where = ", ".join(f"{x} = {c[x]}" for x in ("nu", "z") if x in c)
        detail = c["condition"] + (f" fails at {where}" if where else " fails")
        if exact:
            neg = say.replace("has order", "does not have order", 1) if say.startswith("has") else \
                say.replace("is ", "is not ", 1)
            return f"REFUTED: this stencil {neg} ({detail})"
        return f"REFUTED: no stencil in the box {say} ({detail} over the box; box per entry: {_widths(c['box'])})"
    return f"UNKNOWN: {reason}"


def check(item: dict, *, S: int = S_DIGITS, seconds: float | None = None) -> dict:
    """The verdict on {"weights", "nu_range", "property"} (module docstring)."""
    from . import stencil_box_recheck
    t0 = time.monotonic()
    deadline = t0 + (MAX_SECONDS if seconds is None else seconds)
    out = {"property": item.get("property"), "exact": None, "witness_search": None}
    st = None

    def done(verdict, cert=None, reason=None):
        if st is not None and st["property"] == "tvd":
            box = {b["name"]: (b["lo"], b["hi"]) for b in st["boxes"]}
            lab = (consistent(at(st["c"], {k: Fraction(v) for k, v in cert["witness"].items()}))
                   if cert and cert["kind"] == "verified" else consistent_box(st["c"], box))
            out["consistent"] = lab
            if cert:
                cert["consistent"] = lab
        if verdict in (VERIFIED, REFUTED):
            ok, why = stencil_box_recheck.recheck(cert)
            if not ok:
                verdict, reason = UNKNOWN, f"certificate failed re-check: {why}"
        lo, hi = (st["lo"], st["hi"]) if st else (None, None)
        out.update(verdict=verdict, certificate=cert, reason=reason, seconds=time.monotonic() - t0,
                   text=text(verdict, item.get("property"), lo, hi, exact=bool(out["exact"]), certificate=cert,
                             reason=reason))
        return out

    try:
        st = read(item, S)
    except Unsupported as ex:
        out["exact"] = True
        return done(UNKNOWN, reason=str(ex))
    boxes, prop, lo, hi = st["boxes"], st["property"], st["lo"], st["hi"]
    out["exact"] = not boxes
    base = {"weights": item["weights"], "nu_range": [str(lo), str(hi)], "property": prop, "S": S,
            "box": {b["name"]: [str(b["lo"]), str(b["hi"])] for b in boxes}}
    center = {b["name"]: b["value"] for b in boxes}
    res0 = kernel(at(st["c"], center), lo, hi, prop)
    nus, nzs = _kernel_points(res0)
    ref = _refute(st, nus, nzs)
    if ref is not None:
        return done(REFUTED, {**base, "kind": "refuted", **ref})
    if not boxes:
        if res0["status"] == VERIFIED:
            return done(VERIFIED, {**base, "kind": "verified", "witness": {}, "kernel": jsonable(res0)})
        why = f"the kernel check {res0['check']} says {res0['status']}: {res0['detail']}"
        if res0["status"] == REFUTED:
            why += " (its counterexample was not confirmed by this door's enclosure)"
        return done(UNKNOWN, reason=why)
    cands = [_candidates(b["lo"], b["hi"], b["value"]) for b in boxes]
    tried, more, notes = 0, False, []
    for ranks in _points([len(x) for x in cands]):
        if tried >= MAX_WITNESS_POINTS:
            more = True
            break
        if time.monotonic() > deadline:
            return done(UNKNOWN, reason=f"limit: more than {MAX_SECONDS} s (exact witness)")
        tried += 1
        env = {b["name"]: x[k] for b, x, k in zip(boxes, cands, ranks)}
        res = kernel(at(st["c"], env), lo, hi, prop)
        if res["status"] == VERIFIED:
            out["witness_search"] = {"points_tried": tried, "bound": MAX_WITNESS_POINTS, "found": True}
            return done(VERIFIED, {**base, "kind": "verified", "witness": {k: str(v) for k, v in env.items()},
                                   "kernel": jsonable(res), "points_tried": tried})
        a, b = _kernel_points(res)
        nus += a
        nzs += b
        if res["status"] in (UNKNOWN, NOT_APPLICABLE):
            notes.append(f"{res['status']}: {res['detail']}")
    out["witness_search"] = {"points_tried": tried, "bound": MAX_WITNESS_POINTS, "found": False, "bound_hit": more}
    ref = _refute(st, nus, nzs)
    if ref is not None:
        return done(REFUTED, {**base, "kind": "refuted", **ref})
    why = (f"no condition excluded over the box; no exact witness among {tried} candidate points"
           + (f" (bound MAX_WITNESS_POINTS = {MAX_WITNESS_POINTS} reached)" if more else " (all candidate points tried)"))
    if notes:
        why += "; the kernel at the candidates: " + "; ".join(dict.fromkeys(notes))
    return done(UNKNOWN, reason=why)
