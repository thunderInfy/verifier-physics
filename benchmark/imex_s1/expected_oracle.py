"""Derivation of the expected values of the IMEX stage-1 ladder prereg entry. Never imported by physverify or by the run.

The entry is benchmark/prereg/20261209T084957Z-prereg-imex-s1-ladder.md. This file is the scratch computation that produced
its expected values, made into one standalone script:

    uv run python benchmark/imex_s1/expected_oracle.py

It uses Python's Fraction only: exact arithmetic in Q and in Q[x]/(m) (m irreducible, the real root fixed by a
rational isolating interval, signs decided by interval refinement), its own rooted-tree and bicoloured-tree
enumerators, exact Routh first columns, exact gcd(P, Q), and an exact Sturm decision of E(t) >= 0 on t >= 0.
It imports nothing from physverify and runs nothing from it.

Stability rule (entry, (b)): R = P/Q in lowest terms (a pole is a zero of Q after removing gcd(P, Q)); A-stable iff
every pole is strictly in Re z > 0 (Routh on Q(-z)) and E(t) = |Q(iy)|^2 - |P(iy)|^2 >= 0 for all t = y^2 >= 0;
L-stable iff A-stable and R(infinity) = 0. The condition named by a REFUTED: pole, then axis, then R(infinity).
For a table whose gcd(P, Q) is not constant, both readings (reduced = the rule, unreduced) are printed.
"""
from fractions import Fraction as F
from itertools import permutations


# ================================================================ the field Q[x]/(m), real root isolated in [lo, hi]
class Field:
    def __init__(self, m, lo, hi, gen_name="r"):   # m: coefficients low->high
        self.m = [F(x) for x in m]
        self.n = len(self.m) - 1
        self.lo, self.hi = F(lo), F(hi)
        self.gen_name = gen_name
        assert self.n >= 1
        assert self._msign(self.lo) * self._msign(self.hi) < 0, "interval does not isolate a sign change"

    def _msign(self, x):
        v = sum(c * x ** k for k, c in enumerate(self.m))
        return (v > 0) - (v < 0)

    def c(self, q):
        return tuple([F(q)] + [F(0)] * (self.n - 1))

    def gen(self):
        assert self.n >= 2
        return tuple([F(0), F(1)] + [F(0)] * (self.n - 2))

    def add(self, a, b):
        return tuple(x + y for x, y in zip(a, b))

    def neg(self, a):
        return tuple(-x for x in a)

    def sub(self, a, b):
        return self.add(a, self.neg(b))

    def mul(self, a, b):
        prod = [F(0)] * (2 * self.n - 1)
        for i, x in enumerate(a):
            if x:
                for j, y in enumerate(b):
                    prod[i + j] += x * y
        lead = self.m[-1]
        for k in range(len(prod) - 1, self.n - 1, -1):
            q = prod[k] / lead
            if q:
                for i in range(self.n + 1):
                    prod[k - self.n + i] -= q * self.m[i]
        return tuple(prod[:self.n])

    def inv(self, a):
        n = self.n
        basis = [tuple(F(1 if i == k else 0) for i in range(n)) for k in range(n)]
        cols = [self.mul(a, e) for e in basis]
        M = [[cols[k][i] for k in range(n)] + [F(1 if i == 0 else 0)] for i in range(n)]
        for c in range(n):
            piv = next(r for r in range(c, n) if M[r][c] != 0)
            M[c], M[piv] = M[piv], M[c]
            M[c] = [x / M[c][c] for x in M[c]]
            for r in range(n):
                if r != c and M[r][c] != 0:
                    f = M[r][c]
                    M[r] = [x - f * y for x, y in zip(M[r], M[c])]
        res = tuple(M[i][n] for i in range(n))
        assert self.mul(res, a) == self.c(1)
        return res

    def div(self, a, b):
        if self.n == 1:
            return (a[0] / b[0],)
        return self.mul(a, self.inv(b))

    def iszero(self, a):
        return all(x == 0 for x in a)

    def sign(self, a):
        if self.iszero(a):
            return 0
        if self.n == 1:
            return 1 if a[0] > 0 else -1
        lo, hi = self.lo, self.hi
        while True:
            vlo = vhi = F(0)
            for k, x in enumerate(a):
                ps = [lo ** k, hi ** k] + ([F(0)] if k % 2 == 0 and lo < 0 < hi else [])
                pl, ph = min(ps), max(ps)
                t = [x * pl, x * ph]
                vlo += min(t)
                vhi += max(t)
            if vlo > 0:
                return 1
            if vhi < 0:
                return -1
            mid = (lo + hi) / 2
            if self._msign(mid) == 0:
                raise ValueError("rational root: m not irreducible")
            if self._msign(mid) == self._msign(lo):
                lo = mid
            else:
                hi = mid
            self.lo, self.hi = lo, hi

    def approx(self, a):
        if self.n == 1:
            return float(a[0])
        while self.hi - self.lo > F(1, 2 ** 70):          # refine the root before evaluating
            mid = (self.lo + self.hi) / 2
            if self._msign(mid) == self._msign(self.lo):
                self.lo = mid
            else:
                self.hi = mid
        r = (self.lo + self.hi) / 2
        return float(sum(x * r ** k for k, x in enumerate(a)))

    def fmt(self, a):
        """Exact string: rationals as p/q; field elements as a0 + a1*gen + a2*gen^2."""
        if self.n == 1:
            return str(a[0])
        parts = []
        for k, x in enumerate(a):
            if x == 0:
                continue
            mono = "" if k == 0 else (self.gen_name if k == 1 else f"{self.gen_name}^{k}")
            if k == 0:
                s = str(x)
            elif x == 1:
                s = mono
            elif x == -1:
                s = "-" + mono
            else:
                s = f"{x}*{mono}"
            parts.append(s)
        if not parts:
            return "0"
        out = parts[0]
        for p in parts[1:]:
            out += " - " + p[1:] if p.startswith("-") else " + " + p
        return out


