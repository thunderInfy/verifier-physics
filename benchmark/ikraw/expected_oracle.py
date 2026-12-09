"""Expected values of the implicit-Krawczyk known-answer ladder, benchmark/prereg/20261209T112416Z-prereg-ikraw-ladder.md.
Standalone; imports nothing from physverify (and physverify never imports this directory).

    uv run python -I benchmark/ikraw/expected_oracle.py      # output: benchmark/ikraw/ORACLE_OUT.txt, verbatim

Every section is labelled with the entry's row ID (N1..N7d, M1, M2, M2b, C1..C5, P1..P5). Each row ends with CHECK
lines comparing a computed value with the value written in the entry (typed into the check call); any mismatch is
printed and the run exits 1. M2's Jacobian rank comes from jac_check.py, loaded by path.

Arithmetic: Python Fraction only. Irrational tables live in Q(sqrt d) (d = 2 or 3), written here as pairs a + b sqrt d
with exact signs (compare a^2 with b^2 d). Nothing in this file is a proof of box-existence: Krawczyk is the
checker's job. What the oracle does, per row:
  * the exact table: every order condition up to p+1 exactly (residuals in Q(sqrt d));
  * the printed text: the exact table rounded to D places (correct rounding, exact integer square roots), and an
    exact check that every printed box contains the exact entry (so the box holds an order-p table);
  * REFUTED expectations: a rigorous rational interval enclosure of every condition over the whole printed box
    (nested natural extension); which ones exclude 0, and the first in the checker's tree order;
  * route expectations: its own re-implementation of the witness-candidate rule written in rk_box's docstring
    (3 simplest rationals per box entry, then the written decimal; points by increasing rank sum, ties
    lexicographic, at most 512) and whether an exact witness appears, with and without the L-stability equation
    det(A - 1 b^T) = 0; n (box entries) against m (conditions involving them), i.e. whether a square system exists;
  * stability: P, Q, E(t), Routh first column of Q(-z), R(inf) exactly at the exact table, and interval
    enclosures over the WHOLE printed box of every E coefficient, the Routh entries and the leading coefficients
    of P and Q (X is inside the box, so a sign fixed over the box is fixed at the Krawczyk root x*).
"""
from fractions import Fraction as F
from itertools import permutations
from math import isqrt
import heapq

# ================================================================ Q(sqrt d)


class K:
    """a + b sqrt(d), d a fixed non-square positive integer (d = 1 means b = 0: plain rationals)."""
    __slots__ = ("a", "b", "d")

    def __init__(self, a, b=0, d=1):
        self.a, self.b, self.d = F(a), F(b), d
        if d == 1:
            self.a, self.b = self.a + self.b, F(0)

    def _c(self, o):
        return o if isinstance(o, K) else K(o, 0, self.d)

    def _dd(self, o):
        if self.d == 1:
            return o.d
        assert o.d in (1, self.d), "mixed fields"
        return self.d

    def __add__(self, o):
        o = self._c(o); return K(self.a + o.a, self.b + o.b, self._dd(o))
    __radd__ = __add__

    def __neg__(self):
        return K(-self.a, -self.b, self.d)

    def __sub__(self, o):
        return self + (-self._c(o))

    def __rsub__(self, o):
        return self._c(o) - self

    def __mul__(self, o):
        o = self._c(o); d = self._dd(o)
        return K(self.a * o.a + self.b * o.b * d, self.a * o.b + self.b * o.a, d)
    __rmul__ = __mul__

    def inv(self):
        n = self.a * self.a - self.b * self.b * self.d
        assert n != 0
        return K(self.a / n, -self.b / n, self.d)

    def __truediv__(self, o):
        return self * self._c(o).inv()

    def sign(self):
        a, b, d = self.a, self.b, self.d
        sa, sb = (a > 0) - (a < 0), (b > 0) - (b < 0)
        if sb == 0:
            return sa
        if sa == 0 or sa == sb:
            return sb
        return sa if a * a > b * b * d else -sa   # never equal: d is not a square

    def iszero(self):
        return self.a == 0 and self.b == 0

    def approx(self, places=12):
        """decimal text, correctly rounded (exact)."""
        return fmt(rnd(self, places), places)

    def __repr__(self):
        if self.b == 0:
            return str(self.a)
        return f"{self.a} + {self.b}*sqrt{self.d}"


def floor_k(x: K) -> int:
    """floor(x) exactly."""
    if x.b == 0:
        return x.a.__floor__()
    # x = a + b sqrt d; bracket b sqrt d by integer square roots at growing precision until floor is decided
    N = 10 ** 30
    while True:
        p, q = x.b.numerator, x.b.denominator
        r = isqrt(x.d * p * p * N * N)            # r <= |p| sqrt(d) N < r + 1
        if p >= 0:
            lo, hi = x.a + F(r, q * N), x.a + F(r + 1, q * N)
        else:
            lo, hi = x.a - F(r + 1, q * N), x.a - F(r, q * N)
        if lo.__floor__() == hi.__floor__() and hi != hi.__floor__():
            return lo.__floor__()
        N *= 10 ** 10


def rnd(x: K, places: int) -> int:
    """round(x * 10^places), half up; asserts the value is not a tie."""
    return floor_k(x * 10 ** places + F(1, 2))


def fmt(k: int, places: int) -> str:
    sign = "-" if k < 0 else ""
    k = abs(k)
    return f"{sign}{k // 10 ** places}.{k % 10 ** places:0{places}d}"


# ================================================================ printed entries and boxes


def read(text):
    """(value, half-width) of a printed entry: d.ddd has half 5*10^-(digits+1); "a/b" or an integer is exact."""
    t = text.strip()
    if "." in t:
        digits = len(t.split(".")[1])
        return F(t), F(5, 10 ** (digits + 1))
    return F(t), F(0)


def printed(A, b, places, exact_zero=True):
    """The exact table (entries K) printed to `places` decimals; exact zeros printed "0"."""
    s = len(b)
    pA = [[("0" if (exact_zero and A[i][j].iszero()) else fmt(rnd(A[i][j], places), places)) for j in range(s)]
          for i in range(s)]
    pb = [fmt(rnd(x, places), places) for x in b]
    return pA, pb


