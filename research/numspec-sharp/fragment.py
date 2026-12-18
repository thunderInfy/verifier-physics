"""Bound-free signed Burgers specs and exact quadratic pieces on the unit box."""

import json
import operator
import sys
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Load the two stdlib-only leaves directly. schemes.__init__ imports numpy.
sys.path[:0] = [str(ROOT), str(ROOT / "physverify/schemes")]
from physverify import expr, limits  # noqa: E402

AXES = range(3)
NAMES = "xyz"
OPS = {"add": operator.add, "sub": operator.sub, "mul": operator.mul, "div": operator.truediv}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    def unique(items):
        obj = dict(items)
        require(len(items) == len(obj), "duplicate JSON key")
        return obj

    return json.loads(Path(path).read_text(), object_pairs_hook=unique)


def keys(obj, expected):
    require(type(obj) is dict and obj.keys() == set(expected), f"expected keys {expected}")


def parse(spec):
    require(type(spec) is dict, "expected spec object")
    if isinstance(spec.get("claims"), dict):
        require("monotone_cfl" not in spec["claims"], "delete claims.monotone_cfl before inference")
    keys(spec, ("name", "pde", "scheme", "named_claims", "claims"))
    require(type(spec["name"]) is str and spec["pde"] == {"flux": "u^2/2"}, "expected signed Burgers")
    require(spec["named_claims"] == ["monotone_under_cfl"] and spec["claims"] == {},
            "only monotone_under_cfl with empty claims supported")
    keys(spec["scheme"], ("numerical_flux",))
    source = spec["scheme"]["numerical_flux"]
    require(type(source) is str and len(source) <= 512, "expected a short flux expression")
    flux = expr.parse(source)
    require(expr.variables(flux) <= {"uL", "uR"}, "only uL and uR allowed")
    require(degree(flux) in (2, None), "expected degree two or zero flux")
    return flux


def postorder(root):
    seen = set()

    def walk(e):
        if id(e) not in seen:
            seen.add(id(e))
            for child in e.args:
                yield from walk(child)
            yield e

    return list(walk(root))


def degree(root):
    """None is polymorphic zero. Check before cancellation, even under a zero factor."""
    degrees = {}
    for e in postorder(root):
        args = [degrees[id(a)] for a in e.args]
        k = e.kind
        if k == "var":
            d = 1
        elif k == "lit":
            d = 0 if e.q else None
        elif k == "neg":
            d = args[0]
        elif k in ("add", "sub"):
            ds = set(args) - {None}
            require(len(ds) <= 1, "mixed degrees")
            d = next(iter(ds), None)
        elif k == "mul":
            d = None if None in args else sum(args)
            require(d is None or d <= 2, "degree exceeds two")
        elif k == "div":
            b = e.args[1]
            require(b.kind == "lit" and b.q, "need nonzero literal divisor")
            d = args[0]
        elif k == "powi" and e.q == 2 and args[0] in (1, None):
            d = 2 if args[0] else None
        elif k == "sqrt" and e.args[0].kind == "powi" and e.args[0].q == 2:
            d = degrees[id(e.args[0].args[0])]
            require(d in (1, None), "expected linear guard")
        else:
            raise ValueError(f"unsupported operation or degree for {k}")
        degrees[id(e)] = d
    return degrees[id(root)]


def dot(a, b):
    return sum((x * y for x, y in zip(a, b, strict=True)), Q(0))


# A row (a,b,c,d) means ax + by + cz + d >= 0.
BASIS = tuple(tuple(Q(i == j) for j in AXES) for i in AXES)
BOX = tuple(tuple(s * x for x in e) + (Q(1),) for e in BASIS for s in (1, -1))
PAIRS = tuple(combinations(AXES, 2))
SAMPLES = BASIS + tuple(tuple(BASIS[i][k] + BASIS[j][k] for k in AXES) for i, j in PAIRS)


@dataclass(frozen=True)
class Cell:
    rows: tuple
    partials: tuple  # each row gives coefficients of a linear partial of P


def cells(flux):
    """Fix every abs sign before evaluation, extending each branch polynomial globally."""
    x, y, z = map(expr.var, NAMES)
    left = expr.substitute(flux, {"uL": x, "uR": y})
    right = expr.substitute(flux, {"uL": y, "uR": z})
    nodes = postorder(expr.intern(expr.E("sub", (left, right))))
    count = sum(e.kind == "sqrt" for e in nodes)
    require(2**count <= limits.MAX_SIGN_CELLS, "too many sign masks")
    for mask in product("+-", repeat=count):
        signs = iter(mask)
        rows = list(BOX)
        values = {}
        for e in nodes:
            a = [values[id(child)] for child in e.args]
            k = e.kind
            if k == "sqrt":
                linear = values[id(e.args[0].args[0])]
                sign = next(signs)
                v = linear if sign == "+" else tuple(-t for t in linear)
                if any(v[:3]):
                    rows.append(v[:3] + (Q(0),))
                elif sign == "-":
                    break  # identically zero on this branch, keep only +
            elif k == "var":
                v = tuple(p[NAMES.index(e.name)] for p in SAMPLES)
            elif k == "lit":
                v = (e.q,) * len(SAMPLES)
            elif k == "neg":
                v = tuple(-t for t in a[0])
            elif k == "powi":
                v = tuple(t * t for t in a[0])
            else:
                v = tuple(map(OPS[k], *a))
            values[id(e)] = v
        else:
            # Polarization of the final P, homogeneous quadratic by construction.
            matrix = [[Q(0)] * 3 for _ in AXES]
            for i in AXES:
                matrix[i][i] = 2 * v[i]
            for (i, j), value in zip(PAIRS, v[3:], strict=True):
                matrix[i][j] = matrix[j][i] = value - v[i] - v[j]
            yield "".join(mask), Cell(tuple(rows), tuple(map(tuple, matrix)))
