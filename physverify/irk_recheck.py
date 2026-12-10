"""Re-check of physverify/irk.py verdicts from the verdict dict alone.

What is recomputed on a different path from irk.py: the trees (rk_box_recheck's grafting generator, nested
tuples), the coloured trees (grafting E and I leaves, canonical labels), every residual (recursive evaluation on
the parsed tree), the count of coloured trees (the Euler-transform recurrence of OEIS A038055, not a table),
P and Q (values of the determinants at z = 0..s by Gaussian elimination over K, then Newton interpolation; irk.py
uses Bareiss over K[z]), condition (1) of A-stability (the Hurwitz determinants of Q(-z), not the Routh array; the
certificate's Routh rows are also recomputed from its first two rows), E (as Q(z)Q(-z) - P(z)P(-z) at z = iy).
For a_stable / l_stable each of the three conditions (pole, axis, r_inf) is re-derived and must match its status in
the certificate (UNKNOWN only if the re-check cannot decide it either), the axis witness must have F(t) < 0, the
cancelled-factor entry must match gcd(P, Q), and the named condition, verdict and code are re-derived from the rule
(the first failing graded condition in the order pole > axis > r_inf), not read from the certificate.
The axis condition is decided twice here, both without a Sturm sequence: the certificate's square-free part, root
count and gap samples are checked with Descartes root counts, and our own test (Yun's odd part has no root in
(0, inf) and F's leading coefficient is positive) must agree; with the certificate's axis UNKNOWN, our own test is
the status.
Nothing is imported from irk.py (tests/test_irk_recheck_independent.py checks it in a fresh interpreter): the
number field (built again from the certificate's m and interval: irreducibility, the isolating interval, products,
inverses and signs), polynomial arithmetic, gcd, root counts and nonnegativity are physverify/recheck_algebra.py,
standard library only, by other algorithms than irk.py's (listed in its docstring). Shared with rk_box_recheck.py:
the rooted trees; the verdict strings come from physverify/verdicts.py, not schemes/checks.py, so the whole import
closure (rk_box_recheck, recheck_algebra, verdicts; tests/test_recheck_imports.py walks it) reaches none of irk.py,
irk_imex.py, irk_box.py, rk_box.py, imex_box.py or schemes/univariate.py. Its exact verdicts are those of irk.py
(a_stable, l_stable, order) and, through rk_box_recheck.recheck_stable and imex_box_recheck, of rk_box.stable's exact
routes and imex_box's all-exact pairs: there it is the same check irk.py already ran inside _verdict, repeated on the
same dict (one independent check, not two). A wrong pass here gives a wrong verdict.
"""

from __future__ import annotations

from fractions import Fraction

from . import recheck_algebra as ra
from .rk_box_recheck import _all_trees, _gamma, _parse_tree, _size
from .verdicts import REFUTED, UNKNOWN, VERIFIED

PASS, FAIL = "PASS", "FAIL"

# Stage-1 IMEX scope (benchmark/DESIGN_IMEX.md, claim kind 4; erratum entry
# benchmark/prereg/20261209T102918Z-erratum-imex-s1-ladder.md): imex_order and imex_collapse certificates are
# accepted for p <= 3 only. Our own copy, not imported from irk_imex (this re-check imports neither irk nor irk_imex);
# tests/test_irk.py checks it equals irk_imex.IMEX_MAX_ORDER.
IMEX_MAX_ORDER = 3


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
    except (ra.Undecided, KeyError, TypeError, ValueError, IndexError, ArithmeticError) as e:
        return False, f"{type(e).__name__}: {e}"


def _recheck(v):
    cert, kind, verd = v.get("certificate"), v.get("claim"), v.get("verdict")
    _need(verd in (VERIFIED, REFUTED), f"verdict {verd!r} carries no certificate to check")
    _need(isinstance(cert, dict), "no certificate")
    F = ra.field(cert["field"]["m"], cert["field"]["interval"])
    def stab(F, c, vd, k):
        return _astable(F, c, vd, k, v.get("code"))

    {"field": _field, "order": _order, "stability_function": _stab_fn, "a_stable": stab,
     "l_stable": stab, "stiffly_accurate": _stiff, "imex_order": _imex, "imex_collapse": _collapse}[kind](
        F, cert, verd, kind)


def _el(F, x):
    return ra.read(F, x)


def _mat(F, A):
    return [[_el(F, x) for x in r] for r in A]


def _vec(F, b):
    return [_el(F, x) for x in b]


def _field(F, cert, verd, kind):
    _need(verd == VERIFIED and cert["roots_in_interval"] == 1, "field certificate")