def entries(pA, pb):
    """[(name, value, half)] in the checker's variable order: A row-major (all j), then b. A printed zero ON OR ABOVE
    the diagonal ("0", "0.000", ...) is an exact structural zero (entry semantics (a)); below the diagonal and in b a
    printed "0.000" stays a box entry (as rk_box reads it today; row C4)."""
    s = len(pb)
    out = []
    for i in range(s):
        for j in range(s):
            v, h = read(pA[i][j])
            if j >= i and v == 0:
                h = F(0)
            out.append((f"A[{i + 1}][{j + 1}]", v, h))
    for i in range(s):
        out.append((f"b[{i + 1}]",) + read(pb[i]))
    return out


def box_contains(pA, pb, A, b):
    ok = True
    for (name, v, h), x in zip(entries(pA, pb), [A[i][j] for i in range(len(b)) for j in range(len(b))] + list(b)):
        if not ((x - (v - h)).sign() >= 0 and ((v + h) - x).sign() >= 0):
            ok = False
    return ok


# ================================================================ intervals


class Iv:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = F(lo)
        self.hi = F(lo if hi is None else hi)

    def _c(self, o):
        return o if isinstance(o, Iv) else Iv(o)

    def __add__(self, o):
        o = self._c(o); return Iv(self.lo + o.lo, self.hi + o.hi)
    __radd__ = __add__

    def __neg__(self):
        return Iv(-self.hi, -self.lo)

    def __sub__(self, o):
        return self + (-self._c(o))

    def __rsub__(self, o):
        return self._c(o) - self

    def __mul__(self, o):
        o = self._c(o)
        p = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return Iv(min(p), max(p))
    __rmul__ = __mul__

    def __truediv__(self, o):
        o = self._c(o)
        assert o.lo > 0 or o.hi < 0, "division by an interval containing 0"
        return self * Iv(1 / o.hi, 1 / o.lo) if o.lo > 0 else self * Iv(1 / o.hi, 1 / o.lo)

    def has0(self):
        return self.lo <= 0 <= self.hi

    def sign(self):
        return 1 if self.lo > 0 else (-1 if self.hi < 0 else 0)

    def __repr__(self):
        return f"[{sci(self.lo)}, {sci(self.hi)}]"


def sci(x, digits=4):
    """x as d.ddde-k text, from the exact Fraction (truncated; display only)."""
    x = F(x)
    if x == 0:
        return "0"
    sg = "-" if x < 0 else ""
    x = abs(x)
    e = 0
    while x >= 10:
        x /= 10
        e += 1
    while x < 1:
        x *= 10
        e -= 1
    k = (x * 10 ** (digits - 1)).__floor__()
    t = str(k)
    return f"{sg}{t[0]}.{t[1:]}e{e}"


def box_table(pA, pb):
    s = len(pb)
    ent = entries(pA, pb)
    vals = [Iv(v - h, v + h) for _, v, h in ent]
    A = [[vals[i * s + j] for j in range(s)] for i in range(s)]
    b = vals[s * s:]
    return A, b


# ================================================================ rooted trees (own enumerator: level sequences)


def trees_upto(p):
    """[(label, order, gamma)] sorted by (order, label); label "t" or "[c1,...]" with children labels sorted."""
    cache = {}

    def build(n):
        if n in cache:
            return cache[n]
        cache[n] = _build(n)
        return cache[n]

    def _build(n):
        # all trees of n nodes as nested tuples of children (canonical: children sorted by label)
        if n == 1:
            return {"t": ()}
        out = {}
        for k in range(1, n):            # size of the first-removed subtree hanging from the root
            for lab_sub, sub in build(k).items():
                for lab_rest, rest in build(n - k).items():
                    kids = tuple(sorted(rest + (sub,), key=label))
                    out[label(kids)] = kids
        return out

    res = []
    for n in range(1, p + 1):
        for lab, t in build(n).items():
            res.append((lab, n, gamma(t)))
    return sorted(res, key=lambda r: (r[1], r[0]))


def label(t):
    return "t" if not t else "[" + ",".join(sorted(label(c) for c in t)) + "]"


def size(t):
    return 1 + sum(size(c) for c in t)


def gamma(t):
    g = size(t)
    for c in t:
        g *= gamma(c)
    return g


def parse(lab):
    if lab == "t":
        return ()
    inner, kids, depth, cur = lab[1:-1], [], 0, ""
    for ch in inner:
        if ch == "," and depth == 0:
            kids.append(parse(cur)); cur = ""; continue
        depth += ch == "["; depth -= ch == "]"; cur += ch
    kids.append(parse(cur))
    return tuple(kids)


def residuals(A, b, p, zero, one):
    """{label: sum_i b_i Phi_i(t) - 1/gamma(t)} for every tree up to order p; A full (implicit)."""
    s = len(b)
    memo = {}

    def phi(t):
        key = label(t)
        if key not in memo:
            v = [one] * s
            for c in t:
                w = phi(c)
                row = []
                for i in range(s):
                    acc = zero
                    for j in range(s):
                        acc = acc + A[i][j] * w[j]
                    row.append(acc)
                v = [v[i] * row[i] for i in range(s)]
            memo[key] = v
        return memo[key]

    out = {}
    for lab, n, g in trees_upto(p):
        w = phi(parse(lab))
        acc = zero - F(1, g)
        for i in range(s):
            acc = acc + b[i] * w[i]
        out[lab] = acc
    return out


# ================================================================ polynomials in z with coefficients in a ring


def padd(p, q, zero):
    n = max(len(p), len(q))
    return [(p[k] if k < len(p) else zero) + (q[k] if k < len(q) else zero) for k in range(n)]


def pmul(p, q, zero):
    r = [zero] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            r[i + j] = r[i + j] + x * y
    return r


def perm_sign(pi):
    s, seen = 1, set()
    for i in range(len(pi)):
        if i in seen:
            continue
        j, L = i, 0
        while j not in seen:
            seen.add(j); j = pi[j]; L += 1
        if L % 2 == 0:
            s = -s
    return s


def pdet(M, zero, one):
    """det of a matrix of polynomials (Leibniz; s <= 3 here)."""
    n = len(M)
    tot = [zero]
    for pi in permutations(range(n)):
        term = [one]
        for i in range(n):
            term = pmul(term, M[i][pi[i]], zero)
        if perm_sign(pi) < 0:
            term = [-x for x in term]
        tot = padd(tot, term, zero)
    return tot


