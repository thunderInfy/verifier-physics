"""Replay the canonical list classification with both parent transcripts."""

from fractions import Fraction
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
MIXED = run_path(str(HERE.parent / "rational-mixed-precision/replay.py"))
SHARED = MIXED["SHARED"]
FIXED = SHARED["FIXED"]
load_driver = MIXED["load_driver"]
assemble = MIXED["assemble"]
fragment = MIXED["fragment"]
check_inventory = SHARED["check_inventory"]
CELL = load_driver("rational-cell-limit", SHARED)
REPORTS = FIXED["PRODUCER"]["standard"](
    ("NumSpec.Edge.binaryLevels_iff_forall", "NumSpec.Edge.canonicalPrecision_iff")
)


def controls():
    third = Fraction(1, 3)
    limit = 10**32 - 1
    height = Fraction(limit // 3, limit - 1)

    def cutoff(bits):
        x = 1 - Fraction(1, 2**bits)
        return 1 / (1 + 2*x)

    for p in (108, 109, 110):
        scale = 2**(p + 1)
        a, h = (Fraction(round(scale * c), scale) for c in (third, height))
        for q in (p, p + 1, 112):
            # Compare keeping the minimum list with spending the entire budget.
            passes = a <= cutoff(q)
            if not (third <= cutoff(q) <= cutoff(106) < h and a <= cutoff(106)
                    and passes == (q <= p or p % 2 == 1)):
                raise ValueError(f"Unexpected comparison at p = {p}, q = {q}.")
            yield (
                f"let a := proposalCell {p} (1/3)\n"
                f"  let h := proposalCell {p} heightProposal\n"
                f"  let pass := fun b s => (searchQuadratic ⟨Paper.localFlux, b⟩ "
                f"(binaryLevels s)).isNone\n"
                f"  decide (a = {a} ∧ h = {h} ∧ binaryCutoff {q} = {cutoff(q)} ∧ "
                f"pass (1/3) {q} = true ∧ pass a 106 = true ∧ pass h 106 = false ∧ "
                f"pass a {q} = {str(passes).lower()} ∧ pass h {q} = false)",
                "true",
            )


CASES = tuple(controls())


def parents():
    fixed = FIXED["replay"]()
    with patch.dict(FIXED, replay=lambda: fixed):
        shared = SHARED["replay"]()
        check_inventory(shared[0], 501, 279)
        # Run both full parent checks with the same cached prefix.
        with patch.dict(SHARED, replay=lambda: shared):
            mixed = MIXED["replay"]()
            cell = SHARED["checked_stage"](CELL, "CellLimit.lean", *shared)

    rounding = load_driver("rational-proposal-rounding", FIXED)
    ties = load_driver("rational-proposal-ties", rounding)
    if mixed != assemble(shared, fragment(ties, "ProposalTies.lean"),
                         fragment(MIXED, "MixedPrecision.lean")):
        raise ValueError("Inconsistent mixed precision module or transcript.")
    joined = assemble(mixed, cell)
    check_inventory(joined[0], 530, 310)
    return joined


def replay() -> tuple[bytes, bytes]:
    source = (HERE / "CanonicalPrecision.lean").read_text(encoding="utf-8")
    module, expected = assemble(parents(), SHARED["stage"](source, REPORTS, CASES))
    check_inventory(module, 532, 319)
    return module, expected


if __name__ == "__main__":
    FIXED["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
