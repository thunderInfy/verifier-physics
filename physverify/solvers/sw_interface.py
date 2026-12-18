"""Exact real identities at one interface of two pinned PyClaw Riemann solvers.

Only the caller's spec bytes select the function. The syntax guard describes
these inspected functions. It cannot validate arbitrary Python.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from .. import defined
from ..expr import E, lit, parse, piecewise, substitute, var
from ..schemes import poly, sw_flux, systems
from . import pyclaw_step as P

SOURCE = "riemann/shallow_1D_py.py"
SOURCE_SHA256 = "e49b57ac99af993b6aec3ae734d8d675fdfe1437fa631e38daf2bce4b89c741c"
SOLVERS = {
    "f2a6031c512179cd7f964d61320a524a414c2a1be673dbd2c03af63259a5a784": "shallow_roe_1D",
    "a2a3a69008eb1e99f604f304458a8a09662d4ccc4e133b213a996afd99fd8a9a": "shallow_hll_1D",
}
IDENTITIES = {
    "wave_sum": "sum W = R - L",
    "speed_weighted_wave_sum": "sum s W = f(R) - f(L)",
    "amdq": "amdq = sum min(s,0) W",
    "apdq": "apdq = sum max(s,0) W",
    "balance": "amdq + apdq = f(R) - f(L)",
    "left_flux": "f(L) + amdq = F(L,R)",
    "right_flux": "f(R) - apdq = F(L,R)",
}

SOURCE_C = parse("sqrt(0.5*g*(hL+hR))")
# Exact trees of positive roots. The two spellings for C have equal radicands.
ROOTS = {parse("sqrt(hL)"): var("a"), parse("sqrt(hR)"): var("b"),
         SOURCE_C: var("C"), parse("sqrt(g*(hL+hR)/2)"): var("C"),
         parse("sqrt(g*hL)"): var("cL"), parse("sqrt(g*hR)"): var("cR")}
POSITIVE = {var("hL"), var("hR"), *ROOTS, parse("sqrt(hL)+sqrt(hR)")}


def _require(ok, why):
    if not ok:
        raise ValueError(why)


def _add(x, y): return E("add", (x, y))
def _sub(x, y): return E("sub", (x, y))
def _mul(x, y): return E("mul", (x, y))


class _Scalar:
    """Build unsimplified E trees. Audit partial operations as they occur."""
    def __init__(self, e):
        self.e = e

    def __bool__(self):
        raise TypeError("symbolic truth test")

    def __eq__(self, other):
        raise TypeError("symbolic comparison")

    def __add__(self, y): return _Scalar(_add(self.e, y.e))
    def __sub__(self, y): return _Scalar(_sub(self.e, y.e))
    def __neg__(self): return _Scalar(E("neg", (self.e,)))

    def __mul__(self, y):
        if isinstance(y, np.ndarray):  # let the object ufunc dispatch elementwise
            return NotImplemented
        return _Scalar(_mul(self.e, y.e))

    def __rmul__(self, x):
        _require(type(x) is float and x == 0.5, "unexpected multiplier")
        return _Scalar(lit(x)) * self

    def __pow__(self, k):
        _require(type(k) is int and k == 2, "expected square")
        return _Scalar(E("powi", (self.e,), q=2))

    def __truediv__(self, y):
        if y.e not in POSITIVE:
            sw_flux._gap(y.e, {SOURCE_C: "positive mean sound speed"})  # raises unless strictly negative
        return _Scalar(E("div", (self.e, y.e)))


def _sqrt(x):
    _require(x.shape == (1,), "expected one column")
    root = E("sqrt", (x[0].e,))
    _require(root in ROOTS, "unproved radicand")
    return np.array([_Scalar(root)], dtype=object)


def _extremum(op):
    def reduce(x, axis):
        _require(axis == 0 and x.shape in ((2, 1), (4, 1)), "unexpected reduction")
        # Pair adjacent rows. piecewise writes the exact real extremum with sqrt of a square.
        rows = [v.e for v in x[:, 0]]
        while len(rows) > 1:
            rows = [piecewise(op, a, b) for a, b in zip(rows[::2], rows[1::2], strict=True)]
        return np.array([_Scalar(rows[0])], dtype=object)
    return reduce


def _guard(source, name):
    """Check the syntax of this pinned function before ordinary Python executes it."""
    tree = ast.parse(source)
    fn, = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == name]
    for n in ast.walk(fn):
        if isinstance(n, ast.If):
            _require(ast.unparse(n.test) == "problem_data['efix']", "unexpected branch")
        elif isinstance(n, ast.For):
            _require(ast.unparse(n.iter) in ("range(num_eqn)", "range(num_waves)"), "unexpected loop")
        elif isinstance(n, ast.Call):
            _require(ast.unparse(n.func) in ("np.empty", "np.zeros", "np.sqrt", "np.min", "np.max",
                                             "range", "NotImplementedError"), "unexpected call")
        elif not isinstance(n, (ast.FunctionDef, ast.arguments, ast.arg, ast.Expr, ast.Constant, ast.Assign,
                                ast.AugAssign, ast.Name, ast.Load, ast.Store, ast.Attribute, ast.Subscript,
                                ast.Tuple, ast.Slice, ast.keyword, ast.Return, ast.Raise, ast.BinOp,
                                ast.UnaryOp, ast.USub, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)):
            raise ValueError(f"unsupported syntax {type(n).__name__}")


def _trace(source, name):
    _guard(source, name)
    shim = SimpleNamespace(empty=P._ordered(np.empty),
                           zeros=lambda shape: np.full(shape, _Scalar(lit(0)), dtype=object),
                           sqrt=_sqrt, min=_extremum("min"), max=_extremum("max"))
    mod = P._exec_source(source, SOURCE, {"numpy": shim}, "clawpack.riemann.shallow_1D_py")
    _require((mod.num_eqn, mod.num_waves) == (2, 2), "expected two equations and two waves")

    def column(side):
        return np.array([[_Scalar(var(c + side))] for c in ("h", "m")], dtype=object)

    out = getattr(mod, name)(column("L"), column("R"), None, None, {"grav": _Scalar(var("g")), "efix": False})
    for x, shape in zip(out, [(2, 2, 1), (2, 1), (2, 1), (2, 1)], strict=True):
        _require(type(x) is np.ndarray and x.shape == shape and all(type(t) is _Scalar for t in x.flat),
                 f"expected symbolic solver output of shape {shape}")
    unwrap = np.vectorize(lambda t: t.e, otypes=[object])
    return tuple(unwrap(x[..., 0]) for x in out)


def _compare(spec, out):
    """Compare the returned trees with independently parsed fluxes. Audit before cancellation."""
    _require(sw_flux._in_scope(spec), "unexpected spec domain or fields")
    sys = systems.read(spec)
    sw_flux._audit(spec, sys)  # both PDE and numerical fluxes, before any cancellation
    _require(sys["flux"] == list(map(parse, systems.SW_FLUX)), "unexpected PDE flux")

    # Every admissible input has this representation. The new divisor a²+b² is positive.
    coordinates = {"hL": parse("a^2"), "hR": parse("b^2"), "g": parse("2*C^2/(a^2+b^2)")}
    atoms = {}

    def normal(e):
        if e.kind == "var":
            return coordinates.get(e.name, e)
        if e.kind == "sqrt":
            _require(e in ROOTS, "unsupported root outside an extremum")
            return ROOTS[e]
        if match := sw_flux._extremum(e):
            op, pair = match
            x, y = map(normal, pair)
            # Preserve the exact split without branching on a symbolic speed.
            if op == "max" and y == lit(0):
                return _sub(x, atom("min", x, y))
            return atom(op, x, y)
        return E(e.kind, tuple(map(normal, e.args)), e.name, e.q)

    def atom(op, x, y):
        return atoms.setdefault((op, x, y), var(f"_ext{len(atoms)}"))

    def equal(x, y):
        nf = defined._nf(_sub(normal(x), normal(y)), {})
        _require(nf is not None and nf[1], "no rational normal form")
        return not nf[0]

    wave, speed, minus, plus = out
    checks = {}
    for i, (c, f, F) in enumerate(zip(sys["state"], sys["flux"], sys["nf"], strict=True)):
        def at(side):
            return substitute(f, {k: var(k + side) for k in sys["state"]})

        def weighted(weight):
            total = lit(0)
            for p in range(2):
                total = _add(total, _mul(weight(speed[p]), wave[i, p]))
            return total

        left, right = at("L"), at("R")
        jump = _sub(right, left)
        checks[c] = {
            "wave_sum": equal(_add(*wave[i]), _sub(var(c + "R"), var(c + "L"))),
            "speed_weighted_wave_sum": equal(weighted(lambda s: s), jump),
            "amdq": minus[i] == weighted(lambda s: piecewise("min", s, lit(0))),
            "apdq": plus[i] == weighted(lambda s: piecewise("max", s, lit(0))),
            "balance": equal(_add(minus[i], plus[i]), jump),
            "left_flux": equal(_add(left, minus[i]), F),
            "right_flux": equal(_sub(right, plus[i]), F),
        }
    return checks


def _report():
    return {
        "status": "UNRESOLVED", "checks": {}, "identities": IDENTITIES.copy(),
        "expected_spec_sha256_to_function": SOLVERS.copy(), "spec_sha256": None, "function": None,
        "source": SOURCE, "release": "Clawpack 5.15.0",
        "expected_source_sha256": SOURCE_SHA256, "source_sha256": None,
        "scope": {
            "domain": "real hL,hR,g > 0 and arbitrary real momenta mL,mR",
            "problem_data": {"grav": "g", "efix": False},
            "interface": "one symbolic column",
            "trusted": "Python execution, NumPy object operations and shim, parser and exact algebra",
            "excludes": ["whole step", "indexing", "run coverage", "boundaries", "CFL", "binary64",
                         "depth positivity verdicts", "Lean"],
        },
    }


def _validate(checks):
    _require(checks.keys() == {"h", "m"}, f"expected both components h,m, got {list(checks)}")
    for c, row in checks.items():
        _require(len(row) == 7 and row.keys() == IDENTITIES.keys(),
                 f"{c} missing or extra checks {sorted(row.keys() ^ IDENTITIES.keys())}")
    if not all(checks[c][key] is True for c in ("h", "m") for key in IDENTITIES):
        unmatched = [f"{c}.{key}" for c, row in checks.items() for key, ok in row.items() if ok is not True]
        raise ValueError("unmatched identities " + ", ".join(unmatched))


def check(spec_bytes: bytes) -> dict:
    """Check exactly the supplied bytes. Unmatched identities remain undecided."""
    report = _report()
    if type(spec_bytes) is not bytes:
        return dict(report, reason="expected immutable spec bytes")
    digest = report["spec_sha256"] = hashlib.sha256(spec_bytes).hexdigest()
    name = report["function"] = SOLVERS.get(digest)
    if name is None:
        return dict(report, reason="unrecognized spec SHA-256")
    try:
        source = P.vendored_source(SOURCE)
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        return dict(report, reason=f"cannot verify {SOURCE} against PINS.json ({type(exc).__name__}) {exc}")
    report["source_sha256"] = hashlib.sha256(source.encode("utf-8")).hexdigest()
    if report["source_sha256"] != SOURCE_SHA256:
        return dict(report, reason="source SHA-256 differs from independent pin")

    try:
        out = _trace(source, name)
        report["checks"] = _compare(json.loads(spec_bytes), out)
        _validate(report["checks"])
    except sw_flux._Undecided:
        return dict(report, reason="domain audit could not establish defined roots and divisors including the HLL gap")
    except (ValueError, TypeError, ImportError, AttributeError, SyntaxError, ZeroDivisionError,
            defined._Undefined, poly.Undecided) as exc:
        return dict(report, reason=f"{name} interface check ({type(exc).__name__}) {exc}")
    report["status"] = "PASS"
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path, metavar="SPEC.json")
    args = parser.parse_args()
    try:
        data = args.spec.read_bytes()
    except OSError as exc:
        report = dict(_report(), reason=f"cannot read spec {exc}")
    else:
        report = check(data)
    print(json.dumps(report, indent=2))
    return 0 if report["status"] == "PASS" else 3


if __name__ == "__main__":
    raise SystemExit(main())
