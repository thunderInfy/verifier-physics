"""Round-2 order verdicts for an explicit Runge-Kutta table: table kinds and stage times (design line of 2026-12-04,
benchmark/ARTIFACT_PREREG.md section 12, TABLE KIND and STAGE TIMES, with the team's amendment of the same day: a
finite decimal is an exact rational, so the exact check comes first for every kind).

Not wired into any claim kind and not run on any harvested record. Everything is decided by the pinned modules
physverify/rk_box.py (exact check, box check, the certificate re-check by rk_box_recheck.py) and its interval
machinery, imported, never copied.

THE INPUT. An item is A (s x s, explicit: entries on and above the diagonal must be exactly 0), b (s) and an
optional c (s). Every entry is an Entry(value, kind, radius, text):
* INTENDED: an integer quotient or an exact rational literal (1/6, 1//6, Rational). radius 0.
* WRITTEN-DECIMAL: a decimal literal, kept as its text. value = the exact rational of the written digits (never a
  binary double); radius = half a unit in the last written digit, 5*10^-(d+1) for d digits after the point (read by
  rk_box.entry, the rule rk_box and its re-check use for a printed box). A caller cannot choose another radius.
* COMPUTED: a binary double the code computes (route (b)). value = the double as an exact rational (every double is
  one); radius = the a-priori floating-point bound below.
An item's kind is the weakest among its entries: INTENDED > WRITTEN-DECIMAL > COMPUTED (the autonomous verdict uses
the entries of A and b, the non-autonomous one those of A, b and c).

THE COMPUTED BOUND. A double is an exact rational, so the computed table itself has no uncertainty; the question a
verdict on it answers is whether the table the code computes is, up to the code's floating-point error, a table of
order p. The radius r of a COMPUTED entry d bounds |d - v| for the real value v the code meant to compute. Default:
r = ulp(d)/2 (math.ulp), the bound when d is the correctly rounded value of v: a literal, or one IEEE operation on
exactly representable operands such as 1.0/6.0 (round to nearest puts v within half the gap on its side of d, and
both gaps are at most ulp(d)). It is NOT a bound for an entry the code computes with several rounded operations
(cancellation can make the error of 1 - sqrt(2)/2 exceed it relative to the result); for such an entry the caller
must pass its own r from an error analysis of the expression. The bound is a claim about how the double was
produced; a wrong r makes COMPUTED-OUTSIDE-BOUND unsound, so it is stated in every verdict.
COMPUTED-WITHIN-BOUND / COMPUTED-OUTSIDE-BOUND then mean: for each order condition g_t (sum_i b_i Phi_i(t) -
1/gamma(t), and c_i - sum_j a_ij where stage times are checked) the exact residual g_t(d) at the doubles is compared
with the a-priori bound of |g_t(x) - g_t(d)| over the box |x_i - d_i| <= r_i, i.e. the interval enclosure of g_t over
that box (rk_box's natural and mean-value forms, exact rational interval arithmetic, so evaluating the conditions
adds no rounding error of its own: that error is 0). OUTSIDE: some enclosure excludes 0, a proof that no table
within r of the doubles has order p; it is printed only when rk_box.order also REFUTES the enclosing decimal box
(each COMPUTED entry written as the tightest decimal whose half-unit box contains [d - r, d + r]), so the exclusion
is re-checked by rk_box_recheck.py; excluded over a larger box means excluded over ours. If the search excludes a
condition but the enclosing box is not refuted, the verdict is UNDECIDED. WITHIN: every enclosure contains 0, a
necessary condition only (the residual is as small as the bound allows; no common exact root is certified). We did
not use a fixed tolerance (say 1e-12): nothing would justify its value, and the enclosure is the tolerance derived
from r. A radius too wide for a decimal box with one place (r > 0.05) is refused (Unsupported).

THE VERDICT for an order p in 1..5, in this order:
1. EXACT PASS, every kind: the order conditions (with the stage-time conditions for the non-autonomous verdict) are
   evaluated exactly at the entries' rational values by rk_box.order (all entries exact points). If they all hold:
   VERIFIED, "the table as written (or computed) satisfies them"; the verdict carries the table_kind. A decimal
   such as 0.5 or 0.25 is exact, so a table written in such decimals can be VERIFIED. If they fail and the kind is
   INTENDED: REFUTED (exactly, with the failing condition).
2. WRITTEN-DECIMAL (and no COMPUTED entry), exact pass failed: rk_box.order on the written texts (INTENDED entries
   as exact points). Its VERIFIED (an exact witness or a Krawczyk certificate: an exact table in the box of written
   precision has order p, re-checked) -> WITHIN-WRITTEN-PRECISION; its REFUTED (some condition's enclosure over
   the box excludes 0) -> NOT-WITHIN-WRITTEN-PRECISION; its UNKNOWN -> UNDECIDED with its reason. We ask for a
   certified table in the box, not only for every enclosure to contain 0: per-condition containment is necessary,
   not sufficient (each condition could be met by a different table of the box), and the stronger reading is what
   gives UNDECIDED a meaning. The per-condition reading is reported too (residual_within_bound).
3. COMPUTED, exact pass failed: COMPUTED-WITHIN-BOUND or COMPUTED-OUTSIDE-BOUND as defined above.
A residual never gives VERIFIED; only step 1 does.

STAGE TIMES (c observed). Row i is consistent iff c_i = sum_j a_ij: CONSISTENT if it holds exactly at the values;
otherwise INCONSISTENT for exact rows (all entries of the row and c_i INTENDED), else CONSISTENT-WITHIN-BOUND if the
enclosure of c_i - sum_j a_ij over the box contains 0 and INCONSISTENT if it excludes 0. (The condition is linear and
rows share no entry, so here the natural enclosure is the exact range: CONSISTENT-WITHIN-BOUND means a table of the
box is consistent in every row.) The non-autonomous verdict for p:
* c absent: 'c not observed'.
* some row INCONSISTENT: NOT-CERTIFIED, with a text that follows the autonomous verdict. Certified (VERIFIED,
  WITHIN-WRITTEN-PRECISION, the only certified labels): 'order p certified for autonomous problems only;
  non-autonomous order NOT CERTIFIED'. COMPUTED-WITHIN-BOUND, a necessary condition only, never called certified:
  'autonomous order-p residuals within the rounding bound (necessary condition, not certified); non-autonomous order
  NOT CERTIFIED'. Otherwise 'non-autonomous order NOT CERTIFIED (the autonomous verdict is <label>)'. Each text ends
  with the inconsistent rows. Consistent c is sufficient for the autonomous conditions to imply the non-autonomous
  ones, not necessary; the extended conditions below say more.
* every row consistent: the three steps above on A, b AND the c conditions together (one exact table, one box,
  one certificate), so a box VERIFIED is a table of the box that has order p and consistent c.

EXTENDED NON-AUTONOMOUS CONDITIONS (the optional part, done): nonautonomous_order treats t as a component of a
partitioned method, t' = 1, advanced by the stage times c and, at the end of the step, by h (sum_i b_i = 1, which
order 1 requires anyway; how the code advances t is not observed, this is an assumption). The conditions are the
rooted trees with a black root whose leaves may be white (t' = 1 has zero derivatives, so a white node has no
children): sum_i b_i Phi_i(u) = 1/gamma(u), gamma of the uncoloured shape, a black child contributing
sum_j a_ij Phi_j and a white leaf c_i. With c_i = sum_j a_ij these coincide with the autonomous ones. Two results,
each with its first failing condition (tree):
* exact_order: the highest p <= 5 whose conditions all hold exactly at the entries' rational values (0 if order 1
  fails). For a WRITTEN-DECIMAL or COMPUTED item that is the order of those rationals themselves, not of a table of
  the box, and the report says so. It can be useless about the code: SSPRK(3,3)'s b as the doubles 1/6, 1/6, 2/3
  sums exactly to 1 - 2^-54, so exact_order is 0 for any c.
* within_bound_order (items with any non-INTENDED entry): the highest p such that every extended condition up to p
  has an enclosure over the entries' box (the written-precision box or the COMPUTED radii, the boxes _check uses)
  containing 0, by rk_box's enclosures (_Search.refute). A necessary condition only, not certified, and the text
  says so. For an all-INTENDED item it equals exact_order (no box). Always >= exact_order.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

from . import rk_box as R
from .schemes.checks import REFUTED, UNKNOWN, VERIFIED

INTENDED = "INTENDED"
WRITTEN = "WRITTEN-DECIMAL"
COMPUTED = "COMPUTED"
_RANK = {INTENDED: 0, WRITTEN: 1, COMPUTED: 2}

WITHIN_WRITTEN = "WITHIN-WRITTEN-PRECISION"
NOT_WITHIN_WRITTEN = "NOT-WITHIN-WRITTEN-PRECISION"
UNDECIDED = "UNDECIDED"
WITHIN_BOUND = "COMPUTED-WITHIN-BOUND"
OUTSIDE_BOUND = "COMPUTED-OUTSIDE-BOUND"
NOT_CERTIFIED = "NOT-CERTIFIED"
C_NOT_OBSERVED = "c not observed"
CERTIFIED = (VERIFIED, WITHIN_WRITTEN)

CONSISTENT = "CONSISTENT"
CONSISTENT_WITHIN = "CONSISTENT-WITHIN-BOUND"
INCONSISTENT = "INCONSISTENT"


@dataclass(frozen=True)
class Entry:
    """One table entry: its exact rational value, table_kind, a-priori radius and (WRITTEN-DECIMAL) its text."""
    value: Fraction
    kind: str
    radius: Fraction
    text: str | None = None


def intended(x) -> Entry:
    """An exact entry: an int, a Fraction or the text of an integer or a fraction a/b."""
    if isinstance(x, (bool, float)) or not isinstance(x, (int, Fraction, str)):
        raise R.Unsupported(f"INTENDED entry {x!r}: an int, a Fraction or 'a/b' text")
    if isinstance(x, str) and not R.EXACT.match(x):
        raise R.Unsupported(f"INTENDED entry {x!r}: not an integer or a fraction a/b")
    return Entry(Fraction(x.strip()) if isinstance(x, str) else Fraction(x), INTENDED, Fraction(0))


def written(text: str) -> Entry:
    """A decimal literal as written; value and radius as rk_box.entry reads them."""
    if not isinstance(text, str) or not R.DECIMAL.match(text):
        raise R.Unsupported(f"WRITTEN-DECIMAL entry {text!r}: the text of a decimal d.ddd")
    v, h = R.entry(text)
    return Entry(v, WRITTEN, h, text.strip())


def computed(x: float, radius=None) -> Entry:
    """A double the code computes. radius defaults to ulp(x)/2 (one correctly rounded operation; see the module
    docstring); pass a larger one, as an exact rational, for an entry computed by several rounded operations."""
    if isinstance(x, bool) or not isinstance(x, float) or not math.isfinite(x):
        raise R.Unsupported(f"COMPUTED entry {x!r}: a finite float")
    r = Fraction(math.ulp(x)) / 2 if radius is None else Fraction(radius)
    if r < 0:
        raise R.Unsupported(f"COMPUTED entry {x!r}: radius {radius!r} < 0")
    return Entry(Fraction(x), COMPUTED, r)


class _RadiusProblem(R.Problem):
    """rk_box.Problem with each entry's own radius (rk_box reads it from the text): an Entry of radius 0 is a
    constant, any other a box variable centred at its value. Only _poly differs; trees and conditions are rk_box's."""

    def _poly(self, name, x):
        if x.radius == 0:
            return R._pconst(x.value)
        self.names.append(name)
        self.center.append(x.value)
        self.half.append(x.radius)
        return R._pvar(len(self.names) - 1)


