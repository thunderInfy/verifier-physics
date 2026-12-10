"""Independent re-check of stage 4 reader certificates (prereg EC s4, N2 last bullet and N5).

Reads only the certificate (a JSON object). Shares NO code with the reader: it imports nothing from ec_poly (the
reader's simplifier), ec_reader, ec_check, ec_interval or ec_jl, and no CAS; a test inspects the imports. Python's
fractions.Fraction is the only arithmetic it borrows.

Its own pieces, written differently from the reader's on purpose:
* polynomials keyed by monomials of (atom, doubled exponent) pairs; rational functions as ONE numerator / ONE
  denominator polynomial pair (no factor lists, no exact division); a denominator that is a single term in positive
  atoms is folded into the numerator as negative exponents;
* its own reading of `ln` (a positive rational times a product of powers of positive atoms and of gamma = G + 1,
  found by synthetic division by G + 1), of `sqrt`, and of ln_mean / inv_ln_mean (N4; the extension value when the
  two arguments are formally equal, by cross-multiplication);
* its own conserved variables, physical flux, entropy variables and potential (M3), and its own check that the
  certificate's inputs are those conserved expressions (u_rr = u_L in a consistency reading);
* for witnesses, its own fixed-point interval arithmetic (integers scaled by 2^-K, outward rounding) and its own ln
  enclosure (x = 2^k y, y in [1, 2), ln y = 2 atanh((y - 1)/(y + 1)) with the geometric tail bound).

recheck(cert) -> {"ok": bool, "why": str, ...}. VERIFIED: every consistency and Tadmor residual of every recorded
reading expands to the zero numerator here. REFUTED: the witness point is in the domain and the named residual's
enclosure, computed here, excludes 0.
"""
from __future__ import annotations

import time
from fractions import Fraction

# ------------------------------------------------------------------------------------------------ polynomials


def _positive(a):
    return a.split("_")[0] in ("rho", "p", "h") or a in ("G", "g") or a.startswith("R:")


def _mono_times(m1, m2):
    if not m1:
        return m2, Fraction(1)
    if not m2:
        return m1, Fraction(1)
    acc = dict(m1)
    for a, e in m2:
        acc[a] = acc.get(a, 0) + e
    coef = Fraction(1)
    out = []
    for a in sorted(acc):
        e = acc[a]
        if a.startswith("R:"):           # R:q stands for q^(1/2); doubled exponent e
            whole, e = divmod(e, 2)
            coef *= Fraction(a[2:]) ** whole
        if e:
            out.append((a, e))
    return tuple(out), coef


def _p_add(p, q, sign=1):
    out = dict(p)
    for m, c in q.items():
        v = out.get(m, 0) + sign * c
        if v == 0:
            out.pop(m, None)
        else:
            out[m] = v
    return out


def _p_mul(p, q):
    out = {}
    for m1, c1 in p.items():
        for m2, c2 in q.items():
            m, k = _mono_times(m1, m2)
            v = out.get(m, 0) + c1 * c2 * k
            if v == 0:
                out.pop(m, None)
            else:
                out[m] = v
    _clock()
    return out


def _p_const(c):
    if c == 0:
        return {}
    return {(): Fraction(c)}


def _p_atom(a, twice=2):
    return {((a, twice),): Fraction(1)}


ONE = {(): Fraction(1)}


class RFn:
    """A rational function n / d (both polynomials)."""
    __slots__ = ("n", "d")

    def __init__(self, n, d=None):
        n, d = n, (d if d is not None else ONE)
        if len(d) == 1:
            (m, c), = d.items()
            if all(_positive(a) for a, _ in m):
                inv = tuple((a, -e) for a, e in m)
                nn = {}
                for mm, cc in n.items():
                    k, f = _mono_times(mm, inv)
                    nn[k] = nn.get(k, 0) + cc * f / c
                n, d = {k: v for k, v in nn.items() if v}, ONE
        self.n, self.d = n, d

    def __add__(self, o):
        if self.d == o.d:
            return RFn(_p_add(self.n, o.n), self.d)
        return RFn(_p_add(_p_mul(self.n, o.d), _p_mul(o.n, self.d)), _p_mul(self.d, o.d))

    def __sub__(self, o):
        if self.d == o.d:
            return RFn(_p_add(self.n, o.n, -1), self.d)
        return RFn(_p_add(_p_mul(self.n, o.d), _p_mul(o.n, self.d), -1), _p_mul(self.d, o.d))

    def __mul__(self, o):
        if self.d == o.n and self.d != ONE:
            return RFn(self.n, o.d)
        if o.d == self.n and o.d != ONE:
            return RFn(o.n, self.d)
        return RFn(_p_mul(self.n, o.n), _p_mul(self.d, o.d))

    def recip(self):
        if not self.n:
            raise ZeroDivisionError
        return RFn(self.d, self.n)

    def zero(self):
        return not self.n


