"""Order of a printed Runge-Kutta tableau, read with box semantics: three verdicts, each certified.

THE QUESTION. A tableau harvested from code is printed to some number of decimal digits; "order p" is then only
meaningful up to that precision. We read it so (the team's decision of 2026-12-02):

    A printed tableau has order p iff SOME exact tableau within its printed half-ulp box satisfies all order
    conditions up to p. Every entry is its own box: an entry printed with d digits after the point stands for the
    closed interval [v - 5*10^-(d+1), v + 5*10^-(d+1)] around its exact decimal value v; an entry written exactly
    (an integer such as "0", a fraction such as "1/6", a Fraction) is a point.

The printed decimal is read exactly from its text (Fraction("0.4443...") is that decimal, never a binary float);
a Python float as an entry is refused.

IMPLICIT TABLES (2026-12-09, the decisions Q1-Q10 of the dated PREREG entry of that day for the implicit-table
ladder, and its design note; order only here, stability is a later step). A printed zero ON OR ABOVE the
diagonal of A ("0", "0.000", an exact 0) is an exact structural zero; any other entry there makes the table
implicit and is read like every other entry (a box, or a point if written exactly). Below the diagonal and in b
nothing changes: a printed "0.000" there is a box entry. An explicit table (every entry on or above the diagonal a
printed zero) is read exactly as before this extension, and its certificates carry no new key. For an implicit
table: c = A1 sums over all j (so does the given-c condition); the trees and condition polynomials are otherwise as
for explicit tables; box variables are numbered row-major over ALL of A, then b (then c), which fixes the witness
tie order and so points_tried; at most MAX_STAGES_IMPLICIT = 4 stages (a larger implicit table is refused, the
reason naming that limit); fewer box entries than conditions with no exact witness is UNKNOWN with the reason
"overdetermined: ..." (Q1). An implicit Shu-Osher input (a row listing a coefficient on its own stage) is refused.
`order(..., extra="r_inf_zero")` adds det(A - 1 b^T) = 0, label "R(inf) = 0", as one more equation of the SAME
system (the witness check, the Krawczyk rows, the box-wide refutation). Since det(A - 1 b^T) = det A R(inf), it
means R(inf) = 0 only where det A != 0: at a witness det A is evaluated exactly, on route (ii) its enclosure over
X x {fixed} must exclude 0; otherwise UNKNOWN, never a pass. Box-wide refutation (Q10 as registered): the
verdict is REFUTED on that row only if the enclosures over the WHOLE printed box of BOTH z^s coefficients, of P
(+-det(A - 1 b^T)) and of Q (+-det A), exclude 0 (each by the natural, then the mean-value form); then R(inf) =
P_s / Q_s != 0 for every method in the box. Certificate keys: "stability_condition": "r_inf", "enclosure" (of
det(A - 1 b^T)) with "interval_form", and "det_A" ([lo, hi] over the box) with "det_A_interval_form". If det A's
enclosure holds 0 the row refutes nothing and the search goes on (the row stays in the system). An explicit table,
or a form whose det A is the zero polynomial, is refused with this option (deg Q < s).
Keys added to the certificate of an implicit table (or with extra), all numbers exact str(Fraction):
  "implicit" (bool), "extra" (None or "r_inf_zero"), "assumptions": [{"entry": "A[i][j]", "printed": <text>,
      "value": "0"}] for every printed zero on or above the diagonal (each taken as an exact structural zero);
  route (i), method "exact witness": "witness" (every box entry, as before), "table_at_witness": {"A": s x s,
      "b": s} the whole exact table there; with extra, "det_A": det A at the witness (nonzero);
  route (ii), method "Krawczyk": "free" (the free set), "subbox" (X: per free entry [lo, hi]), "fixed" (every
      other box entry and its value), as before, and "table_over_X": {"A": s x s of [lo, hi], "b": s of [lo, hi]},
      every entry over X x {fixed} (exact entries and fixed box entries as [v, v]), so a later step can build the
      interval A, b; with extra, "det_A": [lo, hi], its enclosure there (excludes 0). The same two keys appear when
      no condition involves a box entry (X empty).

THE CONDITIONS. For order p <= 5 the conditions are one per rooted tree t with |t| <= p (1, 2, 4, 8, 17 of them
up to p = 1..5, counted in tests/test_rk_box.py): sum_i b_i Phi_i(t) = 1/gamma(t), with Phi_i(leaf) = 1 and
Phi_i([t1..tk]) = prod_k sum_j a_ij Phi_j(tk), so a leaf child contributes a row sum of A (the autonomous form).
If c is given, each c_i = sum_j a_ij is a condition too (s more). A Shu-Osher input (alpha, beta) is converted to
Butcher form exactly: A and b are polynomials in alpha and beta (K_ik = beta_ik + sum_{k<l<i} alpha_il K_lk, as in
physverify/schemes/ssp.py), the box is over the printed alpha and beta, and sum_k alpha_ik = 1 is a condition for every row.
Every condition is a polynomial with rational coefficients in the box variables (the decimal entries), expanded.

THE VERDICTS.
* REFUTED: for some condition g(x) = 0, an interval enclosure of g over the WHOLE box excludes 0. Two enclosures
  are tried, both exact rational interval arithmetic: the natural extension of the expanded polynomial, then the
  mean-value form g(m) + sum_v [dg/dx_v](box) * (box_v - m_v) at the printed values m. The box is never shrunk.
  Certificate: the condition (a tree in bracket notation, "t" a leaf), the box, the enclosure, the form.
* VERIFIED (decimal input), first try: an exact witness. For each box entry the candidates are the
  MAX_WITNESS_CANDIDATES rationals of its box with the smallest denominators (Stern-Brocot order: the simplest
  rational first, ties by smaller |numerator|), then its written decimal if that is not among them. Candidate
  points take one candidate per entry, in order of increasing sum of the candidates' ranks (all-simplest first;
  ties lexicographic in the entry order), at most MAX_WITNESS_POINTS points. At each point every condition is
  evaluated EXACTLY (Fractions; the Shu-Osher row sums are conditions too); the first point where all are 0 is
  the witness. Certificate: the witness point (every box entry), the points tried. This is what reaches inputs
  with fewer box entries than conditions (short entries read exactly leave no square system for Krawczyk), e.g.
  rounded RK4, whose simplest rationals are the exact tableau. The search is a heuristic (U); the re-check
  evaluates every condition at the witness itself. If no point works:
* VERIFIED (decimal input), second try: an existence certificate by Krawczyk's interval Newton test.
  1. A point inside the box near the order-p manifold. In the scaled variables u = (x - m)/h (h = half-widths)
     the start is the solution of the linear program min max_i |u_i| subject to the conditions linearized at the
     printed values, J_u u = -g(m) (the exact simplex of schemes/exactlp.py, data rounded to 64 bits). If that
     minimum is >= 1 the verdict is UNKNOWN with it as the reason (a linearization: evidence that the box holds no
     order-p tableau, not a proof; the reason says so). Then Gauss-Newton least-change steps
     x <- x - h * J_u^T (J_u J_u^T)^{-1} g(x), arithmetic on rationals rounded
     to 200 significant bits (rounding here is harmless: nothing below rests on this point being a root). If the
     point leaves the box, the worst coordinate is clamped at |u| = 1 - 2^-10 and the step repeated with the
     others (an active-set heuristic; at most n - m clamps).
  2. Free sets: m free entries, m = the number of conditions that involve a box variable (conditions without one
     are exact numbers and are checked exactly). The first set is the column choice of Gaussian elimination with
     complete pivoting on J_u at that point; the next ones are the same elimination with one column of the first
     set forbidden, the last-chosen (weakest) column first; duplicates dropped, at most MAX_FREE_SETS sets. A
     caller may pass its own list instead (tests use this to force a bad set).
  3. For a set F: the other box entries are fixed at the point's values (inside their boxes); X = the free
     entries' sub-box of radius rho_i = min(h_i * 10^-12, room_i / 2) around the point (room_i: distance to the
     box edge); Y ~ J_F(point)^{-1} (rounded); the Krawczyk image K = x~ - Y g(x~) + (I - Y J_F(X)) (X - x~) in
     exact interval arithmetic. K strictly inside X proves a unique exact root in X, hence an exact tableau in the
     box with order p. Certificate: conditions, free set, fixed values, center, sub-box, Y, image.
  With more box entries than conditions (n > m) this IS the square subsystem: the n - m entries outside the free
  set stay at the Newton point's values (in their boxes), and the free set is chosen deterministically by the
  pivoting of step 2 (no randomness, same input -> same set). We fix them at the Newton point, not at the box
  midpoints: the midpoints (the printed values) in general lie off the order-p manifold by about h, and with the
  other entries pinned there the square system's root can leave the box. With fewer (n < m) there is no square
  system; only the exact witness can verify.
* For an all-exact input (the box is a point) every condition is evaluated exactly: VERIFIED "this tableau has
  order p" or REFUTED with the failing condition.
* UNKNOWN otherwise, with the reason: nothing excluded and no free set certified (each set's failure is listed),
  a rank-deficient Jacobian, Newton not converging, too few decimal entries, or a limit of this module.
A small residual never gives VERIFIED; a failure never falls through to VERIFIED.

THE RE-CHECK. Every REFUTED and VERIFIED certificate is re-checked by physverify/rk_box_recheck.py, which shares no
code with this module (its own tree generator by grafting, its own parser of the printed entries, nested
evaluation with interval forward-mode derivatives instead of expanded polynomials). A verdict is printed only after
that passes; otherwise the verdict is UNKNOWN('certificate failed re-check: ...').

THE PRINTED TEXT is generated by `text` from the verdict and its certificate, never written by hand (labels
agreed 2026-12-02: a VERIFIED from a box speaks of A method in the box, never of the printed method, and names
its witness; a REFUTED from a box gives the half-width of every box entry):
  "VERIFIED: a method in the box has order p (witness: A[2][1] = 1/2, b[1] = 1/6, ...)"      (exact witness; with
      more than WITNESS_PRINT box entries: "(witness: n entries, the certificate's 'witness')")
  "VERIFIED: a method in the box has order p (witness: a unique exact root in the certificate's Krawczyk sub-box
      of <free entries>, the other box entries at the certificate's 'fixed' values)"
  "REFUTED: no method in the box has order p (condition <tree> excluded over the box; box per entry: +-5e-16 on
      A[2][1], b[1]; +-5e-7 on b[2]; every other entry exact)"
  "UNKNOWN: <reason>"
and, for an all-exact input, "VERIFIED: this tableau has order p" / "REFUTED: this tableau does not have order p
(condition <tree> fails)". "The box" is the printed box defined above.

LIMITS (policy limits of this module, not claims about any input; same spirit as physverify/limits.py): order at
most MAX_ORDER, at most MAX_STAGES stages (MAX_STAGES_IMPLICIT for an implicit table), MAX_FREE_SETS free sets,
MAX_WITNESS_CANDIDATES candidates per entry
and MAX_WITNESS_POINTS points for the exact witness, and MAX_STEPS search steps per verdict (calls of
_Search.tick: one per condition enclosed, LP, Gauss-Newton step, free set, Krawczyk row, witness point), past
which the verdict is UNKNOWN('limit: more than N steps (...; physverify/rk_box.py MAX_STEPS)'). Missing a witness
only costs an answer: the Krawczyk step follows. The limit is a count, not a time, so a verdict is a function of
its input alone (until 2026-12-14 it was MAX_SECONDS = 120 s of wall time, which made it depend on machine load).
"seconds" in the result is measured time, informational only. Calibration (research/notes/box-step-budget.md): the
largest decided verdict of every tested and pinned input needs 551 steps; MAX_STEPS = 2500 is 4.5 times that.

STABILITY (2026-12-09; the design note of the implicit box checker, section 1, and Q3, Q4, Q9, Q10 of the dated
PREREG entry of that day): `stable(method, p, kind)`, kind "A" or "L", decides "a method in the box has order p and
is A- (L-) stable", Butcher input only. In this order:
  1. box-wide refutations (irk_box.refute_over_box: AXIS, Q4; R_INF, Q10) over the WHOLE PRINTED box (the
     half-ulp entry boxes, structural zeros exact), no order needed: REFUTED there is the verdict ("no method in
     the box is A-stable"). Without p nothing else is tried: UNKNOWN, refused, the reason naming the missing order
     (Q9).
  2. order(method, p) (with extra="r_inf_zero" for L, so R(inf) = 0 is in the SAME system as the order conditions).
     REFUTED: no method in the box has order p, so the claim is REFUTED too (over the printed box; the text says
     "route order:"). UNKNOWN or a refusal (e.g. det A = 0 for every table of the form, for L): UNKNOWN.
  3. route (i), an exact witness: irk.a_stable / irk.l_stable decide exactly at the witness table. VERIFIED means
     that table (in the box) has order p and the property; a failure there is about one method: UNKNOWN (Q3).
     An all-exact input (the box is a point) is decided the same way, and there a failure IS a REFUTED.
  4. route (ii), Krawczyk: irk_box.stable_at_order_root over X x {fixed} (the free entries' sub-box X, which holds
     x*, and the fixed box entries at their values), order_route "krawczyk", order_conditions = the certified
     system's rows plus the conditions that hold exactly ("R(inf) = 0" among them for L). VERIFIED or UNKNOWN only
     (Q3). X must lie inside the printed box (checked; else UNKNOWN).
TWO-BOX RULE: a REFUTED encloses over the printed box, never over X; a PASS at x* encloses over X x {fixed}, never
over the printed box. The certificate names the box it used: "box": "printed" (box-wide or order refutation, an
all-exact table), "krawczyk_X" (route ii), "witness" (route i: the witness table, a point of the printed box).
Certificate keys: "form", "input", "p", "claim_kind", "route" ("box_wide" | "order" | "exact_table" |
"exact_witness" | "krawczyk"), "box", "printed_box" ({entry: [lo, hi]} of every box entry), "box_wide" (the
irk_box.refute_over_box verdict, always), "order" (the order certificate, when order ran), "stability" (the
irk_box or irk verdict the route rests on), and on route (ii) "X" ({free entry: [lo, hi]}) and "table" (A, b as
[lo, hi] over X x {fixed}). Every VERIFIED / REFUTED is printed only after rk_box_recheck.recheck_stable passes (the
order re-check, irk_box_recheck or irk_recheck on the stability verdict, and the box label against the enclosures
the stability verdict was given); otherwise UNKNOWN('certificate failed re-check: ...').

Not decided here: the SSP coefficient over a box (a later step).
"""

