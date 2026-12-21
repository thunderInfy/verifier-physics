"""Replay the fixed-neighbor step-three geometry with a signed gap allowance."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
_loader = runpy.run_path
PARENT = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
if runpy.run_path is not _loader:
    raise ValueError("Parent load changed the replay loader.")
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("three427Geom_" + name for name in (
    "gap", "near", "speed", "int", "inside", "pos",
))
PUBLIC = ("compactDyadic_three427_sign", "compactDyadic_three427_centers")
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

S, K = 86538280975580460475508272153669, 1027000
T = S+K
R, LIMIT, SMALL = F(3, 2**109), F(64, 2**323), F(5, 2)
EPS = 2*LIMIT/R


def flux(a, b):
    return (a*a+b*b)/4 + max(abs(a), abs(b))*(a-b)/2


def compact(x):
    return (abs(x.numerator) < 10**32 and x.denominator < 10**32
            and x.denominator.bit_count() == 1)


def samples():
    # Labels describe the positive orientation. Reflection keeps only the sign premise.
    root, far = F(-7, 3), 8-S
    yield "below", -F(19, 8), S, S+1, far, "both", -R/48
    yield "zero", root, S, S+1, far, "sign", 0
    yield "half", root+EPS/2, S, S+1, far, "sign", LIMIT/2
    yield "limit", root+EPS, S, S+1, far, "sign", LIMIT
    yield "above", root+2*EPS, S, S+1, far, "none", 2*LIMIT
    yield "tie", F(3, 2), S, S+2, -S, "both", None
    yield "strict", -2, S, S+2, 1-S, "both", None
    yield "cap", -2, T-5*K//6, T, 5*K//6-T, "both", None
    yield "outside", -2, T-1, T+1, 1-T, "none", None
    yield "cutoff", -SMALL, S, S+2, -S, "none", None
    yield "switch", 2, S, S+2, -S-1, "none", None
    yield "upper", 2, S, S+2, -S-2, "none", None
    yield "cross", 2, -S, S, -S, "none", None
    yield "touch", 2, 0, S, -S, "none", None
    yield "equal", 2, S, S, -S, "none", 0


def control(name, fields, reflected, label, target):
    a, s, t, d = fields = tuple(map(F, fields))
    lo = s - R*(flux(s, d)-flux(a, s))
    hi = t - R*(flux(t, d)-flux(a, t))
    gap = hi-lo
    w = 2*(LIMIT-gap)/R
    fits = list(map(compact, fields))
    box = max(map(abs, fields)) <= T
    small = min(map(abs, fields)) < SMALL
    sign = fits[1] and fits[2] and box and s < t and small and gap <= LIMIT
    centers = sign and all(fits) and s > 0
    if (sign, centers) != (label != "none", label == "both" and not reflected):
        raise ValueError(f"Unexpected hypotheses for {name}.")
    if target is not None and gap != target:
        raise ValueError(f"Unexpected exact gap for {name}.")
    same = s > 0 or t < 0
    left = abs(a) < SMALL and d < -T+7*K and abs(d) <= s
    right = abs(d) < SMALL and a < -T+7*K and abs(a) <= s
    geometry = S-K < s and 0 <= w < 3*K*K and (left or right)
    if (sign and not same) or (centers and not geometry):
        raise ValueError(f"Unexpected geometry for {name}.")

    return (
        f"let three427Geom_{name} : ℚ := {a}\n"
        f"  let a := three427Geom_{name}\n"
        f"  let s : ℚ := {s}\n  let t : ℚ := {t}\n  let d : ℚ := {d}\n"
        "  let k : ℚ := 1027000\n  let top := (first428Lower : ℚ)+k\n"
        "  let fields := [a,s,t,d]\n"
        "  let fits := fun (z : ℚ) => decide (z.num.natAbs < 10^32 ∧\n"
        "    z.den < 10^32 ∧ z.den = 2^z.den.log2)\n"
        "  let box := fields.all fun z => decide (|z| ≤ top)\n"
        "  let small := fields.any fun z => decide (|z| < 5/2)\n"
        "  let h := fun b => H Paper.localFlux first428Step (a,b,d)\n"
        "  let gap := h t - h s\n"
        "  let w := 2*(h s - h t + 64/2^323)/first428Step\n"
        "  let sign := fits s && fits t && box && small && decide (s < t ∧ gap ≤ 64/2^323)\n"
        "  let centers := sign && fits a && fits d && decide (0 < s)\n"
        "  let side := fun (x y : ℚ) => decide (|x| < 5/2 ∧ y < -top+7*k ∧ |y| ≤ s)\n"
        f"  decide (fields.map fits = {str(fits).lower()} ∧ box = {str(box).lower()} ∧\n"
        f"    small = {str(small).lower()} ∧ decide (s < t) = {str(s < t).lower()} ∧\n"
        f"    h s = {lo} ∧ h t = {hi} ∧ gap = {gap} ∧ w = {w} ∧\n"
        f"    decide (gap ≤ 64/2^323) = {str(gap <= LIMIT).lower()} ∧\n"
        f"    sign = {str(sign).lower()} ∧ centers = {str(centers).lower()} ∧\n"
        f"    decide (0 < s ∨ t < 0) = {str(same).lower()} ∧\n"
        f"    side a d = {str(left).lower()} ∧ side d a = {str(right).lower()} ∧\n"
        "    (decide ((first428Lower : ℚ)-k < s ∧ 0 ≤ w ∧ w < 3*k^2) &&\n"
        f"      (side a d || side d a)) = {str(geometry).lower()})",
        "true",
    )


def controls():
    if 5*S-2/R != F(11, 3) or EPS*10**32 >= F(1, 3):
        raise ValueError("Unexpected step-three constants.")
    yield (
        f"let three427Geom_top := (first428Lower : ℚ)+1027000\n"
        f"  decide (three427Geom_top = {T} ∧ first428Step = {R} ∧\n"
        "    5*(first428Lower : ℚ)-2/first428Step = 11/3 ∧\n"
        f"    (128/2^323)/first428Step = {EPS} ∧ ({EPS} : ℚ)*10^32 < 1/3)",
        "true",
    )
    for name, x, s, t, y, label, target in samples():
        for a, d in ((x, y), (y, x)):
            yield control(name, (a, s, t, d), False, label, target)
            yield control(name, (-d, -t, -s, -a), True, label, target)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Three427Geometry.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 8, 61, 120390,
        "6a28599d538a9d12ae9f5e33d7dff350c92faa5a185574971e28419321a282d2",
        1172, "22df400fb745dc9557a4971c39420987486ed5ed4609ec1eb8e457930039d607",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    loader = runpy.run_path
    parent = PARENT["replay"]()
    if runpy.run_path is not loader:
        raise ValueError("Parent replay changed the replay loader.")
    check_prefix(
        parent, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1494, 3554, 7004035,
        "f716d8fc2ecad3a62fa57d677dc6c3885af3bfdc5f58978646ac29d3bde9ab71",
        172467, "65ef4686c86f016d90bea642bee25e59de53cbc9d5ed9b73ab72583c3379db18",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Three427Geometry.lean", *parent) != suffix:
        raise ValueError("Inconsistent step-three geometry stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
