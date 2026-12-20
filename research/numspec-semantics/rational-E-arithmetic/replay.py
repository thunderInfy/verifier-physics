"""Replay the step-three update bound at first428E from 427 bits onward."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-428-directions/replay.py"))
FAMILY = PARENT["FAMILY"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
ROUNDING = CLASSIFICATION["ROUNDING"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = ("eArithFlux", "eArithFaces")
PUBLIC = ("compactDyadic_E_arithmetic",)
REPORTS = PARENT["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, S = 2**106, 86538280975580460475508272153669
R, Q = F(3, 2**109), F(1, 2**323)
E = R*S


def control(p, states, correction, final, *, outside=False, diff_loss=0):
    a, b, d = u = tuple(map(F, states))
    compact = CLASSIFICATION["compact"]
    if not compact(R, 33) or not all(compact(x, 32) for x in u):
        raise ValueError("Expected compact dyadic inputs.")
    inside = all(R*abs(x) <= E for x in u)
    small = min(map(abs, u)) < F(5, 2)
    if inside == outside:
        raise ValueError("Unexpected guard membership.")

    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    diff = right - left
    h = b - R*diff
    rn = ROUNDING["Trace"](p).rn
    x, y, delta, change, result = ROUNDING["update"](rn, R, u)
    error = result - h
    if not (x == right and y == left and delta - diff == F(diff_loss, 2**214)
            and change - R*delta == correction*Q and result - (b - change) == final*Q
            and error == (final - correction - 3*diff_loss)*Q):
        raise ValueError(f"Unexpected signed errors at {p} bits for {u}.")
    if p >= 427 and inside:
        if delta != diff or abs(error) > 32*Q or (error and not small):
            raise ValueError("Unexpected in-scope update.")

    return (
        f"let eArithStep : ℚ := {R}\n"
        "  let r := eArithStep\n"
        f"  let p := {p}\n"
        f"  let u : Triple ℚ := ({a}, {b}, {d})\n"
        "  let fits := fun (n : ℕ) (v : ℚ) => decide\n"
        "    (v.num.natAbs < n ∧ v.den < n ∧ v.den = 2^v.den.log2)\n"
        "  let f := Paper.localFlux\n"
        "  let x := evalRounded p u.2.1 u.2.2 f\n"
        "  let y := evalRounded p u.1 u.2.1 f\n"
        "  let delta := RN p (x-y)\n"
        "  let change := RN p (r*delta)\n"
        "  let h := H f r u\n"
        "  let t := HRounded p f r u\n"
        "  let small := decide (|u.1| < 5/2 ∨ |u.2.1| < 5/2 ∨ |u.2.2| < 5/2)\n"
        "  fits (10^33) r && [u.1, u.2.1, u.2.2].all (fits (10^32)) &&\n"
        f"  decide (r = 3/2^109 ∧ 0 < r ∧ first428E = {E} ∧ first428Lower = {S} ∧\n"
        f"    decide (427 ≤ p) = {str(p >= 427).lower()} ∧\n"
        f"    decide (inBox r first428E u) = {str(inside).lower()} ∧\n"
        f"    small = {str(small).lower()}) &&\n"
        f"  decide (eval u.2.1 u.2.2 f = {right} ∧ eval u.1 u.2.1 f = {left} ∧\n"
        f"    x = {right} ∧ y = {left} ∧ x-y = {diff} ∧ delta = {delta}) &&\n"
        f"  decide (r*delta = {R*delta} ∧ change = {change} ∧\n"
        f"    change - r*delta = {correction*Q} ∧ t - (u.2.1-change) = {final*Q} ∧\n"
        f"    h = {h} ∧ t = {result} ∧ t-h = {error}) &&\n"
        "  decide (|t-h| ≤ 32/2^323 ∧ (t ≠ h → small = true))",
        "true",
    )


def pair(p, states, correction=0, final=0, *, outside=False, diff_loss=0):
    yield control(p, states, correction, final, outside=outside, diff_loss=diff_loss)
    reflected = tuple(-x for x in reversed(states))
    yield control(p, reflected, -correction, -final, outside=outside, diff_loss=-diff_loss)


def controls():
    if not (15*S == 16*B + 11 and R*(S-1) < F(2, 5) < E < F(1, 2)):
        raise ValueError("Unexpected step-three boundary.")
    e = F(1, B)
    for p in (427, 428, 429, 450):
        loss = int(p <= 428)
        yield from pair(p, (S, S, e), final=-loss)
        yield from pair(p, (e, S, -S), correction=-loss)
        yield from pair(p, (-S, S, e), correction=loss)
        yield from pair(p, (e, S, S), correction=-int(p == 427), final=int(p == 428))
    yield from pair(427, (S-1, S-1, e), final=-1)
    yield from pair(427, (S+1, S, e), final=-1, outside=True)
    yield from pair(427, (-S, S, -S))
    yield from pair(427, (-S, S, F(5, 2)))
    yield from pair(427, (F(5, 4), e, -S))
    # Below the precision hypothesis even the face difference can round.
    yield from pair(426, (e, S, -S), diff_loss=1)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "EArithmetic.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 3, 44, 140902,
        "251217394f1ecb150751e0d4078bf74ac757115a9c53f5a3d2d3456c37b28101",
        528, "fe98a4d2e0bf7cfe121242a7c03fe31003fadf4e3b64cbeb81de1f4d2e7d38b5",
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
        result, 1297, 2617, 4839023,
        "b92478a983459b9400f449aee3853007bb41efed3018e609600ba66a376332ca",
        145757, "741138d3aebf518d4fbdd14122edc0d880a05a541de987604504f690409942a4",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "EArithmetic.lean", *parent) != suffix:
        raise ValueError("Inconsistent step-three arithmetic stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