def _check_shape(A, b, c):
    if not isinstance(b, list) or not isinstance(A, list):
        raise R.Unsupported("A (s rows of s Entries) and b (s Entries) are required")
    s = len(b)
    if len(A) != s or any(not isinstance(r, list) or len(r) != s for r in A) or (
            c is not None and (not isinstance(c, list) or len(c) != s)):
        raise R.Unsupported(f"A must be {s} x {s} and c (if given) have {s} entries for {s} weights b")
    for e in [x for r in A for x in r] + b + (c or []):
        if not isinstance(e, Entry):
            raise R.Unsupported(f"{e!r}: every entry must be an Entry (intended, written, computed)")
    for i in range(s):
        for j in range(i, s):
            if A[i][j].value != 0 or A[i][j].radius != 0:
                raise R.Unsupported(f"A[{i + 1}][{j + 1}]: explicit methods only (exactly 0 on and above the "
                                    "diagonal)")


def _kind(entries) -> str:
    return max((e.kind for e in entries), key=_RANK.__getitem__, default=INTENDED)


def _upper_zero(A):
    s = len(A)
    return [[A[i][j] if j < i else Fraction(0) for j in range(s)] for i in range(s)]


def _method(A, b, c, conv):
    body = {"A": [[conv(e) for e in r] for r in A], "b": [conv(e) for e in b]}
    if c is not None:
        body["c"] = [conv(e) for e in c]
    return {"butcher": body}


