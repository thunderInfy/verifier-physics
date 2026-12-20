"""Replay the high-magnitude order lemma for final rounding at 429 bits."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-compact-miss/replay.py"))
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = (
    "highGeom_outer", "highGeom_secant", "highGeom_center", "highGeom_threshold",
    "highGeom_lower", "highGeom_left", "highGeom_positive", "highGeom_reflect",
)
PUBLIC = ("compactDyadic_high_order",)
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, M, STEP = 2**106, 10**32 - 1, F(3, 2**109)


def reflect(w):
    return tuple(-x for x in reversed(w))


def triple(w):
    return "(" + ", ".join(map(str, w)) + ")"


def comparison(r, u, v, expected):
    h, j = (FAMILY["update"](r, w) for w in (u, v))
    rn = ROUNDING["Trace"](429).rn
    x, y = rn(h), rn(j)

    def compact(w):
        return all(PARENT["CLASSIFICATION"]["compact"](q, 32) for q in w)

    def exceptional(w, z):
        return abs(z) >= B and min(abs(w[0]), abs(w[2])) < 2

    flags = (
        r == STEP, compact(u), compact(v), all(a <= b for a, b in zip(u, v, strict=True)),
        x == y, exceptional(u, h), exceptional(v, j), h <= j,
    )
    if flags != expected or (all(flags[:5]) and any(flags[5:7]) and h > j):
        raise ValueError(f"Unexpected comparison for {u}, {v} at {r}.")
    return (
        f"let r : ℚ := {r}\n  let u : Triple ℚ := {triple(u)}\n"
        f"  let v : Triple ℚ := {triple(v)}\n"
        "  let compact := fun w : Triple ℚ => [w.1, w.2.1, w.2.2].all fun q =>\n"
        "    decide (q.num.natAbs < 10^32 ∧ q.den < 10^32 ∧ q.den = 2^q.den.log2)\n"
        "  let high := fun (w : Triple ℚ) (z : ℚ) =>\n"
        "    decide (2^106 ≤ |z| ∧ (|w.1| < 2 ∨ |w.2.2| < 2))\n"
        "  let h := H Paper.localFlux r u\n  let j := H Paper.localFlux r v\n"
        "  let x := RN 429 h\n  let y := RN 429 j\n"
        f"  decide (h = {h} ∧ j = {j} ∧ x = {x} ∧ y = {y}) &&\n"
        "  decide ([decide (r = 3/2^109), compact u, compact v, decide (ordered u v),\n"
        f"    decide (x = y), high u h, high v j, decide (h ≤ j)] = {str(list(flags)).lower()})",
        "true",
    )


def controls():
    edge = (M, M, -F(1, B))
    h = FAMILY["update"](STEP, tuple(map(F, edge)))
    if not (h > B and ROUNDING["Trace"](429).rn(h) != h):
        raise ValueError("Expected an inexact high update.")

    # Each row specifies the failed checks in the positive orientation.
    # Reflecting the pair swaps the endpoints and preserves both orders.
    eps = F(1, 2**340)
    rows = (
        (STEP, edge, edge, ()),
        (STEP, (M, M-1, 0), (M, M, 0), ("tie",)),
        (STEP, (M, M, 1), (M, M, 2), ("tie", "high_v")),
        (STEP, (M, M, -2), (M, M, -1), ("tie", "high_u")),
        (STEP, (M, M, 1), (M, M, 0), ("order", "tie", "conclusion")),
        (STEP, (1-M, M-1, 1-M), (1-M, M, 1-M), ("tie", "high_u", "high_v", "conclusion")),
        (STEP, (2, M, M), (2, M, M), ("high_u", "high_v")),
        (STEP, (1, M, M), (1, M, M), ("high_u", "high_v")),
        (STEP, (B, B, B), (B, B, B), ("high_u", "high_v")),
        (STEP, (B-1,)*3, (B+1,)*3, ("tie", "high_u", "high_v")),
        (F(0), (M, M, 1), (M, M, 2), ("step", "high_v")),
        # Off-domain probes give unequal exact values with a one-sided high tie.
        (STEP, (M, M, 2-eps), (M, M, 2), ("compact_u", "high_v")),
        (STEP, (M, M, -2), (M, M, -2+eps), ("compact_v", "high_u")),
    )
    checks = ("step", "compact_u", "compact_v", "order", "tie", "high_u", "high_v", "conclusion")
    for r, a, b, failed in rows:
        u, v = tuple(map(F, a)), tuple(map(F, b))
        flags = tuple(k not in failed for k in checks)
        if not set(failed) <= set(checks):
            raise ValueError("Unknown comparison check.")
        if u != v and r == STEP and flags[4] and FAMILY["update"](r, u) >= FAMILY["update"](r, v):
            raise ValueError("Expected a strict increase inside the rounding cell.")
        yield comparison(r, u, v, flags)
        step, cu, cv, order, tie, hu, hv, result = flags
        yield comparison(r, reflect(v), reflect(u), (step, cv, cu, order, tie, hv, hu, result))

    # Straddle the power of two by half of the spacing on each side.
    trace = ROUNDING["Trace"](429)
    for sign in (1, -1):
        for z, target in (
            (F(3*B, 4), F(3*B, 4)), (F(B), B),
            (B-F(1, 2**324), B), (B+F(1, 2**323), B),
        ):
            if trace.rn(sign*z) != sign*target:
                raise ValueError("Unexpected tie at the binade boundary.")
    yield trace.comparison()


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "HighGeometry.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 9, 27, 45264,
        "f2bc693b5d645b041ff8eaa150c3c9b7d04005d49819f28a1f091b162d6d7b70",
        1100, "000ae8287e8d5e2c52b9267ba956ce9d4e8374408cdd781ee61ec2dca58a23fc",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1010, 1474, 2613118,
        "0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5",
        111642, "b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38",
    )
    result = assemble(parent, stage())
    check_prefix(
        result, 1019, 1501, 2658382,
        "87f1f442ee8837516eefd9685973ef634f642e4b6f311fca6a89bab67934ef7d",
        112742, "73119a2062dd6d88970081469b129fcca2dded44fbce30ffbdde0ec05f6fdc79",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
