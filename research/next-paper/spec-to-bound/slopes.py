"""Grid check of the slopes L1, L2 derived by hand in GENERAL_THEOREM.md, in exact rational arithmetic, no Lean.

    uv run python research/next-paper/spec-to-bound/slopes.py

States are the multiples of M/n in [-M, M], with M = 1. For each flux it prints the largest difference quotient
    L1 grid = |F(a + h, b) - F(a, b)| / h        L2 grid = |F(a, b + h) - F(a, b)| / h
and "shared": the largest sum of the two when the step a -> a + h is the same one, which is the change of the state in
the middle of the scheme. A quotient between two states is at most the slope bound, so the values are LOWER bounds for
L1, L2 and the shared sum. That they tend to the values derived by hand is a check, not a proof.
The exact limits are read from runs.json, where Lean's answers are recorded.
"""

import json
import math
from fractions import Fraction
from pathlib import Path

from physverify import expr

HERE = Path(__file__).resolve().parent
SPECS = HERE.parents[2] / "specs/generated/burgers"
GRIDS = (4, 8, 16, 32)
# name -> file, and L1/M, L2/M, shared/M derived by hand
BY_HAND = {
    "Rusanov, local speed": ("rusanov", 2, 2, 3),
    "Engquist-Osher": ("engquist-osher", 1, 1, 1),
    "Godunov, square form": ("godunov", 1, 1, 1),
    "Godunov, max form": ("godunov-max-form", 1, 1, 1),
}
# The flux of the cited library's Rusanov instance, for Burgers on [-1, 1]: the speed is the constant M = 1.
CONSTANT_SPEED = "(uL^2 + uR^2)/4 - (uR - uL)/2"


def flux_text(name: str) -> str:
    return json.loads((SPECS / f"{name}.json").read_text())["scheme"]["numerical_flux"]


def value(e: expr.E, state: dict) -> Fraction:
    if e.kind == "var":
        return state[e.name]
    if e.kind == "lit":
        return e.q
    v = [value(a, state) for a in e.args]
    if e.kind == "sqrt":
        r = Fraction(math.isqrt(v[0].numerator), math.isqrt(v[0].denominator))
        if r * r != v[0]:
            raise ValueError(f"the root of {v[0]} is not rational")
        return r
    if e.kind == "powi":
        return v[0] ** e.q
    return {"neg": lambda: -v[0], "add": lambda: v[0] + v[1], "sub": lambda: v[0] - v[1], "mul": lambda: v[0] * v[1],
            "div": lambda: v[0] / v[1]}[e.kind]()


def slopes(text: str, n: int) -> tuple[Fraction, Fraction, Fraction]:
    """The largest quotients L1, L2 and shared sum on the grid. Fails if F falls in uL or rises in uR somewhere on it."""
    e = expr.parse(text)
    grid = [Fraction(i, n) for i in range(-n, n + 1)]
    F = [[value(e, {"uL": a, "uR": b}) for b in grid] for a in grid]
    ks = range(2 * n)
    left = [max((F[k + 1][j] - F[k][j]) * n for j in range(2 * n + 1)) for k in ks]
    right = [max((F[i][k] - F[i][k + 1]) * n for i in range(2 * n + 1)) for k in ks]
    if any(F[k + 1][j] < F[k][j] or F[j][k + 1] > F[j][k] for k in ks for j in range(2 * n + 1)):
        raise ValueError("the flux is not monotone on the grid")
    return max(left), max(right), max(a + b for a, b in zip(left, right))


def exact_limit(text: str) -> Fraction:
    """Lean's certified limit for this flux string, from runs.json."""
    strings = json.loads((HERE / "runs.json").read_text())["coverage"]["strings"]
    (answers,) = [s["answers"] for s in strings if s["numerical_flux"] == text]
    (answer,) = answers
    word, limit = answer.split()
    assert word == "certified"
    return Fraction(limit)


def main() -> None:
    rows = [(name, flux_text(f), l1, l2, shared) for name, (f, l1, l2, shared) in BY_HAND.items()]
    rows.append(("(library's Rusanov, constant speed)", CONSTANT_SPEED, 1, 1, None))
    for name, text, l1, l2, shared in rows:
        print(name)
        for n in GRIDS:
            a, b, both = slopes(text, n)
            assert a <= l1 and b <= l2 and (shared is None or both <= shared), "a grid value is above the bound by hand"
            print(f"  n = {n:2}: L1 >= {str(a):7} L2 >= {str(b):7} shared >= {both}")
        print(f"  by hand: L1 = {l1}, L2 = {l2}; general theorem: CFL <= {Fraction(1, l1 + l2)}")
        if shared is not None:
            print(f"  shared = {shared}, on paper: CFL <= {Fraction(1, shared)}; exact limit, Lean: {exact_limit(text)}")


if __name__ == "__main__":
    main()