from __future__ import annotations

import re
import time
from fractions import Fraction

from .schemes.checks import REFUTED, UNKNOWN, VERIFIED

ONE = Fraction(1)
MAX_ORDER = 5            # order conditions are generated up to this order
MAX_STAGES = 8           # stages of a tableau
MAX_STAGES_IMPLICIT = 4  # stages of an implicit tableau (a nonzero entry on or above the diagonal of A)
R_INF = "R(inf) = 0"     # label of the optional row det(A - 1 b^T) = 0 (order(..., extra="r_inf_zero"))
EXTRAS = ("r_inf_zero",)
MAX_FREE_SETS = 20       # free-set choices tried for the Krawczyk test
MAX_WITNESS_CANDIDATES = 3   # per box entry: this many simplest rationals of its box (then the written decimal)
MAX_WITNESS_POINTS = 512     # candidate points evaluated exactly by the exact-witness step
WITNESS_PRINT = 8            # a witness with at most this many box entries is printed in the verdict text
MAX_STEPS = 2500         # search steps of one verdict (calls of _Search.tick); past it UNKNOWN('limit: ...')
LP_BITS = 64             # significant bits of the data of the starting-point LP (a heuristic; nothing rests on it)
MANTISSA_BITS = 200      # significant bits kept by the (harmless) rounding of the Newton point, Y, and the solves
NEWTON_STEPS = 12        # Gauss-Newton steps per active set
CLAMP = 1 - Fraction(1, 2 ** 10)   # |u| at which a coordinate that leaves the box is clamped
SUBBOX = Fraction(1, 10 ** 12)     # radius of the Krawczyk sub-box, relative to the half-width h

