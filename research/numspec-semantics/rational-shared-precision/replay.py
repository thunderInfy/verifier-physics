"""Replay the shared precision theorem and the three complete parent stages."""

from fractions import Fraction
from math import floor
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
FIXED_PATH = HERE.parent / "rational-fixed-witness/replay.py"
FIXED = run_path(str(FIXED_PATH))
FILES = FIXED["FILES"]
stage = FILES["ROUNDTRIP"]["stage"]
check_inventory = FILES["OUTCOMES"]["check_inventory"]
REPORTS = FIXED["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in (
    "proposalCell",
    "binaryLevels_cell_iff",
    "binaryLevels_shared",
    "sharedPrecision_iff",
    "exactAndPredictor_iff",
    "heightProposal_reversal",
))


def controls():
    third = Fraction(1, 3)
    limit = 10**32 - 1
    height = Fraction(limit // 3, limit - 1)
    for p in (1, 104, 105, 106, 107, 108):
        k = 2**p
        x = Fraction(k - 1, k)
        cutoff = 1 / (1 + 2*x)

        def cell(c):
            return Fraction(floor(2*k*c + Fraction(1, 2)), 2*k)

        # Even precisions round the true boundary onto the failing side.
        if ((cell(third) == cell(height)) != (p in (1, 104, 106))
                or (cell(third) > third) != (p % 2 == 0)
                or (cell(height) <= third) != (p == 1)
                or (height <= cutoff) != (p <= 105)
                or (cell(height) <= cutoff) != (p in (1, 104, 106))):
            raise ValueError(f"Unexpected boundary behavior at {p} bits.")

        for expr, c in (("1/3", third), ("heightProposal", height)):
            rounded = cell(c)
            # Compute both finite verdicts from the physical cutoff, without indices.
            exact_pass = str(c <= cutoff).lower()
            cell_pass = str(rounded <= cutoff).lower()
            real_pass = str(rounded <= third).lower()
            yield (
                f"let c : ℚ := {expr}\n"
                f"  let r := proposalCell {p} c\n"
                f"  let safe := fun b => (searchQuadratic ⟨Paper.localFlux, b⟩ "
                f"(binaryLevels {p})).isNone\n"
                f"  decide (r = {rounded} ∧ binaryCutoff {p} = {cutoff} ∧ "
                f"decide (r ≤ 1/3) = {real_pass} ∧ safe c = {exact_pass} ∧ safe r = {cell_pass})",
                "true",
            )


CASES = tuple(controls())


def checked_stage(driver, name, common, transcript):
    cases = driver["CASES"] if "CASES" in driver else tuple(driver["controls"]())
    suffix, results = stage(
        (driver["HERE"] / name).read_text(encoding="utf-8"), driver["REPORTS"], cases,
    )
    if driver["replay"]() != (common + suffix, transcript + results):
        raise ValueError(f"Inconsistent shared module or expected output for {name}.")
    return suffix, results


def replay() -> tuple[bytes, bytes]:
    common, transcript = FIXED["replay"]()

    # Each sibling loads the same expensive driver. Share just that dependency.
    def load_fixed(path):
        if Path(path) != FIXED_PATH:
            raise ValueError("Unexpected replay dependency.")
        return dict(FIXED, replay=lambda: (common, transcript))

    module, expected = common, transcript
    for directory, name in (
        ("rational-binary", "Binary.lean"),
        ("rational-proposal-rounding", "ProposalRounding.lean"),
        ("rational-grid-cut", "GridCut.lean"),
    ):
        with patch("runpy.run_path", load_fixed):
            driver = run_path(str(HERE.parent / directory / "replay.py"))
        suffix, results = checked_stage(driver, name, common, transcript)
        module += suffix
        expected += results

    check_inventory(module, 495, 267)
    source = (HERE / "SharedPrecision.lean").read_text(encoding="utf-8")
    suffix, results = stage(source, REPORTS, CASES)
    module += suffix
    check_inventory(module, 501, 279)
    return module, expected + results


if __name__ == "__main__":
    FIXED["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
