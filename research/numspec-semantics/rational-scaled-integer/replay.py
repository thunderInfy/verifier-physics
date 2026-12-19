"""Replay the signed scaled integer proof and check both sides of the bit bound."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-operation-law/replay.py"))
FAMILY = PARENT["FAMILY"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
verify = PARENT["verify"]
PARENT_SOURCE = "88194865f4140a8f2d44e66c54ea494b21577954fdc36587f4ede99f20cf9504"
PARENT_TRANSCRIPT = "cf2950d14cf616b392064f31eee61be02b383a7d6c742987525b0d9a0f5a823e"

REPORTS = PARENT["PARENT"]["PARENT"]["PRODUCER"]["standard"](
    ("NumSpec.Edge.RN_fixed_scaled_nat", "NumSpec.Edge.RN_fixed_scaled_int"),
    {"NumSpec.Edge.RN_fixed_scaled_nat"},
)


def controls():
    for p in (3, 53, 650):
        limit = 2**p
        rows = []
        for k in (0, p + 17):
            rows.append(f"(0, {k}, 0)")
            for m in (1, 6, limit - 1, limit, limit + 1, limit + 2, limit + 3):
                # Round the original integer to p bits before applying the scale.
                quantum = 2**max(0, m.bit_length() - p)
                target = {limit + 1: limit, limit + 3: limit + 4}.get(m, m)
                for n in (m, -m):
                    rounded = quantum * round(Fraction(n, quantum))
                    if rounded != (target if n > 0 else -target):
                        raise ValueError(f"Unexpected integer rounding of {n} at {p} bits.")
                    rows.append(f"({n}, {k}, {Fraction(rounded, 2**k)})")
        if len(set(rows)) != 30:
            raise ValueError("Missing or repeated scaled integer controls.")
        data = ",\n    ".join(rows)
        yield (
            f"let scaledIntegers : List (ℤ × ℕ × ℚ) := [\n    {data}]\n"
            "  scaledIntegers.all fun (n, k, r) =>\n"
            f"    decide (RN {p} ((n : ℚ) / 2^k) = r)",
            "true",
        )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_inventory(prefix[0], 700, 508)
    if sha256(prefix[0]).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected operation law source.")
    if len(prefix[1]) != 73375 or sha256(prefix[1]).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected operation law transcript.")
    source = (HERE / "ScaledInteger.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 2, 3)
    module, expected = assemble(prefix, suffix)
    check_inventory(module, 702, 511)
    return module, expected


if __name__ == "__main__":
    verify(*replay())
