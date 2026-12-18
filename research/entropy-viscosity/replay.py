"""Exact arithmetic replay of the 2,4,6 batch. See README.md for scope."""

import argparse
from fractions import Fraction as Q
import json
import sys


POWERS = (2, 4, 6)
WIDTH = Q(1, 10**12)
TRIAL = Q(1, 6)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def jump(p, left, right, r):
    """Evaluate the prescribed jump, including the unexpanded potential."""
    L, R, r = map(Q, (left, right, r))
    vL, vR = L**(p-1), R**(p-1)
    psiL = vL * (L**2 / 2) - L**(p+1) / (p+1)
    psiR = vR * (R**2 / 2) - R**(p+1) / (p+1)
    flux = (L**2 + R**2) / 4 - (r / 2) * max(abs(L), abs(R)) * (R-L)
    return psiR - psiL - (vR-vL) * flux


def evaluate(coeff, t):
    return sum(c * t**i for i, c in enumerate(coeff))


def slope(coeff, t):
    return sum(i * c * t**(i-1) for i, c in enumerate(coeff) if i)


def polynomials(record, p):
    n, d, w, transformed = (record.pop(key) for key in ("N", "D", "W", "negative_transform"))
    degree = 2*p - 4
    for coeff, size in zip((n, d, w, transformed), (p, p-1, degree+1, degree+1)):
        require(type(coeff) is list and len(coeff) == size
                and all(type(c) is int for c in coeff), "integer coefficient array")
    require(d == [2*(p+1)] * (p-1), "geometric denominator")

    # Degree <= p+1 after clearing the double diagonal zero. M=1 here.
    for i in range(p+2):
        t = 2*Q(i, p+1) - 1
        a = jump(p, 1, t, 0)
        b = jump(p, 1, t, 1) - a
        require(4*(p+1)*a == (1-t)**2 * evaluate(n, t), "central identity")
        require(4*(p+1)*b == (1-t)**2 * evaluate(d, t), "viscosity identity")
    require(sum(n) == 0, "diagonal extension")

    # Both identities have degree <= 2p-4. No coefficient convolution.
    for y in range(degree+1):
        require(evaluate(w, y) == slope(n, y)*evaluate(d, y) - evaluate(n, y)*slope(d, y),
                "derivative identity")
        require(evaluate(transformed, y) == (1+y)**degree * evaluate(w, Q(-y, 1+y)),
                "negative substitution")
    require(max(transformed) <= 0 and evaluate(w, -1) < 0 and w[0] < 0, "negative side")
    j = next((i for i, c in enumerate(w) if c > 0), None)
    index = record.pop("first_positive_index")
    require(type(index) is type(j) and index == j, "sign index")
    if j is not None:
        require(min(w[j:]) >= 0 and sum(w) > 0, "single minimum")
    return n, d, w, j


def decimals(low, high):
    """Smallest enclosing interval on the output's 15-place grid."""
    scale = 10**15
    a, b = low*scale // 1, -((-high*scale) // 1)
    require(0 <= a <= b and b-a <= WIDTH*scale, "decimal range")
    return [f"{i//scale}.{i%scale:015d}" for i in (a, b)]


def interior(record, n, d, w):
    pair = record.pop("a_bracket")
    require(type(pair) is list and len(pair) == 2 and all(type(s) is str for s in pair),
            "rational bracket")
    lo, hi = map(Q, pair)
    require(pair == [str(lo), str(hi)] and 0 < lo < hi < 1, "root domain")
    # In these two cases the first dyadic mesh of width <= WIDTH/4 suffices.
    grid = 1 << (4*WIDTH.denominator - 1).bit_length()
    require((grid*lo).denominator == 1 and grid*(hi-lo) == 1, "dyadic cell")
    require(evaluate(w, lo) < 0 < evaluate(w, hi), "root signs")
    require(record.pop("a_decimal") == decimals(lo, hi), "root decimals")

    # Enclose -N/D on this positive interval by separating signed sums.
    positive = [max(-c, 0) for c in n]
    negative = [max(c, 0) for c in n]
    low = (evaluate(positive, lo) - evaluate(negative, hi)) / evaluate(d, hi)
    high = (evaluate(positive, hi) - evaluate(negative, lo)) / evaluate(d, lo)
    require(0 < low <= high and high-low <= WIDTH/4, "interior range")
    require(record.pop("interior_decimal") == decimals(low, high), "interior decimals")
    return lo, hi, low, high


def check_record(data, p, failures):
    require(type(data) is dict, "record expected")
    require(("parameter" in data) == failures, "parameter mode mismatch")
    record = data.copy()
    exponent = record.pop("p")
    require(type(exponent) is int and exponent == p, f"expected p={p}")
    n, d, w, j = polynomials(record, p)
    endpoint = Q(1, p+1)
    require(record.pop("endpoint") == str(endpoint)
            and evaluate(n, -1) == endpoint * evaluate(d, -1)
            and jump(p, -1, 1, endpoint) == 0, "opposite states")
    best = (endpoint, endpoint)
    winner = dict(x="-1", orientation="increasing", threshold="h(-1)")
    left, right = -1, 1
    if j is not None:
        lo, hi, low, high = interior(record, n, d, w)
        require(high < endpoint or low > endpoint, "unresolved winner")
        if low > endpoint:
            best = (low, high)
            winner = dict(x="a", orientation="decreasing", threshold="-h(a)")
        if TRIAL >= endpoint:
            left, right = 1, (lo+hi)/2
    require(record.pop("winners") == [winner], "winning state and orientation")
    require(record.pop("least_r_decimal") == decimals(*best), "sharp bound")
    if failures:
        residual = jump(p, left, right, TRIAL)
        require(residual < 0, "strict failure")
        query = record.pop("parameter")
        require(type(query) is dict and query.get("satisfies") is False
                and query == dict(r=str(TRIAL), satisfies=False, L=str(left), R=str(right),
                                  residual=str(residual)), "failure evidence")
    require(not record, "unexpected fields or unsupported parameter mode")


def unique_object(items):
    obj = dict(items)
    require(len(obj) == len(items), "duplicate JSON key")
    return obj


def replay(stream, failures=False):
    records = json.load(stream, object_pairs_hook=unique_object)
    require(type(records) is list and len(records) == len(POWERS), "expected batch [2,4,6]")
    for p, data in zip(POWERS, records):
        try:
            check_record(data, p, failures)
        except KeyError as error:
            raise ValueError(f"p={p} missing field {error}") from error
        except ZeroDivisionError as error:
            raise ValueError(f"p={p} invalid rational") from error


def examples():
    for p in POWERS:
        left, right, r = (1, Q(1, 4), Q(1, 5)) if p == 6 else (-1, 1, TRIAL)
        residual = jump(p, left, right, r)
        require(residual < 0, "example must violate")
        print(f"p={p} L={left} R={right} r={r} jump={residual}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--failures", action="store_true", help="require the --r 1/6 batch")
    args = parser.parse_args()
    try:
        replay(sys.stdin, args.failures)
        print("Accepted 2,4,6 with r=1/6 failures" if args.failures else "Accepted 2,4,6")
        examples()
    except ValueError as exc:
        sys.exit(f"replay rejected input: {exc}")
