"""Replay the precision count and compare final rounding with direct rational fluxes."""

from fractions import Fraction
from math import floor
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
FAMILY = run_path(str(HERE.parent / "rational-output-family/replay.py"))
FIXED = FAMILY["FIXED"]
check_inventory = FAMILY["check_inventory"]
REPORTS = FIXED["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in (
        "proposalIndex_two_drops",
        "proposalIndex_lt_unique",
        "checkOutput_unique",
        "checkOutput_cover_length",
    )),
    {"NumSpec.Edge.proposalIndex_two_drops"},
)


def flux(left, right):
    speed = max(abs(left), abs(right))
    return (left**2 + right**2)/4 - speed * (right - left)/2


def update(r, triple):
    left, center, right = triple
    return center - r * (flux(center, right) - flux(left, center))


def index(p, value):
    return floor(2**(p+1) * value + Fraction(1, 2))


def controls():
    # At N = 4 the final pair spans two units on the scaled grid.
    for ratio, outer, first, second, narrow, expected in (
        ("4/9", "-3/4", "3/4", "7/8", True, [0]),
        ("8/9", "-3/8", "3/8", "7/16", True, [1]),
        ("1", "-27/64", "27/64", "7/16", True, [2]),
        ("1", "-3/8", "3/8", "7/16", True, [3]),
        ("1", "5/16", "-7/16", "-5/16", True, [4]),
        ("1", "-5/16", "5/16", "7/16", True, []),
        ("1", "3/8", "-7/16", "-3/8", True, []),
        ("1", "-3/8", "3/8", "1/2", False, [3, 4]),
    ):
        r, x, y, z = map(Fraction, (ratio, outer, first, second))
        u, v = (x, y, x), (x, z, x)
        a, b = update(r, u), update(r, v)
        if not (r > 0 and y <= z and r * max(map(abs, u + v)) <= Fraction(1, 2) and b < a):
            raise ValueError(f"Invalid physical check for {u} and {v}.")
        hits = [p for p in range(5) if index(p, b) < index(p, a)]
        if (64 * (a - b) < 1) != narrow or hits != expected:
            raise ValueError(f"Unexpected precision set or gap for {u} and {v}.")
        yield (
            f"let w : Witness := ⟨{r}, ({x}, {y}, {x}), ({x}, {z}, {x})⟩\n"
            f"  let a := H Paper.localFlux w.lam w.u\n"
            f"  let b := H Paper.localFlux w.lam w.v\n"
            f"  let hits := (List.range 5).filter fun p => checkOutput p Paper.spec w\n"
            f"  decide (a = {a} ∧ b = {b} ∧ check Paper.spec w = true ∧ "
            f"decide (64 * (a - b) < 1) = {str(narrow).lower()} ∧ hits = {hits})",
            "true",
        )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    parent = FAMILY["replay"]()
    check_inventory(parent[0], 569, 372)
    source = (HERE / "OutputCover.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    module, expected = FAMILY["assemble"](parent, suffix)
    check_inventory(module, 573, 380)
    return module, expected


if __name__ == "__main__":
    FIXED["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
