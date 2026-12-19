"""Replay the dyadic lower bound and compare exact and rounded Fraction updates."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-operation-law/replay.py"))
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["PARENT"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
verify = PARENT["verify"]
PARENT_SHA256 = "cf2950d14cf616b392064f31eee61be02b383a7d6c742987525b0d9a0f5a823e"

PRIVATE = ("dyadicLower_index", "dyadicLower_shift", "dyadicLower_RN_ne")
PUBLIC = (
    "dyadicLowerStep", "dyadicLowerTriple", "dyadicLower_fields", "dyadicLower_exact",
    "dyadicLower_ne",
)
REPORTS = ROUNDING["PARENT"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PUBLIC + PRIVATE),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def rn(p, t):
    if not isinstance(t, Fraction):
        raise TypeError("Expected an exact rational operand.")
    if not t:
        return t
    unit = Fraction(2) ** (abs(t.numerator).bit_length() - t.denominator.bit_length())
    if abs(t) < unit:
        unit /= 2
    if not unit <= abs(t) < 2*unit:
        raise ValueError("Invalid binade.")
    # Keep the spacing rational even at p = 0.
    spacing = 2*unit / 2**p
    index = round(t / spacing)
    if abs(index) > 2**p:
        raise ValueError("Index outside the proved bound.")
    return index * spacing


def controls():
    step = Fraction(10**33 - 1)
    m = Fraction(10**32 - 1)
    d = 2**106
    triple = (Fraction(-1, d), m, -m)
    exact = FAMILY["update"](step, triple)
    num = 4*d*d*m - step*(7*d*d*m*m + 2*d*m - 1)
    if not (exact.numerator == num and exact.denominator == 2**214
            and -2**538 < num < -2**537 and num % 2 == 1):
        raise ValueError("Unexpected exact local update.")

    for p in (*range(539), 650):
        right, left, diff, change, result = ROUNDING["update"](lambda t: rn(p, t), step, triple)
        if (result == exact) != (p >= 538):
            raise ValueError(f"Unexpected comparison at {p} bits.")
        if p in (0, 537, 538, 650):
            yield (
                "let t := dyadicLowerTriple\n"
                "  let s := dyadicLowerStep\n"
                f"  let f := evalRounded {p}\n"
                "  let r := f t.2.1 t.2.2 Paper.localFlux\n"
                "  let l := f t.1 t.2.1 Paper.localFlux\n"
                f"  let delta := RN {p} (r - l)\n"
                f"  decide (s = {step} ∧ t = ({triple[0]}, {m}, {-m}) ∧\n"
                f"    H Paper.localFlux s t = {exact} ∧ r = {right} ∧ l = {left} ∧\n"
                f"    delta = {diff} ∧ RN {p} (s * delta) = {change} ∧\n"
                f"    HRounded {p} Paper.localFlux s t = {result})",
                "true",
            )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_inventory(prefix[0], 700, 508)
    if len(prefix[1]) != 73375 or sha256(prefix[1]).hexdigest() != PARENT_SHA256:
        raise ValueError("Unexpected operation law transcript.")
    source = (HERE / "DyadicLower.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 8, 4)
    module, expected = assemble(prefix, suffix)
    check_inventory(module, 708, 512)
    return module, expected


if __name__ == "__main__":
    verify(*replay())
