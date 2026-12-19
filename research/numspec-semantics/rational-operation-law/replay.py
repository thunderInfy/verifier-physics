"""Replay the binary exponent and nearest-even proofs with exact signed controls."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-operation-rounding/replay.py"))
FAMILY = PARENT["FAMILY"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
verify = PARENT["verify"]
PARENT_SHA256 = "b23e0397369c5cb92763563efe91b0184c64d35a5558efdd148f735041b78ab6"

PRIVATE = (
    "log2_bounds_rat", "binaryExponent_eq", "nearestEvenInt_spec",
    "nearestEvenInt_eq", "nearestEvenInt_neg",
)
PUBLIC = ("binaryExponent_bounds", "RN_roundLaw")
REPORTS = PARENT["PARENT"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def samples(p, e):
    # Construct the binade first so no integer logarithm is needed.
    unit = Fraction(2) ** e
    first = 2**(p - 1)
    h = unit / first
    for n in (first, first + 1, 2*first - 1):
        midpoint = (n + Fraction(1, 2)) * h
        for side in (-1, 0, 1):
            yield midpoint + side*h/101, e
    for z in (unit, unit * 4/3, unit * 5/3, 2*unit - h/3):
        yield z, e
    yield 2*unit, e + 1
    yield 2*unit + h/3, e + 1


def controls():
    for p, e in ((3, 0), (4, -5), (11, 7), (53, -80), (113, 128)):
        rows = []
        for z, exponent in samples(p, e):
            unit = Fraction(2) ** exponent
            if not unit <= z < 2*unit:
                raise ValueError(f"Wrong binade for {z}.")
            spacing = unit / 2**(p - 1)
            for t in (z, -z):
                scaled = t / spacing
                index = round(scaled)
                error = abs(scaled - index)
                if 2*error > 1 or (2*error == 1 and index % 2):
                    raise ValueError(f"Invalid nearest-even index for {scaled}.")
                rows.append(f"({t}, {exponent}, {scaled}, {index}, {index*spacing})")
        if len(set(rows)) != 30:
            raise ValueError("Missing or repeated signed controls.")
        data = ",\n    ".join(rows)
        yield (
            f"let rows : List (ℚ × ℤ × ℚ × ℤ × ℚ) := [\n    {data}]\n"
            f"  decide (RN {p} 0 = 0) && rows.all fun (t, e, x, i, r) =>\n"
            f"    decide (binaryExponent t = e ∧ nearestEvenInt x = i ∧ RN {p} t = r)",
            "true",
        )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_inventory(prefix[0], 693, 503)
    if len(prefix[1]) != 72617 or sha256(prefix[1]).hexdigest() != PARENT_SHA256:
        raise ValueError("Unexpected operation rounding transcript.")
    source = (HERE / "OperationLaw.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 7, 5)
    module, expected = assemble(prefix, suffix)
    check_inventory(module, 700, 508)
    return module, expected


if __name__ == "__main__":
    verify(*replay())
