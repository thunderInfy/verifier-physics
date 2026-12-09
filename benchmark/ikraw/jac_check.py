"""Rank of the Jacobian of the 4 order-3 conditions in the 6 entries of 2-stage Radau IIA, exactly (conditions written
out by hand; each is of degree <= 3 in every single variable, so central differences at steps 1 and 1/2 with one
Richardson step give the exact partial derivative). Backs ladder row M2 of the implicit-Krawczyk prereg entry
(implicit function theorem argument). Standalone (Fraction only); expected_oracle.py loads it by path.

    uv run python benchmark/ikraw/jac_check.py
"""
from fractions import Fraction as F

NAMES = ["A[1][1]", "A[1][2]", "A[2][1]", "A[2][2]", "b[1]", "b[2]"]
R2 = [F(5, 12), F(-1, 12), F(3, 4), F(1, 4), F(3, 4), F(1, 4)]


def conds(x):
    a11, a12, a21, a22, b1, b2 = x
    c1, c2 = a11 + a12, a21 + a22
    return [b1 + b2 - 1,
            b1 * c1 + b2 * c2 - F(1, 2),
            b1 * (a11 * c1 + a12 * c2) + b2 * (a21 * c1 + a22 * c2) - F(1, 6),
            b1 * c1 ** 2 + b2 * c2 ** 2 - F(1, 3)]


def jac(x):
    # each condition is a polynomial of degree <= 3 in each variable; the central difference with step h has error
    # (h^2/6) f''' ; take two steps and Richardson-extrapolate: exact for degree <= 4 in that variable
    J = []
    for k in range(4):
        row = []
        for v in range(6):
            def d(h):
                xp = list(x); xm = list(x)
                xp[v] += h; xm[v] -= h
                return (conds(xp)[k] - conds(xm)[k]) / (2 * h)
            row.append((4 * d(F(1, 2)) - d(F(1))) / 3)
        J.append(row)
    return J


def rank(M):
    M = [list(r) for r in M]
    r = 0
    for c in range(len(M[0])):
        piv = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                f = M[i][c] / M[r][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
    return r


def without(J, name):
    k = NAMES.index(name)
    return [r[:k] + r[k + 1:] for r in J]


def main():
    print("conditions at R2:", [str(v) for v in conds(R2)])
    J = jac(R2)
    print("Jacobian rows (columns " + ", ".join(NAMES) + "):", [[str(v) for v in r] for r in J])
    print("rank:", rank(J))
    print("rank without the A[2][1] column:", rank(without(J, "A[2][1]")))


if __name__ == "__main__":
    main()
