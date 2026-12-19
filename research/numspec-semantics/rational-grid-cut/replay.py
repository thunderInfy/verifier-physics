"""Replay the three-level cutoff and compare both grid endpoints with exact fractions."""

from fractions import Fraction
from math import floor
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
FIXED = runpy.run_path(str(HERE.parent / "rational-fixed-witness/replay.py"))
FILES = FIXED["FILES"]
REPORTS = FIXED["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in (
    "grid_nearest_bound",
    "grid_cut",
    "local_three_grid_iff",
    "local_three_grid_floor_iff",
    "local_three_grid_two",
))


def control(k):
    step = Fraction(1, 2 * k)
    m = floor(Fraction(1, 3) / step + Fraction(1, 2))
    cutoff = Fraction(k, 3 * k - 2)
    if abs(3 * m - 2 * k) > 1 or not m * step < cutoff < (m + 1) * step:
        raise ValueError(f"Unexpected grid endpoints for K = {k}.")
    return (
        f"let k : ℚ := {k}\n"
        "  let x := 1 - 1 / k\n"
        "  let m := ⌊2 * k / 3 + 1 / 2⌋\n"
        "  let t := 1 / (1 + 2 * x)\n"
        "  let a := (m : ℚ) / (2 * k)\n"
        "  let b := ((m : ℚ) + 1) / (2 * k)\n"
        "  let holds := fun c => (searchQuadratic ⟨Paper.localFlux, c⟩ [-x, x, 1]).isNone\n"
        f"  decide (m = {m} ∧ t = {cutoff} ∧ a < t ∧ t < b ∧ holds a = true ∧ holds b = false)",
        "true",
    )


CASES = tuple(control(k) for k in (3, 4, 2**105, 2**106, 2**107))


def replay() -> tuple[bytes, bytes]:
    module, expected = FIXED["replay"]()
    source = (HERE / "GridCut.lean").read_text(encoding="utf-8")
    suffix, results = FILES["ROUNDTRIP"]["stage"](source, REPORTS, CASES)
    module += suffix
    FILES["OUTCOMES"]["check_inventory"](module, 469, 240)
    return module, expected + results


if __name__ == "__main__":
    FIXED["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
