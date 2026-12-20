"""Replay the necessary arithmetic conditions for a spurious 428-bit drop."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-penultimate-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = (
    "crossRoundGrid", "crossRoundError", "crossRoundShift", "crossRoundBinade",
    "crossRoundStable", "crossRoundGap", "crossRoundSplit", "crossRoundSize",
    "crossRoundEndpoint",
)
PUBLIC = ("compactDyadic_cross_round",)
REPORTS = PARENT["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

R, LIMIT = F(3, 2**109), F(21, 50)
B, Q = F(2**106), F(1, 2**323)


def grid(x):
    return round(x / (2*Q)) * (2*Q)


def compact_trace(states, small, movement, error):
    a, b, d = map(F, states)
    compact = PARENT["CLASSIFICATION"]["compact"]
    if not all(compact(z, 32) and R*abs(z) <= LIMIT for z in (a, b, d)):
        raise ValueError("Expected compact states in the box.")
    h = FAMILY["update"](R, (a, b, d))
    c = b - h
    rn = ROUNDING["Trace"](428).rn
    right, left, diff, change, result = ROUNDING["update"](rn, R, (a, b, d))
    pre = b - change
    if (right, left, diff) != (FAMILY["flux"](b, d), FAMILY["flux"](a, b), c/R):
        raise ValueError("Expected exact faces and difference.")
    if (b % (4*Q) or c % Q or abs(c) >= B or (abs(c) <= B/2) != small
            or pre != (h if small else grid(h)) or pre-h != movement*Q or result-h != error*Q):
        raise ValueError("Unexpected compact rounding trace.")
    return (
        f"let u : Triple ℚ := ({a}, {b}, {d})\n"
        f"  let r : ℚ := {R}\n"
        "  let f := Paper.localFlux\n"
        "  let h := H f r u\n"
        "  let right := evalRounded 428 u.2.1 u.2.2 f\n"
        "  let left := evalRounded 428 u.1 u.2.1 f\n"
        "  let diff := RN 428 (right - left)\n"
        "  let c := u.2.1 - h\n"
        "  let change := RN 428 (r * diff)\n"
        "  let pre := u.2.1 - change\n"
        f"  decide (inBox r (21/50) u ∧ right = {right} ∧ left = {left} ∧ diff = {diff} ∧\n"
        f"    h = {h} ∧ c = {c} ∧ decide (|c| ≤ 2^105) = {str(small).lower()} ∧\n"
        f"    change = {change} ∧ pre = {pre} ∧ crossRoundGrid (1/2^322) h = {grid(h)} ∧\n"
        f"    HRounded 428 f r u = {result})",
        "true",
    )


def synthetic(sign, offset, restore):
    """Scalar ties only. Neither center is derived from a Rusanov stencil."""
    base = (3 if restore else 1)*B/4
    h = sign*(base + offset*Q)
    a, b = sign*base, sign*(base - 5*B/8)
    c, d = a-h, b-h
    if (a % (4*Q) or b % (4*Q) or h % (2*Q) != Q
            or not abs(c) <= B/2 < abs(d) < B or (B/2 < abs(h) < B) != restore):
        raise ValueError("Invalid synthetic tie.")
    rn = ROUNDING["Trace"](428).rn
    x, y = a-rn(c), b-rn(d)
    gap = sign*(1 if offset == 1 else -1)*Q
    if (x != h or y != grid(h) or x-y != gap or rn(x)-rn(y) != (0 if restore else gap)):
        raise ValueError("Unexpected synthetic split or final gap.")
    return (
        f"let h : ℚ := {h}\n"
        f"  let a : ℚ := {a}\n"
        f"  let b : ℚ := {b}\n"
        "  let c := a - h\n"
        "  let d := b - h\n"
        "  let x := a - RN 428 c\n"
        "  let y := b - RN 428 d\n"
        f"  decide (a - c = b - d ∧ c = {c} ∧ d = {d} ∧ |c| ≤ 2^105 ∧\n"
        f"    2^105 < |d| ∧ |d| < 2^106 ∧ x = {x} ∧ y = {y} ∧ x - y = {gap} ∧\n"
        f"    y = crossRoundGrid (1/2^322) h ∧ RN 428 x = {rn(x)} ∧ RN 428 y = {rn(y)} ∧\n"
        f"    RN 428 x - RN 428 y = {rn(x)-rn(y)})",
        "true",
    )


def boundary(sign, base, offset, rounded):
    x = sign*(base + offset*Q)
    trace = ROUNDING["Trace"](428)
    y = trace.rn(x)
    if y != sign*(base + rounded*Q):
        raise ValueError("Unexpected binade boundary rounding.")
    return (
        f"let x : ℚ := {x}\n"
        f"  decide (binaryExponent x = {trace.rows[x][0]} ∧ RN 428 x = {y} ∧\n"
        f"    crossRoundGrid (1/2^322) x = {grid(x)} ∧\n"
        f"    decide (|x| ≤ 2^105) = {str(abs(x) <= B/2).lower()} ∧\n"
        f"    decide (|x| < 2^106) = {str(abs(x) < B).lower()})",
        "true",
    )


def controls():
    s, x = LIMIT // R, F(10**32-1, B)
    for states, small, movement, error in (
        ((s, s, x), True, 0, -1),
        ((x, s, s), True, 0, 1),
        ((-s, s, x), False, -1, -1),
        ((x, s, -s), False, 1, 1),
        ((-s, s, -s), False, 0, 0),
    ):
        yield compact_trace(states, small, movement, error)
        yield compact_trace(tuple(-z for z in reversed(states)), small, -movement, -error)
    for sign in (1, -1):
        for offset in (1, 3):
            for restore in (True, False):
                yield synthetic(sign, offset, restore)
        for offset, rounded in ((-3, -3), (-1, -1), (0, 0), (1, 0), (3, 4)):
            yield boundary(sign, B/2, offset, rounded)
        for offset, rounded in ((-3, -4), (-1, 0), (0, 0), (1, 0), (2, 0), (3, 4), (6, 8)):
            yield boundary(sign, B, offset, rounded)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "CrossRound.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 10, 42, 60220,
        "d48a073ba27178413f18528e9e3ee85801a4e0ed75ff40ed1fe87db6052f8217",
        1283, "39adeb5236c06f3c37a8651fec48e5382912d2864ffbdc6157198b9938506b1b",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1132, 2088, 3732746,
        "6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3",
        126799, "d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1142, 2130, 3792966,
        "8fe2ec7ee3034f3421d99c21c0a4a83cf24d0b78accc76143bab5f11fc7f9d34",
        128082, "43743b97c3fc8d5a3b78da74d2e4a2092af6e170a8565e8eb986a32b2d53cb4d",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "CrossRound.lean", *parent) != suffix:
        raise ValueError("Inconsistent cross-round stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
