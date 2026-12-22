#!/usr/bin/env python3
"""Bracket for the largest time step that keeps one component positive over one step.

REPAIRED COPY.  We repaired `check` after the blind run that produced the original program, and
after seeing counterexamples that the original `check` accepted.  This file is not a second attempt at
that run's success criteria; the original failed them on soundness.  The original is kept unchanged in
original/derive_bound.py, README.md lists every difference, and ARGUMENT.md gives the soundness
argument ("docstring, step N" in a comment below means step N there).

  derive_bound_repaired.py check PROBLEM CERTIFICATE

Exit codes of `check`:
  0  CHECK PASSED: both numbers are certified, and every divisor and radicand is positive on the
     declared domain
  1  CHECK FAILED: malformed input, or a proof in the certificate does not verify; nothing is claimed
  2  (never returned by check; argparse uses it for a wrong command line)
  3  (never returned by check; derive uses it for an unfinished slice)
  4  CHECK INCOMPLETE: the lower number is certified, there is no upper number
  5  CHECK INCOMPLETE: there is no lower number; the upper number is certified if one is printed
  6  conditional: domain regularity not shown: the lower number holds only under the printed condition;
     the upper number, if one is printed, is certified without it
"""
import sys, os, re, json, math, time, itertools, hashlib
from fractions import Fraction as Fr
from math import gcd, isqrt

sys.setrecursionlimit(20000)


class Unsupported(Exception):
    pass


class ZeroDenominator(Unsupported):
    pass


class Bad(Exception):
    """raised by check when a certificate does not verify"""


class NonIntegral(Bad):
    pass


# =====================================================================
# 1. Parser:  numbers, names, + - * / ^, parentheses, sqrt abs min max
# =====================================================================
_tok = re.compile(r'\s*(?:(\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)|([A-Za-z_]\w*)|(\*\*|[-+*/^(),<]))')


def parse(text):
    toks = []
    pos = 0
    text = text.rstrip()
    while pos < len(text):
        m = _tok.match(text, pos)
        if not m:
            raise Unsupported('cannot read expression at: ' + text[pos:pos + 20])
        pos = m.end()
        if m.group(1):
            toks.append(('n', Fr(m.group(1))))
        elif m.group(2):
            toks.append(('v', m.group(2)))
        else:
            toks.append(('o', '^' if m.group(3) == '**' else m.group(3)))
    toks.append(('end', None))
    p = [0]

    def peek():
        return toks[p[0]]

    def take(op=None):
        t = toks[p[0]]
        if op is not None and t != ('o', op):
            raise Unsupported('expected %s in expression' % op)
        p[0] += 1
        return t

    def esum():
        a = eprod()
        while peek() in (('o', '+'), ('o', '-')):
            o = take()[1]
            b = eprod()
            a = ('+', a, b) if o == '+' else ('+', a, ('neg', b))
        return a

    def eprod():
        a = eun()
        while peek() in (('o', '*'), ('o', '/')):
            o = take()[1]
            a = (o, a, eun())
        return a

    def eun():
        if peek() == ('o', '-'):
            take()
            return ('neg', eun())
        if peek() == ('o', '+'):
            take()
            return eun()
        return epow()

    def epow():
        a = atom()
        if peek() == ('o', '^'):
            take()
            e = eun()
            c = constval(e)
            if c is None or c.denominator not in (1, 2):
                raise Unsupported('exponent must be a constant integer or half-integer')
            if c.denominator == 1:
                return ('pow', a, int(c))
            return ('pow', ('sqrt', a), int(2 * c))
        return a

    def atom():
        t = take()
        if t[0] == 'n':
            return ('num', t[1])
        if t[0] == 'v':
            if t[1] in ('sqrt', 'abs', 'min', 'max') and peek() == ('o', '('):
                take('(')
                args = [esum()]
                while peek() == ('o', ','):
                    take()
                    args.append(esum())
                take(')')
                if t[1] in ('sqrt', 'abs'):
                    if len(args) != 1:
                        raise Unsupported(t[1] + ' takes one argument')
                    return (t[1], args[0])
                r = args[0]
                for a in args[1:]:
                    r = (t[1], r, a)
                return r
            return ('var', t[1])
        if t == ('o', '('):
            a = esum()
            take(')')
            return a
        raise Unsupported('unexpected token %r' % (t[1],))

    if any(t == ('o', '<') for t in toks):
        a = esum()
        take('<')
        b = esum()
        r = ('<', a, b)
    else:
        r = esum()
    if peek()[0] != 'end':
        raise Unsupported('trailing text in expression')
    return r


def constval(e):
    k = e[0]
    if k == 'num':
        return e[1]
    if k == 'neg':
        a = constval(e[1])
        return None if a is None else -a
    if k in '+*/' and len(e) == 3:
        a, b = constval(e[1]), constval(e[2])
        if a is None or b is None or (k == '/' and b == 0):
            return None
        return a + b if k == '+' else a * b if k == '*' else a / b
    if k == 'pow':
        a = constval(e[1])
        return None if a is None or (a == 0 and e[2] < 0) else a ** e[2]
    return None


def subst(e, m):
    if e[0] == 'var':
        return m.get(e[1], e)
    return tuple(subst(x, m) if isinstance(x, tuple) else x for x in e)


def names(e, out=None):
    out = set() if out is None else out
    if e[0] == 'var':
        out.add(e[1])
    for x in e[1:]:
        if isinstance(x, tuple):
            names(x, out)
    return out


def maxlist(e, s=1):
    """expressions whose maximum equals s*e  (purely syntactic, exact)"""
    k = e[0]
    if k == 'neg':
        return maxlist(e[1], -s)
    if k == '+':
        return [('+', a, b) for a in maxlist(e[1], s) for b in maxlist(e[2], s)]
    if k == 'abs' and s == 1:
        return maxlist(e[1], 1) + maxlist(e[1], -1)
    if (k == 'max' and s == 1) or (k == 'min' and s == -1):
        return maxlist(e[1], s) + maxlist(e[2], s)
    if k in '*/' and len(e) == 3:
        c = constval(e[2])
        if c:
            return [(k, a, ('num', abs(c))) for a in maxlist(e[1], s if c > 0 else -s)]
        c = constval(e[1])
        if c and k == '*':
            return [('*', ('num', abs(c)), a) for a in maxlist(e[2], s if c > 0 else -s)]
    return [e if s == 1 else ('neg', e)]


class Problem:
    def __init__(self, d):
        self.raw = d
        self.state = list(d['state'])
        self.params = list(d.get('parameters', {}) or {})
        dom = dict(d.get('domain', {}) or {})
        dom.update(d.get('parameters', {}) or {})
        self.pos = {}
        for n in self.state + self.params:
            t = str(dom.get(n, 'real')).strip().lower()
            if t in ('positive', '> 0', '>0'):
                self.pos[n] = True
            elif t in ('real', 'any', 'free', 'unrestricted'):
                self.pos[n] = False
            else:
                raise Unsupported('domain "%s" for %s' % (t, n))
        self.keep = d['keep_positive']
        self.ki = self.state.index(self.keep)
        if not self.pos[self.keep]:
            raise Unsupported('the component to keep positive must be in the domain as positive')
        F = parse(d['numerical_flux'][self.ki])
        sp = parse(d['speed'])
        hy = [parse(x) for x in d.get('pair_hypotheses', []) or []]
        ok = set(self.params)
        lr = {s + x for s in self.state for x in 'LR'}
        if len(lr) != 2 * len(self.state) or (lr | set(self.state)) & ok:
            raise Unsupported('ambiguous names')
        if names(F) - ok - lr or names(sp) - ok - set(self.state):
            raise Unsupported('unknown name in an expression')
        for h in hy:
            if h[0] != '<' or names(h) - ok - lr:
                raise Unsupported('bad hypothesis')

        def on(e, L, R):
            m = {}
            for s in self.state:
                m[s + 'L'] = ('var', (s, L))
                m[s + 'R'] = ('var', (s, R))
            return subst(e, m)
        # variables are (component, cell) for cells 1,2,3 and plain names for parameters
        self.F = {'R': on(F, 2, 3), 'L': on(F, 1, 2)}
        self.H = {'R': [on(h, 2, 3) for h in hy], 'L': [on(h, 1, 2) for h in hy]}
        self.sp = {c: subst(sp, {s: ('var', (s, c)) for s in self.state}) for c in (1, 2, 3)}


INNER = {'R': 3, 'L': 1}

# =====================================================================
# 2. Interval evaluation (exact rational end points): used for the upper side
# =====================================================================


