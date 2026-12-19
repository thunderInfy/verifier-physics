"""Replay the exact binary state precision bound for fixed local Rusanov lists."""

from fractions import Fraction
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
FIXED = runpy.run_path(str(HERE.parent / "rational-fixed-witness/replay.py"))
FILES = FIXED["FILES"]
REPORTS = FIXED["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in (
        "BinaryStates",
        "BinaryStates.mono",
        "binary_rescale",
        "BinaryStates.gap",
        "binaryCutoff",
        "local_binary_safe",
        "binaryLevels",
        "binary_inner_pos",
        "binaryLevels_states",
        "binaryLevels_iff",
        "heightProposal_missed_binary",
        "BinaryStates.no_capturesLocal",
        "no_capturesLocal_binary53",
        "binaryLevels_card",
        "binaryLevels_captures",
        "capturesLocal_binary_isLeast",
    )),
    private=("NumSpec.Edge.binary_rescale", "NumSpec.Edge.binary_inner_pos"),
)


def controls():
    limit = 10**32 - 1
    gap = Fraction(limit + 1, 3 * limit)
    proposal = Fraction(limit // 3, limit - 1)
    for p in (53, 105, 106):
        k = 2**p
        x = Fraction(k - 1, k)
        cutoff = Fraction(k, 3*k - 2)
        above = cutoff + Fraction(1, k*k)
        if not (Fraction(1, 3) < cutoff == 1 / (1 + 2*x)
                and (cutoff < gap < proposal if p == 106 else gap < proposal < cutoff)):
            raise ValueError(f"Unexpected cutoff ordering at {p} bits.")
        yield (f"decide (binaryLevels {p} = [-({x}), {x}, 1] ∧ binaryCutoff {p} = {cutoff})",
               "true")
        yield (f"decide (binaryCutoff {p} < (1 + 1 / refutationLimit) / 3)",
               "true" if p == 106 else "false")

        # With neighbors -x, compare the two central updates at x and 1.
        for c, refutes in ((cutoff, False), (above, True), (proposal, p == 106)):
            drop = (1 - x) * (c * (1 + 2*x) - 1)
            if (drop > 0) != refutes or (drop == 0) != (c == cutoff):
                raise ValueError(f"Unexpected update difference at {p} bits.")
            ratio = "heightProposal" if c == proposal else str(c)
            yield (f"let x : ℚ := {x}\n"
                   f"  let c : ℚ := {ratio}\n"
                   "  let w : Witness := ⟨c, (-x, x, -x), (-x, 1, -x)⟩\n"
                   f"  decide (H Paper.localFlux c w.u - H Paper.localFlux c w.v = ({drop}) ∧ "
                   f"check ⟨Paper.localFlux, c⟩ w = {str(refutes).lower()})", "true")


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    module, expected = FIXED["replay"]()
    source = (HERE / "Binary.lean").read_text(encoding="utf-8")
    suffix, results = FILES["ROUNDTRIP"]["stage"](source, REPORTS, CASES)
    module += suffix
    FILES["OUTCOMES"]["check_inventory"](module, 480, 250)
    return module, expected + results


if __name__ == "__main__":
    FIXED["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
