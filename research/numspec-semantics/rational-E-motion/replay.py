"""Replay the exact neighbor motion bounds at the step-three guard."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-428-directions/replay.py"))
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = (
    "eMotionBudget", "eMotionSplit", "eMotionInside", "eMotionTrial", "eMotionSmall",
    "eMotionNine", "eMotionDeficit", "eMotionExterior", "eMotionRight", "eMotionFar",
)
PUBLIC = ("compactDyadic_E_motion",)
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, S = 2**106, 86538280975580460475508272153669


def control(left, upper, i, k, K, x, y, expected, j=None):
    # The small neighbor starts at x and ends at y. The other has deficits k and K.
    if j is None:
        j = K if upper else k
    b = F(S-i if upper else S)
    z, w = F(k-S), F(K-S)
    x, y = F(x), F(y)

    def potential(t, on_left):
        square = t*t/2
        return (square if on_left else -square) + max(abs(t), b)*(t-b)

    small = potential(y, left) - potential(x, left)
    far = potential(w, not left) - potential(z, not left)
    states = (x, y, z, w)
    checks = (
        all(abs(t.numerator) < 10**32 and t.denominator < 10**32
            and t.denominator.bit_count() == 1 for t in states),
        max(map(abs, states)) <= S,
        x <= y and z <= w,
        1 <= i <= 2 and i <= j and 2*i+j <= 6,
        abs(y if upper else x) < F(5, 2) and (K if upper else k) == j,
        small + far <= 7,
    )
    failed = tuple(name for name, ok in zip(
        ("compact", "box", "order", "indices", "near", "budget"), checks, strict=True,
    ) if not ok)
    if failed != expected:
        raise ValueError(f"Unexpected motion conditions {failed} for {states}.")
    if not failed:
        X, n = B*x, B*(y-x)
        if not (X.denominator == n.denominator == 1 and 0 <= n <= 6
                and max(abs(x), abs(y)) <= 4 and i <= k <= K <= 8 and 2*i+k <= 6
                and (not left or K == k) and min(small, far) >= 0):
            raise ValueError("Unexpected motion outside the cover.")

    def triple(t, v):
        return f"({t}, eMotionB, {v})" if left else f"({v}, eMotionB, {t})"

    tags = ", ".join(str(ok).lower() for ok in checks)
    return (
        f"let eMotionI : ℕ := {i}\n"
        f"  let eMotionJ : ℕ := {j}\n"
        "  let eMotionS : ℚ := first428Lower\n"
        f"  let eMotionB := eMotionS{' - eMotionI' if upper else ''}\n"
        f"  let eMotionX : ℚ := {x}\n"
        f"  let eMotionY : ℚ := {y}\n"
        f"  let eMotionZ : ℚ := {z}\n"
        f"  let eMotionW : ℚ := {w}\n"
        "  let eMotionFields := [eMotionX, eMotionY, eMotionZ, eMotionW]\n"
        "  let eMotionH := H Paper.localFlux first428Step\n"
        f"  let eMotionU := eMotionH {triple('eMotionX', 'eMotionZ')}\n"
        f"  let eMotionM := eMotionH {triple('eMotionY', 'eMotionZ')}\n"
        f"  let eMotionV := eMotionH {triple('eMotionY', 'eMotionW')}\n"
        "  let eMotionTests := [eMotionFields.all (fun t => decide\n"
        "    (t.num.natAbs < 10^32 ∧ t.den < 10^32 ∧ t.den ∣ 2^106)),\n"
        "    eMotionFields.all (fun t => decide (|t| ≤ eMotionS)),\n"
        "    decide (eMotionX ≤ eMotionY ∧ eMotionZ ≤ eMotionW),\n"
        "    decide (1 ≤ eMotionI ∧ eMotionI ≤ 2 ∧ eMotionI ≤ eMotionJ ∧\n"
        "      2*eMotionI+eMotionJ ≤ 6),\n"
        f"    decide (|eMotion{'Y' if upper else 'X'}| < 5/2 ∧ "
        f"eMotion{'W' if upper else 'Z'} = (eMotionJ : ℚ)-eMotionS),\n"
        "    decide (2*(eMotionV-eMotionU)/first428Step ≤ 7)]\n"
        f"  decide (eMotionTests = [{tags}] ∧\n"
        f"    2*(eMotionM-eMotionU)/first428Step = {small} ∧\n"
        f"    2*(eMotionV-eMotionM)/first428Step = {far})",
        "true",
    )


def controls():
    over = ("budget",)
    for left in (True, False):
        for upper in (True, False):
            for i, j in ((1, 1), (1, 2), (1, 3), (1, 4), (2, 2)):
                yield control(left, upper, i, j, j, F(-3, B), F(3, B), ())
            x, y = (-F(7, B), 0) if upper else (0, F(7, B))
            yield control(left, upper, 2, 2, 2, x, y, over)
            yield control(left, upper, 1, 1, 2, 0, F(1, B), over if left else ())
        yield control(left, False, 1, 4, 9, 0, 0, over)
        yield control(left, True, 2, 1, 2, 0, 0, over)
    yield control(False, False, 1, 2, 4, 0, 0, ())
    yield control(False, False, 1, 1, 4, 0, 0, over)
    yield control(False, True, 1, 1, 4, 0, 0, ())
    yield control(True, False, 1, 1, 1, F(1, 3), F(1, 3), ("compact",))
    yield control(True, False, 1, 1, 1, F(5, 2), F(5, 2), ("near",))
    yield control(False, True, 1, 1, 1, 0, 0, ("near",), j=2)
    yield control(True, True, 1, 2, 1, 0, 0, ("order",))
    yield control(False, True, 2, 3, 3, 0, 0, ("indices",))
    yield control(False, False, 1, 1, 2*S+1, 0, 0, ("box", "budget"))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "EMotion.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 11, 41, 67239,
        "355c0357ae1b0f888f97befd4111b8831a81df4041bc800e80c72e93d7f897cd",
        1356, "3f3adaf2657ba77be2387c49e8f0a4997320a82d776327097845377cf86fc71d",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1294, 2573, 4698121,
        "ff1c1301880f62a68dfb1cc03d738f02a83a7502f9435f658bfc6810a343eaa6",
        145229, "cd67216883435257e76060b7dacfb96a18cd364ed82b88e00bd586573978f9e7",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1305, 2614, 4765360,
        "3287d54c87d7ff5acbd313c059faeec86eb5048b47112258dbbf6bd383681f9c",
        146585, "d937f45ee032bd2820c4a598a1db3a056181ad0ca5d313a4da4d37bc6ca027de",
    )
    if checked_stage(dict(globals(), replay=lambda: result), "EMotion.lean", *parent) != suffix:
        raise ValueError("Inconsistent motion stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
