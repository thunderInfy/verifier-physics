"""Replay the minimum state height with exact controls on both sides of the boundary."""

from fractions import Fraction
from math import isqrt
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PROBE = runpy.run_path(str(HERE.parent / "rational-probe/replay.py"))
FILES = PROBE["FILES"]
DISTINGUISH = PROBE["REFUTATION"]["DISTINGUISH"]
REPORTS = DISTINGUISH["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in (
    "probeHeightCutoff",
    "minHeightLevels",
    "minHeightLevels_height",
    "minHeightLevels_card",
    "minHeightLevels_iff",
    "minHeightLevels_captures",
    "heightProposal",
    "heightProposal_missed",
    "capturesLocal_height_isLeast",
    "capturesLocal_sixteen_digits",
    "no_capturesLocal_fifteen_digits",
))


def controls():
    limit = 10**32 - 1
    n = isqrt(2 * (limit + 1) // 3) + 1
    x, y = Fraction(n - 1, n), Fraction(n, n + 1)
    cutoff = y / (y + 2*x)
    previous = x / (x + 2*Fraction(n - 2, n - 1))
    gap = Fraction(limit + 1, 3*limit)
    witness = Fraction(limit // 3, limit - 1)
    if (n + 1 != 8164965809277262 or str(witness) != PROBE["NEAR"]
            or not Fraction(1, 3) < cutoff < gap < witness <= previous):
        raise ValueError("Unexpected state height or cutoff ordering.")
    data = list(str(witness).encode("ascii"))
    return (
        (f"decide (minHeightLevels = [-({x}), {x}, {y}])", "true"),
        (f"decide (probeHeightCutoff {n} = {cutoff} ∧ "
         f"probeHeightCutoff {n} < (1 + 1 / refutationLimit) / 3)", "true"),
        (f"decide (probeHeightCutoff {n-1} = {previous} ∧ "
         f"heightProposal ≤ probeHeightCutoff {n-1})", "true"),
        (f"decide (unpackProposal {data} = some heightProposal)", "true"),
        (f"decide (heightProposal = {witness} ∧ 1/3 < heightProposal)", "true"),
    )


def replay() -> tuple[bytes, bytes]:
    module, expected = PROBE["replay"]()
    source = (HERE / "ProbeHeight.lean").read_text(encoding="utf-8")
    suffix, results = FILES["ROUNDTRIP"]["stage"](source, REPORTS, controls())
    module += suffix
    FILES["OUTCOMES"]["check_inventory"](module, 452, 223)
    return module, expected + results


if __name__ == "__main__":
    DISTINGUISH["DIAGNOSIS"]["verify"](*replay())
