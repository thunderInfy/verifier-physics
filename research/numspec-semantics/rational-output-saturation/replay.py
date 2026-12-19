"""Replay the fixed-list minima and check rounded comparisons with exact fluxes."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
MINIMUM = run_path(str(HERE.parent / "rational-output-minimum/replay.py"))
FAMILY = MINIMUM["FAMILY"]
load_driver = MINIMUM["load_driver"]
checked_stage = MINIMUM["checked_stage"]
check_inventory = MINIMUM["check_inventory"]
assemble = MINIMUM["assemble"]
PARENTS = (
    (load_driver("rational-rigid-side", MINIMUM), "RigidSide.lean", 7, 4),
    (load_driver("rational-quantized-step", MINIMUM), "QuantizedStep.lean", 6, 6),
    (load_driver("rational-output-all", MINIMUM), "OutputAll.lean", 12, 27),
)
PARENT_SHA256 = "d120715eda69eb268f79aeb64ecfda2de9f5ce7dee6acdc4a67825b6bf07ddf9"


def parents():
    common = MINIMUM["replay"]()
    check_inventory(common[0], 601, 404)
    if len(common[1]) != 62173:
        raise ValueError("Unexpected minimum transcript length.")
    parts = [common]
    with patch.dict(MINIMUM, replay=lambda: common):
        for driver, name, reports, evaluations in PARENTS:
            suffix = checked_stage(driver, name, *common)
            check_inventory(suffix[0], reports, evaluations)
            parts.append(suffix)
    module, expected = assemble(*parts)
    check_inventory(module, 626, 441)
    if len(expected) != 65145 or sha256(expected).hexdigest() != PARENT_SHA256:
        raise ValueError("Unexpected combined parent transcript.")
    return module, expected


PRIVATE = (
    "saturation_step_bound",
    "saturation_side_bound",
    "saturation_center_bound",
    "heightProposal_exclude_106",
)
REPORTS = FAMILY["FIXED"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + (
        "compact_heightProposal_reduction",
        "compact_heightProposal_unique_106",
        "compact_heightProposal_cover_length_106",
        "output_minimum_saturation",
        "output_minimum_all",
    )),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)
LIMIT = Fraction(10**32 - 1)
HEIGHT = LIMIT / (3 * (LIMIT - 1))


def outputs(r, u, v):
    fits = FAMILY["fits"]
    if not (0 < r and fits(r, 33) and all(i <= j for i, j in zip(u, v, strict=True))
            and all(fits(z, 32) and r * abs(z) <= HEIGHT for z in u + v)):
        raise ValueError("Invalid fields or height guards.")
    # Evaluate both interface fluxes on each triple.
    a, b = (FAMILY["update"](r, triple) for triple in (u, v))
    if not b < a:
        raise ValueError("Expected an exact drop.")
    return a, b


def matrix():
    columns = {p: [] for p in range(1, 109)}
    index = FAMILY["index"]
    for i in range(1, 107):
        if i <= 104:
            x, y = FAMILY["centers"](i)
            r = 1 / (3*x)
        else:
            y = LIMIT - (i - 104)
            x = y - 1
            r = 3 / (9*x + 1)
        a, b = outputs(r, (-x, x, -x), (-x, y, -x))
        for p, hits in columns.items():
            if index(p, b) < index(p, a):
                hits.append(i)
    tail = {105: [106], 106: [105], 107: [106], 108: [105, 106]}
    for p, hits in columns.items():
        if hits != tail.get(p, [p]):
            raise ValueError(f"Unexpected hit positions {hits} at precision {p}.")
    return columns


def controls():
    columns = matrix()
    arg = list(str(HEIGHT).encode("ascii"))
    for p in (1, 53, 104, 105, 106, 107, 108):
        yield (
            f"(unpackProposal {arg}).map fun c =>\n"
            f"  let hit := checkOutput {p} ⟨Paper.localFlux, c⟩\n"
            "  ((outputList106.zipIdx 1).filter fun z => hit z.1).map Prod.snd",
            f"some {columns[p]}",
        )

    x = LIMIT - 1
    r = 1 / (3*x)
    index = FAMILY["index"]
    triple = MINIMUM["DROP"]["triple_term"]
    for u, v in (((-x, x, -x), (-x, x+1, -x)), ((x, -x-1, x), (x, -x, x))):
        a, b = outputs(r, u, v)
        if not (1 < 2**108 * (a-b) and index(105, b) < index(105, a)
                and index(106, b) == index(106, a)):
            raise ValueError("Unexpected comparison at the exceptional step.")
        yield (
            f"let w : Witness := ⟨{r}, {triple(u)}, {triple(v)}⟩\n"
            "  let hit := fun p => checkOutput p ⟨Paper.localFlux, heightProposal⟩ w\n"
            "  let a := H Paper.localFlux w.lam w.u\n"
            "  let b := H Paper.localFlux w.lam w.v\n"
            f"  (decide (a = {a} ∧ b = {b} ∧ 1 < 2^108 * (a-b)), hit 105, hit 106)",
            "(true, true, false)",
        )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = parents()
    source = (HERE / "OutputSaturation.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 9, 9)
    module, expected = assemble(prefix, suffix)
    check_inventory(module, 635, 450)
    return module, expected


if __name__ == "__main__":
    FAMILY["FIXED"]["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
