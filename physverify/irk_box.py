"""A- and L-stability over a BOX of Runge-Kutta tables (implicit box checker, build part B).

The name: this is irk.py's stability test (pole, axis, R(inf), same names, same naming rule) with every number
replaced by a rational interval, so that one run speaks for every table in a box. Not wired into rk_box.py or any
claim kind yet (that is build part A / the entry point `stable` of the implicit box checker's design note, section 1).

INPUT. A (s x s) and b (s) as lists of (lo, hi) pairs of Fractions (an int or a rational string is read exactly; a
Python float or a bool is refused), lo <= hi; a fixed entry is the degenerate pair (x, x). 1 <= s <= 4
(MAX_STAGES_IMPLICIT, decision Q7). No float anywhere: every endpoint is a Fraction and every operation is exact on
the endpoints, so no rounding is needed except the tail bound T (rounded UP to an integer, a dyadic).

TWO ENTRIES.
1. stable_at_order_root(A, b, p, kind, order_route=..., order_conditions=...): decides pole / axis / r_inf for the
   table x* named by the order certificate, using enclosures over the box (X x {fixed} for route "krawczyk"; the box
   must contain x*). PRECONDITION (the caller's, named in the API): x* is an EXACT order-p table in the box:
   - order_route "krawczyk": Krawczyk has certified a unique root x* of the order system in X, the other entries
     fixed; order_conditions lists the rows of that system and must hold every tree of order <= p (and the row
     "R(inf) = 0" for kind "L"). This function cannot check that certificate; it records it in its own.
   - order_route "exact": every entry is degenerate and x* is that table; its order p is checked here exactly
     (irk.order), and for "L" p_s = 0 exactly.
   The axis test drops the coefficients e_i of t^i with 2i <= p: they are exactly 0 AT x* ONLY (the E
   low-coefficient lemma, benchmark/DESIGN_IMEX.md, "Stage 2: E low-coefficient lemma (proof)"); on any other table
   of the box they are not 0, so this entry must never be called without an order certificate for x*. Its verdicts
   are VERIFIED or UNKNOWN, never REFUTED: a failure seen on an enclosure, or at x*, is about one method (decision
   Q3), so it is UNKNOWN with the reason.
2. refute_over_box(A, b, kind): the BOX-WIDE refutations (decisions Q4 and Q10), over the WHOLE printed box, with no
   x* and no order certificate, nothing dropped: AXIS when the leading coefficient of E has an enclosure < 0 (then
   E(t) < 0 for large t for every table in the box); R_INF when the z^s coefficients of P and of Q both exclude 0
   (R(inf) = p_s / q_s != 0 for every table). Verdicts REFUTED or UNKNOWN, never VERIFIED.

THE TESTS (DESIGN_NOTE.md, section 3). P = det(I - zA + z 1 b^T) and Q = det(I - zA): interval coefficients by the
Leibniz expansion over permutations of the polynomial matrix (s <= 4: at most 24 terms); an enclosure of a
coefficient holds its value for every table in the box. A top coefficient whose enclosure is exactly [0, 0] is 0
for every table in the box and is removed before a degree is read (an explicit table has Q = 1).
- pole: the top remaining coefficient of Q excludes 0; Routh first column of Q(-z) (leading coefficient made
  positive) in interval arithmetic; a division needs a divisor whose lower bound is > 0; every lower bound > 0 ->
  PASS (every root of the unreduced Q, so of R's denominator, in Re z > 0), else UNKNOWN.
- axis: E(t) = |Q(iy)|^2 - |P(iy)|^2, t = y^2, coefficients e_0..e_s as enclosures (from the real and imaginary
  parts of P(iy), Q(iy)). k = floor(p/2) + 1; G(t) = sum_{i>=k} e_i t^(i-k). k > s: nothing kept, a proved PASS
  (Q2). Every kept enclosure exactly [0, 0]: E == 0 at x*, PASS (as Q2). Else (a) every lower bound >= 0 and one
  > 0 -> PASS; (b) lead lower bound > 0 and g_0 lower bound > 0 (else UNKNOWN), tail T = 1 + max_{i<d} sup|g_i| /
  inf g_d (Cauchy: no root of any G of the enclosures is >= T) rounded up to an integer; Bernstein coefficients of
  G on [0, T] (linear in g with nonnegative weights, so interval-valued and sound for every coefficient vector);
  a piece passes when every lower bound is > 0; else de Casteljau bisection at the exact midpoint, up to
  MAX_BERNSTEIN_PIECES pieces; a piece whose end value has an enclosure < 0 stops the search (UNKNOWN: a failure
  seen at x*); else UNKNOWN('limit').
- r_inf: at x*, p_s = 0 is a row of the certified system (route krawczyk) or exact (route exact); q_s excludes 0.
Conditions are named in the order pole > axis > r_inf (irk.py's rule); "A" grades pole and axis, "L" all three;
every condition is evaluated on every call.

Every VERIFIED and REFUTED is returned only after physverify/irk_box_recheck.py:recheck re-derives it from the
certificate alone (its own determinant route, interpolation, Hurwitz minors, E formula and Bernstein conversion);
otherwise UNKNOWN('certificate failed re-check: ...').
"""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations
from math import comb

