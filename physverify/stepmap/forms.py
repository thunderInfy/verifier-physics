"""Exact linear forms for the round-3 probe (benchmark/ARTIFACT_PREREG.md s13.3) and what happens to everything else.

A LinearForm is an exact map {basis: Fraction}, basis 'y' or ('k', j) for a scalar state, ('y', i) or ('k', j, i)
for component i of an array state. Linear ops (+, - between forms of one probed call, form * scalar, scalar * form,
form / nonzero scalar) give a LinearForm. Scalars: int, Fraction, float (the exact rational of the double). Adding the
exact number 0 is the identity (accumulators that start at 0.0).

FLOATING-POINT METADATA (s13.3 amendment of 2026-12-04, items (1)-(2)). Values stay exact rationals; next to every
coefficient (and every ExactNum) the probe carries Meta(n, S, fp):
* fp: a double took part in producing it (a float operand somewhere on its dependency chain);
* n: the number of roundings on its dependency chain, counted from the trace of executed operations: a double that
  enters with no operation (a literal or a constant) counts one parse rounding unless it is dyadic with denominator
  <= 2^20 (0.5, 0.375, 2.0: exact as written); an operation with fp operands counts one rounding when its exact
  result is not a double (what the same operation in doubles would round). Exact rationals and integer arithmetic
  never round. Propagation is Higham's (lemma 3.1): a sum or difference takes the larger n of its operands (plus its
  own rounding), a product or quotient the sum of both (plus its own rounding);
* S: the sum of the absolute values of the terms (the same expression evaluated on absolute values).
A coefficient is EXACT iff n = 0 and FLOATING otherwise; its rigorous bound is gamma_n * S, gamma_n = n u / (1 - n u),
u = 2^-53 (bound()). n = None marks a coefficient produced by an operation whose roundings the trace cannot count (a
linear solve with a floating matrix); such a coefficient is FLOATING with no bound. Limit: arithmetic a map does on
plain doubles before they meet a probe value (1.0/3.0 evaluated by the interpreter) is not in the trace; its result
enters as one double, with one parse rounding.

Every other op on a form is nonlinear. It does not raise at once: it yields an Opaque value that remembers the first
nonlinear op (its name, class and site in repository code) and whether every form it came from had a zero
y-coefficient (a difference of two states: an error estimate or a convergence test). Arithmetic on an Opaque gives an
Opaque. The probe stops (ProbeRaise) when a value can no longer be followed exactly:
* an Opaque reaches the state argument of f or the map's output: class of its first op (nonlinear op on the state;
  implicit solve for a linear solve whose matrix holds forms; other for a nonzero constant added to a form);
* an Opaque reaches the time argument of f: adaptive step control (the step size depends on the state);
* a comparison, bool(), or a numpy predicate (allclose, any, ...) on a LinearForm: data-dependent branch;
* the same on an Opaque: BRANCH_ON_OPAQUE, which the recogniser turns into a named class from what the map does
  after the branch (recognise.py: implicit solve, adaptive step control, or data-dependent branch);
* float()/int()/index of a form or an Opaque (math.* functions do this): other ('converted to a number');
* forms of two different probed calls combined (a state kept from an earlier call): other ('state leak').
A raise records the op, the class and the site: the first stack frame outside physverify/, numpy, the standard
library and the caller's declared glue files (adapters), as file:line. ProbeRaise derives from BaseException, so a
repository's `except Exception` does not swallow it; every raise is also kept on the run.
"""

from __future__ import annotations

import math
import operator
import os
import sys
import sysconfig
from fractions import Fraction

import numpy as np
from numpy.lib.mixins import NDArrayOperatorsMixin

IMPLICIT = "implicit solve"
ADAPTIVE = "adaptive step control"
NONLINEAR = "nonlinear op on the state"
BRANCH = "data-dependent branch"
OTHER = "other"
CLASSES = (IMPLICIT, ADAPTIVE, NONLINEAR, BRANCH, OTHER)
BRANCH_ON_OPAQUE = "branch on a nonlinear value"      # internal; the recogniser names the class

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))           # physverify/
_SKIP = tuple(os.path.abspath(p) + os.sep for p in {
    _HERE, os.path.dirname(np.__file__), sysconfig.get_paths()["stdlib"], sysconfig.get_paths()["platstdlib"]})