DECIMAL = re.compile(r"^\s*[+-]?\d+\.(\d+)\s*$")
EXACT = re.compile(r"^\s*[+-]?\d+(/\d+)?\s*$")


class Unsupported(ValueError):
    """The input is outside what this module decides (implicit, malformed, a binary float)."""


class _Limit(Exception):
    pass


# ---------------------------------------------------------------- entries

def entry(x) -> tuple[Fraction, Fraction]:
    """(value, half-width) of one printed entry: a decimal with d digits after the point has half-width
    5*10^-(d+1); an integer, a fraction "a/b", an int or a Fraction is exact (half-width 0)."""
    if isinstance(x, bool) or isinstance(x, float):
        raise Unsupported(f"entry {x!r}: a binary float is not a printed decimal; give the entry as text")
    if isinstance(x, (int, Fraction)):
        return Fraction(x), Fraction(0)
    if not isinstance(x, str):
        raise Unsupported(f"entry {x!r}: expected text, an int or a Fraction")
    m = DECIMAL.match(x)
    if m:
        return Fraction(x.strip()), Fraction(1, 2 * 10 ** len(m[1]))
    if EXACT.match(x):
        return Fraction(x.strip()), Fraction(0)
    raise Unsupported(f"entry {x!r}: expected a decimal d.ddd, an integer or a fraction a/b")


# ---------------------------------------------------------------- intervals (exact rational endpoints)

def _imul(a, b):
    p = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return (min(p), max(p))


def _iadd(a, b):
    return (a[0] + b[0], a[1] + b[1])


def _ipow(a, e):
    if e == 1:
        return a
    lo, hi = a[0] ** e, a[1] ** e
    if e % 2 == 0:
        if a[0] <= 0 <= a[1]:
            return (Fraction(0), max(lo, hi))
        return (min(lo, hi), max(lo, hi))
    return (lo, hi)


def _iscale(c, a):
    return (c * a[0], c * a[1]) if c >= 0 else (c * a[1], c * a[0])


# ---------------------------------------------------------------- polynomials: {monomial: coefficient}
# a monomial is a tuple of (variable index, exponent) pairs, sorted by index; () is the constant

def _pconst(c):
    return {(): Fraction(c)} if c else {}


def _pvar(i):
    return {((i, 1),): Fraction(1)}


def _padd(P, Q):
    R = dict(P)
    for m, c in Q.items():
        v = R.get(m, 0) + c
        if v:
            R[m] = v
        else:
            R.pop(m, None)
    return R


def _mmul(m, n):
    d = dict(m)
    for i, e in n:
        d[i] = d.get(i, 0) + e
    return tuple(sorted(d.items()))


def _pmul(P, Q):
    R: dict = {}
    for m, c in P.items():
        for n, d in Q.items():
            k = _mmul(m, n)
            v = R.get(k, 0) + c * d
            if v:
                R[k] = v
            else:
                R.pop(k, None)
    return R


def _pderiv(P, i):
    R: dict = {}
    for m, c in P.items():
        for j, e in m:
            if j == i:
                k = tuple((v, f - 1 if v == i else f) for v, f in m if not (v == i and f == 1))
                R[k] = R.get(k, 0) + c * e
    return {m: c for m, c in R.items() if c}


def _pvars(P):
    return sorted({i for m in P for i, _ in m})


def _peval(P, x):
    """Exact value at the point x (a list of Fractions)."""
    s = Fraction(0)
    for m, c in P.items():
        t = c
        for i, e in m:
            t *= x[i] ** e
        s += t
    return s


def _pdet(M):
    """The determinant of a square matrix of polynomials, expanded (Leibniz: a sum over permutations, a product
    with a zero entry skipped; s <= MAX_STAGES_IMPLICIT here, so at most 24 terms)."""
    from itertools import permutations
    n, out = len(M), {}
    for perm in permutations(range(n)):
        inv = sum(perm[a] > perm[c] for a in range(n) for c in range(a + 1, n))
        t = _pconst(-1 if inv % 2 else 1)
        for i in range(n):
            t = _pmul(t, M[i][perm[i]]) if t else t
        out = _padd(out, t)
    return out


def _pevali(P, X):
    """Natural interval extension of the expanded polynomial over the box X (a list of intervals)."""
    lo = hi = Fraction(0)
    cache: dict = {}
    for m, c in P.items():
        t = (c, c)
        for i, e in m:
            if (i, e) not in cache:
                cache[(i, e)] = _ipow(X[i], e)
            t = _imul(t, cache[(i, e)])
        lo += t[0]
        hi += t[1]
    return (lo, hi)


# ---------------------------------------------------------------- rooted trees

def trees(p: int) -> list[tuple[str, int, int]]:
    """(label, order, gamma) of every rooted tree of order <= p, in order of order then label. A tree is "t"
    (one node) or "[c1,c2,...]" (a root with those children, labels sorted)."""
    by_order: dict[int, list[tuple[str, int]]] = {1: [("t", 1)]}

    def multisets(pool, total, start):
        if total == 0:
            yield []
            return
        for k in range(start, len(pool)):
            lab, n, g = pool[k]
            if n <= total:
                for rest in multisets(pool, total - n, k):
                    yield [(lab, g)] + rest

    for n in range(2, p + 1):
        pool = [(lab, k, g) for k in range(1, n) for lab, g in by_order[k]]
        found = {}
        for kids in multisets(pool, n - 1, 0):
            lab = "[" + ",".join(sorted(l for l, _ in kids)) + "]"
            g = n
            for _, gk in kids:
                g *= gk
            found[lab] = g
        by_order[n] = sorted(found.items())
    return [(lab, n, g) for n in range(1, p + 1) for lab, g in by_order.get(n, [])]


def _children(label: str) -> list[str]:
    if label == "t":
        return []
    out, depth, cur = [], 0, ""
    for ch in label[1:-1]:
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
            continue
        depth += ch == "["
        depth -= ch == "]"
        cur += ch
    out.append(cur)
    return out


# ---------------------------------------------------------------- the problem: variables and conditions

