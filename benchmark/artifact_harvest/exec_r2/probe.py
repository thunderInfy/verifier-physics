"""Route (b), round 2: the tagging probe (benchmark/ARTIFACT_PREREG.md s12, 2026-12-04 DESIGN round 2 (b) and the
2026-12-04 AMENDMENT route (b)). Copied from exec_spike/probe.py (EXPLORATORY); the changes are listed at the end.

A step function is run on symbolic values instead of numbers. The step input is the leaf U0, the step size the leaf
`dt`, the step's start time the leaf `t0`; the right-hand side is replaced by `Probe.rhs`, which records its state
argument as stage value U_j and its time argument, and returns a fresh leaf K_j. Arithmetic builds an expression
tree (no flattening), so a stage value can later be read in the form the code wrote it: expanded down to earlier
stage values and dt*K_j (Shu-Osher alpha, beta), or fully (Butcher A, b, c).

Coefficient arithmetic is Python's own: integers enter as Fraction (integer quotients stay exact); a coefficient that
meets a float becomes a float, rounded by IEEE at each operation in the order the tree combines coefficients.

Stage times: c_j is read from the time argument of the call that gives K_{j-1}; that argument must expand to exactly
t0 + c*dt (coefficient of t0 exactly 1, no constant, no other leaf), else the reading raises. A step that passes a
constant (say the literal 0) instead of its start time therefore does not give a c.

Comparisons (`<`, `>`, `min`) are decided only for expressions a + b*dt (+ t0 terms), with numbers a, b, treating dt
as a positive infinitesimal and t0 as 0 (the probe models one step, from t = 0, well inside the integration
interval); anything else raises.

Every coefficient the read produces is either at a position (alpha/beta, A/b, c) or listed in `unmapped` (a stage
whose weights of U0 do not sum to 1 gives u0coef[i]); `unmapped` is how an adapter reports an extra coefficient.

Changes from exec_spike/probe.py: the start-time leaf t0 (the spike passed the number 0, so a step that ignores its
time argument and one that passes the start time read alike); the c reading requires t0 with coefficient 1;
comparisons treat t0 as 0; read() returns `unmapped`; this docstring.
"""
from fractions import Fraction
import numbers

_NUM = (numbers.Number,)


def coef(x):
    """Normalise a coefficient: ints -> Fraction, numpy scalars -> Python numbers, floats stay floats."""
    if isinstance(x, bool):
        return Fraction(int(x))
    if isinstance(x, Fraction):
        return x
    if isinstance(x, numbers.Integral):
        return Fraction(int(x))
    if isinstance(x, float):
        return float(x)
    if isinstance(x, numbers.Rational):
        return Fraction(int(x.numerator), int(x.denominator))
    if isinstance(x, numbers.Real):
        return float(x)
    raise TypeError('unsupported coefficient %r' % (x,))


def is_float(c):
    return isinstance(c, float)


class T:
    """Node of the expression tree."""
    __array_ufunc__ = None      # numpy defers to our reflected operators
    __array_priority__ = 1000

    def __init__(self, op, args):
        self.op = op            # 'leaf' | 'sum' | 'mul' | 'div'
        self.args = args

    # construction helpers
    @staticmethod
    def leaf(key):
        return T('leaf', key)

    def __add__(self, x):
        if isinstance(x, T):
            return T('sum', [(Fraction(1), self), (Fraction(1), x)])
        if isinstance(x, _NUM):
            return T('sum', [(Fraction(1), self), (coef(x), ONE)])
        return NotImplemented

    def __radd__(self, x):
        if isinstance(x, _NUM):
            return T('sum', [(coef(x), ONE), (Fraction(1), self)])
        return NotImplemented

    def __neg__(self):
        return T('sum', [(Fraction(-1), self)])

    def __pos__(self):
        return self

    def __sub__(self, x):
        if isinstance(x, T):
            return T('sum', [(Fraction(1), self), (Fraction(-1), x)])
        if isinstance(x, _NUM):
            return T('sum', [(Fraction(1), self), (-coef(x), ONE)])
        return NotImplemented

    def __rsub__(self, x):
        if isinstance(x, _NUM):
            return T('sum', [(coef(x), ONE), (Fraction(-1), self)])
        return NotImplemented

    def __mul__(self, x):
        if isinstance(x, T):
            return T('mul', (self, x))
        if isinstance(x, _NUM):
            return T('rscale', (self, coef(x)))
        return NotImplemented

    def __rmul__(self, x):
        if isinstance(x, _NUM):
            return T('sum', [(coef(x), self)])
        return NotImplemented

    def __truediv__(self, x):
        if isinstance(x, _NUM) and not isinstance(x, T):
            return T('div', (self, coef(x)))
        return NotImplemented

    def __deepcopy__(self, memo):
        return self             # leaves and trees are immutable; keep identity

    def __copy__(self):
        return self

    # comparisons: only a + b*dt with numbers a, b, dt a positive infinitesimal
    def _key(self):
        d = expand(self, {})
        bad = [k for k in d if k not in ('1', 'dt', 't0')]
        if bad:
            raise TypeError('probe: comparison on a non-time expression %r' % (bad,))
        return (d.get('1', 0), d.get('dt', 0))

    def _cmp(self, x):
        a = self._key()
        b = x._key() if isinstance(x, T) else (x, 0)
        return (a > b) - (a < b)

    def __lt__(self, x): return self._cmp(x) < 0
    def __le__(self, x): return self._cmp(x) <= 0
    def __gt__(self, x): return self._cmp(x) > 0
    def __ge__(self, x): return self._cmp(x) >= 0

    def __bool__(self):
        raise TypeError('probe: truth value of a symbolic value')

    __hash__ = object.__hash__


ONE = T.leaf('1')


