"""Replay order and relative error for executable binary rounding."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-dyadic-sharp/replay.py"))
FAMILY = PARENT["FAMILY"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
verify = PARENT["verify"]
PARENT_SOURCE = "b90748489c458664eb786837406d1528b322db92966cfbbd5a51d6a6bb31fe64"
PARENT_TRANSCRIPT = "5f330a00e6d446d5a28e661eb1babb057586251e4c1478db60a3be1cf6234f4d"

PRIVATE = ("nearestEvenInt_error", "nearestEvenInt_mono", "roundGrid_mono",
           "RN_binade", "RN_mono_nonneg")
PUBLIC = ("RN_monotone", "RN_relative")
REPORTS = FAMILY["FIXED"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def control(p, exponent):
    lower = Fraction(2) ** exponent
    upper = 2 * lower
    h = lower / 2**(p - 1)
    # The grid doubles at the upper endpoint. Include ties on both sides.
    positive = (lower, lower + h/2, lower + 2*h/3, lower + 3*h/2,
                upper - h/2, upper, upper + h, upper + 3*h)
    xs = tuple(-x for x in reversed(positive)) + (Fraction(0),) + positive

    def rounded(x):
        step = h if abs(x) < upper else 2*h
        return round(x / step) * step

    ys = tuple(map(rounded, xs))
    expected = (lower, lower, lower + h, lower + 2*h, upper, upper, upper, upper + 4*h)
    if (tuple(sorted(set(xs))) != xs or tuple(sorted(ys)) != ys
            or ys != tuple(-y for y in reversed(expected)) + (0,) + expected
            or any(abs(y - x) * 2**p > abs(x) for x, y in zip(xs, ys, strict=True))):
        raise ValueError(f"Unexpected rounding at precision {p} and exponent {exponent}.")

    return (
        f"let xs : List ℚ := [{', '.join(map(str, xs))}]\n"
        f"  let ys := xs.map (RN {p})\n"
        f"  decide (ys = [{', '.join(map(str, ys))}] ∧ ys.Pairwise (· ≤ ·) ∧\n"
        f"    (xs.zip ys).all (fun z => decide (|z.2 - z.1| ≤ 1 / (2 : ℚ)^{p} * |z.1|)) = true)",
        "true",
    )


CASES = tuple(control(p, e) for p in (3, 53, 221) for e in (-1024, 0, 1024))


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_inventory(prefix[0], 763, 595)
    if sha256(prefix[0]).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected parent source.")
    if len(prefix[1]) != 81511 or sha256(prefix[1]).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected parent transcript.")
    source = (HERE / "RoundBounds.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 7, 9)
    module, expected = assemble(prefix, suffix)
    check_inventory(module, 770, 604)
    return module, expected


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