def _same(x: RFn, y: RFn):
    return not _p_add(_p_mul(x.n, y.d), _p_mul(y.n, x.d), -1)


def _const(c):
    return RFn(_p_const(c))


def _atom(a):
    return RFn(_p_atom(a))


# ------------------------------------------------------------------------------------------------ ln, sqrt

def _gamma_divide(p):
    """(q, j) with p = (G + 1)^j q, j maximal; synthetic division in G (doubled exponents, even only)."""
    j = 0
    while True:
        by_deg = {}
        for m, c in p.items():
            dg = dict(m).get("G", 0)
            if dg % 2:
                return p, j
            rest = tuple((a, e) for a, e in m if a != "G")
            by_deg.setdefault(dg // 2, {})[rest] = c
        lo, hi = min(by_deg), max(by_deg)
        if hi == lo:
            return p, j
        # coefficients a_hi..a_lo (polys); quotient q_{k-1} = a_k - q_k (division by G + 1, root G = -1)
        q = {}
        carry = {}
        for k in range(hi, lo, -1):
            a_k = by_deg.get(k, {})
            qk = _p_add(a_k, carry, -1)
            q[k - 1] = qk
            carry = qk
        rem = _p_add(by_deg.get(lo, {}), carry, -1)
        if rem:
            return p, j
        newp = {}
        for k, poly in q.items():
            for rest, c in poly.items():
                m = tuple(sorted(rest + ((("G", 2 * k),) if k else ())))
                newp[m] = newp.get(m, 0) + c
        p = {m: c for m, c in newp.items() if c}
        j += 1


def _monomial_parts(x: RFn):
    """(c, [(atom, doubled exponent)], j) with x = c * prod * gamma^j, or None."""
    n, jn = _gamma_divide(x.n)
    d, jd = _gamma_divide(x.d)
    if len(n) != 1 or len(d) != 1:
        return None
    (mn, cn), = n.items()
    (md, cd), = d.items()
    c = cn / cd
    if c <= 0:
        return None
    acc = dict(mn)
    for a, e in md:
        acc[a] = acc.get(a, 0) - e
    parts = [(a, e) for a, e in sorted(acc.items()) if e]
    if not all(_positive(a) for a, _ in parts):
        return None
    return c, parts, jn - jd


def _ln(x: RFn):
    mp = _monomial_parts(x)
    if mp is None:
        raise _Fail("ln argument is not a monomial (re-check)")
    c, parts, j = mp
    r = _const(0)
    if c != 1:
        r = r + _atom(f"Lc:{c}")
    for a, e in parts:              # a^(e/2); R:q is the rational q itself carrying a half power
        name = f"Lc:{a[2:]}" if a.startswith("R:") else f"L:{a}"
        r = r + _const(Fraction(e, 2)) * _atom(name)
    if j:
        r = r + _const(j) * _atom("L:gamma")
    return r


def _sqrt(x: RFn):
    from math import isqrt
    mp = _monomial_parts(x)
    if mp is None or mp[2] % 2:
        raise _Fail("sqrt argument is not a monomial (re-check)")
    c, parts, j = mp
    a, b = c.numerator, c.denominator
    if isqrt(a) ** 2 == a and isqrt(b) ** 2 == b:
        r = _const(Fraction(isqrt(a), isqrt(b)))
    else:
        r = RFn({((f"R:{c}", 1),): Fraction(1)})
    for at, e in parts:             # sqrt(at^(e/2)) = at^(e/4): doubled exponent e/2
        if e % 2:
            raise _Fail("quarter power (re-check)")
        r = r * RFn({((at, e // 2),): Fraction(1)})
    g = RFn({(("G", 2),): Fraction(1), (): Fraction(1)})
    for _ in range(abs(j) // 2):
        r = r * g if j > 0 else r * g.recip()
    return r


class _Fail(Exception):
    pass


_DEADLINE = [None]


def _clock():
    if _DEADLINE[0] is not None and time.monotonic() > _DEADLINE[0]:
        raise _Timeout()


class _Timeout(Exception):
    pass


# ------------------------------------------------------------------------------------------------ expand the trace

def _expand(nodes, wanted):
    vals = {}
    top = max(wanted)
    for i in range(top + 1):
        n = nodes[i]
        op = n[0]
        if op == "atom":
            v = _atom(n[1])
        elif op == "const":
            v = _const(Fraction(n[1]))
        elif op == "add":
            v = vals[n[1]] + vals[n[2]]
        elif op == "sub":
            v = vals[n[1]] - vals[n[2]]
        elif op == "neg":
            v = _const(0) - vals[n[1]]
        elif op == "mul":
            v = vals[n[1]] * vals[n[2]]
        elif op == "div":
            v = vals[n[1]] * vals[n[2]].recip()
        elif op == "pow":
            base, k = vals[n[1]], n[2]
            v = _const(1)
            for _ in range(abs(k)):
                v = v * base
            if k < 0:
                v = v.recip()
        elif op == "ln":
            v = _ln(vals[n[1]])
        elif op == "sqrt":
            v = _sqrt(vals[n[1]])
        elif op in ("ln_mean", "inv_ln_mean"):
            x, y = vals[n[1]], vals[n[2]]
            if _same(x, y):
                v = x if op == "ln_mean" else x.recip()
            else:
                q = (x - y) * (_ln(x) - _ln(y)).recip()
                v = q if op == "ln_mean" else q.recip()
        else:
            raise _Fail(f"trace operation {op!r} in a certificate (re-check)")
        vals[i] = v
        _clock()
    return vals


# ------------------------------------------------------------------------------------------------ M3, our own

_SYSTEMS = {"euler1d": ("euler", 1), "euler2d": ("euler", 2), "euler3d": ("euler", 3), "swe1d": ("swe", 1),
            "swe2d": ("swe", 2), "burgers": ("burgers", 1), "advection": ("advection", 1)}


def _prims(kind, d, s):
    if kind == "euler":
        return {"rho": _atom(f"rho_{s}"), "w": [_atom(f"w{i}_{s}") for i in range(1, d + 1)], "p": _atom(f"p_{s}")}
    if kind == "swe":
        return {"h": _atom(f"h_{s}"), "w": [_atom(f"w{i}_{s}") for i in range(1, d + 1)]}
    return {"u": _atom(f"u_{s}")}


def _sum(xs):
    r = _const(0)
    for x in xs:
        r = r + x
    return r


def _cons(kind, P):
    if kind == "euler":
        rho, w, p = P["rho"], P["w"], P["p"]
        energy = p * _atom("G").recip() + _const(Fraction(1, 2)) * rho * _sum([x * x for x in w])
        return [rho] + [rho * x for x in w] + [energy]
    if kind == "swe":
        return [P["h"]] + [P["h"] * x for x in P["w"]]
    return [P["u"]]


def _flux(kind, P, n):
    if kind == "euler":
        rho, w, p = P["rho"], P["w"], P["p"]
        un = _sum([a * b for a, b in zip(w, n)])
        energy = p * _atom("G").recip() + _const(Fraction(1, 2)) * rho * _sum([x * x for x in w])
        return [rho * un] + [rho * x * un + p * nn for x, nn in zip(w, n)] + [(energy + p) * un]
    if kind == "swe":
        h, w = P["h"], P["w"]
        un = _sum([a * b for a, b in zip(w, n)])
        return [h * un] + [h * x * un + _const(Fraction(1, 2)) * _atom("g") * h * h * nn for x, nn in zip(w, n)]
    if kind == "burgers":
        return [_const(Fraction(1, 2)) * P["u"] * P["u"] * n[0]]
    return [_atom("a") * P["u"] * n[0]]


def _entropy_vars(kind, P):
    if kind == "euler":
        rho, w, p = P["rho"], P["w"], P["p"]
        gam = _atom("G") + _const(1)
        s = _ln(p) - gam * _ln(rho)
        first = (gam - s) * _atom("G").recip() - rho * _sum([x * x for x in w]) * (_const(2) * p).recip()
        return [first] + [rho * x * p.recip() for x in w] + [_const(0) - rho * p.recip()]
    if kind == "swe":
        return [_atom("g") * P["h"] - _const(Fraction(1, 2)) * _sum([x * x for x in P["w"]])] + list(P["w"])
    return [P["u"]]


def _psi(kind, P, n):
    if kind == "euler":
        return P["rho"] * _sum([a * b for a, b in zip(P["w"], n)])
    if kind == "swe":
        return _const(Fraction(1, 2)) * _atom("g") * P["h"] * P["h"] * _sum([a * b for a, b in zip(P["w"], n)])
    if kind == "burgers":
        return _const(Fraction(1, 6)) * P["u"] * P["u"] * P["u"] * n[0]
    return _const(Fraction(1, 2)) * _atom("a") * P["u"] * P["u"] * n[0]


def _normal(rd, d, nodes):
    if rd["direction"] == "n":
        ids = rd["inputs"]["normal"]
        if ids is None or len(ids) != d:
            raise _Fail("normal inputs missing")
        for i, k in enumerate(ids, 1):
            if nodes[k] != ["atom", f"n{i}"]:
                raise _Fail("normal input is not the atom n%d" % i)
        return [_atom(f"n{i}") for i in range(1, d + 1)]
    o = rd["direction"]
    if not (isinstance(o, int) and 1 <= o <= d):
        raise _Fail("orientation out of range")
    return [_const(1 if i == o else 0) for i in range(1, d + 1)]


def _verify(cert):
    kind, d = _SYSTEMS[cert["key"]["system"]]
    nodes = cert["trace"]
    rds = cert["readings"]
    want = set()
    for rd in rds:
        want |= set(rd["outputs"]) | set(rd["inputs"]["u_ll"]) | set(rd["inputs"]["u_rr"])
    vals = _expand(nodes, sorted(want))
    PL, PR = _prims(kind, d, "L"), _prims(kind, d, "R")
    cL, cR = _cons(kind, PL), _cons(kind, PR)
    dirs_needed = set(range(1, d + 1)) if cert.get("direction") == "orientation" else {"n"}
    seen = {"consistency": set(), "tadmor": set()}
    for rd in rds:
        n = _normal(rd, d, nodes)
        uL = [vals[i] for i in rd["inputs"]["u_ll"]]
        uR = [vals[i] for i in rd["inputs"]["u_rr"]]
        F = [vals[i] for i in rd["outputs"]]
        if len(uL) != len(cL) or len(F) != len(cL):
            raise _Fail("input or output length")
        if not all(_same(a, b) for a, b in zip(uL, cL)):
            raise _Fail("u_ll inputs are not the conserved variables in L atoms")
        if rd["check"] == "consistency":
            if not all(_same(a, b) for a, b in zip(uR, cL)):
                raise _Fail("consistency reading: u_rr is not set to the L inputs")
            for k, (a, b) in enumerate(zip(F, _flux(kind, PL, n)), 1):
                if not (a - b).zero():
                    raise _Fail(f"consistency residual {k} nonzero, direction {rd['direction']}")
        elif rd["check"] == "tadmor":
            if not all(_same(a, b) for a, b in zip(uR, cR)):
                raise _Fail("u_rr inputs are not the conserved variables in R atoms")
            vL, vR = _entropy_vars(kind, PL), _entropy_vars(kind, PR)
            res = _sum([(b - a) * f for a, b, f in zip(vL, vR, F)]) - (_psi(kind, PR, n) - _psi(kind, PL, n))
            if not res.zero():
                raise _Fail(f"Tadmor residual nonzero, direction {rd['direction']}")
        else:
            raise _Fail("unknown reading kind")
        seen[rd["check"]].add(rd["direction"])
    if seen["consistency"] != dirs_needed or seen["tadmor"] != dirs_needed:
        raise _Fail("not every direction has a consistency and a Tadmor reading")
    return {"ok": True, "why": "every residual expands to the zero numerator (re-check)"}


# ------------------------------------------------------------------------------------------------ fixed-point intervals

_K = 400
_ONE = 1 << _K


def _fdiv_floor(a, b):
    return a // b


def _fdiv_ceil(a, b):
    return -((-a) // b)


class _F:
    """Interval [lo, hi] * 2^-K with integer lo <= hi."""
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi):
        assert lo <= hi
        self.lo, self.hi = lo, hi

    @staticmethod
    def of(q: Fraction):
        q = Fraction(q)
        return _F(_fdiv_floor(q.numerator * _ONE, q.denominator), _fdiv_ceil(q.numerator * _ONE, q.denominator))

    def add(self, o):
        return _F(self.lo + o.lo, self.hi + o.hi)

    def sub(self, o):
        return _F(self.lo - o.hi, self.hi - o.lo)

    def mul(self, o):
        ps = [self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi]
        return _F(_fdiv_floor(min(ps), _ONE), _fdiv_ceil(max(ps), _ONE))

    def recip(self):
        if self.lo <= 0 <= self.hi:
            return None
        return _F(_fdiv_floor(_ONE * _ONE, self.hi), _fdiv_ceil(_ONE * _ONE, self.lo))

    def excludes_zero(self):
        return self.lo > 0 or self.hi < 0


def _atanh_fixed(num, den):
    """Enclosure of atanh(num/den), 0 <= num/den <= 1/3, as fixed-point integers."""
    if num == 0:
        return 0, 0
    t_lo = _fdiv_floor(num * _ONE, den)
    t_hi = _fdiv_ceil(num * _ONE, den)
    t2_lo = _fdiv_floor(t_lo * t_lo, _ONE)
    t2_hi = _fdiv_ceil(t_hi * t_hi, _ONE)
    p_lo, p_hi = t_lo, t_hi
    s_lo = s_hi = 0
    j = 0
    while True:
        s_lo += _fdiv_floor(p_lo, 2 * j + 1)
        s_hi += _fdiv_ceil(p_hi, 2 * j + 1)
        p_lo = _fdiv_floor(p_lo * t2_lo, _ONE)
        p_hi = _fdiv_ceil(p_hi * t2_hi, _ONE)
        j += 1
        # tail <= p / ((2j+1)(1 - t^2)) and 1 - t^2 >= 8/9 for t <= 1/3
        tail = _fdiv_ceil(p_hi * 9, (2 * j + 1) * 8)
        if tail * (1 << 240) <= _ONE:
            return s_lo - tail, s_hi + tail


def _ln_fixed(q: Fraction):
    """(lo, hi) fixed-point enclosure of ln q, q > 0 rational."""
    assert q > 0
    k = q.numerator.bit_length() - q.denominator.bit_length()
    y = q / (Fraction(2) ** k)
    if y < 1:
        y *= 2
        k -= 1
    if y >= 2:
        y /= 2
        k += 1
    assert 1 <= y < 2
    t = (y - 1) / (y + 1)
    a_lo, a_hi = _atanh_fixed(t.numerator, t.denominator)
    l_lo, l_hi = _atanh_fixed(1, 3)
    if k >= 0:
        lo, hi = 2 * a_lo + 2 * k * l_lo, 2 * a_hi + 2 * k * l_hi
    else:
        lo, hi = 2 * a_lo + 2 * k * l_hi, 2 * a_hi + 2 * k * l_lo
    assert (hi - lo) * (1 << 200) <= _ONE, "ln enclosure wider than 2^-200 (re-check)"
    return lo, hi


def _ln_iv(x: _F):
    if x.lo <= 0:
        return None
    lo, _ = _ln_fixed(Fraction(x.lo, _ONE))
    _, hi = _ln_fixed(Fraction(x.hi, _ONE))
    return _F(lo, hi)


def _sqrt_iv(x: _F):
    from math import isqrt
    if x.lo < 0:
        return None
    return _F(isqrt(x.lo * _ONE), isqrt(x.hi * _ONE) + 1)


def _evaluate(nodes, point, wanted, formal_equal=frozenset()):
    """Interval values of the trace at a point. formal_equal: indices of ln_mean / inv_ln_mean nodes whose two
    arguments expand to the same rational function (_expand, H3); they take the extension value, as in the reader.
    Changed in review round 2: before, only the same node or the same exact point took it, and the fixed-point
    division of formally equal arguments (rho vs 2 rho^2 / (2 rho)) left ln x - ln y containing 0, so 19 right
    REFUTEDs at consistency witnesses were reported as 're-check failed'."""
    vals = {}
    for i in range(max(wanted) + 1):
        n = nodes[i]
        op = n[0]
        v = None
        if op == "atom":
            v = _F.of(Fraction(point[n[1]])) if n[1] in point else None
        elif op == "const":
            v = _F.of(Fraction(n[1]))
        elif op in ("add", "sub", "mul", "div", "ln_mean", "inv_ln_mean"):
            a, b = vals[n[1]], vals[n[2]]
            if a is not None and b is not None:
                if op == "add":
                    v = a.add(b)
                elif op == "sub":
                    v = a.sub(b)
                elif op == "mul":
                    v = a.mul(b)
                elif op == "div":
                    r = b.recip()
                    v = None if r is None else a.mul(r)
                else:
                    if n[1] == n[2] or i in formal_equal or (a.lo == a.hi == b.lo == b.hi):
                        v = a if op == "ln_mean" else a.recip()
                    else:
                        la, lb = _ln_iv(a), _ln_iv(b)
                        if la is not None and lb is not None:
                            num, den = a.sub(b), la.sub(lb)
                            if op == "ln_mean":
                                r = den.recip()
                                v = None if r is None else num.mul(r)
                            else:
                                r = num.recip()
                                v = None if r is None else den.mul(r)
        elif op == "neg":
            a = vals[n[1]]
            v = None if a is None else _F(-a.hi, -a.lo)
        elif op == "pow":
            a, k = vals[n[1]], n[2]
            if a is not None:
                v = _F.of(Fraction(1))
                for _ in range(abs(k)):
                    v = v.mul(a)
                if k < 0:
                    v = v.recip()
        elif op == "ln":
            a = vals[n[1]]
            v = None if a is None else _ln_iv(a)
        elif op == "sqrt":
            a = vals[n[1]]
            v = None if a is None else _sqrt_iv(a)
        vals[i] = v
        _clock()
    return vals


def _fsum(xs):
    r = _F(0, 0)
    for x in xs:
        if x is None:
            return None
        r = r.add(x)
    return r


def _witness(cert):
    w = cert["witness"]
    kind, d = _SYSTEMS[cert["key"]["system"]]
    pt = {k: Fraction(v) for k, v in w["point"].items()}
    for k, v in pt.items():
        if _positive(k) and v <= 0:
            raise _Fail(f"witness outside the domain: {k} = {v}")
    if pt.get("G", Fraction(1)) != Fraction(w["gamma"]) - 1:
        raise _Fail("witness gamma and G disagree")
    if cert.get("direction") == "normal" and not any(pt.get(f"n{i}", 0) for i in range(1, d + 1)):
        raise _Fail("witness normal is zero")
    res = w["residual"]
    rd = [r for r in cert["readings"] if r["check"] == res["check"] and r["direction"] == res["direction"]]
    if len(rd) != 1:
        raise _Fail("witness reading not found")
    rd = rd[0]
    nodes = cert["trace"]
    want = sorted(set(rd["outputs"]) | set(rd["inputs"]["u_ll"]) | set(rd["inputs"]["u_rr"]))
    # inputs must be the conserved expressions (checked symbolically too)
    sym = _expand(nodes, want)
    feq = frozenset(i for i in range(max(want) + 1) if nodes[i][0] in ("ln_mean", "inv_ln_mean")
                    and _same(sym[nodes[i][1]], sym[nodes[i][2]]))
    vals = _evaluate(nodes, pt, want, feq)
    PL, PR = _prims(kind, d, "L"), _prims(kind, d, "R")
    cL = _cons(kind, PL)
    if not all(_same(sym[i], c) for i, c in zip(rd["inputs"]["u_ll"], cL)):
        raise _Fail("witness reading: u_ll is not the conserved variables")
    F = [vals[i] for i in rd["outputs"]]
    # a consistency witness names one component: only that one must be evaluable here; Tadmor needs them all
    used = [F[res["component"] - 1]] if res["check"] == "consistency" else F
    if any(f is None for f in used):
        raise _Fail("flux not evaluable at the witness (re-check)")
    sub = {k: v for k, v in pt.items()}

    def at(rf):    # evaluate one of our M3 rational functions at the point, as an interval
        num = _eval_poly(rf.n, sub)
        den = _eval_poly(rf.d, sub)
        r = den.recip()
        if r is None:
            raise _Fail("M3 expression not evaluable at the witness")
        return num.mul(r)

    if res["check"] == "consistency":
        if not all(_same(sym[i], c) for i, c in zip(rd["inputs"]["u_rr"], cL)):
            raise _Fail("consistency reading: u_rr is not the L inputs")
        n = [_atom(f"n{i}") for i in range(1, d + 1)] if rd["direction"] == "n" else \
            [_const(1 if i == rd["direction"] else 0) for i in range(1, d + 1)]
        f = _flux(kind, PL, n)
        k = res["component"]
        enc = F[k - 1].sub(at(f[k - 1]))
    else:
        cR = _cons(kind, PR)
        if not all(_same(sym[i], c) for i, c in zip(rd["inputs"]["u_rr"], cR)):
            raise _Fail("Tadmor reading: u_rr is not the conserved variables")
        n = [_atom(f"n{i}") for i in range(1, d + 1)] if rd["direction"] == "n" else \
            [_const(1 if i == rd["direction"] else 0) for i in range(1, d + 1)]
        vL, vR = _entropy_vars(kind, PL), _entropy_vars(kind, PR)
        terms = [at(b - a).mul(fk) for a, b, fk in zip(vL, vR, F)]
        enc = _fsum(terms).sub(at(_psi(kind, PR, n) - _psi(kind, PL, n)))
    if not enc.excludes_zero():
        raise _Fail("witness residual enclosure contains 0 (re-check)")
    return {"ok": True, "why": "witness residual excludes 0 (re-check)",
            "enclosure": [str(Fraction(enc.lo, _ONE)), str(Fraction(enc.hi, _ONE))]}


def _eval_poly(p, pt):
    """Interval value of one of our polynomials at a rational point; atoms L:x / Lc:q are logs."""
    total = _F(0, 0)
    for m, c in p.items():
        term = _F.of(c)
        for a, e in m:
            if a.startswith("L:"):
                base = _F.of(Fraction(1)).add(_F.of(pt["G"])) if a == "L:gamma" else None
                x = _ln_iv(base) if base is not None else _ln_iv(_F.of(pt[a[2:]]))
                for _ in range(e // 2):
                    term = term.mul(x)
            elif a.startswith("Lc:"):
                x = _ln_iv(_F.of(Fraction(a[3:])))
                for _ in range(e // 2):
                    term = term.mul(x)
            elif a.startswith("R:"):
                x = _sqrt_iv(_F.of(Fraction(a[2:])))
                for _ in range(e):
                    term = term.mul(x)
            else:
                v = _F.of(pt[a])
                if e % 2:
                    raise _Fail("half power of a state atom in a pair expression")
                k = e // 2
                for _ in range(abs(k)):
                    term = term.mul(v) if k > 0 else term.mul(v.recip())
        total = total.add(term)
    return total


def recheck(cert: dict, limit=600) -> dict:
    _DEADLINE[0] = time.monotonic() + limit
    try:
        v = cert.get("reader_verdict")
        if v == "VERIFIED":
            if any(n[0] == "opaque" for n in cert["trace"]):
                return {"ok": False, "why": "opaque node in a VERIFIED certificate"}
            return _verify(cert)
        if v == "REFUTED":
            if not cert.get("witness"):
                return {"ok": False, "why": "REFUTED without a witness"}
            return _witness(cert)
        return {"ok": False, "why": f"nothing to re-check for verdict {v}"}
    except _Fail as e:
        return {"ok": False, "why": str(e)}
    except _Timeout:
        return {"ok": False, "why": "time"}
    finally:
        _DEADLINE[0] = None