def _as_text(e: Entry):
    if e.kind == COMPUTED:
        raise AssertionError("no COMPUTED entry reaches the written-precision box")
    return e.text if e.kind == WRITTEN else e.value


def _enclosing_text(e: Entry):
    """A decimal text whose printed box (half a unit in its last digit) contains [value - radius, value + radius],
    the tightest such text with at most 400 places; the exact value if radius is 0. WRITTEN entries keep their own
    text (its box is theirs)."""
    if e.kind != COMPUTED:
        return _as_text(e)
    if e.radius == 0:
        return e.value
    best = None
    for k in range(1, 401):
        h = Fraction(5, 10 ** (k + 1))
        if h < e.radius:
            break
        t = Fraction(round(e.value * 10 ** k), 10 ** k)
        if abs(e.value - t) + e.radius <= h:
            best = R._dec(t, k)
    if best is None:
        raise R.Unsupported(f"COMPUTED entry {e.value}: radius {e.radius} too wide for a decimal box with >= 1 place")
    return best


def _residual_test(A, b, c, p):
    """(excluded?, failing condition or None, max |residual| at the values) over the radius box, by rk_box's
    natural and mean-value enclosures."""
    prob = _RadiusProblem({"butcher": {"A": _upper_zero(A), "b": b, **({"c": c} if c is not None else {})}}, p)
    ref = R._Search(prob, float("inf")).refute()
    worst = max((abs(R._peval(g, prob.center)) for _, g, _ in prob.conditions), default=Fraction(0))
    return ref, worst