QQ = Field([0, 1], -1, 1)


def fmtp(K, p):
    return "[" + ", ".join(K.fmt(c) for c in p) + "]"


# ================================================================ polynomials over K (lists low->high)
def ptrim(K, p):
    p = list(p)
    while len(p) > 1 and K.iszero(p[-1]):
        p.pop()
    return p


def padd(K, p, q):
    n = max(len(p), len(q))
    z = K.c(0)
    return [K.add(p[i] if i < len(p) else z, q[i] if i < len(q) else z) for i in range(n)]


def psub(K, p, q):
    return padd(K, p, [K.neg(c) for c in q])


def pmul(K, p, q):
    r = [K.c(0)] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            r[i + j] = K.add(r[i + j], K.mul(x, y))
    return r


def pderiv(K, p):
    if len(p) == 1:
        return [K.c(0)]
    return [K.mul(K.c(k), p[k]) for k in range(1, len(p))]


def piszero(K, p):
    p = ptrim(K, p)
    return len(p) == 1 and K.iszero(p[0])


def peval(K, p, x):
    v = K.c(0)
    for c in reversed(p):
        v = K.add(K.mul(v, x), c)
    return v


def pdivmod(K, a, b):
    a = ptrim(K, list(a))
    b = ptrim(K, list(b))
    q = [K.c(0)] * max(1, len(a) - len(b) + 1)
    r = list(a)
    while len(r) >= len(b) and not piszero(K, r):
        f = K.div(r[-1], b[-1])
        sh = len(r) - len(b)
        q[sh] = f
        for i, c in enumerate(b):
            r[i + sh] = K.sub(r[i + sh], K.mul(f, c))
        r.pop()
        if not r:
            r = [K.c(0)]
        r = ptrim(K, r)
    return ptrim(K, q), r


def pgcd(K, a, b):
    """Monic gcd over K (Euclid)."""
    a = ptrim(K, list(a))
    b = ptrim(K, list(b))
    while not piszero(K, b):
        _, r = pdivmod(K, a, b)
        a, b = b, r
    inv = K.div(K.c(1), a[-1])
    return [K.mul(inv, c) for c in a]


def pdivexact(K, a, g):
    q, r = pdivmod(K, a, g)
    assert piszero(K, r)
    return ptrim(K, q)


def det(K, M):
    s = len(M)
    total = [K.c(0)]
    for perm in permutations(range(s)):
        sgn = 1
        for i in range(s):
            for j in range(i + 1, s):
                if perm[i] > perm[j]:
                    sgn = -sgn
        term = [K.c(sgn)]
        for i in range(s):
            term = pmul(K, term, M[i][perm[i]])
        total = padd(K, total, term)
    return ptrim(K, total)


def stability_polys(K, A, b):
    """P = det(I - zA + z 1 b^T), Q = det(I - zA), unreduced."""
    s = len(A)
    Qm = [[[K.c(1 if i == j else 0), K.neg(A[i][j])] for j in range(s)] for i in range(s)]
    Pm = [[[K.c(1 if i == j else 0), K.sub(b[j], A[i][j])] for j in range(s)] for i in range(s)]
    return det(K, Pm), det(K, Qm)


def routh(K, Q):
    """Routh array of H(z) = Q(-z). Returns (ok, exact first column, sign changes or None if a zero entry stops it).
    ok <=> H strictly Hurwitz <=> every zero of Q strictly in Re z > 0. With no zero entry, the number of sign
    changes is the number of zeros of Q in Re z < 0."""
    H = ptrim(K, [Q[k] if k % 2 == 0 else K.neg(Q[k]) for k in range(len(Q))])
    n = len(H) - 1
    if n == 0:
        return True, [], 0
    desc = H[::-1]
    rows = [desc[0::2], desc[1::2]]
    while len(rows) < n + 1:
        a, b_ = rows[-2], rows[-1]
        if not b_ or K.iszero(b_[0]):
            col = [r[0] for r in rows if r]
            return False, col, None
        new = []
        for k in range(len(a) - 1):
            bk1 = b_[k + 1] if k + 1 < len(b_) else K.c(0)
            new.append(K.div(K.sub(K.mul(b_[0], a[k + 1]), K.mul(a[0], bk1)), b_[0]))
        if not new:
            new = [K.c(0)]
        rows.append(new)
    col = [r[0] for r in rows]
    signs = [K.sign(x) for x in col]
    if 0 in signs:
        return False, col, None
    changes = sum(1 for u, w in zip(signs, signs[1:]) if u != w)
    return changes == 0, col, changes


