"""Replay the output family once, then check the adjusted step and the combined list."""

from fractions import Fraction
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
FAMILY = run_path(str(HERE.parent / "rational-output-family/replay.py"))
FIXED = FAMILY["FIXED"]
check_inventory = FAMILY["check_inventory"]
REPORTS = FIXED["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in (
    "output105",
    "output105_fields",
    "output105_den",
    "output105_guards",
    "output105_values",
    "output105_midpoint",
    "output105_tie",
    "output105_reversal",
    "output105_even_reversal",
    "output105_checkOutput",
    "outputList105",
    "outputList105_length",
    "mem_outputList105",
    "outputList105_fields",
    "outputList105_binade",
    "outputList105_iff",
))

LIMIT = 10**32 - 1
THIRD = Fraction(1, 3)
HEIGHT = Fraction(LIMIT // 3, LIMIT - 1)
HALF = Fraction(1, 2)


def controls():
    y = Fraction(LIMIT, LIMIT - 1)
    r = Fraction(2**108 - 1, 3 * 2**108)
    u, v = (Fraction(-1), Fraction(1), Fraction(-1)), (Fraction(-1), y, Fraction(-1))
    gap = Fraction(LIMIT + 1, 3 * LIMIT)
    fits = FAMILY["fits"]
    if not (0 < r and r.denominator == 2**108 and fits(r, 33)
            and all(fits(z, 32) and r * abs(z) <= gap for z in u + v)
            and all(x <= z for x, z in zip(u, v, strict=True))):
        raise ValueError("Unexpected compact fields or guards.")

    # Evaluate both interface fluxes separately for each triple.
    a, b = (FAMILY["update"](r, t) for t in (u, v))
    mid = 54086425609737787797192670096043
    if not (Fraction(1, 4) < b < a < HALF and a != THIRD and 2**107 * a == mid
            and mid % 4 == 3):
        raise ValueError("Unexpected midpoint or exact drop.")
    yield (
        "let w := output105\n"
        f"  decide (w.lam = {r} ∧ w.u = (-1, 1, -1) ∧ w.v = (-1, {y}, -1) ∧ "
        f"H Paper.localFlux w.lam w.u = {a} ∧ H Paper.localFlux w.lam w.v = {b})",
        "true",
    )

    for p in (105, 106):
        i, j = (FAMILY["index"](p, z) for z in (a, b))
        even = tuple(round(2**(p+1) * z) for z in (a, b))
        if even != (i, j) or (i, j) != ((mid//2 + 1, mid//2) if p == 105 else (mid, mid)):
            raise ValueError(f"Unexpected indices at {p} bits.")
        yield (
            "let w := output105\n"
            "  let a := H Paper.localFlux w.lam w.u\n"
            "  let b := H Paper.localFlux w.lam w.v\n"
            f"  decide (proposalIndex {p} a = {i} ∧ proposalIndex {p} b = {j} ∧ "
            f"evenProposalIndex {p} a = {i} ∧ evenProposalIndex {p} b = {j})",
            "true",
        )

    for c in (THIRD, HEIGHT, HALF):
        arg = list(str(c).encode("ascii"))
        expected = []
        for p in (105, 106):
            hit = r*y <= c and FAMILY["index"](p, b) < FAMILY["index"](p, a)
            if hit != (p == 105 and c > THIRD):
                raise ValueError(f"Unexpected verdict at {p} bits for {c}.")
            expected.append(str(hit).lower())
        yield (
            f"(unpackProposal {arg}).map fun c =>\n"
            f"  (decide (c = {'heightProposal' if c == HEIGHT else c}), "
            "checkOutput 105 ⟨Paper.localFlux, c⟩ output105, "
            "checkOutput 106 ⟨Paper.localFlux, c⟩ output105)",
            f"some (true, {expected[0]}, {expected[1]})",
        )


def samples():
    for p in (1, 53, 104, 105):
        member = f"outputFamily {p}" if p < 105 else "output105"
        yield (
            f"outputList105[{p-1}]?.map fun w =>\n"
            f"  let target := {member}\n"
            f"  let hit := fun c => checkOutput {p} ⟨Paper.localFlux, c⟩ w\n"
            "  decide (w.lam = target.lam ∧ w.u = target.u ∧ w.v = target.v ∧ "
            "hit (1/3) = false ∧ hit heightProposal = true ∧ hit (1/2) = true)",
            "some true",
        )


CASES = (*controls(), *samples())


def replay() -> tuple[bytes, bytes]:
    parent = FAMILY["replay"]()
    check_inventory(parent[0], 569, 372)
    source = (HERE / "Output105.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    module, transcript = FAMILY["assemble"](parent, suffix)
    check_inventory(module, 585, 382)
    return module, transcript


if __name__ == "__main__":
    FIXED["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
