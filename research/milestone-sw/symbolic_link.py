"""One symbolic interface of each pinned Python solver. See SYMBOLIC_LINK.md."""
import ast
import json
from types import SimpleNamespace

import numpy as np

from physverify import defined
from physverify.expr import E, lit, parse, piecewise, substitute, var
from physverify.schemes import sw_flux, systems
from physverify.solvers import pyclaw_step as P

SOURCE = "riemann/shallow_1D_py.py"
SPECS = {"roe": "broken-shallow-water-roe-order1.json", "hll": "shallow-water-hll-order1.json"}
CBAR = "sqrt(g*(hL + hR)/2)"
SOURCE_C = parse("sqrt(0.5*g*(hL+hR))")
# Exact trees of positive roots. The two spellings for C have equal radicands.
ROOTS = {parse("sqrt(hL)"): var("a"), parse("sqrt(hR)"): var("b"),
         SOURCE_C: var("C"), parse(CBAR): var("C"),
         parse("sqrt(g*hL)"): var("cL"), parse("sqrt(g*hR)"): var("cR")}
POSITIVE = {var("hL"), var("hR"), *ROOTS, parse("sqrt(hL)+sqrt(hR)")}


def require(ok, why):
    if not ok:
        raise ValueError(why)


class Scalar:
    """Build unsimplified E trees. Audit partial operations as they occur."""
    def __init__(self, e):
        self.e = e

    def __bool__(self):
        raise TypeError("symbolic truth test")

    def __eq__(self, other):
        raise TypeError("symbolic comparison")

    def __add__(self, y): return Scalar(E("add", (self.e, y.e)))
    def __sub__(self, y): return Scalar(E("sub", (self.e, y.e)))
    def __neg__(self): return Scalar(E("neg", (self.e,)))

    def __mul__(self, y):
        if isinstance(y, np.ndarray):  # let the object ufunc dispatch elementwise
            return NotImplemented
        return Scalar(E("mul", (self.e, y.e)))

    def __rmul__(self, x):
        require(type(x) is float and x == 0.5, "unexpected multiplier")
        return Scalar(lit(x)) * self

    def __pow__(self, k):
        require(type(k) is int and k == 2, "expected square")
        return Scalar(E("powi", (self.e,), q=2))

    def __truediv__(self, y):
        if y.e not in POSITIVE:
            sw_flux._gap(y.e, {SOURCE_C: "positive mean sound speed"})  # raises unless strictly negative
        return Scalar(E("div", (self.e, y.e)))


def sqrt(x):
    require(x.shape == (1,), "expected one column")
    root = E("sqrt", (x[0].e,))
    require(root in ROOTS, "unproved radicand")
    return np.array([Scalar(root)], dtype=object)


def extremum(op):
    def reduce(x, axis):
        require(axis == 0 and x.shape in ((2, 1), (4, 1)), "unexpected reduction")
        # Pair adjacent rows. piecewise writes the exact real extremum with sqrt of a square.
        rows = [v.e for v in x[:, 0]]
        while len(rows) > 1:
            rows = [piecewise(op, a, b) for a, b in zip(rows[::2], rows[1::2], strict=True)]
        return np.array([Scalar(rows[0])], dtype=object)
    return reduce


def guard(name):
    """Check the syntax of this pinned function before ordinary Python executes it."""
    tree = ast.parse(P.vendored_source(SOURCE))
    fn, = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == name]
    for n in ast.walk(fn):
        if isinstance(n, ast.If):
            require(ast.unparse(n.test) == "problem_data['efix']", "unexpected branch")
        elif isinstance(n, ast.For):
            require(ast.unparse(n.iter) in ("range(num_eqn)", "range(num_waves)"), "unexpected loop")
        elif isinstance(n, ast.Call):
            require(ast.unparse(n.func) in ("np.empty", "np.zeros", "np.sqrt", "np.min", "np.max",
                                             "range", "NotImplementedError"), "unexpected call")
        elif not isinstance(n, (ast.FunctionDef, ast.arguments, ast.arg, ast.Expr, ast.Constant, ast.Assign,
                                ast.AugAssign, ast.Name, ast.Load, ast.Store, ast.Attribute, ast.Subscript,
                                ast.Tuple, ast.Slice, ast.keyword, ast.Return, ast.Raise, ast.BinOp,
                                ast.UnaryOp, ast.USub, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)):
            raise ValueError(f"unsupported syntax {type(n).__name__}")


def trace(kind):
    name = f"shallow_{kind}_1D"
    guard(name)
    shim = SimpleNamespace(empty=P._ordered(np.empty),
                           zeros=lambda shape: np.full(shape, Scalar(lit(0)), dtype=object),
                           sqrt=sqrt, min=extremum("min"), max=extremum("max"))
    mod = P._exec(SOURCE, {"numpy": shim}, "clawpack.riemann.shallow_1D_py")
    require((mod.num_eqn, mod.num_waves) == (2, 2), "expected two equations and two waves")

    def column(side):
        return np.array([[Scalar(var(c + side))] for c in ("h", "m")], dtype=object)

    out = getattr(mod, name)(column("L"), column("R"), None, None, {"grav": Scalar(var("g")), "efix": False})
    for x, shape in zip(out, [(2, 2, 1), (2, 1), (2, 1), (2, 1)], strict=True):
        require(x.shape == shape and all(type(t) is Scalar for t in x.flat), "unexpected solver output")
    unwrap = np.vectorize(lambda t: t.e, otypes=[object])
    return tuple(unwrap(x[..., 0]) for x in out)


