"""Replay compact dyadic guard invariance and the two step domains."""

from fractions import Fraction as F
from math import floor
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-state-classification/replay.py"))
SHARP = PARENT["SHARP"]
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
verify = PARENT["verify"]

PRIVATE = ("guardGrid_scaled", "guardGrid_floor", "guardGrid_zero")
PUBLIC = (
    "compactGuardNext",
    "compactStateLimit",
    "compactDyadic_guard_product",
    "compactDyadic_inBox_iff",
    "compactDyadic_guard_verdicts",
    "compactDyadic_below_grid_false",
    "compactDyadic_guard_unit",
    "compactStateLimit_lt_next",
    "compactDyadic_verdict_to_grid_iff",
    "compactDyadic_step_domains",
)
REPORTS = SHARP["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

N, T = 10**32, 2**215
C = F(N, 3*N - 2)
D = F(floor(T*C) + 1, T)
MID = (C+D)/2


def control(p, c, r, u, v, orders, failed=(), *, compact=True):
    # Reuse the Fraction oracle for all guards, both updates and both verdicts.
    if PARENT["compact"](r, 33) != compact:
        raise ValueError("Unexpected step domain.")
    if compact and any((T*r*abs(x)).denominator != 1 for x in u+v):
        raise ValueError("Box product off the compact grid.")
    expr, result = PARENT["control"](p, c, r, u, v, orders, failed)
    k = floor(T*c)
    nested = expr.replace("\n", "\n  ")
    return (
        f"let b : ℚ := {c}\n"
        f"  decide (⌊2^215 * b⌋ = {k} ∧ compactGuardNext b = {F(k+1,T)} ∧\n"
        f"    compactStateLimit = {C}) &&\n"
        f"  ({nested})",
        result,
    )


def controls():
    unit = F(1, T)
    below = unit - unit**2
    if not (C < MID < D and floor(T*C) == floor(T*MID) == floor(T*D)-1):
        raise ValueError("Unexpected grid cell at the state limit.")

    # Only the upper box changes at the first positive grid point.
    zero = (0, 0, 0)
    v = (F(1, 2**106), 0, 0)
    r = F(1, 2**109)
    for c, failed in ((-unit, ("lower", "upper")), (F(0), ("upper",)),
                      (below, ("upper",)), (unit, ())):
        yield control(214, c, r, zero, v, (-1, -1), failed)
    yield control(1, below, r, zero, zero, (0, 0))

    # Negative bounds in one cell with a signed step that passes both boxes.
    for c in (-unit, -unit/2):
        yield control(1, c, F(-1), (1, 1, 1), (1, 1, 1), (0, 0), ("step",))

    # Equal floors preserve a failed guard even when both updates strictly drop.
    for c in (C, MID):
        yield control(214, c, F(1), (0, -2, 0), zero, (1, 1), ("lower",))

    x = F(9*2**103 - 1)
    for c in (C, MID, D):
        yield control(1, c, F(1, 4), (-1, 1, F(1, 2)), (-F(1, 2), 1, F(1, 2)), (-1, 1))
        for p in (213, 214):
            yield control(p, c, r, (-x, x, 3), (1-x, x, 3), (-1, 1 if p == 213 else 0))

    # One unrestricted step crosses a guard strictly inside the same grid cell.
    s, t = F(N-1, 2), F(N, 2)
    step = (C + (MID-C)/T)/t
    for c, failed in ((C, ("upper",)), (MID, ())):
        yield control(214, c, step, (-s, s, -s), (-s, t, -s), (1, 0), failed, compact=False)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "GuardGrid.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 13, 20, 37966,
        "cefe1c809c2e60d2994f8a09f8cf055827fea7790fb256abca8f636d9d00e206",
        1423, "fb50490cf05f9ab1a74a78e2059db5f07fe57effb212b4fded8b282336266e2c",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 968, 1326, 2318865,
        "8c8482c64b01f2ab18fd71c71e105becca37f1ae39591e073558a079ffac1603",
        106739, "a11b49fb5c5438256eecaf547ea741a8fde4504a2260b151845795436aaf484e",
    )
    result = assemble(parent, stage())
    check_prefix(
        result, 981, 1346, 2356831,
        "1bc96d6f409a945c8e921c6fcc08b06f8fc4731fc6fe76c97f3912df35879db0",
        108162, "8bb4711d5906bbcb83d7f7d010c2239e3d490f51ffe05e7edfa6209bc3ed36e0",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