def PQ(A, b, zero, one):
    """P = det(I - zA + z 1 b^T), Q = det(I - zA), coefficient lists low -> high (not trimmed)."""
    s = len(b)
    Qm = [[[one if i == j else zero, -A[i][j]] for j in range(s)] for i in range(s)]
    Pm = [[[one if i == j else zero, b[j] - A[i][j]] for j in range(s)] for i in range(s)]
    return pdet(Pm, zero, one), pdet(Qm, zero, one)


def E_of(P, Q, zero):
    """E(t) = |Q(iy)|^2 - |P(iy)|^2 as coefficients in t = y^2 (asserting the odd powers of y cancel)."""
    def sq(p):
        # p(iy) = re(y) + i im(y); |p|^2 = re^2 + im^2, coefficients in y
        n = len(p)
        re = [zero] * n
        im = [zero] * n
        for k, c in enumerate(p):
            u = [1, 0, -1, 0][k % 4], [0, 1, 0, -1][k % 4]
            re[k] = c * u[0] if u[0] else zero
            im[k] = c * u[1] if u[1] else zero
        return padd(pmul(re, re, zero), pmul(im, im, zero), zero)
    e = padd(sq(Q), [-x for x in sq(P)], zero)
    return [e[k] for k in range(0, len(e), 2)], [e[k] for k in range(1, len(e), 2)]


def routh_first_column(q):
    """First column of the Routh array of the polynomial with coefficients q (low -> high), degree = len(q) - 1."""
    c = list(reversed(q))
    r0, r1 = c[0::2], c[1::2]
    col = [r0[0]]
    rows = [r0, r1]
    while rows[-1]:
        col.append(rows[-1][0])
        a, bb = rows[-2], rows[-1]
        if (bb[0].sign() if hasattr(bb[0], "sign") else 0) == 0 and not isinstance(bb[0], Iv):
            break
        nxt = []
        for k in range(len(a) - 1):
            x = a[k + 1]
            y = bb[k + 1] if k + 1 < len(bb) else (bb[0] * 0)
            nxt.append((bb[0] * x - a[0] * y) / bb[0])
        rows.append(nxt)
    return col


# ================================================================ witness search (re-implementation of the rule)


def simplest(lo, hi, lo_in=True, hi_in=True):
    """Rational of smallest denominator (then smallest |numerator|) between lo and hi (ends included per flag)."""
    if hi < 0 or (hi == 0 and not hi_in):
        return -simplest(-hi, -lo, hi_in, lo_in)
    if lo < 0 or (lo == 0 and lo_in):
        return F(0)
    # now 0 <= lo, interval nonempty and positive side
    n = lo.__floor__()
    if lo == n and lo_in:
        return F(n)
    if F(n + 1) < hi or (F(n + 1) == hi and hi_in):
        return F(n + 1)
    # lo, hi in [n, n+1): reciprocal of the fractional parts
    if lo == n:
        y = 1 / (hi - n)
        k = y.__floor__()
        yy = F(k) if (k == y and hi_in) else F(k + 1)
        return n + 1 / yy
    return n + 1 / simplest(1 / (hi - n), 1 / (lo - n), hi_in, lo_in)


def candidates(lo, hi, written, k=3):
    key = lambda x: (x.denominator, abs(x.numerator), x)   # noqa: E731
    first = simplest(lo, hi)
    heap = [(key(first), first, lo, hi, True, True)]
    out = []
    while heap and len(out) < k:
        _, x, a, bnd, ai, bi = heapq.heappop(heap)
        out.append(x)
        for (u, v, ui, vi) in ((a, x, ai, False), (x, bnd, False, bi)):
            if u < v:
                y = simplest(u, v, ui, vi)
                heapq.heappush(heap, (key(y), y, u, v, ui, vi))
    if written not in out:
        out.append(written)
    return out


def rank_vectors(sizes):
    n = len(sizes)
    total = sum(x - 1 for x in sizes)

    def gen(i, t):
        if i == n:
            if t == 0:
                yield ()
            return
        rest_max = sum(x - 1 for x in sizes[i + 1:])
        for r in range(0, min(sizes[i] - 1, t) + 1):
            if t - r <= rest_max:
                for tail in gen(i + 1, t - r):
                    yield (r,) + tail

    for t in range(total + 1):
        yield from gen(0, t)


def witness_search(pA, pb, p, with_linf=False, cap=512):
    """Re-implementation: the first candidate point (in the rule's order) where every order condition up to p (and,
    if with_linf, det(A - 1 b^T) = 0) holds exactly. Returns (point or None, points tried, bound hit)."""
    s = len(pb)
    ent = entries(pA, pb)
    var = [(i, name, v, h) for i, (name, v, h) in enumerate(ent) if h]
    cands = [candidates(v - h, v + h, v) for _, _, v, h in var]
    base = [v for _, v, _ in ent]
    tried = 0
    for ranks in rank_vectors([len(c) for c in cands]):
        if tried >= cap:
            return None, tried, True
        tried += 1
        x = list(base)
        for (i, _, _, _), c, r in zip(var, cands, ranks):
            x[i] = c[r]
        A = [[x[i * s + j] for j in range(s)] for i in range(s)]
        b = x[s * s:]
        res = residuals(A, b, p, F(0), F(1))
        if any(v != 0 for v in res.values()):
            continue
        if with_linf:
            M = [[A[i][j] - b[j] for j in range(s)] for i in range(s)]
            if det_num(M) != 0:
                continue
        for i, _, v, h in var:                    # every witness value in its printed box (exact)
            assert v - h <= x[i] <= v + h
        return {name: str(x[i]) for i, name, _, _ in var}, tried, False
    return None, tried, False


def det_num(M):
    n = len(M)
    tot = 0
    for pi in permutations(range(n)):
        t = perm_sign(pi)
        for i in range(n):
            t = t * M[i][pi[i]]
        tot = tot + t
    return tot




# ================================================================ reports and checks


OUT = []
MISMATCH = []


def say(*a):
    OUT.append(" ".join(str(x) for x in a))