from . import irk, rk_box
from .schemes.checks import REFUTED, UNKNOWN, VERIFIED

MAX_STAGES_IMPLICIT = 4
MAX_BERNSTEIN_PIECES = 256
ROUTES = ("krawczyk", "exact")
R_INF_ROW = "R(inf) = 0"
KINDS = {"A": "a_stable", "L": "l_stable"}
CONDITIONS = ("pole", "axis", "r_inf")
COND_CODE = {"pole": "POLE", "axis": "AXIS", "r_inf": "R_INF"}
PASS, FAIL = "PASS", "FAIL"
ZERO = (Fraction(0), Fraction(0))
ONE = (Fraction(1), Fraction(1))

NOTHING_KEPT_WHY = ("x* has exact order p (the order certificate); by the E low-coefficient lemma every coefficient "
                    "of t^i with 2i <= p is 0 at x*; deg_t E <= s and s < k = floor(p/2) + 1, so every coefficient "
                    "is dropped and E == 0 at x*: |R(iy)| = 1 on the axis. Holds at x* only; the pole test is still "
                    "required")


class Refused(ValueError):
    """An input this module does not decide; becomes an UNKNOWN verdict with the code, never a pass."""

    def __init__(self, code: str, why: str):
        super().__init__(f"{code}: {why}")
        self.code = code
        self.why = why


# ---------------------------------------------------------------- interval arithmetic on Fraction endpoints

def i_add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def i_neg(x):
    return (-x[1], -x[0])


def i_sub(x, y):
    return (x[0] - y[1], x[1] - y[0])


def i_mul(x, y):
    ps = (x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1])
    return (min(ps), max(ps))


def i_sq(x):
    lo, hi = x
    if lo >= 0:
        return (lo * lo, hi * hi)
    if hi <= 0:
        return (hi * hi, lo * lo)
    return (Fraction(0), max(lo * lo, hi * hi))


def i_scale(c: Fraction, x):
    return (c * x[0], c * x[1]) if c >= 0 else (c * x[1], c * x[0])


def i_div_pos(x, y):
    """x / y for y with lower bound > 0 (the caller checks)."""
    return i_mul(x, (1 / y[1], 1 / y[0]))


def excludes_zero(x) -> bool:
    return x[0] > 0 or x[1] < 0


def is_exact_zero(x) -> bool:
    return x[0] == 0 and x[1] == 0


def show(x) -> list:
    return [str(x[0]), str(x[1])]


def _shows(xs) -> list:
    return [show(x) for x in xs]


# ---------------------------------------------------------------- input