def _check(A, b, c, p) -> dict:
    """The three-step verdict of the module docstring on (A, b) or, with c, on (A, b, c)."""
    entries = [x for r in A for x in r] + b + (c or [])
    kind = _kind(entries)
    ex = R.order(_method(A, b, c, lambda e: e.value), p)
    out = {"table_kind": kind, "exact_pass": ex["verdict"], "exact_text": ex["text"]}
    if ex["verdict"] == VERIFIED:
        what = "as written" if kind != COMPUTED else "as computed"
        return {**out, "label": VERIFIED,
                "text": f"VERIFIED ({kind}): the table {what} satisfies the order-{p} conditions exactly"}
    if ex["verdict"] != REFUTED:
        return {**out, "label": UNDECIDED, "text": f"UNDECIDED: exact pass gave {ex['text']}"}
    if kind == INTENDED:
        return {**out, "label": REFUTED, "text": ex["text"]}
    ref, worst = _residual_test(A, b, c, p)
    out["residual_within_bound"] = ref is None
    out["max_abs_residual"] = str(worst)
    if kind == COMPUTED:
        radii = sorted({str(e.radius) for e in entries if e.radius})
        bound = f"a-priori radii {', '.join(radii)}"
        if ref is not None:
            sup = R.order(_method(A, b, c, _enclosing_text), p)
            out["box_text"] = sup["text"]
            if sup["verdict"] != REFUTED:
                return {**out, "label": UNDECIDED,
                        "text": (f"{UNDECIDED}: condition {ref['condition']} is excluded over the {bound}, but the "
                                 f"re-checked verdict on the enclosing decimal box is {sup['text']}")}
            return {**out, "label": OUTSIDE_BOUND, "certificate": sup["certificate"],
                    "text": (f"{OUTSIDE_BOUND}: no table within the {bound} of the entries has order {p} "
                             f"(condition {sup['certificate']['condition']} excluded over an enclosing decimal box, "
                             "re-checked)")}
        return {**out, "label": WITHIN_BOUND,
                "text": (f"{WITHIN_BOUND}: every order-{p} condition's enclosure over the {bound} contains its "
                         f"value (max |exact residual| at the doubles {R._dec(worst, 20)}); a necessary condition "
                         "only, not certified (no exact table in the box is certified)")}
    box = R.order(_method(A, b, c, _as_text), p)
    out["box_text"] = box["text"]
    out["certificate"] = box["certificate"]
    if box["verdict"] == VERIFIED:
        return {**out, "label": WITHIN_WRITTEN, "text": f"{WITHIN_WRITTEN}: {box['text']}"}
    if box["verdict"] == REFUTED:
        return {**out, "label": NOT_WITHIN_WRITTEN, "text": f"{NOT_WITHIN_WRITTEN}: {box['text']}"}
    return {**out, "label": UNDECIDED, "text": f"{UNDECIDED}: {box['text']}"}


