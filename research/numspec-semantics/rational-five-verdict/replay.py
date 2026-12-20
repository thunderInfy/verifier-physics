"""Replay the compact local verdict at 428 bits for step index five."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-penultimate-arithmetic/replay.py"))
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
CLASSIFICATION = PARENT["PARENT"]["CLASSIFICATION"]
PRODUCER = PARENT["PARENT"]["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("fiveVerdict" + name for name in (
    "Box", "Small", "Step", "Changed", "Threshold", "Lower", "Neighbors", "Center",
    "Positive", "Order", "Drop",
))
PUBLIC = ("compactDyadic_five_arithmetic", "compactDyadic_five_verdict")
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B = 2**106
R, C = F(5, 8*B), F(21, 50)


def reflect(u):
    return tuple(-x for x in reversed(u))


def arithmetic(states, sign):
    a, b, d = u = tuple(map(F, states))
    if not (all(CLASSIFICATION["compact"](x, 32) for x in u) and R*max(map(abs, u)) <= C):
        raise ValueError("Expected compact states in the box.")
    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    diff = right - left
    correction = R*diff
    h = b - correction
    rn = ROUNDING["Trace"](428).rn
    rounded = rn(h)
    if not (ROUNDING["update"](rn, R, u) == (right, left, diff, correction, rounded)
            and (rounded != h) == bool(sign)
            and (not sign or (sign*h > B//2 and abs(rounded-h) == F(1, 2**323)))):
        raise ValueError(f"Unexpected correction or final rounding at {u}.")
    return (
        f"let r : ℚ := {R}\n"
        f"  let u : Triple ℚ := ({a}, {b}, {d})\n"
        "  let f := Paper.localFlux\n"
        "  let x := evalRounded 428 u.2.1 u.2.2 f\n"
        "  let y := evalRounded 428 u.1 u.2.1 f\n"
        "  let z := RN 428 (x-y)\n"
        f"  decide (inBox r (21/50) u ∧ x = {right} ∧ y = {left} ∧ z = {diff} ∧\n"
        f"    r*z = {correction} ∧ RN 428 (r*z) = r*z ∧ H f r u = {h} ∧\n"
        f"    HRounded 428 f r u = {rounded} ∧ RN 428 (H f r u) = {rounded})",
        "true",
    )


def verdict(u, v, order, *, bound=C, failed=(), changed=()):
    rn = ROUNDING["Trace"](428).rn
    pair = tuple(tuple(map(F, z)) for z in (u, v))
    altered = tuple(i for i, z in enumerate(pair)
                    if ROUNDING["update"](rn, R, z)[-1] != FAMILY["update"](R, z))
    if altered != changed or bound > C or not CLASSIFICATION["compact"](R, 33):
        raise ValueError("Unexpected changed endpoints, bound or step.")
    return CLASSIFICATION["control"](428, bound, R, u, v, (order, order), failed)


def controls():
    s = C // R
    x = F(10**32-1, B)
    # The parent loss example and its reflection put the small neighbor on opposite sides.
    t = 16*B//25
    edge, whole = (t, t, x), (t, t, F(5, 4))
    yield arithmetic(edge, 1)
    yield arithmetic(reflect(edge), -1)
    yield arithmetic(whole, 0)
    yield arithmetic((-s, s, -s), 0)
    yield verdict(edge, whole, -1, changed=(0,))
    yield verdict(reflect(whole), reflect(edge), -1, changed=(1,))
    yield verdict(edge, edge, 0, changed=(0, 1))
    yield verdict(edge, (t, t+1, x), -1, changed=(0, 1))

    # Move just one center across the last integral coordinate in the box.
    u, v, outside = ((1-s, b, 1-s) for b in (s-1, s, s+1))
    yield verdict(u, v, 1)
    yield verdict(u, v, 1, bound=R*s)
    yield verdict(u, v, 1, bound=R*(s-1), failed=("upper",))
    yield verdict(v, outside, 1, failed=("upper",))
    yield verdict(reflect(outside), reflect(v), 1, failed=("lower",))
    yield verdict((0, 1, 0), (0, 0, 0), 1, failed=("order",))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "FiveVerdict.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 13, 14, 30547,
        "032d40557c34688e33def2ad923f0fe891cfbddbfc244c5fe0132b87d718841f",
        1484, "0eb61e4b75394a6063b198fe57a5b6976be8a8742859ee3b9a5b04846bd1e934",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1048, 1575, 2782196,
        "7046889396c9dc269a005a092b8e8adf17f3ca215312281075f9e19ae35c7445",
        116268, "f5a316b80e64b7ae00df122cc7dd4496bb1558b8cd070702550f5aaa89a69811",
    )
    result = assemble(parent, stage())
    check_prefix(
        result, 1061, 1589, 2812743,
        "24adc128f4a497106268a9a2f2b7865ddab2a2ff6537753abc8e3bb05630acc9",
        117752, "5bc6f6a4b9530ea72d97d14ac8b4cf9ae532f8856b78e1289396901af2fc599a",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