U = Fraction(1, 2 ** 53)
SMALL_DYADIC = 2 ** 20


class Meta(tuple):
    """(n, S, fp) of one exact value (module docstring)."""
    __slots__ = ()

    def __new__(cls, n, S, fp):
        return tuple.__new__(cls, (n, Fraction(S), bool(fp)))

    n = property(lambda self: self[0])
    S = property(lambda self: self[1])
    fp = property(lambda self: self[2])

    @property
    def floating(self):
        return self[0] != 0


def gamma(n) -> Fraction | None:
    """gamma_n = n u / (1 - n u), u = 2^-53; None for n = None."""
    if n is None:
        return None
    return n * U / (1 - n * U)


def bound(m: Meta) -> Fraction | None:
    """The rigorous bound gamma_n * S of a value with metadata m (0 if exact, None if uncounted)."""
    g = gamma(m.n)
    return None if g is None else g * m.S


def is_double(v: Fraction) -> bool:
    try:
        return Fraction(float(v)) == v
    except OverflowError:
        return False


def exact_meta(v) -> Meta:
    return Meta(0, abs(Fraction(v)), False)


def float_meta(v: Fraction) -> Meta:
    """A double entering with no operation: exact iff dyadic with denominator <= 2^20, else one parse rounding."""
    return Meta(0 if v.denominator <= SMALL_DYADIC else 1, abs(v), True)


def _r(fp, v):
    return 1 if fp and not is_double(v) else 0


def meta_add(a: Meta, b: Meta, v: Fraction) -> Meta:
    """Metadata of v = x + y or x - y (a, b those of x, y)."""
    fp = a.fp or b.fp
    n = None if a.n is None or b.n is None else max(a.n, b.n) + _r(fp, v)
    return Meta(n, a.S + b.S, fp)


def meta_mul(a: Meta, b: Meta, v: Fraction) -> Meta:
    """Metadata of v = x * y."""
    fp = a.fp or b.fp
    n = None if a.n is None or b.n is None else a.n + b.n + _r(fp, v)
    return Meta(n, a.S * b.S, fp)


def meta_div(a: Meta, b: Meta, bv: Fraction, v: Fraction) -> Meta:
    """Metadata of v = x / y (bv the value of y, nonzero)."""
    fp = a.fp or b.fp
    n = None if a.n is None or b.n is None else a.n + b.n + _r(fp, v)
    return Meta(n, a.S / abs(bv), fp)


def meta_worst(a: Meta, b: Meta) -> Meta:
    """The larger of two metadata of the same value (componentwise; None n wins)."""
    n = None if a.n is None or b.n is None else max(a.n, b.n)
    return Meta(n, max(a.S, b.S), a.fp or b.fp)


class ProbeRaise(BaseException):
    """The probe could not follow the map exactly: op, class, site (file:line in repository code), and for an Opaque
    the origin (op, class, site of its first nonlinear op) and whether it came from y-free forms."""

    def __init__(self, op, cls, site, origin=None, ydiff=None, detail=""):
        super().__init__(f"{cls}: {op} at {site}" + (f" ({detail})" if detail else ""))
        self.op, self.cls, self.site, self.origin, self.ydiff, self.detail = op, cls, site, origin, ydiff, detail

    def as_dict(self) -> dict:
        return {"op": self.op, "class": self.cls, "site": self.site, "origin": self.origin, "ydiff": self.ydiff,
                "detail": self.detail}


class Budget(BaseException):
    """A continuation pass reached its f-call budget (recognise.py)."""


def raise_site(glue=()) -> str | None:
    """file:line of the first frame outside physverify/, numpy, the standard library and the glue files."""
    f = sys._getframe(1)
    while f is not None:
        fn = f.f_code.co_filename
        if not fn.startswith("<"):
            ab = os.path.abspath(fn)
            if not ab.startswith(_SKIP) and ab not in glue:
                return f"{ab}:{f.f_lineno}"
        f = f.f_back
    return None


