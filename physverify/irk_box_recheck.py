"""Re-check of physverify/irk_box.py verdicts from the verdict dict alone. Shares no code with irk_box.py.

Own routes: interval arithmetic written here; P and Q by interval evaluation of det(I - zA + z 1 b^T) and
det(I - zA) at the s + 1 rational points z = 0..s (Laplace expansion along the first row) and exact Lagrange
interpolation (the basis coefficients are exact rationals; irk_box expands over permutations); the pole condition by
the Hurwitz minors of Q(-z) (Laplace expansion), not the Routh array (whose rows in the certificate are also
recomputed from its first two rows); E as Q(z)Q(-z) - P(z)P(-z) at z = iy; the tail bound recomputed from our own
G; every Bernstein piece by Taylor shift to its left end and the power-to-Bernstein formula, not de Casteljau.
Trees for the precondition come from rk_box_recheck's grafting generator; an "exact" route's order is re-derived
here by recursive evaluation of every tree condition over Q.

Our enclosures and the certificate's are both enclosures of the same values, by different routes, so they need not
be equal: every listed enclosure (P, Q, E, Routh rows 0 and 1) must intersect ours (a forged number far from the
truth fails), and every DECISION (a sign, the tail, a piece's positivity) is re-made on OUR enclosures. A legitimate
certificate can fail here when our enclosures are wider; that gives UNKNOWN, never a wrong pass.
"""

from __future__ import annotations

from fractions import Fraction

from .rk_box_recheck import _all_trees, _gamma
from .schemes.checks import REFUTED, UNKNOWN, VERIFIED

PASS, FAIL = "PASS", "FAIL"
_STAGES = 4
_PIECES = 256
_ROW_L = "R(inf) = 0"
_Z = (Fraction(0), Fraction(0))
_O = (Fraction(1), Fraction(1))


class _Bad(Exception):
    pass


def _need(cond, why):
    if not cond:
        raise _Bad(why)


def recheck(verdict: dict) -> tuple[bool, str]:
    try:
        _recheck(verdict)
        return True, "ok"
    except _Bad as e:
        return False, str(e)
    except (KeyError, TypeError, ValueError, IndexError, ZeroDivisionError, AttributeError) as e:
        return False, f"{type(e).__name__}: {e}"


# ---------------------------------------------------------------- our interval arithmetic

def _plus(x, y):
    return (x[0] + y[0], x[1] + y[1])


def _minus(x, y):
    return (x[0] - y[1], x[1] - y[0])


def _neg(x):
    return (-x[1], -x[0])


def _times(x, y):
    c = [x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1]]
    return (min(c), max(c))


def _k(c, x):
    c = Fraction(c)
    lo, hi = c * x[0], c * x[1]
    return (min(lo, hi), max(lo, hi))


def _over(x, y):
    _need(y[0] > 0, "division by an enclosure with lower bound <= 0")
    return _times(x, (1 / y[1], 1 / y[0]))


def _meets(x, y) -> bool:
    return x[0] <= y[1] and y[0] <= x[1]


def _nonzero(x) -> bool:
    return x[0] > 0 or x[1] < 0


def _zero(x) -> bool:
    return x[0] == 0 == x[1]


def _iv(pair):
    lo, hi = Fraction(pair[0]), Fraction(pair[1])
    _need(lo <= hi, "an enclosure with lo > hi")
    return (lo, hi)


def _ivs(xs):
    return [_iv(x) for x in xs]


def _top(p):
    p = list(p)
    while p and _zero(p[-1]):
        p.pop()
    return p


# ---------------------------------------------------------------- P, Q by evaluation and interpolation

def _laplace(M):
    n = len(M)
    if n == 1:
        return M[0][0]
    acc = _Z
    for j in range(n):
        if _zero(M[0][j]):
            continue
        minor = [r[:j] + r[j + 1:] for r in M[1:]]
        term = _times(M[0][j], _laplace(minor))
        acc = _plus(acc, term) if j % 2 == 0 else _minus(acc, term)
    return acc


