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
Shared with irk.py: the field arithmetic and its sign (irk.Field, make_field re-run from the certificate's m and
interval), polynomial arithmetic (p_mul, p_sub, p_scale, p_trim, p_deriv, p_exact_div, p_gcd), the Sturm sequence
with its counts and sign evaluation (sturm, p_count, p_sign_at), and irk.nonneg_halfline, called directly when the
axis status is UNKNOWN. The axis condition is decided here by the same square-free + Sturm + samples procedure as in
irk.py, so a fault in that shared code passes its own verdict. A wrong pass here gives a wrong verdict.
"""

from __future__ import annotations

from fractions import Fraction

from . import irk
from .rk_box_recheck import _all_trees, _gamma, _parse_tree, _size
from .schemes.checks import REFUTED, UNKNOWN, VERIFIED

PASS, FAIL = "PASS", "FAIL"

# Stage-1 IMEX scope (benchmark/DESIGN_IMEX.md, claim kind 4; erratum entry
# benchmark/prereg/20261209T102918Z-erratum-imex-s1-ladder.md): imex_order and imex_collapse certificates are
# accepted for p <= 3 only. Our own copy, not imported from irk_imex (this re-check shares code with irk.py only);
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
    except (irk.Refused, KeyError, TypeError, ValueError, IndexError, ArithmeticError) as e:
        return False, f"{type(e).__name__}: {e}"


def _recheck(v):
    cert, kind, verd = v.get("certificate"), v.get("claim"), v.get("verdict")
    _need(verd in (VERIFIED, REFUTED), f"verdict {verd!r} carries no certificate to check")
    _need(isinstance(cert, dict), "no certificate")
    F = irk.make_field(cert["field"]["m"], cert["field"]["interval"])
    def stab(F, c, vd, k):
        return _astable(F, c, vd, k, v.get("code"))

    {"field": _field, "order": _order, "stability_function": _stab_fn, "a_stable": stab,
     "l_stable": stab, "stiffly_accurate": _stiff, "imex_order": _imex, "imex_collapse": _collapse}[kind](
        F, cert, verd, kind)


def _el(F, x):
    return F.read(x)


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
        vec = [F.one()] * s
        for ch in t:
            w = _phi(F, A, ch, memo)
            vec = [F.mul(vec[i], _dot(F, A[i], w)) for i in range(s)]
        memo[key] = vec
    return memo[key]


def _dot(F, u, w):
    acc = F.zero()
    for x, y in zip(u, w):
        acc = F.add(acc, F.mul(x, y))
    return acc


def _order(F, cert, verd, kind):
    p = cert["p"]
    A, b = _mat(F, cert["A"]), _vec(F, cert["b"])
    trees = _all_trees(p)
    listed = {lab: (g, _el(F, r)) for lab, g, r in cert["residuals"]}
    _need(set(listed) == set(trees), "the certificate's trees are not all rooted trees of order <= p")
    memo, zero = {}, True
    for lab, t in trees.items():
        r = F.sub(_dot(F, b, _phi(F, A, t, memo)), F.c(Fraction(1, _gamma(t))))
        _need(listed[lab][0] == _gamma(t) and F.eq(listed[lab][1], r), f"residual of {lab}")
        zero = zero and F.is_zero(r)
    if verd == VERIFIED:
        _need(zero, "VERIFIED with a nonzero residual")
    else:
        bad = cert["failing"]
        _need(bad in trees and not F.is_zero(listed[bad][1]) and _size(_parse_tree(bad)) <= p,
              "REFUTED without a failing tree")


# ---------------------------------------------------------------- stability

def _det(F, M):
    M = [list(r) for r in M]
    n, det = len(M), F.one()
    for k in range(n):
        piv = next((i for i in range(k, n) if not F.is_zero(M[i][k])), None)
        if piv is None:
            return F.zero()
        if piv != k:
            M[k], M[piv] = M[piv], M[k]
            det = F.neg(det)
        det = F.mul(det, M[k][k])
        inv = F.inv(M[k][k])
        for i in range(k + 1, n):
            f = F.mul(M[i][k], inv)
            if not F.is_zero(f):
                M[i] = [F.sub(x, F.mul(f, y)) for x, y in zip(M[i], M[k])]
    return det


def _interpolate(F, xs, ys):
    """Coefficients (low -> high) of the polynomial through (xs, ys), Newton divided differences."""
    n = len(xs)
    dd = list(ys)
    coef = [dd[0]]
    for k in range(1, n):
        dd = [F.mul(F.sub(dd[i + 1], dd[i]), F.c(1 / (xs[i + k] - xs[i]))) for i in range(n - k)]
        coef.append(dd[0])
    poly = [coef[-1]]
    for k in range(n - 2, -1, -1):
        # poly = poly * (z - xs[k]) + coef[k]
        shifted = [F.zero()] + poly
        for i in range(len(poly)):
            shifted[i] = F.sub(shifted[i], F.mul(F.c(xs[k]), poly[i]))
        shifted[0] = F.add(shifted[0], coef[k])
        poly = shifted
    return irk.p_trim(F, poly)


def _pq(F, A, b):
    s = len(b)
    xs = [Fraction(k) for k in range(s + 1)]

    def at(z, with_b):
        return _det(F, [[F.sub(F.c(1 if i == j else 0),
                               F.mul(F.c(z), F.sub(A[i][j], b[j]) if with_b else A[i][j])) for j in range(s)]
                        for i in range(s)])

    return (_interpolate(F, xs, [at(z, True) for z in xs]), _interpolate(F, xs, [at(z, False) for z in xs]))


def _poly(F, xs):
    return irk.p_trim(F, [_el(F, x) for x in xs])


def _stab_common(F, cert):
    A, b = _mat(F, cert["A"]), _vec(F, cert["b"])
    P, Q = _pq(F, A, b)
    _need(P == _poly(F, cert["P"]) and Q == _poly(F, cert["Q"]), "P or Q differs from the determinants")
    g = irk.p_gcd(F, P, Q)
    Pr, Qr = irk.p_exact_div(F, P, g), irk.p_exact_div(F, Q, g)
    c = F.inv(Qr[0])
    Pr, Qr = irk.p_scale(F, c, Pr), irk.p_scale(F, c, Qr)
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
        same = irk.p_sub(F, irk.p_mul(F, P, Qc), irk.p_mul(F, Pc, Q)) == []
        _need(same == (verd == VERIFIED), "claimed R")
    else:
        _need(verd == VERIFIED, "stability function")


def _hurwitz_ok(F, Q):
    n = len(Q) - 1
    a = [Q[k] if k % 2 == 0 else F.neg(Q[k]) for k in range(n + 1)][::-1]
    if F.sign(a[0]) < 0:
        a = [F.neg(x) for x in a]

    def coef(k):
        return a[k] if 0 <= k <= n else F.zero()

    H = [[coef(2 * (j + 1) - (i + 1)) for j in range(n)] for i in range(n)]
    return all(F.sign(_det(F, [r[:k] for r in H[:k]])) > 0 for k in range(1, n + 1))


def _routh_rows_consistent(F, rows):
    for k in range(2, len(rows)):
        r0, r1, r2 = rows[k - 2], rows[k - 1], rows[k]
        _need(not F.is_zero(r1[0]), "Routh row after a zero pivot")
        for j in range(len(r2) - 1):
            want = F.mul(F.sub(F.mul(r1[0], r0[j + 1]), F.mul(r0[0], r1[j + 1])), F.inv(r1[0]))
            _need(F.eq(want, r2[j]), f"Routh row {k}")


def _own(fn):
    """A condition's status re-derived here; a Refused makes it UNKNOWN (so it must be UNKNOWN in irk.py too)."""
    try:
        return fn()
    except irk.Refused:
        return UNKNOWN