def check(row, key, got, want):
    """Compare a computed value with the value written in the entry (`want`, typed here from the entry's row).
    'CHECK <row> <key> := <value>' lines carry a value that also appears verbatim in that row of the entry
    (tests/test_ikraw_prereg.py reads them); 'CHECK <row> <key>: yes|no' lines are facts the oracle checks alone.
    A mismatch is printed and makes the run exit 1."""
    if want is True or want is False:
        ok = bool(got) == want
        line = f"  CHECK {row} {key}: " + ("yes" if got else "no") + ("" if ok else "   MISMATCH: the entry says "
                                                                         + ("yes" if want else "no"))
    else:
        got = str(got)
        ok = got == str(want)
        line = f"  CHECK {row} {key} := {got}"
        if not ok:
            line += f"   MISMATCH: the entry says {want}"
    say(line)
    if not ok:
        MISMATCH.append(f"{row} {key}: computed {got}, entry {want}")


def sg(iv):
    return "contains 0" if iv.has0() else ("> 0" if iv.lo > 0 else "< 0")


def trees_text(labels):
    return ", ".join(labels)


def wtext(w):
    return "{" + ", ".join(f"{k}: {v}" for k, v in w.items()) + "}"


def search_text(w, tried, hit):
    if w is not None:
        return f"witness after {tried} points"
    return f"no witness in {tried} points" + (" (bound reached)" if hit else " (all tried)")


def first_in_order(labels_excl, p):
    for lab, _, _ in trees_upto(p):
        if lab in labels_excl:
            return lab
    return None


def linf_row(A, b):
    """det(A - 1 b^T): 0 iff R(inf) = 0 when det A != 0 (det(A - 1 b^T) = det A (1 - b^T A^-1 1) = det A R(inf))."""
    s = len(b)
    return det_num([[A[i][j] - b[j] for j in range(s)] for i in range(s)])


def report_order(row, title, A, b, pA, pb, p, d, with_linf=False):
    zero, one = K(0, 0, d), K(1, 0, d)
    say(f"--- {row} {title}: order {p}" + (" with det(A - 1 b^T) = 0 in the system" if with_linf else ""))
    say("  printed A:", pA, " b:", pb)
    box_ok = box_contains(pA, pb, A, b)
    say("  box contains the exact table:", box_ok)
    ex = residuals(A, b, p, zero, one)
    fails = [lab for lab, v in ex.items() if not v.iszero()]
    say(f"  exact table: conditions up to order {p} failing: {fails if fails else 'none'}")
    for lab in fails[:6]:
        say(f"    {lab}: residual {ex[lab]} = {ex[lab].approx(12)}")
    Ab, bb = box_table(pA, pb)
    enc = residuals(Ab, bb, p, Iv(0), Iv(1))
    excl = [lab for lab, v in enc.items() if not v.has0()]
    say(f"  box enclosure (nested natural): conditions excluded over the box: {excl if excl else 'none'}")
    first = first_in_order(excl, p) if excl else None
    if first:
        say(f"    first in tree order: {first}; its enclosure {enc[first]}")
    n = sum(1 for _, _, h in entries(pA, pb) if h)
    m = sum(1 for lab in enc if enc[lab].lo != enc[lab].hi)
    if with_linf:
        dl = linf_row(Ab, bb)
        say(f"  det(A - 1 b^T) over the box: {dl} ({sg(dl)})")
        m += dl.lo != dl.hi
    say(f"  n (box entries) = {n}, m (conditions involving a box entry) = {m}: "
        + ("square subsystem exists (n >= m)" if n >= m else "NO square system (n < m): Krawczyk route closed"))
    return {"excl": excl, "first": first, "n": n, "m": m, "box_ok": box_ok, "exact": ex}


def report_witness(pA, pb, p, with_linf=False):
    w, tried, hit = witness_search(pA, pb, p, with_linf)
    tag = " (+ det(A - 1 b^T) = 0)" if with_linf else ""
    if w:
        say(f"  witness search{tag}: FOUND after {tried} point(s): {w}")
    else:
        say(f"  witness search{tag}: none in {tried} point(s)" + (" (bound 512 reached)" if hit else " (all tried)"))
    return w, tried, hit


def report_stability(A, b, pA, pb, p, d, label="the exact table"):
    """Exact values at (A, b) and enclosures over the WHOLE printed box. p None: no order claimed (nothing dropped)."""
    zero, one = K(0, 0, d), K(1, 0, d)
    s = len(b)
    P, Q = PQ(A, b, zero, one)
    Et, odd = E_of(P, Q, zero)
    assert all(x.iszero() for x in odd)
    out = {"P": P, "Q": Q, "E": Et}
    say(f"  {label}: P =", [x.approx(10) for x in P], " Q =", [x.approx(10) for x in Q])
    say("    E(t) coefficients t^0..:", [str(x) for x in Et])
    say("    E(t) approx:", [x.approx(12) for x in Et])
    if p is not None:
        keep = p // 2 + 1                     # y^j with j <= p dropped  <=>  t^i with 2i <= p dropped
        out["keep"] = keep
        out["dropped_zero"] = all(x.iszero() for x in Et[:keep])
        say(f"    dropped (y^j, j <= {p}; t^i, i < {keep}) all exactly 0 here: {out['dropped_zero']}")
        rest = Et[keep:]
        say(f"    kept E' coefficients (t^{keep}..): "
            + (str([x.approx(12) for x in rest]) if rest else
               f"NONE: k = {keep} > s = {s} (p >= 2s); at an order-p table E == 0 by the lemma"))
    Qm = [x if i % 2 == 0 else -x for i, x in enumerate(Q)]       # Q(-z)
    while len(Qm) > 1 and Qm[-1].iszero():
        Qm.pop()
    if Qm[-1].sign() < 0:
        Qm = [-x for x in Qm]
    col = routh_first_column(Qm)
    out["routh"] = col
    out["routh_pos"] = all(x.sign() > 0 for x in col)
    say("    Routh first column of Q(-z):", [x.approx(10) for x in col], " all > 0:", out["routh_pos"])
    Pt, Qt = list(P), list(Q)
    while len(Pt) > 1 and Pt[-1].iszero():
        Pt.pop()
    while len(Qt) > 1 and Qt[-1].iszero():
        Qt.pop()
    if len(Pt) < len(Qt):
        out["rinf"] = K(0, 0, d)
        say("    R(inf) = 0 (deg P < deg Q)")
    else:
        out["rinf"] = Pt[-1] / Qt[-1]
        say(f"    R(inf) = {out['rinf']} = {out['rinf'].approx(12)}")
    Ab, bb = box_table(pA, pb)
    Pi, Qi = PQ(Ab, bb, Iv(0), Iv(1))
    Ei, _ = E_of(Pi, Qi, Iv(0))
    out.update(Ei=Ei, Pi=Pi, Qi=Qi)
    say("  over the WHOLE printed box: E coefficient enclosures (t^0..):", [f"{sg(x)} {x}" for x in Ei])
    say(f"    lead coefficient of E (t^{s}) over the box: {sg(Ei[s])}")
    if p is not None:
        say("    kept E' coefficients over the box:", [sg(x) for x in Ei[out['keep']:]] or "none")
    say(f"    lead coefficient of Q (z^{s}) over the box: {Qi[s]} {sg(Qi[s])}")
    say(f"    lead coefficient of P (z^{s}) over the box: {Pi[s]} {sg(Pi[s])}")
    Qmi = [x if i % 2 == 0 else -x for i, x in enumerate(Qi)]
    if Qmi[-1].lo < 0:
        Qmi = [-x for x in Qmi]
    out["routh_box_pos"] = None
    if not Qmi[-1].has0():
        try:
            coli = routh_first_column(Qmi)
            out["routh_box_pos"] = all(x.lo > 0 for x in coli)
            say("    Routh first column of Q(-z) over the box:", [("> 0" if x.lo > 0 else "not > 0") for x in coli])
        except AssertionError:
            say("    Routh first column of Q(-z) over the box: a pivot enclosure contains 0 (not decided)")
    return out