def stage_times(A, c) -> list[dict]:
    """Per row i: CONSISTENT / CONSISTENT-WITHIN-BOUND / INCONSISTENT for c_i = sum_j a_ij (module docstring)."""
    out = []
    for i, ci in enumerate(c):
        row = A[i][:i]
        g = ci.value - sum((e.value for e in row), Fraction(0))
        if g == 0:
            lab = CONSISTENT
        elif _kind(row + [ci]) == INTENDED:
            lab = INCONSISTENT
        else:
            lo = ci.value - ci.radius - sum((e.value + e.radius for e in row), Fraction(0))
            hi = ci.value + ci.radius - sum((e.value - e.radius for e in row), Fraction(0))
            lab = CONSISTENT_WITHIN if lo <= 0 <= hi else INCONSISTENT
        out.append({"row": i + 1, "label": lab, "c": str(ci.value), "row_sum": str(ci.value - g)})
    return out


def _bicoloured(p):
    """(label, order, gamma) of every tree up to order p with a black root and black or white ("w") leaves; the
    uncoloured shapes are rk_box.trees, every leaf below the root coloured both ways, duplicates merged."""
    def colour(lab):
        kids = R._children(lab)
        if not kids:
            return {"t"}
        res = [[]]
        for k in kids:
            res = [r + [x] for r in res for x in sorted({"t", "w"} if k == "t" else colour(k))]
        return {"[" + ",".join(sorted(r)) + "]" for r in res}

    out = {}
    for lab, n, g in R.trees(p):
        for col in colour(lab):
            out[col] = (n, g)
    return sorted(((lab, n, g) for lab, (n, g) in out.items()), key=lambda t: (t[1], t[0]))


class _ExtendedProblem(_RadiusProblem):
    """The radius box of (A, b, c) as in _RadiusProblem, with rk_box's conditions replaced by the extended
    non-autonomous ones of every bicoloured tree up to rk_box.MAX_ORDER, as rk_box polynomials in the box variables
    (a white leaf contributes the polynomial of c_i), in the order of _bicoloured."""

    def __init__(self, A, b, c):
        self.cpoly = []
        super().__init__({"butcher": {"A": _upper_zero(A), "b": b, "c": c}}, 1)
        s, rows = self.s, {}

        def phi(lab):
            if lab not in rows:
                vec = [R._pconst(1)] * s
                for k in R._children(lab):
                    if k == "w":
                        w = self.cpoly
                    else:
                        ph = phi(k)
                        w = [{}] * s
                        for i in range(s):
                            for j in range(i):
                                w[i] = R._padd(w[i], R._pmul(self.A[i][j], ph[j]))
                    vec = [R._pmul(vec[i], w[i]) for i in range(s)]
                rows[lab] = vec
            return rows[lab]

        self.conditions, self.orders = [], []
        for lab, n, g in _bicoloured(R.MAX_ORDER):
            ph = phi(lab)
            gp = R._pconst(Fraction(-1, g))
            for i in range(s):
                gp = R._padd(gp, R._pmul(self.b[i], ph[i]))
            self.conditions.append((lab, gp, Fraction(1, g)))
            self.orders.append(n)

    def _poly(self, name, x):
        P = super()._poly(name, x)
        if name.startswith("c["):
            self.cpoly.append(P)
        return P


def _within_bound_order(A, b, c):
    """(highest p <= MAX_ORDER such that every extended condition up to p has an enclosure over the entries' box
    containing 0, first excluded tree or None, None or the enclosure of sum_i b_i Phi_i(u) over the box with the
    value 1/gamma it excludes), by rk_box's natural and mean-value
    enclosures (_Search.refute on _ExtendedProblem). Necessary only: no exact table of the box is certified."""
    prob = _ExtendedProblem(A, b, c)
    ref = R._Search(prob, float("inf")).refute()
    if ref is None:
        return R.MAX_ORDER, None, None
    n = prob.orders[[lab for lab, _, _ in prob.conditions].index(ref["condition"])]
    return n - 1, ref["condition"], {"enclosure": ref["enclosure"], "required": ref["required"]}


