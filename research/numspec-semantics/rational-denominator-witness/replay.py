"""Replay the least false proposal and the fixed witness from precision 105."""

from fractions import Fraction
from math import floor
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
MINIMUM = run_path(str(HERE.parent / "rational-output-minimum/replay.py"))
FAMILY = MINIMUM["FAMILY"]
check_inventory = MINIMUM["check_inventory"]
REPORTS = FAMILY["FIXED"]["PRODUCER"]["standard"](
    f"NumSpec.Edge.{name}" for name in (
        "heightProposal_le_of_false",
        "heightProposal_isLeast_false",
        "denominatorWitness",
        "denominatorWitness_fields",
        "denominatorWitness_guards",
        "denominatorWitness_coarse_failure",
        "denominatorWitness_drop",
        "denominatorWitness_output_lt",
        "denominatorWitness_checkOutput_iff",
    )
)


def controls():
    limit = 10**32 - 1
    third = Fraction(1, 3)
    coarse = (1 + Fraction(1, limit)) / 3
    height = Fraction(limit, 3 * (limit - 1))
    x = Fraction(97435897435897435897435897435896)
    y = x + 1
    u, v = (-x, x, -x), (-x, y, -x)
    r = 13 / (39*x + 1)
    if not (r.numerator == 13 and r.denominator == 38*(limit - 1) + 21
            and r.denominator == 3799999999999999999999999999999945
            and all(max(abs(z.numerator), z.denominator) <= limit for z in u + v)
            and all(a <= b for a, b in zip(u, v, strict=True))
            and 0 < r*x < third < coarse < r*y < height):
        raise ValueError("Unexpected fields, order or scaled centers.")
    yield (
        "let w := denominatorWitness\n"
        f"  decide (w.lam.num.natAbs = {r.numerator} ∧ w.lam.den = {r.denominator} ∧\n"
        f"    w.lam * |w.u.2.1| = {r*x} ∧ w.lam * |w.v.2.1| = {r*y} ∧\n"
        f"    inBox w.lam ({coarse}) w.u ∧ ¬ inBox w.lam ({coarse}) w.v ∧\n"
        f"    inBox w.lam ({height}) w.v ∧ ordered w.u w.v)",
        "true",
    )

    flux = MINIMUM["DROP"]["flux"]
    outputs = []
    for field, (left, center, right) in (("u", u), ("v", v)):
        incoming, outgoing = flux(left, center), flux(center, right)
        output = center - r * (outgoing - incoming)
        outputs.append(output)
        yield (
            "let w := denominatorWitness\n"
            f"  let t := w.{field}\n"
            f"  decide (NumSpec.eval t.1 t.2.1 Paper.localFlux = ({incoming}) ∧\n"
            f"    NumSpec.eval t.2.1 t.2.2 Paper.localFlux = ({outgoing}) ∧\n"
            f"    H Paper.localFlux w.lam t = {output})",
            "true",
        )

    a, b = outputs
    bits = [104, 105, 106, 107, 256]

    def index(p, z):
        return floor(2**(p + 1) * z + Fraction(1, 2))

    drops = [index(p, b) < index(p, a) for p in bits]
    if not (a - b == Fraction(12, r.denominator) and 2**107*(a - b) < 1 < 2**108*(a - b)
            and drops == [False, True, True, True, True]):
        raise ValueError("Unexpected exact or rounded drop.")

    # Exercise both denominator cases, including the first numerator above limit/3.
    for c in (third, height, Fraction(limit//3 + 1, limit), Fraction(1, 2)):
        guarded = all(r*abs(z) <= c for z in u + v)
        hits = [guarded and drop for drop in drops]
        if hits != [c > third and p >= 105 for p in bits]:
            raise ValueError(f"Unexpected guarded comparisons for {c}.")
        arg = list(str(c).encode("ascii"))
        yield (
            f"(unpackProposal {arg}).map fun c =>\n"
            f"  {bits}.map fun p => checkOutput p ⟨Paper.localFlux, c⟩ denominatorWitness",
            f"some {str(hits).lower()}",
        )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    parent = MINIMUM["replay"]()
    check_inventory(parent[0], 601, 404)
    if len(parent[1]) != 62173:
        raise ValueError("Unexpected minimum transcript length.")
    source = (HERE / "DenominatorWitness.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 9, 7)
    module, expected = MINIMUM["assemble"](parent, suffix)
    check_inventory(module, 610, 411)
    return module, expected


if __name__ == "__main__":
    FAMILY["FIXED"]["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