class Problem:
    """Box variables (name, value, half-width), A and b as polynomials in them, and the conditions g = 0, each
    (label, g, required) with g = expression - required."""

    def __init__(self, method: dict, p: int, extra: str | None = None):
        if not isinstance(p, int) or isinstance(p, bool) or not 1 <= p <= MAX_ORDER:
            raise Unsupported(f"order {p!r}: this module decides orders 1..{MAX_ORDER}")
        if extra is not None and extra not in EXTRAS:
            raise Unsupported(f"extra {extra!r}: one of {EXTRAS} or None")
        self.p = p
        self.names: list[str] = []
        self.center: list[Fraction] = []
        self.half: list[Fraction] = []
        self.extra: list[tuple[str, dict, Fraction]] = []
        self.implicit = False
        self.assumptions: list[dict] = []
        self.claim_extra = extra
        self.detA = None
        if not isinstance(method, dict) or len(method) != 1 or next(iter(method)) not in ("butcher", "shu_osher"):
            raise Unsupported("method: {'butcher': {'A', 'b'[, 'c']}} or {'shu_osher': {'alpha', 'beta'}}")
        self.form = next(iter(method))
        body = method[self.form]
        if self.form == "butcher":
            self._butcher(body)
        else:
            self._shu_osher(body)
        if extra == "r_inf_zero":
            self._r_inf_row()
        self.conditions = self._tree_conditions() + self.extra

    def _r_inf_row(self):
        """det(A - 1 b^T) = 0 as one more condition (label R_INF), and det A (self.detA), both expanded by the
        Leibniz formula. det(A - 1 b^T) = det A (1 - b^T A^-1 1) = det A R(inf), so the row says R(inf) = 0 only
        where det A != 0: `verify` shows that at the witness (exactly) or over X x {fixed} (an enclosure), else
        UNKNOWN. A table whose det A is 0 as a polynomial (every explicit table) is refused: deg Q < s."""
        if self.form != "butcher" or not self.implicit:
            raise Unsupported("R(inf) = 0 on an explicit table: det A = 0 (deg Q < s), so it is never L-stable; "
                              "refused (an implicit Butcher table is needed)")
        s = self.s
        self.detA = _pdet(self.A)
        if not self.detA:
            raise Unsupported("R(inf) = 0: det A is 0 for every table of this form (structural zeros), so "
                              "deg Q < s; refused")
        M = [[_padd(self.A[i][j], {m: -v for m, v in self.b[j].items()}) for j in range(s)] for i in range(s)]
        self.extra.append((R_INF, _pdet(M), Fraction(0)))

    def _poly(self, name, x):
        v, h = entry(x)
        if h == 0:
            return _pconst(v)
        self.names.append(name)
        self.center.append(v)
        self.half.append(h)
        return _pvar(len(self.names) - 1)

    def _butcher(self, body):
        A, b, c = body.get("A"), body.get("b"), body.get("c")
        if not isinstance(b, list) or not isinstance(A, list):
            raise Unsupported("butcher: A (s rows of s) and b (s entries) are required")
        s = len(b)
        if not 1 <= s <= MAX_STAGES:
            raise Unsupported(f"{s} stages: this module decides 1..{MAX_STAGES}")
        if len(A) != s or any(not isinstance(r, list) or len(r) != s for r in A):
            raise Unsupported(f"A must be {s} x {s} for {s} weights b")
        # on and above the diagonal: a printed zero ("0", "0.000", an exact 0) is an exact structural zero; any
        # other entry there makes the table implicit and is read like every other entry (a box or an exact value)
        zero = [[j >= i and entry(A[i][j])[0] == 0 for j in range(s)] for i in range(s)]
        self.implicit = any(j >= i and not zero[i][j] for i in range(s) for j in range(s))
        if self.implicit and s > MAX_STAGES_IMPLICIT:
            raise Unsupported(f"implicit table with {s} stages: this module decides implicit tables of at most "
                              f"{MAX_STAGES_IMPLICIT} stages (the implicit stage limit MAX_STAGES_IMPLICIT = "
                              f"{MAX_STAGES_IMPLICIT})")
        if self.implicit:
            self.assumptions = [{"entry": f"A[{i + 1}][{j + 1}]", "printed": str(A[i][j]), "value": "0"}
                                for i in range(s) for j in range(i, s) if zero[i][j]]
        self.s = s
        # box variables in row-major order over all of A (j >= i included), then b: this fixes the witness order
        self.A = [[{} if zero[i][j] else self._poly(f"A[{i + 1}][{j + 1}]", A[i][j]) for j in range(s)]
                  for i in range(s)]
        self.b = [self._poly(f"b[{i + 1}]", b[i]) for i in range(s)]
        if c is not None:
            if not isinstance(c, list) or len(c) != s:
                raise Unsupported(f"c must have {s} entries")
            for i in range(s):
                ci = self._poly(f"c[{i + 1}]", c[i])
                g = ci
                for j in range(s):
                    g = _padd(g, {m: -v for m, v in self.A[i][j].items()})
                self.extra.append((f"c[{i + 1}] = sum_j A[{i + 1}][j]", g, Fraction(0)))

    def _shu_osher(self, body):
        al, be = body.get("alpha"), body.get("beta")
        if not isinstance(al, list) or not isinstance(be, list):
            raise Unsupported("shu_osher: alpha and beta are required")
        s = len(al)
        if not 1 <= s <= MAX_STAGES:
            raise Unsupported(f"{s} stages: this module decides 1..{MAX_STAGES}")
        rows = [r for i in range(s) for r in (al[i], be[i] if i < len(be) else [])]
        if any(isinstance(r, list) and len(r) == i + 2 for i in range(s) for r in rows[2 * i:2 * i + 2]):
            raise Unsupported("implicit Shu-Osher input (a row lists a coefficient on its own stage): refused; this "
                              "module reads Shu-Osher forms of explicit methods only (give an implicit table in "
                              "Butcher form)")
        if len(be) != s or any(not isinstance(al[i], list) or not isinstance(be[i], list) or len(al[i]) != i + 1
                               or len(be[i]) != i + 1 for i in range(s)):
            raise Unsupported("Shu-Osher arrays: row i (i = 1..s) must list the coefficients of u_0..u_{i-1}")
        self.s = s
        alpha = [[self._poly(f"alpha[{i + 1}][{k}]", al[i][k]) for k in range(i + 1)] for i in range(s)]
        beta = [[self._poly(f"beta[{i + 1}][{k}]", be[i][k]) for k in range(i + 1)] for i in range(s)]
        for i in range(s):
            g = _pconst(-1)
            for k in range(i + 1):
                g = _padd(g, alpha[i][k])
            self.extra.append((f"sum_k alpha[{i + 1}][k] = 1", g, Fraction(0)))
        # K[i][k], i = 0..s (u_i), k = 0..s-1; row i of alpha/beta (0-based i-1) defines u_i
        K = [[{} for _ in range(s)] for _ in range(s + 1)]
        for i in range(1, s + 1):
            for k in range(i):
                acc = dict(beta[i - 1][k])
                for l in range(k + 1, i):
                    acc = _padd(acc, _pmul(alpha[i - 1][l], K[l][k]))
                K[i][k] = acc
        self.A = [[K[i][j] for j in range(s)] for i in range(s)]
        self.b = [K[s][j] for j in range(s)]

    def _tree_conditions(self):
        s, A = self.s, self.A
        phi: dict[str, list] = {"t": [_pconst(1)] * s}

        def weights(label):
            if label not in phi:
                vec = [_pconst(1)] * s
                for ch in _children(label):
                    w = weights(ch)
                    vec = [_pmul(vec[i], self._row(i, w)) for i in range(s)]
                phi[label] = vec
            return phi[label]

        self._rowcache = {}
        out = []
        for label, n, gamma in trees(self.p):
            w = weights(label)
            g = _pconst(Fraction(-1, gamma))
            for i in range(s):
                g = _padd(g, _pmul(self.b[i], w[i]))
            out.append((label, g, Fraction(1, gamma)))
        return out

    def _row(self, i, w):
        key = (i, id(w))
        if key not in self._rowcache:
            acc: dict = {}
            for j in range(self.s):
                acc = _padd(acc, _pmul(self.A[i][j], w[j]))
            self._rowcache[key] = (acc, w)
        return self._rowcache[key][0]

    def box(self):
        return [(c - h, c + h) for c, h in zip(self.center, self.half)]


# ---------------------------------------------------------------- rounded rational helpers (search only)

def _rnd(x: Fraction, bits: int = MANTISSA_BITS) -> Fraction:
    if x == 0:
        return Fraction(0)
    sh = x.numerator.bit_length() - x.denominator.bit_length() - bits
    if sh <= 0:
        q = Fraction(1, 2 ** -sh) if sh < 0 else Fraction(1)
        return Fraction(round(x / q)) * q
    q = Fraction(2 ** sh)
    return Fraction(round(x / q)) * q


def _solve(M, rhs):
    """M y = rhs by Gaussian elimination with partial pivoting, rounded; None if a pivot is zero."""
    n = len(M)
    a = [list(M[i]) + [rhs[i]] for i in range(n)]
    for k in range(n):
        piv = max(range(k, n), key=lambda r: abs(a[r][k]))
        if a[piv][k] == 0:
            return None
        a[k], a[piv] = a[piv], a[k]
        for r in range(k + 1, n):
            f = _rnd(a[r][k] / a[k][k])
            if f:
                a[r] = [_rnd(a[r][j] - f * a[k][j]) for j in range(n + 1)]
    y = [Fraction(0)] * n
    for k in range(n - 1, -1, -1):
        y[k] = _rnd((a[k][n] - sum(a[k][j] * y[j] for j in range(k + 1, n))) / a[k][k])
    return y