# ---------------------------------------------------------------- order

def _phi(F, A, t, memo):
    """Phi_i(t) for every i, t a nested tuple; A full."""
    key = t
    if key not in memo:
        s = len(A)
        vec = [ra.one(F)] * s
        for ch in t:
            w = _phi(F, A, ch, memo)
            vec = [ra.mul(F, vec[i], _dot(F, A[i], w)) for i in range(s)]
        memo[key] = vec
    return memo[key]


def _dot(F, u, w):
    acc = ra.zero(F)
    for x, y in zip(u, w):
        acc = ra.add(F, acc, ra.mul(F, x, y))
    return acc


def _order(F, cert, verd, kind):
    p = cert["p"]
    A, b = _mat(F, cert["A"]), _vec(F, cert["b"])
    trees = _all_trees(p)
    listed = {lab: (g, _el(F, r)) for lab, g, r in cert["residuals"]}
    _need(set(listed) == set(trees), "the certificate's trees are not all rooted trees of order <= p")
    memo, zero = {}, True
    for lab, t in trees.items():
        r = ra.sub(F, _dot(F, b, _phi(F, A, t, memo)), ra.c(F, Fraction(1, _gamma(t))))
        _need(listed[lab][0] == _gamma(t) and ra.eq(F, listed[lab][1], r), f"residual of {lab}")
        zero = zero and ra.is_zero(F, r)
    if verd == VERIFIED:
        _need(zero, "VERIFIED with a nonzero residual")
    else:
        bad = cert["failing"]
        _need(bad in trees and not ra.is_zero(F, listed[bad][1]) and _size(_parse_tree(bad)) <= p,
              "REFUTED without a failing tree")


# ---------------------------------------------------------------- stability

def _det(F, M):
    M = [list(r) for r in M]
    n, det = len(M), ra.one(F)
    for k in range(n):
        piv = next((i for i in range(k, n) if not ra.is_zero(F, M[i][k])), None)
        if piv is None:
            return ra.zero(F)
        if piv != k:
            M[k], M[piv] = M[piv], M[k]
            det = ra.neg(F, det)
        det = ra.mul(F, det, M[k][k])
        inv = ra.inv(F, M[k][k])
        for i in range(k + 1, n):
            f = ra.mul(F, M[i][k], inv)
            if not ra.is_zero(F, f):
                M[i] = [ra.sub(F, x, ra.mul(F, f, y)) for x, y in zip(M[i], M[k])]
    return det


def _interpolate(F, xs, ys):
    """Coefficients (low -> high) of the polynomial through (xs, ys), Newton divided differences."""
    n = len(xs)
    dd = list(ys)
    coef = [dd[0]]
    for k in range(1, n):
        dd = [ra.mul(F, ra.sub(F, dd[i + 1], dd[i]), ra.c(F, 1 / (xs[i + k] - xs[i]))) for i in range(n - k)]
        coef.append(dd[0])
    poly = [coef[-1]]
    for k in range(n - 2, -1, -1):
        # poly = poly * (z - xs[k]) + coef[k]
        shifted = [ra.zero(F)] + poly
        for i in range(len(poly)):
            shifted[i] = ra.sub(F, shifted[i], ra.mul(F, ra.c(F, xs[k]), poly[i]))
        shifted[0] = ra.add(F, shifted[0], coef[k])
        poly = shifted
    return ra.p_trim(F, poly)


def _pq(F, A, b):
    s = len(b)
    xs = [Fraction(k) for k in range(s + 1)]

    def at(z, with_b):
        return _det(F, [[ra.sub(F, ra.c(F, 1 if i == j else 0),
                               ra.mul(F, ra.c(F, z), ra.sub(F, A[i][j], b[j]) if with_b else A[i][j])) for j in range(s)]
                        for i in range(s)])

    return (_interpolate(F, xs, [at(z, True) for z in xs]), _interpolate(F, xs, [at(z, False) for z in xs]))


def _poly(F, xs):
    return ra.p_trim(F, [_el(F, x) for x in xs])