def add(x, y): return E("add", (x, y))
def sub(x, y): return E("sub", (x, y))
def mul(x, y): return E("mul", (x, y))


def compare(spec, out):
    """Return the unmatched (check, component) pairs. Unsupported input raises."""
    require(sw_flux._in_scope(spec), "unexpected spec domain or fields")
    sys = systems.read(spec)
    sw_flux._audit(spec, sys)  # both PDE and numerical fluxes, before any cancellation
    require(sys["flux"] == list(map(parse, systems.SW_FLUX)), "unexpected PDE flux")
    sw_flux._interfaces(sys)

    # Every admissible input has this representation. The new divisor a²+b² is positive.
    coordinates = {"hL": parse("a^2"), "hR": parse("b^2"), "g": parse("2*C^2/(a^2+b^2)")}
    atoms = {}

    def normal(e):
        if e.kind == "var":
            return coordinates.get(e.name, e)
        if e.kind == "sqrt":
            return ROOTS[e]  # unknown root outside a recognized extremum fails closed
        if match := sw_flux._extremum(e):
            op, pair = match
            x, y = map(normal, pair)
            if op == "max" and y == lit(0):
                return sub(x, atom("min", x, y))
            return atom(op, x, y)
        return E(e.kind, tuple(map(normal, e.args)), e.name, e.q)

    def atom(op, x, y):
        return atoms.setdefault((op, x, y), var(f"_ext{len(atoms)}"))

    def equal(x, y):
        nf = defined._nf(sub(normal(x), normal(y)), {})
        require(nf is not None and nf[1], "no rational normal form")
        return not nf[0]

    wave, speed, minus, plus = out
    misses = set()
    for i, (c, f, F) in enumerate(zip(sys["state"], sys["flux"], sys["nf"], strict=True)):
        def at(side):
            return substitute(f, {k: var(k + side) for k in sys["state"]})

        def weighted(weight):
            total = lit(0)
            for p in range(2):
                total = add(total, mul(weight(speed[p]), wave[i, p]))
            return total

        left, right = at("L"), at("R")
        jump = sub(right, left)
        checks = {
            "waves": equal(add(*wave[i]), sub(var(c + "R"), var(c + "L"))),
            "speed times waves": equal(weighted(lambda s: s), jump),
            "amdq": minus[i] == weighted(lambda s: piecewise("min", s, lit(0))),
            "apdq": plus[i] == weighted(lambda s: piecewise("max", s, lit(0))),
            "balance": equal(add(minus[i], plus[i]), jump),
            "left": equal(add(left, minus[i]), F),
            "right": equal(sub(right, plus[i]), F),
        }
        misses.update((label, c) for label, ok in checks.items() if not ok)
    return misses


def changed(spec, kind, drop_roe=False):
    """Perturb only the flux strings. Keep a common pair in HLL unless testing the domain refusal."""
    u = "(mL/sqrt(hL) + mR/sqrt(hR))/(sqrt(hL) + sqrt(hR))"
    pair = f"{u} + {CBAR}, {u} - {CBAR}"
    left = "mL/hL + sqrt(g*hL), mL/hL - sqrt(g*hL)"
    right = "mR/hR + sqrt(g*hR), mR/hR - sqrt(g*hR)"

    def replace(s):
        if kind == "roe":
            return s.replace(CBAR, "sqrt(g*hL)")
        for op, local in (("min", left), ("max", right)):
            old = f"{op}({op}({pair}), {op}({local}))"
            new = f"{op}({local})" if drop_roe else f"{op}({op}({left}), {op}({right}))"
            require(old in s, "missing HLL speed")
            s = s.replace(old, new)
        return s

    return dict(spec, scheme={"numerical_flux": list(map(replace, spec["scheme"]["numerical_flux"]))})


def main():
    for path in (P.CLASSIC, P.STATE):
        P.vendored_source(path)  # line references in the note, no execution of the step
    for kind, file in SPECS.items():
        spec = json.loads((P.ROOT / "specs/shallow-water" / file).read_text())
        out = trace(kind)
        misses = compare(spec, out)
        require(not misses, (kind, misses))
        print(kind, "h,m match waves, speed times waves, amdq, apdq, balance, left and right flux")

        misses = compare(changed(spec, kind), out)
        require(misses == {(side, c) for side in ("left", "right") for c in ("h", "m")}, misses)
        print(kind, "changed speeds lose both flux matches for h,m")

        wave, speed, minus, plus = out
        wrong = plus.copy()
        wrong[1] = plus[0]
        misses = compare(spec, (wave, speed, minus, wrong))
        require(misses == {("apdq", "m"), ("balance", "m"), ("right", "m")}, misses)
        print(kind, "wrong apdq momentum loses only apdq, balance and right flux for m")

        if kind == "hll":
            unsafe = changed(spec, kind, drop_roe=True)
            parsed = systems.read(unsafe)
            try:
                sw_flux._audit(unsafe, parsed)
            except sw_flux._Undecided:
                print(kind, "one-sided local speeds refused at domain audit")
            else:
                raise ValueError("expected domain refusal")


if __name__ == "__main__":
    main()