def _inverse(M):
    n = len(M)
    cols = []
    for j in range(n):
        y = _solve(M, [Fraction(int(i == j)) for i in range(n)])
        if y is None:
            return None
        cols.append(y)
    return [[cols[j][i] for j in range(n)] for i in range(n)]


# ---------------------------------------------------------------- exact-witness candidates (search only)

def _simplest(lo: Fraction, hi: Fraction, lo_in: bool = True, hi_in: bool = True) -> Fraction:
    """The rational with the smallest denominator (then smallest |numerator|) in the interval from lo to hi; each
    end included iff its flag is set. The interval must not be empty. Continued fractions (Stern-Brocot)."""
    if hi < 0 or (hi == 0 and not hi_in):
        return -_simplest(-hi, -lo, hi_in, lo_in)
    if lo < 0 or (lo == 0 and lo_in):
        return Fraction(0)
    fl = lo.numerator // lo.denominator
    if fl == lo and lo_in:
        return Fraction(fl)
    n = Fraction(fl + 1)
    if n < hi or (n == hi and hi_in):
        return n
    # the interval lies in (fl, fl + 1): x = fl + 1/y with y from 1/(hi - fl) up to 1/(lo - fl) (infinite if lo = fl)
    ylo = 1 / (hi - fl)
    if lo == fl:
        k = ylo.numerator // ylo.denominator
        y = Fraction(k) if (k == ylo and hi_in) else Fraction(k + 1)
    else:
        y = _simplest(ylo, 1 / (lo - fl), hi_in, lo_in)
    return fl + 1 / y


def _candidates(lo: Fraction, hi: Fraction, written: Fraction, k: int = MAX_WITNESS_CANDIDATES) -> list[Fraction]:
    """The k rationals of [lo, hi] with the smallest denominators, in that order (ties: smaller |numerator|, then
    smaller value), then `written` if it is not among them. Best-first over a partition of the interval: the
    simplest point of a piece is the piece's minimum, so popping the smallest one gives the global order."""
    import heapq
    key = lambda x: (x.denominator, abs(x.numerator), x)          # noqa: E731
    s = _simplest(lo, hi)
    heap, out = [(key(s), s, lo, hi, True, True)], []
    while heap and len(out) < k:
        _, s, a, b, ai, bi = heapq.heappop(heap)
        out.append(s)
        for (c, d, ci, di) in ((a, s, ai, False), (s, b, False, bi)):
            if c < d:
                t = _simplest(c, d, ci, di)
                heapq.heappush(heap, (key(t), t, c, d, ci, di))
    if written not in out:
        out.append(written)
    return out


def _points(sizes: list[int]):
    """Rank vectors r (0 <= r_i < sizes[i]) in order of increasing sum, ties lexicographic: (0, ..., 0) first."""
    n = len(sizes)
    room = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        room[i] = room[i + 1] + sizes[i] - 1

    def rest(i, t):
        if i == n:
            yield ()
            return
        for r in range(max(0, t - room[i + 1]), min(sizes[i] - 1, t) + 1):
            for tail in rest(i + 1, t - r):
                yield (r,) + tail

    for t in range(room[0] + 1):
        yield from rest(0, t)


# ---------------------------------------------------------------- the search

def _dec(x: Fraction, places: int = 3) -> str:
    """x rounded to `places` decimals, as text (for reasons only)."""
    q = round(x * 10 ** places)
    sign = "-" if q < 0 else ""
    q = abs(q)
    return f"{sign}{q // 10 ** places}.{q % 10 ** places:0{places}d}"


def _fstr(x: Fraction) -> str:
    return str(x)


def _ivstr(a) -> list[str]:
    return [str(a[0]), str(a[1])]


