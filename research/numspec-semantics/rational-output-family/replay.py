"""Replay the compact witnesses and compare their outputs with exact flux evaluations."""

from fractions import Fraction
from math import floor
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-output-comparison/replay.py"))
FIXED = PARENT["FIXED"]
CANONICAL = PARENT["CANONICAL"]
stage = CANONICAL["SHARED"]["stage"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
REPORTS = FIXED["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in (
        "outputFamily",
        "outputFamilyFacts",
        "outputFamily_facts",
        "outputFamily_fields",
        "outputFamily_gap",
        "outputFamily_values",
        "outputFamily_midpoint",
        "outputFamily_reversal",
        "outputFamily_check_iff",
        "outputFamily_even_reversal",
        "outputFamily_checkOutput",
        "proposalTie_div_three_bound",
        "compactOutput_midpoint_iff",
    )),
    {"NumSpec.Edge.outputFamilyFacts", "NumSpec.Edge.outputFamily_facts"},
)


def centers(p):
    if p == 1:
        return Fraction(9, 8), Fraction(9*10**31 - 1, 8*10**31 - 1)
    if p == 2:
        return Fraction(21, 16), Fraction(65624999999999999999999999999983,
                                         49999999999999999999999999999987)
    if p == 3:
        return Fraction(33, 32), Fraction(51562499999999999999999999999999,
                                         49999999999999999999999999999999)
    a = 3*(2**p + 3)
    return Fraction(a, 2**(p+2)), Fraction(a * 2**(104-p) - 3, 2**106 - 4)


def flux(left, right):
    speed = max(abs(left), abs(right))
    return (left**2 + right**2)/4 - speed * (right - left)/2


def update(r, triple):
    left, center, right = triple
    return center - r * (flux(center, right) - flux(left, center))


def index(p, value):
    return floor(2**(p+1) * value + Fraction(1, 2))


def fits(value, digits):
    return max(abs(value.numerator), value.denominator) < 10**digits


def controls():
    limit = 10**32 - 1
    gap = Fraction(limit + 1, 3*limit)
    for p in range(1, 105):
        x, y = centers(p)
        r = 1 / (3*x)
        u, v = (-x, x, -x), (-x, y, -x)
        if not (0 < x < y and 0 < r and r*y < gap and fits(r, 33)
                and all(fits(z, 32) for z in u + v)):
            raise ValueError(f"Invalid physical witness at {p} bits.")
        if p >= 4 and y/x - 1 != Fraction(36, 3*(2**p + 3)*(2**106 - 4)):
            raise ValueError(f"Unexpected relative separation at {p} bits.")

        a, b = update(r, u), update(r, v)
        i, j = index(p, a), index(p, b)
        k = index(p+1, a)
        if not (Fraction(1, 4) < b < a < Fraction(1, 2) and a == x/3
                and b == a - r*(y-x)**2 and 2**(p+2)*a == 4*(2**p // 4) + 3
                and j < i and index(p+1, b) == k):
            raise ValueError(f"Unexpected output rounding at {p} bits.")

        for bits, expected in ((p, (i, j)), (p+1, (k, k))):
            even = tuple(round(2**(bits+1) * z) for z in (a, b))
            if even != expected:
                raise ValueError(f"Unexpected ties-to-even indices for member {p} at {bits} bits.")

        if p in (1, 2, 3, 4, 53, 104):
            yield (
                f"let w := outputFamily {p}\n"
                f"  let a := H Paper.localFlux w.lam w.u\n"
                f"  let b := H Paper.localFlux w.lam w.v\n"
                f"  decide (w.lam = {r} ∧ w.u = (-{x}, {x}, -{x}) ∧ w.v = (-{x}, {y}, -{x}) ∧ "
                f"a = {a} ∧ b = {b} ∧ proposalIndex {p} a = {i} ∧ proposalIndex {p} b = {j} ∧ "
                f"proposalIndex {p+1} a = {k} ∧ proposalIndex {p+1} b = {k})",
                "true",
            )


def verdicts():
    for p in (1, 2, 3, 4, 53, 104):
        for c in (Fraction(1, 3), Fraction(1, 2)):
            arg = list(str(c).encode("ascii"))
            yield (
                f"(unpackProposal {arg}).map fun c =>\n"
                f"  let w := outputFamily {p}\n"
                f"  (checkOutput {p} ⟨Paper.localFlux, c⟩ w, "
                f"checkOutput {p+1} ⟨Paper.localFlux, c⟩ w)",
                f"some ({c > Fraction(1, 3)}, false)".lower(),
            )


CASES = (
    *controls(),
    *verdicts(),
    ("decide ((2 : ℕ)^106 < 10^32 ∧ 10^32 ≤ (2 : ℕ)^107)", "true"),
)


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_inventory(parent[0], 556, 353)
    source = (HERE / "OutputFamily.lean").read_text(encoding="utf-8")
    module, expected = assemble(parent, stage(source, REPORTS, CASES))
    check_inventory(module, 569, 372)
    return module, expected


if __name__ == "__main__":
    FIXED["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