def _stab_common(F, cert):
    A, b = _mat(F, cert["A"]), _vec(F, cert["b"])
    P, Q = _pq(F, A, b)
    _need(P == _poly(F, cert["P"]) and Q == _poly(F, cert["Q"]), "P or Q differs from the determinants")
    g = ra.p_gcd(F, P, Q)
    Pr, Qr = ra.p_exact_div(F, P, g), ra.p_exact_div(F, Q, g)
    c = ra.inv(F, Qr[0])
    Pr, Qr = ra.p_scale(F, c, Pr), ra.p_scale(F, c, Qr)
    _need(Pr == _poly(F, cert["P_reduced"]) and Qr == _poly(F, cert["Q_reduced"]), "reduced P or Q")
    _need(cert["deg_P"] == len(Pr) - 1 and cert["deg_Q"] == len(Qr) - 1, "degrees")
    can = cert["cancelled"]
    _need((can is None) == (len(g) <= 1), "cancelled factor present iff gcd(P, Q) is not constant")
    _need(can is None or (_poly(F, can["gcd"]) == g and can["degree"] == len(g) - 1), "cancelled gcd")
    return P, Q, Pr, Qr


def _stab_fn(F, cert, verd, kind):
    P, Q, _, _ = _stab_common(F, cert)
    if "claimed" in cert:
        Pc, Qc = _poly(F, cert["claimed"][0]), _poly(F, cert["claimed"][1])
        same = ra.p_sub(F, ra.p_mul(F, P, Qc), ra.p_mul(F, Pc, Q)) == []
        _need(same == (verd == VERIFIED), "claimed R")
    else:
        _need(verd == VERIFIED, "stability function")


def _hurwitz_ok(F, Q):
    n = len(Q) - 1
    a = [Q[k] if k % 2 == 0 else ra.neg(F, Q[k]) for k in range(n + 1)][::-1]
    if ra.sign(F, a[0]) < 0:
        a = [ra.neg(F, x) for x in a]

    def coef(k):
        return a[k] if 0 <= k <= n else ra.zero(F)

    H = [[coef(2 * (j + 1) - (i + 1)) for j in range(n)] for i in range(n)]
    return all(ra.sign(F, _det(F, [r[:k] for r in H[:k]])) > 0 for k in range(1, n + 1))


def _routh_rows_consistent(F, rows):
    for k in range(2, len(rows)):
        r0, r1, r2 = rows[k - 2], rows[k - 1], rows[k]
        _need(not ra.is_zero(F, r1[0]), "Routh row after a zero pivot")
        for j in range(len(r2) - 1):
            want = ra.mul(F, ra.sub(F, ra.mul(F, r1[0], r0[j + 1]), ra.mul(F, r0[0], r1[j + 1])), ra.inv(F, r1[0]))
            _need(ra.eq(F, want, r2[j]), f"Routh row {k}")


def _own(fn):
    """A condition's status re-derived here; an Undecided makes it UNKNOWN (so it must be UNKNOWN in irk.py too)."""
    try:
        return fn()
    except ra.Undecided:
        return UNKNOWN


def _pole(F, c, Qr):
    n = len(Qr) - 1
    if c["status"] != UNKNOWN:
        rows = [[_el(F, x) for x in r] for r in c["routh"]]
        a = [Qr[k] if k % 2 == 0 else ra.neg(F, Qr[k]) for k in range(n + 1)][::-1]
        if ra.sign(F, a[0]) < 0:
            a = [ra.neg(F, x) for x in a]
        _need([ra.eq(F, x, y) for x, y in zip(rows[0], a[0::2])] == [True] * len(a[0::2]), "Routh row 0")
        if n >= 1:
            _need(all(ra.eq(F, x, y) for x, y in zip(rows[1], a[1::2])), "Routh row 1")
        _routh_rows_consistent(F, rows)
        _need(c["first_column_signs"] == [ra.sign(F, r[0]) for r in rows], "Routh first-column signs")
        routh_ok = len(rows) == n + 1 and all(ra.sign(F, r[0]) > 0 for r in rows)
        _need(routh_ok == (c["status"] == PASS), "Routh array against its status")
    return PASS if _hurwitz_ok(F, Qr) else FAIL