class Run:
    """One probed call of a map: the f calls, the raises, float use, and the continuation answer for branches on an
    Opaque (mode 'strict' raises there; 'continue' answers `answer` and records where)."""

    def __init__(self, mode="strict", answer=None, glue=(), budget=None):
        self.mode, self.answer, self.budget = mode, answer, budget
        self.glue = frozenset(os.path.abspath(g) for g in glue)
        self.calls = []            # [(state value, time value)] in call order
        self.raises = []
        self.used_float = False
        self.opaque_branches = []  # number of f calls made when each branch on an Opaque was answered

    def stop(self, op, cls, origin=None, ydiff=None, detail=""):
        e = ProbeRaise(op, cls, raise_site(self.glue), origin, ydiff, detail)
        self.raises.append(e)
        raise e

    def scalar(self, x):
        """(Fraction, Meta) for a number, None otherwise."""
        if isinstance(x, (bool, np.bool_)):
            return Fraction(int(x)), exact_meta(int(x))
        if isinstance(x, (int, np.integer)):
            return Fraction(int(x)), exact_meta(int(x))
        if isinstance(x, ExactNum):
            return Fraction(x), x.meta
        if isinstance(x, Fraction):
            return x, exact_meta(x)
        if isinstance(x, (float, np.floating)):
            x = float(x)
            self.used_float = True
            if not math.isfinite(x):
                self.stop("non-finite float", OTHER)
            v = Fraction(x)
            return v, float_meta(v)
        return None

    def branch_on_opaque(self, op, o):
        if self.mode == "strict":
            self.stop(op, BRANCH_ON_OPAQUE, origin=o.origin, ydiff=o.ydiff)
        self.opaque_branches.append(len(self.calls))
        return self.answer


class ExactNum(Fraction):
    """The probe's t and h, and every number computed from them: a Fraction whose arithmetic with a float operand
    stays exact (the float's exact rational), so t + c*h with a float c is the exact rational, not a rounded double.
    meta = its floating-point metadata (module docstring); inexact = meta is FLOATING."""
    __slots__ = ("meta", "run")

    def __new__(cls, value, run, meta=None):
        self = super().__new__(cls, value)
        self.meta, self.run = (meta if meta is not None else exact_meta(Fraction(self))), run
        return self

    @property
    def inexact(self):
        return self.meta.floating

    def _op(fn, kind, reflected=False):
        def op(self, o):
            if isinstance(o, (bool, np.bool_, int, np.integer, Fraction, float, np.floating)):
                v, m = self.run.scalar(o)
            else:
                return NotImplemented
            x, mx, y, my = (v, m, Fraction(self), self.meta) if reflected else (Fraction(self), self.meta, v, m)
            if kind == "div" and y == 0:
                raise ZeroDivisionError("division by zero")
            r = fn(x, y)
            meta = meta_add(mx, my, r) if kind == "add" else meta_mul(mx, my, r) if kind == "mul" else \
                meta_div(mx, my, y, r)
            return ExactNum(r, self.run, meta)
        return op

    __add__, __radd__ = _op(operator.add, "add"), _op(operator.add, "add", True)
    __sub__, __rsub__ = _op(operator.sub, "add"), _op(operator.sub, "add", True)
    __mul__, __rmul__ = _op(operator.mul, "mul"), _op(operator.mul, "mul", True)
    __truediv__, __rtruediv__ = _op(operator.truediv, "div"), _op(operator.truediv, "div", True)
    del _op

    def __neg__(self):
        return ExactNum(-Fraction(self), self.run, self.meta)

    def __pos__(self):
        return self

    def __abs__(self):
        return ExactNum(abs(Fraction(self)), self.run, self.meta)

    def __reduce__(self):
        return (Fraction, (self.numerator, self.denominator))

    def __hash__(self):
        return Fraction.__hash__(self)


def _is_y(b):
    return b == "y" or (isinstance(b, tuple) and b[0] == "y")