def _number(x) -> Fraction:
    if isinstance(x, (bool, float)):
        raise Refused("FLOAT_ENTRY", f"{x!r}: a binary float is refused; give a Fraction, an int or a rational "
                                     "string")
    if isinstance(x, (int, Fraction)):
        return Fraction(x)
    if isinstance(x, str):
        try:
            return Fraction(x.strip())
        except (ValueError, ZeroDivisionError):
            raise Refused("BAD_ENTRY", f"{x!r} is not a number") from None
    raise Refused("BAD_ENTRY", f"{x!r}: not a number")


def _entry(x):
    if not isinstance(x, (list, tuple)) or len(x) != 2:
        raise Refused("BAD_ENTRY", f"{x!r}: an entry is a (lo, hi) pair")
    lo, hi = _number(x[0]), _number(x[1])
    if lo > hi:
        raise Refused("BAD_ENTRY", f"({lo}, {hi}): lo > hi")
    return (lo, hi)


def read_box(A, b):
    """(A, b) as interval entries; refuses a bad shape and s outside 1..MAX_STAGES_IMPLICIT."""
    if not isinstance(b, (list, tuple)) or not 1 <= len(b) <= MAX_STAGES_IMPLICIT:
        raise Refused("LIMIT", f"b must list 1..{MAX_STAGES_IMPLICIT} stages (implicit stage limit "
                               f"{MAX_STAGES_IMPLICIT})")
    s = len(b)
    if not isinstance(A, (list, tuple)) or len(A) != s or any(not isinstance(r, (list, tuple)) or len(r) != s
                                                                 for r in A):
        raise Refused("BAD_SHAPE", f"A must be {s} x {s}")
    return [[_entry(x) for x in r] for r in A], [_entry(x) for x in b]


# ---------------------------------------------------------------- P and Q by Leibniz expansion

def _pmul(p, q):
    out = [ZERO] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            out[i + j] = i_add(out[i + j], i_mul(x, y))
    return out


def _det_poly(M):
    """det of an s x s matrix of interval polynomials (low -> high), as the signed sum over permutations."""
    s = len(M)
    out = [ZERO] * (s + 1)
    for perm in permutations(range(s)):
        inv = sum(1 for i in range(s) for j in range(i + 1, s) if perm[i] > perm[j])
        term = [ONE]
        for i in range(s):
            term = _pmul(term, M[i][perm[i]])
        for k, c in enumerate(term):
            out[k] = i_add(out[k], c if inv % 2 == 0 else i_neg(c))
    return out


def pq(A, b):
    """(P, Q) coefficient enclosures, s + 1 each (low -> high)."""
    s = len(b)

    def entry(i, j, with_b):
        a = i_sub(A[i][j], b[j]) if with_b else A[i][j]
        return [ONE if i == j else ZERO, i_neg(a)]

    P = _det_poly([[entry(i, j, True) for j in range(s)] for i in range(s)])
    Q = _det_poly([[entry(i, j, False) for j in range(s)] for i in range(s)])
    return P, Q


def trim_exact(p):
    """Drop top coefficients whose enclosure is exactly [0, 0] (0 for every table in the box)."""
    p = list(p)
    while p and is_exact_zero(p[-1]):
        p.pop()
    return p


# ---------------------------------------------------------------- pole: interval Routh column of Q(-z)