class _Search:
    LIMIT_NAME = "physverify/rk_box.py MAX_STEPS"      # named in the limit reason

    def __init__(self, prob: Problem, max_steps: int):
        self.P = prob
        self.max_steps = max_steps
        self.steps = 0
        self.box = prob.box()
        self.grad: dict = {}
        self.witness_stats = None
        self.more = prob.implicit or prob.claim_extra is not None   # certificates carry the implicit keys

    def tick(self, what):
        self.steps += 1
        if self.steps > self.max_steps:
            raise _Limit(f"limit: more than {self.max_steps} steps ({what}; "
                         f"{self.LIMIT_NAME})")

    def dg(self, k, i):
        if (k, i) not in self.grad:
            self.grad[(k, i)] = _pderiv(self.P.conditions[k][1], i)
        return self.grad[(k, i)]

    # REFUTED
    def enclose(self, g, deriv):
        """(enclosure of g over the whole box, form): the natural extension, then, if that holds 0, the mean-value
        form at the printed values; deriv(i) is dg/dx_i."""
        enc = _pevali(g, self.box)
        if enc[0] <= 0 <= enc[1] and self.box:
            v = _peval(g, self.P.center)
            mv = (v, v)
            for i in _pvars(g):
                mv = _iadd(mv, _imul(_pevali(deriv(i), self.box), (-self.P.half[i], self.P.half[i])))
            return mv, "mean_value"
        return enc, "natural"

    def refute(self):
        for k, (label, g, req) in enumerate(self.P.conditions):
            self.tick("refutation")
            enc, form = self.enclose(g, lambda i, k=k: self.dg(k, i))
            if enc[0] <= 0 <= enc[1]:
                continue
            out = {"condition": label, "required": str(req),
                   "enclosure": _ivstr((enc[0] + req, enc[1] + req)), "interval_form": form}
            if label == R_INF:
                # Q10 as registered: the z^s coefficients of P (+-det(A - 1 b^T), the row) AND of Q (+-det A)
                # must both exclude 0 over the whole box; then R(inf) = P_s / Q_s != 0 for every method in it.
                # The z^s coefficient of Q = det(I - zA) is (-1)^s det A and that of P = det(I - zA + z 1 b^T)
                # is (-1)^s det(A - 1 b^T), so this test is Q10 as registered, not a new rule.
                # With det A's enclosure holding 0 the row is not used for a refutation (verify decides).
                denc, dform = self.enclose(self.P.detA, lambda i: _pderiv(self.P.detA, i))
                if denc[0] <= 0 <= denc[1]:
                    continue
                out.update(det_A=_ivstr(denc), det_A_interval_form=dform,
                           stability_condition="r_inf")      # box-wide: no method in the box has R(inf) = 0
            return out
        return None

    # VERIFIED
    def jac(self, rows, cols, x):
        return [[_peval(self.dg(k, i), x) for i in cols] for k in rows]

    def lp_start(self, rows):
        """u minimising max |u_i| subject to the conditions linearized at the printed values (J_u u = -g), by
        the exact simplex of exactlp.py on data rounded to LP_BITS; (u, t) or (None, None) if the LP fails."""
        from .schemes.exactlp import minimize
        P, n, m = self.P, len(self.P.names), len(rows)
        x = P.center
        Jx = self.jac(rows, list(range(n)), x)
        Ju = [[_rnd(Jx[r][i] * P.half[i], LP_BITS) for i in range(n)] for r in range(m)]
        f = [_rnd(_peval(P.conditions[k][1], x), LP_BITS) for k in rows]
        # z = (u+ [n], u- [n], t, s [n], s' [n]) >= 0
        N = 4 * n + 1
        M, r = [], []
        for a in range(m):
            M.append(Ju[a] + [-v for v in Ju[a]] + [Fraction(0)] * (2 * n + 1))
            r.append(-f[a])
        for i in range(n):
            row = [Fraction(0)] * N
            row[i], row[n + i], row[2 * n], row[2 * n + 1 + i] = ONE, -ONE, -ONE, ONE
            M.append(row)
            r.append(Fraction(0))
            row = [Fraction(0)] * N
            row[i], row[n + i], row[2 * n], row[3 * n + 1 + i] = -ONE, ONE, -ONE, ONE
            M.append(row)
            r.append(Fraction(0))
        cost = [Fraction(0)] * N
        cost[2 * n] = Fraction(1)
        self.tick("LP")
        sol = minimize(cost, M, r)
        if sol["status"] != "optimal":
            return None, None
        z = sol["z"]
        return [z[i] - z[n + i] for i in range(n)], sol["value"]

    def newton_point(self, rows):
        """A point of the box near the order-p conditions, or (None, reason)."""
        P, n = self.P, len(self.P.names)
        h = P.half
        u, t = self.lp_start(rows)
        if u is None:
            u = [Fraction(0)] * n
        elif t >= 1:
            return None, (f"the conditions linearized at the printed values need max |u| = {_dec(t)} > 1 "
                          "(u = shift / half-width): no point of the box is found near them (a linearization, "
                          "not a proof of absence)")
        clamped: set[int] = set()
        for _ in range(n - len(rows) + 1):
            for _step in range(NEWTON_STEPS):
                self.tick("Newton")
                x = [P.center[i] + h[i] * u[i] for i in range(n)]
                f = [_peval(P.conditions[k][1], x) for k in rows]
                if all(abs(v) < Fraction(1, 2 ** (MANTISSA_BITS - 30)) * (1 + max(h)) for v in f) and _step:
                    break
                cols = [i for i in range(n) if i not in clamped]
                if len(cols) < len(rows):
                    return None, "fewer unclamped entries than conditions"
                Jx = self.jac(rows, cols, x)
                Ju = [[_rnd(Jx[r][c] * h[cols[c]]) for c in range(len(cols))] for r in range(len(rows))]
                G = [[_rnd(sum(Ju[r][c] * Ju[q][c] for c in range(len(cols)))) for q in range(len(rows))]
                     for r in range(len(rows))]
                y = _solve(G, f)
                if y is None:
                    return None, "the Jacobian of the conditions is rank-deficient at the printed tableau"
                for c, i in enumerate(cols):
                    u[i] = _rnd(u[i] - sum(Ju[r][c] * y[r] for r in range(len(rows))))
            else:
                return None, f"Newton did not converge in {NEWTON_STEPS} steps"
            out = [i for i in range(n) if abs(u[i]) >= CLAMP and i not in clamped]
            if not out:
                return [P.center[i] + h[i] * u[i] for i in range(n)], None
            worst = max(out, key=lambda i: abs(u[i]))
            u[worst] = CLAMP if u[worst] > 0 else -CLAMP
            clamped.add(worst)
        return None, "the least-change point leaves the box"

    def free_sets(self, rows, x):
        P, n, m = self.P, len(self.P.names), len(rows)
        Jx = self.jac(rows, list(range(n)), x)
        Ju = [[_rnd(Jx[r][i] * P.half[i]) for i in range(n)] for r in range(m)]

        def greedy(forbid):
            a = [list(r) for r in Ju]
            rows_left, chosen = list(range(m)), []
            for _ in range(m):
                best, br, bc = Fraction(0), None, None
                for r in rows_left:
                    for c in range(n):
                        if c not in forbid and c not in chosen and abs(a[r][c]) > best:
                            best, br, bc = abs(a[r][c]), r, c
                if br is None:
                    return None
                for r in rows_left:
                    if r != br and a[r][bc]:
                        f = _rnd(a[r][bc] / a[br][bc])
                        a[r] = [_rnd(a[r][j] - f * a[br][j]) for j in range(n)]
                rows_left.remove(br)
                chosen.append(bc)
            return chosen

        first = greedy(set())
        if first is None:
            return []
        sets = [sorted(first)]
        for c in reversed(first):
            if len(sets) >= MAX_FREE_SETS:
                break
            self.tick("free sets")
            alt = greedy({c})
            if alt is not None and sorted(alt) not in sets:
                sets.append(sorted(alt))
        return sets

    def krawczyk(self, rows, F, x):
        """The certificate for free set F around the point x, or (None, reason)."""
        P = self.P
        m = len(rows)
        lo_box = self.box
        for i in range(len(x)):
            if not lo_box[i][0] <= x[i] <= lo_box[i][1]:
                return None, f"the point is outside the box in {P.names[i]}"
        rho = []
        for i in F:
            room = min(x[i] - lo_box[i][0], lo_box[i][1] - x[i])
            r = min(P.half[i] * SUBBOX, room / 2)
            if r <= 0:
                return None, f"no room in the box around the point in {P.names[i]}"
            rho.append(r)
        Jc = self.jac(rows, F, x)
        Y = _inverse([[_rnd(v) for v in row] for row in Jc])
        if Y is None:
            return None, "the Jacobian on this free set is singular at the point"
        X = [(x[i] - r, x[i] + r) for i, r in zip(F, rho)]
        Xfull = [(v, v) for v in x]
        for i, iv in zip(F, X):
            Xfull[i] = iv
        f = [_peval(P.conditions[k][1], x) for k in rows]
        JX = []
        for k in rows:
            self.tick("Krawczyk")
            JX.append([_pevali(self.dg(k, i), Xfull) for i in F])
        image = []
        for a in range(m):
            yf = sum(Y[a][r] * f[r] for r in range(m))
            acc = (x[F[a]] - yf, x[F[a]] - yf)
            for j in range(m):
                # M_aj = delta_aj - sum_r Y_ar J_rj(X)
                Maj = (Fraction(int(a == j)), Fraction(int(a == j)))
                for r in range(m):
                    Maj = _iadd(Maj, _iscale(-Y[a][r], JX[r][j]))
                acc = _iadd(acc, _imul(Maj, (-rho[j], rho[j])))
            image.append(acc)
        inside = all(X[a][0] < image[a][0] and image[a][1] < X[a][1] for a in range(m))
        if not inside:
            return None, "the Krawczyk image is not strictly inside the sub-box"
        det = None
        if P.claim_extra:
            det = _pevali(P.detA, Xfull)
            if det[0] <= 0 <= det[1]:
                return None, "det A is not shown != 0 over X x {fixed} (its enclosure contains 0)"
        fixed = {P.names[i]: _fstr(x[i]) for i in range(len(x)) if i not in F}
        cert = {"conditions": [P.conditions[k][0] for k in rows], "free": [P.names[i] for i in F],
                "fixed": fixed, "center": {P.names[i]: _fstr(x[i]) for i in F},
                "subbox": {P.names[i]: _ivstr(iv) for i, iv in zip(F, X)},
                "Y": [[_fstr(v) for v in row] for row in Y],
                "image": {P.names[i]: _ivstr(iv) for i, iv in zip(F, image)}}
        if self.more:
            cert.update(self.over(Xfull, det))
        return cert, None

    def over(self, Xfull, det):
        """The keys of an implicit (or R(inf)) route-(ii) certificate: every entry of A and b as an interval over
        X x {fixed} (exact entries and fixed box entries as points), and the enclosure of det A there."""
        P = self.P
        out = {"table_over_X": {"A": [[_ivstr(_pevali(a, Xfull)) for a in row] for row in P.A],
                                "b": [_ivstr(_pevali(v, Xfull)) for v in P.b]}}
        if det is not None:
            out["det_A"] = _ivstr(det)
        return out

    def witness(self):
        """An exact point of the box where every condition is 0, or None; sets self.witness_stats."""
        P = self.P
        cands = [_candidates(lo, hi, c) for (lo, hi), c in zip(self.box, P.center)]
        conds = [g for _, g, _ in P.conditions]
        tried, found, more = 0, None, False
        for ranks in _points([len(c) for c in cands]):
            if tried >= MAX_WITNESS_POINTS:
                more = True
                break
            self.tick("exact witness")
            tried += 1
            x = [c[r] for c, r in zip(cands, ranks)]
            if all(_peval(g, x) == 0 for g in conds):
                found = x
                break
        self.witness_stats = {"points_tried": tried, "bound": MAX_WITNESS_POINTS, "bound_hit": more,
                              "found": found is not None}
        return found

    def verify(self, free_sets=None, witness=True):
        P = self.P
        rows, exact_ok = [], []
        for k, (label, g, req) in enumerate(P.conditions):
            if _pvars(g):
                rows.append(k)
            elif g:
                # refute() catches it, except the R(inf) row where det A = 0 too (Q10 needs both nonzero)
                return None, f"condition {label} fails exactly"
            else:
                exact_ok.append(label)
        if not rows:
            cert = {"conditions": [], "free": [], "fixed": {P.names[i]: _fstr(P.center[i])
                                                            for i in range(len(P.names))},
                    "center": {}, "subbox": {}, "Y": [], "image": {}, "exact": exact_ok}
            if self.more:
                pt = [(v, v) for v in P.center]
                det = _pevali(P.detA, pt) if P.claim_extra else None
                if det is not None and det[0] == 0:
                    return None, "det A = 0 at the box entries' printed values: R(inf) = 0 is not shown (deg Q < s)"
                cert.update(self.over(pt, det))
            return cert, None
        wnote = ""
        if witness:
            w = self.witness()
            if w is not None:
                cert = {"method": "exact witness", "witness": {P.names[i]: _fstr(v) for i, v in enumerate(w)},
                        "conditions": [lab for lab, _, _ in P.conditions],
                        "points_tried": self.witness_stats["points_tried"]}
                if self.more:
                    cert["table_at_witness"] = {"A": [[_fstr(_peval(a, w)) for a in row] for row in P.A],
                                                "b": [_fstr(_peval(v, w)) for v in P.b]}
                if P.claim_extra:
                    d = _peval(P.detA, w)
                    if d == 0:
                        return None, ("det A = 0 at the exact witness (found after "
                                      f"{self.witness_stats['points_tried']} points): R(inf) = 0 is not shown there "
                                      "(deg Q < s); never a pass")
                    cert["det_A"] = _fstr(d)
                return cert, None
            st = self.witness_stats
            wnote = (f"no exact witness among {st['points_tried']} candidate points"
                     + (f" (bound MAX_WITNESS_POINTS = {MAX_WITNESS_POINTS} reached)" if st["bound_hit"] else
                        " (all candidate points tried)") + "; ")
        if len(P.names) < len(rows):
            return None, (wnote + ("overdetermined: " if self.more else "")
                          + f"fewer decimal entries ({len(P.names)}) than conditions that involve them "
                          f"({len(rows)}): no square system to certify")
        x, why = self.newton_point(rows)
        if x is None:
            return None, wnote + why
        if free_sets is None:
            sets = self.free_sets(rows, x)
            if not sets:
                return None, wnote + "no free set: the Jacobian at the point has rank below the number of conditions"
        else:
            idx = {n: i for i, n in enumerate(P.names)}
            sets = []
            for S in free_sets:
                if len(S) != len(rows) or any(v not in idx for v in S):
                    raise Unsupported(f"free set {S}: {len(rows)} names of decimal entries {P.names} expected")
                sets.append(sorted(idx[v] for v in S))
        fails = []
        for t, F in enumerate(sets):
            cert, why = self.krawczyk(rows, F, x)
            if cert is not None:
                cert["free_set_tried"] = t + 1
                cert["free_sets_total"] = len(sets)
                cert["exact"] = exact_ok
                cert["method"] = "Krawczyk"
                return cert, None
            fails.append(f"set {t + 1} {[P.names[i] for i in F]}: {why}")
        return None, wnote + "Krawczyk failed for all tried free sets (" + "; ".join(fails) + ")"