def _lagrange(xs):
    """L[j][k]: the coefficient of z^k in the j-th Lagrange basis polynomial (exact)."""
    out = []
    for j, xj in enumerate(xs):
        poly, den = [Fraction(1)], Fraction(1)
        for m, xm in enumerate(xs):
            if m != j:
                poly = [(poly[k - 1] if k >= 1 else 0) - xm * (poly[k] if k < len(poly) else 0)
                        for k in range(len(poly) + 1)]
                den *= xj - xm
        out.append([c / den for c in poly])
    return out


def _pq(A, b):
    s = len(b)
    xs = [Fraction(z) for z in range(s + 1)]
    L = _lagrange(xs)

    def value(z, with_b):
        rows = []
        for i in range(s):
            row = []
            for j in range(s):
                x = _minus(_O if i == j else _Z, _k(z, A[i][j]))
                row.append(_plus(x, _k(z, b[j])) if with_b else x)
            rows.append(row)
        return _laplace(rows)

    out = []
    for with_b in (True, False):
        ys = [value(z, with_b) for z in xs]
        coeffs = []
        for k in range(s + 1):
            acc = _Z
            for j in range(s + 1):
                acc = _plus(acc, _k(L[j][k], ys[j]))
            coeffs.append(acc)
        out.append(coeffs)
    return out[0], out[1]


def _e(P, Q):
    """f_m = (-1)^m w_2m, w = Q(z)Q(-z) - P(z)P(-z), m = 0..s."""
    def refl(p):
        return [c if k % 2 == 0 else _neg(c) for k, c in enumerate(p)]

    def prod(p, q):
        out = [_Z] * (len(p) + len(q) - 1)
        for i, x in enumerate(p):
            for j, y in enumerate(q):
                out[i + j] = _plus(out[i + j], _times(x, y))
        return out

    W = [_minus(x, y) for x, y in zip(prod(Q, refl(Q)), prod(P, refl(P)))]
    return [W[2 * m] if m % 2 == 0 else _neg(W[2 * m]) for m in range(len(Q))]


# ---------------------------------------------------------------- pole: Hurwitz minors

def _hurwitz(Q):
    """PASS iff the top nonzero coefficient excludes 0 and every Hurwitz minor of Q(-z) (lead made positive) has
    lower bound > 0; else UNKNOWN."""
    Qt = _top(Q)
    n = len(Qt) - 1
    if not Qt or not _nonzero(Qt[-1]):
        return UNKNOWN, []
    a = [Qt[k] if k % 2 == 0 else _neg(Qt[k]) for k in range(n + 1)][::-1]
    if a[0][1] < 0:
        a = [_neg(x) for x in a]
    if not a[0][0] > 0:
        return UNKNOWN, a

    def coef(k):
        return a[k] if 0 <= k <= n else _Z

    H = [[coef(2 * (j + 1) - (i + 1)) for j in range(n)] for i in range(n)]
    ok = all(_laplace([r[:m] for r in H[:m]])[0] > 0 for m in range(1, n + 1))
    return (PASS if ok else UNKNOWN), a


def _pole(c, Q):
    st, a = _hurwitz(Q)
    if "routh" in c:
        rows = [_ivs(r) for r in c["routh"]]
        if a and len(rows) >= 1:
            _need(all(_meets(x, y) for x, y in zip(rows[0], a[0::2])), "Routh row 0 does not meet Q(-z)")
        if a and len(rows) >= 2:
            _need(all(_meets(x, y) for x, y in zip(rows[1], a[1::2])), "Routh row 1 does not meet Q(-z)")
        for k in range(2, len(rows)):
            r0, r1, r2 = rows[k - 2], rows[k - 1], rows[k]
            for j in range(len(r2) - 1):
                want = _over(_minus(_times(r1[0], r0[j + 1]), _times(r0[0], r1[j + 1])), r1[0])
                _need(want == r2[j], f"Routh row {k} is not the recurrence of the rows above")
        _need(c["first_column"] == [r[0] for r in c["routh"]], "Routh first column")
    return st


# ---------------------------------------------------------------- axis

def _cauchy(g):
    return 1 + max(max(abs(x[0]), abs(x[1])) for x in g[:-1]) / g[-1][0]


def _binom(n, k):
    out = Fraction(1)
    for i in range(k):
        out = out * (n - i) / (i + 1)
    return out


