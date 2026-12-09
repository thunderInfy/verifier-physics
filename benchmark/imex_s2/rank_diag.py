"""Rank diagnostic for an IMEX stage 2 UNKNOWN by rank deficiency (FLOAT, labelled diagnostic; no verdict depends on
it). Given the literal-variable input of one pair, a point of the literal variables (the Newton point of reading (a)
when the certificate has one) and the coloured-tree conditions of order <= p, it reports which conditions form a
maximal independent set at the point (greedy, in irk_imex.coloured_trees order: a condition is kept when it raises
the numerical rank of the kept rows, numpy.linalg.matrix_rank with its default tolerance) and, for every other
condition with a nonzero gradient, the kept conditions it depends on (least-squares coefficients above 1e-9).

Entry expressions are parsed by physverify.identify's parser (the literal-variable language of addendum (c)(3)) and
evaluated in float64 forward mode. Nothing here is exact.
"""
from __future__ import annotations

from fractions import Fraction

import numpy as np

from physverify import identify, irk_imex


class Dual:
    __slots__ = ("v", "g")

    def __init__(self, v, g):
        self.v, self.g = float(v), g

    def __add__(self, o):
        return Dual(self.v + o.v, self.g + o.g)

    def __sub__(self, o):
        return Dual(self.v - o.v, self.g - o.g)

    def __mul__(self, o):
        return Dual(self.v * o.v, self.g * o.v + o.g * self.v)

    def __truediv__(self, o):
        return Dual(self.v / o.v, (self.g * o.v - o.g * self.v) / (o.v * o.v))

    def __neg__(self):
        return Dual(-self.v, -self.g)


def _ev(node, vals, nv):
    k = node[0]
    if k == "c":
        return Dual(float(node[1]), np.zeros(nv))
    if k == "v":
        return vals[node[1]]
    if k == "neg":
        return -_ev(node[1], vals, nv)
    if k == "pow":
        out, base = Dual(1.0, np.zeros(nv)), _ev(node[1], vals, nv)
        for _ in range(node[2]):
            out = out * base
        return out
    a, b = _ev(node[1], vals, nv), _ev(node[2], vals, nv)
    return {"+": a.__add__, "-": a.__sub__, "*": a.__mul__, "/": a.__truediv__}[k](b)


def jacobian(literals: dict, AE, bE, AI, bI, p: int, point: dict):
    """(variables, labels, J) at the point: J[r][j] = d condition_r / d variable_j (float)."""
    parser = identify._Parser(literals)
    s = len(bE)
    trees = {}
    for side, A, b in (("E", AE, bE), ("I", AI, bI)):
        for i in range(s):
            for j in range(s):
                trees[(f"A_{side}", i, j)] = parser.parse(A[i][j], f"A_{side}[{i + 1}][{j + 1}]", j >= i)
        for i in range(s):
            trees[(f"b_{side}", i)] = parser.parse(b[i], f"b_{side}[{i + 1}]", False)
    names = []
    for t in trees.values():
        for n in identify._names(t):
            if n not in names:
                names.append(n)
    nv = len(names)
    texts = {**parser.literals, **parser.inline}
    vals = {}
    for j, n in enumerate(names):
        g = np.zeros(nv)
        g[j] = 1.0
        x = point.get(n, texts.get(n))
        vals[n] = Dual(float(Fraction(x)) if isinstance(x, str) else float(x), g)
    ent = {k: _ev(t, vals, nv) for k, t in trees.items()}
    tabs = {c: ([[ent[(f"A_{c}", i, j)] for j in range(s)] for i in range(s)], [ent[(f"b_{c}", i)] for i in range(s)])
            for c in "EI"}
    phi = {}

    def weights(label):
        if label not in phi:
            vec = [Dual(1.0, np.zeros(nv)) for _ in range(s)]
            for ch in irk_imex._cchildren(label):
                w, A = weights(ch), tabs[ch[0]][0]
                vec = [vec[i] * _dot(A[i], w, nv) for i in range(s)]
            phi[label] = vec
        return phi[label]

    labels, rows = [], []
    for lab, _n, _g in irk_imex.coloured_trees(p):
        r = _dot(tabs[lab[0]][1], weights(lab), nv)
        labels.append(lab)
        rows.append(r.g)
    return names, labels, np.array(rows) if rows else np.zeros((0, nv))


def _dot(a, b, nv):
    out = Dual(0.0, np.zeros(nv))
    for x, y in zip(a, b):
        out = out + x * y
    return out


def diagnose(literals: dict, AE, bE, AI, bI, p: int, point: dict, point_label: str) -> dict:
    names, labels, J = jacobian(literals, AE, bE, AI, bI, p, point)
    involved = [k for k in range(len(labels)) if np.any(J[k] != 0)]
    kept: list[int] = []
    for k in involved:
        if np.linalg.matrix_rank(J[kept + [k]]) > len(kept):
            kept.append(k)
    dependent = []
    for k in involved:
        if k in kept:
            continue
        coef, *_ = np.linalg.lstsq(J[kept].T, J[k], rcond=None)
        dependent.append({"condition": labels[k],
                          "on": {labels[kept[j]]: float(c) for j, c in enumerate(coef) if abs(c) > 1e-9}})
    return {"label": "diagnostic (float64; no verdict depends on it)", "point": point_label,
            "variables": len(names), "m": len(involved), "rank": len(kept),
            "independent": [labels[k] for k in kept], "dependent": dependent}