def pole(Q) -> dict:
    Qt = trim_exact(Q)
    n = len(Qt) - 1
    base = {"test": "interval Routh array of Q(-z), Q unreduced: every first-column lower bound > 0 -> every root "
                    "of Q in Re z > 0 for every table in the box", "deg_Q": n, "lead": show(Qt[-1])}
    if not excludes_zero(Qt[-1]):
        return {**base, "status": UNKNOWN, "code": "UNDECIDED",
                "reason": f"the z^{n} coefficient of Q has enclosure {show(Qt[-1])}, which contains 0"}
    a = [Qt[k] if k % 2 == 0 else i_neg(Qt[k]) for k in range(n + 1)][::-1]
    if a[0][1] < 0:
        a = [i_neg(x) for x in a]
    width = n // 2 + 2
    rows = [a[0::2], a[1::2]][:n + 1]
    rows = [r + [ZERO] * (width - len(r)) for r in rows]
    while len(rows) < n + 1:
        r0, r1 = rows[-2], rows[-1]
        if not r1[0][0] > 0:
            break
        rows.append([i_div_pos(i_sub(i_mul(r1[0], r0[j + 1]), i_mul(r0[0], r1[j + 1])), r1[0])
                     for j in range(width - 1)] + [ZERO])
    col = [r[0] for r in rows]
    out = {**base, "routh": [_shows(r) for r in rows], "first_column": _shows(col)}
    if len(rows) == n + 1 and all(c[0] > 0 for c in col):
        return {**out, "status": PASS}
    return {**out, "status": UNKNOWN, "code": "UNDECIDED",
            "reason": "a first-column entry of the interval Routh array has lower bound <= 0 (or a divisor did)"}


# ---------------------------------------------------------------- E(t) = |Q(iy)|^2 - |P(iy)|^2

def _abs2_iy(p):
    """Coefficients in t = y^2 of |p(iy)|^2 = Re^2 + Im^2, Re and Im as polynomials in y."""
    sign = {0: 1, 1: 1, 2: -1, 3: -1}
    re = [i_scale(Fraction(sign[k % 4]), c) if k % 2 == 0 else ZERO for k, c in enumerate(p)]
    im = [i_scale(Fraction(sign[k % 4]), c) if k % 2 == 1 else ZERO for k, c in enumerate(p)]
    out = [ZERO] * (2 * len(p) - 1)
    for part in (re, im):
        for i, x in enumerate(part):
            out[2 * i] = i_add(out[2 * i], i_sq(x))
            for j in range(i + 1, len(part)):
                out[i + j] = i_add(out[i + j], i_scale(Fraction(2), i_mul(x, part[j])))
    return [out[k] for k in range(0, len(out), 2)]      # odd powers of y are 0: Re^2 and Im^2 are even


def e_coeffs(P, Q):
    """e_0..e_s (enclosures), E(t) = sum e_i t^i."""
    qa, pa = _abs2_iy(Q), _abs2_iy(P)
    return [i_sub(x, y) for x, y in zip(qa, pa)]


# ---------------------------------------------------------------- axis at x*: kept coefficients, Bernstein

def _bernstein(h):
    """Bernstein coefficients on [0, 1] of sum h_i u^i (interval h), degree d = len(h) - 1."""
    d = len(h) - 1
    out = []
    for j in range(d + 1):
        acc = ZERO
        for i in range(j + 1):
            acc = i_add(acc, i_scale(Fraction(comb(j, i), comb(d, i)), h[i]))
        out.append(acc)
    return out


def _split(bc):
    """de Casteljau at u = 1/2: Bernstein coefficients of the left and right halves."""
    left, right, cur = [bc[0]], [bc[-1]], list(bc)
    half = Fraction(1, 2)
    for _ in range(len(bc) - 1):
        cur = [i_scale(half, i_add(cur[i], cur[i + 1])) for i in range(len(cur) - 1)]
        left.append(cur[0])
        right.append(cur[-1])
    return left, right[::-1]


