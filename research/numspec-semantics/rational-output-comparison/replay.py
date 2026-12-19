"""Replay both output proofs on one canonical prefix and compare their verdicts."""

from fractions import Fraction
import json
from math import floor
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
CANONICAL = run_path(str(HERE.parent / "rational-canonical-precision/replay.py"))
OUTPUT = CANONICAL["load_driver"]("rational-output", CANONICAL)
MIDPOINT = CANONICAL["load_driver"]("rational-output-midpoint", CANONICAL)
FIXED = CANONICAL["FIXED"]
check_inventory = CANONICAL["check_inventory"]
assemble = CANONICAL["assemble"]
REPORTS = FIXED["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in (
    "proposalIndex_lt_iff_boundary",
    "checkOutput_iff_boundary",
    "midpointWitness_checkOutput_iff",
    "midpointWitness_output_correct_iff",
    "fixedWitness_checkOutput_implies_midpoint",
    "checkOutput_one_bit_strict",
))


def index(p, z):
    return floor(2**(p + 1) * z + Fraction(1, 2))


def endpoints():
    for p, j in ((0, -1), (1, 1)):
        scale = 2**(p + 2)
        tie = Fraction(2*j + 1, scale)
        delta = Fraction(1, 2*scale)
        for b, a, expected in ((tie - delta, tie, True), (tie, tie + delta, False)):
            boundary = scale*b < 2*j + 1 <= scale*a
            if boundary != expected or (index(p, b) < index(p, a)) != expected:
                raise ValueError("Unexpected rounding at a midpoint.")
            verdict = str(expected).lower()
            yield (
                f"let a : ℚ := {a}\n"
                f"  let b : ℚ := {b}\n"
                f"  let j : ℤ := {j}\n"
                f"  decide (decide ({scale}*b < 2*(j : ℚ)+1 ∧ 2*(j : ℚ)+1 ≤ {scale}*a) = {verdict} ∧ "
                f"decide (proposalIndex {p} b < proposalIndex {p} a) = {verdict})",
                "true",
            )


def paired():
    _, ratio, u, v = json.loads((FIXED["HERE"] / "fixed.json").read_bytes())
    fixed = Fraction(*ratio), Fraction(*u[1]), Fraction(*v[1])
    n = 10**31
    midpoint = Fraction(8, 27), Fraction(9, 8), Fraction(9*n - 1, 8*n - 1)

    def hit(p, c, r, x, y):
        # For (-x, z, -x) with z ≥ x > 0 the flux difference is z(z + x).
        a, b = (z - r*z*(z + x) for z in (x, y))
        return 0 < r and 0 < x <= y and r*y <= c and index(p, b) < index(p, a)

    for p in (1, 2, 217, 218, 263, 264, 265):
        for c in (Fraction(1, 3), Fraction(1, 2)):
            first, second = (hit(p, c, *w) for w in (fixed, midpoint))
            if (first, second) != (c > Fraction(1, 3) and p >= 264,
                                   c > Fraction(1, 3) and (p == 1 or p >= 218)):
                raise ValueError(f"Unexpected output verdicts at {p} bits for {c}.")
            yield (
                f"let test := checkOutput {p} ⟨Paper.localFlux, {c}⟩\n"
                "  (test fixedWitness, test midpointWitness)",
                f"({first}, {second})".lower(),
            )


CASES = (*endpoints(), *paired())


def parents():
    common = CANONICAL["replay"]()
    check_inventory(common[0], 532, 319)
    # Each complete parent must match the common bytes plus its reconstructed stage.
    checked_stage = CANONICAL["SHARED"]["checked_stage"]
    with patch.dict(CANONICAL, replay=lambda: common):
        fixed = checked_stage(OUTPUT, "Output.lean", *common)
        midpoint = checked_stage(MIDPOINT, "OutputMidpoint.lean", *common)
    joined = assemble(common, fixed, midpoint)
    check_inventory(joined[0], 550, 335)
    return joined


def replay() -> tuple[bytes, bytes]:
    source = (HERE / "OutputComparison.lean").read_text(encoding="utf-8")
    suffix = CANONICAL["SHARED"]["stage"](source, REPORTS, CASES)
    module, transcript = assemble(parents(), suffix)
    check_inventory(module, 556, 353)
    return module, transcript


if __name__ == "__main__":
    FIXED["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
