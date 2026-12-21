"""Replay the local step-three gap and the one-unit reduction."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]
PRODUCER = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]

PRIVATE = tuple("threeRangeGap" + name for name in ("Val", "Face", "Poly", "Mod", "Int"))
PUBLIC = ("compactDyadic_three_range_gap", "compactDyadic_three_range_unit")
AXIOMS = {
    "threeRangeGapVal": "depends on axioms: [propext]",
    "threeRangeGapPoly": "depends on axioms: [propext, Quot.sound]",
    "threeRangeGapMod": "depends on axioms: [propext, Quot.sound]",
}
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", AXIOMS.get(name, PRODUCER["STANDARD"]))
     for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, S = 2**106, 86538280975580460475508272153669
R, UNIT = F(3, 2**109), F(1, 2**323)


def flux(p, q):
    return (p*p+q*q)/4 - max(abs(p), abs(q))*(q-p)/2


def update(state):
    left, center, right = state
    return center - R*(flux(center, right)-flux(left, center))


def control(e, a, b, c, d, n, X, *, compact=True, outside=False, expected=None, pair=False):
    h, m = b-a, d-c
    if e not in (-1, 1) or n < 0 or (e == -1 and m != 0):
        raise ValueError("Invalid orientation or displacement.")
    Q = h*B-e*n
    A = 30*h*(c-2*(a+b))-110*h+15*m*(2*b+c+d)+32*n
    J = A*B**2+2*n*(11+15*b)*B-15*e*n**2+30*Q*X
    if (J % 5 or J % 4 != e*((X+n)**2-X**2) % 4 or J % 4 == 2
            or (expected is not None and expected != J)):
        raise ValueError("Unexpected integer gap or residue.")

    def endpoint(i, j, Z):
        x, center, y = F(Z, B), F(S+i), F(j-S)
        state = (x, center, y) if e == -1 else (y, center, x)
        z, Y = B*(S+i), B*(j-S)
        value = 32*B**2*z-3*(e*(Z**2-Y**2)+2*z*(2*z-Z-Y))
        speed = max(abs(x), abs(y))
        exact = update(state)
        if (exact == UNIT*value) != (speed <= center):
            raise ValueError("Unexpected endpoint identity.")
        return state, exact, value, speed

    u, lo, lower, left = endpoint(a, c, X)
    v, hi, upper, right = endpoint(b, d, X+n)
    fits = PARENT["CLASSIFICATION"]["compact"]
    if not fits(R, 33) or all(fits(t, 32) for t in u+v) != compact:
        raise ValueError("Unexpected compactness.")
    gap = hi-lo
    if (outside != (left > u[1] or right > v[1]) or 5*(upper-lower) != J
            or (5*gap == UNIT*J) == outside or (not outside and
                -2*UNIT <= gap < 0 and (J != -5 or n <= 0))):
        raise ValueError("Unexpected speed, signed gap or unit reduction.")

    witness = "pairOne.lam = first428Step ∧ pairOne.u = u ∧ pairOne.v = v ∧ " if pair else ""
    return (
        f"let threeRangeGapE : ℤ := {e}\n"
        "  let e := threeRangeGapE\n"
        "  let B : ℤ := 2^106\n"
        f"  let (a,b,c,d,n,X) : ℤ × ℤ × ℤ × ℤ × ℤ × ℤ := ({a},{b},{c},{d},{n},{X})\n"
        "  let h := b-a\n  let m := d-c\n  let Q := h*B-e*n\n"
        "  let A := 30*h*(c-2*(a+b))-110*h+15*m*(2*b+c+d)+32*n\n"
        "  let J := A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X\n"
        "  let z := threeRangeGapVal first428Lower B e\n"
        "  let state := fun (i j Z : ℤ) =>\n"
        "    let x := (Z : ℚ)/B\n    let y := (j : ℚ)-first428Lower\n"
        "    let t := (first428Lower : ℚ)+i\n"
        "    if e = -1 then (x,t,y) else (y,t,x)\n"
        "  let u := state a c X\n  let v := state b d (X+n)\n"
        "  let speed := fun (w : Triple ℚ) => max |w.1| |w.2.2|\n"
        "  let fits := fun (x : ℚ) => decide\n"
        "    (x.num.natAbs < 10^32 ∧ x.den < 10^32 ∧ x.den = 2^x.den.log2)\n"
        "  let f := H Paper.localFlux first428Step\n  let gap := f v-f u\n"
        f"  decide ({witness}first428Lower = {S} ∧ first428Step = {R} ∧\n"
        f"    [u.1,u.2.1,u.2.2,v.1,v.2.1,v.2.2].all fits = {str(compact).lower()} ∧\n"
        f"    speed u = {left} ∧ speed v = {right} ∧\n"
        f"    decide (speed u ≤ u.2.1 ∧ speed v ≤ v.2.1) = {str(not outside).lower()} ∧\n"
        f"    f u = {lo} ∧ f v = {hi} ∧ gap = {gap} ∧\n"
        f"    z a c X = {lower} ∧ z b d (X+n) = {upper} ∧\n"
        f"    A = {A} ∧ Q = {Q} ∧ J = {J} ∧ J = 5*(z b d (X+n)-z a c X) ∧\n"
        f"    J % 5 = 0 ∧ J % 4 = {J % 4} ∧ J % 4 = e*((X+n)^2-X^2) % 4 ∧\n"
        f"    decide (5*2^323*gap = (J : ℚ)) = {str(not outside).lower()} ∧\n"
        f"    decide (-2/2^323 ≤ gap ∧ gap < 0) = {str(-2*UNIT <= gap < 0).lower()})",
        "true",
    )


def controls():
    # Moving far left field with the small field fixed at or near the root.
    for offset in (-4, -1, 0, 1, 4):
        yield control(1, -2, 1, 2, 3, 0, -3*B//2+offset,
                      compact=abs(offset) != 1, expected=90*B*offset)

    # The known one-unit pair and its adjacent small numerators.
    b = 86538281479608847961524266048709-S
    c = S-86538278959466910531444358821120
    n = 233428527
    X = -72682791502051716876094171542330
    for offset in (-1, 0, 1):
        yield control(-1, b-4, b, c, c, n, X+offset,
                      expected=-5+30*(4*B+n)*offset, pair=offset == 0)

    for e in (-1, 1):
        # All parities of X and n with nonzero motion on the small side.
        for X in (-1, 0):
            for n in (1, 2):
                yield control(e, 0, 1, 1, 1 if e == -1 else 2, n, X)
        # One numerator unit inside and outside a small-field speed tie.
        for offset in (-1, 0, 1):
            yield control(e, 0, 1, 1, 1, 0, -S*B-offset,
                          compact=offset == 0, outside=offset > 0)


CASES = tuple(controls())


def stage():
    source = (HERE / "ThreeRangeGap.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 7, 22, 58751,
        "5c95c45069eaa7651a3b2311124d0dd6de9dc0ad725b6b286552920b5ed50e8c",
        800, "ac88a4d9c014f8619c19a2934c3a790ac4111fcfa7dccd7e345c072bbcab8fab",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1493, 3515, 6942396,
        "95a89c3e5d8db72c16376a5691a85edea493f53bb797503576a59f028d5e8139",
        172095, "2db509dcea2fa77368af270aba482e85962fbea02131e33b9d877f82e3050de2",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "ThreeRangeGap.lean", *parent) != suffix:
        raise ValueError("Inconsistent step-three gap stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
