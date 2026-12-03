"""Front door for a linear one-dimensional stencil harvested from code, read with box semantics, against one property.
Three verdicts, each certified and re-checked.

INPUT. {"weights": {k: [w_k0, w_k1, ...]}, "nu_range": [lo, hi], "property": {"order": p} | "positive" |
"von_neumann" | "tvd"}: the scheme u_i^{n+1} = sum_k c_k(nu) u_{i+k}^n for u_t + a u_x = 0, nu = a dt/dx, with
c_k(nu) = sum_j w_kj nu^j. Offsets k in -2..2 (the stencil of physverify/schemes, STENCIL5). Each weight is text
(read by typed_entry with S = 6, as for Runge-Kutta tableaux: 6 or more significant digits make a box), an int
or a Fraction; a float is refused. nu_range is exact (a box end is refused) and lo <= hi.

THE PROPERTIES and the kernel check each one is routed to, at an exact point (the input, or a witness):
  {"order": p}  consistent of order at least p: e_j(nu) = 0 identically for j <= p, where
                e_j = a/(nu j!) ((-nu)^j - sum_k c_k(nu) k^j)   -> linear.truncation_order (claim consistent_order_p)
  "positive"    every c_k(nu) >= 0 for nu in [lo, hi]           -> checks.positivity (positive_under_cfl)
  "von_neumann" |g(theta)|^2 <= 1 for nu in [lo, hi], all theta  -> linear.von_neumann (von_neumann_stable_under_cfl)
  "tvd"         TV(u^{n+1}) <= TV(u^n) for every periodic u^n and nu in [lo, hi]
                                                                -> linear.tvd_linear (tvd_under_cfl)
The point is handed to the kernel as a scheme spec (flux "u", so a = 1 and nu = lam; the update is the weighted
sum written out exactly). Nothing is implemented again here except the box enclosures below.

TVD, which direction is used. VERIFIED uses only the sufficient direction: if sum_k c_k = 1 identically and every
c_k(nu) >= 0 on [lo, hi], then u^{n+1} = sum_k c_k S_k u (S_k a shift) is a convex combination of shifts, so
TV(u^{n+1}) <= sum_k c_k TV(S_k u) = TV(u) (the triangle inequality; Harten's lemma in its linear form).
REFUTED never rests on the converse: it needs one explicit periodic state whose total variation grows, exactly at
a point, or over the WHOLE box by enclosure (below). The data are tvd_linear's box data: u = 1 on cells 1..w, 0 on
the other w of N = 2w periodic cells (w the stencil width), TV(u) = 2. (Why that is enough when some c_k(nu) < 0:
the differences of u^{n+1} are c convolved with the two jumps +1, -1, which do not overlap on 2w cells, so
TV(u^{n+1}) = 2 sum_k |c_k| > 2 sum_k c_k = 2. tests/test_stencil_box.py checks this identity on examples; the
verdict itself only uses the computed TV.)

BOX SEMANTICS: the printed stencil has the property iff SOME exact stencil in its box (every weight in its own
interval) has it.
* REFUTED, by an interval enclosure over the WHOLE box (exact rational interval arithmetic):
    order: a coefficient of nu^i in (-nu)^j - sum_k c_k(nu) k^j (j <= p), affine in the weights, excludes 0;
    positive: at an exact nu0 in [lo, hi] some c_k(nu0) is < 0 over the box;
    von_neumann: at exact nu0 in [lo, hi] and z0 = cos(theta) in [-1, 1], 1 - |g|^2 = 1 - sum_k c_k^2
      - 2 sum_{k<l} c_k c_l T_{l-k}(z0) is < 0 over the box;
    tvd: at an exact nu0, the box data's TV after one step, bounded below by sum_i min |enclosure of the i-th
      difference|, exceeds TV(u) = 2.
  Candidate points: the counterexamples the kernel gives at the printed values and at the witness candidates, then
  a grid (nu: lo + (hi - lo) j/8; z: -1, -1/2, 0, 1/2, 1).
* VERIFIED: an exact witness, chosen as in rk_box (MAX_WITNESS_CANDIDATES simplest rationals per box weight, then
  its written decimal; at most MAX_WITNESS_POINTS points, rk_box's constants), on which the kernel check says
  VERIFIED.
* Otherwise UNKNOWN with the reason (the kernel's reason when there is no box).

THE RE-CHECK. Every VERIFIED and REFUTED certificate is re-checked by physverify/stencil_box_recheck.py (its own
reading of the weights, its own e_j, its own |g|^2 and Bernstein coefficients on the kernel's boxes, its own interval
arithmetic and TV step); only then is the verdict printed, else UNKNOWN('certificate failed re-check: ...').

LABELS: "VERIFIED: a stencil in the box has order 2 (witness: c_1[1] = 1/2)", "REFUTED: no stencil in the box is
positive on [0, 1] (...; box per entry: ...)", "VERIFIED: this stencil is TVD on [0, 1]", "UNKNOWN: <reason>".
"""

from __future__ import annotations

import time
from fractions import Fraction

from .rk_box import MAX_WITNESS_CANDIDATES, MAX_WITNESS_POINTS, _candidates, _points, _widths
from .schemes import checks, linear
from .schemes.checks import NOT_APPLICABLE, REFUTED, UNKNOWN, VERIFIED
from .schemes.univariate import jsonable
from .typed_entry import typed_entry

S_DIGITS = 6
NAMES = {-2: "um2", -1: "um1", 0: "u0", 1: "up1", 2: "up2"}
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
        if k not in NAMES:
            raise Unsupported(f"offset {k}: this door decides offsets -2..2 (the kernel's STENCIL5)")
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
    spec = spec_of(cw, lo, hi, prop)
    if isinstance(prop, dict):
        return linear.truncation_order(spec)
    return {"positive": checks.positivity, "von_neumann": linear.von_neumann, "tvd": linear.tvd_linear}[prop](spec)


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
    """tvd_linear's data: 1 on cells 1..w, 0 on the rest of N = 2w periodic cells, w the stencil width."""
    w = max(c) - min(c) + 1
    return [Fraction(1 if 1 <= i <= w else 0) for i in range(2 * w)]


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
        if exact:
            return f"VERIFIED: this stencil {say}"
        w = ", ".join(f"{k} = {v}" for k, v in c["witness"].items())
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