def nonautonomous_order(A, b, c) -> dict:
    """The extended (partitioned, t a component) conditions, two ways (module docstring): exact_order, the highest
    p <= 5 whose conditions hold exactly at the entries' rational values, and within_bound_order, the highest p whose
    conditions all have an enclosure over the entries' box (written precision or COMPUTED radius) containing 0, a
    necessary condition only; with the first failing condition (tree) of each. "order" and
    "first_failing_condition" are the exact ones."""
    _check_shape(A, b, c)
    s = len(b)
    a = [[e.value for e in r] for r in A]
    bb = [e.value for e in b]
    cc = [e.value for e in c]

    def phi(lab):
        if lab == "t":
            return [Fraction(1)] * s
        vec = [Fraction(1)] * s
        for k in R._children(lab):
            if k == "w":
                w = cc
            else:
                ph = phi(k)
                w = [sum((a[i][j] * ph[j] for j in range(i)), Fraction(0)) for i in range(s)]
            vec = [vec[i] * w[i] for i in range(s)]
        return vec

    best, failed = R.MAX_ORDER, None
    for lab, n, g in _bicoloured(R.MAX_ORDER):
        if n > best:
            break
        ph = phi(lab)
        if sum((bb[i] * ph[i] for i in range(s)), Fraction(0)) != Fraction(1, g):
            best, failed = n - 1, lab
    kind = _kind([x for r in A for x in r] + b + c)
    out = {"order": best, "first_failing_condition": failed, "table_kind": kind,
           "exact_order": best, "exact_first_failing_condition": failed}
    if kind == INTENDED:
        return {**out, "within_bound_order": best, "within_bound_first_failing_condition": failed,
                "text": f"extended non-autonomous conditions hold exactly up to order {best}"
                        f"{_failing(failed, best)} (an INTENDED item: no box, within_bound_order = exact_order)"}
    wb, wfail, enc = _within_bound_order(A, b, c)
    radius = "written-precision box" if kind == WRITTEN else "box of the a-priori radii"
    return {**out, "within_bound_order": wb, "within_bound_first_failing_condition": wfail,
            "within_bound_enclosure": enc,
            "text": (f"extended non-autonomous conditions hold exactly up to order {best}{_failing(failed, best)} "
                     f"(a {kind} item: the order of these rationals themselves, not of a table in the box); every "
                     f"extended condition's enclosure over the {radius} contains 0 up to order {wb}"
                     f"{_failing(wfail, wb)} (a necessary condition only, not certified)")}


def _failing(tree, order):
    return "" if tree is None else f" (first failing condition {tree}, order {order + 1})"


def verdicts(A, b, c=None, orders=range(1, R.MAX_ORDER + 1), extended=True) -> dict:
    """Autonomous and non-autonomous verdicts per order p for one item (lists of Entry; see the module docstring)."""
    _check_shape(A, b, c)
    out = {"table_kind": _kind([x for r in A for x in r] + b), "stage_times": None, "orders": {}}
    st = None
    if c is not None:
        out["table_kind_with_c"] = _kind([x for r in A for x in r] + b + c)
        st = stage_times(A, c)
        out["stage_times"] = st
        if extended:
            out["nonautonomous_order"] = nonautonomous_order(A, b, c)
    bad = [r["row"] for r in st or [] if r["label"] == INCONSISTENT]
    for p in orders:
        auto = _check(A, b, None, p)
        if c is None:
            non = {"label": C_NOT_OBSERVED, "text": C_NOT_OBSERVED}
        elif bad:
            if auto["label"] in CERTIFIED:
                why = f"order {p} certified for autonomous problems only; non-autonomous order NOT CERTIFIED"
            elif auto["label"] == WITHIN_BOUND:
                why = (f"autonomous order-{p} residuals within the rounding bound (necessary condition, not "
                       "certified); non-autonomous order NOT CERTIFIED")
            else:
                why = f"non-autonomous order NOT CERTIFIED (the autonomous verdict is {auto['label']})"
            non = {"label": NOT_CERTIFIED, "text": f"{why} (stage times inconsistent in rows {bad})"}
        else:
            non = _check(A, b, c, p)
        out["orders"][p] = {"autonomous": auto, "nonautonomous": non}
    return out
