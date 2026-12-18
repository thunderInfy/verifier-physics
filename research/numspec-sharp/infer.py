"""Discovery only. Check the result with verify.py before relying on it."""

from fractions import Fraction as Q
from itertools import combinations

from fragment import AXES, NAMES, cells, dot, parse, require
import exactlp


def cross(a, b):
    return tuple(a[i] * b[j] - a[j] * b[i] for i, j in ((1, 2), (2, 0), (0, 1)))


def vertices(rows):
    # Intersect independent triples of supporting planes and filter against all rows.
    seen = set()
    for a, b, c in combinations(rows, 3):
        bc = cross(b, c)
        det = dot(a[:3], bc)
        if det:
            ca, ab = cross(c, a), cross(a, b)
            v = tuple(-(a[3]*bc[i] + b[3]*ca[i] + c[3]*ab[i]) / det for i in AXES)
            if v not in seen and all(dot(r, (*v, 1)) >= 0 for r in rows):
                seen.add(v)
                yield v


def sparse(weights):
    return {str(i): str(q) for i, q in enumerate(weights) if q}


def thin(rows):
    # A positive dependence prevents simultaneous strict inequalities.
    matrix = [list(col) for col in zip(*rows)] + [[Q(1)] * len(rows)]
    result = exactlp.minimize([Q(0)] * len(rows), matrix, [Q(0)] * 4 + [Q(1)])
    require(result["status"] == "optimal", "no thin-cell proof")
    return {"thin": sparse(result["z"])}


def endpoint(conditions, points, gradient, sign):
    target = tuple(sign * x for x in gradient)
    value, point = min((dot(target, p), p) for p in points)
    proof = exactlp.farkas(conditions, (-value, dict(zip(NAMES, target))), NAMES)
    require(proof and proof["remainder"] == 0, "missing dual optimum")
    return sign * value, [list(map(str, point)), sparse(proof["multipliers"])]


def infer(spec):
    records = {}
    minima = [Q(0)] * 3  # all linear partials vanish at the origin
    for mask, cell in cells(parse(spec)):
        points = list(vertices(cell.rows))
        require(points, "missing vertices")
        g = tuple(sum(coords) / len(points) for coords in zip(*points))
        if any(dot(row, (*g, 1)) == 0 for row in cell.rows):
            records[mask] = thin(cell.rows)
            continue

        conditions = [(r[3], dict(zip(NAMES, r[:3])), ">=") for r in cell.rows]
        bounds = []
        for i, gradient in enumerate(cell.partials):
            lo, lower = endpoint(conditions, points, gradient, 1)
            _, upper = endpoint(conditions, points, gradient, -1)
            bounds.extend((lower, upper))
            minima[i] = min(minima[i], lo)
        records[mask] = {"inside": list(map(str, g)), "bounds": bounds}

    x, y, z = minima
    radius = "0" if min(x, z) < 0 else str(-1 / y) if y < 0 else "inf"
    return {"flux": spec["scheme"]["numerical_flux"], "radius": radius, "cells": records}