def _pole(F, c, Qr):
    n = len(Qr) - 1
    if c["status"] != UNKNOWN:
        rows = [[_el(F, x) for x in r] for r in c["routh"]]
        a = [Qr[k] if k % 2 == 0 else F.neg(Qr[k]) for k in range(n + 1)][::-1]
        if F.sign(a[0]) < 0:
            a = [F.neg(x) for x in a]
        _need([F.eq(x, y) for x, y in zip(rows[0], a[0::2])] == [True] * len(a[0::2]), "Routh row 0")
        if n >= 1:
            _need(all(F.eq(x, y) for x, y in zip(rows[1], a[1::2])), "Routh row 1")
        _routh_rows_consistent(F, rows)
        _need(c["first_column_signs"] == [F.sign(r[0]) for r in rows], "Routh first-column signs")
        routh_ok = len(rows) == n + 1 and all(F.sign(r[0]) > 0 for r in rows)
        _need(routh_ok == (c["status"] == PASS), "Routh array against its status")
    return PASS if _hurwitz_ok(F, Qr) else FAIL


def _axis(F, c, Pr, Qr):
    # E(iy) = [Q(z)Q(-z) - P(z)P(-z)] at z = iy; F_j = (-1)^j coeff_{2j}
    def refl(p):
        return [x if k % 2 == 0 else F.neg(x) for k, x in enumerate(p)]
    W = irk.p_sub(F, irk.p_mul(F, Qr, refl(Qr)), irk.p_mul(F, Pr, refl(Pr)))
    f = irk.p_trim(F, [W[k] if (k // 2) % 2 == 0 else F.neg(W[k]) for k in range(0, len(W), 2)])
    if c["status"] == UNKNOWN:
        return PASS if irk.nonneg_halfline(F, f)[0] else FAIL
    _need(f == _poly(F, c["F"]), "F (E(y) = F(y^2)) differs")
    E = _poly(F, c["E"])
    _need(all(F.is_zero(x) for x in E[1::2]) and irk.p_trim(F, E[0::2]) == f, "E is not F(y^2)")
    ec = c["sturm"]
    if not f:
        _need(ec == {"zero": True} and c["witness_t"] is None, "E is zero")
        return PASS
    G = irk.p_exact_div(F, f, irk.p_gcd(F, f, irk.p_deriv(F, f)))
    _need(G == _poly(F, ec["G"]), "square-free part")
    seq = irk.sturm(F, G)
    N = irk.p_count(F, seq, Fraction(0), None)
    _need(N == ec["roots_in_(0,inf)"] and len(ec["samples"]) == N + 1, "root count / samples")
    ok = True
    for k, (t, sg) in enumerate(ec["samples"]):
        t = Fraction(t)
        _need(t > 0 and irk.p_count(F, seq, Fraction(0), t) == k, f"sample {k} not in gap {k}")
        _need(irk.p_sign_at(F, G, t) != 0, f"sample {k} is a root")
        s = irk.p_sign_at(F, f, t)
        _need(s == sg, f"sign of F at sample {k}")
        ok = ok and s > 0
    w = c["witness_t"]
    _need((w is None) == ok, "witness present iff E < 0 somewhere")
    _need(w is None or irk.p_sign_at(F, f, Fraction(w)) < 0, "F(witness_t) is not < 0")
    return PASS if ok else FAIL


def _r_inf(F, c, Pr, Qr):
    if len(Pr) < len(Qr):
        want = ["0"]
    elif len(Pr) > len(Qr):
        want = "infinite"
    else:
        want = F.mul(Pr[-1], F.inv(Qr[-1]))
    if c["status"] != UNKNOWN:
        _need(c["deg_P"] == len(Pr) - 1 and c["deg_Q"] == len(Qr) - 1, "r_inf degrees")
        _need(F.eq(_el(F, c["R_inf"]), want) if isinstance(want, tuple) else c["R_inf"] == want, "R(inf)")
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
    same = all(F.eq(x, y) for x, y in zip(A[-1], b)) and len(A[-1]) == len(b)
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
        vec = [F.one()] * s
        for ch in t[1]:
            w = _cphi(F, tabs, ch, memo)
            A = tabs[ch[0]][0]
            vec = [F.mul(vec[i], _dot(F, A[i], w)) for i in range(s)]
        memo[t] = vec
    return memo[t]


def _cresiduals(F, tabs, p):
    memo = {}
    return {lab: F.sub(_dot(F, tabs[t[0]][1], _cphi(F, tabs, t, memo)), F.c(Fraction(1, _cgamma(t))))
            for lab, t in _coloured(p).items()}


def _imex_p(cert):
    p = cert["p"]
    _need(isinstance(p, int) and not isinstance(p, bool) and 1 <= p <= IMEX_MAX_ORDER,
          f"IMEX order {p!r} outside the stage-1 scope 1..{IMEX_MAX_ORDER}")
    return p


def _imex(F, cert, verd, kind):
    p = _imex_p(cert)
    AE, AI = _mat(F, cert["A_E"]), _mat(F, cert["A_I"])
    _need(all(F.is_zero(AE[i][j]) for i in range(len(AE)) for j in range(i, len(AE))), "A_E not explicit")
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
        _need(listed[lab][0] == _cgamma(trees[lab]) and F.eq(listed[lab][1], r), f"residual of {lab}")
    zero = all(F.is_zero(r) for r in own.values())
    if verd == VERIFIED:
        _need(zero, "VERIFIED with a nonzero residual")
    else:
        _need(cert["failing"] in own and not F.is_zero(own[cert["failing"]]), "REFUTED without a failing tree")


def _collapse(F, cert, verd, kind):
    p = _imex_p(cert)
    A, b = _mat(F, cert["A"]), _vec(F, cert["b"])
    col = _cresiduals(F, {"E": (A, b), "I": (A, b)}, p)
    plain_trees = _all_trees(p)
    memo = {}
    plain = {lab: F.sub(_dot(F, b, _phi(F, A, t, memo)), F.c(Fraction(1, _gamma(t)))) for lab, t in
             plain_trees.items()}

    def shape(t):
        return "t" if not t[1] else "[" + ",".join(sorted(shape(k) for k in t[1])) + "]"

    trees = _coloured(p)
    ok = all(F.eq(col[lab], plain[shape(t)]) for lab, t in trees.items()) and \
        {shape(t) for t in trees.values()} == set(plain)
    _need(ok == (verd == VERIFIED), "collapse")