def E_of_t(K, P, Q):
    """E(t) = |Q(iy)|^2 - |P(iy)|^2, t = y^2, coefficients low->high."""
    def mod2(p):
        re, im = {}, {}
        for k, c in enumerate(p):
            sg = 1 if (k // 2) % 2 == 0 else -1
            (re if k % 2 == 0 else im)[k] = K.mul(K.c(sg), c)
        out = {}
        for d in (re, im):
            for i, x in d.items():
                for j, y in d.items():
                    out[i + j] = K.add(out.get(i + j, K.c(0)), K.mul(x, y))
        deg = max(out) if out else 0
        return [out.get(2 * k, K.c(0)) for k in range(deg // 2 + 1)]
    q, p = mod2(Q), mod2(P)
    n = max(len(q), len(p))
    z = K.c(0)
    return ptrim(K, [K.sub(q[i] if i < len(q) else z, p[i] if i < len(p) else z) for i in range(n)])


def odd_part(K, f):
    """Product of the odd-multiplicity square-free factors of f (Yun)."""
    f = ptrim(K, f)
    if len(f) == 1:
        return [K.c(1)]
    fp = pderiv(K, f)
    a = pgcd(K, f, fp)
    b = pdivexact(K, f, a)
    c = pdivexact(K, fp, a)
    d = psub(K, c, pderiv(K, b))
    out, i = [K.c(1)], 1
    while len(ptrim(K, b)) > 1:
        ai = pgcd(K, b, d) if not piszero(K, d) else b
        b = pdivexact(K, b, ai)
        c = pdivexact(K, d, ai) if not piszero(K, d) else [K.c(0)]
        d = psub(K, c, pderiv(K, b))
        if i % 2 == 1:
            out = pmul(K, out, ai)
        i += 1
    return ptrim(K, out)


def sturm_count_pos(K, p):
    """Number of distinct real roots of p in (0, infinity), p square-free with p(0) != 0 (Sturm)."""
    seq = [ptrim(K, p), ptrim(K, pderiv(K, p))]
    while not piszero(K, seq[-1]):
        _, r = pdivmod(K, seq[-2], seq[-1])
        if piszero(K, r):
            break
        seq.append([K.neg(c) for c in r])
    def changes(signs):
        s = [x for x in signs if x != 0]
        return sum(1 for u, w in zip(s, s[1:]) if u != w)
    v0 = changes([K.sign(q[0]) for q in seq])
    vinf = changes([K.sign(q[-1]) for q in seq])
    return v0 - vinf


def axis(K, E):
    """Exact decision of E(t) >= 0 for all t >= 0. Returns (ok, odd-multiplicity roots in (0, inf))."""
    E = ptrim(K, E)
    if piszero(K, E):
        return True, 0
    if K.sign(E[-1]) < 0:
        return False, None
    O = odd_part(K, E)
    while len(O) > 1 and K.iszero(O[0]):
        O = O[1:]
    if len(O) == 1:
        return True, 0
    n = sturm_count_pos(K, O)
    return n == 0, n


def R_inf(K, P, Q):
    if len(P) < len(Q):
        return K.c(0)
    if len(P) > len(Q):
        return None
    return K.div(P[-1], Q[-1])


def stability(K, P, Q):
    """Decision on a given (P, Q): poles, axis, R(infinity), A, L, and the condition a REFUTED names."""
    rh_ok, col, ch = routh(K, Q)
    E = E_of_t(K, P, Q)
    ax_ok, nodd = axis(K, E)
    ri = R_inf(K, P, Q)
    A = rh_ok and ax_ok
    L = A and ri is not None and K.iszero(ri)
    a_name = "VERIFIED" if A else ("REFUTED at the POLE" if not rh_ok else "REFUTED at the AXIS")
    if L:
        l_name = "VERIFIED"
    elif not A:
        l_name = a_name
    else:
        l_name = "REFUTED at R(infinity) = " + ("infinity" if ri is None else K.fmt(ri))
    return dict(rh=rh_ok, col=col, ch=ch, E=E, ax=ax_ok, nodd=nodd, ri=ri, A=A, L=L, a_name=a_name, l_name=l_name)


# ================================================================ rooted trees
def trees_of(n, _memo={}):
    if n in _memo:
        return _memo[n]
    if n == 1:
        _memo[1] = [()]
        return _memo[1]
    out = set()
    for forest in forests(n - 1):
        out.add(tuple(sorted(forest)))
    _memo[n] = sorted(out)
    return _memo[n]


def forests(n):
    if n == 0:
        return [[]]
    out = []
    for k in range(1, n + 1):
        for t in trees_of(k):
            for rest in forests(n - k):
                out.append([t] + rest)
    return out


def order_t(t):
    return 1 + sum(order_t(u) for u in t)


def gamma(t):
    g = order_t(t)
    for u in t:
        g *= gamma(u)
    return g


def name(t):
    if t == ():
        return "t"
    return "[" + ",".join(name(u) for u in t) + "]"


def sum_k(K, xs):
    v = K.c(0)
    for x in xs:
        v = K.add(v, x)
    return v


def phi_vec(K, A, t):
    s = len(A)
    v = [K.c(1)] * s
    for u in t:
        w = phi_vec(K, A, u)
        aw = [sum_k(K, [K.mul(A[i][j], w[j]) for j in range(s)]) for i in range(s)]
        v = [K.mul(v[i], aw[i]) for i in range(s)]
    return v


def order_report(K, A, b, pmax):
    """(order p, failing trees of order p+1 as (name, Phi, 1/gamma, residual))."""
    for n in range(1, pmax + 1):
        bad = []
        for t in trees_of(n):
            ph = sum_k(K, [K.mul(bi, x) for bi, x in zip(b, phi_vec(K, A, t))])
            res = K.sub(ph, K.c(F(1, gamma(t))))
            if not K.iszero(res):
                bad.append((name(t), ph, F(1, gamma(t)), res))
        if bad:
            return n - 1, bad, len(trees_of(n))
    return pmax, [], 0


# ================================================================ bicoloured trees: (colour, children)
def bitrees_of(n, _memo={}):
    if n in _memo:
        return _memo[n]
    out = set()
    for col in "EI":
        if n == 1:
            out.add((col, ()))
        else:
            for forest in biforests(n - 1):
                out.add((col, tuple(sorted(forest))))
    _memo[n] = sorted(out)
    return _memo[n]


def biforests(n):
    if n == 0:
        return [[]]
    out = []
    for k in range(1, n + 1):
        for t in bitrees_of(k):
            for rest in biforests(n - k):
                out.append([t] + rest)
    return out


def bi_order(t):
    return 1 + sum(bi_order(u) for u in t[1])


def bi_gamma(t):
    g = bi_order(t)
    for u in t[1]:
        g *= bi_gamma(u)
    return g


def bi_name(t):
    col, ch = t
    return col + ("" if not ch else "[" + ",".join(bi_name(u) for u in ch) + "]")


def bi_phi_vec(K, AA, t):
    s = len(AA["E"])
    v = [K.c(1)] * s
    for u in t[1]:
        w = bi_phi_vec(K, AA, u)
        Au = AA[u[0]]
        aw = [sum_k(K, [K.mul(Au[i][j], w[j]) for j in range(s)]) for i in range(s)]
        v = [K.mul(v[i], aw[i]) for i in range(s)]
    return v


def imex_report(K, AE, bE, AI, bI, pmax):
    AA = {"E": AE, "I": AI}
    BB = {"E": bE, "I": bI}
    for n in range(1, pmax + 1):
        bad = []
        for t in bitrees_of(n):
            ph = sum_k(K, [K.mul(bi, x) for bi, x in zip(BB[t[0]], bi_phi_vec(K, AA, t))])
            res = K.sub(ph, K.c(F(1, bi_gamma(t))))
            if not K.iszero(res):
                bad.append((bi_name(t), ph, F(1, bi_gamma(t)), res))
        if bad:
            return n - 1, bad, len(bitrees_of(n))
    return pmax, [], 0


def rowsums(K, A):
    return [sum_k(K, row) for row in A]


# ================================================================ printing
def print_order(K, A, b, pmax, show_all=True):
    p, bad, ntrees = order_report(K, A, b, pmax)
    if not bad:
        print(f"   order: every condition up to order {pmax} holds")
        return p, bad
    print(f"   order {p}; at order {p + 1}, {len(bad)} of {ntrees} conditions fail:")
    if show_all:
        for nm, ph, g, res in bad:
            print(f"      {nm}: Phi = {K.fmt(ph)}, 1/gamma = {g}, residual = {K.fmt(res)}")
    return p, bad


def print_stab(K, P, Q, label="   "):
    s = stability(K, P, Q)
    print(f"{label}P = {fmtp(K, P)}  Q = {fmtp(K, Q)}  (deg P = {len(P) - 1}, deg Q = {len(Q) - 1})")
    ch = "zero entry" if s["ch"] is None else f"{s['ch']} sign changes"
    print(f"{label}Routh first column of Q(-z) = {fmtp(K, s['col'])} ({ch}); poles strictly in Re z > 0: {s['rh']}")
    if not s["rh"]:
        for k in range(0, -1001, -1):
            qk, qk1 = K.sign(peval(K, Q, K.c(k))), K.sign(peval(K, Q, K.c(k - 1)))
            if qk == 0:
                print(f"{label}real zero of Q in Re z < 0: Q({k}) = 0")
                break
            if qk1 != 0 and qk1 != qk:
                print(f"{label}real zero of Q in Re z < 0: Q changes sign on [{k - 1}, {k}]")
                break
    nodd = "" if s["nodd"] is None else f" (Sturm: {s['nodd']} odd-multiplicity roots of E in t > 0)"
    print(f"{label}E(t) = {fmtp(K, s['E'])}; E >= 0 on t >= 0: {s['ax']}{nodd}")
    ri = "infinity (deg P > deg Q)" if s["ri"] is None else K.fmt(s["ri"])
    print(f"{label}R(infinity) = {ri}")
    print(f"{label}A-stable: {s['a_name']}; L-stable: {s['l_name']}")
    return s


def analyse(K, A, b, pmax, label, show_order=True):
    """Prints order, stability (reduced reading = the rule; both readings when gcd(P, Q) is not constant), stiff
    accuracy. Returns the reduced-reading stability dict."""
    print(f"== {label}")
    if show_order:
        print_order(K, A, b, pmax)
    P, Q = stability_polys(K, A, b)
    G = pgcd(K, P, Q)
    if len(G) > 1:
        G = [K.div(c, G[0]) for c in G]          # G(0) = 1 (Q(0) = 1), so the reduced P, Q keep P(0) = Q(0) = 1
        print(f"   gcd(P, Q) = {fmtp(K, G)} (normalised to constant term 1, NONCONSTANT: a cancelled factor;"
              " both readings follow)")
        print("   unreduced reading:")
        su = print_stab(K, P, Q, "      ")
        Pr, Qr = pdivexact(K, P, G), pdivexact(K, Q, G)
        print("   reduced reading (the rule):")
        s = print_stab(K, Pr, Qr, "      ")
        NONCONSTANT_GCD.append((label.split()[0], (su["a_name"], su["l_name"]) != (s["a_name"], s["l_name"])))
    else:
        print("   gcd(P, Q) = 1")
        s = print_stab(K, P, Q)
    stiff = all(K.iszero(K.sub(x, y)) for x, y in zip(A[-1], b))
    print(f"   stiffly accurate: {'yes' if stiff else 'no'}")
    return s


NONCONSTANT_GCD = []   # (label, readings differ) for every analysed table whose gcd(P, Q) is not constant


def Mq(rows):
    return [[QQ.c(x) for x in r] for r in rows]


def Vq(v):
    return [QQ.c(x) for x in v]


# ================================================================ the ladder tables
K3 = Field([-3, 0, 1], F(17, 10), F(9, 5), "r3")
K15 = Field([-15, 0, 1], F(387, 100), F(97, 25), "r15")
K6 = Field([-6, 0, 1], F(61, 25), F(49, 20), "r6")
Kg = Field([1, -4, 2], F(29, 100), F(3, 10), "g2")
Kc = Field([-1, 9, -18, 6], F(43, 100), F(11, 25), "g3")


def build():
    T = {}
    T["BE"] = (QQ, Mq([[1]]), Vq([1]))
    T["IM"] = (QQ, Mq([[F(1, 2)]]), Vq([1]))
    T["TR"] = (QQ, Mq([[0, 0], [F(1, 2), F(1, 2)]]), Vq([F(1, 2), F(1, 2)]))
    r3 = K3.gen()
    s36 = K3.mul(r3, K3.c(F(1, 6)))
    T["G2"] = (K3, [[K3.c(F(1, 4)), K3.sub(K3.c(F(1, 4)), s36)], [K3.add(K3.c(F(1, 4)), s36), K3.c(F(1, 4))]],
               [K3.c(F(1, 2))] * 2)
    r15 = K15.gen()
    c, s15 = K15.c, (lambda q: K15.mul(r15, K15.c(q)))
    T["G3"] = (K15, [[c(F(5, 36)), K15.sub(c(F(2, 9)), s15(F(1, 15))), K15.sub(c(F(5, 36)), s15(F(1, 30)))],
                     [K15.add(c(F(5, 36)), s15(F(1, 24))), c(F(2, 9)), K15.sub(c(F(5, 36)), s15(F(1, 24)))],
                     [K15.add(c(F(5, 36)), s15(F(1, 30))), K15.add(c(F(2, 9)), s15(F(1, 15))), c(F(5, 36))]],
               [c(F(5, 18)), c(F(4, 9)), c(F(5, 18))])
    T["R2"] = (QQ, Mq([[F(5, 12), F(-1, 12)], [F(3, 4), F(1, 4)]]), Vq([F(3, 4), F(1, 4)]))
    r6 = K6.gen()

    def a6(p, q, d):
        return K6.add(K6.c(F(p, d)), K6.mul(r6, K6.c(F(q, d))))
    T["R3"] = (K6, [[a6(88, -7, 360), a6(296, -169, 1800), a6(-2, 3, 225)],
                    [a6(296, 169, 1800), a6(88, 7, 360), a6(-2, -3, 225)],
                    [a6(16, -1, 36), a6(16, 1, 36), K6.c(F(1, 9))]],
               [a6(16, -1, 36), a6(16, 1, 36), K6.c(F(1, 9))])
    g = Kg.gen()
    one = Kg.c(1)
    T["SD2"] = (Kg, [[g, Kg.c(0)], [Kg.sub(one, g), g]], [Kg.sub(one, g), g])
    gc = Kc.gen()
    gc2 = Kc.mul(gc, gc)
    b1 = Kc.mul(Kc.c(F(-1, 4)), Kc.add(Kc.sub(Kc.mul(Kc.c(6), gc2), Kc.mul(Kc.c(16), gc)), Kc.c(1)))
    b2 = Kc.mul(Kc.c(F(1, 4)), Kc.add(Kc.sub(Kc.mul(Kc.c(6), gc2), Kc.mul(Kc.c(20), gc)), Kc.c(5)))
    T["SD3"] = (Kc, [[gc, Kc.c(0), Kc.c(0)], [Kc.mul(Kc.c(F(1, 2)), Kc.sub(Kc.c(1), gc)), gc, Kc.c(0)], [b1, b2, gc]],
                [b1, b2, gc])
    z = Kg.c(0)
    d = Kg.sub(one, Kg.div(one, Kg.mul(Kg.c(2), g)))
    T["ARS222_I"] = (Kg, [[z, z, z], [z, g, z], [z, Kg.sub(one, g), g]], [z, Kg.sub(one, g), g])
    T["ARS222_E"] = (Kg, [[z, z, z], [g, z, z], [d, Kg.sub(one, d), z]], [d, Kg.sub(one, d), z])
    T["ARS443_I"] = (QQ, Mq([[0, 0, 0, 0, 0], [0, F(1, 2), 0, 0, 0], [0, F(1, 6), F(1, 2), 0, 0],
                             [0, F(-1, 2), F(1, 2), F(1, 2), 0], [0, F(3, 2), F(-3, 2), F(1, 2), F(1, 2)]]),
                     Vq([0, F(3, 2), F(-3, 2), F(1, 2), F(1, 2)]))
    T["ARS443_E"] = (QQ, Mq([[0, 0, 0, 0, 0], [F(1, 2), 0, 0, 0, 0], [F(11, 18), F(1, 18), 0, 0, 0],
                             [F(5, 6), F(-5, 6), F(1, 2), 0, 0], [F(1, 4), F(7, 4), F(3, 4), F(-7, 4), 0]]),
                     Vq([F(1, 4), F(7, 4), F(3, 4), F(-7, 4), 0]))
    T["RK4"] = (QQ, Mq([[0, 0, 0, 0], [F(1, 2), 0, 0, 0], [0, F(1, 2), 0, 0], [0, 0, 1, 0]]),
                Vq([F(1, 6), F(1, 3), F(1, 3), F(1, 6)]))
    return T


def with_entry(K, A, i, j, value):
    B = [list(r) for r in A]
    B[i][j] = value
    return B


def print_imex(K, E, I, pmax, label):
    (_, AE, bE), (_, AI, bI) = E, I
    p, bad, ntrees = imex_report(K, AE, bE, AI, bI, pmax)
    if not bad:
        print(f"   {label}: IMEX order: every bicoloured condition up to order {pmax} holds")
    else:
        print(f"   {label}: IMEX order {p}; at order {p + 1}, {len(bad)} of {ntrees} bicoloured conditions fail:")
        for nm, ph, g, res in bad:
            print(f"      {nm}: Phi = {K.fmt(ph)}, 1/gamma = {g}, residual = {K.fmt(res)}")
    cE, cI = rowsums(K, AE), rowsums(K, AI)
    print(f"   {label}: c_E = {fmtp(K, cE)}  c_I = {fmtp(K, cI)}  c_E = c_I: {cE == cI}")
    return p, bad


# ================================================================ the pole-only search (edit 8)
SEARCH_TABLES = ["R2", "R3", "ARS443_I", "SD2"]
SEARCH_VALUES = [F(-1, 100), F(-1, 10), F(-1, 4), F(-1, 2), F(-1), F(-2)]
SEARCH_DELTAS = [F(1, 10), F(1, 2), F(1), F(2)]


def pole_only(K, A, b):
    """gcd(P, Q) = 1, Routh on Q(-z) regular with >= 1 sign change (a zero of Q in Re z < 0), E >= 0 on t >= 0."""
    P, Q = stability_polys(K, A, b)
    if len(pgcd(K, P, Q)) > 1:
        return False
    _, _, ch = routh(K, Q)
    if ch is None or ch == 0:
        return False
    return axis(K, E_of_t(K, P, Q))[0]


def search(T):
    tried, hits, first = 0, [], None
    for key in SEARCH_TABLES:
        K, A, b = T[key]
        s = len(A)
        cells = [(i, j) for i in range(s) for j in range(s) if i == j or not K.iszero(b[i])]
        for i, j in cells:
            vals = [K.c(v) for v in SEARCH_VALUES] + [K.sub(A[i][j], K.c(dl)) for dl in SEARCH_DELTAS]
            seen = []
            for v in vals:
                if v == A[i][j] or v in seen:
                    continue
                seen.append(v)
                tried += 1
                if pole_only(K, with_entry(K, A, i, j, v), b):
                    hits.append((key, i, j, v))
                    if first is None:
                        first = (tried, key, i, j, v)
    return tried, hits, first


# ================================================================ N7 field refusals
def sturm_count_rat(m, lo, hi):
    """Distinct real roots of m (rational, low->high) in (lo, hi] (Sturm)."""
    def trim(p):
        p = list(p)
        while len(p) > 1 and p[-1] == 0:
            p.pop()
        return p

    def rem(a, b):
        a = list(a)
        while len(a) >= len(b) and any(a):
            q = a[-1] / b[-1]
            sh = len(a) - len(b)
            for i, c in enumerate(b):
                a[i + sh] -= q * c
            a.pop()
        return trim(a) if a else [F(0)]
    p0 = [F(x) for x in m]
    seq = [p0, trim([k * c for k, c in enumerate(p0)][1:])]
    while True:
        r_ = rem(seq[-2], seq[-1])
        if len(r_) == 1 and r_[0] == 0:
            break
        seq.append([-x for x in r_])

    def ev(p, x):
        return sum(c * x ** k for k, c in enumerate(p))

    def changes(x):
        s = [v for v in (ev(p, x) for p in seq) if v != 0]
        return sum(1 for u, w in zip(s, s[1:]) if (u > 0) != (w > 0))
    return changes(F(lo)) - changes(F(hi))


def rational_roots(m):
    m = [F(x) for x in m]
    a0, an = int(m[0]), int(m[-1])

    def divs(n):
        return [d for d in range(1, abs(n) + 1) if n % d == 0] if n else [0]
    out = set()
    for p in divs(a0):
        for q in divs(an):
            for s in (1, -1):
                x = F(s * p, q)
                if sum(c * x ** k for k, c in enumerate(m)) == 0:
                    out.add(x)
    return sorted(out)


def polystr(m):
    terms = []
    for k in range(len(m) - 1, -1, -1):
        c = m[k]
        if c == 0:
            continue
        mono = "" if k == 0 else ("x" if k == 1 else f"x^{k}")
        if k and abs(c) == 1:
            t = mono
        else:
            t = f"{abs(c)}{mono}"
        terms.append(("-" if c < 0 else "+", t))
    s = ("-" if terms[0][0] == "-" else "") + terms[0][1]
    for sg, t in terms[1:]:
        s += f" {sg} {t}"
    return s


def n7_reason(m, lo, hi):
    deg = len(m) - 1
    if deg > 3:
        return f"refused: degree {deg} > 3"
    if rational_roots(m):
        return "refused: m reducible (rational root " + ", ".join(str(x) for x in rational_roots(m)) + ")"
    n = sturm_count_rat(m, lo, hi)
    if n != 1:
        return f"refused: interval does not isolate exactly one root (Sturm count {n})"
    return "accepted"


# ================================================================ main
def main():
    T = build()
    print("Exact expected values of the IMEX stage-1 ladder (oracle; no physverify import).")
    print("trees by order 1..6:", [len(trees_of(n)) for n in range(1, 7)])
    print("bicoloured trees by order 1..4:", [len(bitrees_of(n)) for n in range(1, 5)])
    print("constants: irreducible m (no rational root, degree <= 3) and one sign change on the interval:")
    for nm, m, lo, hi in [("g2", [1, -4, 2], F(29, 100), F(3, 10)), ("g3", [-1, 9, -18, 6], F(43, 100), F(11, 25)),
                          ("r3", [-3, 0, 1], F(17, 10), F(9, 5)), ("r15", [-15, 0, 1], F(387, 100), F(97, 25)),
                          ("r6", [-6, 0, 1], F(61, 25), F(49, 20))]:
        print(f"   {nm}: m = {polystr(m)} on [{lo}, {hi}]: {n7_reason(m, lo, hi)}")

    gq, gc = Kg.gen(), Kc.gen()
    one = Kg.c(1)
    _, SD3A, _ = T["SD3"]
    print("approximations (root refined to width 2^-70):")
    print(f"   g2 ~ {Kg.approx(gq):.12f}; d = 1 - 1/(2 g2) = {Kg.fmt(Kg.sub(one, Kg.div(one, Kg.mul(Kg.c(2), gq))))}"
          f" ~ {Kg.approx(Kg.sub(one, Kg.div(one, Kg.mul(Kg.c(2), gq)))):.10f}")
    print(f"   SD2 E t^2 coefficient 6 g2 - 7/4 ~ {Kg.approx(Kg.sub(Kg.mul(Kg.c(6), gq), Kg.c(F(7, 4)))):.10f}")
    print(f"   g3 ~ {Kc.approx(gc):.17f}; SD3 b1 ~ {Kc.approx(SD3A[2][0]):.10f}, b2 ~ {Kc.approx(SD3A[2][1]):.10f}")
    P3, Q3 = stability_polys(Kc, SD3A, T["SD3"][2])
    E3 = E_of_t(Kc, P3, Q3)
    print(f"   SD3 E ~ {Kc.approx(E3[2]):.10f} t^2 + {Kc.approx(E3[3]):.10f} t^3")

    print("\n######## (d)/(e) POSITIVES")
    pmax = {"G3": 7}
    for key in ["BE", "IM", "TR", "G2", "G3", "R2", "R3", "SD2", "SD3", "ARS222_I", "ARS222_E", "ARS443_I",
                "ARS443_E"]:
        K, A, b = T[key]
        analyse(K, A, b, pmax.get(key, 6), key)
    print_imex(Kg, T["ARS222_E"], T["ARS222_I"], 4, "ARS222 pair")
    print_imex(QQ, T["ARS443_E"], T["ARS443_I"], 4, "ARS443 pair")
    print("self-consistency (A_E = A_I, b_E = b_I): bicoloured order vs single-table order, to 4:")
    for key in ["R2", "ARS443_I"]:
        K, A, b = T[key]
        print(f"   {key}: {imex_report(K, A, b, A, b, 4)[0]} vs {order_report(K, A, b, 4)[0]}")

    print("\n######## (f) NEGATIVES")
    K, A, b = T["RK4"]
    s = analyse(K, A, b, 6, "N1 explicit RK4")
    print(f"   N1: E(9) = {K.fmt(peval(K, s['E'], K.c(9)))}")
    print("N2/N3/N4/N5: R(infinity) and order failures are in the positives' blocks above (TR, IM, G2, G3; BE, TR,"
          " R2, G2, SD2, SD3, ARS443_I, ARS222 pair).")
    print("N7 field refusals:")
    for tag, m, lo, hi in [("a", [-4, 0, 1], F(19, 10), F(21, 10)), ("b", [-2, 0, 1], F(3, 2), F(2)),
                           ("c", [-2, 0, 1], F(-2), F(2)), ("d", [-2, 0, 0, 0, 0, 1], F(1), F(3, 2))]:
        mlo = sum(F(c) * lo ** k for k, c in enumerate(m))
        mhi = sum(F(c) * hi ** k for k, c in enumerate(m))
        print(f"   N7{tag}: m = {polystr(m)} on [{lo}, {hi}]: degree {len(m) - 1}, rational roots "
              f"{[str(x) for x in rational_roots(m)]}, Sturm count {sturm_count_rat(m, lo, hi)}, m(lo) = {mlo}, "
              f"m(hi) = {mhi} -> {n7_reason(m, lo, hi)}")

    print("\n######## (g) MUTANTS and (h) CONTROLS")
    h = F(1, 100)
    K, A, b = T["ARS443_I"]
    analyse(K, with_entry(K, A, 2, 1, K.c(F(1, 6) + h)), b, 4, "M1 ARS443 implicit A_I[3][2] 1/6 -> 103/600")
    K, A, b = T["R2"]
    analyse(K, with_entry(K, A, 1, 0, K.c(F(19, 25))), b, 4, "M2 R2 A[2][1] 3/4 -> 19/25")
    K, A, b = T["ARS443_I"]
    analyse(K, with_entry(K, A, 4, 1, K.c(F(151, 100))), b, 4, "M3 ARS443 implicit A_I[5][2] 3/2 -> 151/100")

    tried, hits, first = search(T)
    print(f"M4 SEARCH (pole-only: gcd(P, Q) = 1, a zero of Q in Re z < 0 by a regular Routh array of Q(-z) with a sign"
          f" change, E >= 0 on t >= 0 by Sturm): tables {', '.join(SEARCH_TABLES)}; cells: each diagonal entry and"
          f" each entry of a row with b_i != 0, row-major; values {', '.join(str(v) for v in SEARCH_VALUES)}, then"
          f" original - delta for delta in {', '.join(str(v) for v in SEARCH_DELTAS)} (values equal to the original"
          f" or repeated are skipped)")
    print(f"   candidates tried: {tried}; pole-only: {len(hits)}")
    for key, i, j, v in hits:
        print(f"      pole-only: {key} A[{i + 1}][{j + 1}] -> {T[key][0].fmt(v)}")
    if first:
        n, key, i, j, v = first
        K, A, b = T[key]
        print(f"   first hit: candidate {n}, {key} A[{i + 1}][{j + 1}]: {K.fmt(A[i][j])} -> {K.fmt(v)}")
        analyse(K, with_entry(K, A, i, j, v), b, 6, f"M4 {key} A[{i + 1}][{j + 1}] {K.fmt(A[i][j])} -> {K.fmt(v)}")
    else:
        print("   no pole-only candidate in the range")
    analyse(QQ, Mq([[F(-1, 100)]]), Vq([1]), 4, "M4b BE A[1][1] 1 -> -1/100")

    analyse(QQ, Mq([[F(49, 100)]]), Vq([1]), 4, "M5 IM A[1][1] 1/2 -> 49/100")
    K, A, b = T["G2"]
    analyse(K, with_entry(K, A, 0, 0, K.c(F(6, 25))), b, 6, "M6 G2 A[1][1] 1/4 -> 6/25")
    K, A, b = T["SD3"]
    s = analyse(K, with_entry(K, A, 1, 0, K.add(A[1][0], K.c(h))), b, 4, "M7 SD3 A[2][1] (1 - g3)/2 -> + 1/100")
    print(f"   M7: t coefficient of E = {K.fmt(s['E'][1])} ~ {K.approx(s['E'][1]):.10f}; b2/100 = {K.fmt(K.mul(b[1], K.c(h)))}"
          f" ~ {K.approx(K.mul(b[1], K.c(h))):.10f}")

    KE, AE, bE = T["ARS222_E"]
    AE8 = with_entry(KE, AE, 2, 0, KE.add(AE[2][0], KE.c(h)))
    print("== M8 ARS222 A_E[3][1] d -> d + 1/100")
    print_order(KE, AE8, bE, 4)
    print_imex(KE, (KE, AE8, bE), T["ARS222_I"], 4, "M8")
    KE, AE, bE = T["ARS443_E"]
    AE9 = with_entry(KE, AE, 1, 0, KE.c(F(51, 100)))
    print("== M9 ARS443 A_E[2][1] 1/2 -> 51/100")
    print_order(KE, AE9, bE, 4)
    print_imex(KE, (KE, AE9, bE), T["ARS443_I"], 4, "M9")
    AE10 = with_entry(KE, AE, 4, 0, KE.c(F(13, 50)))
    print("== M10 ARS443 A_E[5][1] 1/4 -> 13/50")
    print_order(KE, AE10, bE, 4)
    print_imex(KE, (KE, AE10, bE), T["ARS443_I"], 4, "M10")

    eps = F(1, 2 ** 60)
    K, A, b = T["R2"]
    A11 = with_entry(K, A, 1, 0, K.c(F(3, 4) + eps))
    analyse(K, A11, b, 4, "M11 R2 A[2][1] 3/4 -> 3/4 + 2^-60")
    print(f"   M11: 2^-60 = {eps}; [t] residual = b_2 * 2^-60 = {F(1, 4) * eps}; R(infinity) = 4/(2^61 + 1) ="
          f" {F(4, 2 ** 61 + 1)}")

    analyse(QQ, Mq([[F(51, 100)]]), Vq([1]), 4, "C1 IM A[1][1] 1/2 -> 51/100")
    K, A, b = T["G2"]
    analyse(K, with_entry(K, A, 0, 0, K.c(F(13, 50))), b, 6, "C2 G2 A[1][1] 1/4 -> 13/50")
    analyse(QQ, Mq([[F(1, 2), F(-1, 2)], [1, F(-1, 2)]]), Vq([F(1, 2), F(1, 2)]), 4, "C3 pole on the axis")
    K, A, b = T["ARS443_I"]
    analyse(K, with_entry(K, A, 0, 0, K.c(F(-1, 100))), b, 4, "C4 cancelled factor: ARS443 implicit A_I[1][1] 0 -> -1/100")

    print("\nreadings: tables whose gcd(P, Q) is not constant print both readings above; the reduced one is the rule.")
    print("   tables with a nonconstant gcd(P, Q): " + ", ".join(nm for nm, _ in NONCONSTANT_GCD))
    print("   tables whose stability verdicts differ between the readings: "
          + ", ".join(nm for nm, d in NONCONSTANT_GCD if d))


if __name__ == "__main__":
    main()