# ---------------------------------------------------------------- the verdict

def _halfwidth_text(h: Fraction) -> str:
    """A half-width as short exact text: 5*10^-k as "5e-k", anything else as the fraction."""
    k = 0
    while k < 400 and h * 10 ** k != 5:
        k += 1
    return f"5e-{k}" if h * 10 ** k == 5 else str(h)


def _widths(box: dict) -> str:
    """The box per entry, by width class: "+-5e-16 on A[2][1], b[1]; +-5e-7 on b[2]; every other entry exact"."""
    groups: dict = {}
    for name, (lo, hi) in box.items():
        h = (Fraction(hi) - Fraction(lo)) / 2
        groups.setdefault(h, []).append(name)
    parts = [f"+-{_halfwidth_text(h)} on {', '.join(groups[h])}" for h in sorted(groups)]
    return "; ".join(parts) + "; every other entry exact"


def _shown(c: dict) -> str:
    """The witness part of a VERIFIED text, from the order certificate c."""
    if c.get("method") == "exact witness":
        w = c["witness"]
        return (", ".join(f"{k} = {v}" for k, v in w.items()) if len(w) <= WITNESS_PRINT
                else f"{len(w)} entries, the certificate's 'witness'")
    if c.get("free"):
        return (f"a unique exact root in the certificate's Krawczyk sub-box of {', '.join(c['free'])}"
                + (", the other box entries at the certificate's 'fixed' values" if c.get("fixed") else ""))
    return "the certificate's 'fixed' values (no condition involves a box entry)"


def text(verdict: str, p: int, *, exact: bool, condition: str | None = None, reason: str | None = None,
         certificate: dict | None = None, extra: str | None = None) -> str:
    """The printed sentence of a verdict, generated from it and its certificate (labels agreed 2026-12-02: a box
    VERIFIED says 'a method in the box' and names its witness; a box REFUTED gives every entry's half-width).
    With extra="r_inf_zero" the claim reads "order p and R(inf) = 0"."""
    if extra:
        p = f"{p} and {R_INF}"
    if verdict == VERIFIED:
        if exact:
            return f"VERIFIED: this tableau has order {p}"
        return f"VERIFIED: a method in the box has order {p} (witness: {_shown(certificate or {})})"
    if verdict == REFUTED:
        if exact:
            return f"REFUTED: this tableau does not have order {p} (condition {condition} fails)"
        return (f"REFUTED: no method in the box has order {p} "
                f"(condition {condition} excluded over the box; box per entry: {_widths(certificate['box'])})")
    return f"UNKNOWN: {reason}"


def order(method: dict, p: int, *, free_sets: list | None = None, steps: int | None = None,
          witness: bool = True, extra: str | None = None) -> dict:
    """The verdict on "the printed tableau `method` has order p" (box semantics; see the module docstring).
    Returns {"verdict", "text", "certificate", "reason", "exact", "witness_search", "seconds"} ("seconds" is the
    measured time, informational; `steps` replaces MAX_STEPS for this call). `free_sets`, if
    given, replaces the heuristic's list of free sets (each a list of entry names such as "A[2][1]", "b[3]",
    "alpha[2][0]"). `witness=False` skips the exact-witness step (tests use it to reach the Krawczyk step);
    witness_search is None when the step did not run, else {points_tried, bound, bound_hit, found}.
    `extra="r_inf_zero"` adds det(A - 1 b^T) = 0 (label R_INF) to the same system (module docstring, IMPLICIT)."""
    from . import rk_box_recheck
    t0 = time.monotonic()
    limit = MAX_STEPS if steps is None else steps
    prob = Problem(method, p, extra)
    exact = not prob.names
    out = {"exact": exact}

    def done(verdict, cert=None, reason=None, condition=None):
        if verdict in (VERIFIED, REFUTED):
            ok, why = rk_box_recheck.recheck(cert)
            if not ok:
                verdict, reason, cert = UNKNOWN, f"certificate failed re-check: {why}", cert
        out.update(verdict=verdict, certificate=cert, reason=reason,
                   text=text(verdict, p, exact=exact, condition=condition, reason=reason, certificate=cert,
                             extra=extra),
                   witness_search=search.witness_stats, seconds=time.monotonic() - t0)
        return out

    base = {"form": prob.form, "input": method[prob.form], "p": p,
            "box": {n: _ivstr(iv) for n, iv in zip(prob.names, prob.box())}}
    if prob.implicit or extra is not None:
        base.update(implicit=prob.implicit, extra=extra, assumptions=prob.assumptions)
    search = _Search(prob, limit)
    try:
        ref = search.refute()
        if ref is not None:
            return done(REFUTED, {**base, "kind": "refuted", **ref}, condition=ref["condition"])
        cert, why = search.verify(free_sets, witness)
    except _Limit as e:
        return done(UNKNOWN, reason=str(e))
    if cert is None:
        return done(UNKNOWN, reason=f"no condition excluded over the box; {why}")
    return done(VERIFIED, {**base, "kind": "verified", **cert})


