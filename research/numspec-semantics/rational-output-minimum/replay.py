"""Replay the minimum proof and check the full height-proposal matrix with fractions."""

from fractions import Fraction
from math import floor
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
FAMILY = run_path(str(HERE.parent / "rational-output-family/replay.py"))
CANONICAL = FAMILY["CANONICAL"]
load_driver = CANONICAL["load_driver"]
checked_stage = CANONICAL["SHARED"]["checked_stage"]
assemble = FAMILY["assemble"]
check_inventory = FAMILY["check_inventory"]
DROP = load_driver("rational-drop-envelope", FAMILY)
COVER = load_driver("rational-output-cover", FAMILY)
LAST = load_driver("rational-output-105", FAMILY)
REPORTS = FAMILY["FIXED"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in (
        "CompactOutputCover",
        "compact_heightProposal_unique",
        "compact_heightProposal_cover_length",
        "outputFamily_cover",
        "output_minimum",
        "output_minimum_105",
    )),
    {"NumSpec.Edge.outputFamily_cover"},
)


def parents():
    common = FAMILY["replay"]()
    check_inventory(common[0], 569, 372)
    parts = [common]
    with patch.dict(FAMILY, replay=lambda: common):
        for driver, name, reports, evaluations in (
            (DROP, "DropEnvelope.lean", 6, 10),
            (COVER, "OutputCover.lean", 4, 8),
            (LAST, "Output105.lean", 16, 10),
        ):
            # Compare both complete streams before retaining just the new stage.
            suffix = checked_stage(driver, name, *common)
            check_inventory(suffix[0], reports, evaluations)
            parts.append(suffix)
    module, expected = assemble(*parts)
    check_inventory(module, 595, 400)
    if len(expected) != 61517:
        raise ValueError("Unexpected combined parent transcript length.")
    return module, expected


def check_matrix():
    limit = 10**32 - 1
    height = Fraction(limit, 3 * (limit - 1))
    bits = range(1, 106)
    columns = [[] for _ in bits]

    def index(p, z):
        return floor(2**(p + 1) * z + Fraction(1, 2))

    for i in bits:
        if i < 105:
            x, y = FAMILY["centers"](i)
            r = 1 / (3*x)
        else:
            x, y = Fraction(1), Fraction(limit, limit - 1)
            r = Fraction(2**108 - 1, 3 * 2**108)
        u, v = (-x, x, -x), (-x, y, -x)
        if not (r > 0 and all(a <= b for a, b in zip(u, v, strict=True))
                and all(r * abs(z) <= height for z in u + v)):
            raise ValueError(f"Failed height guards for member {i}.")
        # Evaluate both interface fluxes independently of the midpoint formulas.
        a, b = (DROP["update"](r, t) for t in (u, v))
        if not 0 < 2**107 * (a - b) < 1:
            raise ValueError(f"Unexpected exact drop for member {i}.")
        hits = [p for p in bits if index(p, b) < index(p, a)]
        if hits != [i]:
            raise ValueError(f"Member {i} hit precisions {hits}.")
        for p in hits:
            columns[p - 1].append(i)
    for p, members in enumerate(columns, 1):
        if members != [p]:
            raise ValueError(f"Precision {p} was hit by members {members}.")


def controls():
    for c, p in ((Fraction(1, 3), 1), (Fraction(1, 2), 104), (DROP["HEIGHT"], 105)):
        arg = list(str(c).encode("ascii"))
        yield (
            f"(unpackProposal {arg}).map fun c =>\n"
            f"  outputList105.any (checkOutput {p} ⟨Paper.localFlux, c⟩)",
            f"some {str(c > Fraction(1, 3)).lower()}",
        )

    # Remove the sole hit at an interior precision and keep the adjacent hit.
    arg = list(str(DROP["HEIGHT"]).encode("ascii"))
    yield (
        f"(unpackProposal {arg}).map fun c =>\n"
        "  let hit := fun p => checkOutput p ⟨Paper.localFlux, c⟩\n"
        "  let rest := outputList105.eraseIdx 52\n"
        "  (outputList105.any (hit 53), rest.any (hit 53), rest.any (hit 54))",
        "some (true, false, true)",
    )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = parents()
    check_matrix()
    source = (HERE / "OutputMinimum.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 6, 4)
    module, expected = assemble(prefix, suffix)
    check_inventory(module, 601, 404)
    return module, expected


if __name__ == "__main__":
    FAMILY["FIXED"]["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