class LinearForm:
    """coef {basis: Fraction}; meta {basis: Meta} (exact_meta where absent)."""
    __slots__ = ("coef", "run", "meta")
    __array_priority__ = 1000

    def __init__(self, coef: dict, run: Run, meta=None):
        self.coef = {b: v for b, v in coef.items() if v != 0}
        self.run = run
        meta = meta or {}
        self.meta = {b: meta.get(b) or exact_meta(v) for b, v in self.coef.items()}

    @property
    def inexact(self):
        """The bases whose coefficient is FLOATING."""
        return frozenset(b for b, m in self.meta.items() if m.floating)

    def y_coefficient(self) -> Fraction:
        return sum((v for b, v in self.coef.items() if _is_y(b)), Fraction(0))

    def _join(self, o):
        if o.run is not self.run:
            self.run.stop("combine values of two probed calls", OTHER, detail="state leak: a value kept from an "
                          "earlier call of the map")

    def _lin(self, o, sign):
        if isinstance(o, LinearForm):
            self._join(o)
            c, meta = dict(self.coef), dict(self.meta)
            for b, v in o.coef.items():
                if b in c:
                    c[b] = c[b] + sign * v
                    meta[b] = meta_add(meta[b], o.meta[b], c[b])
                else:
                    c[b], meta[b] = sign * v, o.meta[b]
            return LinearForm(c, self.run, meta)
        if isinstance(o, Opaque):
            return Opaque.of(self.run, "add", None, [self, o])
        if isinstance(o, (np.ndarray, ProbeArray, list, tuple)):
            return NotImplemented
        s = self.run.scalar(o)
        if s is None:
            return NotImplemented
        if s[0] == 0:
            return self
        return Opaque.of(self.run, "add a nonzero constant", OTHER, [self])

    def __add__(self, o):
        return self._lin(o, 1)

    __radd__ = __add__

    def __sub__(self, o):
        return self._lin(o, -1)

    def __rsub__(self, o):
        r = (-self)._lin(o, 1)
        return r

    def __neg__(self):
        return LinearForm({b: -v for b, v in self.coef.items()}, self.run, self.meta)

    def __pos__(self):
        return self

    def _scale(self, s, sm, div=False):
        """self * s (or self / s): s a Fraction with Meta sm."""
        c, meta = {}, {}
        for b, v in self.coef.items():
            c[b] = v / s if div else v * s
            meta[b] = meta_div(self.meta[b], sm, s, c[b]) if div else meta_mul(self.meta[b], sm, c[b])
        return LinearForm(c, self.run, meta)

    def __mul__(self, o):
        if isinstance(o, (LinearForm, Opaque)):
            if isinstance(o, LinearForm):
                self._join(o)
            return Opaque.of(self.run, "multiply", NONLINEAR, [self, o])
        if isinstance(o, (np.ndarray, ProbeArray, list, tuple)):
            return NotImplemented
        s = self.run.scalar(o)
        if s is None:
            return NotImplemented
        return self._scale(*s)

    __rmul__ = __mul__

    def __truediv__(self, o):
        if isinstance(o, (LinearForm, Opaque)):
            return Opaque.of(self.run, "divide", NONLINEAR, [self, o])
        if isinstance(o, (np.ndarray, ProbeArray, list, tuple)):
            return NotImplemented
        s = self.run.scalar(o)
        if s is None:
            return NotImplemented
        if s[0] == 0:
            self.run.stop("divide by zero", OTHER)
        return self._scale(s[0], s[1], div=True)

    def __rtruediv__(self, o):
        return Opaque.of(self.run, "divide by a form", NONLINEAR, [self])

    def _nonlinear(name):
        def op(self, *o):
            return Opaque.of(self.run, name, NONLINEAR, [self, *(x for x in o if isinstance(x, (LinearForm, Opaque)))])
        return op

    __pow__ = _nonlinear("power")
    __rpow__ = _nonlinear("power")
    __abs__ = _nonlinear("abs")
    __floordiv__ = _nonlinear("floordiv")
    __rfloordiv__ = _nonlinear("floordiv")
    __mod__ = _nonlinear("mod")
    __rmod__ = _nonlinear("mod")
    del _nonlinear

    def _branch(name):
        def op(self, *o):
            self.run.stop(name, BRANCH)
        return op

    __lt__ = _branch("compare <")
    __le__ = _branch("compare <=")
    __gt__ = _branch("compare >")
    __ge__ = _branch("compare >=")
    __eq__ = _branch("compare ==")
    __ne__ = _branch("compare !=")
    __bool__ = _branch("bool()")
    del _branch

    def _number(name):
        def op(self, *a):
            self.run.stop(name, OTHER, detail="converted to a number")
        return op

    __float__ = _number("float()")
    __int__ = _number("int()")
    __index__ = _number("index")
    __complex__ = _number("complex()")
    __round__ = _number("round()")
    __trunc__ = _number("trunc()")
    __floor__ = _number("floor()")
    __ceil__ = _number("ceil()")
    del _number

    __hash__ = object.__hash__

    def copy(self):
        return self

    def __array_ufunc__(self, ufunc, method, *inputs, **kw):
        return _ufunc(self.run, ufunc, method, inputs, kw)

    def __array_function__(self, func, types, args, kwargs):
        return _afunc(self.run, func, args, kwargs)

    def __repr__(self):
        return "LinearForm(" + " + ".join(f"{v}*{b}" for b, v in self.coef.items()) + ")"


