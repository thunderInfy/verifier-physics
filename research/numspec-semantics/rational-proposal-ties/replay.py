"""Replay the exact nearest-selector theorem and halfway controls offline."""

from fractions import Fraction
from math import floor
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
ROUNDING = runpy.run_path(str(HERE.parent / "rational-proposal-rounding/replay.py"))
FILES = ROUNDING["FILES"]
REPORTS = ROUNDING["FIXED"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in (
        "ProposalTie",
        "NearestProposal",
        "proposalTie_den",
        "proposalTie_bound",
        "decodedProposalTie_iff",
        "boundaryProposals_not_ties",
        "proposalIndex_nearest",
        "nearest_eq_proposalIndex",
        "nearestProposal_unique",
        "evenProposalIndex",
        "evenProposalIndex_nearest",
        "evenProposalIndex_even",
        "NearestProposal.agrees",
        "nearestProposal_collision",
        "nearestProposalPredictor_iff",
    )),
    {"NumSpec.Edge.proposalTie_bound"},
)


def controls():
    half = Fraction(1, 2)
    for p in (104, 105):
        c = Fraction(2**p + 1, 2**(p + 2))
        data = list(str(c).encode("ascii"))
        x = 2**(p + 1) * c
        j = floor(x)
        if (c.denominator != 2**(p + 2) or (c.denominator < 10**32) != (p == 104)
                or not Fraction(1, 4) <= c < half or x != j + half):
            raise ValueError(f"Unexpected halfway witness at {p} bits.")
        decoded = f"some ({c})" if p == 104 else "none"
        yield (f"decide (unpackProposal {data} = {decoded} ∧ ({c} : ℚ).den = {c.denominator} ∧ "
               f"2 ^ ({p} + 2) * ({c} : ℚ) = 2 * {j} + 1)", "true")

    # The lower neighbor is even at 104 bits and odd at one bit.
    for p in (104, 1):
        c = Fraction(2**p + 1, 2**(p + 2))
        x = 2**(p + 1) * c
        lower, upper = floor(x), floor(x) + 1
        even = round(x)
        if x - lower != half or upper - x != half or even != (lower if p == 104 else upper):
            raise ValueError(f"Unexpected nearest endpoints at {p} bits.")
        data = list(str(c).encode("ascii"))
        yield (f"decide ((unpackProposal {data}).map (fun c => "
               f"(|2 ^ ({p} + 1) * c - {lower}|, |2 ^ ({p} + 1) * c - {upper}|, "
               f"proposalIndex {p} c, evenProposalIndex {p} c)) = "
               f"some (1/2, 1/2, {upper}, {even}))", "true")

    limit = 10**32 - 1
    third = Fraction(1, 3)
    height = Fraction(limit // 3, limit - 1)
    for p, gap in ((104, 0), (105, 1), (106, 0), (107, 1)):
        scale = 2**(p + 1)
        if round(scale * height) - round(scale * third) != gap:
            raise ValueError(f"Unexpected boundary separation at {p} bits.")
        for c, term in ((third, "1/3"), (height, "heightProposal")):
            x = scale * c
            i = round(x)
            if abs(x - i) >= half:
                raise ValueError(f"Unexpected halfway boundary at {p} bits.")
            data = list(str(c).encode("ascii"))
            yield (f"decide (unpackProposal {data} = some ({term}) ∧ "
                   f"|2 ^ ({p} + 1) * ({term} : ℚ) - {i}| < 1/2 ∧ "
                   f"proposalIndex {p} ({term}) = {i} ∧ evenProposalIndex {p} ({term}) = {i})",
                   "true")


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    module, expected = ROUNDING["replay"]()
    source = (HERE / "ProposalTies.lean").read_text(encoding="utf-8")
    suffix, results = FILES["ROUNDTRIP"]["stage"](source, REPORTS, CASES)
    module += suffix
    FILES["OUTCOMES"]["check_inventory"](module, 489, 259)
    return module, expected + results


if __name__ == "__main__":
    ROUNDING["FIXED"]["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
