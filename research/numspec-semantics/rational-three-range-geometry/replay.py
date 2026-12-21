"""Check exact step-three drops with fixed neighbors over the extended range."""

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

PRIVATE = tuple("threeRangeGeom_" + name for name in (
    "drop", "near", "speed", "inside", "bounds", "positive",
))
PUBLIC = tuple("compactDyadic_three_range_" + name for name in ("int", "sign", "centers"))
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

S, K = 86538280975580460475508272153669, 1027000
T, R, SMALL = S+K, F(3, 2**109), F(5, 4)


def flux(a, b):
    return (a*a+b*b)/4 + max(abs(a), abs(b))*(a-b)/2


def compact(z):
    return (abs(z.numerator) < 10**32 and z.denominator < 10**32
            and z.denominator.bit_count() == 1)


def control(fields, reflected, expected):
    a, s, t, d = map(F, fields)
    if reflected:
        a, s, t, d = -d, -t, -s, -a
    lo = s - R*(flux(s, d)-flux(a, s))
    hi = t - R*(flux(t, d)-flux(a, t))
    h, w = t-s, 2*(lo-hi)/R
    fits = list(map(compact, (a, s, t, d)))
    box = max(map(abs, (a, s, t, d))) <= T
    small = min(abs(a), abs(d)) < SMALL
    sign = box and s < t and small and hi < lo
    centers = sign and s > 0 and fits[0] and fits[1] and fits[3]
    drop, eligible, positive = expected
    if (w > 0, sign, centers) != (drop, eligible, positive and not reflected):
        raise ValueError(f"Unexpected premises for {fields} with reflection {reflected}.")
    same = s > 0 or t < 0
    branch = ((abs(a) < SMALL and d < -T+7*K and abs(d) <= s) or
              (abs(d) < SMALL and a < -T+7*K and abs(a) <= s))
    geometry = (S-K < s and h < 2*K and w < h*(5*K+5-3*h) and w < 3*K**2 and branch)
    if (sign and not same) or (centers and not geometry):
        raise ValueError("Unexpected sign or center geometry.")
    if centers and w != h*(2*(s+t)-a-d-2/R):
        raise ValueError("Unexpected center expansion.")

    def flag(value):
        return str(value).lower()

    return (
        f"let threeRangeGeomA : ℚ := {a}\n  let a := threeRangeGeomA\n"
        f"  let s : ℚ := {s}\n  let t : ℚ := {t}\n  let d : ℚ := {d}\n"
        f"  let K : ℚ := {K}\n  let S := (first428Lower : ℚ)\n  let T := S+K\n"
        "  let fits := fun (z : ℚ) => decide (z.num.natAbs < 10^32 ∧\n"
        "    z.den < 10^32 ∧ z.den = 2^z.den.log2)\n"
        "  let f := fun b => H Paper.localFlux first428Step (a,b,d)\n"
        "  let h := t-s\n  let W := 2*(f s-f t)/first428Step\n"
        "  let box := [a,s,t,d].all fun z => decide (|z| ≤ T)\n"
        "  let small := decide (|a| < 5/4 ∨ |d| < 5/4)\n"
        "  let sign := box && small && decide (s < t ∧ f t < f s)\n"
        "  let centers := sign && fits a && fits d && fits s && decide (0 < s)\n"
        f"  decide ([a,s,t,d].map fits = {flag(fits)} ∧ box = {flag(box)} ∧\n"
        f"    small = {flag(small)} ∧ sign = {flag(sign)} ∧ centers = {flag(centers)} ∧\n"
        f"    f s = {lo} ∧ f t = {hi} ∧ h = {h} ∧ W = {w} ∧\n"
        f"    decide (f t < f s) = {flag(drop)} ∧ decide (0 < s ∨ t < 0) = {flag(same)} ∧\n"
        f"    max |s| |a| = {max(abs(s), abs(a))} ∧ max |s| |d| = {max(abs(s), abs(d))} ∧\n"
        f"    max |t| |a| = {max(abs(t), abs(a))} ∧ max |t| |d| = {max(abs(t), abs(d))} ∧\n"
        "    decide (S-K < s ∧ h < 2*K ∧ W < h*(5*K+5-3*h) ∧ W < 3*K^2 ∧\n"
        "      ((|a| < 5/4 ∧ d < -T+7*K ∧ |d| ≤ s) ∨\n"
        f"       (|d| < 5/4 ∧ a < -T+7*K ∧ |a| ≤ s))) = {flag(geometry)})",
        "true",
    )


def controls():
    if 2/R != 5*S-F(11, 3) or 9*K**2 >= T:
        raise ValueError("Unexpected scale or range.")
    yield (
        f"let threeRangeGeomK : ℚ := {K}\n"
        "  let S := (first428Lower : ℚ)\n  let T := S+threeRangeGeomK\n"
        f"  decide (S = {S} ∧ T = {T} ∧ first428Step = {R} ∧\n"
        "    2/first428Step = 5*S-11/3 ∧ 9*threeRangeGeomK^2 < T)",
        "true",
    )
    # Flags describe the drop, sign premises and positive center premises before reflection.
    actual = True, True, True
    excluded = True, False, False
    sign_only = True, True, False
    no_drop = False, False, False
    # Upper center, separation, small field, excess of the other magnitude over s.
    for t, h, x, excess, flags in (
        (S+1, 1, 0, 0, actual),
        (T, 1, 0, 0, actual),
        (T, 3, F(19, 16), -1, actual),
        (T, 3, F(19, 16), 0, actual),
        (T, 3, F(19, 16), 1, no_drop),
        (T, 3, F(19, 16), F(1, 2**110), sign_only),
        (T, 3, SMALL, 0, excluded),
        (T, 3, -SMALL, 0, excluded),
        (T, 3, F(21, 16), 0, excluded),
        (S+1, 4, 0, 0, no_drop),
        (T, 1711668, -1, 0, actual),
        (T, 1711669, -1, 0, no_drop),
        (S+F(1, 2), F(1, 2), 0, 0, actual),
        (T, F(1, 2), 0, 0, sign_only),
        (T+1, 1, 0, 0, excluded),
    ):
        s = t-h
        y = -s-excess
        for a, d in ((x, y), (y, x)):
            for reflected in (False, True):
                yield control((a, s, t, d), reflected, flags)
    yield control((0, -T, T, -T), False, no_drop)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "ThreeRangeGeometry.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 9, 62, 110680,
        "f9b15d1bbca889ad8074dab74e4fa164c61c46ed6a3c22e5a23ec0a615e114ff",
        1308, "d61200467427c65c8a4a17cc828153b3509db97abf96a22fd3c76e32519bbd32",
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
        result, 1495, 3555, 6994325,
        "cdd00790175bdf0eeb933824a7051000e1a468003c06c6fe3d2bb8585aa711ed",
        172603, "51a8e8411375562867b6cf8472e3ffaaee8dc49ed9fd23d60771758a52429339",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "ThreeRangeGeometry.lean", *parent) != suffix:
        raise ValueError("Inconsistent step-three geometry stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
