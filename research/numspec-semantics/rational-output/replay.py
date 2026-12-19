"""Replay the fixed witness proof and compare output rounding with exact fractions."""

from fractions import Fraction
import json
from math import floor
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-canonical-precision/replay.py"))
FIXED = PARENT["FIXED"]
REPORTS = FIXED["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in (
        "checkOutput",
        "checkOutput_implies_check",
        "checkOutput_sound",
        "fixedWitness_output_binade",
        "no_output_boundary",
        "fixedWitness_output_lt_iff",
        "fixedWitness_checkOutput_iff",
        "fixedWitness_output_correct_iff",
    )),
    {"NumSpec.Edge.no_output_boundary"},
)


def controls():
    _, ratio, left, right = json.loads((FIXED["HERE"] / "fixed.json").read_bytes())
    lam = Fraction(*ratio)
    u, v = (tuple(Fraction(*pair) for pair in triple) for triple in (left, right))

    def flux(x, y):
        return (x*x + y*y) / 4 - max(abs(x), abs(y)) * (y - x) / 2

    def update(x, y, z):
        return y - lam * (flux(y, z) - flux(x, y))

    def guards(c):
        return (lam > 0 and all(lam * abs(x) <= c for x in u + v)
                and all(x <= y for x, y in zip(u, v, strict=True)))

    a, b = update(*u), update(*v)
    third, half = Fraction(1, 3), Fraction(1, 2)
    if not (Fraction(1, 4) <= b < a < half) or guards(third) or not guards(half):
        raise ValueError("Unexpected outputs or exact guards.")
    outputs = ("let w := fixedWitness\n"
               "  let a := H Paper.localFlux w.lam w.u\n"
               "  let b := H Paper.localFlux w.lam w.v\n")
    yield (outputs + f"  decide (a = {a} ∧ b = {b})", "true")

    for p, gap in ((53, 0), (113, 0), (263, 0), (264, 1), (265, 2)):
        i, j = (floor(2**(p + 1) * x + half) for x in (a, b))
        if i - j != gap:
            raise ValueError(f"Unexpected grid separation at {p} bits.")
        hit_third, hit_half = (str(guards(c) and j < i).lower() for c in (third, half))
        yield (
            outputs
            + f"  let index := proposalIndex {p}\n"
            f"  decide (index a = {i} ∧ index b = {j} ∧ "
            f"decide (index b < index a) = {str(j < i).lower()} ∧ "
            f"checkOutput {p} ⟨Paper.localFlux, 1/3⟩ w = {hit_third} ∧ "
            f"checkOutput {p} ⟨Paper.localFlux, 1/2⟩ w = {hit_half})",
            "true",
        )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    source = (HERE / "Output.lean").read_text(encoding="utf-8")
    suffix = PARENT["SHARED"]["stage"](source, REPORTS, CASES)
    module, expected = PARENT["assemble"](PARENT["replay"](), suffix)
    PARENT["check_inventory"](module, 540, 325)
    return module, expected


if __name__ == "__main__":
    FIXED["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
