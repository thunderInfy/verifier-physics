"""Replay the first simultaneous compact dyadic disagreement for local Rusanov."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
GRID = run_path(str(HERE.parent / "rational-guard-grid/replay.py"))
assemble = GRID["assemble"]
verify = GRID["verify"]
check_inventory = GRID["check_inventory"]
check_prefix = GRID["check_prefix"]

PRIVATE = (
    "firstCompact_neg", "firstCompact_binade", "firstCompact_nonneg", "firstCompact_mono",
    "firstCompact_bound", "firstCompactX", "firstCompact_le", "firstCompactF",
    "firstCompact_reflect", "firstCompact_exact", "firstCompact_cases", "firstCompact_row",
    "firstCompact_order", "firstCompact_mul", "firstCompact_fluxBound", "firstCompactChange",
    "firstCompactU", "firstCompact_small", "firstCompact_corner", "firstCompact_positive",
    "firstCompact_reverse", "firstCompact_update", "firstCompact_grid", "firstCompact_safe",
    "firstCompactWitness",
)
PUBLIC = (
    "compactDyadic_first_hit",
    "compactDyadic_before_first_false",
    "compactDyadic_first_disagreement_iff",
)
REPORTS = GRID["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

X, STEP, UNIT = F(1, 2**106), F(1, 2**109), F(1, 2**215)


def control(p, c, k, lower, upper, orders, failed=(), *, left_drop=False):
    r = k*STEP
    u, v = (tuple(i*X for i in z) for z in (lower, upper))
    if not GRID["PARENT"]["compact"](r, 33):
        raise ValueError("Expected a compact dyadic step.")
    # Include the inherited guard, exact and rounded update and verdict comparisons.
    checks, result = GRID["PARENT"]["control"](p, c, r, u, v, orders, failed)
    products = [r*abs(x) for x in u+v]
    if products != [k*abs(i)*UNIT for i in lower+upper]:
        raise ValueError("Unexpected box products.")
    rn = GRID["ROUNDING"]["Trace"](p).rn
    traces = [GRID["ROUNDING"]["update"](rn, r, z) for z in (u, v)]
    if (traces[0][1] > traces[1][1]) != left_drop:
        raise ValueError(f"Unexpected left interface order at {p} bits.")

    def values(xs):
        return "[" + ", ".join(map(str, xs)) + "]"

    # Compare the two interfaces, difference, change and output in physical units.
    return (
        f"let p := {p}\n  let r : ℚ := {r}\n"
        f"  let u : Triple ℚ := ({', '.join(map(str, u))})\n"
        f"  let v : Triple ℚ := ({', '.join(map(str, v))})\n"
        "  let trace := fun (a,b,d) =>\n"
        "    let right := evalRounded p b d Paper.localFlux\n"
        "    let left := evalRounded p a b Paper.localFlux\n"
        "    let gap := RN p (right - left)\n"
        "    let change := RN p (r * gap)\n"
        "    [right, left, gap, change, RN p (b - change)]\n"
        "  let products := [u.1, u.2.1, u.2.2, v.1, v.2.1, v.2.2].map fun x => r * |x|\n"
        f"  decide (products = {values(products)}) &&\n"
        f"  decide (trace u = {values(traces[0])} ∧ trace v = {values(traces[1])}) &&\n"
        "  (" + checks.replace("\n", "\n  ") + ")",
        result,
    )


def controls():
    lo, hi = (-4, -3, -3), (-3, -3, -3)
    for c, failed in ((4*UNIT - UNIT**2, ("lower",)), (4*UNIT, ()), (4*UNIT + UNIT**2, ())):
        yield control(1, c, 1, lo, hi, (-1, 1), failed, left_drop=True)

    # One-bit corners and a nonzero box with a rounded tie.
    c = 3*UNIT
    yield control(1, c, 1, (2, 3, 3), (3, 3, 3), (-1, -1))
    yield control(1, c, 1, hi, (-3, -3, -2), (-1, -1))
    yield control(1, c, 1, (-2, 2, 1), (-1, 2, 1), (-1, 0), left_drop=True)
    yield control(2, c, 1, (-2, 3, 0), (-1, 3, 0), (-1, 0), left_drop=True)
    yield control(3, c, 1, (-3, 3, 0), (-2, 3, 0), (-1, 0), left_drop=True)

    # Compare zero centers, larger steps and both sides of the inherited precision bound.
    for p in (1, 2, 3, 4, 5, 53, 213, 214, 512):
        yield control(p, c, 1, (-3, 0, 0), (0, 0, 3), (-1, -1))
    for k in (2, 3):
        yield control(1, c, k, (-1, -1, -1), (1, 1, 1), (-1, -1))
    for p in (4, 5, 214, 512):
        yield control(p, c, 1, (-3, 3, 0), (-2, 3, 0), (-1, -1 if p == 512 else 0))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "FirstCompact.lean").read_text(encoding="utf-8")
    suffix = GRID["FAMILY"]["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 28, 23, 87295,
        "f4de95862ed8c42da19554ee89227e94a4cce22fd10ba4a496192b448b6bfd87",
        3195, "ddba32277782cc8301981874bff26efac26172b7226bd36bc8db81682d738b47",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = GRID["replay"]()
    check_prefix(
        parent, 981, 1346, 2356831,
        "1bc96d6f409a945c8e921c6fcc08b06f8fc4731fc6fe76c97f3912df35879db0",
        108162, "8bb4711d5906bbcb83d7f7d010c2239e3d490f51ffe05e7edfa6209bc3ed36e0",
    )
    result = assemble(parent, stage())
    check_prefix(
        result, 1009, 1369, 2444126,
        "6f8efd644806c4de0cae2e02df8fa3682f25dfc5b5f1b65fb7d455ae5b10de76",
        111357, "b4fd7b5219dfff9ec7d104e08502ed5849a9dbfdbb56bdd00246c57293b066f4",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=2400)
