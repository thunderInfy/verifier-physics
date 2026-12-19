"""Check exactly when a rounded local proposal determines the real verdict."""

from fractions import Fraction
from math import floor
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
FIXED = runpy.run_path(str(HERE.parent / "rational-fixed-witness/replay.py"))
FILES = FIXED["FILES"]
REPORTS = FIXED["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in (
        "proposalIndex",
        "roundedRefutes",
        "proposalIndex_mono",
        "proposalIndex_gap",
        "roundedRefutes_iff",
        "proposalIndex_collision",
        "proposalIndex_differences",
        "proposalPredictor_iff",
        "proposalObservation",
        "proposalObservation_iff",
    )),
    {"NumSpec.Edge.proposalIndex_gap"},
)


def index(p, c):
    return floor(2**(p + 1) * c + Fraction(1, 2))


def controls():
    limit = 10**32 - 1
    third = Fraction(1, 3)
    gap = Fraction(limit + 1, 3 * limit)
    near = Fraction(limit // 3, limit - 1)
    for p, difference in ((53, 0), (104, 0), (105, 1), (106, 0), (107, 1), (108, 2)):
        i, j, k = (index(p, c) for c in (third, near, gap))
        if j - i != difference or (k > i) != (p == 105 or p >= 107):
            raise ValueError(f"Unexpected cell separation at {p} bits.")
        yield (f"decide (proposalIndex {p} (1/3) = {i} ∧ proposalIndex {p} heightProposal = {j} ∧ "
               f"proposalIndex {p} ((1 + 1 / refutationLimit) / 3) = {k})", "true")

    for c in (Fraction(1, 5), Fraction(1, 4), third, near, Fraction(1, 2)):
        data = list(str(c).encode("ascii"))
        verdict = str(c > third).lower()
        yield (f"decide ((unpackProposal {data}).map (fun c => "
               f"Sum.elim id (roundedRefutes 105) (proposalObservation 105 c)) = some {verdict})",
               "true")

    # Halfway between indices one and two.
    yield ("proposalIndex 1 (3/8)", str(index(1, Fraction(3, 8))))


def replay() -> tuple[bytes, bytes]:
    module, expected = FIXED["replay"]()
    source = (HERE / "ProposalRounding.lean").read_text(encoding="utf-8")
    suffix, results = FILES["ROUNDTRIP"]["stage"](source, REPORTS, tuple(controls()))
    module += suffix
    FILES["OUTCOMES"]["check_inventory"](module, 474, 247)
    return module, expected + results


if __name__ == "__main__":
    FIXED["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
