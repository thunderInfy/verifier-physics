"""Replay the physical refutation proofs and raw controls after the shared diagnosis checks."""

from fractions import Fraction
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
DISTINGUISH = runpy.run_path(str(HERE.parent / "rational-ambiguity/distinguish.py"))
FILES = DISTINGUISH["FILES"]
REPORTS = DISTINGUISH["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in (
    "refutationLimit",
    "refutationState",
    "refutationWitness",
    "refutationBytes",
    "refutation_gap",
    "refutation_drop",
    "refutationWitness_check",
    "refutationWitness_fields",
    "refutationBytes_length",
    "diagnosePair_refutationBytes",
    "diagnosePair_refutation_iff",
    "diagnosePair_refutation_iff_not_holds",
    "refutation_without_acceptance_iff",
))

NEAR = "33333333333333333333333333333333/99999999999999999999999999999998"


def raw(arg, c, depth, tag):
    data = list(arg.encode("ascii"))
    result = f"some ({c}, {depth}, .{tag}, 1)" if tag else "none"
    return (f"decide (diagnosePair {data} (refutationBytes ({c}) {depth}) = {result})", "true")


def margin():
    limit = 10**32 - 1
    c = Fraction(NEAR)
    z = Fraction(limit - 1, limit)
    drop = (1 - z) * ((1 + 2*z) * c - 1)
    if 3*c.numerator - c.denominator != 1 or drop != Fraction(1, 3*limit*(limit - 1)):
        raise ValueError("Unexpected unit-gap control or physical drop.")
    return (
        f"let w := refutationWitness ({NEAR})\n"
        "  decide (H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v = "
        f"{drop.numerator}/{drop.denominator})",
        "true",
    )


CASES = (
    raw("1/3", "1/3", 64, "invalidWitness"),
    raw(NEAR, NEAR, 64, "wrongDepth"),
    margin(),
    raw("8/23", "8/23", 64, "wrongDepth"),
    raw("1/2", "1/2", 1, "wrongDepth"),
    raw("01/2", "1/2", 1, None),
)


def replay() -> tuple[bytes, bytes]:
    module, expected = DISTINGUISH["replay"]()
    source = (HERE / "Refutation.lean").read_text(encoding="utf-8")
    suffix, results = FILES["ROUNDTRIP"]["stage"](source, REPORTS, CASES)
    module += suffix
    FILES["OUTCOMES"]["check_inventory"](module, 425, 212)
    return module, expected + results


if __name__ == "__main__":
    DISTINGUISH["DIAGNOSIS"]["verify"](*replay())
