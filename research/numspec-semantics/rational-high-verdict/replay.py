"""Replay compact dyadic verdict agreement from 429 bits through the half guard."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-compact-miss/replay.py"))
CLASSIFICATION = PARENT["CLASSIFICATION"]
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = ("highVerdict_box", "highVerdict_drop")
PUBLIC = ("compactDyadic_high_verdict", "compactDyadic_high_mem", "compactDyadic_high_bracket")
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, M, HALF = 2**106, 10**32 - 1, F(1, 2)


def control(p, k, u, v, order, *, c=HALF, failed=(), changed=()):
    r = F(k, 2**109)
    if c > HALF or not CLASSIFICATION["compact"](r, 33):
        raise ValueError("Expected a compact step and a bound at most one half.")
    # The inherited control checks both triples, all four guards, both orders and verdicts.
    case = CLASSIFICATION["control"](p, c, r, u, v, (order, order), failed)
    if p >= 429 and not failed:
        rn = ROUNDING["Trace"](p).rn
        pair = tuple(tuple(map(F, z)) for z in (u, v))
        exact = tuple(FAMILY["update"](r, z) for z in pair)
        rounded = tuple(ROUNDING["update"](rn, r, z)[-1] for z in pair)
        if k > 2 and rounded != tuple(map(rn, exact)):
            raise ValueError("Expected one final rounding.")
        altered = tuple(i for i in range(2) if rounded[i] != exact[i])
        if altered != (changed if p == 429 else ()):
            raise ValueError(f"Unexpected changed endpoints at {p} bits.")
    return case


def controls():
    u, v = ((1-M, b, 1-M) for b in (M-1, M))
    edge, whole = (M, M, -F(1, B)), (M, M, 0)
    reflected = (F(1, B), -M, -M)
    for p in (428, 429, 430):
        # The same ordered pair crosses from increase to decrease at the next step.
        for k in (1, 2):
            yield control(p, k, u, v, -1)
        yield control(p, 3, u, v, 1)
        yield control(p, 3, u, v, 1, c=F(1, 3), failed=("lower", "upper"))

        # Inexact at 429 on the lower endpoint, the upper endpoint, or both.
        yield control(p, 3, edge, whole, -1, changed=(0,))
        yield control(p, 3, (0, -M, -M), reflected, -1, changed=(1,))
        yield control(p, 3, edge, edge, 0, changed=(0, 1))

        # Distinct triples tie exactly at the box boundary. Raising the outer
        # magnitudes by one gives a strict drop with the same guard bound.
        for s, order in ((B//2, 0), (B//2+1, 1)):
            yield control(p, 4, (-s, s, -s), (-s, B, -s), order)
        yield control(p, 5, (-1, 0, 0), (1, 0, 0), -1)

        # Each failed guard independently suppresses a strict drop.
        zero = (0, 0, 0)
        yield control(p, -1, (-1, 0, 0), (1, 0, 0), 1, failed=("step",))
        yield control(p, 4, (0, 1, 0), zero, 1, failed=("order",))
        yield control(p, 2**109, (0, -2, 0), zero, 1, failed=("lower",))
        yield control(p, 2**109, zero, (0, 2, 0), 1, failed=("upper",))


CASES = tuple(controls())


def parents():
    prefix = PARENT["replay"]()
    check_prefix(
        prefix, 1010, 1474, 2613118,
        "0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5",
        111642, "b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38",
    )
    cached = dict(PARENT, replay=lambda: prefix)

    def sibling(directory, name):
        driver = PARENT["SHARP"]["load_driver"](directory, cached)
        if driver["PARENT"] is not cached:
            raise ValueError(f"Unexpected parent for {directory}.")
        return checked_stage(driver, name, *prefix)

    geometry = sibling("rational-high-geometry", "HighGeometry.lean")
    check_prefix(
        geometry, 9, 27, 45264,
        "f2bc693b5d645b041ff8eaa150c3c9b7d04005d49819f28a1f091b162d6d7b70",
        1100, "000ae8287e8d5e2c52b9267ba956ce9d4e8374408cdd781ee61ec2dca58a23fc",
    )
    arithmetic = sibling("rational-high-arithmetic", "HighArithmetic.lean")
    check_prefix(
        arithmetic, 10, 14, 31752,
        "e38dc41ef3e4f95d0aaf72f04315dd1c545c821db3fd7fe7f8c52677996b5693",
        1139, "b8537239609732b30f9b6ed204bf430d12d9c77f043e5b831210a71d583cf4d4",
    )
    joint = assemble(prefix, geometry, arithmetic)
    check_prefix(
        joint, 1029, 1515, 2690134,
        "59aaeb97ebdb2fa39f2f40b56c9ad767e86430acdbbce75b0c295031ebfc9373",
        113881, "9f70a03ce629e81d8e51fa884fe56eae2418e9a9c9d0c8c29bc87ed4d1f0fcc9",
    )
    return joint


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "HighVerdict.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 5, 42, 47249,
        "bc5cdaac12acfe8a97154edd99cc850f3011c382d63554e83185d6e011f62684",
        726, "09bbb09000935aabe2628b4f35b21721c96438a6a6f98681052ad9d2ef9d9116",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    result = assemble(parents(), stage())
    check_prefix(
        result, 1034, 1557, 2737383,
        "1db2c46bdce49f3f0e364c665359c80cc48fb5a7cc5181a82cb4ee43193fb0ff",
        114607, "8cdd424119424e087821a3b6f39a52dbb012e290d60f8b88962bccb38107b160",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
