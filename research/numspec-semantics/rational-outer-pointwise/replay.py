"""Replay the pointwise equal-center threshold and compare exact rational traces."""

from fractions import Fraction
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
OUTER = run_path(str(HERE.parent / "rational-outer-order/replay.py"))
FAMILY = OUTER["FAMILY"]
ROUNDING = OUTER["ROUNDING"]
assemble = OUTER["assemble"]
check_inventory = OUTER["check_inventory"]
verify = OUTER["verify"]
PRIVATE = ("pointStates", "pointTest", "pointRange")
PUBLIC = (
    "outerPoint", "outerPoint_data", "outerPoint_verdict", "outerPoint_false_refutation",
    "compactDyadic_outer_pointwise_iff", "compactDyadic_quarter_lower",
)
REPORTS = OUTER["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def point(p):
    one = Fraction(1)
    if p == 1:
        return -one, -one/2, one, one/2, one/4
    if p == 2:
        return -one, -3*one/4, 3*one/2, -2*one, one/8
    if p < 10:
        h = one/2**p
        c, r = (2*h, Fraction(20-p, 64)) if p in (4, 5) else (-6*h, one/4)
        return 3*h-1, 4*h-1, one, c, r
    n, odd = divmod(p, 2)
    s = Fraction((9 if odd else 6) * 2**(n-3) - 1)
    return -s, 1-s, s, Fraction(-1 if p == 11 else 3), one/2**(n+2+odd)


def check_ties(trace, s, r, u, v):
    # The common right flux cancels. Track the left flux, difference and final cells.
    p = trace.p
    x, y = s-u[3], s-v[3]
    squares = (1-s)**2 + s**2
    product = s*(2*s-1)
    rounded_sum = squares if p == 10 else squares-1
    if not (trace.rn(squares) == rounded_sum and trace.rn(product) == product+1
            and trace.rn(rounded_sum/4 - (product+1)/2) == v[1]
            and u[1] == -s*s/2 and v[1] == u[1]-Fraction(1, 2)
            and u[2] == u[0]-u[1] and v[2] == u[2]+1
            and v[2] - (v[0]-v[1]) == Fraction(1, 2) and v[2] % 2 == 0
            and x-y == r and x/r % 8 == 3 and y/r % 8 == 2
            and all(Fraction(2)**(trace.rows[z][0]+1-p) == 4*r for z in (x, y))
            and u[4] == x+r and v[4] == y-2*r):
        raise ValueError(f"Unexpected tie pattern at {p} bits.")


def control(index, p):
    a, d, b, c, r = point(index)
    u, v = (a, b, c), (d, b, c)
    trace = ROUNDING["Trace"](p)
    if not (r > 0 and a < d and FAMILY["fits"](r, 33)
            and all(FAMILY["fits"](z, 32) for z in u+v)
            and all(z.denominator.bit_count() == 1 and trace.rn(z) == z for z in (r, *u, *v))):
        raise ValueError(f"Invalid inputs at {p} bits.")
    h, k = (FAMILY["update"](r, t) for t in (u, v))
    left, right = (ROUNDING["update"](trace.rn, r, t) for t in (u, v))
    drop = Fraction(1, 2**p) if p <= 9 else 4*r
    if not (k-h == r*(d-a)*(2*b+a+d)/4 > 0
            and left[4]-right[4] == (drop if p == index else 0)):
        raise ValueError(f"Unexpected update gaps at {p} bits.")
    if p == index and p >= 10:
        check_ties(trace, b, r, left, right)

    tight = r*max(map(abs, u+v))
    bounds = (tight-r/2**p, tight, Fraction(1, 4), Fraction(1, 3), Fraction(3, 8))
    checks = []
    for i, bound in enumerate(bounds):
        inside = all(r*abs(z) <= bound for z in u+v)
        if inside != (i > 0):
            raise ValueError(f"Unexpected box at {bound} and {p} bits.")
        checks.append((inside, inside and k < h, inside and right[4] < left[4]))

    if p > 13 and p not in (106, 107, 210, 211, 212, 213, 214):
        return None

    def triple(t):
        return "(" + ", ".join(map(str, t)) + ")"

    return (
        f"let w := outerPoint {index}\n"
        "  let h := H Paper.localFlux w.lam\n"
        f"  let g := HRounded {p} Paper.localFlux w.lam\n"
        f"  let f := fun a => evalRounded {p} a w.u.2.1 Paper.localFlux\n"
        f"  let z := evalRounded {p} w.u.2.1 w.u.2.2 Paper.localFlux\n"
        f"  let diff := fun a => RN {p} (z - f a)\n"
        f"  let bounds : List ℚ := [{', '.join(map(str, bounds))}]\n"
        "  let checks := bounds.map fun c =>\n"
        "    let s : Claim := ⟨Paper.localFlux, c⟩\n"
        "    (decide (inBox w.lam c w.u ∧ inBox w.lam c w.v),\n"
        f"      check s w, checkRounded {p} s w)\n"
        f"  decide (w.lam = {r} ∧ w.u = {triple(u)} ∧ w.v = {triple(v)} ∧\n"
        f"    h w.u = {h} ∧ h w.v = {k} ∧ z = {left[0]} ∧\n"
        f"    f w.u.1 = {left[1]} ∧ f w.v.1 = {right[1]} ∧\n"
        f"    diff w.u.1 = {left[2]} ∧ diff w.v.1 = {right[2]} ∧\n"
        f"    g w.u = {left[4]} ∧ g w.v = {right[4]} ∧ checks = {str(checks).lower()})",
        "true",
    )


def controls():
    for p in range(1, 214):
        if (case := control(p, p)) is not None:
            yield case
    yield control(213, 214)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "OuterPointwise.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 9, 20)
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = OUTER["replay"]()
    OUTER["check_prefix"](
        parent, 862, 797, 1155589,
        "a6aaa447a4fa59237d8418b74858a052a28679926186e111acaddd75f06f4803",
        93256, "fbb9c280a4535064c9b2b6d5a239bf57ae934e7c82ca176c0bf629cd50e8eb6e",
    )
    module, expected = assemble(parent, stage())
    check_inventory(module, 871, 817)
    return module, expected


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