def _piece(g, a, c):
    """Bernstein coefficients of G on [a, c]: Taylor shift to a, scale by c - a, power-to-Bernstein formula."""
    d, h = len(g) - 1, c - a
    shifted = []
    for j in range(d + 1):
        acc = _Z
        for i in range(j, d + 1):
            acc = _plus(acc, _k(_binom(i, j) * a ** (i - j), g[i]))
        shifted.append(_k(h ** j, acc))
    out = []
    for j in range(d + 1):
        acc = _Z
        for i in range(j + 1):
            acc = _plus(acc, _k(_binom(j, i) / _binom(d, i), shifted[i]))
        out.append(acc)
    return out


def _dyadic(x: Fraction) -> bool:
    d = x.denominator
    return d & (d - 1) == 0


def _axis_root(c, E, p, s):
    k = p // 2 + 1
    _need(c["k"] == k, f"k = {c['k']}, want floor(p/2) + 1 = {k}")
    _need(c["dropped"] == [i for i in range(s + 1) if 2 * i <= p], "dropped coefficients")
    method = c.get("method")
    if k > s:
        _need(method == "nothing_kept", "nothing is kept (k > s) but the method is not nothing_kept")
        return PASS
    _need(method != "nothing_kept", "nothing_kept with k <= s")
    g = _top(E[k:])
    if method == "kept_exact_zero":
        _need(not g, "kept coefficients not exactly 0 in our enclosures")
        return PASS
    _need(g, "every kept coefficient is exactly 0 in our enclosures but the method says otherwise")
    listed = _ivs(c["g"])
    _need(len(listed) == len(g) and all(_meets(x, y) for x, y in zip(listed, g)), "G coefficients do not meet ours")
    lows = [x[0] for x in g]
    if method == "coefficient_signs":
        _need(all(x >= 0 for x in lows) and any(x > 0 for x in lows), "coefficient signs fail on our G")
        return PASS
    _need(method == "bernstein", f"unknown axis method {method!r}")
    _need(len(g) >= 2 and g[-1][0] > 0 and g[0][0] > 0, "Bernstein route needs lead and g_0 lower bounds > 0")
    T = Fraction(c["T"])
    _need(_dyadic(T), f"T = {T} is not a dyadic")
    _need(T >= _cauchy(g), f"T = {T} is below our Cauchy bound {_cauchy(g)}")
    pieces = [(Fraction(a), Fraction(b), Fraction(m)) for a, b, m in c["pieces"]]
    _need(1 <= len(pieces) <= _PIECES, f"{len(pieces)} pieces (1..{_PIECES})")
    _need(pieces[0][0] == 0 and pieces[-1][1] == T, "pieces do not start at 0 and end at T")
    _need(all(pieces[i][1] == pieces[i + 1][0] for i in range(len(pieces) - 1)), "pieces are not contiguous")
    for a, b, m in pieces:
        _need(a < b and _dyadic(a) and _dyadic(b), f"piece [{a}, {b}]: empty or not dyadic")
        _need(m > 0, f"piece [{a}, {b}]: listed minimum {m} not > 0")
        _need(all(x[0] > 0 for x in _piece(g, a, b)), f"piece [{a}, {b}]: a Bernstein coefficient of our G has "
                                                       "lower bound <= 0")
    return PASS


# ---------------------------------------------------------------- precondition (order of x*)

def _phi(A, t, memo):
    if t not in memo:
        s = len(A)
        vec = [Fraction(1)] * s
        for ch in t:
            w = _phi(A, ch, memo)
            vec = [vec[i] * sum(A[i][j] * w[j] for j in range(s)) for i in range(s)]
        memo[t] = vec
    return memo[t]


def _pre(cert, A, b):
    pre, p = cert["precondition"], cert["p"]
    _need(isinstance(p, int) and not isinstance(p, bool) and 1 <= p <= 5, f"order {p!r}")
    _need(pre["p"] == p, "precondition order differs")
    trees = _all_trees(p)
    _need(set(trees) <= set(pre["conditions"]), "the certified system lacks a tree of order <= p")
    route = pre["route"]
    if route == "exact":
        _need(all(x[0] == x[1] for x in [y for r in A for y in r] + b), "route exact with a non-degenerate entry")
        A0, b0, memo = [[x[0] for x in r] for r in A], [x[0] for x in b], {}
        for lab, t in trees.items():
            _need(sum(bi * f for bi, f in zip(b0, _phi(A0, t, memo))) == Fraction(1, _gamma(t)),
                  f"route exact: the table fails the condition of {lab}")
    else:
        _need(route == "krawczyk", f"route {route!r}")
    return pre