def isq(lo, hi, bits):
    if lo < 0:
        raise Bad('square root of a possibly negative number')

    def dn(x):
        return Fr(isqrt((x.numerator << (2 * bits)) // x.denominator), 1 << bits)
    a = dn(lo)
    b = dn(hi)
    if b * b < hi:
        b += Fr(1, 1 << bits)
    return a, b


def ieval(e, env, bits, memo):
    r = memo.get(e)
    if r is not None:
        return r
    k = e[0]
    if k == 'num':
        r = (e[1], e[1])
    elif k == 'var':
        r = (env[e[1]], env[e[1]])
    else:
        a = ieval(e[1], env, bits, memo)
        if k in ('+', '*', '/', 'min', 'max'):
            b = ieval(e[2], env, bits, memo)
        if k == 'neg':
            r = (-a[1], -a[0])
        elif k == '+':
            r = (a[0] + b[0], a[1] + b[1])
        elif k == '*':
            c = [a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1]]
            r = (min(c), max(c))
        elif k == '/':
            if b[0] <= 0 <= b[1]:
                raise Bad('division by an interval containing 0')
            c = [a[0] / b[0], a[0] / b[1], a[1] / b[0], a[1] / b[1]]
            r = (min(c), max(c))
        elif k == 'pow':
            n = e[2]
            if n < 0 and a[0] <= 0 <= a[1]:
                raise Bad('division by an interval containing 0')
            if n % 2 == 0 and a[0] < 0 < a[1]:
                r = (Fr(0), max(a[0] ** n, a[1] ** n))
            else:
                c = [a[0] ** n, a[1] ** n]
                r = (min(c), max(c))
        elif k == 'sqrt':
            r = isq(a[0], a[1], bits)
        elif k == 'abs':
            r = a if a[0] >= 0 else (-a[1], -a[0]) if a[1] <= 0 else (Fr(0), max(-a[0], a[1]))
        elif k == 'min':
            r = (min(a[0], b[0]), min(a[1], b[1]))
        elif k == 'max':
            r = (max(a[0], b[0]), max(a[1], b[1]))
        # round outwards to keep the numbers short
        q = 1 << bits
        lo, hi = r
        if lo.denominator > q:
            lo = Fr((lo.numerator * q) // lo.denominator, q)
        if hi.denominator > q:
            hi = Fr(-((-hi.numerator * q) // hi.denominator), q)
        r = (lo, hi)
    memo[e] = r
    return r


def check_upper(pb, up):
    """exact check of the failing case; raises Bad or returns the certified number"""
    val = Fr(up['value'])
    lam = Fr(up['lam'])
    env = {}
    for p in pb.params:
        env[p] = Fr(up['parameters'][p])
    for c in (1, 2, 3):
        for s in pb.state:
            env[(s, c)] = Fr(up['states'][c - 1][s])
    for v, x in env.items():
        nm = v[0] if isinstance(v, tuple) else v
        if pb.pos[nm] and x <= 0:
            raise Bad('failing case: %s is not positive' % (v,))
    if lam <= 0:
        raise Bad('failing case: lam is not positive')
    err = None
    for bits in (80, 200, 600):
        memo = {}
        try:
            for side in 'LR':
                for h in pb.H[side]:
                    a = ieval(h[1], env, bits, memo)
                    b = ieval(h[2], env, bits, memo)
                    if not a[1] < b[0]:
                        raise Bad('failing case: a pair hypothesis is not strictly satisfied')
            for c in (1, 2, 3):
                if not lam * ieval(pb.sp[c], env, bits, memo)[1] <= val:
                    raise Bad('failing case: lam*S <= upper does not hold')
            f3 = ieval(pb.F['R'], env, bits, memo)
            f1 = ieval(pb.F['L'], env, bits, memo)
            if not env[(pb.keep, 2)] - lam * (f3[0] - f1[1]) <= 0:
                raise Bad('failing case: the updated component is not shown <= 0')
            return val
        except Bad as e:
            err = e
    raise err


# =====================================================================
# 3. Sparse polynomials and rational functions in positive symbols
#    symbols: the chart variables, then NR slots for radicals q with q^2 = R
# =====================================================================
NR = 6


def padd(a, b, s=1):
    r = dict(a)
    for k, v in b.items():
        t = r.get(k, 0) + s * v
        if t:
            r[k] = t
        else:
            r.pop(k, None)
    return r


def pmulraw(a, b):
    r = {}
    for k, v in a.items():
        for l, w in b.items():
            m = tuple(map(int.__add__, k, l))
            t = r.get(m, 0) + v * w
            if t:
                r[m] = t
            else:
                r.pop(m, None)
    return r


def pscale(a, c):
    return {k: v * c for k, v in a.items()} if c else {}


def pdiv(a, b):
    """exact quotient a/b or None"""
    lb = max(b)
    cb = b[lb]
    a = dict(a)
    q = {}
    while a:
        la = max(a)
        m = tuple(map(int.__sub__, la, lb))
        if min(m) < 0:
            return None
        c = a[la] / cb
        q[m] = c
        for k, v in b.items():
            t = tuple(map(int.__add__, k, m))
            z = a.get(t, 0) - c * v
            if z:
                a[t] = z
            else:
                a.pop(t, None)
        if len(q) > 4000:
            return None
    return q


def primitive(p):
    """(content c>0 or <0, monomial, primitive part with leading coefficient > 0)"""
    g = 0
    l = 1
    for v in p.values():
        v = Fr(v)
        g = gcd(g, v.numerator)
        l = l * v.denominator // gcd(l, v.denominator)
    # content = g/l' ; recompute safely
    g = 0
    for v in p.values():
        g = gcd(g, int(v * l))
    c = Fr(g, l)
    mon = tuple(min(k[i] for k in p) for i in range(len(next(iter(p)))))
    if p[max(p)] < 0:
        c = -c
    return c, mon, {tuple(map(int.__sub__, k, mon)): v / c for k, v in p.items()}


class Need(Exception):
    pass


class Ctx:
    """evaluates expression trees to rational functions, for one sign orthant and
    one set of sign decisions"""

    def __init__(self, nv, env, dec):
        self.nv = nv
        self.n = nv + NR
        self.env = env          # variable -> polynomial (a signed monomial)
        self.dec = dec          # canonical polynomial -> +1/-1
        self.rads = []          # radicands
        self.memo = {}
        self.zero = (0,) * self.n
        self.one = {self.zero: Fr(1)}

    def sym(self, i, e=1):
        t = [0] * self.n
        t[i] = e
        return tuple(t)

    def red(self, p):
        nv = self.nv
        while True:
            for k in p:
                if any(x > 1 for x in k[nv:]):
                    break
            else:
                return p
            r = {}
            for k, v in p.items():
                f = {k: v}
                for i in range(len(self.rads)):
                    x = k[nv + i]
                    if x > 1:
                        l = list(k)
                        l[nv + i] = x & 1
                        f = {tuple(l): v}
                        for _ in range(x >> 1):
                            f = pmulraw(f, self.rads[i])
                        break
                r = padd(r, f)
            p = r

    def mul(self, a, b):
        return self.red(pmulraw(a, b))

    # rational function = (N, D) with D a dict {factor(tuple of items): exponent > 0}
    def cancel(self, N, D):
        if not N:
            return N, {}
        D = dict(D)
        for f in list(D):
            fp = dict(f)
            isq = len(fp) == 1 and any(next(iter(fp))[self.nv:])
            while D.get(f):
                q = pdiv(N, fp)
                if q is None and isq:
                    # N0 + q N1 with R | N0
                    i = next(iter(fp)).index(1)
                    N0 = {k: v for k, v in N.items() if not k[i]}
                    N1 = {k: v for k, v in N.items() if k[i]}
                    m = pdiv(N0, self.rads[i - self.nv]) if N0 else {}
                    if m is not None:
                        q = padd(pmulraw(m, fp), pdiv(N1, fp) if N1 else {})
                if q is None:
                    break
                N = q
                D[f] -= 1
            if not D.get(f):
                D.pop(f, None)
        return N, D

    def dmul(self, N, D):
        for f, e in D.items():
            for _ in range(e):
                N = self.mul(N, dict(f))
        return N

    def add(self, a, b):
        D = dict(a[1])
        for f, e in b[1].items():
            D[f] = max(D.get(f, 0), e)
        Na = self.dmul(a[0], {f: e - a[1].get(f, 0) for f, e in D.items()})
        Nb = self.dmul(b[0], {f: e - b[1].get(f, 0) for f, e in D.items()})
        return self.cancel(padd(Na, Nb), D)

    def rmul(self, a, b):
        D = dict(a[1])
        for f, e in b[1].items():
            D[f] = D.get(f, 0) + e
        return self.cancel(self.mul(a[0], b[0]), D)

    def inv(self, a):
        if not a[0]:
            raise ZeroDenominator('division by zero in a formula')
        c, mon, p = primitive(a[0])
        N = self.dmul({self.zero: 1 / c}, a[1])
        D = {}
        for i, e in enumerate(mon):
            if e:
                D[((self.sym(i), Fr(1)),)] = e
        if len(p) > 1:
            D[tuple(sorted(p.items()))] = 1
        return self.cancel(N, D)

    def sgn(self, p):
        """sign (+1/-1/0) of a polynomial in positive symbols, by its coefficients or by a decision"""
        if not p:
            return 0
        if all(v > 0 for v in p.values()):
            return 1
        if all(v < 0 for v in p.values()):
            return -1
        c, mon, q = primitive(p)
        key = tuple(sorted(q.items()))
        if key not in self.dec:
            e = Need()
            e.key = key
            raise e
        return self.dec[key] * (1 if c > 0 else -1)

    def rsgn(self, a):
        s = self.sgn(a[0])
        for f, e in a[1].items():
            if e & 1:
                s *= self.sgn(dict(f))
        return s

    def sqrt(self, a):
        N, D = a
        if not N:
            return a
        # sqrt(N/D) = sqrt(N * product of odd factors) / |product f^ceil(e/2)|
        out = {}
        sg = 1
        for f, e in D.items():
            out[f] = (e + 1) // 2
            if e & 1:
                N = self.mul(N, dict(f))
            if out[f] & 1:
                sg *= self.sgn(dict(f))
        c, mon, p = primitive(N)
        if any(k[self.nv + i] for k in p for i in range(NR)) or any(mon[self.nv:]):
            raise Unsupported('nested square roots')
        if c < 0:
            p = pscale(p, Fr(-1))
            c = -c
        # c * mon * p ; take out squares
        half = tuple(x // 2 for x in mon)
        odd = tuple(x & 1 for x in mon)
        num, den = c.numerator * c.denominator, c.denominator   # c = num/den^2
        sq = 1
        t = 2
        while t * t <= num and t < 2000:
            while num % (t * t) == 0:
                num //= t * t
                sq *= t
            t += 1
        if isqrt(num) ** 2 == num:
            sq *= isqrt(num)
            num = 1
        R = pmulraw({odd: Fr(num)}, p)
        r = {half: Fr(sq, den)}
        if R != self.one:
            if R in self.rads:
                i = self.rads.index(R)
            else:
                i = len(self.rads)
                if i >= NR:
                    raise Unsupported('too many square roots')
                self.rads.append(R)
            r = pmulraw(r, {self.sym(self.nv + i): Fr(1)})
        return self.cancel(pscale(r, Fr(sg)), out)

    def ev(self, e):
        r = self.memo.get(e)
        if r is not None:
            return r
        k = e[0]
        if k == 'num':
            r = ({self.zero: e[1]} if e[1] else {}, {})
        elif k == 'var':
            r = (self.env[e[1]], {})
        elif k == 'neg':
            a = self.ev(e[1])
            r = (pscale(a[0], Fr(-1)), a[1])
        elif k == '+':
            r = self.add(self.ev(e[1]), self.ev(e[2]))
        elif k == '*':
            r = self.rmul(self.ev(e[1]), self.ev(e[2]))
        elif k == '/':
            r = self.rmul(self.ev(e[1]), self.inv(self.ev(e[2])))
        elif k == 'pow':
            a = self.ev(e[1])
            n = e[2]
            if n < 0:
                a = self.inv(a)
                n = -n
            r = (self.one, {})
            for _ in range(n):
                r = self.rmul(r, a)
        elif k == 'sqrt':
            r = self.sqrt(self.ev(e[1]))
        elif k == 'abs':
            a = self.ev(e[1])
            r = a if self.rsgn(a) >= 0 else (pscale(a[0], Fr(-1)), a[1])
        elif k in ('min', 'max'):
            a, b = self.ev(e[1]), self.ev(e[2])
            s = self.rsgn(self.add(a, (pscale(b[0], Fr(-1)), b[1])))
            if k == 'min':
                s = -s
            r = a if s >= 0 else b
        self.memo[e] = r
        return r


# =====================================================================
# 4. Charts.  A chart is data in the certificate:
#    var -> [coefficient c>0, {symbol: exponent}], a list of symbols set to 1 by
#    scaling, the scaling weights that justify this, and whether a
#    homogenising symbol is used.
# =====================================================================


class Chart:
    def __init__(self, pb, d):
        self.pb = pb
        self.d = d
        eh, sh, ep = d['state_power'], d['shear'], d['param']
        k = pb.keep
        self.syms = [('@p', p) for p in pb.params] + [(s, 2) for s in pb.state] + ['@S']
        self.nout = len(self.syms)
        self.nv = self.nout + len(pb.state)
        self.other = [s for s in pb.state if s != k][0]
        o = self.other
        self.free = {i for i, s in enumerate(self.syms) if s != '@S'
                     and not pb.pos[s[1] if s[0] == '@p' else s[0]]}
        self.freein = [self.nout + i for i, s in enumerate(pb.state) if not pb.pos[s]]
        if not (isinstance(eh, int) and eh in (1, 2) and isinstance(sh, int) and 0 <= sh <= 8):
            raise Bad('chart')
        self.norm = list(d['normalised'])
        self.w = [[Fr(x) for x in v] for v in d['weights']]
        self.x0 = bool(d['x0'])
        if len(set(self.norm)) != len(self.norm) or len(self.w) != len(self.norm):
            raise Bad('chart: scaling data')
        for i in self.norm:
            if not (0 <= i < self.nout) or i in self.free or self.syms[i] == '@S':
                raise Bad('chart: only positive shared symbols may be set to 1')
        for a, v in enumerate(self.w):
            if len(v) != self.nv or v[self.nout:] != v[len(pb.params):len(pb.params) + len(pb.state)]:
                raise Bad('chart: weights')
            if [v[i] for i in self.norm] != [int(a == b) for b in range(len(self.norm))]:
                raise Bad('chart: weights are not normalised')
        self.cone = [i for i in range(self.nv) if i not in self.norm]
        # generator order: [x0], outer symbols, inner symbols
        self.m = len(self.cone) + self.x0
        self.mo = self.m - len(pb.state)

    def env(self, side, signs):
        """variable -> signed monomial; signs: symbol index -> +-1"""
        pb, d = self.pb, self.d
        n = self.nv + NR
        env = {}
        k, o = pb.keep, self.other
        for j, p in enumerate(pb.params):
            c, e = d['param'][p]
            c = Fr(c)
            if not (c > 0 and e in (1, 2)) or (e == 2 and not pb.pos[p]):
                raise Bad('chart: parameter')
            t = [0] * n
            t[j] = e
            env[p] = {tuple(t): c * signs.get(j, 1)}
        for cell, base in ((2, len(pb.params)), (INNER[side], self.nout)):
            ik, io = base + pb.state.index(k), base + pb.state.index(o)
            t = [0] * n
            t[ik] = d['state_power']
            env[(k, cell)] = {tuple(t): Fr(1)}
            t = [0] * n
            t[ik] = d['shear']
            t[io] = 1
            env[(o, cell)] = {tuple(t): Fr(signs.get(io, 1))}
        t = [0] * n
        t[self.nout - 1] = 1
        env['@S'] = {tuple(t): Fr(1)}
        return env


class Case:
    pass


def strip(p):
    """divide by a positive number and a monomial in positive symbols"""
    if not p:
        return p
    c, mon, q = primitive(p)
    return q if c > 0 else pscale(q, Fr(-1))


def enum_cases(chart, side, signs, limit=400):
    """All sign cases of one half problem in one orthant.  Returns Case objects with
    polynomials in the unnormalised symbols.  The union of the cases is everything."""
    pb = chart.pb
    env = chart.env(side, signs)
    out = []
    Sx = ('var', '@S')
    adm = []
    for cell in (2, INNER[side]):
        adm += [('+', Sx, ('neg', x)) for x in maxlist(pb.sp[cell])]
    for h in pb.H[side]:
        adm += [('neg', x) for x in maxlist(('+', h[1], ('neg', h[2])))]
    stack = [()]
    while stack:
        path = stack.pop()
        ctx = Ctx(chart.nv, env, dict(path))
        try:
            cons = []
            for a in adm:
                r = ctx.ev(a)
                s = 1
                for f, e in r[1].items():
                    if e & 1:
                        s *= ctx.sgn(dict(f))
                cons.append(strip(pscale(r[0], Fr(s))))
            N, D = ctx.ev(pb.F[side])
            s = 1
            for f, e in D.items():
                if e & 1:
                    s *= ctx.sgn(dict(f))
            K = env[(pb.keep, 2)]
            c = Case()
            c.N = pscale(N, Fr(s))
            c.KD = pscale(ctx.dmul(K, D), Fr(s))
            for key, sg in path:
                cons.append(strip(pscale(ctx.red(dict(key)), Fr(sg))))
            c.cons = cons
            c.nadm = len(adm)
            c.rads = ctx.rads
            c.path = path
            out.append(c)
            if len(out) > limit:
                raise Unsupported('too many sign cases')
        except Need as e:
            stack.append(path + ((e.key, -1),))
            stack.append(path + ((e.key, 1),))
        except ZeroDenominator:
            # a denominator is 0 at every point of this branch; the formulas are assumed to be
            # defined at admissible data, so no admissible point lies in it (docstring, step 6)
            pass
    if not out:
        raise Unsupported('a denominator is identically zero')
    return out


def wdeg(k, w, rw):
    return sum(x * y for x, y in zip(k, w) if x) + sum(k[len(w) + i] * rw[i] for i in range(len(rw)) if k[len(w) + i])


def check_scaling(chart, c):
    """every polynomial of the case is homogeneous for each scaling, and F scales like keep*S"""
    for w in chart.w:
        rw = []
        for R in c.rads:
            ds = {wdeg(k, w, []) for k in R}
            if len(ds) != 1:
                raise Bad('scaling: a radicand is not homogeneous')
            rw.append(Fr(ds.pop()) / 2)     # Fr: a constant radicand has the int degree 0
        for p in c.cons + [c.N, c.KD]:
            if len({wdeg(k, w, rw) for k in p}) > 1:
                raise Bad('scaling: a polynomial is not homogeneous')
        if c.N and wdeg(next(iter(c.N)), w, rw) != wdeg(next(iter(c.KD)), w, rw) + w[chart.nout - 1]:
            raise Bad('scaling: the flux does not scale like speed times the kept component')


# ---------------------------------------------------------------------
# dense homogeneous polynomials in m cone coordinates
# ---------------------------------------------------------------------
_mon = {}


def monos(m, d):
    r = _mon.get((m, d))
    if r is None:
        L = []

        def rec(i, left, pre):
            if i == m - 1:
                L.append(tuple(pre + [left]))
                return
            for x in range(left, -1, -1):
                rec(i + 1, left - x, pre + [x])
        rec(0, d, [])
        r = _mon[(m, d)] = (L, {k: i for i, k in enumerate(L)})
    return r


_spl = {}


def split_table(m, d, i, j):
    """for y_i -> y_i + r y_j, y_j -> s y_j: rows (target, q, [(source, k, binom)])"""
    t = _spl.get((m, d, i, j))
    if t is None:
        L, ix = monos(m, d)
        t = []
        for e in L:
            q = e[j]
            row = []
            for k in range(q + 1):
                f = list(e)
                f[i] += k
                f[j] -= k
                row.append((ix[tuple(f)], k, math.comb(e[i] + k, k)))
            t.append((q, row))
        _spl[(m, d, i, j)] = t
    return t


def transform(c, m, d, i, j, r, s, g):
    """coefficients after replacing generator v_j by (r v_i + s v_j)/g"""
    if d == 0:
        return c
    pw = [[r ** k * s ** (q - k) for k in range(q + 1)] for q in range(d + 1)]
    out = []
    ap = out.append
    if g == 1:
        for q, row in split_table(m, d, i, j):
            if q == 0:
                ap(c[row[0][0]])
            else:
                w = pw[q]
                t = 0
                for src, k, b in row:
                    x = c[src]
                    if x:
                        t += x * b * w[k]
                ap(t)
    else:
        gp = [g ** q for q in range(d + 1)]
        for q, row in split_table(m, d, i, j):
            if q == 0:
                ap(c[row[0][0]])
            else:
                w = pw[q]
                t = 0
                for src, k, b in row:
                    x = c[src]
                    if x:
                        t += x * b * w[k]
                if t % gp[q]:
                    raise NonIntegral('internal: non-integral generator')
                ap(t // gp[q])
    return out


_mt = {}


def mul_table(m, a, b):
    t = _mt.get((m, a, b))
    if t is None:
        A = monos(m, a)[0]
        B = monos(m, b)[0]
        ix = monos(m, a + b)[1]
        t = _mt[(m, a, b)] = [[ix[tuple(map(int.__add__, x, y))] for y in B] for x in A]
    return t


def dmul(m, p, a, q, b):
    """dense product, p of degree a (iterated outside), q of degree b"""
    out = [0] * len(monos(m, a + b)[0])
    T = mul_table(m, a, b)
    for x, row in zip(p, T):
        if x:
            for y, k in zip(q, row):
                if y:
                    out[k] += x * y
    return out


def densify(chart, c):
    """normalise, homogenise (x0) and convert to dense integer coefficients.
    A polynomial is {mask of radicals: (degree, coefficients)}, total degree fixed."""
    cone, x0, m, nv = chart.cone, chart.x0, chart.m, chart.nv

    def low(p):
        r = {}
        for k, v in p.items():
            e = tuple(k[i] for i in cone)
            q = k[nv:]
            r[(e, q)] = r.get((e, q), 0) + v
        return {k: v for k, v in r.items() if v}

    rads = []
    rd = []
    for R in c.rads:
        lo = low(R)
        d = max(sum(e) for e, q in lo)
        if d & 1:
            if not x0:
                raise Bad('odd radicand without homogenising symbol')
            d += 1
        rd.append(d // 2)
        rads.append((lo, d))
    c.rd = rd

    def tdeg(lo):
        return max(sum(e) + sum(x * y for x, y in zip(q, rd)) for e, q in lo)

    def dense(lo, D):
        out = {}
        l = 1
        for v in lo.values():
            v = Fr(v)
            l = l * v.denominator // gcd(l, v.denominator)
        for (e, q), v in lo.items():
            mask = sum(1 << i for i, x in enumerate(q) if x)
            dd = D - sum(rd[i] for i, x in enumerate(q) if x)
            pad = dd - sum(e)
            if pad and not x0:
                raise Bad('polynomial is not homogeneous and no homogenising symbol is declared')
            if mask not in out:
                out[mask] = (dd, [0] * len(monos(m, dd)[0]))
            key = ((pad,) + e) if x0 else e
            out[mask][1][monos(m, dd)[1][key]] += int(v * l)
        return out, l
    cc = Case()
    cc.rads = []
    for (lo, d) in rads:
        o, l = dense(lo, d)
        if l != 1:
            # R/l : keep q^2 = R exact by using l*R*... ; radicands here are primitive integer polynomials
            raise Bad('radicand is not integral')
        cc.rads.append((d, o[0][1]))
    cc.rd = rd
    cc.cons = []
    for p in c.cons:
        lo = low(p)
        if not lo:
            cc.cons.append(None)
            continue
        D = tdeg(lo)
        o = dense(lo, D)[0]
        # strip common powers of single generators (positive factors)
        cc.cons.append((D, o))
    ln, lk = low(c.N), low(c.KD)
    D = max(tdeg(ln) if ln else 0, tdeg(lk) + 1)
    if ln:
        o, l = dense(ln, D)
    else:
        o, l = {}, 1
    k, l2 = dense(lk, D - 1)
    L = l * l2 // gcd(l, l2)
    cc.N = {q: (d, [x * (L // l) for x in v]) for q, (d, v) in o.items()}
    cc.KD = {q: (d, [x * (L // l2) for x in v]) for q, (d, v) in k.items()}
    cc.D = D
    cc.nadm = c.nadm
    return cc


def tr_poly(p, m, i, j, r, s, g):
    return {q: (d, transform(v, m, d, i, j, r, s, g)) for q, (d, v) in p.items()}


# ---------------------------------------------------------------------
# bounds for q = sqrt(R) on a cone cell: polynomials lo <= q <= hi with
# coefficients verified through R - lo^2 >= 0 and hi^2 - R >= 0
# ---------------------------------------------------------------------


def rad_bounds(m, R, twod):
    """returns (k, lo, hi): lo/2^k <= sqrt(R) <= hi/2^k for all y >= 0 where R >= 0"""
    d = twod // 2
    if d == 0:
        k = 40
        x = R[0] << (2 * k)
        a = isqrt(x)
        return k, [a], [a if a * a == x else a + 1]
    L, ix = monos(m, d)
    M2 = monos(m, twod)[0]
    val = []
    if d == 1:
        ix2 = monos(m, 2)[1]
        for e in L:
            val.append(R[ix2[tuple(2 * x for x in e)]])
        dn = 1
        mult = [1] * len(L)
    else:
        for e in L:
            t = 0
            for c, f in zip(R, M2):
                if c:
                    u = c
                    for x, y in zip(e, f):
                        if y:
                            u *= x ** y
                            if not u:
                                break
                    t += u
            val.append(t)
        dn = d ** d
        mult = [math.factorial(d) // math.prod(math.factorial(x) for x in e) for e in L]
    mx = max(max(R), 1)
    k = max(0, 26 - mx.bit_length() // 2) + (0 if d == 1 else 4 * d)
    base = [mu * isqrt(max(v, 0) << (2 * k)) // dn for v, mu in zip(val, mult)]
    fix = [max(b, 1) if v > 0 else b for b, v in zip(base, val)]
    sq = dmul(m, base, d, base, d)
    R4 = [c << (2 * k) for c in R]
    # lower: scale s = sqrt(min ratio)
    P = 24
    s2 = None
    for c, q in zip(R4, sq):
        if q:
            if c <= 0:
                s2 = 0
                break
            t = (c << (2 * P)) // q
            if s2 is None or t < s2:
                s2 = t
        elif c < 0:
            s2 = 0
            break
    s = isqrt(s2) if s2 else 0
    lo = [(b * s) >> P for b in base]
    # upper: fill zeros, then scale
    up = list(fix)
    if any(u == 0 for u in up):
        need = [0] * len(up)
        T = mul_table(m, d, d)
        for a in range(len(up)):
            for b in range(len(up)):
                c = R4[T[a][b]]
                if c > 0 and (up[a] == 0):
                    x = c // (2 * up[b]) + 1 if up[b] else isqrt(c) + 1
                    need[a] = max(need[a], x)
        up = [u or n for u, n in zip(up, need)]
    sq = dmul(m, up, d, up, d)
    t2 = 1 << (2 * P)
    for c, q in zip(R4, sq):
        if c > 0:
            if q == 0:
                raise Bad('no upper bound for a square root')
            t2 = max(t2, -((-c << (2 * P)) // q))
    if all(c <= q for c, q in zip(R4, sq)):
        # possibly shrink
        tt = max([-((-c << (2 * P)) // q) for c, q in zip(R4, sq) if q] or [t2])
        t2 = max(tt, 0)
    t = isqrt(t2) + 1
    hi = [-((-u * t) >> P) for u in up]
    # final exact verification of both bounds
    sq = dmul(m, lo, d, lo, d)
    if any(c < q for c, q in zip(R4, sq)):
        lo = [0] * len(lo)
        # 0 <= sqrt(R) always
    sq = dmul(m, hi, d, hi, d)
    if any(c > q for c, q in zip(R4, sq)):
        raise Bad('upper bound for a square root failed')
    return k, lo, hi


def corner_polys(m, p, D, nr, bnd, rd, used):
    """p is affine in each q; list of its values with q replaced by lo or hi, all
    multiplied by the same positive power of two"""
    res = []
    for ch in range(1 << len(used)):
        tot = None
        for mask, (d, v) in p.items():
            w, dd = v, d
            sh = 0
            for t, i in enumerate(used):
                k, lo, hi = bnd[i]
                if mask >> i & 1:
                    w = dmul(m, hi if ch >> t & 1 else lo, rd[i], w, dd)
                    dd += rd[i]
                else:
                    sh += k
            if sh:
                w = [x << sh for x in w]
            tot = w if tot is None else [x + y for x, y in zip(tot, w)]
        res.append(tot if tot is not None else [0] * len(monos(m, D)[0]))
    return res


# =====================================================================
# 5. Cells.  One tree per (outer cell, side, orthant, case).
# =====================================================================


class Cell:
    __slots__ = ('V', 'P', 'cons', 'rads', 'depth', 'b')

    def bounds(self, m, case, used):
        b = self.b
        for i in used:
            if i not in b:
                b[i] = rad_bounds(m, self.rads[i][1], self.rads[i][0])
        return b


def used_rads(polys):
    s = 0
    for p in polys:
        for mask in p:
            s |= mask
    return [i for i in range(NR) if s >> i & 1]


def edge_vertex(V, i, j, r, s):
    w = [r * a + s * b for a, b in zip(V[i], V[j])]
    g = 0
    for x in w:
        g = gcd(g, x)
    if g == 0:
        raise Bad('degenerate split')
    return [x // g for x in w], g


def tr_scaled(p, m, a, b, x, y, g):
    """tr_poly up to a positive constant factor: P is only known up to such a factor
    and need not be integral on the lattice of the original coordinates"""
    try:
        return tr_poly(p, m, a, b, x, y, g)
    except NonIntegral:
        f = g ** max(d for d, _ in p.values())
        p = tr_poly({k: (d, [f * z for z in v]) for k, (d, v) in p.items()}, m, a, b, x, y, g)
        h = 0
        for d, v in p.values():
            for z in v:
                h = gcd(h, z)
        return {k: (d, [z // h for z in v]) for k, (d, v) in p.items()} if h > 1 else p


def split_cell(c, m, i, j, r, s):
    w, g = edge_vertex(c.V, i, j, r, s)
    out = []
    for a, b, x, y in ((i, j, r, s), (j, i, s, r)):   # generator b is replaced
        n = Cell()
        n.V = list(c.V)
        n.V[b] = w
        n.P = tr_scaled(c.P, m, a, b, x, y, g)
        n.cons = [None if q is None else (q[0], tr_poly(q[1], m, a, b, x, y, g)) for q in c.cons]
        for t, q in enumerate(n.cons):      # drop constraints that hold on the whole cell
            if q is not None and len(q[1]) == 1 and 0 in q[1] and min(q[1][0][1]) >= 0:
                n.cons[t] = None
        n.rads = [(d, transform(v, m, d, a, b, x, y, g)) for d, v in c.rads]
        n.depth = c.depth + 1
        n.b = {}
        out.append(n)
    return out


def status(c, m, case, q):
    """sign information of constraint q=(D,poly) on the cell: +1 all coefficients >= 0,
    -1 all <= 0 and not identically 0, 0 unknown"""
    D, p = q
    us = used_rads([p])
    if not us:
        v = p[0][1]
        if min(v) >= 0:
            return 1
        return -1 if max(v) <= 0 else 0
    cp = corner_polys(m, p, D, 0, c.bounds(m, case, us), case.rd, us)
    if all(min(v) >= 0 for v in cp):
        return 1
    if all(max(v) <= 0 for v in cp) and any(min(v) < 0 for v in cp):
        # the value of p is a convex combination of corners; strictly negative
        # in the interior needs every corner to be nonzero or handled by density
        if all(min(v) < 0 for v in cp):
            return -1
    return 0


def test_P(c, m, case):
    us = used_rads([c.P])
    cp = corner_polys(m, c.P, case.D, 0, c.bounds(m, case, us), case.rd, us)
    return cp


def qmul(c, m, case, q, mask):
    """constraint (D, poly) times the nonnegative product of the roots in mask, with
    q_i^2 replaced by its radicand on this cell"""
    D, p = q
    if not mask:
        return q
    up = sum(case.rd[i] for i in range(NR) if mask >> i & 1)
    out = {}
    for k, (d, v) in p.items():
        both = k & mask
        w, dd = v, d
        for i in range(NR):
            if both >> i & 1:
                rd, R = c.rads[i]
                w = dmul(m, R, rd, w, dd)
                dd += rd
        t = k ^ mask
        if t in out:
            out[t] = (dd, [x + y for x, y in zip(out[t][1], w)])
        else:
            out[t] = (dd, w)
    return D + up, out


def verify_mult(c, m, case, node):
    """den*P - sum mu_i*Q_i has nonnegative coefficients at all corners, where every
    multiplier mu_i (affine in each root) itself has nonnegative coefficients at all corners"""
    den, items = node
    if not (isinstance(den, int) and den > 0):
        return False
    full = {k: (d, [den * x for x in v]) for k, (d, v) in c.P.items()}
    seen = set()
    for ci, parts in items:
        if not (isinstance(ci, int) and 0 <= ci < len(c.cons)) or c.cons[ci] is None or ci in seen:
            return False
        seen.add(ci)
        E = case.D - c.cons[ci][0]
        mu = {}
        for mask, ent in parts:
            if not (isinstance(mask, int) and 0 <= mask < 1 << len(c.rads)) or mask in mu:
                return False
            e = E - sum(case.rd[i] for i in range(NR) if mask >> i & 1)
            if e < 0:
                return False
            v = [0] * len(monos(m, e)[0])
            for idx, x in ent:
                if not (isinstance(x, int) and isinstance(idx, int) and 0 <= idx < len(v)):
                    return False
                v[idx] += x
            mu[mask] = (e, v)
            _, q = qmul(c, m, case, c.cons[ci], mask)
            for k, (d, w) in q.items():
                r = dmul(m, v, e, w, d)
                if k in full:
                    full[k] = (full[k][0], [x - y for x, y in zip(full[k][1], r)])
                else:
                    full[k] = (d + e, [-y for y in r])
        us = used_rads([mu])
        if any(min(v) < 0 for v in corner_polys(m, mu, E, 0, c.bounds(m, case, us), case.rd, us)):
            return False
    us = used_rads([full])
    return all(min(v) >= 0 for v in corner_polys(m, full, case.D, 0, c.bounds(m, case, us), case.rd, us))


def make_P(m, mo, case, lin, den, side, Slin, C1):
    """R: lin/den*K*D - N ;  L: (S/C1 - lin/den)*K*D + N ; positive multiples.
    lin, Slin: coefficients on the outer generators."""
    if side == 'R':
        l = list(lin)
        cn = -den
    else:
        # 1/C1 = a/b (a may be 0 for the 'infinite' claim)
        a, b = C1
        l = [Slx * a * den - x * b for Slx, x in zip(Slin, lin)]
        cn = den * b
    l = l + [0] * (m - mo)
    P = {}
    for q, (d, v) in case.KD.items():
        P[q] = (d + 1, dmul(m, l, 1, v, d))
    for q, (d, v) in case.N.items():
        if q in P:
            P[q] = (d, [x + cn * y for x, y in zip(P[q][1], v)])
        else:
            P[q] = (d, [cn * y for y in v])
    g = 0
    for d, v in P.values():
        for x in v:
            g = gcd(g, x)
    if g > 1:
        P = {q: (d, [x // g for x in v]) for q, (d, v) in P.items()}
    return P


def root_cell(V, m, case, P):
    c = Cell()
    c.V = V
    c.P = P
    c.cons = [None if q is None or (set(q[1]) == {0} and min(q[1][0][1]) >= 0) else q for q in case.cons]
    c.rads = case.rads
    c.depth = 0
    c.b = {}
    return c


def replay(m, case, cell, tree):
    """check a tree (preorder token list); raises Bad.  returns the number of leaves"""
    st = [cell]
    n = 0
    for t in tree:
        if not st:
            raise Bad('tree too long')
        c = st.pop()
        if t == 'p':
            if any(min(v) < 0 for v in test_P(c, m, case)):
                raise Bad('leaf: a coefficient is negative')
            n += 1
        elif isinstance(t, int):
            if not 0 <= t < len(c.cons) or c.cons[t] is None or status(c, m, case, c.cons[t]) != -1:
                raise Bad('leaf: cell is not excluded by the constraint')
            n += 1
        elif t[0] == 'm':
            if not verify_mult(c, m, case, t[1:]):
                raise Bad('leaf: multiplier identity fails')
            n += 1
        else:
            i, j, r, s = t
            if not all(isinstance(x, int) for x in t) or not (0 <= i < m and 0 <= j < m and i != j and r > 0 and s > 0):
                raise Bad('bad split')
            a, b = split_cell(c, m, i, j, r, s)
            st.append(b)
            st.append(a)
    if st:
        raise Bad('tree incomplete')
    return n


class Half:
    """all cases of all orthants of the inner variables, for one outer orthant"""


def build_all(chart, want=None):
    """{outer signs: [(side, inner signs, case#, dense case)]} plus outer constraints"""
    pb = chart.pb
    outfree = sorted(chart.free)
    res = []
    for so in itertools.product((1, -1), repeat=len(outfree)):
        L = []
        for side in 'RL':
            for si in itertools.product((1, -1), repeat=len(chart.freein)):
                signs = dict(zip(outfree, so))
                signs.update(zip(chart.freein, si))
                for n, c in enumerate(enum_cases(chart, side, signs)):
                    check_scaling(chart, c)
                    d = densify(chart, c)
                    d.id = (side, si, n)
                    d.signs = signs
                    L.append(d)
        res.append((so, L))
    return res


def unit(m):
    return [[int(i == j) for j in range(m)] for i in range(m)]


def outer_only(chart, case):
    """indices of radical-free constraints that involve outer generators only"""
    m, mo = chart.m, chart.mo
    r = []
    for i, q in enumerate(case.cons[:case.nadm]):
        if q is None or set(q[1]) != {0}:
            continue
        d, v = q[1][0]
        if all(not any(e[mo:]) for e, x in zip(monos(m, d)[0], v) if x):
            r.append(i)
    return r


def tr_case(case, m, i, j, r, s, g):
    n = Case()
    n.__dict__.update(case.__dict__)
    n.N = tr_poly(case.N, m, i, j, r, s, g)
    n.KD = tr_poly(case.KD, m, i, j, r, s, g)
    n.cons = [None if q is None else (q[0], tr_poly(q[1], m, i, j, r, s, g)) for q in case.cons]
    n.rads = [(d, transform(v, m, d, i, j, r, s, g)) for d, v in case.rads]
    return n


def split_outer(node, m, i, j, r, s):
    V, cases = node
    w, g = edge_vertex(V, i, j, r, s)
    out = []
    for a, b, x, y in ((i, j, r, s), (j, i, s, r)):
        W = list(V)
        W[b] = w
        out.append((W, [tr_case(c, m, a, b, x, y, g) for c in cases]))
    return out


def c1_pair(C1):
    if C1 == 'infinity':
        return (0, 1)
    f = Fr(C1)
    if f <= 0:
        raise Bad('proved_for must be positive')
    return (f.denominator, f.numerator)


def check_outer_leaf(chart, node, leaf, C1):
    V, cases = node
    m, mo = chart.m, chart.mo
    lin, den, trees = leaf['phi'], leaf['den'], leaf['trees']
    if not (isinstance(den, int) and den > 0 and len(lin) == mo and all(isinstance(x, int) for x in lin)):
        raise Bad('bad splitting function')
    if len(trees) != len(cases):
        raise Bad('a sign case is missing')
    si = m - len(chart.pb.state) - 1        # generator index of S (last outer symbol)
    Slin = [V[i][si] for i in range(mo)]
    n = 0
    for case, tree in zip(cases, trees):
        P = make_P(m, mo, case, lin, den, case.id[0], Slin, c1_pair(C1))
        n += replay(m, case, root_cell(V, m, case, P), tree)
    return n


def excluded_by(chart, case, t):
    """constraint t of the case involves outer generators only and is negative inside the cell"""
    if t not in outer_only(chart, case):
        return False
    v = case.cons[t][1][0][1]
    return max(v) <= 0 and min(v) < 0


def walk_outer(chart, built, outer, emit):
    """replays the outer tree; calls emit(node, leaf) at leaves that carry proofs.
    An integer leaf drops the cell: constraint t must exclude it in the first case, and every other
    case must have an outer constraint of its own that excludes it."""
    m, mo = chart.m, chart.mo
    if len(outer) != len(built):
        raise Bad('wrong number of outer orthants')
    for (so, cases), toks in zip(built, outer):
        st = [(unit(m), cases)]
        for t in toks:
            if not st:
                raise Bad('outer tree too long')
            node = st.pop()
            if isinstance(t, dict):
                emit(node, t)
            elif isinstance(t, int):
                if not excluded_by(chart, node[1][0], t):
                    raise Bad('outer cell is not excluded')
                for c in node[1][1:]:
                    if not any(excluded_by(chart, c, i) for i in outer_only(chart, c)):
                        raise Bad('outer cell is not excluded in every sign case')
            else:
                i, j, r, s = t
                if not all(isinstance(x, int) for x in t) or not (0 <= i < mo and 0 <= j < mo and i != j and r > 0 and s > 0):
                    raise Bad('bad outer split')
                a, b = split_outer(node, m, i, j, r, s)
                st.append(b)
                st.append(a)
        if st:
            raise Bad('outer tree incomplete')


_G = {}


def _chk(i):
    node, leaf = _G['jobs'][i]
    try:
        return check_outer_leaf(_G['chart'], node, leaf, _G['C1'])
    except Bad as e:
        return 'FAIL: %s' % e


def check_lower(pb, lo, procs=1):
    val = lo['value']
    if val == 'infinity':
        if lo.get('proved_for') != 'infinity':
            raise Bad('an infinite bound needs a proof for all numbers')
    else:
        val = Fr(val)
    if val != 'infinity' and val < 0:
        raise Bad('negative lower bound')
    if lo.get('kind', 'cells') != 'cells':
        raise Bad('lower: only certificates of kind "cells" are accepted')
    C1 = lo['proved_for']
    if C1 != 'infinity' and not Fr(C1) > val:
        raise Bad('lower must be smaller than the number for which the inequality is proved')
    chart = Chart(pb, lo['chart'])
    built = build_all(chart)
    jobs = []
    walk_outer(chart, built, lo['outer'], lambda n, l: jobs.append((n, l)))
    _G.update(jobs=jobs, chart=chart, C1=C1)
    if procs > 1 and len(jobs) > 1:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(procs) as pool:
            r = pool.map(_chk, range(len(jobs)), chunksize=1)
    else:
        r = [_chk(i) for i in range(len(jobs))]
    for x in r:
        if isinstance(x, str):
            raise Bad(x)
    return val, sum(r)


def speed_positive(chart):
    """speed > 0 for every state, by coefficients (needed only for the trivial bound 0)"""
    pb = chart.pb
    for so in itertools.product((1, -1), repeat=len(chart.free)):
        signs = dict(zip(sorted(chart.free), so))
        ctx = Ctx(chart.nv, chart.env('R', signs), {})
        try:
            N, D = ctx.ev(pb.sp[2])
            s = 1
            for f, e in D.items():
                if e & 1:
                    s *= ctx.sgn(dict(f))
        except Need:
            raise Bad('speed is not shown to be positive')
        N = pscale(N, Fr(s))
        if not N or min(N.values()) < 0 or not any(all(k[i] == 0 for i in chart.free) for k in N):
            raise Bad('speed is not shown to be positive')


# =====================================================================
# 6. derive: everything below only searches; nothing here is trusted by check
# =====================================================================
import random


def nullspace(rows, n):
    rows = [list(map(Fr, r)) for r in rows]
    piv = []
    r = 0
    for c in range(n):
        p = next((i for i in range(r, len(rows)) if rows[i][c]), None)
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        x = rows[r][c]
        rows[r] = [a / x for a in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c]:
                f = rows[i][c]
                rows[i] = [a - f * b for a, b in zip(rows[i], rows[r])]
        piv.append(c)
        r += 1
    out = []
    for c in range(n):
        if c not in piv:
            v = [Fr(0)] * n
            v[c] = Fr(1)
            for i, pc in enumerate(piv):
                v[pc] = -rows[i][c]
            out.append(v)
    return out


def scalings(chart, cases):
    """basis of all scalings (weights per symbol) under which every polynomial is homogeneous"""
    pb = chart.pb
    n = chart.nout
    np_ = len(pb.params)
    rows = {}

    def expo(k, c):
        v = [Fr(0)] * n
        for i in range(chart.nv):
            v[i if i < n else np_ + i - n] += k[i]
        for i, R in enumerate(c.rads):
            if k[chart.nv + i]:
                e = expo(next(iter(R)), c)
                v = [a + b / 2 for a, b in zip(v, e)]
        return v

    def eq(a, b):
        d = tuple(x - y for x, y in zip(a, b))
        if any(d):
            rows[d] = 1
    for c in cases:
        for p in c.cons + [c.N, c.KD] + c.rads:
            ks = list(p)
            for k in ks[1:]:
                eq(expo(k, c), expo(ks[0], c))
        if c.N:
            e = expo(next(iter(c.KD)), c)
            e[n - 1] += 1
            eq(expo(next(iter(c.N)), c), e)
    return nullspace(list(rows), n)


def solve_weights(basis, Z):
    """weight vectors dual to the symbols Z, plus the scalings that fix Z"""
    s, t = len(basis), len(Z)
    M = [[b[z] for b in basis] for z in Z]
    out = []
    ns = nullspace(M, s) if t else [[Fr(int(i == j)) for j in range(s)] for i in range(s)]
    if len(ns) != s - t:
        return None, None
    for a in range(t):
        # solve M x = e_a
        A = [M[i] + [-Fr(int(i == a))] for i in range(t)]
        sol = [v for v in nullspace(A, s + 1) if v[s]]
        if not sol:
            return None, None
        x = [q / sol[0][s] for q in sol[0][:s]]
        out.append([sum(x[i] * basis[i][j] for i in range(s)) for j in range(len(basis[0]))])
    rest = [[sum(x[i] * basis[i][j] for i in range(s)) for j in range(len(basis[0]))] for x in ns]
    return out, rest


def numbers_in(e, out):
    if e[0] == 'num':
        for v in (e[1].numerator, e[1].denominator):
            if 1 < v < 200 and isqrt(v) ** 2 != v:
                out.add(v)
    for x in e[1:]:
        if isinstance(x, tuple):
            numbers_in(x, out)
    return out


def find_charts(pb, log):
    """try monomial changes of variables; score them; best first"""
    nums = set()
    for e in [pb.sp[2], pb.F['R']]:
        numbers_in(e, nums)
    nums = sorted(nums)[:4]
    prod = sorted({a * b for a in nums for b in nums if a < b and a * b < 400})[:4]
    pc = []
    for p in pb.params:
        o = [(1, 1)]
        if pb.pos[p]:
            o += [(c, 2) for c in [1] + nums + prod]
        pc.append(o)
    res = []
    np_ = len(pb.params)
    ns = len(pb.state)
    last = None
    quick = []
    for eh in (1, 2):
        for sh in range(0, 2 * eh + 1):
            for combo in itertools.islice(itertools.product(*pc), 200):
                d = dict(state_power=eh, shear=sh, param={p: [str(c), e] for p, (c, e) in zip(pb.params, combo)},
                         normalised=[], weights=[], x0=True)
                ch = Chart(pb, d)
                try:
                    cs = enum_cases(ch, 'R', {i: 1 for i in list(ch.free) + ch.freein})
                    nr = max(sum(1 if len(R) > 1 else 0.5 for R in c.rads) for c in cs)
                    np1 = [i for i in range(ch.nout - 1) if i not in ch.free and ch.syms[i][0] == '@p']
                    big = max(len(q) and max(sum(k) for k in q) for c in cs for q in c.cons[:c.nadm])
                    quick.append((nr, big, sum(max(map(sum, c.KD)) for c in cs), len(quick), d))
                except (Unsupported, Need) as e:
                    last = e
    quick.sort(key=lambda t: t[:4])
    for _, _, _, _, d in quick[:5]:
        combo = [(int(d['param'][p][0]), d['param'][p][1]) for p in pb.params]
        for _ in (1,):
            for _ in (1,):
                ch = Chart(pb, d)
                try:
                    cases = []
                    for sg in (1, -1):
                        signs = {i: 1 for i in ch.free}
                        signs.update({i: sg for i in ch.freein})
                        for side in 'RL':
                            cases += enum_cases(ch, side, signs)
                except (Unsupported, Need) as e:
                    last = e
                    continue
                nr = max(sum(1 if len(R) > 1 else 0.5 for R in c.rads) for c in cases)
                basis = scalings(ch, cases)
                s = len(basis)
                Zs = [i for i in range(ch.nout - 1) if i not in ch.free]
                for t in (s, s - 1):
                    if t < 0:
                        continue
                    for Z in itertools.combinations(Zs, t):
                        W, rest = solve_weights(basis, Z)
                        if W is None:
                            continue
                        x0 = t == s
                        if not x0:
                            w = [rest[0][i] for i in range(ch.nout) if i not in Z]
                            if len(set(w)) != 1 or not w[0]:
                                continue
                        W = [w + w[np_:np_ + ns] for w in W]
                        dd = dict(d, normalised=list(Z), weights=[[str(x) for x in w] for w in W], x0=x0)
                        c2 = Chart(pb, dd)
                        try:
                            dc = [densify(c2, c) for c in cases]
                        except Bad:
                            continue
                        nonlin = 0
                        for c in dc:
                            nonlin = max(nonlin, sum(1 for q in c.cons[:c.nadm] if q and q[0] != 1))
                        deg = max(c.D for c in dc)
                        dsum = sum(c.D for c in dc)
                        coef = max(c for c, e in combo) if combo else 0
                        res.append(((nr, nonlin, c2.m, deg, dsum, coef), dd))
    if not res:
        raise Unsupported('no usable change of variables; last reason: %s' % (last,))
    res.sort(key=lambda t: t[0])
    log('charts tried: %d usable; best score (roots, nonlinear constraints, cone dim, degree..) = %s' % (len(res), res[0][0]))
    return res


# ---------------------------------------------------------------------
# floating point evaluation in chart symbols
# ---------------------------------------------------------------------
class Num:
    def __init__(self, chart):
        self.ch = chart
        self.f = {s: self.compile(s) for s in 'RL'}
        self.cache = {}

    def compile(self, side):
        ch = self.ch
        env = ch.env(side, {})
        lines = []
        memo = {}

        def code(e):
            r = memo.get(e)
            if r:
                return r
            k = e[0]
            if k == 'num':
                return repr(float(e[1]))
            if k == 'var':
                (ex, c), = env[e[1]].items()
                r = '*'.join([repr(float(c))] + ['x[%d]' % i for i, n in enumerate(ex) for _ in range(n)])
            elif k == 'neg':
                r = '-' + code(e[1])
            elif k in '+*/':
                r = code(e[1]) + k + '(' + code(e[2]) + ')'
            elif k == 'pow':
                r = code(e[1]) + '**%d' % e[2]
            elif k == 'sqrt':
                r = 'sqrt(max(%s,0.0))' % code(e[1])
            elif k == 'abs':
                r = 'abs(%s)' % code(e[1])
            else:
                r = '%s(%s,%s)' % (k, code(e[1]), code(e[2]))
            t = 't%d' % len(memo)
            lines.append('  %s=%s' % (t, r))
            memo[e] = t
            return t
        c = INNER[side]
        s = code(self.ch.pb.sp[c])
        lines.append('  if %s>x[%d]*(1+1e-13): return None' % (s, ch.nout - 1))
        for h in self.ch.pb.H[side]:
            a, b = code(h[1]), code(h[2])
            lines.append('  if %s-(%s)>1e-13*(abs(%s)+abs(%s)): return None' % (a, b, a, b))
        f = code(self.ch.pb.F[side])
        K = code(('var', (self.ch.pb.keep, 2)))
        lines.append('  return %s%s/%s' % ('' if side == 'R' else '-', f, K))
        ns = {'sqrt': math.sqrt}
        body = 'def f(x):\n try:\n' + '\n'.join(lines) + '\n except (ZeroDivisionError,OverflowError): return None\n'
        exec(body, ns)
        if side == 'R':
            lines, memo = [], {}
            s = code(self.ch.pb.sp[2])
            exec('def f2(x):\n' + '\n'.join(lines) + '\n  return ' + s, ns)
            self.speed2 = ns['f2']
        return ns['f']

    def full(self, so, o):
        """outer cone point -> outer symbols (signed); None if at infinity"""
        ch = self.ch
        x = [1.0] * ch.nv
        o = list(o)
        if ch.x0:
            if o[0] <= 0:
                return None
            o = [v / o[0] for v in o[1:]]
        for v, i in zip(o, [i for i in ch.cone if i < ch.nout]):
            x[i] = v
        for i, s in zip(sorted(ch.free), so):
            x[i] *= s
        return x

    def sup(self, side, x, effort=1):
        """approximate sup over the inner state of (+F23 or -F12)/keep; (value, x)"""
        ch, f = self.ch, self.f[side]
        n0 = ch.nout
        x = list(x)
        inn = list(range(n0, ch.nv))
        M = max(abs(v) for v in x[:n0])
        base = sorted({abs(v) for v in x[:n0] if v} | {1.0})
        grids = []
        for i in inn:
            if i in ch.freein:
                g = [M * t / 6 for t in range(-6, 7)] + [s * b for b in base for s in (-1, 1)]
            else:
                g = [b * t for b in base for t in (.05, .25, .6, 1, 1.6, 2.5)] + [M * .5, M * .8, M * .95, M * .001]
            grids.append(sorted(set(g)))
        cand = []
        for t in itertools.product(*grids):
            x[n0:] = t
            v = f(x)
            if v is not None:
                cand.append((v, t))
        if not cand:
            # small states should be admissible
            for sc in range(1, 60):
                for t in itertools.product(*grids):
                    t = tuple(a * .5 ** sc for a in t)
                    x[n0:] = t
                    v = f(x)
                    if v is not None:
                        cand.append((v, t))
                if cand:
                    break
        if not cand:
            return None
        cand.sort(key=lambda t: -t[0])
        starts = [cand[0]]
        for c in cand[1:]:
            if len(starts) >= 1 + 2 * effort:
                break
            if all(sum(abs(a - b) for a, b in zip(c[1], s[1])) > .15 * M for s in starts):
                starts.append(c)
        best = None
        rnd = random.Random(1)
        k = len(inn)

        def ok(z):
            for i, a in zip(inn, z):
                if a <= 0 and i not in ch.freein:
                    return None
            x[n0:] = z
            return f(x)
        for v, z in starts:
            z = list(z)
            h = [.15 * max(abs(a), .02 * M) for a in z]
            step = 1.0
            stall = 0
            it = 0
            while step > (1e-5 if effort < 3 else 1e-9) and it < 400 * effort:
                it += 1
                d = [rnd.gauss(0, 1) * hh * step for hh in h]
                y = [a + b for a, b in zip(z, d)]
                w = ok(y)
                if w is None:
                    c = rnd.randrange(k)
                    # retract coordinate c to the boundary
                    for sg in (-1, 1):
                        far = list(y)
                        far[c] += sg * 4 * abs(d[c]) + sg * h[c] * step
                        if ok(far) is not None:
                            lo, hi = far[c], y[c]
                            for _ in range(18):
                                md = (lo + hi) / 2
                                far[c] = md
                                if ok(far) is None:
                                    hi = md
                                else:
                                    lo = md
                            far[c] = lo
                            y = far
                            w = ok(y)
                            break
                if w is not None and w > v:
                    v, z = w, y
                    step *= 1.6
                    stall = 0
                else:
                    stall += 1
                    if stall >= 6:
                        step *= .55
                        stall = 0
            if best is None or v > best[0]:
                best = (v, list(z))
        x[n0:] = best[1]
        return best[0], list(x)


def find_upper(pb, num, log):
    r = search_upper(pb, num, log, True)
    return r if r[0] or r[1] is None else search_upper(pb, num, log, False)


def search_upper(pb, num, log, wide_range, seconds=40):
    """search a failing case; returns (certificate or None, float ratio, data)"""
    ch = num.ch
    rnd = random.Random(5)
    t0 = time.time()
    outs = list(range(ch.nout - 1))
    act = [i for i in outs if i not in ch.norm]

    def val(x, eff):
        a = num.sup('R', x, eff)
        b = num.sup('L', x, eff)
        if a is None or b is None:
            return None
        s = a[0] + b[0]
        return (s / x[ch.nout - 1], a[1], b[1])

    def mk(par, ds, cap=1e4):
        x = [1.0] * ch.nv
        for i, v in zip(act, par):
            x[i] = v
        x[ch.nout - 1] = 0
        s = num.speed2(x)
        x[ch.nout - 1] = s * (1 + max(ds, 0))
        if x[ch.nout - 1] > cap or any(abs(v) > cap or (v and abs(v) < 1 / cap) for v in par):
            raise ValueError('out of the search range')
        return x
    pop = []
    n = 0
    while time.time() - t0 < seconds * .3 and n < 600:
        n += 1
        wide = 1 if n % 3 else 2.5
        par = [math.exp(rnd.gauss(0, wide)) * (1 if i not in ch.free else rnd.choice((-1, 1)) * 3) for i in act]
        ds = 0 if n % 2 else math.exp(rnd.gauss(-1, 1.5))
        try:
            x = mk(par, ds)
            if not x[ch.nout - 1] > 0:
                continue
            v = val(x, 0)
        except (ZeroDivisionError, OverflowError, ValueError):
            continue
        if v:
            pop.append((v[0], par, ds, v))
    if not pop:
        return None, None, None
    pop.sort(key=lambda t: -t[0])
    best = None
    tops = pop[:1]
    for p in pop[1:]:
        if len(tops) < 4 and all(sum(abs(a - b) / (abs(a) + abs(b) + 1e-9) for a, b in zip(p[1], q[1])) > .3 for q in tops):
            tops.append(p)
    for p in tops:
        v0, par, ds, v = p
        step = .3
        stall = 0
        t1 = time.time()
        while step > 1e-5 and time.time() - t1 < seconds * .14:
            q = [a * (1 + step * rnd.gauss(0, 1)) for a in par]
            e = max(0, ds + step * rnd.gauss(0, 1) * max(ds, .05)) if rnd.random() < .7 else 0
            try:
                w = val(mk(q, e), 1)
            except (ZeroDivisionError, OverflowError, ValueError):
                w = None
            if w and w[0] > v0:
                v0, par, ds, v = w[0], q, e, w
                step = min(.5, step * 1.5)
                stall = 0
            else:
                stall += 1
                if stall > 5:
                    step *= .6
                    stall = 0
        if best is None or v0 > best[0]:
            best = (v0, par, ds, v)
    # large moves, for worst cases that lie at infinity; kept only if clearly better
    rn2 = random.Random(7)
    t1 = time.time()
    far = best
    while wide_range and time.time() - t1 < seconds * .25:
        g = rn2.gauss(0, 1.5)
        q = [a * math.exp(g * rn2.choice((-2, -1, 0, 0, 1, 2)) + .1 * rn2.gauss(0, 1)) for a in far[1]]
        e = far[2] * math.exp(g * rn2.choice((-1, 0, 1))) if rn2.random() < .5 else 0
        try:
            w = val(mk(q, e, 1e7), 1)
        except (ZeroDivisionError, OverflowError, ValueError):
            continue
        if w and w[0] > far[0]:
            far = (w[0], q, e, w)
    if far[0] > 1.02 * best[0]:
        best = far
    v0, par, ds, v = best
    x = mk(par, ds, 1e7)
    a = num.sup('R', x, 4)
    b = num.sup('L', x, 4)
    r = (a[0] + b[0]) / x[ch.nout - 1]
    if r <= 1e-9:
        return None, 0.0, None
    log('numerical worst ratio lam*S = %.7f' % (1 / r))
    # exact data near the optimum
    env = ch.env('R', {})

    def orig(xx, side):
        env = ch.env(side, {})
        o = {}
        for k, mo in env.items():
            if k == '@S':
                continue
            (ex, c), = mo.items()
            t = float(c)
            for i, n in enumerate(ex[:ch.nv]):
                t *= xx[i] ** n
            o[k] = t
        return o
    res = None
    for digits in (3, 4, 5, 6, 8, 10):
        for tr in range(60):
            eps = 10.0 ** -digits * rnd.choice((0, .5, 1, 2, 4))
            xa = [t * (1 + eps * rnd.uniform(-1, 1)) if i >= ch.nout else t for i, t in enumerate(a[1])]
            xb = [t * (1 + eps * rnd.uniform(-1, 1)) if i >= ch.nout else t for i, t in enumerate(b[1])]
            data = orig(xb, 'L')
            data.update(orig(xa, 'R'))

            def rat(t):
                q = 10 ** max(0, digits - int(math.floor(math.log10(abs(t)))) - 1) if t else 1
                return Fr(round(t * q), q)
            data = {k: rat(t) for k, t in data.items()}
            memo = {}
            try:
                S = max(ieval(pb.sp[c], data, 120, memo)[1] for c in (1, 2, 3))
                if not all(ieval(h[1], data, 120, memo)[1] < ieval(h[2], data, 120, memo)[0] for s in 'LR' for h in pb.H[s]):
                    continue
                dF = ieval(pb.F['R'], data, 120, memo)[0] - ieval(pb.F['L'], data, 120, memo)[1]
            except Bad:
                continue
            if dF <= 0:
                continue
            c = data[(pb.keep, 2)] * S / dF
            if res is None or c < res[0]:
                res = (c, data, S)
        if res and float(res[0]) < 1 / r + 2e-6:
            break
    if res is None:
        return None, 1 / r, None
    c, data, S = res
    q = 10 ** 6 if c > Fr(1, 1000) else 10 ** 12
    v = Fr(-((-c.numerator * q) // c.denominator), q)
    lam = v / S
    q = 10 ** 12 * max(1, int(1 / lam))
    lam2 = Fr((lam.numerator * q) // lam.denominator, q)
    up = dict(value=str(v), lam=str(lam2),
              parameters={p: str(data[p]) for p in pb.params},
              states=[{s: str(data[(s, c)]) for s in pb.state} for c in (1, 2, 3)])
    for attempt in range(8):
        try:
            check_upper(pb, up)
            return up, float(v), a
        except Bad:
            v += Fr(1, 10 ** 6)
            lam = v / S
            up['value'] = str(v)
            up['lam'] = str(Fr((lam.numerator * q) // lam.denominator, q))
    return None, float(c), a


# ---------------------------------------------------------------------
# linear programming (dense, floating point, condensed tableau)
# ---------------------------------------------------------------------
def lp_max(A, b, c, target=None, maxit=400, want_basis=False):
    """max c.x, A x <= b, x >= 0 with b >= 0.  Returns (value, x)."""
    nr, nc = len(A), len(c)
    pr = random.Random(5)
    # tiny perturbation of the right-hand side against degenerate stalling
    T = [list(map(float, r)) + [float(q) + (1e-8 * (1 + pr.random()) if want_basis else 0.0)] for r, q in zip(A, b)]
    z = [-float(v) for v in c] + [0.0]
    basis = [nc + i for i in range(nr)]
    nb = list(range(nc))
    for it in range(maxit):
        if target is not None and z[nc] >= target:
            break
        if it < maxit // 2:
            j = min(range(nc), key=z.__getitem__)
        else:
            j = next((k for k in range(nc) if z[k] < -1e-10), 0)
        if z[j] > -1e-10:
            break
        best = None
        for i in range(nr):
            p = T[i][j]
            if p > 1e-10:
                r = T[i][nc] / p
                if best is None or r < best[0] - 1e-14 or (r < best[0] + 1e-14 and p > best[1]):
                    best = (r, p, i)
        if best is None:
            return (float('inf'), None, [], []) if want_basis else (float('inf'), None)
        i = best[2]
        row = T[i]
        p = row[j]
        row[j] = 1.0
        row = T[i] = [v / p for v in row]
        for k in range(nr):
            if k != i:
                R = T[k]
                f = R[j]
                if f:
                    R[j] = 0.0
                    T[k] = [x - f * y for x, y in zip(R, row)]
        f = z[j]
        z[j] = 0.0
        z = [x - f * y for x, y in zip(z, row)]
        basis[i], nb[j] = nb[j], basis[i]
    x = [0.0] * nc
    for i, v in enumerate(basis):
        if v < nc:
            x[v] = max(T[i][nc], 0.0)
    if want_basis:
        return z[nc], x, [v for v in basis if v < nc], [v - nc for v in nb if v >= nc]
    return z[nc], x


def lp_feas(A, b, free=(), maxit=800):
    """x with A x <= b, x_j >= 0 except for j in free, by the dual simplex method (random
    positive costs keep it nondegenerate; free variables are pivoted in first and their rows
    retired, no longer updated).  Returns (None, basic columns, tight rows, pivots) ; None after
    too many pivots; or, if infeasible, the dict of row weights that proves it;
    the caller computes the vertex exactly from the basis."""
    nr = len(A)
    if not nr:
        return None
    nc = len(A[0])
    pr = random.Random(7)
    T = []
    nn = []
    for r, q in zip(A, b):
        n = max(max(r), -min(r)) or 1.0
        T.append([x / n for x in r] + [q / n])
        nn.append(n)
    fr = set(free)
    z = [0.0 if j in fr else 1.0 + pr.random() for j in range(nc)] + [0.0]
    basis = [nc + i for i in range(nr)]
    nb = list(range(nc))
    active = set(range(nr))
    todo = sorted(fr)
    dw = [1.0] * nr

    def pivot(i, j):
        nonlocal z
        row = T[i]
        p = row[j]
        row[j] = 1.0
        row = T[i] = [v / p for v in row]
        nz = [k for k, v in enumerate(row) if v]
        sparse = len(nz) * 3 < nc
        wi = dw[i]
        for k in active:
            if k != i:
                R = T[k]
                f = R[j]
                if f:
                    u = f / p
                    u = u * u * wi
                    if u > dw[k]:
                        dw[k] = u
                    R[j] = 0.0
                    if sparse:
                        for t in nz:
                            R[t] -= f * row[t]
                    else:
                        T[k] = [x - f * y for x, y in zip(R, row)]
        dw[i] = max(wi / (p * p), 1.0)
        f = z[j]
        if f:
            z[j] = 0.0
            z = [x - f * y for x, y in zip(z, row)]
        basis[i], nb[j] = nb[j], basis[i]
    it = 0
    for j in todo:
        # the row entering the nonbasic set gets reduced cost 0 plus a new random cost
        best = None
        for k in active:
            v = abs(T[k][j])
            if v > 1e-9:
                w = (v < .05, sum(1 for x in T[k] if x), -v)
                if best is None or w < best[0]:
                    best = (w, k)
        if best is None:
            continue                # the variable does not matter: stays 0
        i = best[1]
        pivot(i, j)
        z[j] = 1.0 + pr.random()    # now the column of a slack, which is >= 0
        active.discard(i)
        it += 1
    dead = [j for j in range(nc) if nb[j] in fr]
    for j in dead:
        z[j] = 1e30
    nfree = it
    for it in range(it, maxit):
        i = None
        t = 0.0
        for k in active:
            v = T[k][nc]
            if v < -1e-11:
                v = v * v / dw[k]
                if v > t:
                    i, t = k, v
        if i is None:
            return None, [v for v in basis if v < nc], [v - nc for v in nb if v >= nc], it
        row = T[i]
        best = None
        for j in range(nc):
            p = row[j]
            if p < -1e-9:
                r = z[j] / -p
                if best is None or r < best[0]:
                    best = (r, j)
        if best is None:
            # Farkas: a nonnegative combination of rows proves infeasibility
            ray = {nb[j] - nc: row[j] / nn[nb[j] - nc] for j in range(nc) if nb[j] >= nc and row[j] > 1e-12}
            if basis[i] >= nc:
                ray[basis[i] - nc] = 1.0 / nn[basis[i] - nc]
            return ray
        pivot(i, best[1])
    return None


def exact_solve(M):
    """fraction-free Gauss-Jordan on an integer matrix [A | b]; (numerators, denominator) or None"""
    n = len(M)
    M = [list(r) for r in M]
    for r in M:
        g = 0
        for x in r:
            g = gcd(g, x)
        if g > 1:
            r[:] = [x // g for x in r]
    prev = 1
    for c in range(n):
        p = None
        for i in range(c, n):
            if M[i][c] and (p is None or abs(M[i][c]) < abs(M[p][c])):
                p = i
        if p is None:
            return None
        M[c], M[p] = M[p], M[c]
        rc = M[c]
        pv = rc[c]
        for i in range(c + 1, n):
            ri = M[i]
            f = ri[c]
            if f:
                M[i] = [0] * (c + 1) + [(pv * ri[k] - f * rc[k]) // prev for k in range(c + 1, n + 1)]
            else:
                M[i] = [0] * (c + 1) + [pv * x // prev for x in ri[c + 1:]]
        prev = pv
    # back substitution with common denominator det
    det = M[n - 1][n - 1]
    x = [0] * n
    for i in range(n - 1, -1, -1):
        t = det * M[i][n] - sum(M[i][k] * x[k] for k in range(i + 1, n))
        x[i] = t // M[i][i]
    if det < 0:
        det = -det
        x = [-v for v in x]
    return x, det


def gen_mul(c, m, case, q, combo, bnd):
    """constraint q=(D,poly) times the product over (t, side) in combo of the nonnegative
    factors  2^k q_t - lo_t  (side 0)  or  hi_t - 2^k q_t  (side 1)"""
    for t, side in combo:
        k, lo, hi = bnd[t]
        sg = -1 if side else 1
        D, a = qmul(c, m, case, q, 1 << t)
        out = {ms: (d, [(sg * x) << k for x in v]) for ms, (d, v) in a.items()}
        b = hi if side else lo
        for ms, (d, v) in q[1].items():
            w = dmul(m, b, case.rd[t], v, d)
            dd = d + case.rd[t]
            if ms in out:
                out[ms] = (dd, [x - sg * y for x, y in zip(out[ms][1], w)])
            else:
                out[ms] = (dd, [-sg * y for y in w])
        q = (D, out)
    return q


def mult_lp(c, m, case, stats):
    """search multipliers for the undecided constraints: nonnegative combinations of
    monomials times factors (q_t - lo_t), (hi_t - q_t); solved in floating point, then the
    vertex is recomputed exactly and verified."""
    nr = len(c.rads)
    us = set(used_rads([c.P]))
    act = [i for i, q in enumerate(c.cons) if q is not None and q[0] <= case.D]
    if not act:
        return None
    for i in act:
        us |= set(used_rads([c.cons[i][1]]))
    us = sorted(us)
    try:
        bnd = c.bounds(m, case, us)
    except Bad:
        return None
    qs = []
    for i in act:
        for ch in itertools.product((None, 0, 1), repeat=len(us)):
            combo = tuple((t, x) for t, x in zip(us, ch) if x is not None)
            if c.cons[i][0] + sum(case.rd[t] for t, _ in combo) <= case.D:
                qs.append((i, combo, gen_mul(c, m, case, c.cons[i], combo, bnd)))
    cp = corner_polys(m, c.P, case.D, 0, bnd, case.rd, us)
    ncor = len(cp)
    nrm = [max(1, max(map(abs, v))) for v in c.V]

    def rs(d):
        return [math.prod(y ** x for x, y in zip(e, nrm)) for e in monos(m, d)[0]]
    wl = rs(case.D)
    f = math.factorial(case.D)
    mult = [math.prod(math.factorial(x) for x in e) / f for e in monos(m, case.D)[0]]
    nR = len(wl)
    big = max(abs(v) / w for p in cp for v, w in zip(p, wl)) or 1.0
    prow = [v / w * u / big for p in cp for v, w, u in zip(p, wl, mult)]
    cols, ents, raw = [], [], []
    for i, combo, (D, p) in qs:
        cq = corner_polys(m, p, D, 0, bnd, case.rd, us)
        wq = rs(D)
        fq = [[y / w for y, w in zip(z, wq)] for z in cq]
        bq = max(abs(v) for z in fq for v in z)
        if not bq:
            continue
        for a, row in enumerate(mul_table(m, case.D - D, D)):
            col, ex = {}, {}
            for ch, (z, zi) in enumerate(zip(fq, cq)):
                for y, yi, k in zip(z, zi, row):
                    if yi:
                        col[ch * nR + k] = y / bq * mult[k]
                        ex[ch * nR + k] = yi
            cols.append((i, combo, a))
            ents.append(col)
            raw.append(ex)
    if not ents:
        return None
    stats['lp'] = stats.get('lp', 0) + 1
    ne = len(ents)
    dense = {}
    for a, col in enumerate(ents):
        for r, v in col.items():
            if r not in dense:
                dense[r] = [0.0] * ne
            dense[r][a] = v
    A, rhs, rid = [], [], []
    for r, v in enumerate(prow):
        row = dense.get(r)
        if row is None:
            if v < 0:
                return None
            continue
        if v < 0 or max(row) > 0:
            A.append(row)
            rhs.append(v)
            rid.append(r)
    stats['lpsize'] = max(stats.get('lpsize', 0), len(A) * 1000 + ne)
    stats['ray'] = None
    sol = lp_feas(A, rhs)
    if isinstance(sol, dict):
        # weights on exponents that show where P fails to be nonnegative
        w = {}
        for t, y in sol.items():
            w[rid[t] % nR] = w.get(rid[t] % nR, 0.0) + y
        L = monos(m, case.D)[0]
        stats['ray'] = [(L[k], y) for k, y in w.items()]
        return None
    if sol is None:
        stats['lplong'] = stats.get('lplong', 0) + 1
        return None
    x, bas, tight, it = sol
    stats['piv'] = stats.get('piv', 0) + it
    rows = [rid[t] for t in tight]
    if len(bas) != len(rows) or not bas or len(bas) > 120:
        stats['exbad'] = stats.get('exbad', 0) + 1
        return None
    M = [[raw[v].get(r, 0) for v in bas] + [cp[r // nR][r % nR]] for r in rows]
    sol = exact_solve(M)
    if sol is None:
        stats['exsing'] = stats.get('exsing', 0) + 1
        return None
    num, den = sol
    g = den
    for v in num:
        g = gcd(g, v)
    den //= g
    if den.bit_length() > 3000:
        return None
    mu = {}
    one = {0: (0, [1])}
    for v, n in zip(bas, num):
        i, combo, a = cols[v]
        G = gen_mul(c, m, case, (0, one), combo, bnd)[1]
        e = case.D - c.cons[i][0] - sum(case.rd[t] for t, _ in combo)
        for ms, (d, w) in G.items():
            r = mul_table(m, e, d)[a]
            o = mu.setdefault(i, {}).setdefault(ms, {})
            for k, y in zip(r, w):
                if y:
                    o[k] = o.get(k, 0) + y * (n // g)
    g = den
    # c.P corners carry the factor 2^(sum k), so do the corners of each constraint product
    for o in mu.values():
        for z in o.values():
            for y in z.values():
                g = gcd(g, y)
    node = ['m', den // g, [[i, [[ms, [[k, y // g] for k, y in z.items() if y]] for ms, z in o.items()]]
                            for i, o in mu.items()]]
    if verify_mult(c, m, case, node[1:]):
        stats['exok'] = stats.get('exok', 0) + 1
        stats['exbits'] = max(stats.get('exbits', 0), den.bit_length())
        return node
    stats['exround'] = stats.get('exround', 0) + 1
    return None


# ---------------------------------------------------------------------
# inner prover
# ---------------------------------------------------------------------
RAY = 0


def ratio_of(a, b):
    """a / b by a short fraction with a small RELATIVE error, however different a and b are"""
    f = Fr(a, b)
    if f < 1:
        return 1 / ratio_of(b, a)
    return f.limit_denominator(6) if f < 6 else Fr(round(f))


def ray_edge(c, m, ray):
    nv = [max(1, max(map(abs, v))) for v in c.V]
    hat = [[x / n for x in v] for v, n in zip(c.V, nv)]
    tot = sum(y for _, y in ray)
    best = (0, None)
    for i in range(m):
        for j in range(i):
            w = sum(y * e[i] * e[j] for e, y in ray if e[i] and e[j]) / tot
            d = max(abs(a - b) for a, b in zip(hat[i], hat[j]))
            t = w * d * d
            if t > best[0]:
                best = (t, i, j)
    if best[1] is None:
        return None
    _, i, j = best
    f = ratio_of(nv[j], nv[i])
    return i, j, f.numerator, f.denominator


def choose_edge(c, m, D, cp):
    nv = [max(1, max(map(abs, v))) for v in c.V]
    hat = [[x / n for x in v] for v, n in zip(c.V, nv)]
    L = monos(m, D)[0]
    worst = None
    for p in cp:
        for v, e in zip(p, L):
            if v < 0:
                t = float(v)
                u = 1
                for x, n in zip(e, nv):
                    if x:
                        t /= float(n) ** x
                        u *= math.factorial(x)
                t *= u
                if worst is None or t < worst[0]:
                    worst = (t, e)
    e = worst[1]
    best = None
    for i in range(m):
        for j in range(i):
            w = e[i] * e[j]
            if not w:
                w = .02 if e[i] or e[j] else .001
            d = max(abs(a - b) for a, b in zip(hat[i], hat[j]))
            t = w * d * d
            if best is None or t > best[0]:
                best = (t, i, j)
    _, i, j = best
    r, s = nv[j], nv[i]
    f = ratio_of(r, s)
    return i, j, f.numerator, f.denominator


def prove(m, case, cell, cexf, limit, stats, deadline, guide=None):
    """returns ('ok', tree) | ('cex', point) | ('limit', None)"""
    st = [cell]
    gst = [guide is not None]       # does the cell follow the old tree?
    gp = 0
    tree = []
    nodes = 0
    while st:
        c = st.pop()
        if gst.pop():
            t = guide[gp]
            gp += 1
            if isinstance(t, list) and t[0] != 'm':
                tree.append(t)
                a, b = split_cell(c, m, *t)
                st += [b, a]
                gst += [True, True]
                continue
            if isinstance(t, int):
                good = c.cons[t] is not None and status(c, m, case, c.cons[t]) == -1
            elif t == 'p':
                good = all(min(v) >= 0 for v in test_P(c, m, case))
            else:
                good = verify_mult(c, m, case, t[1:])
            if good:
                tree.append(t)
                continue
        nodes += 1
        if nodes > limit or time.time() > deadline:
            return 'limit', c
        done = False
        lin = None
        for i, q in enumerate(c.cons):
            if q is None:
                continue
            s = status(c, m, case, q)
            if s < 0:
                tree.append(i)
                done = True
                break
            if s > 0:
                c.cons[i] = None
            elif lin is None and q[0] == 1 and set(q[1]) == {0}:
                lin = q[1][0][1]
        if done:
            continue
        if lin is not None:
            nv = [max(map(abs, v)) or 1 for v in c.V]
            i = max((k for k in range(m) if lin[k] > 0), key=lambda k: lin[k] / nv[k])
            j = max((k for k in range(m) if lin[k] < 0), key=lambda k: -lin[k] / nv[k])
            r, s = -lin[j], lin[i]
            g = gcd(r, s)
            r, s = r // g, s // g
            tree.append([i, j, r, s])
            a, b = split_cell(c, m, i, j, r, s)
            st.append(b)
            st.append(a)
            gst += [False, False]
            continue
        ray = None
        cp = test_P(c, m, case)
        if all(min(v) >= 0 for v in cp):
            tree.append('p')
            continue
        x = cexf(c)
        if x is not None:
            return 'cex', x
        if stats['uselp'] and any(q is not None for q in c.cons) and c.depth % stats['uselp'] == 0:
            stats['ray'] = None
            nd = mult_lp(c, m, case, stats)
            if nd:
                tree.append(nd)
                continue
            ray = stats['ray']
            if ray:
                tot = sum(y for _, y in ray)
                x = cexf(c, [sum(y * e[k] for e, y in ray) / tot for k in range(m)])
                if x is not None:
                    return 'cex', x
        i, j, r, s = (ray and RAY and nodes % RAY == 0 and ray_edge(c, m, ray)) or choose_edge(c, m, case.D, cp)
        tree.append([i, j, r, s])
        a, b = split_cell(c, m, i, j, r, s)
        st.append(b)
        st.append(a)
        gst += [False, False]
    stats['nodes'] = stats.get('nodes', 0) + nodes
    return 'ok', tree


def make_cex(chart, num, case, lam, side, C1f):
    """floating point search for a violation of the current bound at vertices and centre"""
    ch = chart
    f = num.f[side]
    si = ch.mo - 1
    insign = {i: s for i, s in case.signs.items()}

    def fn(c, wt=None):
        m = ch.m
        pts = []
        nv = [max(1, max(map(abs, v))) for v in c.V]
        hat = [[a / n for a in v] for v, n in zip(c.V, nv)]
        pts.append([sum(h[k] for h in hat) for k in range(m)])
        if c.depth:
            pts += hat
        if wt is not None:
            pts = [[sum(a * h[k] for a, h in zip(wt, hat)) for k in range(m)]]
        for p in pts:
            if ch.x0:
                if p[0] <= 0:
                    continue
                q = [a / p[0] for a in p[1:]]
            else:
                q = p
            x = [1.0] * ch.nv
            for v, i in zip(q, ch.cone):
                x[i] = v * insign.get(i, 1)
            ok = all(x[i] > 1e-12 or i in insign for i in range(ch.nv))
            if not ok:
                continue
            v = f(x)
            if v is None:
                continue
            S = x[ch.nout - 1]
            L = lam(p[:ch.mo]) / (p[0] if ch.x0 else 1.0)
            bound = L if side == 'R' else S * C1f - L
            if v > bound + 1e-9 * S:
                return p[:ch.mo], v / S
        return None
    return fn


def fit_phi(V, mo, samples, C1f, si):
    """linear function on the outer cell between the two one-sided suprema.
    samples: (point, A+/S, A-/S).  Returns values at the generators / None, and the margin"""
    # coordinates of samples in terms of generators: supplied as barycentric weights
    A, b = [], []
    n = mo
    shift = 0.0
    # unknown phi_i = value at generator i divided by scale_i; phi in [-B,B]
    scal = [max(map(abs, v)) or 1 for v in V[:mo]]
    Svals = [v[si] / s for v, s in zip(V[:mo], scal)]
    B = 6.0 * (C1f + 1)
    M = 50.0
    for w, S, ap, am in samples:
        # S*ap + t*S <= sum w_i phi_i <= S*C1f - S*am - t*S ;  phi_i = p_i - B ; t = tt - M
        sw = sum(w)
        if ap is not None:
            A.append([-x for x in w] + [S])
            b.append(-S * ap - B * sw + M * S)
        if am is not None:
            A.append(list(w) + [S])
            b.append(S * C1f - S * am + B * sw + M * S)
    if any(q < 0 for q in b):
        return None, -1
    for i in range(n):
        A.append([float(i == j) for j in range(n)] + [0.0])
        b.append(2 * B)
    v, x = lp_max(A, b, [0.0] * n + [1.0])
    if x is None:
        return None, -1
    t = v - M
    return [(x[i] - B) * scal[i] for i in range(n)], t


def outer_work(job):
    """try to certify one outer cell; returns ('leaf', leaf, stats) or ('split', reason, stats)"""
    chart, num, V, cases, so, C1, limit, deadline, uselp = job
    m, mo = chart.m, chart.mo
    si = mo - 1
    C1p = c1_pair(C1)
    C1f = C1p[0] / C1p[1]
    rnd = random.Random(3)
    scal = [max(map(abs, v)) or 1 for v in V[:mo]]
    hat = [[x / s for x in v[:mo]] for v, s in zip(V[:mo], scal)]
    samples = []

    def add(w):
        p = [sum(a * h[k] for a, h in zip(w, hat)) for k in range(mo)]
        x = num.full(so, p)
        if x is None or not x[chart.nout - 1] > 0 or any(x[i] == 0 for i in range(chart.nout) if i not in chart.free):
            return
        if num.speed2(x) > x[chart.nout - 1] * (1 + 1e-12):
            return
        a = num.sup('R', x, 1)
        b = num.sup('L', x, 1)
        S = x[chart.nout - 1]
        samples.append((w, p[si], a[0] / S if a else None, b[0] / S if b else None))
    for i in range(mo):
        w = [.0005] * mo
        w[i] = 1.0
        add(w)
        w = [1.0] * mo
        w[i] = .0005
        add(w)
        for j in range(i):
            w = [.0005] * mo
            w[i] = w[j] = .5
            add(list(w))
            for q in (.25, .75):
                w[i] = q
                w[j] = 1 - q
                add(list(w))
    add([1.0] * mo)
    for _ in range(4):
        add([rnd.random() for _ in range(mo)])
    stats = {'uselp': uselp}
    old = {}
    order = list(range(len(cases)))
    for rounds in range(12):
        phi, t = fit_phi(V, mo, samples, C1f, si)
        # pointwise best margin, to judge what is lost by linearity
        pw = min([(C1f - a - b) / 2 for _, _, a, b in samples if a is not None and b is not None] or [1])
        if phi is None or t < .35 * pw or (t < 1e-7 and not (C1 == 'infinity' and t > -1e-9)):
            return 'split', 'margin %.4f of %.4f' % (t, pw), stats
        den = 1 << 20
        lin = [round(p * den) for p in phi]
        bad = None
        if C1 == 'infinity' and abs(t) < 1e-6:
            fs = [Fr(p).limit_denominator(1000) for p in phi]
            den = math.lcm(*[f.denominator for f in fs])
            lin = [int(f * den) for f in fs]
        for n in order:
            case = cases[n]
            side = case.id[0]
            Slin = [V[i][si] for i in range(mo)]
            P = make_P(m, mo, case, lin, den, side, Slin, C1p)
            # evaluate the linear function at a cone point through the generators
            inv = solve_inv(V, mo)

            def lam(p, inv=inv, lin=lin):
                w = [sum(a * b for a, b in zip(r, p)) for r in inv]
                return sum(a * b for a, b in zip(w, lin)) / den
            r, z = prove(m, case, root_cell(V, m, case, P), make_cex(chart, num, case, lam, side, C1f),
                         limit, stats, deadline, old.get(n))
            if r == 'ok':
                old[n] = z
                continue
            order.remove(n)
            order.insert(0, n)
            bad = (r, z, side, inv)
            if r == 'limit':
                stats['stuck'] = (case.id, z.V)
            break
        if bad is None:
            return 'leaf', dict(phi=lin, den=den, trees=[old[n] for n in range(len(cases))]), stats
        r, z, side, inv = bad
        if r == 'limit':
            return 'split', 'limit', stats
        p, v = z
        w = [sum(a * b for a, b in zip(row, p)) for row in inv]
        w = [a * s for a, s in zip(w, scal)]
        sw = sum(w)
        w = [max(a / sw, 0.0) for a in w]
        pp = [sum(a * h[k] for a, h in zip(w, hat)) for k in range(mo)]
        n0 = len(samples)
        add(w)
        if len(samples) == n0:
            samples.append((w, pp[si], v if side == 'R' else None, v if side == 'L' else None))
        else:
            q = samples[-1]
            samples[-1] = (q[0], q[1], max(q[2] if q[2] is not None else -9, v if side == 'R' else -9),
                           max(q[3] if q[3] is not None else -9, v if side == 'L' else -9))
    return 'split', 'cex rounds', stats


def solve_inv(V, mo):
    """inverse transpose: weights of the generators for an outer point (floats)"""
    M = [[Fr(V[j][i]) for j in range(mo)] + [Fr(int(i == k)) for k in range(mo)] for i in range(mo)]
    for c in range(mo):
        p = next(i for i in range(c, mo) if M[i][c])
        M[c], M[p] = M[p], M[c]
        x = M[c][c]
        M[c] = [a / x for a in M[c]]
        for i in range(mo):
            if i != c and M[i][c]:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[c])]
    return [[float(x) for x in r[mo:]] for r in M]


# =====================================================================
# 7. derive: driver over the outer cells
# =====================================================================
class _Done:
    """result of a cell worked on in this process, with the interface of an asynchronous result"""
    def __init__(self, r):
        self.r = r

    def ready(self):
        return True

    def get(self):
        return self.r


def _work(job):
    V, cases, so, C1, limit, secs = job
    try:
        r = outer_work((_G['chart'], _G['num'], V, cases, so, C1, limit, time.time() + secs, 1))
    except (Bad, ZeroDivisionError, OverflowError) as e:
        r = ('split', 'error %s' % e, {})
    return r


def outer_cut(chart, node):
    """('x', i) cell excluded by outer constraint i; ('cut', split) ; None"""
    V, cs = node
    cut = None
    for i in outer_only(chart, cs[0]):
        D, q = cs[0].cons[i]
        v = q[0][1]
        if max(v) <= 0 and min(v) < 0:
            return 'x', i
        if D == 1 and min(v) < 0 and cut is None:
            mo = chart.mo
            nv = [max(x) or 1 for x in V[:mo]]
            a = max((k for k in range(mo) if v[k] > 0), key=lambda k: v[k] / nv[k])
            b = max((k for k in range(mo) if v[k] < 0), key=lambda k: -v[k] / nv[k])
            r, s = -v[b], v[a]
            g = gcd(r, s)
            cut = [a, b, r // g, s // g]
    return ('cut', cut) if cut else None


def long_edge(chart, V):
    mo = chart.mo
    if mo < 2:
        return None
    nv = [max(v) for v in V[:mo]]
    _, i, j = max((max(abs(a / nv[i] - b / nv[j]) for a, b in zip(V[i], V[j])), i, j)
                  for i in range(mo) for j in range(i))
    f = ratio_of(nv[j], nv[i])
    return [i, j, f.numerator, f.denominator]


def assemble(tree, noct):
    out = []
    for o in range(noct):
        toks = []
        st = [(o, '')]
        while st:
            k = st.pop()
            t = tree[k]
            toks.append(t)
            if isinstance(t, list):
                st.append((o, k[1] + '1'))
                st.append((o, k[1] + '0'))
        out.append(toks)
    return out


def target_for(u):
    """a short number a little below the failing case"""
    t = u - Fr(17, 2000) if u >= Fr(2, 5) else u * Fr(49, 50)
    q = 1000
    while q * t < 100:
        q *= 10
    return Fr((t.numerator * q) // t.denominator, q)


def just_below(c):
    q = 10000
    while q * c < 1000:
        q *= 10
    return Fr(-((-c.numerator * q) // c.denominator) - 1, q)


def derive(path, out, slice_s=None, total=1500, log=print, target=None):
    import pickle
    import multiprocessing as mp
    raw = json.load(open(path))
    pb = Problem(raw)
    T0 = time.time()
    stf = out + '.state'
    st = None
    if slice_s and os.path.exists(stf):
        st = pickle.load(open(stf, 'rb'))
        if st['raw'] != raw:
            st = None
    if st is None:
        st = dict(raw=raw, spent=0.0, charts=None, tree={}, front=None, leafC={}, level=0,
                  round=0, nodes={}, best=None)
    cert = dict(lower=None, upper=None)

    def save():
        st['spent'] += time.time() - save.t
        save.t = time.time()
        if slice_s:
            pickle.dump(st, open(stf + '.tmp', 'wb'))
            os.replace(stf + '.tmp', stf)
    save.t = T0

    def finish():
        json.dump(cert, open(out, 'w'))
        if slice_s and os.path.exists(stf):
            os.remove(stf)
        for k in ('lower', 'upper'):
            c = cert[k]
            log('%s: %s' % (k, c['value'] if c else 'null (%s)' % cert.get(k + '_reason')))
        return 0
    if st['charts'] is None:
        try:
            st['charts'] = [d for _, d in find_charts(pb, log)[:3]]
        except Unsupported as e:
            cert['lower_reason'] = cert['upper_reason'] = str(e)
            return finish()
        d = st['charts'][0]
        log('chart: ' + json.dumps({k: v for k, v in d.items()}))
        up, ratio, _ = find_upper(pb, Num(Chart(pb, d)), log)
        st['upper'], st['ratio'] = up, ratio
        save()
    up, ratio = st['upper'], st['ratio']
    cert['upper'] = up
    if up is None:
        cert['upper_reason'] = 'the numerical search found no step that makes the component nonpositive (smallest lam*S seen: %s)' % (ratio or 'none')
    else:
        log('failing case at lam*S = %s' % up['value'])
    d = st['charts'][0]
    chart = Chart(pb, d)

    def trivial(why):
        if st['best']:
            cert['lower'] = st['best']
            cert['lower_note'] = 'a larger number was not reached: ' + why
            log(cert['lower_note'])
            return finish()
        try:
            speed_positive(chart)
            cert['lower'] = dict(value='0', kind='zero', chart=d)
            cert['lower_note'] = why
        except Bad as e:
            cert['lower_reason'] = why + '; the bound 0 is not certified either: ' + str(e)
        return finish()
    if up and Fr(up['value']) <= Fr(1, 100):
        return trivial('failing cases exist for arbitrarily small numbers seen; 0 is within 0.01 of the upper number')
    # rounds: a loose number for the whole domain first, then larger ones, each round starting from
    # the cells of the round before.  Within a round the later entries are fallbacks.
    if up:
        u = Fr(up['value'])
        pct = lambda k: str(Fr(int(u * k * 10000), 1000000))
        rounds = [[pct(60), pct(35), pct(10), pct(2)], [pct(85)], [pct(94)], [pct(97)], [str(target_for(u))]]
    elif ratio:
        rounds = [[str(Fr(int(ratio * k * 1000), 1000)) for k in (.98, .9, .5, .1)]]
    else:
        rounds = [['infinity', '1000', '10', '1']]
    if target:
        rounds = [[target] + [l for l in rounds[0] if l != 'infinity' and (target == 'infinity' or Fr(l) < Fr(target))]]
    levels = rounds[st['round']]
    t = time.time()
    built = build_all(chart)
    log('cone dimension %d (shared %d); orthants x cases: %s; first target %s' % (
        chart.m, chart.mo, [len(c) for _, c in built], levels[0]))
    _G.update(chart=chart, num=Num(chart))
    tree = st['tree']
    if st['front'] is None:
        st['front'] = {(o, ''): (unit(chart.m), cases) for o, (_, cases) in enumerate(built)}
    front = st['front']
    pool = mp.get_context('fork').Pool(1)      # this process works on cells too: two processes in all
    running = {}
    nl = 0
    lastlog = lastsave = time.time()
    code = None
    try:
        while True:
            if not front and not running:
                cs = set(st['leafC'].values())
                if cs == {'infinity'}:
                    C1, val = 'infinity', 'infinity'
                else:
                    C = min(Fr(c) for c in cs if c != 'infinity')
                    C1, val = str(C), str(just_below(C))
                new = dict(value=val, kind='cells', chart=d, proved_for=C1, outer=assemble(tree, len(built)))
                try:
                    check_lower(pb, new, 1)
                except Bad as e:
                    code = 'assembled certificate failed its check: %s' % e
                    break
                finally:
                    _G.update(chart=chart, jobs=None, C1=None)
                st['best'] = cert['lower'] = new
                log('%6.0f s: all cells certified at %s' % (st['spent'] + time.time() - save.t, C1))
                json.dump(cert, open(out, 'w'))
                if st['round'] == len(rounds) - 1:
                    code = 'done'
                    break
                st['round'] += 1
                st['level'] = 0
                levels = rounds[st['round']]
                front.update(st['nodes'])
                st['nodes'] = {}
                st['leafC'] = {}
            now = time.time()
            el = st['spent'] + now - save.t
            while st['level'] < len(levels) - 1 and el > total * (st['level'] + 1) / len(levels):
                st['level'] += 1
                log('time %.0f s: continuing with the smaller target %s for %d open cells' % (el, levels[st['level']], len(front)))
            if el > total:
                code = 'time limit of %d s reached with %d open outer cells' % (total, len(front))
                break
            if slice_s and now - T0 > slice_s:
                code = 'slice'
                break
            keys = [k for k in front if k not in running]
            keys.sort(key=lambda k: len(k[1]))
            for n, k in enumerate(keys):
                # up to two cells for the worker (one waits), then one for this process
                inline = len(running) >= 2 or len(running) == 1 and n == len(keys) - 1
                node = front[k]
                c = outer_cut(chart, node)
                if c:
                    if c[0] == 'x':
                        tree[k] = c[1]
                        del front[k]
                    else:
                        tree[k] = c[1]
                        a, b = split_outer(node, chart.m, *c[1])
                        del front[k]
                        front[(k[0], k[1] + '0')] = a
                        front[(k[0], k[1] + '1')] = b
                    break
                C1 = levels[st['level']]
                secs = min(20 + 2 * len(k[1]), max(10, total * .08))
                secs = min(secs, max(1, total - el))
                if slice_s:
                    secs = min(secs, max(1, slice_s - (now - T0)))
                job = (node[0], node[1], built[k[0]][0], C1, 1500, secs)
                if inline:
                    running[k] = (_Done(_work(job)), C1)
                    break
                running[k] = (pool.apply_async(_work, (job,)), C1)
            else:
                time.sleep(.02)
            for k in list(running):
                r, C1 = running[k]
                if not r.ready():
                    continue
                del running[k]
                kind, x, stats = r.get()
                stats.pop('stuck', None)
                stats.pop('ray', None)
                if kind == 'leaf':
                    tree[k] = x
                    st['leafC'][k] = C1
                    st['nodes'][k] = front[k]
                    del front[k]
                    nl += 1
                else:
                    if x == 'limit':
                        st['nlim'] = st.get('nlim', 0) + 1
                    e = long_edge(chart, front[k][0])
                    if e is None:
                        if st['level'] < len(levels) - 1:
                            st['level'] += 1
                            continue
                        code = 'the only outer cell could not be certified: ' + x
                        break
                    a, b = split_outer(front[k], chart.m, *e)
                    tree[k] = e
                    del front[k]
                    front[(k[0], k[1] + '0')] = a
                    front[(k[0], k[1] + '1')] = b
                if VERBOSE:
                    log('%6.0f %s %s %s %s' % (st['spent'] + time.time() - save.t, k, kind, '' if kind == 'leaf' else x, stats))
            if code:
                break
            if time.time() - lastlog > 60:
                lastlog = time.time()
                log('%6.0f s: %d certified leaves, %d open, given up on time %d' % (
                    st['spent'] + time.time() - save.t, len(st['leafC']), len(front), st.get('nlim', 0)))
            if time.time() - lastsave > 30:
                lastsave = time.time()
                save()
    finally:
        pool.terminate()
    if code == 'slice':
        save()
        log('slice finished, state saved: %d certified leaves, %d open; run the same command again' % (len(st['leafC']), len(front)))
        return 3
    if code == 'done':
        cert['lower'] = st['best']
        return finish()
    return trivial(code)


VERBOSE = False


# =====================================================================
# 8. check and command line
# =====================================================================
PASSED, FAILED, NO_UPPER, NO_LOWER, CONDITIONAL = 0, 1, 4, 5, 6      # exit codes, see the top of the file


def exact(x, where):
    """refuses everything but integers, strings, lists and objects: a JSON float has been rounded"""
    if type(x) is dict:
        for k, v in x.items():
            exact(v, '%s.%s' % (where, k))
    elif type(x) is list:
        for i, v in enumerate(x):
            exact(v, '%s[%d]' % (where, i))
    elif type(x) not in (int, str):
        raise Bad('%s: %r is not allowed here (write numbers as integers or strings)' % (where, x))


def no_duplicates(pairs):
    d = dict(pairs)
    if len(d) != len(pairs):
        raise Bad('a JSON object has the same key twice')
    return d


PROBLEM_KEYS = {'state', 'parameters', 'domain', 'flux', 'numerical_flux', 'speed', 'pair_hypotheses', 'keep_positive'}


def check_form(raw, cert):
    """the shape of both files, where the later code would otherwise guess or ignore something"""
    if type(raw) is not dict or type(cert) is not dict:
        raise Bad('problem and certificate must be JSON objects')
    exact(raw, 'problem')
    if set(raw) - PROBLEM_KEYS:
        raise Bad('problem: unknown entry %s' % sorted(set(raw) - PROBLEM_KEYS))
    st, dom, par = raw['state'], raw.get('domain', {}), raw.get('parameters', {})
    if type(st) is not list or len(st) != 2:
        raise Bad('problem: exactly two state components are supported')
    if type(dom) is not dict or type(par) is not dict:
        raise Bad('problem: domain and parameters must be objects')
    for n in st + list(par):
        if type(n) is not str or not re.fullmatch(r'[A-Za-z_]\w*', n) or n in ('sqrt', 'abs', 'min', 'max'):
            raise Bad('problem: bad name %r' % (n,))
    for n in dom:
        if n not in st and n not in par:
            raise Bad('problem: domain entry for the undeclared name %r' % n)
        if n in par and dom[n] != par[n]:
            raise Bad('problem: %r is declared twice' % n)
    for k in ('flux', 'numerical_flux'):
        if k in raw and (type(raw[k]) is not list or len(raw[k]) != 2):
            raise Bad('problem: %s needs one entry for each state component' % k)
    if type(raw.get('pair_hypotheses', [])) is not list:
        raise Bad('problem: pair_hypotheses must be a list')
    for side in ('lower', 'upper'):
        c = cert.get(side)
        if c is None:
            continue
        if type(c) is not dict:
            raise Bad('%s must be an object or null' % side)
        if side == 'lower':
            if type(c.get('chart')) is not dict or type(c['chart'].get('x0')) is not bool:
                raise Bad('chart: x0 must be true or false')
            c = dict(c, chart={k: v for k, v in c['chart'].items() if k != 'x0'})
        elif type(c.get('states')) is not list or len(c['states']) != 3:
            raise Bad('failing case: exactly three states are needed')
        exact(c, side)


def positive(e, pos):
    """e is built from positive numbers and variables declared positive by + * / powers and roots only;
    then it is defined, continuous and positive on the whole declared domain"""
    k = e[0]
    if k == 'num':
        return e[1] > 0
    if k == 'var':
        return pos.get(e[1], False)
    if k in ('+', '*', '/'):
        return positive(e[1], pos) and positive(e[2], pos)
    if k in ('pow', 'sqrt'):
        return positive(e[1], pos)
    return False


def guarded(e):
    """every divisor and every radicand in e"""
    if e[0] == '/':
        yield 'divisor', e[2]
    elif e[0] == 'pow' and e[2] < 0:
        yield 'divisor', e[1]
    elif e[0] == 'sqrt':
        yield 'radicand', e[1]
    for x in e[1:]:
        if isinstance(x, tuple):
            yield from guarded(x)


def show(e):
    k = e[0]
    if k in ('num', 'var'):
        return str(e[1])
    if k == 'neg':
        return '(-%s)' % show(e[1])
    if k == 'pow':
        return '%s^(%d)' % (show(e[1]), e[2])
    if k in ('sqrt', 'abs'):
        return '%s(%s)' % (k, show(e[1]))
    if k in ('min', 'max'):
        return '%s(%s, %s)' % (k, show(e[1]), show(e[2]))
    return '(%s %s %s)' % (show(e[1]), k, show(e[2]))


def irregular(pb):
    """the divisors and radicands not shown positive by `positive`, in all fluxes (also the entries that
    do not enter the claim), the speed and the hypotheses.  Empty: every formula is defined and
    continuous on the whole declared domain, and the admissible set is open (ARGUMENT.md, step 0)"""
    raw = pb.raw
    par = {p: pb.pos[p] for p in pb.params}
    cell = dict(par, **{s: pb.pos[s] for s in pb.state})
    pair = dict(par, **{s + x: pb.pos[s] for s in pb.state for x in 'LR'})
    out = []
    for where, texts, pos in (('flux', raw.get('flux', []), cell),
                              ('numerical_flux', raw['numerical_flux'], pair),
                              ('speed', [raw['speed']], cell),
                              ('pair_hypotheses', raw.get('pair_hypotheses', []), pair)):
        for text in texts:
            e = parse(text)
            if names(e) - set(pos):
                raise Bad('problem: unknown name in %s' % where)
            for kind, x in guarded(e):
                line = '%s in %s: %s' % (kind, where, show(x))
                if not positive(x, pos) and line not in out:
                    out.append(line)
    return out


def check(path, cpath, log=print):
    try:
        raw, cert = [json.load(open(p), object_pairs_hook=no_duplicates) for p in (path, cpath)]
    except Exception as e:
        log('CHECK FAILED: %s: %s' % (type(e).__name__, e))
        return FAILED
    return check_data(raw, cert, log)


def check_data(raw, cert, log=print):
    try:
        check_form(raw, cert)
        pb = Problem(raw)
        lo, up = cert.get('lower'), cert.get('upper')
        bad = irregular(pb)
        a = b = None
        if lo is None:
            log('lower: null (%s)' % cert.get('lower_reason'))
        else:
            a, n = check_lower(pb, lo)
            log('lower = %s   %s (%d leaf cells)' % (a, 'proved only under the condition below' if bad else 'certified', n))
        if up is None:
            log('upper: null (%s)' % cert.get('upper_reason'))
        else:
            b = check_upper(pb, up)
            log('upper = %s   certified by the failing case' % b)
        if a is not None and b is not None:
            if a == 'infinity' or not a < b:
                raise Bad('lower and upper contradict each other')
            log('upper - lower = %s' % (b - a))
        if a is None:
            log('CHECK INCOMPLETE: no lower number' + ('' if b is None else '; only the upper number is certified'))
            return NO_LOWER
        if bad:
            log('conditional: domain regularity not shown')
            log('  condition for the lower number: every admissible point is a limit of interior points of the')
            log('  admissible set, and at admissible data these are nonzero (divisor) or nonnegative (radicand):')
            for x in bad:
                log('  ' + x)
            if b is None:
                log('  and there is no upper number')
            return CONDITIONAL
        if b is None:
            log('CHECK INCOMPLETE: no upper number; only the lower number is certified')
            return NO_UPPER
        log('CHECK PASSED')
        return PASSED
    except Exception as e:
        log('CHECK FAILED: %s: %s' % (type(e).__name__, e))
        return FAILED


# ---------------------------------------------------------------------
# problems of our own with C* known by hand (see the docstring)
# ---------------------------------------------------------------------
def _p(state, params, flux, speed, hyp=()):
    return {"state": state, "parameters": {k: "positive" for k in params}, "domain": {state[0]: "positive"},
            "numerical_flux": [flux, "0"], "speed": speed, "pair_hypotheses": list(hyp), "keep_positive": state[0]}


_LO, _HI = "min(0,min(vL/yL,vR/yR)-e)", "max(0,max(vL/yL,vR/yR)+e)"
_LK = "min(0,min(pL/rL-sqrt(k*rL),pR/rR-sqrt(k*rR)))"
_HK = "max(0,max(pL/rL+sqrt(k*rL),pR/rR+sqrt(k*rR)))"

TESTS = {
    'rusanov': (_p(["r", "q"], ["a"],
                   "(qL+qR)/2 - max(abs(qL/rL)+a, abs(qR/rR)+a)*(rR-rL)/2", "abs(q/r)+a"), Fr(1)),
    'rusanov2': (_p(["n", "w"], ["c"],
                    "(wL+wR)/2 - max(abs(wL/nL)+c, abs(wR/nR)+c)*(nR-nL)", "abs(w/n)+c"), Fr(1, 2)),
    'upwind': (_p(["b", "z"], ["k"], "max(zL,0)+min(zR,0)", "abs(z/b)+k"), Fr(1)),
    'central': (_p(["b", "z"], ["k"], "(zL+zR)/2", "abs(z/b)+k"), Fr(0)),
    'constant': (_p(["b", "z"], ["k"], "0*zL", "abs(z/b)+k"), 'infinity'),
    'roots': (_p(["h", "m"], ["g"],
                 "(mL+mR)/2 - max(abs(mL/hL)+sqrt(g*hL), abs(mR/hR)+sqrt(g*hR))*(hR-hL)/2",
                 "abs(m/h)+sqrt(g*h)"), Fr(1)),
    'names': (_p(["p", "S"], ["R"],
                 "(SL+SR)/2 - max(abs(SL/pL)+sqrt(R*pL), abs(SR/pR)+sqrt(R*pR))*(pR-pL)/2",
                 "abs(S/p)+sqrt(R*p)"), Fr(1)),
    'names2': (_p(["L", "p"], ["S"],
                  "(pL+pR)/2 - max(abs(pL/LL)+S, abs(pR/LR)+S)*(LR-LL)/2", "abs(p/L)+S"), Fr(1)),
    'hllroots': (_p(["r", "p"], ["k"],
                    "(%s*pL - %s*pR + %s*%s*(rR-rL))/(%s-%s)" % (_HK, _LK, _LK, _HK, _HK, _LK),
                    "abs(p/r)+sqrt(k*r)"), Fr(1)),
    'hll': (_p(["y", "v"], ["e"],
               "(%s*vL - %s*vR + %s*%s*(yR-yL))/(%s-%s)" % (_HI, _LO, _LO, _HI, _HI, _LO), "abs(v/y)+e"), Fr(1)),
}


def selftest(only=(), secs=240):
    import tempfile, copy
    bad = []

    def expect(name, cond):
        print('%-58s %s' % (name, 'ok' if cond else 'FAILED'), flush=True)
        if not cond:
            bad.append(name)
    quiet = lambda s: None
    certs = {}
    with tempfile.TemporaryDirectory() as td:
        for nm, (raw, cs) in TESTS.items():
            if only and nm not in only:
                continue
            f, c = os.path.join(td, nm + '.json'), os.path.join(td, nm + '.cert')
            json.dump(raw, open(f, 'w'))
            t = time.time()
            derive(f, c, None, secs, quiet)
            t1 = time.time()
            cert = certs[nm] = json.load(open(c))
            rc = check(f, c, quiet)
            v = [None if cert[k] is None else cert[k]['value'] for k in ('lower', 'upper')]
            print('%s: C* = %s by hand, bracket %s, derive %.1f s, check %.1f s, check exit %d' % (
                nm, cs, v, t1 - t, time.time() - t1, rc), flush=True)
            if cs == 'infinity':
                expect(nm + ': lower infinite, no failing case', v == ['infinity', None] and rc == 0)
            else:
                expect(nm + ': check passes', rc == 0)
                expect(nm + ': lower <= C* <= upper', None not in v and Fr(v[0]) <= cs <= Fr(v[1]))
                expect(nm + ': upper - lower <= 0.01', None not in v and Fr(v[1]) - Fr(v[0]) <= Fr(1, 100))
    if 'rusanov' in certs and certs['rusanov']['lower'] and certs['rusanov']['upper']:
        raw, cert = TESTS['rusanov'][0], certs['rusanov']

        def mut(fn, side=None):
            c = copy.deepcopy(cert)
            fn(c)
            if side:
                c[side] = None          # test the other side alone
            msgs = []
            return check_data(raw, c, msgs.append), msgs

        def raised(c, k=1):
            c['lower'].update(value='101/100', proved_for='1011/1000')

        def swapped(c):
            c['upper']['states'][2] = dict(c['upper']['states'][1])

        def smaller(c):
            c['upper']['value'] = '99/100'
        rc, m = mut(raised, 'upper')
        expect('rejects lower raised above C* (%s)' % m[-1][:60], rc == 1)
        rc, m = mut(swapped, 'lower')
        expect('rejects a changed failing state (%s)' % m[-1][:60], rc == 1)
        rc, m = mut(smaller, 'lower')
        expect('rejects a lowered upper (%s)' % m[-1][:60], rc == 1)
        r2 = copy.deepcopy(raw)
        r2['numerical_flux'][0] = r2['numerical_flux'][0].replace('*(rR-rL)/2', '*(rR-rL)*3/4')
        for side in ('lower', 'upper'):
            c = copy.deepcopy(cert)
            c['upper' if side == 'lower' else 'lower'] = None
            msgs = []
            rc = check_data(r2, c, msgs.append)
            if side == 'lower':         # C* is 2/3 for the changed flux
                expect('rejects the lower proof against a changed flux (%s)' % msgs[-1][:60], rc == 1)
        r3 = copy.deepcopy(raw)
        r3['numerical_flux'][0] = r3['numerical_flux'][0].replace('*(rR-rL)/2', '*(rR-rL)/4')
        msgs = []
        expect('rejects the whole certificate against another flux', check_data(r3, cert, msgs.append) == 1)
    print('SELFTEST ' + ('FAILED: ' + '; '.join(bad) if bad else 'PASSED'))
    return 1 if bad else 0


def main(av):
    global VERBOSE
    import argparse
    ap = argparse.ArgumentParser(description='certified CFL bound for positivity')
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('derive')
    p.add_argument('file')
    p.add_argument('-o', required=True)
    p.add_argument('--slice', type=float, help='stop after so many seconds, keep a state file, exit code 3; repeat to go on')
    p.add_argument('--time', type=float, default=1500, help='total search time in seconds')
    p.add_argument('--target', help='first number to try instead of one just below the failing case')
    p.add_argument('-v', action='store_true')
    p = sp.add_parser('check')
    p.add_argument('file')
    p.add_argument('cert')
    p = sp.add_parser('selftest')
    p.add_argument('only', nargs='*')
    a = ap.parse_args(av)
    if a.cmd == 'derive':
        VERBOSE = a.v
        return derive(a.file, a.o, a.slice, a.time, log=lambda s: print(s, flush=True), target=a.target)
    if a.cmd == 'check':
        return check(a.file, a.cert)
    return selftest(a.only)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
