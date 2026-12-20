"""Replay the sharp verdict threshold at tiny positive CFL bounds."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
CLASSIFICATION = run_path(str(HERE.parent / "rational-state-classification/replay.py"))
assemble = CLASSIFICATION["assemble"]
check_inventory = CLASSIFICATION["check_inventory"]
check_prefix = CLASSIFICATION["check_prefix"]
verify = CLASSIFICATION["verify"]
SHARP = CLASSIFICATION["SHARP"]

PUBLIC = ("compactDyadic_tiny_iff", "compactDyadic_tiny_step_domains")
REPORTS = SHARP["MINIMUM"]["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in PUBLIC)
CAP = F(1, 2**450)


def controls():
    control = CLASSIFICATION["control"]
    compact = CLASSIFICATION["compact"]
    # Keep each witness fixed while moving across its midpoint precision.
    for bits in (1, 105, 106):
        m = 2**bits
        a, b = (-4 if bits == 1 else -m-5), -m-1
        u, v = (a, b, b), (a+1, b, b)
        for c in (CAP, F(1, 2**1024)):
            for r in (c/(8*m), c/abs(a)):
                if compact(r, 33):
                    raise ValueError("Expected a step outside the compact dyadic domain.")
                yield control(bits, c, r, u, v, (-1, 1))
                yield control(bits+1, c, r, u, v, (-1, 0))

    zero = (0, 0, 0)
    q = F(1, 2**106)
    small = F(1, 2**109)
    if not compact(small, 33) or compact(CAP/3, 33):
        raise ValueError("Unexpected step domain.")
    for p in (106, 107):
        # Strict increases, including a zero center and a nondyadic step.
        yield control(p, CAP, CAP/3, (-3, 0, -1), (1, 0, 3), (-1, -1))
        yield control(p, CAP, CAP, (0, -q, 0), (0, q, 0), (-1, -1))
        yield control(p, CAP, small, zero, zero, (0, 0))
        yield control(p, CAP, small, (-q, 0, 0), zero, (-1, -1), ("lower",))
        yield control(p, CAP, small, zero, (0, 0, q), (-1, -1), ("upper",))
        yield control(p, CAP, F(0), zero, (0, q, 0), (-1, -1), ("step",))
        yield control(p, CAP, F(-1), (-1, 0, 0), (1, 0, 0), (1, 1), ("step",))
        yield control(p, CAP, CAP, (0, q, 0), zero, (1, 1), ("order",))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "TinyClassification.lean").read_text(encoding="utf-8")
    suffix = CLASSIFICATION["FAMILY"]["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 2, 40, 74501,
        "37fe2f379c6f176ff90bef96aa07858389d90b7c0e6ae7cca88e3d5fac9a395c",
        403, "5c3be9789ed4f85f895019ad3ec66adffc418378367aa188597de8551a734e06",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = CLASSIFICATION["replay"]()
    check_prefix(
        parent, 968, 1326, 2318865,
        "8c8482c64b01f2ab18fd71c71e105becca37f1ae39591e073558a079ffac1603",
        106739, "a11b49fb5c5438256eecaf547ea741a8fde4504a2260b151845795436aaf484e",
    )
    cached = dict(CLASSIFICATION, replay=lambda: parent)
    suffixes = []
    for directory, name, key in (
        ("rational-guard-grid", "GuardGrid.lean", "PARENT"),
        ("rational-tiny-midpoint", "TinyMidpoint.lean", "CLASSIFICATION"),
        ("rational-tiny-upper", "TinyUpper.lean", "CLASSIFICATION"),
    ):
        driver = SHARP["load_driver"](directory, cached)
        if driver[key] is not cached:
            raise ValueError(f"Unexpected classification dependency for {directory}.")
        suffixes.append(SHARP["MINIMUM"]["checked_stage"](driver, name, *parent))
    joint = assemble(parent, *suffixes)
    check_prefix(
        joint, 1002, 1417, 2628565,
        "b02c5c37b60d1ffdde6fc82270f6ae09c3251500693a39f5d442d3d11e3b2d06",
        110711, "db7759a2b01c9dab4f6811201a1620ef7eb3c86228e3fa0e9cb21423266d4a65",
    )
    result = assemble(joint, stage())
    check_prefix(
        result, 1004, 1457, 2703066,
        "bf4d7e0d6046f245bcb66d7600b34b378eba8fe0cb9eb4284f1353121f95dfb9",
        111114, "0f10fb2967a10e5ef6006d37165c69e64d6eccd065d68d2bc54db0e634a93048",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=2400)
