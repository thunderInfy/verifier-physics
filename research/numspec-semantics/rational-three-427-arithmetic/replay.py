"""Check 427-bit arithmetic and reflection in the enlarged step-three box."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
ROUNDING = PARENT["ROUNDING"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = ("three427ArithFlux", "three427ArithRadius")
PUBLIC = ("compactDyadic_three427_faces", "compactDyadic_three427_arith",
          "compactDyadic_three427_reflect")
REPORTS = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, S = 2**106, 86538280975580460475508272153669
T = S + 1027000
R, Q = F(3, 2**109), F(1, 2**323)
X = -54086425609737787797192670096048


def reflect(z):
    return tuple(-x for x in reversed(z))


def trace(z, correction=0, final=0, *, compact=True, inside=True):
    a, b, d = z = tuple(map(F, z))
    fits = CLASSIFICATION["compact"]
    if not fits(R, 33) or all(fits(x, 32) for x in z) != compact:
        raise ValueError("Unexpected compactness.")
    if (max(map(abs, z)) <= T) != inside:
        raise ValueError("Unexpected box membership.")
    near = min(abs(a), abs(d)) < F(5, 4)
    small = min(map(abs, z)) < F(5, 2)
    coarse = all((x*2**104).denominator == 1 for x in z)

    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    diff = right-left
    exact = FAMILY["update"](R, z)
    rn = ROUNDING["Trace"](427).rn
    x, y, delta, change, out = ROUNDING["update"](rn, R, z)
    error = out-exact
    if not (x == right and y == left and delta == diff and change-R*diff == correction*Q
            and out-(b-change) == final*Q and error == (final-correction)*Q):
        raise ValueError(f"Unexpected signed trace for {z}.")
    if ROUNDING["update"](rn, R, reflect(z)) != (y, x, -delta, -change, -out):
        raise ValueError("Unexpected reflected trace.")
    if compact and inside and (abs(error) > 32*Q or (error and (not small or coarse))):
        raise ValueError("Unexpected in-scope rounding.")
    if not compact and not small and not error:
        raise ValueError("Expected a change outside compactness.")

    return (
        f"let three427ArithZ : Triple ℚ := ({a}, {b}, {d})\n"
        "  let z := three427ArithZ\n"
        "  let r := first428Step\n"
        "  let fits := fun (n : ℕ) (v : ℚ) => decide\n"
        "    (v.num.natAbs < n ∧ v.den < n ∧ v.den = 2^v.den.log2)\n"
        "  let fields := [z.1, z.2.1, z.2.2]\n"
        "  let f := Paper.localFlux\n"
        "  let x := evalRounded 427 z.2.1 z.2.2 f\n"
        "  let y := evalRounded 427 z.1 z.2.1 f\n"
        "  let delta := RN 427 (x-y)\n"
        "  let change := RN 427 (r*delta)\n"
        "  let h := H f r z\n"
        "  let t := HRounded 427 f r z\n"
        "  let small := decide (|z.1| < 5/2 ∨ |z.2.1| < 5/2 ∨ |z.2.2| < 5/2)\n"
        "  let coarse := fields.all (fun v => decide ((v * 2^104).den = 1))\n"
        "  fits (10^33) r &&\n"
        f"  decide (fields.all (fits (10^32)) = {str(compact).lower()} ∧\n"
        "    decide (inBox r (r*((first428Lower : ℚ)+1027000)) z) = "
        f"{str(inside).lower()} ∧\n"
        f"    decide (|z.1| < 5/4 ∨ |z.2.2| < 5/4) = {str(near).lower()} ∧\n"
        f"    small = {str(small).lower()} ∧ coarse = {str(coarse).lower()}) &&\n"
        f"  decide (eval z.2.1 z.2.2 f = {right} ∧ eval z.1 z.2.1 f = {left} ∧\n"
        f"    x = {right} ∧ y = {left} ∧ delta = {diff}) &&\n"
        f"  decide (r*delta = {R*diff} ∧ change = {change} ∧\n"
        f"    change - r*delta = {correction*Q} ∧ t - (z.2.1-change) = {final*Q} ∧\n"
        f"    h = {exact} ∧ t = {out} ∧ t-h = {error} ∧ |t-h| ≤ 32/2^323 ∧\n"
        "    HRounded 427 f r (-z.2.2,-z.2.1,-z.1) = -t)",
        "true",
    )


def signed(z, correction=0, final=0, *, inside=True):
    yield trace(z, correction, final, inside=inside)
    yield trace(reflect(z), -correction, -final, inside=inside)


def pair(u, v, gap, lo, hi, *, compact=True):
    for a, b, m, n in ((u, v, lo, hi), (reflect(v), reflect(u), -hi, -lo)):
        a, b = tuple(map(F, a)), tuple(map(F, b))
        yield trace(a, -m, compact=compact)
        yield trace(b, -n, compact=compact)
        if not all(x <= y for x, y in zip(a, b, strict=True)) or a == b:
            raise ValueError("Unexpected endpoint order.")
        h, k = (FAMILY["update"](R, z) for z in (a, b))
        rn = ROUNDING["Trace"](427).rn
        x, y = (ROUNDING["update"](rn, R, z)[-1] for z in (a, b))
        if (k-h, x-h, y-k, y-x) != (gap*Q, m*Q, n*Q, (gap+n-m)*Q):
            raise ValueError("Unexpected signed gap.")
        yield (
            f"let three427ArithGap : ℚ := {gap}\n"
            f"  let u : Triple ℚ := {PARENT['EXTENSION']['triple'](a)}\n"
            f"  let v : Triple ℚ := {PARENT['EXTENSION']['triple'](b)}\n"
            "  let h := H Paper.localFlux first428Step\n"
            "  let t := HRounded 427 Paper.localFlux first428Step\n"
            "  decide (ordered u v ∧ ¬ordered v u ∧ (h v - h u)*2^323 = three427ArithGap ∧\n"
            f"    (t u - h u)*2^323 = {m} ∧ (t v - h v)*2^323 = {n} ∧\n"
            f"    (t v - t u)*2^323 = {gap+n-m})",
            "true",
        )


def controls():
    if not (15*T == 16*B+15405011 and R*T < F(1, 2) and 3*T*T < 2*2**213
            and 7*T*T+4*T+4 < 4*2**213 and 2*T*T < 2**214):
        raise ValueError("Unexpected radius or bit budget.")
    yield (
        "let three427ArithT := (first428Lower : ℚ) + 1027000\n"
        "  let t := three427ArithT\n"
        f"  decide (t = {T} ∧ 15*t = 16*2^106+15405011 ∧ first428Step = {R} ∧\n"
        f"    first428Step*t = {R*T} ∧ first428Step*t < 1/2 ∧\n"
        "    3*t^2/2 < 2^213 ∧ (7*t^2+4*t+4)/4 < 2^213 ∧ 2*t^2 < 2^214)",
        "true",
    )
    e = F(1, B)
    for i, j, root in ((2, 3, F(-3, 2)), (2, 4, -3), (1, 3, 2), (1, 5, -2)):
        # The one-unit shifts are artificial. Four units preserve compactness.
        for offset in (-4, -1, 0, 1, 4):
            x = root+offset*e
            artificial = abs(offset) == 1
            error = -int(artificial)
            yield from pair((i-S, S-i, x), (j-S, S+3-i, x), 18*B*offset,
                            error, error, compact=not artificial)
    yield from pair((F(X, B), S, 1-S), (F(X+5, B), S+1, 1-S), -85, 0, 1)
    for t in (S+2, T):
        yield from signed((t, t, e), final=-1)
        yield from signed((e, t, -t), correction=-1)
        yield from signed((-t, t, e), correction=1)
    for x in (F(5, 4)-2*e, F(5, 4)):
        yield from signed((x, e, -T))
    for x in (F(5, 2)-4*e, F(5, 2), T):
        yield from signed((-T, T, x))
    yield from signed((T+1, T+1, e), final=-1, inside=False)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Three427Arithmetic.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 5, 151, 337045,
        "a4eb9c399415c4a7e075140c4c2549ddcedd3d962292658d59f457ac6094da5e",
        1288, "0b4d52fbd374fcadded495548d120a7e12fbca0fd00e28731d350695565d2712",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    loader = runpy.run_path
    parent = PARENT["replay"]()
    if runpy.run_path is not loader:
        raise ValueError("Parent replay did not restore the loader.")
    check_prefix(
        parent, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1491, 3644, 7220690,
        "72e47434a530d5efcc9130138b8c4e76879ebc41cb607cbed6554789142cd8c4",
        172583, "6c0542b32e0ea2578fee5b0d0fcb68364e92748689dd0ae24b05a42756d34232",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Three427Arithmetic.lean", *parent) != suffix:
        raise ValueError("Inconsistent 427-bit arithmetic stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