class Opaque:
    """A value computed by a nonlinear op from forms. origin = (op, class, site) of the first such op."""
    __slots__ = ("run", "origin", "ydiff")
    __array_priority__ = 1000

    def __init__(self, run, origin, ydiff):
        self.run, self.origin, self.ydiff = run, origin, ydiff

    @staticmethod
    def of(run, op, cls, sources):
        """A new Opaque. Its origin is the first source Opaque's origin, else (op, cls or OTHER, site here)."""
        ydiff = True
        origin = None
        for s in sources:
            if isinstance(s, LinearForm):
                ydiff = ydiff and s.y_coefficient() == 0 and all(not _is_y(b) for b in s.coef)
            if s.run is not run:
                run.stop("combine values of two probed calls", OTHER, detail="state leak")
            if isinstance(s, Opaque):
                ydiff = ydiff and s.ydiff
                origin = origin or s.origin
        if origin is None:      # the first nonlinear op names the value; later ops on it keep that origin
            origin = {"op": op, "class": cls or OTHER, "site": raise_site(run.glue)}
        return Opaque(run, origin, ydiff)

    def _any(self, *o):
        return Opaque.of(self.run, "arith", None, [self, *(x for x in o if isinstance(x, (LinearForm, Opaque)))])

    def _arith(self, o):
        if isinstance(o, (np.ndarray, ProbeArray, list, tuple)):
            return NotImplemented
        if not isinstance(o, (LinearForm, Opaque)) and self.run.scalar(o) is None:
            return NotImplemented
        return self._any(o)

    __add__ = __radd__ = __sub__ = __rsub__ = __mul__ = __rmul__ = _arith
    __truediv__ = __rtruediv__ = __pow__ = __rpow__ = __floordiv__ = __rfloordiv__ = __mod__ = __rmod__ = _arith

    def __neg__(self):
        return self

    __pos__ = __abs__ = __neg__

    def _branch(name):
        def op(self, *o):
            return self.run.branch_on_opaque(name, self)
        return op

    __lt__ = _branch("compare <")
    __le__ = _branch("compare <=")
    __gt__ = _branch("compare >")
    __ge__ = _branch("compare >=")
    __eq__ = _branch("compare ==")
    __ne__ = _branch("compare !=")
    __bool__ = _branch("bool()")
    del _branch

    def _number(name):
        def op(self, *a):
            self.run.stop(name, OTHER, origin=self.origin, ydiff=self.ydiff, detail="converted to a number")
        return op

    __float__ = _number("float()")
    __int__ = _number("int()")
    __index__ = _number("index")
    __complex__ = _number("complex()")
    __round__ = _number("round()")
    __trunc__ = _number("trunc()")
    __floor__ = _number("floor()")
    __ceil__ = _number("ceil()")
    del _number

    __hash__ = object.__hash__

    def __array_ufunc__(self, ufunc, method, *inputs, **kw):
        return _ufunc(self.run, ufunc, method, inputs, kw)

    def __array_function__(self, func, types, args, kwargs):
        return _afunc(self.run, func, args, kwargs)

    def __repr__(self):
        return f"Opaque({self.origin['op']})"


