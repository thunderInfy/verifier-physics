"""Append the fixed midpoint witness to the full canonical precision replay."""

from fractions import Fraction
from math import ceil, floor
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
CANONICAL = run_path(str(HERE.parent / "rational-canonical-precision/replay.py"))
FIXED = CANONICAL["FIXED"]
stage = CANONICAL["SHARED"]["stage"]
check_inventory = CANONICAL["check_inventory"]
PRIVATE = ("midpoint_scaled", "midpoint_separation")
REPORTS = FIXED["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in (
        "midpointWitness",
        "midpointWitness_fields",
        "midpointWitness_ratio",
        "midpointWitness_outputs",
        "midpointWitness_check",
        "midpointWitness_check_iff",
        "midpointWitness_one_bit",
        *PRIVATE,
        "midpointWitness_output_iff",
    )),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def controls():
    r = Fraction(8, 27)
    x = Fraction(9, 8)
    y = Fraction(9 * 10**31 - 1, 8 * 10**31 - 1)
    u, v = (-x, x, -x), (-x, y, -x)
    half = Fraction(1, 2)

    def flux(left, right):
        speed = max(abs(left), abs(right))
        return (left**2 + right**2) / 4 - speed * (right - left) / 2

    def update(left, center, right):
        return center - r * (flux(center, right) - flux(left, center))

    a, b = update(*u), update(*v)
    if not (a == Fraction(3, 8) and a - b == r * (y - x)**2
            and Fraction(1, 4) <= b < a < half and 2**218 * (a - b) < half < 2**219 * (a - b)):
        raise ValueError("Unexpected exact outputs or threshold.")
    outputs = ("let w := midpointWitness\n"
               "  let a := H Paper.localFlux w.lam w.u\n"
               "  let b := H Paper.localFlux w.lam w.v\n")
    yield outputs + f"  decide (a = {a} ∧ b = {b})", "true"

    limit = 10**32 - 1
    for expr, c, expected in (("1/3", Fraction(1, 3), False),
                              ("heightProposal", Fraction(limit // 3, limit - 1), True)):
        verdict = (r > 0 and all(r * abs(z) <= c for z in u + v)
                   and all(s <= t for s, t in zip(u, v, strict=True)) and b < a)
        if verdict != expected:
            raise ValueError(f"Unexpected physical verdict at {expr}.")
        yield f"check ⟨Paper.localFlux, {expr}⟩ midpointWitness", str(verdict).lower()

    for p in (1, 2, 53, 217, 218, 219):
        scale = 2**(p + 1)
        i, j = (floor(scale * z + half) for z in (a, b))
        if (j < i) != (p in (1, 218, 219)):
            raise ValueError(f"Unexpected separation at {p} bits.")
        yield (outputs + f"  decide (proposalIndex {p} a = {i} ∧ proposalIndex {p} b = {j})",
               "true")

    even = tuple(round(4*z) for z in (a, b))
    down = tuple(ceil(4*z - half) for z in (a, b))
    if not (4*a == 1 + half and 1 < 4*b < 1 + half and even == (2, 1) and down == (1, 1)):
        raise ValueError("Unexpected one-bit tie choices.")
    yield (outputs + f"  decide (evenProposalIndex 1 a = {even[0]} ∧ evenProposalIndex 1 b = {even[1]} ∧ "
           f"⌈4*a - 1/2⌉ = {down[0]} ∧ ⌈4*b - 1/2⌉ = {down[1]})", "true")


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    common, transcript = CANONICAL["replay"]()
    check_inventory(common, 532, 319)
    source = (HERE / "OutputMidpoint.lean").read_text(encoding="utf-8")
    suffix, results = stage(source, REPORTS, CASES)
    module = common + suffix
    check_inventory(module, 542, 329)
    return module, transcript + results


if __name__ == "__main__":
    FIXED["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