def _axis(F, c, Pr, Qr):
    # E(iy) = [Q(z)Q(-z) - P(z)P(-z)] at z = iy; F_j = (-1)^j coeff_{2j}
    def refl(p):
        return [x if k % 2 == 0 else ra.neg(F, x) for k, x in enumerate(p)]
    W = ra.p_sub(F, ra.p_mul(F, Qr, refl(Qr)), ra.p_mul(F, Pr, refl(Pr)))
    f = ra.p_trim(F, [W[k] if (k // 2) % 2 == 0 else ra.neg(F, W[k]) for k in range(0, len(W), 2)])
    # our own decision (Yun's odd part, Descartes, the sign at +infinity), whatever the certificate says
    own = PASS if ra.nonneg_halfline(F, f) else FAIL
    if c["status"] == UNKNOWN:
        return own
    _need(f == _poly(F, c["F"]), "F (E(y) = F(y^2)) differs")
    E = _poly(F, c["E"])
    _need(all(ra.is_zero(F, x) for x in E[1::2]) and ra.p_trim(F, E[0::2]) == f, "E is not F(y^2)")
    ec = c["sturm"]
    if not f:
        _need(ec == {"zero": True} and c["witness_t"] is None, "E is zero")
        return own
    # the certificate's gap samples, checked with Descartes root counts (not a Sturm sequence)
    G = ra.square_free(F, f)
    _need(G == _poly(F, ec["G"]), "square-free part")
    N = ra.distinct_roots(F, G, 0, None)
    _need(N == ec["roots_in_(0,inf)"] and len(ec["samples"]) == N + 1, "root count / samples")
    ok = True
    for k, (t, sg) in enumerate(ec["samples"]):
        t = Fraction(t)
        _need(t > 0 and ra.distinct_roots(F, G, 0, t) == k, f"sample {k} not in gap {k}")
        _need(ra.sign_at(F, G, t) != 0, f"sample {k} is a root")
        s = ra.sign_at(F, f, t)
        _need(s == sg, f"sign of F at sample {k}")
        ok = ok and s > 0
    w = c["witness_t"]
    _need((w is None) == ok, "witness present iff E < 0 somewhere")
    _need(w is None or ra.sign_at(F, f, Fraction(w)) < 0, "F(witness_t) is not < 0")
    _need(ok == (own == PASS), "the gap samples and our own nonnegativity test disagree")
    return own


def _r_inf(F, c, Pr, Qr):
    if len(Pr) < len(Qr):
        want = ["0"]
    elif len(Pr) > len(Qr):
        want = "infinite"
    else:
        want = ra.mul(F, Pr[-1], ra.inv(F, Qr[-1]))
    if c["status"] != UNKNOWN:
        _need(c["deg_P"] == len(Pr) - 1 and c["deg_Q"] == len(Qr) - 1, "r_inf degrees")
        _need(ra.eq(F, _el(F, c["R_inf"]), want) if isinstance(want, tuple) else c["R_inf"] == want, "R(inf)")
    return PASS if len(Pr) < len(Qr) else FAIL


def _astable(F, cert, verd, kind, code):
    P, Q, Pr, Qr = _stab_common(F, cert)
    conds = cert["conditions"]
    _need(set(conds) == {"pole", "axis", "r_inf"}, "conditions block is not pole, axis, r_inf")
    own = {"pole": _own(lambda: _pole(F, conds["pole"], Qr)),
           "axis": _own(lambda: _axis(F, conds["axis"], Pr, Qr)),
           "r_inf": _own(lambda: _r_inf(F, conds["r_inf"], Pr, Qr))}
    for c, st in own.items():
        _need(conds[c]["status"] == st, f"condition {c}: certificate says {conds[c]['status']}, re-check {st}")
    # the naming rule, re-derived: the first failing graded condition in the order pole > axis > r_inf
    graded = ["pole", "axis", "r_inf"] if kind == "l_stable" else ["pole", "axis"]
    _need(cert["graded"] == graded, "graded conditions")
    first = next((c for c in graded if own[c] == FAIL), None)
    want = REFUTED if first else (UNKNOWN if UNKNOWN in [own[c] for c in graded] else VERIFIED)
    _need(verd == want, f"{kind} verdict does not follow from the certificate")
    _need(cert["failed_first"] == first, f"named condition {cert['failed_first']!r}, the rule gives {first!r}")
    before = [c for c in graded[:graded.index(first)] if own[c] == UNKNOWN] if first else []
    _need(cert["undecided_before"] == before, "undecided_before")
    _need(code == ({"pole": "POLE", "axis": "AXIS", "r_inf": "R_INF"}[first] if first else None), "verdict code")


def _stiff(F, cert, verd, kind):
    A, b = _mat(F, cert["A"]), _vec(F, cert["b"])
    same = all(ra.eq(F, x, y) for x, y in zip(A[-1], b)) and len(A[-1]) == len(b)
    _need(same == (verd == VERIFIED), "stiffly accurate")


# ---------------------------------------------------------------- IMEX

def _cser(t):
    col, kids = t
    return col if not kids else col + "[" + ",".join(sorted(_cser(k) for k in kids)) + "]"


def _ccanon(t):
    return (t[0], tuple(sorted((_ccanon(k) for k in t[1]), key=_cser)))


def _cgraft(t):
    col, kids = t
    for c in "EI":
        yield (col, kids + ((c, ()),))
    for k, ch in enumerate(kids):
        for g in _cgraft(ch):
            yield (col, kids[:k] + (g,) + kids[k + 1:])


def _coloured(p):
    level = {"E": ("E", ()), "I": ("I", ())}
    out = {}
    for _ in range(p):
        out.update(level)
        nxt = {}
        for t in level.values():
            for g in _cgraft(t):
                g = _ccanon(g)
                nxt[_cser(g)] = g
        level = nxt
    return out


def _csize(t):
    return 1 + sum(_csize(k) for k in t[1])


def _cgamma(t):
    g = _csize(t)
    for k in t[1]:
        g *= _cgamma(k)
    return g


def a038055(n_max):
    """OEIS A038055, rooted trees with nodes of 2 colours: a(n+1) = 2 b(n), b the Euler transform of a (the forests
    of n nodes). b(n) is OEIS A000151(n + 1) (trees with 2-coloured non-root nodes), so this computes A000151 and
    doubles it for the root's colour: A038055 = 2 x A000151."""
    a, b = {1: 2}, {0: 1}
    for n in range(1, n_max):
        c = {j: sum(d * a[d] for d in range(1, j + 1) if j % d == 0) for j in range(1, n + 1)}
        b[n] = sum(c[j] * b[n - j] for j in range(1, n + 1)) // n
        a[n + 1] = 2 * b[n]
    return a


def _cphi(F, tabs, t, memo):
    if t not in memo:
        s = len(tabs["E"][1])
        vec = [ra.one(F)] * s
        for ch in t[1]:
            w = _cphi(F, tabs, ch, memo)
            A = tabs[ch[0]][0]
            vec = [ra.mul(F, vec[i], _dot(F, A[i], w)) for i in range(s)]
        memo[t] = vec
    return memo[t]


def _cresiduals(F, tabs, p):
    memo = {}
    return {lab: ra.sub(F, _dot(F, tabs[t[0]][1], _cphi(F, tabs, t, memo)), ra.c(F, Fraction(1, _cgamma(t))))
            for lab, t in _coloured(p).items()}


def _imex_p(cert):
    p = cert["p"]
    _need(isinstance(p, int) and not isinstance(p, bool) and 1 <= p <= IMEX_MAX_ORDER,
          f"IMEX order {p!r} outside the stage-1 scope 1..{IMEX_MAX_ORDER}")
    return p


def _imex(F, cert, verd, kind):
    p = _imex_p(cert)
    AE, AI = _mat(F, cert["A_E"]), _mat(F, cert["A_I"])
    _need(all(ra.is_zero(F, AE[i][j]) for i in range(len(AE)) for j in range(i, len(AE))), "A_E not explicit")
    tabs = {"E": (AE, _vec(F, cert["b_E"])), "I": (AI, _vec(F, cert["b_I"]))}
    own = _cresiduals(F, tabs, p)
    lit = a038055(p)
    trees = _coloured(p)
    counts = {}
    for t in trees.values():
        counts[_csize(t)] = counts.get(_csize(t), 0) + 1
    _need(all(counts.get(n) == lit[n] for n in range(1, p + 1)), f"coloured tree counts {counts} != A038055")
    listed = {lab: (g, _el(F, r)) for lab, g, r in cert["residuals"]}
    _need(set(listed) == set(own), "the certificate's coloured trees are not all of them")
    for lab, r in own.items():
        _need(listed[lab][0] == _cgamma(trees[lab]) and ra.eq(F, listed[lab][1], r), f"residual of {lab}")
    zero = all(ra.is_zero(F, r) for r in own.values())
    if verd == VERIFIED:
        _need(zero, "VERIFIED with a nonzero residual")
    else:
        _need(cert["failing"] in own and not ra.is_zero(F, own[cert["failing"]]), "REFUTED without a failing tree")


def _collapse(F, cert, verd, kind):
    p = _imex_p(cert)
    A, b = _mat(F, cert["A"]), _vec(F, cert["b"])
    col = _cresiduals(F, {"E": (A, b), "I": (A, b)}, p)
    plain_trees = _all_trees(p)
    memo = {}
    plain = {lab: ra.sub(F, _dot(F, b, _phi(F, A, t, memo)), ra.c(F, Fraction(1, _gamma(t)))) for lab, t in
             plain_trees.items()}

    def shape(t):
        return "t" if not t[1] else "[" + ",".join(sorted(shape(k) for k in t[1])) + "]"

    trees = _coloured(p)
    ok = all(ra.eq(F, col[lab], plain[shape(t)]) for lab, t in trees.items()) and \
        {shape(t) for t in trees.values()} == set(plain)
    _need(ok == (verd == VERIFIED), "collapse")