# ---------------------------------------------------------------- numpy

def _probe_value(x):
    return isinstance(x, (LinearForm, Opaque))


def _objects(x):
    """ProbeArray -> its object array; lists/tuples recursively; everything else unchanged."""
    if isinstance(x, ProbeArray):
        return x.a
    if isinstance(x, (list, tuple)):
        return type(x)(_objects(v) for v in x)
    return x


def _shape(o):
    if isinstance(o, (np.ndarray, ProbeArray)):
        return o.shape
    if isinstance(o, (list, tuple)):
        return np.shape(_boxed(o))
    return ()


def _boxed(x):
    """_objects, with bare LinearForm / Opaque values put in 0-d object arrays, so a numpy function called on them
    does not dispatch back to their __array_function__."""
    if _probe_value(x):
        a = np.empty((), dtype=object)
        a[()] = x
        return a
    if isinstance(x, ProbeArray):
        return x.a
    if isinstance(x, (list, tuple)):
        return type(x)(_boxed(v) for v in x)
    if isinstance(x, dict):
        return {k: _boxed(v) for k, v in x.items()}
    return x


def _elements(x):
    if isinstance(x, ProbeArray):
        return list(x.a.flat)
    if isinstance(x, np.ndarray) and x.dtype == object:
        return list(x.flat)
    if isinstance(x, (list, tuple)):
        return [e for v in x for e in _elements(v)]
    return [x]


def _wrap(r):
    if isinstance(r, np.ndarray) and r.dtype == object:
        if r.ndim == 0:
            return r[()]
        return ProbeArray(r)
    return r


def _contains(args, kind):
    return [e for a in args for e in _elements(a) if isinstance(e, kind)]


_LINEAR_UFUNCS = {"add": operator.add, "subtract": operator.sub, "multiply": operator.mul,
                  "true_divide": operator.truediv, "divide": operator.truediv,
                  "negative": operator.neg, "positive": operator.pos}
_PREDICATE_UFUNCS = {"less", "less_equal", "greater", "greater_equal", "equal", "not_equal", "logical_and",
                     "logical_or", "logical_not", "logical_xor", "isfinite", "isnan", "isinf", "signbit"}


def _branch(run, op, args):
    if _contains(args, LinearForm):
        run.stop(op, BRANCH)
    opq = _contains(args, Opaque)
    return run.branch_on_opaque(op, Opaque.of(run, op, None, opq))


def _opaque_like(run, op, cls, args, shape):
    o = Opaque.of(run, op, cls, _contains(args, (LinearForm, Opaque)))
    if shape == ():
        return o
    a = np.empty(shape, dtype=object)
    a.fill(o)
    return ProbeArray(a)


def _py(x):
    """A numpy scalar as the Python number of the same value (so its operator does not re-enter a ufunc)."""
    return x.item() if isinstance(x, np.generic) else x


def _elementwise(fn, objs):
    """fn applied element by element (Python operators, so forms do their own arithmetic), broadcast; never through a
    numpy ufunc on object arrays (which would dispatch back to __array_ufunc__)."""
    shape = np.broadcast_shapes(*[_shape(o) for o in objs])
    arrs = []
    for o in objs:
        a = np.empty(_shape(o), dtype=object)
        if np.ndim(o) == 0:
            a[()] = o[()] if isinstance(o, np.ndarray) else o
        else:
            a[...] = o
        arrs.append(np.broadcast_to(a, shape))
    r = np.empty(shape, dtype=object)
    for idx in np.ndindex(*shape):
        r[idx] = fn(*[_py(a[idx]) for a in arrs])
    return r


