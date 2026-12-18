"""Solver-free certificate and pair replay. Shares the typed sign expansion with discovery."""

import re
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations

from fragment import AXES, NAMES, Cell, cells, dot, keys, parse, require
import replay


def rational(s):
    require(type(s) is str and re.fullmatch(r"-?[0-9]+(?:/[1-9][0-9]*)?", s),
            "expected integer or fraction string")
    return Q(s)


def triple(items):
    require(type(items) is list and len(items) == 3, "expected three coordinates")
    return tuple(map(rational, items))


def combine(rows, weights):
    require(type(weights) is dict and weights.keys() <= {str(i) for i in range(len(rows))},
            "invalid multiplier indices")
    terms = [(rational(q), rows[int(i)]) for i, q in weights.items()]
    require(all(q > 0 for q, _ in terms), "sparse multipliers must be positive")
    return tuple(sum((q * row[j] for q, row in terms), Q(0)) for j in range(4))


def vertex(rows, v):
    active = []
    for r in rows:
        slack = dot(r, (*v, 1))
        require(slack >= 0, "infeasible endpoint")
        if slack == 0:
            active.append(r[:3])
    for (a, b, c), (d, e, f), (g, h, i) in combinations(active, 3):
        if a*(e*i - f*h) - b*(d*i - f*g) + c*(d*h - e*g):
            return
    raise ValueError("endpoint is not a vertex")


@dataclass(frozen=True)
class Anchor:
    cell: Cell
    axis: int
    point: tuple
    inside: tuple
    value: Q


@dataclass(frozen=True)
class Result:
    radius: Q | None  # None means unbounded
    full: int
    thin: int
    ranges: tuple
    anchor: Anchor | None

    def summary(self):
        return {"radius": "inf" if self.radius is None else str(self.radius),
                "full": self.full, "thin": self.thin,
                "partials_P": [list(map(str, pair)) for pair in self.ranges],
                "limiting_axis": NAMES[self.anchor.axis] if self.anchor else None}


def verify(spec, cert):
    expected = dict(cells(parse(spec)))
    keys(cert, ("flux", "radius", "cells"))
    require(cert["flux"] == spec["scheme"]["numerical_flux"], "different flux")
    keys(cert["cells"], expected.keys())
    lows, highs = [[] for _ in AXES], [[] for _ in AXES]
    full = 0
    for mask, cell in expected.items():
        record = cert["cells"][mask]
        require(type(record) is dict, "expected cell record")
        if "thin" in record:
            keys(record, ("thin",))
            weights = record["thin"]
            require(weights and combine(cell.rows, weights) == (0, 0, 0, 0),
                    "invalid thin-cell proof")
            continue

        keys(record, ("inside", "bounds"))
        g = triple(record["inside"])
        require(all(dot(row, (*g, 1)) > 0 for row in cell.rows), "need strict interior")
        full += 1
        bounds = record["bounds"]
        require(type(bounds) is list and len(bounds) == 6, "missing extrema")
        for j, item in enumerate(bounds):
            require(type(item) is list and len(item) == 2, "expected vertex and dual")
            v = triple(item[0])
            vertex(cell.rows, v)
            i = j // 2
            a = cell.partials[i]
            value = dot(a, v)
            sign = 1 if j % 2 == 0 else -1
            target = tuple(sign * q for q in (*a, -value))
            require(combine(cell.rows, item[1]) == target, "invalid dual identity")
            if sign > 0:
                lows[i].append(Anchor(cell, i, v, g, value))
            else:
                highs[i].append(value)

    require(full, "no full cells")
    minima = [min(items, key=lambda p: p.value) for items in lows]
    ranges = tuple((p.value, max(highs[p.axis])) for p in minima)
    outer = min((minima[0], minima[2]), key=lambda p: p.value)
    if outer.value < 0:
        radius, anchor = Q(0), outer
    elif minima[1].value < 0:
        radius, anchor = -1 / minima[1].value, minima[1]
    else:
        radius, anchor = None, None
    result = Result(radius, full, len(expected) - full, ranges, anchor)
    require(cert["radius"] == result.summary()["radius"], "incorrect radius")
    return result


def parameters(c, lam):
    require(type(c) is Q and type(lam) is Q and c >= 0 and lam > 0, "need rational c >= 0 and lambda > 0")


def replay_pair(spec, pair, c, lam):
    """Check a concrete counterexample without cells, derivatives or optimization."""
    parameters(c, lam)
    flux = parse(spec)
    keys(pair, ("c", "lambda", "u", "v", "H"))
    require(rational(pair["c"]) == c and rational(pair["lambda"]) == lam, "wrong parameters")
    u, v = triple(pair["u"]), triple(pair["v"])
    require(all(a <= b for a, b in zip(u, v)), "unordered")
    require(all(lam * abs(a) <= c for a in u + v), "outside signed box")

    def F(p, q):
        return replay.value(flux, {"uL": p, "uR": q})

    def H(a, b, d):
        return b - lam * (F(b, d) - F(a, b))

    before, after = H(*u), H(*v)
    require(pair["H"] == [str(before), str(after)] and before > after, "unconfirmed drop")


def witness(spec, cert, c, lam):
    parameters(c, lam)
    result = verify(spec, cert)
    require(result.radius is not None and c > result.radius, "need c above a finite radius")
    a = result.anchor
    i = a.axis
    cell = a.cell
    base = Q(i == 1)
    margin = -(base + c * a.value)
    at_g = base + c * dot(cell.partials[i], a.inside)
    t = margin / (2 * (margin + abs(at_g)))
    w = tuple((1 - t)*x + t*y for x, y in zip(a.point, a.inside))
    h = min(dot(r, (*w, 1)) / (2 * abs(r[i])) for r in cell.rows if r[i])
    # Symmetric endpoints cancel the quadratic remainder in the difference.
    states, outputs = [], []
    for step in (-h, h):
        p = tuple(x + step if j == i else x for j, x in enumerate(w))
        require(all(dot(r, (*p, 1)) > 0 for r in cell.rows), "step left cell")
        states.append([str(x * c / lam) for x in p])
        quadratic = dot(p, tuple(dot(row, p) for row in cell.partials)) / 2
        outputs.append(str(c / lam * (p[1] + c * quadratic)))
    pair = {"c": str(c), "lambda": str(lam), "u": states[0], "v": states[1], "H": outputs}
    replay_pair(spec, pair, c, lam)
    return pair
