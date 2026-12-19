"""Replay the strict denominator cutoff and both fixed-list minima in one module."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
WIDE = run_path(str(HERE.parent / "rational-output-wide/replay.py"))
SATURATION = WIDE["SATURATION"]
MINIMUM = SATURATION["MINIMUM"]
FAMILY = WIDE["FAMILY"]
assemble = SATURATION["assemble"]
check_inventory = SATURATION["check_inventory"]
checked_stage = SATURATION["checked_stage"]
SIBLINGS = (
    (SATURATION["load_driver"]("rational-denominator-witness", MINIMUM),
     "DenominatorWitness.lean", 9, 7),
    (SATURATION["load_driver"]("rational-denominator-obstruction", MINIMUM),
     "DenominatorObstruction.lean", 7, 4),
)
PARENT_SHA256 = "4b74e16b7ea9a7f5a92a8ca5f040008ea0002b31b7020c13e3af57ae913d2bad"


def parents():
    common = MINIMUM["replay"]()
    check_inventory(common[0], 601, 404)
    with patch.dict(MINIMUM, replay=lambda: common):
        decimal = WIDE["replay"]()
        check_inventory(decimal[0], 655, 459)
        if not all(full.startswith(prefix) for full, prefix in zip(decimal, common, strict=True)):
            raise ValueError("Inconsistent minimum prefix in the decimal replay.")
        parts = [decimal]
        for driver, name, reports, evaluations in SIBLINGS:
            suffix = checked_stage(driver, name, *common)
            check_inventory(suffix[0], reports, evaluations)
            parts.append(suffix)
    module, expected = assemble(*parts)
    check_inventory(module, 671, 470)
    if len(expected) != 70173 or sha256(expected).hexdigest() != PARENT_SHA256:
        raise ValueError("Unexpected combined parent transcript.")
    return module, expected


PRODUCER = FAMILY["FIXED"]["PRODUCER"]
REPORTS = PRODUCER["reports"]([
    ("NumSpec.Edge.outputDenominatorMinimum", "does not depend on any axioms"),
]) + PRODUCER["standard"](f"NumSpec.Edge.{name}" for name in (
    "heightProposal_two_hits_denominator",
    "compact_heightProposal_unique_below",
    "OutputCoverBelow.le_length_106",
    "denominatorWitness_cover",
    "output_denominator_cutoff",
    "output_denominator_minimum_all",
    "output_denominator_minimum",
))

M = 10**32 - 1
B = 38*(M-1) + 21
HEIGHT = Fraction(M, 3*(M-1))


def member(x, y, r):
    u, v = (-x, x, -x), (-x, y, -x)
    if not (0 < x < y and 0 < r and r.numerator < 10**33
            and all(FAMILY["fits"](z, 32) for z in u + v)
            and Fraction(1, 3) < r*y <= HEIGHT):
        raise ValueError("Unexpected state, step or box.")
    return r.denominator, FAMILY["update"](r, u), FAMILY["update"](r, v)


def controls():
    first = []
    for i in range(1, 105):
        x, y = FAMILY["centers"](i)
        first.append(member(x, y, 1/(3*x)))
    x = Fraction(B-1, 39)
    r = Fraction(13, B)
    if not (x.denominator == 1 and r.denominator == B == 3799999999999999999999999999999945):
        raise ValueError("Unexpected reduced denominator.")
    short = first + [member(x, x+1, r)]
    long = first.copy()
    for y in (Fraction(M-1), Fraction(M-2)):
        long.append(member(y-1, y, 3/(9*(y-1)+1)))
    if max(d for d, _, _ in long) >= 10**33 or max(d for d, _, _ in short) != B:
        raise ValueError("Unexpected list denominator maximum.")

    yield (
        "let w := denominatorWitness\n"
        f"  decide (outputDenominatorMinimum = {B} ∧ w.lam.den = outputDenominatorMinimum ∧\n"
        f"    w.lam = {r} ∧ w.u = (-{x}, {x}, -{x}) ∧ w.v = (-{x}, {x+1}, -{x}))",
        "true",
    )
    index = FAMILY["index"]
    for expr, members, tail in (
        ("outputWithTail denominatorWitness", short, [[105], [105], [105], [105]]),
        ("outputList106", long, [[106], [105], [106], [105, 106]]),
    ):
        yield (
            f"let ws := {expr}\n"
            "  let fits := fun D : ℕ => ws.all fun w => decide (CompactStates w.u ∧\n"
            "    CompactStates w.v ∧ w.lam.num.natAbs < 10^33 ∧ w.lam.den < D)\n"
            "  let b := outputDenominatorMinimum\n"
            "  (ws.length, fits b, fits (b+1))",
            f"({len(members)}, {str(members is long).lower()}, true)",
        )
        for p in range(1, 109):
            hits = [i for i, (_, a, b) in enumerate(members, 1) if index(p, b) < index(p, a)]
            if hits != ([p] if p <= 104 else tail[p-105]):
                raise ValueError(f"Unexpected hit positions at precision {p} for {expr}.")
            if p >= 104:
                arg = list(str(HEIGHT).encode("ascii"))
                yield (
                    f"(unpackProposal {arg}).map fun c =>\n"
                    f"  let ws := {expr}\n"
                    f"  let hit := checkOutput {p} ⟨Paper.localFlux, c⟩\n"
                    "  ((ws.zipIdx 1).filter fun z => hit z.1).map Prod.snd",
                    f"some {hits}",
                )
        yield (
            "(unpackProposal [49, 47, 51]).map fun c =>\n"
            f"  let ws := {expr}\n"
            "  [104, 105, 106, 107, 108].map fun p => ws.any (checkOutput p ⟨Paper.localFlux, c⟩)",
            "some [false, false, false, false, false]",
        )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = parents()
    source = (HERE / "DenominatorMinimum.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 8, 15)
    module, expected = assemble(prefix, suffix)
    check_inventory(module, 679, 485)
    return module, expected


if __name__ == "__main__":
    FAMILY["FIXED"]["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