def _r_inf_root(c, P, Q, s, pre):
    if pre["route"] == "exact":
        ok = _zero(P[s])
    else:
        ok = _ROW_L in pre["conditions"]
    return PASS if ok and _nonzero(Q[s]) else UNKNOWN


# ---------------------------------------------------------------- the two certificate kinds

def _graded(kind):
    _need(kind in ("A", "L"), f"claim kind {kind!r}")
    return ["pole", "axis", "r_inf"] if kind == "L" else ["pole", "axis"]


def _recheck(v):
    cert, verd = v.get("certificate"), v.get("verdict")
    _need(verd in (VERIFIED, REFUTED), f"verdict {verd!r} carries no certificate to check")
    _need(isinstance(cert, dict), "no certificate")
    kind = cert["claim_kind"]
    _need(v.get("claim") == {"A": "a_stable", "L": "l_stable"}.get(kind), "claim and claim kind differ")
    graded = _graded(kind)
    _need(cert["graded"] == graded, "graded conditions")
    A, b = [_ivs(r) for r in cert["A"]], _ivs(cert["b"])
    s = len(b)
    _need(1 <= s <= _STAGES and cert["s"] == s and len(A) == s and all(len(r) == s for r in A), "shape")
    P, Q = _pq(A, b)
    E = _e(P, Q)
    for name, mine in (("P", P), ("Q", Q), ("E", E)):
        listed = _ivs(cert[name])
        _need(len(listed) == len(mine) and all(_meets(x, y) for x, y in zip(listed, mine)),
              f"{name} enclosures do not meet ours")
    conds = cert["conditions"]
    _need(set(conds) == {"pole", "axis", "r_inf"}, "conditions block is not pole, axis, r_inf")
    if cert["kind"] == "at_order_root":
        _need(verd == VERIFIED, "an at-root certificate is never REFUTED (Q3)")
        pre = _pre(cert, A, b)
        own = {"pole": _pole(conds["pole"], Q), "axis": _axis_root(conds["axis"], E, cert["p"], s),
               "r_inf": _r_inf_root(conds["r_inf"], P, Q, s, pre)}
        for c in graded:
            _need(conds[c]["status"] == PASS and own[c] == PASS, f"condition {c}: certificate "
                                                                 f"{conds[c]['status']}, re-check {own[c]}")
        if "r_inf" not in graded and conds["r_inf"]["status"] == PASS:
            _need(own["r_inf"] == PASS, "ungraded r_inf PASS not reproduced")
        _need(cert["failed_first"] is None and cert["undecided_before"] == [] and v.get("code") is None,
              "a VERIFIED names no condition")
        return
    _need(cert["kind"] == "box_wide", f"certificate kind {cert['kind']!r}")
    Et = _top(E)
    own = {"pole": _pole(conds["pole"], Q),
           "axis": FAIL if Et and Et[-1][1] < 0 else UNKNOWN,
           "r_inf": FAIL if _nonzero(P[s]) and _nonzero(Q[s]) else UNKNOWN}
    for c in graded:
        _need(conds[c]["status"] == own[c], f"condition {c}: certificate {conds[c]['status']}, re-check {own[c]}")
    first = next((c for c in graded if own[c] == FAIL), None)
    _need(first is not None and verd == REFUTED, "a box-wide certificate is a REFUTED with a failing condition")
    _need(cert["failed_first"] == first, f"named condition {cert['failed_first']!r}, the rule gives {first!r}")
    before = [c for c in graded[:graded.index(first)] if own[c] == UNKNOWN]
    _need(cert["undecided_before"] == before, "undecided_before")
    _need(v.get("code") == {"pole": "POLE", "axis": "AXIS", "r_inf": "R_INF"}[first], "verdict code")