def _ufunc(run, ufunc, method, inputs, kw):
    name = ufunc.__name__
    out = kw.pop("out", None)
    objs = [_objects(i) for i in inputs]
    probed = _contains(inputs, (LinearForm, Opaque))
    if not probed:
        r = getattr(ufunc, method)(*[np.asarray(o, dtype=object) if isinstance(o, np.ndarray) else o
                                     for o in objs], **kw)
    elif method == "__call__" and name in _LINEAR_UFUNCS:
        r = _elementwise(_LINEAR_UFUNCS[name], objs)
    elif method == "reduce" and name == "add":
        r = np.add.reduce(_boxed(objs[0]), **kw)
    elif name in _PREDICATE_UFUNCS:
        ans = _branch(run, f"numpy {name}", inputs)
        shape = np.broadcast_shapes(*[_shape(o) for o in objs]) if method == "__call__" else ()
        r = np.full(shape, bool(ans), dtype=object)
    elif method in ("__call__", "reduce"):
        cls = IMPLICIT if name in _SOLVE_FUNCS else NONLINEAR
        shape = (np.broadcast_shapes(*[_shape(o) for o in objs]) if method == "__call__" else
                 np.add.reduce(np.zeros(_shape(objs[0])), **kw).shape)
        return _put(_opaque_like(run, f"numpy {name}", cls, inputs, shape), out, run)
    else:
        run.stop(f"numpy {name}.{method}", OTHER)
    return _put(_wrap(r), out, run)


def _put(r, out, run):
    if out is None:
        return r
    tgt = out[0] if isinstance(out, tuple) else out
    if isinstance(tgt, ProbeArray):
        tgt.a[...] = _objects(r)
        return tgt
    if any(_probe_value(e) for e in _elements(r)):
        run.stop("write a form into a numeric array", OTHER, detail="converted to a number")
    tgt[...] = r
    return tgt


_PREDICATE_FUNCS = {"allclose", "isclose", "array_equal", "array_equiv", "any", "all", "argmax", "argmin",
                    "argsort", "nonzero", "count_nonzero", "searchsorted", "argwhere", "flatnonzero"}
_SOLVE_FUNCS = {"solve", "inv", "lstsq", "pinv", "cholesky", "eig", "eigh", "eigvals", "svd", "qr", "det",
                "slogdet", "matrix_power", "tensorsolve", "tensorinv"}
_NONLINEAR_FUNCS = {"norm", "max", "min", "amax", "amin", "ptp", "std", "var", "sort", "median", "percentile",
                    "quantile", "clip", "prod", "cumprod", "round", "around", "nanmax", "nanmin", "nanmean",
                    "nanstd", "nanvar", "cross", "outer", "kron", "vdot", "inner", "unique", "where", "select",
                    "piecewise", "interp", "maximum", "minimum", "abs", "absolute", "sqrt", "exp", "log"}


def _linear_solve(run, M, rhs):
    """x with M x = rhs for a numeric square M (exact rationals of its entries) and rhs holding forms."""
    M = np.asarray(M)
    n = M.shape[0]
    A = [[run.scalar(M[i, j].item() if hasattr(M[i, j], "item") else M[i, j]) for j in range(n)] for i in range(n)]
    exact = not any(e[1].fp or e[1].floating for row in A for e in row)     # an exact rational / integer matrix
    A = [[e[0] for e in row] for row in A]
    r = np.asarray(_objects(rhs), dtype=object)
    vec = r.ndim == 1
    cols = r.reshape(n, -1)
    x = np.empty_like(cols)
    for col in range(cols.shape[1]):
        aug = [A[i][:] + [cols[i, col]] for i in range(n)]
        for c in range(n):
            p = next((i for i in range(c, n) if aug[i][c] != 0), None)
            if p is None:
                run.stop("linalg.solve on a singular matrix", OTHER)
            aug[c], aug[p] = aug[p], aug[c]
            for i in range(n):
                if i != c and aug[i][c] != 0:
                    f = aug[i][c] / aug[c][c]
                    aug[i] = [aug[i][j] - f * aug[c][j] for j in range(n)] + [aug[i][n] - aug[c][n] * f]
        for i in range(n):
            v = aug[i][n] * (1 / aug[i][i])
            # a floating matrix: the solve's roundings are not in the trace (n = None, no bound)
            x[i, col] = v if exact or not isinstance(v, LinearForm) else LinearForm(
                v.coef, run, {b: Meta(None, m.S, True) for b, m in v.meta.items()})
    return ProbeArray(x.reshape(n) if vec else x)


