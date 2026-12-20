"""Replay the fixed-neighbor reduction at the step-three boundary."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-428-directions/replay.py"))
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = (
    "eCenters_change", "eCenters_sum", "eCenters_near", "eCenters_deficit",
    "eCenters_inside", "eCenters_branch", "eCenters_rows",
)
PUBLIC = ("compactDyadic_E_sign", "compactDyadic_E_centers")
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B = 2**106
S = 86538280975580460475508272153669
R, Q = F(3, 8*B), F(1, 32*B**3)


def flux(x, y):
    return (x*x+y*y)/4 + max(abs(x), abs(y))*(x-y)/2


def control(a, s, t, d, expected=None):
    a, s, t, d = map(F, (a, s, t, d))
    fields = a, s, t, d
    if not (s < t and min(map(abs, fields)) < F(5, 2) and max(map(abs, fields)) <= S
            and all(abs(x.numerator) < 10**32 and x.denominator < 10**32
                    and x.denominator.bit_count() == 1 for x in fields)):
        raise ValueError("Invalid fixed-neighbor control.")

    def update(b):
        return b - R*(flux(b, d)-flux(a, b))

    lo, hi = update(s), update(t)
    w = 2*(hi-lo)/R
    if expected is None:
        if hi-lo <= 64*Q:
            raise ValueError("Expected a separated control.")
    elif w != expected or w < -6 or hi-lo > 64*Q:
        raise ValueError("Unexpected deficit row.")
    return (
        f"let eCentersA : ℚ := {a}\n  let eCentersD : ℚ := {d}\n"
        f"  let eCentersS : ℚ := {s}\n  let eCentersT : ℚ := {t}\n"
        "  let eCentersH := fun b => H Paper.localFlux first428Step (eCentersA,b,eCentersD)\n"
        "  let eCentersGap := eCentersH eCentersT - eCentersH eCentersS\n"
        f"  decide (eCentersH eCentersS = {lo} ∧ eCentersH eCentersT = {hi} ∧\n"
        f"    2*eCentersGap/first428Step = {w} ∧\n"
        f"    decide (eCentersGap ≤ 64/2^323) = {str(expected is not None).lower()} ∧\n"
        f"    decide (0 < eCentersS ∨ eCentersT < 0) = {str(s > 0 or t < 0).lower()})",
        "true",
    )


def controls():
    eps = 128*Q/R
    if not (eps == F(32, 3*B**2) and eps*10**32 < F(1, 3) and 15*S == 16*B+11):
        raise ValueError("Incorrect step-three constants.")
    yield (
        "let eCentersEps := (128/2^323)/first428Step\n"
        f"  decide (first428Lower = {S} ∧ first428Step = {R} ∧\n"
        f"    eCentersEps = {eps} ∧ eCentersEps*10^32 < 1/3)",
        "true",
    )
    x = F(-19, 8)
    for i, k in ((1, 1), (1, 2), (1, 3), (1, 4), (2, 2)):
        w = i*(2*i+k-F(11, 3)+x)
        for a, d in ((x, k-S), (k-S, x)):
            yield control(a, S-i, S, d, w)
            yield control(-d, -S, i-S, -a, w)
    # An interior speed switch, constant outer speed and the first excluded deficit.
    for i, k in ((2, 1), (1, 0), (1, 5)):
        yield control(x, S-i, S, k-S)
        yield control(S-k, -S, i-S, -x)
    for s, t in ((-S, S), (-S, 0), (0, S), (-F(1, B), F(1, B))):
        yield control(0, s, t, -S)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "ECenters.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 9, 31, 35071,
        "59a72a6314860cbd128788715279845c135775feef56260a98b5c5f4a6ffd65d",
        1098, "1a4713fb865dfd396f427e82a881967e9c67ee4e099153eb2ba5e2db99089a7d",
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
        result, 1303, 2604, 4733192,
        "cd9be7d210734e2b1b74d9aae07e87b83140836bdcdecab5b97c9f905c31656b",
        146327, "af4036bc63b332c2f69371af61d363545878f79724f45b1bcefdf4a4bb84cc22",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "ECenters.lean", *parent) != suffix:
        raise ValueError("Inconsistent fixed-neighbor stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
