"""Replay the mixed precision theorem with both complete parent checks."""

from fractions import Fraction
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
SHARED = run_path(str(HERE.parent / "rational-shared-precision/replay.py"))
FIXED = SHARED["FIXED"]
stage = FIXED["FILES"]["ROUNDTRIP"]["stage"]
check_inventory = FIXED["FILES"]["OUTCOMES"]["check_inventory"]
PRIVATE = ("proposalCell_mono", "proposalCell_error", "proposalCell_bounds", "binaryLevels106_cell")
PUBLIC = ("binaryLevels_mixed", "mixedPrecision_iff", "nearestSharedPrecision_iff",
          "binaryLevels_overspecified")
REPORTS = FIXED["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def controls():
    limit = 10**32 - 1
    third = Fraction(1, 3)
    height = Fraction(limit // 3, limit - 1)
    gap = Fraction(limit + 1, 3 * limit)
    for p, r in ((105, 105), (107, 107), (108, 106), (109, 106), (110, 106)):
        scale = 2**(p + 1)
        a, h, g = (Fraction(round(scale * c), scale) for c in (third, height, gap))
        for q in (r - 1, r, 109) if p == 108 else (r - 1, r):
            k = 2**q
            cutoff = Fraction(k, 3*k - 2)
            if ((a <= cutoff) != (q != 109) or (h <= cutoff) != (q < r)
                    or (g <= cutoff) != (q < r)):
                raise ValueError(f"Unexpected cutoff at {p} proposal and {q} state bits.")
            yield (
                f"let cell := proposalCell {p}\n"
                f"  let safe := fun c => (searchQuadratic ⟨Paper.localFlux, cell c⟩ "
                f"(binaryLevels {q})).isNone\n"
                f"  decide (binaryCutoff {q} = {cutoff} ∧ cell (1/3) = {a} ∧ "
                f"cell heightProposal = {h} ∧ cell ((1 + 1/refutationLimit)/3) = {g} ∧ "
                f"safe (1/3) = {str(a <= cutoff).lower()} ∧ "
                f"safe heightProposal = {str(h <= cutoff).lower()})",
                "true",
            )


CASES = tuple(controls())


def load_driver(directory, dependency):
    def cached(path):
        if Path(path) != dependency["HERE"] / "replay.py":
            raise ValueError(f"Unexpected dependency for {directory}.")
        return dependency

    with patch("runpy.run_path", cached):
        return run_path(str(HERE.parent / directory / "replay.py"))


def fragment(driver, name):
    cases = driver["CASES"] if "CASES" in driver else tuple(driver["controls"]())
    source = (driver["HERE"] / name).read_text(encoding="utf-8")
    return stage(source, driver["REPORTS"], cases)


def assemble(*parts):
    return tuple(b"".join(stream) for stream in zip(*parts, strict=True))


def parents():
    fixed = FIXED["replay"]()
    # Reuse the expensive prefix while running each parent's own assembly checks.
    with patch.dict(FIXED, replay=lambda: fixed):
        binary = load_driver("rational-binary", FIXED)
        rounding = load_driver("rational-proposal-rounding", FIXED)
        grid = load_driver("rational-grid-cut", FIXED)
        ties = load_driver("rational-proposal-ties", rounding)
        primary = SHARED["replay"]()
        secondary = ties["replay"]()

    proposal = fragment(rounding, "ProposalRounding.lean")
    if primary != assemble(fixed, fragment(binary, "Binary.lean"), proposal,
                           fragment(grid, "GridCut.lean"), fragment(SHARED, "SharedPrecision.lean")):
        raise ValueError("Inconsistent shared precision module or transcript.")
    extra = fragment(ties, "ProposalTies.lean")
    if secondary != assemble(fixed, proposal, extra):
        raise ValueError("Inconsistent proposal ties module or transcript.")
    check_inventory(primary[0], 501, 279)
    check_inventory(secondary[0], 489, 259)
    check_inventory(extra[0], 15, 12)
    combined = assemble(primary, extra)
    check_inventory(combined[0], 516, 291)
    return combined


def replay() -> tuple[bytes, bytes]:
    source = (HERE / "MixedPrecision.lean").read_text(encoding="utf-8")
    module, expected = assemble(parents(), stage(source, REPORTS, CASES))
    check_inventory(module, 524, 302)
    return module, expected


if __name__ == "__main__":
    FIXED["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