def _ceil(x: Fraction) -> Fraction:
    return Fraction(-((-x.numerator) // x.denominator))


def g_positive(g) -> dict:
    """G(t) = sum g_i t^i > 0 on [0, inf) for every coefficient vector in the enclosures g (top not exactly 0)."""
    d = len(g) - 1
    lows = [x[0] for x in g]
    out = {"g": _shows(g), "degree": d}
    if all(x >= 0 for x in lows) and any(x > 0 for x in lows):
        return {**out, "status": PASS, "method": "coefficient_signs"}
    if d == 0 or not g[-1][0] > 0:
        return {**out, "status": UNKNOWN, "code": "UNDECIDED",
                "reason": f"mixed or undecided signs and the lead coefficient of G has enclosure {show(g[-1])} "
                          "(lower bound not > 0)"}
    if not g[0][0] > 0:
        return {**out, "status": UNKNOWN, "code": "UNDECIDED",
                "reason": f"g_0 has enclosure {show(g[0])} (lower bound not > 0): G may vanish at 0+"}
    M = max(max(abs(x[0]), abs(x[1])) for x in g[:-1])
    Tc = 1 + M / g[-1][0]
    T = _ceil(Tc)
    h = [i_scale(T ** i, x) for i, x in enumerate(g)]
    stack, done = [(Fraction(0), T, _bernstein(h))], []
    out = {**out, "T_cauchy": str(Tc), "T": str(T), "max_pieces": MAX_BERNSTEIN_PIECES,
           "tail": "T = 1 + max_{i<d} sup|g_i| / inf g_d, rounded up to an integer: no root of any G of the "
                   "enclosures is >= T, and G > 0 there (lead > 0)"}
    while stack:
        a, c, bc = stack.pop()
        if all(x[0] > 0 for x in bc):
            done.append((a, c, min(x[0] for x in bc)))
            continue
        if bc[0][1] < 0 or bc[-1][1] < 0:
            t = a if bc[0][1] < 0 else c
            return {**out, "status": UNKNOWN, "code": "UNDECIDED",
                    "reason": f"G(t) < 0 at t = {t} on the enclosure: a failure seen on one method's enclosure is "
                              "UNKNOWN, never REFUTED (Q3)"}
        if len(done) + len(stack) + 2 > MAX_BERNSTEIN_PIECES:
            return {**out, "status": UNKNOWN, "code": "LIMIT",
                    "reason": f"limit: Bernstein pieces would exceed MAX_BERNSTEIN_PIECES = {MAX_BERNSTEIN_PIECES}"}
        left, right = _split(bc)
        m = (a + c) / 2
        stack.append((m, c, right))
        stack.append((a, m, left))
    done.sort()
    return {**out, "status": PASS, "method": "bernstein",
            "pieces": [[str(a), str(c), str(mn)] for a, c, mn in done]}


def axis_at_root(E, p: int, s: int) -> dict:
    k = p // 2 + 1
    dropped = [i for i in range(len(E)) if 2 * i <= p]
    base = {"test": "E' = E without the coefficients of t^i, 2i <= p (0 at x* by the E low-coefficient lemma); "
                    "G(t) = E'(t) / t^k > 0 on (0, inf)", "k": k, "dropped": dropped}
    if k > s:
        return {**base, "status": PASS, "method": "nothing_kept", "why": NOTHING_KEPT_WHY}
    g = trim_exact(E[k:])
    if not g:
        return {**base, "status": PASS, "method": "kept_exact_zero",
                "why": "every kept coefficient has enclosure exactly [0, 0], so E == 0 at x* (as Q2)"}
    return {**base, **g_positive(g)}


# ---------------------------------------------------------------- verdicts

def _verdict(claim, verdict, cert=None, reason=None, code=None) -> dict:
    out = {"claim": claim, "verdict": verdict, "reason": reason, "code": code, "certificate": cert}
    if verdict in (VERIFIED, REFUTED):
        from . import irk_box_recheck
        ok, why = irk_box_recheck.recheck(out)
        if not ok:
            out.update(verdict=UNKNOWN, reason=f"certificate failed re-check: {why}", code="RECHECK_FAILED")
    return out


def _kind(kind):
    if kind not in KINDS:
        raise Refused("BAD_KIND", f"kind {kind!r}: 'A' or 'L'")
    return KINDS[kind], ["pole", "axis", "r_inf"] if kind == "L" else ["pole", "axis"]


def _precondition(Ab, bb, p, route, conditions, kind):
    if not isinstance(p, int) or isinstance(p, bool) or not 1 <= p <= rk_box.MAX_ORDER:
        raise Refused("LIMIT", f"order {p!r}: decided for 1..{rk_box.MAX_ORDER}")
    if route not in ROUTES:
        raise Refused("PRECONDITION", f"order_route {route!r}: one of {ROUTES} (the route of the order "
                                      "certificate of x*)")
    trees = [lab for lab, _, _ in rk_box.trees(p)]
    out = {"route": route, "p": p,
           "statement": "x* is an exact order-p table in the box (the order certificate of the named route); "
                        "the dropped E coefficients are 0 at x* only"}
    if route == "exact":
        entries = [x for r in Ab for x in r] + list(bb)
        if any(x[0] != x[1] for x in entries):
            raise Refused("PRECONDITION", "order_route 'exact' needs every entry degenerate")
        A0, b0 = [[x[0] for x in r] for r in Ab], [x[0] for x in bb]
        v = irk.order(A0, b0, p)
        if v["verdict"] != VERIFIED:
            raise Refused("PRECONDITION", f"the exact table does not have order {p} (irk.order: {v['verdict']}, "
                                          f"{v['reason']})")
        return {**out, "conditions": trees, "order_check": f"irk.order: VERIFIED, order {p}"}
    if not isinstance(conditions, (list, tuple)) or not all(isinstance(c, str) for c in conditions):
        raise Refused("PRECONDITION", "order_route 'krawczyk' needs order_conditions, the rows of the certified "
                                      "system")
    missing = [t for t in trees if t not in conditions]
    if missing:
        raise Refused("PRECONDITION", f"the certified system lacks the trees {missing} of order <= {p}")
    return {**out, "conditions": list(conditions)}


def _r_inf_at_root(P, Q, s, pre) -> dict:
    base = {"test": "p_s = 0 at x* and q_s excludes 0: deg P < deg Q = s, R(inf) = 0", "q_s": show(Q[s])}
    if pre["route"] == "exact":
        if not is_exact_zero(P[s]):
            return {**base, "status": UNKNOWN, "code": "UNDECIDED",
                    "reason": f"p_s = {P[s][0]} != 0 at the exact table: a failure at one method is UNKNOWN (Q3)"}
        at = "p_s = 0 exactly (the table is exact)"
    else:
        if R_INF_ROW not in pre["conditions"]:
            return {**base, "status": UNKNOWN, "code": "UNDECIDED",
                    "reason": f"the certified system has no row {R_INF_ROW!r}: p_s = 0 is not known at x*"}
        at = f"p_s = 0 at x*: row {R_INF_ROW!r} (det(A - 1 b^T) = 0) of the certified system"
    if not excludes_zero(Q[s]):
        return {**base, "status": UNKNOWN, "code": "UNDECIDED",
                "reason": f"q_s has enclosure {show(Q[s])}, which contains 0 (det A != 0 not shown)"}
    return {**base, "status": PASS, "p_s": at}


def _guard(claim, fn):
    try:
        return fn()
    except Refused as e:
        return _verdict(claim, UNKNOWN, reason=e.why, code=e.code)


def stable_at_order_root(A, b, p, kind, *, order_route, order_conditions=None) -> dict:
    """A- (kind "A") or L-stability (kind "L") of x*, the exact order-p table of the box named by the caller's
    order certificate (order_route "krawczyk" with order_conditions = the rows of the certified system, or
    "exact" for a degenerate box). PRECONDITION: x* has exact order p; the dropped E coefficients are 0 there only.
    VERIFIED (re-checked) or UNKNOWN, never REFUTED (Q3)."""
    claim = KINDS.get(kind, str(kind))

    def run():
        _, graded = _kind(kind)
        Ab, bb = read_box(A, b)
        s = len(bb)
        pre = _precondition(Ab, bb, p, order_route, order_conditions, kind)
        P, Q = pq(Ab, bb)
        E = e_coeffs(P, Q)
        conds = {"pole": pole(Q), "axis": axis_at_root(E, p, s), "r_inf": _r_inf_at_root(P, Q, s, pre)}
        cert = {"kind": "at_order_root", "claim_kind": kind, "s": s, "p": p,
                "A": [_shows(r) for r in Ab], "b": _shows(bb), "precondition": pre,
                "P": _shows(P), "Q": _shows(Q), "E": _shows(E),
                "pq_method": "Leibniz expansion over permutations in interval arithmetic",
                "conditions": conds, "graded": graded,
                "rule": "name the first failing graded condition in the order pole > axis > r_inf",
                "failed_first": None, "undecided_before": []}
        undecided = [c for c in graded if conds[c]["status"] != PASS]
        if undecided:
            c = undecided[0]
            return _verdict(claim, UNKNOWN, cert, reason=f"{c}: undecided ({conds[c]['reason']})",
                            code=conds[c]["code"])
        return _verdict(claim, VERIFIED, cert)
    return _guard(claim, run)


def refute_over_box(A, b, kind) -> dict:
    """The box-wide refutations over the WHOLE printed box (Q4: AXIS; Q10: R_INF), no order and no x* needed and
    nothing dropped. REFUTED (re-checked, about every table in the box) or UNKNOWN."""
    claim = KINDS.get(kind, str(kind))

    def run():
        _, graded = _kind(kind)
        Ab, bb = read_box(A, b)
        s = len(bb)
        P, Q = pq(Ab, bb)
        E = e_coeffs(P, Q)
        Et = trim_exact(E)
        if Et and Et[-1][1] < 0:
            axis = {"status": FAIL, "lead_index": len(Et) - 1, "lead": show(Et[-1]),
                    "test": "the leading coefficient of E (top coefficients exactly 0 removed) is < 0 over the "
                            "box: E(t) < 0 for large t, |R(iy)| > 1, for every table in the box"}
        else:
            axis = {"status": UNKNOWN, "code": "UNDECIDED", "lead": show(Et[-1]) if Et else None,
                    "reason": "the leading coefficient of E is not < 0 over the whole box (no x*, nothing dropped)"}
        if excludes_zero(P[s]) and excludes_zero(Q[s]):
            r_inf = {"status": FAIL, "p_s": show(P[s]), "q_s": show(Q[s]),
                     "test": "p_s and q_s both exclude 0: R(inf) = p_s / q_s != 0 for every table in the box"}
        else:
            r_inf = {"status": UNKNOWN, "code": "UNDECIDED", "p_s": show(P[s]), "q_s": show(Q[s]),
                     "reason": "p_s or q_s contains 0 over the box"}
        conds = {"pole": pole(Q), "axis": axis, "r_inf": r_inf}
        failed = [c for c in graded if conds[c]["status"] == FAIL]
        first = failed[0] if failed else None
        before = [c for c in graded[:graded.index(first)] if conds[c]["status"] == UNKNOWN] if first else []
        cert = {"kind": "box_wide", "claim_kind": kind, "s": s, "A": [_shows(r) for r in Ab], "b": _shows(bb),
                "P": _shows(P), "Q": _shows(Q), "E": _shows(E),
                "pq_method": "Leibniz expansion over permutations in interval arithmetic",
                "conditions": conds, "graded": graded,
                "rule": "name the first failing graded condition in the order pole > axis > r_inf",
                "failed_first": first, "undecided_before": before}
        if first is None:
            c = next(c for c in graded if conds[c]["status"] != PASS)
            return _verdict(claim, UNKNOWN, cert, reason=f"no box-wide refutation: {c}: {conds[c]['reason']}",
                            code="UNDECIDED")
        why = {"axis": f"axis: the leading coefficient of E has enclosure {axis.get('lead')} < 0 over the box",
               "r_inf": f"r_inf: p_s {r_inf['p_s']} and q_s {r_inf['q_s']} exclude 0 over the box: R(inf) != 0"}
        reason = why[first] + "".join(f"; {c}: undecided ({conds[c]['reason']})" for c in before)
        return _verdict(claim, REFUTED, cert, reason=reason, code=COND_CODE[first])
    return _guard(claim, run)