# ---------------------------------------------------------------- A- and L-stability (module docstring, STABILITY)

KIND_CLAIM = {"A": "a_stable", "L": "l_stable"}


def _point_table(prob: Problem, x):
    """A and b of a Butcher problem with the box variables at the exact values x (structural zeros 0)."""
    return [[_peval(a, x) for a in row] for row in prob.A], [_peval(v, x) for v in prob.b]


def _box_table(prob: Problem, X):
    """A and b of a Butcher problem as intervals with the box variables in the intervals X."""
    return [[_pevali(a, X) for a in row] for row in prob.A], [_pevali(v, X) for v in prob.b]


def stable(method: dict, p: int | None, kind: str, *, free_sets: list | None = None, steps: int | None = None,
           witness: bool = True) -> dict:
    """The verdict on "a method in the printed box of `method` has order p and is A-stable" (kind "A") or
    "... L-stable" (kind "L"); module docstring, STABILITY. p None: only the box-wide refutations (Q9).
    Returns {"claim", "kind", "p", "verdict", "text", "reason", "route", "certificate", "exact", "witness_search",
    "seconds"}. free_sets, steps and witness are passed to `order`. A malformed input (a binary float, a bad
    shape, a Shu-Osher form, a bad kind or p) raises Unsupported, as `order` does."""
    from . import irk, irk_box, rk_box_recheck
    t0 = time.monotonic()
    if kind not in KIND_CLAIM:
        raise Unsupported(f"kind {kind!r}: 'A' (A-stable) or 'L' (L-stable)")
    if not isinstance(method, dict) or list(method) != ["butcher"]:
        raise Unsupported("stability claims take a Butcher table {'butcher': {'A', 'b'[, 'c']}} (a Shu-Osher "
                          "input is the form of an explicit method)")
    if p is not None and (not isinstance(p, int) or isinstance(p, bool) or not 1 <= p <= MAX_ORDER):
        raise Unsupported(f"order {p!r}: this module decides orders 1..{MAX_ORDER} (or None: box-wide only)")
    prob = Problem(method, 1 if p is None else p)       # reads every entry: a float or a bad shape is refused here
    claim, word = KIND_CLAIM[kind], f"{kind}-stable"
    exact = not prob.names
    printed = prob.box()
    A_pr, b_pr = _box_table(prob, printed)
    claim_text = f"order {p}" + (f" and {R_INF}" if kind == "L" else "")
    cert = {"form": "butcher", "input": method["butcher"], "p": p, "claim_kind": kind, "route": None, "box": None,
            "printed_box": {n: _ivstr(iv) for n, iv in zip(prob.names, printed)}}
    out = {"claim": claim, "kind": kind, "p": p, "exact": exact, "witness_search": None}

    def done(verdict, txt=None, reason=None):
        if verdict in (VERIFIED, REFUTED):
            ok, why = rk_box_recheck.recheck_stable({"verdict": verdict, "certificate": cert})
            if not ok:
                verdict, reason = UNKNOWN, f"certificate failed re-check: {why}"
        if verdict == UNKNOWN:
            txt = f"UNKNOWN: {reason}"
        out.update(verdict=verdict, text=txt, reason=reason, route=cert["route"], certificate=cert,
                   seconds=time.monotonic() - t0)
        return out

    def widths():
        return _widths(cert["printed_box"])

    # 1. box-wide refutations over the whole printed box (Q4, Q10); no order needed
    bw = irk_box.refute_over_box(A_pr, b_pr, kind)
    cert["box_wide"] = bw
    if bw["verdict"] == REFUTED:
        cert.update(route="box_wide", box="printed", stability=bw)
        if exact:
            return done(REFUTED, f"REFUTED: this tableau is not {word} ({bw['reason']})")
        return done(REFUTED, f"REFUTED: no method in the box is {word} ({bw['reason']}; enclosures over the whole "
                             f"printed box, box per entry: {widths()})")
    if p is None:
        return done(UNKNOWN, reason=f"refused: an {word} claim needs an order p (Q9: x* is defined by the order "
                                    f"system); without it only the box-wide refutations apply, and none does "
                                    f"({bw['reason']})")

    # 2. the order, with R(inf) = 0 in the same system for L
    extra = "r_inf_zero" if kind == "L" else None
    try:
        od = order(method, p, free_sets=free_sets, steps=steps, witness=witness, extra=extra)
    except Unsupported as e:
        return done(UNKNOWN, reason=f"{claim_text} refused: {e}")
    out["witness_search"] = od["witness_search"]
    oc = cert["order"] = od["certificate"]
    if od["verdict"] == REFUTED:
        cert.update(route="order", box="printed")
        if exact:
            return done(REFUTED, f"REFUTED: this tableau does not have {claim_text} (route order: condition "
                                 f"{oc['condition']} fails), so it is not of order {p} and {word}")
        return done(REFUTED, f"REFUTED: no method in the box has order {p} and is {word} (route order: condition "
                             f"{oc['condition']} of {claim_text} excluded over the box; box per entry: {widths()})")
    if od["verdict"] != VERIFIED:
        return done(UNKNOWN, reason=f"{claim_text} not certified: {od['reason']}")
    fn = irk.l_stable if kind == "L" else irk.a_stable

    def exact_stability(x):
        A0, b0 = _point_table(prob, x)
        return fn([[str(v) for v in row] for row in A0], [str(v) for v in b0])

    # 3. an all-exact input: the box is a point, so a failure there is a REFUTED
    if exact:
        st = exact_stability([])
        cert.update(route="exact_table", box="printed", stability=st)
        if st["verdict"] == VERIFIED:
            return done(VERIFIED, f"VERIFIED: this tableau has order {p} and is {word}")
        if st["verdict"] == REFUTED:
            return done(REFUTED, f"REFUTED: this tableau has order {p} but is not {word} ({st['reason']})")
        return done(UNKNOWN, reason=f"order {p} holds; {claim}: {st['reason']}")

    # 3. route (i): exact stability at the exact witness
    if oc.get("method") == "exact witness":
        st = exact_stability([Fraction(oc["witness"][n]) for n in prob.names])
        cert.update(route="exact_witness", box="witness", stability=st)
        if st["verdict"] == VERIFIED:
            return done(VERIFIED, f"VERIFIED: a method in the box has order {p} and is {word} (witness: "
                                  f"{_shown(oc)})")
        return done(UNKNOWN, reason=f"{claim_text} holds at an exact witness, but {claim} there is "
                                    f"{st['verdict']} ({st['reason']}): a failure at one method of the box is "
                                    "UNKNOWN, never REFUTED (Q3)")

    # 4. route (ii): interval tests at x* over X x {fixed}
    X = []
    for i, n in enumerate(prob.names):
        iv = (tuple(Fraction(v) for v in oc["subbox"][n]) if n in oc["subbox"]
              else (Fraction(oc["fixed"][n]),) * 2)
        if not printed[i][0] <= iv[0] <= iv[1] <= printed[i][1]:
            return done(UNKNOWN, reason=f"X x {{fixed}} is not inside the printed box in {n}")
        X.append(iv)
    A_X, b_X = _box_table(prob, X)
    st = irk_box.stable_at_order_root(A_X, b_X, p, kind, order_route="krawczyk",
                                      order_conditions=list(oc["conditions"]) + list(oc.get("exact", [])))
    cert.update(route="krawczyk", box="krawczyk_X", stability=st, X=dict(oc["subbox"]),
                table={"A": [[_ivstr(v) for v in row] for row in A_X], "b": [_ivstr(v) for v in b_X]})
    if st["verdict"] == VERIFIED:
        return done(VERIFIED, f"VERIFIED: a method in the box has order {p} and is {word} (witness: {_shown(oc)})")
    return done(UNKNOWN, reason=f"{claim_text} certified by Krawczyk, but {claim} at x* over X x {{fixed}} is "
                                f"undecided ({st['reason']}): UNKNOWN, never REFUTED (Q3)")