def _afunc(run, func, args, kwargs):
    name = func.__name__
    allargs = list(args) + list(kwargs.values())
    if not _contains(allargs, (LinearForm, Opaque)):
        return _wrap(func(*_objects(list(args)), **_objects(kwargs)))
    if name in _PREDICATE_FUNCS:
        ans = _branch(run, f"numpy {name}", allargs)
        if name in ("allclose", "array_equal", "array_equiv", "any", "all"):
            return bool(ans)
        run.stop(f"numpy {name}", BRANCH)
    if name in _SOLVE_FUNCS and "linalg" in (func.__module__ or ""):
        if name == "solve" and not _contains([args[0]], (LinearForm, Opaque)):
            return _linear_solve(run, args[0], args[1])
        shape = _shape(args[1]) if name == "solve" else _shape(args[0]) if name == "inv" else ()
        return _opaque_like(run, f"numpy.linalg.{name}", IMPLICIT, allargs, shape)
    if name in _NONLINEAR_FUNCS:
        try:
            shape = np.shape(func(*[np.zeros(_shape(a)) if isinstance(a, (ProbeArray, np.ndarray))
                                    or _probe_value(a) else a for a in args], **kwargs))
        except Exception:
            shape = ()
        return _opaque_like(run, f"numpy {name}", NONLINEAR, allargs, shape)
    return _wrap(func(*_boxed(list(args)), **_boxed(kwargs)))


class ProbeArray(NDArrayOperatorsMixin):
    """A numpy-like array whose elements are LinearForm, Opaque or numbers (an object ndarray inside)."""
    __array_priority__ = 1000

    def __init__(self, a):
        self.a = np.asarray(a, dtype=object)

    @property
    def run(self):
        return next(e.run for e in self.a.flat if _probe_value(e))

    def _run_of(self, *more):
        for e in _elements([self, *more]):
            if _probe_value(e):
                return e.run
        return None

    def __array_ufunc__(self, ufunc, method, *inputs, **kw):
        run = self._run_of(*inputs)
        if run is None:
            r = getattr(ufunc, method)(*[_objects(i) for i in inputs], **{k: _objects(v) for k, v in kw.items()})
            return _wrap(r) if not isinstance(r, tuple) else r
        return _ufunc(run, ufunc, method, inputs, kw)

    def __array_function__(self, func, types, args, kwargs):
        run = self._run_of(*args, *kwargs.values())
        if run is None:
            return _wrap(func(*_objects(list(args)), **_objects(kwargs)))
        return _afunc(run, func, args, kwargs)

    def __array__(self, dtype=None, copy=None):
        if dtype is not None and dtype != object and any(_probe_value(e) for e in self.a.flat):
            e = next(e for e in self.a.flat if _probe_value(e))
            e.run.stop("convert an array of forms to numbers", OTHER, detail="converted to a number")
        return self.a if dtype is None else self.a.astype(dtype)

    shape = property(lambda self: self.a.shape)
    ndim = property(lambda self: self.a.ndim)
    size = property(lambda self: self.a.size)
    dtype = property(lambda self: self.a.dtype)
    T = property(lambda self: ProbeArray(self.a.T))

    def __len__(self):
        return len(self.a)

    def __iter__(self):
        for i in range(len(self.a)):
            yield self[i]

    def __getitem__(self, i):
        return _wrap(self.a[_objects(i)])

    def __setitem__(self, i, v):
        self.a[_objects(i)] = _objects(v)

    def __bool__(self):
        return bool(_branch(self._run_of(), "bool() of an array", [self]))

    def copy(self):
        return ProbeArray(self.a.copy())

    def reshape(self, *s):
        return ProbeArray(self.a.reshape(*s))

    def ravel(self):
        return ProbeArray(self.a.ravel())

    flatten = ravel

    def sum(self, *a, **k):
        return np.sum(self, *a, **k)

    def dot(self, o):
        return np.dot(self, o)

    def astype(self, dtype, *a, **k):
        return ProbeArray(self.__array__(dtype))

    def tolist(self):
        return self.a.tolist()

    def fill(self, v):
        self.a.fill(_objects(v))

    def __repr__(self):
        return f"ProbeArray({self.a!r})"
