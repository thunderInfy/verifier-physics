"""Independent point checks for exact explicit tableaux, without radius search."""

from fractions import Fraction as Q


def canonical(tableau, r):
    """Solve (I+rK)[v | B] = [e | K] row by row. Return v, B and P=rB."""
    if not isinstance(r, Q) or r < 0:
        raise ValueError("Expected a nonnegative Fraction")
    rows = tableau["A"] + [tableau["b"]]
    n = len(rows)
    solved = []
    for i, row in enumerate(rows):
        k = [Q(x) for x in row] + [Q(0)]
        if len(k) != n or any(k[i:]):
            raise ValueError("Expected explicit tableau")
        rhs = [Q(1)] + k
        for j in range(i):
            rhs = [x - r * k[j] * y for x, y in zip(rhs, solved[j], strict=True)]
        solved.append(rhs)
    v = [row[0] for row in solved]
    B = [row[1:] for row in solved]
    return v, B, [[r * x for x in row] for row in B]


def nonnegative(v, matrix):
    return min(v) >= 0 and all(min(row) >= 0 for row in matrix)
