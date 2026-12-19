"""Check the 214-bit local flux grid and pre-subtraction error bounds."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
UPPER = run_path(str(HERE.parent / "rational-verdict-upper/replay.py"))
FAMILY = UPPER["FAMILY"]
Trace = UPPER["ROUNDING"]["Trace"]
assemble = UPPER["assemble"]
check_inventory = UPPER["check_inventory"]
verify = UPPER["verify"]
PARENT_SOURCE = "101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c"
PARENT_TRANSCRIPT = "4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c"

PRIVATE = ("fluxGrid_scale", "fluxGrid_pre", "fluxGrid_pair", "fluxGrid_round")
PUBLIC = ("RN_fixed_shift", "flux214_square", "flux214_jump", "flux214_error", "flux214_exact")
REPORTS = UPPER["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def shifts(p):
    rn = Trace(p).rn
    tie = 2 - Fraction(1, 2**p)
    rows = []
    for t, j in ((tie * 32, p+7), (-tie / 8, 2), (Fraction(-5, 7), 0), (Fraction(0), 1)):
        r = rn(t)
        if rn(r / 2**j) != r / 2**j or (t in (tie * 32, -tie / 8) and abs(r) <= abs(t)):
            raise ValueError(f"Unexpected shift at {p} bits for {t}.")
        rows.append(f"({t}, {j}, {r})")
    return (
        f"let rows : List (ℚ × ℕ × ℚ) := [{', '.join(rows)}]\n"
        f"  rows.all fun (t, j, r) => decide (RN {p} t = r ∧\n"
        f"    RN {p} (1 / 2^j * RN {p} t) = 1 / 2^j * r)",
        "true",
    )


def flux_case(p, x, y, *, comparable):
    if not all(FAMILY["fits"](z, 32) and z.denominator.bit_count() == 1 for z in (x, y)):
        raise ValueError("Expected compact dyadic inputs.")
    rn = Trace(p).rn
    m = max(abs(x), abs(y))
    squares, product = x*x + y*y, m*(y-x)
    a = rn(rn(x*x) + rn(y*y))
    b = rn(m * rn(y-x))
    pre = rn(rn(Fraction(1, 4))*a) - rn(rn(Fraction(1, 2))*b)
    exact = FAMILY["flux"](x, y)
    budget = (squares/4 + m*abs(y-x)/2) / 2**214
    if not (rn(x*x) == x*x and rn(y*y) == y*y and rn(y-x) == y-x
            and pre == a/4 - b/2 and abs(pre-exact) <= budget
            and (9*m/10 <= min(abs(x), abs(y))) == comparable
            and (a == squares) == (b == product) == (pre == exact) == comparable):
        raise ValueError(f"Unexpected flux branches at {p} bits for {x} and {y}.")
    return (
        f"let x : ℚ := {x}\n"
        f"  let y : ℚ := {y}\n"
        f"  let r := RN {p}\n"
        "  let m := max |x| |y|\n"
        f"  let g := verdictFluxPre {p} x y\n"
        "  let f := eval x y Paper.localFlux\n"
        "  decide (r (x*x) = x*x ∧ r (y*y) = y*y ∧ r (y-x) = y-x ∧\n"
        f"    r (x^2+y^2) = {a} ∧ r (m*(y-x)) = {b} ∧ g = {pre} ∧ f = {exact} ∧\n"
        f"    |g-f| ≤ {budget} ∧ decide (g = f) = {str(comparable).lower()})",
        "true",
    )


def controls():
    n = Fraction(10**32 - 1)
    q = Fraction(1, 2**106)
    zero = Fraction(0)
    for p in (214, 215, 219):
        yield shifts(p)
        for x, y in ((zero, zero), (-n, -n), (10*n*q/9, -n*q), (n*q, 10*n*q/9)):
            yield flux_case(p, x, y, comparable=True)
        # Both roundings change the result on these mixed scales.
        for x, y in ((n, -q), (-q, n)):
            yield flux_case(p, x, y, comparable=False)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "FluxGrid.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 9, 21)
    return suffix


def replay() -> tuple[bytes, bytes]:
    source, transcript = UPPER["replay"]()
    check_inventory(source, 803, 649)
    if len(source) != 940904 or sha256(source).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected verdict upper source.")
    if len(transcript) != 85885 or sha256(transcript).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected verdict upper transcript.")
    module, expected = assemble((source, transcript), stage())
    check_inventory(module, 812, 670)
    return module, expected


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
