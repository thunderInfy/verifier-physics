"""Replay the denominator comparison and check the last witness with exact fluxes."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
SATURATION = run_path(str(HERE.parent / "rational-output-saturation/replay.py"))
FAMILY = SATURATION["FAMILY"]
PARENT_SHA256 = "0262099da537d86761dc1b5dd6121d475f6c65f08c17445d7eaa6688569869a4"
REPORTS = FAMILY["FIXED"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in (
        "OutputCoverBelow",
        "OutputCoverBelow.mono",
        "outputCoverBelow_iff",
        "output_minimum_below_33",
        "output_minimum_below_33_all",
        "OutputCoverBelow.le_length",
        "outputWithTail",
        "outputWithTail_length",
        "outputWithTail_cover",
        "outputWide",
        "outputWide_fields",
        "outputWide_guards",
        "outputWide_drop",
        "outputWide_gap",
        "outputWide_index",
        "outputWide_checkOutput_iff",
        "outputWide_cover",
        "outputWide_iff",
        "output_minimum_wide",
        "output_minimum_wide_all",
    )),
    {"NumSpec.Edge.outputWide_gap"},
)


def controls():
    limit = Fraction(10**32 - 1)
    x = limit - 3
    y = x + 1
    r = 18 / (54*x + 1)
    u, v = (-x, x, -x), (-x, y, -x)
    guard = (1 + 1/limit) / 3
    den = r.denominator
    if not (0 < r and r.numerator == 18 and abs(r.numerator) < 10**33
            and den == 54*x + 1 and 10**33 <= den < 10**34
            and all(i <= j for i, j in zip(u, v, strict=True))
            and all(FAMILY["fits"](z, 32) and r*abs(z) <= guard for z in u + v)):
        raise ValueError("Unexpected state, step fields or guards.")

    yield (
        "let r := outputWide.lam\n"
        f"  decide (r.num = 18 ∧ r.num.natAbs < 10^33 ∧ r.den = {den} ∧ "
        "¬ r.den < 10^33 ∧ r.den < 10^34)",
        "true",
    )
    yield (
        "let fits := fun D : ℕ => decide (outputWide.lam.den < D)\n"
        f"  (fits {den}, fits ({den} + 1))",
        "(false, true)",
    )

    a, b = (FAMILY["update"](r, t) for t in (u, v))
    if not Fraction(1, 2**108) < a - b == Fraction(17, den):
        raise ValueError("Unexpected exact output drop.")
    for p, difference in enumerate((0, 1, 1, 1, 2), 104):
        i, j = (FAMILY["index"](p, z) for z in (a, b))
        if i - j != difference:
            raise ValueError(f"Unexpected grid separation at precision {p}.")
        yield (
            "let w := outputWide\n"
            "  let a := H Paper.localFlux w.lam w.u\n"
            "  let b := H Paper.localFlux w.lam w.v\n"
            f"  decide (a = {a} ∧ b = {b} ∧ proposalIndex {p} a = {i} ∧ proposalIndex {p} b = {j})",
            "true",
        )

    for c in (Fraction(1, 3), SATURATION["HEIGHT"]):
        arg = list(str(c).encode("ascii"))
        verdict = str(c > Fraction(1, 3)).lower()
        yield (
            f"(unpackProposal {arg}).map fun c =>\n"
            "  let hit := fun p => checkOutput p ⟨Paper.localFlux, c⟩\n"
            "  ((outputWithTail outputWide).any (hit 104), hit 104 outputWide, "
            "hit 105 outputWide, hit 106 outputWide, hit 107 outputWide)",
            f"some ({verdict}, false, {verdict}, {verdict}, {verdict})",
        )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = SATURATION["replay"]()
    check_inventory = SATURATION["check_inventory"]
    check_inventory(prefix[0], 635, 450)
    if len(prefix[1]) != 66249 or sha256(prefix[1]).hexdigest() != PARENT_SHA256:
        raise ValueError("Unexpected saturation transcript.")
    source = (HERE / "OutputWide.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 20, 9)
    module, expected = SATURATION["assemble"](prefix, suffix)
    check_inventory(module, 655, 459)
    return module, expected


if __name__ == "__main__":
    FAMILY["FIXED"]["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