def _mul_keys(a, b):
    if a == '1':
        return b
    if b == '1':
        return a
    if a == 'dt' and isinstance(b, tuple) and b[0] == 'K':
        return ('dtK', b[1])
    if b == 'dt' and isinstance(a, tuple) and a[0] == 'K':
        return ('dtK', a[1])
    raise TypeError('probe: nonlinear product %r * %r' % (a, b))


def _scale(d, c):
    return {k: v * c for k, v in d.items()}


def expand(node, stops, top=True):
    """Expand a tree into {basis key: coefficient}. `stops` maps id(node) -> stage index; such nodes (other than the
    top one) become ('U', j)."""
    if not isinstance(node, T):
        return {'1': coef(node)}
    if not top and id(node) in stops:
        return {('U', stops[id(node)]): Fraction(1)}
    op, args = node.op, node.args
    if op == 'leaf':
        if args == 'U0':
            return {('U', 0): Fraction(1)}
        return {args: Fraction(1)}
    out = {}
    if op == 'sum':
        for c, child in args:
            for k, v in expand(child, stops, False).items():
                out[k] = out[k] + c * v if k in out else c * v
        return out
    if op == 'rscale':
        child, c = args
        return {k: v * c for k, v in expand(child, stops, False).items()}
    if op == 'div':
        child, n = args
        return {k: v / n for k, v in expand(child, stops, False).items()}
    if op == 'mul':
        a = expand(args[0], stops, False)
        b = expand(args[1], stops, False)
        for ka, va in a.items():
            for kb, vb in b.items():
                k = _mul_keys(ka, kb)
                v = va * vb
                out[k] = out[k] + v if k in out else v
        return out
    raise TypeError(op)


class Probe:
    """Holds the tagging right-hand side and reads the scheme out after the step ran."""

    def __init__(self):
        self.U0 = T.leaf('U0')
        self.dt = T.leaf('dt')
        self.t0 = T.leaf('t0')
        self.calls = []          # (state node, time value)
        self.stage_of = {}       # id(state node) -> stage index (first call that received it)

    def rhs(self, u, t=None, *rest, **kw):
        j = len(self.calls)
        self.calls.append((u, t))
        if isinstance(u, T) and id(u) not in self.stage_of:
            self.stage_of[id(u)] = j
        return T.leaf(('K', j))

    def read(self, final):
        """Return dict with shu_osher and butcher readings (exact strings) of the step whose result is `final`."""
        s = len(self.calls)
        stops = dict(self.stage_of)
        # the step input U0 may arrive as the leaf itself (key ('U',0) already)
        stages = [u for u, _ in self.calls] + [final]
        so, bu = {}, {}
        for i, node in enumerate(stages):
            if i == 0 and node is not self.U0 and not (isinstance(node, T) and node.op == 'leaf' and node.args == 'U0'):
                d = expand(node, {}, True)
                if set(d) != {('U', 0)} or d[('U', 0)] != 1:
                    raise ValueError('first stage is not the step input: %r' % (d,))
            if i == 0:
                continue
            d = expand(node, stops, True)
            for k, v in d.items():
                if v == 0:
                    continue
                if isinstance(k, tuple) and k[0] == 'U':
                    so['alpha[%d][%d]' % (i, k[1])] = v
                elif isinstance(k, tuple) and k[0] == 'dtK':
                    so['beta[%d][%d]' % (i, k[1])] = v
                else:
                    raise ValueError('stage %d has a term %r outside the linear form' % (i, k))
            full = expand(node, {}, True)
            for k, v in full.items():
                if v == 0:
                    continue
                if k == ('U', 0):
                    if v != 1:                  # inconsistent stage (weights of U0 do not sum to 1): reported
                        bu['u0coef[%d]' % i] = v
                elif isinstance(k, tuple) and k[0] == 'dtK':
                    if i < s:
                        bu['A[%d][%d]' % (i + 1, k[1] + 1)] = v
                    else:
                        bu['b[%d]' % (k[1] + 1)] = v
                else:
                    raise ValueError('stage %d expands to a term %r outside the linear form' % (i, k))
        cs = {}
        for j, (_, t) in enumerate(self.calls):
            if t is None:
                continue
            d = expand(t, {}, True) if isinstance(t, T) else {'1': coef(t)}
            extra = [k for k in d if k not in ('1', 'dt', 't0')]
            if extra:
                raise ValueError('time argument of call %d has %r' % (j, extra))
            if d.get('1', 0) != 0:
                raise ValueError('time argument of call %d has a nonzero constant part' % j)
            if d.get('t0', 0) != 1:
                raise ValueError('time argument of call %d is not t0 + c*dt (coefficient of t0: %r)'
                                 % (j, d.get('t0', 0)))
            cs[j] = d.get('dt', Fraction(0))
        for j, v in cs.items():
            so['c[%d]' % (j + 1)] = v          # round-1 Shu-Osher layout: c[j+1] belongs to the call giving K_j
            bu['c[%d]' % (j + 1)] = v          # Butcher: c_i of stage i (1-based) = time of call i-1
        unmapped = {k: bu.pop(k) for k in sorted(bu) if k.startswith('u0coef')}
        return {'stages': s, 'shu_osher': so, 'butcher': bu, 'unmapped': unmapped,
                'c_calls': len(cs), 'calls': len(self.calls)}


def exact(v):
    """JSON form of a coefficient: exact rational string, and whether it is a float."""
    if isinstance(v, float):
        f = Fraction(v)
        return {'value': '%d/%d' % (f.numerator, f.denominator), 'float': True, 'repr': repr(v)}
    f = Fraction(v)
    return {'value': '%d/%d' % (f.numerator, f.denominator), 'float': False}


def exact_map(d):
    return {k: exact(v) for k, v in sorted(d.items())}
