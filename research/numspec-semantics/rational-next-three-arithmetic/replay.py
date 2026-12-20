"""Replay step-three arithmetic through the next integer radius."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-427-extension/replay.py"))
FAMILY = PARENT["FAMILY"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
ROUNDING = PARENT["ROUNDING"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("nextThreeArith" + name for name in ("Flux", "Radius", "Faces", "Exact"))
PUBLIC = ("compactDyadic_next_three_coarse", "compactDyadic_next_three_arithmetic")
REPORTS = PARENT["PRIMARY"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, T = 2**106, 86538280975580460475508272153670
R, Q = F(3, 2**109), F(1, 2**323)
X = -54086425609737787797192670096048


def reflect(z):
    return tuple(-x for x in reversed(z))


def trace(p, z, correction=0, final=0, *, loss=0, inside=True, compact=True):
    a, b, d = z = tuple(map(F, z))
    fits = CLASSIFICATION["compact"]
    if not fits(R, 33) or all(fits(x, 32) for x in z) != compact:
        raise ValueError("Unexpected compactness.")
    if (max(map(abs, z)) <= T) != inside:
        raise ValueError("Unexpected step-three box membership.")
    near = min(abs(a), abs(d)) < F(5, 4)
    small = min(map(abs, z)) < F(5, 2)
    coarse = all((x*2**104).denominator == 1 for x in z)

    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    diff = right - left
    exact = FAMILY["update"](R, z)
    rn = ROUNDING["Trace"](p).rn
    x, y, delta, change, out = ROUNDING["update"](rn, R, z)
    error = out - exact
    if not (x == right and y == left and delta - diff == F(loss, 2**214)
            and change - R*delta == correction*Q and out - (b-change) == final*Q
            and error == (final - correction - 3*loss)*Q):
        raise ValueError(f"Unexpected signed trace at {p} bits for {z}.")
    if p >= 427 and compact and inside:
        if loss or abs(error) > 32*Q or (error and (not small or coarse)):
            raise ValueError("Unexpected in-scope rounding.")
        if coarse and not all((v*2**k).denominator == 1 for v, k in (
                (x, 210), (y, 210), (delta, 210), (change, 319), (out, 319))):
            raise ValueError("Unexpected coarse grid.")

    # The shifts around -3 change the update with no small field outside compactness.
    localized = "t ≠ h → small = true" if compact or small else "t ≠ h ∧ small = false"
    return (
        f"let nextThreeArithStep : ℚ := {R}\n"
        "  let r := nextThreeArithStep\n"
        f"  let p := {p}\n"
        f"  let z : Triple ℚ := ({a}, {b}, {d})\n"
        "  let fits := fun (n : ℕ) (v : ℚ) => decide\n"
        "    (v.num.natAbs < n ∧ v.den < n ∧ v.den = 2^v.den.log2)\n"
        "  let grid := fun (k : ℕ) (v : ℚ) => decide ((v * 2^k).den = 1)\n"
        "  let fields := [z.1, z.2.1, z.2.2]\n"
        "  let f := Paper.localFlux\n"
        "  let x := evalRounded p z.2.1 z.2.2 f\n"
        "  let y := evalRounded p z.1 z.2.1 f\n"
        "  let delta := RN p (x-y)\n"
        "  let change := RN p (r*delta)\n"
        "  let h := H f r z\n"
        "  let t := HRounded p f r z\n"
        "  let small := decide (|z.1| < 5/2 ∨ |z.2.1| < 5/2 ∨ |z.2.2| < 5/2)\n"
        "  let coarse := fields.all (grid 104)\n"
        "  fits (10^33) r &&\n"
        f"  decide (fields.all (fits (10^32)) = {str(compact).lower()} ∧\n"
        f"    decide (427 ≤ p) = {str(p >= 427).lower()} ∧\n"
        f"    decide (inBox r (first428E + first428Step) z) = {str(inside).lower()} ∧\n"
        f"    decide (|z.1| < 5/4 ∨ |z.2.2| < 5/4) = {str(near).lower()} ∧\n"
        f"    small = {str(small).lower()} ∧ coarse = {str(coarse).lower()}) &&\n"
        f"  decide (eval z.2.1 z.2.2 f = {right} ∧ eval z.1 z.2.1 f = {left} ∧\n"
        f"    x = {right} ∧ y = {left} ∧ x-y = {diff} ∧ delta = {delta}) &&\n"
        f"  decide (r*delta = {R*delta} ∧ change = {change} ∧\n"
        f"    change - r*delta = {correction*Q} ∧ t - (z.2.1-change) = {final*Q} ∧\n"
        f"    h = {exact} ∧ t = {out} ∧ t-h = {error}) &&\n"
        f"  decide (|t-h| ≤ 32/2^323 ∧ ({localized}) ∧\n"
        "    (coarse = true → t = h ∧ [x,y,delta].all (grid 210) = true ∧\n"
        "      [change,t].all (grid 319) = true))",
        "true",
    )


def signed(p, z, correction=0, final=0, *, loss=0, inside=True):
    yield trace(p, z, correction, final, loss=loss, inside=inside)
    yield trace(p, reflect(z), -correction, -final, loss=-loss, inside=inside)


def pair(p, u, v, gap, errors, *, compact=True):
    for a, b, (lo, hi) in ((u, v, errors), (reflect(v), reflect(u), (-errors[1], -errors[0]))):
        # For these pairs only the correction can change.
        yield trace(p, a, -lo, compact=compact)
        yield trace(p, b, -hi, compact=compact)
        a, b = tuple(map(F, a)), tuple(map(F, b))
        h, k = (FAMILY["update"](R, z) for z in (a, b))
        rn = ROUNDING["Trace"](p).rn
        m, n = (ROUNDING["update"](rn, R, z)[-1] for z in (a, b))
        if (k-h, m-h, n-k, n-m) != (gap*Q, lo*Q, hi*Q, (gap+hi-lo)*Q):
            raise ValueError("Unexpected signed pair.")
        yield (
            f"let nextThreeArithGap : ℚ := {gap}\n"
            f"  let p := {p}\n  let r : ℚ := {R}\n"
            f"  let u : Triple ℚ := {PARENT['triple'](a)}\n"
            f"  let v : Triple ℚ := {PARENT['triple'](b)}\n"
            "  let h := H Paper.localFlux r\n"
            "  let t := HRounded p Paper.localFlux r\n"
            "  decide ((h v - h u)*2^323 = nextThreeArithGap ∧\n"
            f"    (t u - h u)*2^323 = {lo} ∧ (t v - h v)*2^323 = {hi} ∧\n"
            f"    (t v - t u)*2^323 = {gap+hi-lo})",
            "true",
        )


def controls():
    if not (15*T == 16*B+26 and R*T < F(1, 2) and 3*T*T < 2*2**213
            and 7*T*T+4*T+4 < 4*2**213 and 2*T*T < 2**214):
        raise ValueError("Unexpected next radius or bit budget.")
    yield (
        "let nextThreeArithT := (first428Lower : ℚ) + 1\n"
        "  let t := nextThreeArithT\n"
        f"  decide (t = {T} ∧ 15*t = 16*2^106+26 ∧ first428Step = {R} ∧\n"
        f"    first428E + first428Step = {R*T} ∧ first428Step*t < 1/2 ∧\n"
        "    3*t^2/2 < 2^213 ∧ (7*t^2+4*t+4)/4 < 2^213 ∧ 2*t^2 < 2^214)",
        "true",
    )
    e = F(1, B)
    for p in (427, 428, 429):
        loss = int(p <= 428)
        yield from signed(p, (T, T, e), final=-loss)
        yield from signed(p, (e, T, -T), correction=-loss)
        yield from signed(p, (-T, T, e), correction=loss)
        yield from signed(p, (e, T, T), correction=-int(p == 427), final=int(p == 428))
        for j, x in ((4, F(-3, 2)), (5, -3)):
            yield from pair(p, (3-T, T-3, x), (j-T, T, x), 0, (0, 0))
            if p == 427:
                # The shifted fields exceed the compact numerator limit.
                for sign in (-1, 1):
                    y = x + sign*e
                    yield from pair(p, (3-T, T-3, y), (j-T, T, y),
                                    sign*18*B, (-1, -1), compact=False)
        for start, gap, errors in (
            (X, -85, (0, loss)),
            (X+1, 486777830487640090174734030864329, (loss, 0)),
        ):
            yield from pair(p, (F(start, B), T-1, 2-T), (F(start+5, B), T, 2-T), gap, errors)
    yield from signed(427, (T-1, T-1, e), final=-1)
    yield from signed(427, (T+1, T, e), final=-1, inside=False)
    for x in (F(5, 4)-2*e, F(5, 4)):
        yield from signed(427, (x, e, -T))
    for x in (F(5, 2)-4*e, F(5, 2), T):
        yield from signed(427, (-T, T, x))
    for x in (2*e, 4*e):
        yield from signed(427, (x, T, -T))
    yield from signed(426, (e, T, -T), loss=1)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "NextThreeArithmetic.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 6, 141, 361639,
        "3a471091710436a12021673b82f1f0d3b0609b1f629fe37aa42034adbc1bcf2b",
        1369, "1425bff127a8de82603c98aac4e06eab40289e1345c5ea08c2f1627e9981364c",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    loader = runpy.run_path
    parent = PARENT["replay"]()
    if runpy.run_path is not loader:
        raise ValueError("Parent replay did not restore the loader.")
    check_prefix(
        parent, 1318, 2691, 4985343,
        "0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348",
        148392, "74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1324, 2832, 5346982,
        "8c2df389a37d4cc362f9348c2414cd3f4eb62b753df8e4adebb791729af34438",
        149761, "ec75445f059bec33ae910b3229d7bc61ace5251e673215eab59394cd99fee123",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "NextThreeArithmetic.lean", *parent) != suffix:
        raise ValueError("Inconsistent next step-three arithmetic stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