def load_jac_check():
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("ikraw_jac_check", Path(__file__).with_name("jac_check.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ================================================================ the tables

d2 = 2
d3 = 3
R = lambda x: K(F(x), 0, 1)   # noqa: E731


def table_R2():
    A = [[R("5/12"), R("-1/12")], [R("3/4"), R("1/4")]]
    b = [R("3/4"), R("1/4")]
    return A, b, 1


def table_SD2():
    g = K(1, F(-1, 2), d2)          # 1 - sqrt2/2
    A = [[g, K(0, 0, d2)], [1 - g, g]]
    b = [1 - g, g]
    return A, b, d2


def table_G2():
    q = K(0, F(1, 6), d3)           # sqrt3/6
    A = [[K(F(1, 4), 0, d3), F(1, 4) - q], [F(1, 4) + q, K(F(1, 4), 0, d3)]]
    b = [K(F(1, 2), 0, d3), K(F(1, 2), 0, d3)]
    return A, b, d3


def crouzeix(sign):
    g = K(F(1, 2), F(sign, 6), d3)  # 1/2 +- sqrt3/6
    A = [[g, K(0, 0, d3)], [1 - 2 * g, g]]
    b = [K(F(1, 2), 0, d3), K(F(1, 2), 0, d3)]
    return A, b, d3


def table_CR3():
    return crouzeix(1)


def table_CRm():
    return crouzeix(-1)


def table_IM():
    return [[R("1/2")]], [R("1")], 1


def table_heun3():
    A = [[R(0), R(0), R(0)], [R("1/3"), R(0), R(0)], [R(0), R("2/3"), R(0)]]
    b = [R("1/4"), R(0), R("3/4")]
    return A, b, 1


def at_witness(w, pA, pb):
    """The rational table of a witness (box entries from w, the exact entries from the text)."""
    s = len(pb)
    x = [F(w.get(nm, str(v))) for nm, v, _ in entries(pA, pb)]
    return [[R(x[i * s + j]) for j in range(s)] for i in range(s)], [R(v) for v in x[s * s:]]


# ================================================================ the ladder, row by row (labels = the entry's row IDs)


def main():
    jc = load_jac_check()
    say("implicit-Krawczyk ladder: expected-value oracle (Fraction / Q(sqrt d) only; imports nothing from physverify)")
    say("tree counts up to order 1..5:", [sum(1 for _, n, _ in trees_upto(5) if n == k) for k in range(1, 6)],
        "(OEIS A000081: 1, 1, 2, 4, 9)")
    say("tree order used for 'first':", [lab for lab, _, _ in trees_upto(4)])
    R2A, R2b, _ = table_R2()
    pR2A, pR2b = printed(R2A, R2b, 16)

    say("")
    say("================ NEGATIVES")
    o = report_order("N1", "R2@16 claimed order 4", R2A, R2b, pR2A, pR2b, 4, 1)
    check("N1", "box contains R2", o["box_ok"], True)
    check("N1", "excluded over the box", trees_text(o["excl"]), "[[[t]]], [[t,t]], [[t],t], [t,t,t]")
    check("N1", "first excluded", o["first"], "[[[t]]]")
    check("N1", "residual of [[[t]]] at R2", o["exact"]["[[[t]]]"], "-1/72")

    A, b, d = table_SD2()
    pA, pb = printed(A, b, 16)
    o = report_order("N2", "SD2@16 claimed order 3", A, b, pA, pb, 3, d)
    check("N2", "box contains SD2", o["box_ok"], True)
    check("N2", "excluded over the box", trees_text(o["excl"]), "[[t]], [t,t]")
    check("N2", "first excluded", o["first"], "[[t]]")
    check("N2", "residual of [[t]] at SD2", o["exact"]["[[t]]"].approx(10), "0.0404401145")
    check("N2", "residual of [t,t] at SD2", o["exact"]["[t,t]"].approx(10), "0.0202200573")

    A, b, d = table_CR3()
    pCR3A, pCR3b = printed(A, b, 16)
    o = report_order("N3", "CR3@16 claimed order 4", A, b, pCR3A, pCR3b, 4, d)
    check("N3", "box contains CR3", o["box_ok"], True)
    check("N3", "excluded over the box", trees_text(o["excl"]), "[[[t]]], [[t],t]")
    check("N3", "first excluded", o["first"], "[[[t]]]")
    check("N3", "residual of [[[t]]] at CR3", o["exact"]["[[[t]]]"].approx(10), "-0.0897791891")

    o = report_order("N4", "CR3@16 claimed L-stable with order 3", A, b, pCR3A, pCR3b, 3, d, with_linf=True)
    st = report_stability(A, b, pCR3A, pCR3b, 3, d)
    Ab, bb = box_table(pCR3A, pCR3b)
    dl = linf_row(Ab, bb)
    check("N4", "det(A - 1 b^T) excludes 0 over the box (the L system has no root in the box)", not dl.has0(), True)
    check("N4", "z^2 coefficient of P over the box", sg(st["Pi"][2]), "< 0")
    check("N4", "z^2 coefficient of Q over the box", sg(st["Qi"][2]), "> 0")
    check("N4", "z^2 coefficient of P at CR3", st["P"][2].approx(10), "-0.4553418013")
    check("N4", "z^2 coefficient of Q at CR3", st["Q"][2].approx(10), "0.6220084679")
    check("N4", "R(inf) at CR3", st["rinf"].approx(10), "-0.7320508076")
    check("N4", "Routh column of Q(-z) > 0 over the box", st["routh_box_pos"], True)

    A, b, d = table_G2()
    pG2A, pG2b = printed(A, b, 16)
    say("--- N5 G2@16 claimed L-stable, no order given")
    say("  printed A:", pG2A, " b:", pG2b)
    st = report_stability(A, b, pG2A, pG2b, None, d)
    check("N5", "box contains G2", box_contains(pG2A, pG2b, A, b), True)
    check("N5", "z^2 coefficient of P over the box", sg(st["Pi"][2]), "> 0")
    check("N5", "z^2 coefficient of Q over the box", sg(st["Qi"][2]), "> 0")
    check("N5", "z^2 coefficients of P and Q at G2", f"{st['P'][2]} and {st['Q'][2]}", "1/12 and 1/12")
    check("N5", "R(inf) at G2", f"R(inf) = {st['rinf']}", "R(inf) = 1")
    check("N5", "E identically 0 at G2", all(x.iszero() for x in st["E"]), True)
    check("N5", "every E coefficient enclosure contains 0 over the box", all(x.has0() for x in st["Ei"]), True)
    check("N5", "Routh column of Q(-z) > 0 over the box", st["routh_box_pos"], True)

    A, b, d = table_CRm()
    pA, pb = printed(A, b, 16)
    o = report_order("N6", "CRm@16 claimed order 3 and A-stable with order 3", A, b, pA, pb, 3, d)
    w, tried, hit = report_witness(pA, pb, 3)
    st = report_stability(A, b, pA, pb, 3, d)
    check("N6", "box contains CRm", o["box_ok"], True)
    check("N6", "excluded over the box", trees_text(o["excl"]) or "none", "none")
    check("N6", "box entries and conditions", f"n = {o['n']}, m = {o['m']}", "n = 5, m = 4")
    check("N6", "witness search", search_text(w, tried, hit), "no witness in 512 points (bound reached)")
    check("N6", "t^2 (lead) coefficient of E at CRm", st["E"][2].approx(10), "-0.0128917115")
    check("N6", "lead coefficient of E over the box", sg(st["Ei"][2]), "< 0")
    check("N6", "Routh column of Q(-z) > 0 over the box", st["routh_box_pos"], True)
    check("N6", "R(inf) at CRm", st["rinf"].approx(10), "2.7320508076")

    say("--- N7 refusals (structure of the inputs only; the refusal itself is the checker's)")
    check("N7a", "A[1][1] given as a binary float", type(0.4166666666666667).__name__, "float")
    so = {"alpha": [["1", "0"]], "beta": [["0", "1"]]}
    check("N7b", "Shu-Osher row 1 lists a coefficient on its own stage (beta[1][1] != 0)",
          len(so["beta"][0]) == 2 and F(so["beta"][0][1]) != 0, True)
    n7c = [["1/2" if i == j else "0" for j in range(5)] for i in range(5)]
    check("N7c", "stages of the implicit table", f"s = {len(n7c)}", "s = 5")
    check("N7c", "a nonzero entry on or above the diagonal (implicit)",
          any(F(n7c[i][j]) != 0 for i in range(5) for j in range(i, 5)), True)
    say("  N7d R2@16 claimed A-stable with no order given: no box-wide refutation available")
    st = report_stability(R2A, R2b, pR2A, pR2b, None, 1)
    check("N7d", "Routh column of Q(-z) > 0 over the box (no pole refutation)", st["routh_box_pos"], True)
    check("N7d", "lead coefficient of E over the box (no axis refutation)", sg(st["Ei"][2]), "> 0")

    say("")
    say("================ MUTANTS")
    pM1 = [list(r) for r in pR2A]
    pM1[1][0] = "0.7500010000000000"
    AM1 = [[R("5/12"), R("-1/12")], [R("3/4") + F(1, 10 ** 6), R("1/4")]]
    o = report_order("M1", "R2@16 with A[2][1] = 0.7500010000000000, claimed order 3", AM1, R2b, pM1, pR2b, 3, 1)
    check("M1", "excluded over the box", trees_text(o["excl"]), "[t], [[t]], [t,t]")
    check("M1", "first excluded", o["first"], "[t]")
    check("M1", "residual of [t] at the mutant", o["exact"]["[t]"], "1/4000000")

    pM2 = [list(r) for r in pR2A]
    pM2[1][0] = "0.75000000000000000001"
    AM2 = [[R("5/12"), R("-1/12")], [R("3/4") + F(1, 10 ** 20), R("1/4")]]
    o = report_order("M2", "R2@16 with A[2][1] = 0.75000000000000000001, claimed order 3", AM2, R2b, pM2, pR2b, 3, 1)
    w, tried, hit = report_witness(pM2, pR2b, 3)
    check("M2", "excluded over the box", trees_text(o["excl"]) or "none", "none")
    check("M2", "exact R2 in the box", box_contains(pM2, pR2b, R2A, R2b), False)
    check("M2", "box entries and conditions", f"n = {o['n']}, m = {o['m']}", "n = 6, m = 4")
    check("M2", "witness search", search_text(w, tried, hit), "no witness in 512 points (bound reached)")
    J = jc.jac(jc.R2)
    say("  jac_check.py: Jacobian of the 4 order-3 conditions at R2, columns", jc.NAMES)
    for r in J:
        say("   ", [str(v) for v in r])
    check("M2", "Jacobian rank at R2", f"rank {jc.rank(J)}", "rank 4")
    check("M2", "Jacobian rank at R2 without the A[2][1] column", f"rank {jc.rank(jc.without(J, 'A[2][1]'))}",
          "rank 4")

    k = fmt(rnd(R("3/4") + F(1, 10 ** 20), 16), 16)
    say(f"--- M2b: A[2][1] = 3/4 + 1e-20 rounded to 16 places prints as {k!r}")
    check("M2b", "printed text identical to R2@16", k == pR2A[1][0], True)

    say("")
    say("================ CONTROLS")
    A, b, d = table_SD2()
    pA, pb = printed(A, b, 2)
    o = report_order("C1", "SD2@2 claimed order 2 (and A-, L-stable with order 2)", A, b, pA, pb, 2, d)
    w, tried, _ = report_witness(pA, pb, 2)
    wl, triedl, _ = report_witness(pA, pb, 2, with_linf=True)
    check("C1", "box contains SD2", o["box_ok"], True)
    check("C1", "order-2 witness", wtext(w), "{A[1][1]: 7/24, A[2][1]: 5/7, A[2][2]: 2/7, b[1]: 12/17, b[2]: 5/17}")
    check("C1", "order-2 witness points", f"points_tried {tried}", "points_tried 109")
    check("C1", "order-2 + R(inf) = 0 witness", wtext(wl),
          "{A[1][1]: 7/24, A[2][1]: 12/17, A[2][2]: 5/17, b[1]: 12/17, b[2]: 5/17}")
    check("C1", "order-2 + R(inf) = 0 witness points", f"points_tried {triedl}", "points_tried 324")
    Aw, bw = at_witness(w, pA, pb)
    st = report_stability(Aw, bw, pA, pb, 2, 1, label="at the order-2 witness")
    check("C1", "R(inf) at the order-2 witness", f"R(inf) = {st['rinf']}", "R(inf) = 1/14")
    check("C1", "E at the order-2 witness", f"E = {st['E'][2]} t^2", "E = 65/9408 t^2")
    check("C1", "Routh column at the order-2 witness", ", ".join(str(x) for x in st["routh"]), "1/12, 97/168, 1")
    check("C1", "dropped E coefficients 0 at the order-2 witness", st["dropped_zero"], True)
    check("C1", "z^2 coefficient of P over the box (no box-wide L refutation)", sg(st["Pi"][2]), "contains 0")
    Aw, bw = at_witness(wl, pA, pb)
    st = report_stability(Aw, bw, pA, pb, 2, 1, label="at the order-2 + R(inf) = 0 witness")
    check("C1", "E at the L witness", f"E = {st['E'][2]} t^2", "E = 1225/166464 t^2")
    check("C1", "R(inf) at the L witness is 0", st["rinf"].iszero(), True)
    check("C1", "Routh column > 0 at the L witness", st["routh_pos"], True)

    A, b, d = table_SD2()
    pA, pb = printed(A, b, 16)
    o = report_order("C2", "SD2@16, witness search off, claimed order 2", A, b, pA, pb, 2, d)
    check("C2", "box entries and conditions", f"n = {o['n']}, m = {o['m']}", "n = 5, m = 2")
    o = report_order("C2", "SD2@16, witness search off, L-stable with order 2", A, b, pA, pb, 2, d, with_linf=True)
    check("C2", "box entries and conditions with the R(inf) row", f"n = {o['n']}, m = {o['m']}", "n = 5, m = 3")
    st = report_stability(A, b, pA, pb, 2, d)
    check("C2", "kept E' coefficient (t^2) at SD2", st["E"][2].approx(10), "0.0073593129")
    check("C2", "kept E' coefficient over the box", sg(st["Ei"][2]), "> 0")
    check("C2", "z^2 coefficient of Q at SD2", st["Q"][2].approx(10), "0.0857864376")
    check("C2", "z^2 coefficient of Q over the box", sg(st["Qi"][2]), "> 0")
    check("C2", "Routh column of Q(-z) > 0 over the box", st["routh_box_pos"], True)
    check("C2", "det(A - 1 b^T) at SD2 is 0", linf_row(A, b).iszero(), True)

    say("--- C3 explicit regression: RK4, A exact, b printed to 15 places (tests/test_rk_box.py RK4_B15)")
    pA5 = [["0", "0", "0", "0"], ["1/2", "0", "0", "0"], ["0", "1/2", "0", "0"], ["0", "0", "1", "0"]]
    pb5 = [fmt(rnd(R(x), 15), 15) for x in ("1/6", "1/3", "1/3", "1/6")]
    A5 = [[R(x) for x in r] for r in pA5]
    b5 = [R(x) for x in ("1/6", "1/3", "1/3", "1/6")]
    report_order("C3", "RK4_B15 order 4", A5, b5, pA5, pb5, 4, 1)
    w, tried, _ = report_witness(pA5, pb5, 4)
    check("C3", "order-4 witness", wtext(w), "{b[1]: 1/6, b[2]: 1/3, b[3]: 1/3, b[4]: 1/6}")
    check("C3", "order-4 witness points", f"points_tried {tried}", "points_tried 1")
    o = report_order("C3", "RK4_B15 order 5", A5, b5, pA5, pb5, 5, 1)
    check("C3", "order 5 first excluded", o["first"], "[[[[t]]]]")
    check("C3", "residual of [[[[t]]]] at RK4", o["exact"]["[[[[t]]]]"], "-1/120")

    A, b, d = table_heun3()
    pA = [["0", "0", "0"], ["0.333", "0", "0"], ["0.000", "0.667", "0"]]
    pb = ["0.250", "0.000", "0.750"]
    o = report_order("C4", "Heun3@3 (lower-triangle and b zeros printed 0.000) claimed order 3", A, b, pA, pb, 3, d)
    half = {nm: h for nm, _, h in entries(pA, pb)}
    check("C4", "half-widths of A[3][1] and b[2] (box entries, not exact)", f"{half['A[3][1]']} and {half['b[2]']}",
          "1/2000 and 1/2000")
    check("C4", "box entries", f"n = {o['n']}", "n = 6")
    w, tried, _ = report_witness(pA, pb, 3)
    check("C4", "order-3 witness", wtext(w),
          "{A[2][1]: 1/3, A[3][1]: 0, A[3][2]: 2/3, b[1]: 1/4, b[2]: 0, b[3]: 3/4}")
    check("C4", "order-3 witness points", f"points_tried {tried}", "points_tried 1")
    o = report_order("C4", "Heun3@3 claimed order 4", A, b, pA, pb, 4, d)
    check("C4", "order 4 first excluded", o["first"], "[[[t]]]")

    A, b, d = table_IM()
    pA, pb = [["0.5000000000000000"]], ["1.0000000000000000"]
    o = report_order("C5", "IM@16, witness search off, claimed order 2 and A-stable with order 2", A, b, pA, pb, 2, d)
    check("C5", "box contains IM", o["box_ok"], True)
    check("C5", "box entries and conditions", f"n = {o['n']}, m = {o['m']}", "n = 2, m = 2")
    st = report_stability(A, b, pA, pb, 2, d)
    check("C5", "E identically 0 at IM", all(x.iszero() for x in st["E"]), True)
    check("C5", "nothing of E kept", f"k = {st['keep']} > s = 1", "k = 2 > s = 1")
    check("C5", "Routh column of Q(-z) > 0 over the box", st["routh_box_pos"], True)

    say("")
    say("================ POSITIVES")
    for row, places in (("P1", 10), ("P2", 16)):
        pA, pb = printed(R2A, R2b, places)
        o = report_order(row, f"R2@{places} claimed order 3, A-stable and L-stable with order 3", R2A, R2b, pA, pb, 3,
                         1)
        w, tried, _ = report_witness(pA, pb, 3)
        wl, triedl, _ = report_witness(pA, pb, 3, with_linf=True)
        st = report_stability(R2A, R2b, pA, pb, 3, 1)
        check(row, "box contains R2", o["box_ok"], True)
        check(row, "order-3 witness", wtext(w),
              "{A[1][1]: 5/12, A[1][2]: -1/12, A[2][1]: 3/4, A[2][2]: 1/4, b[1]: 3/4, b[2]: 1/4}")
        check(row, "order-3 witness points", f"points_tried {tried}", "points_tried 1")
        check(row, "order-3 + R(inf) = 0 witness is the same", wl == w, True)
        check(row, "order-3 + R(inf) = 0 witness points", f"points_tried {triedl}", "points_tried 1")
        check(row, "Routh column at R2", ", ".join(str(x) for x in st["routh"]), "1/6, 2/3, 1")
        check(row, "E at R2", f"E = {st['E'][2]} t^2", "E = 1/36 t^2")
        check(row, "R(inf) at R2 is 0", st["rinf"].iszero(), True)

    A, b, d = table_SD2()
    pA, pb = printed(A, b, 16)
    o = report_order("P3", "SD2@16 claimed order 2, A-stable and L-stable with order 2", A, b, pA, pb, 2, d)
    w, tried, _ = report_witness(pA, pb, 2)
    wl, triedl, _ = report_witness(pA, pb, 2, with_linf=True)
    check("P3", "order-2 witness", wtext(w),
          "{A[1][1]: 54608393/186444716, A[2][1]: 93222358/131836323, A[2][2]: 38613965/131836323, "
          "b[1]: 93222358/131836323, b[2]: 38613965/131836323}")
    check("P3", "order-2 witness points", f"points_tried {tried}", "points_tried 6")
    check("P3", "order-2 + R(inf) = 0 witness is the same", wl == w, True)
    check("P3", "order-2 + R(inf) = 0 witness points", f"points_tried {triedl}", "points_tried 6")
    Aw, bw = at_witness(w, pA, pb)
    st = report_stability(Aw, bw, pA, pb, 2, 1, label="at the witness")
    check("P3", "E at the witness", f"E = {st['E'][2]} t^2",
          "E = 4446390382511295358038307980025/604185533973300936360036878455824 t^2")
    check("P3", "Routh column > 0 at the witness", st["routh_pos"], True)
    check("P3", "R(inf) at the witness is 0", st["rinf"].iszero(), True)
    check("P3", "det A != 0 at the witness", det_num([[x.a for x in r] for r in Aw]) != 0, True)

    A, b, d = table_G2()
    o = report_order("P4", "G2@16 claimed order 4", A, b, pG2A, pG2b, 4, d)
    w, tried, hit = report_witness(pG2A, pG2b, 4)
    check("P4", "order 4: box entries and conditions", f"n = {o['n']}, m = {o['m']}", "n = 6, m = 8")
    check("P4", "order 4: witness search", search_text(w, tried, hit), "no witness in 512 points (bound reached)")
    o = report_order("P4", "G2@16 claimed order 3", A, b, pG2A, pG2b, 3, d)
    w, tried, hit = report_witness(pG2A, pG2b, 3)
    check("P4", "order 3: box entries and conditions", f"n = {o['n']}, m = {o['m']}", "n = 6, m = 4")
    check("P4", "order 3: witness search", search_text(w, tried, hit), "no witness in 512 points (bound reached)")
    st = report_stability(A, b, pG2A, pG2b, 4, d)
    check("P4", "A-stable with order 4: lead coefficient of E over the box (no axis refutation)", sg(st["Ei"][2]),
          "contains 0")
    check("P4", "A-stable with order 4: Routh column > 0 over the box (no pole refutation)", st["routh_box_pos"],
          True)

    A, b, d = table_CR3()
    o = report_order("P5", "CR3@16 claimed order 3 and A-stable with order 3", A, b, pCR3A, pCR3b, 3, d)
    w, tried, hit = report_witness(pCR3A, pCR3b, 3)
    st = report_stability(A, b, pCR3A, pCR3b, 3, d)
    check("P5", "box entries and conditions", f"n = {o['n']}, m = {o['m']}", "n = 5, m = 4")
    check("P5", "witness search", search_text(w, tried, hit), "no witness in 512 points (bound reached)")
    check("P5", "kept E' coefficient (t^2) at CR3", st["E"][2].approx(10), "0.1795583782")
    check("P5", "kept E' coefficient over the box", sg(st["Ei"][2]), "> 0")
    check("P5", "dropped E coefficients 0 at CR3", st["dropped_zero"], True)
    check("P5", "Routh column of Q(-z) > 0 over the box", st["routh_box_pos"], True)

    say("")
    say(f"checks: {sum(1 for x in OUT if x.startswith('  CHECK '))}, mismatches: {len(MISMATCH)}")
    print("\n".join(OUT))
    if MISMATCH:
        print("\n".join(["", "MISMATCH between the oracle and the entry:"] + MISMATCH))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
