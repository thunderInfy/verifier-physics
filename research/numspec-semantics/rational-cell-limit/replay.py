"""Replay the parity boundary for rounded proposals on binary state triples."""

from fractions import Fraction
from math import floor
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
SHARED = run_path(str(HERE.parent / "rational-shared-precision/replay.py"))
REPORTS = SHARED["FIXED"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in (
        "third_index_bound",
        "proposalIndex_third_error",
        "binaryLevels_finer_iff",
        "binaryLevels_cell_third_iff",
        "binaryLevels_cell_no_false_positives_iff",
        "binaryLevels_cell_108",
    )),
    private=("NumSpec.Edge.third_index_bound", "NumSpec.Edge.binaryLevels_finer_iff"),
)


def controls():
    third = Fraction(1, 3)
    for p in (105, 106, 107, 108):
        scale = 2**(p + 1)
        index = floor(scale * third + Fraction(1, 2))
        cell = Fraction(index, scale)
        if 3 * index - scale != (-1)**p:
            raise ValueError(f"Unexpected rounding error at p = {p}.")
        for q in (p, p + 1):
            x = 1 - Fraction(1, 2**q)
            cutoff = 1 / (1 + 2*x)
            passes = cell <= cutoff
            if passes != (q == p or p % 2 == 1):
                raise ValueError(f"Unexpected verdict at p = {p}, q = {q}.")
            yield (
                f"let r := proposalCell {p} (1/3)\n"
                f"  let xs := binaryLevels {q}\n"
                f"  let pass := (searchQuadratic ⟨Paper.localFlux, r⟩ xs).isNone\n"
                f"  decide (r = {cell} ∧ xs = [-({x}), {x}, 1] ∧ "
                f"binaryCutoff {q} = {cutoff} ∧ pass = {str(passes).lower()})",
                "true",
            )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    module, expected = SHARED["replay"]()
    source = (HERE / "CellLimit.lean").read_text(encoding="utf-8")
    suffix, results = SHARED["stage"](source, REPORTS, CASES)
    module += suffix
    SHARED["check_inventory"](module, 507, 287)
    return module, expected + results


if __name__ == "__main__":
    SHARED["FIXED"]["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
