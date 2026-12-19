"""Replay the conditional comparison of two rounded changes on the integer grid."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
UPPER = run_path(str(HERE.parent / "rational-verdict-upper/replay.py"))
assemble = UPPER["assemble"]
check_inventory = UPPER["check_inventory"]
verify = UPPER["verify"]
PARENT_SOURCE = "101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c"
PARENT_TRANSCRIPT = "4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c"

PRIVATE = (
    "grid214_left", "grid214_cost", "grid214_endpoint",
    "grid214_product", "grid214_binade", "grid214_compare",
)
PUBLIC = ("center214GridStep", "center214_integer")
REPORTS = UPPER["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PUBLIC[:1] + PRIVATE + PUBLIC[1:]),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

N = 10**32
CUT = 70*N//100


def control(p, t, r, *, h=1, da=0, dc=0, crossing=False):
    s = t-h
    a, c = -s+da, -s+dc
    if not (p >= 214 and 10**28 < t <= 102*N//100 and 99*t < 100*s < 100*t
            and -100*s <= 100*a < -99*t and -100*s <= 100*c < -99*t and 0 < 3*t*r <= 1):
        raise ValueError("Invalid integer comparison inputs.")
    rn = UPPER["ROUNDING"]["Trace"](p).rn

    def flux(x, y):
        return Fraction(x*x + y*y + 2*max(abs(x), abs(y))*(x-y), 4)

    def endpoint(b):
        left, right = flux(a, b), flux(b, c)
        lval, rval = rn(left), rn(right)
        d = rn(rval - lval)
        limit = Fraction(1, 2) if t <= CUT else 1
        if (left != lval or abs(d - (right-left)) > limit
                or not 190*t*t <= 100*d <= 201*t*t
                or (t > CUT and 300*t*r > 99 and not 2**105 <= r*d < 2**106)):
            raise ValueError("Unexpected flux or product bounds.")
        return left, right, lval, rval, d, rn(r*d)

    x, y = endpoint(s), endpoint(t)
    gain = (y[1]-y[0]) - (x[1]-x[0])
    if (gain > 3*t*h - 2*h*h or r*(y[4]-x[4]) > h or y[5]-x[5] > h
            or (crossing and not r*x[4] < 2**105 < r*y[4])):
        raise ValueError("Unexpected gap or crossing.")

    def values(row):
        return "(" + ", ".join(map(str, row)) + ")"

    return (
        f"let a : ℚ := {a}\n"
        f"  let s : ℚ := {s}\n"
        f"  let t : ℚ := {t}\n"
        f"  let c : ℚ := {c}\n"
        f"  let r : ℚ := {r}\n"
        f"  let rn := RN {p}\n"
        f"  let j := fun b => center214GridStep {p} r a b c\n"
        "  let row := fun b : ℚ =>\n"
        "    let l := eval a b Paper.localFlux\n"
        "    let u := eval b c Paper.localFlux\n"
        "    (l, u, rn l, rn u, rn (rn u - rn l), j b)\n"
        f"  decide (row s = {values(x)} ∧ row t = {values(y)} ∧ j t - j s ≤ t-s)",
        "true",
    )


def controls():
    for p in (214, 215):
        for t in (CUT, CUT+1):
            for level in (9899, 9900, 9901, 10000):
                yield control(p, t, Fraction(level, 30000*t))
    yield control(214, CUT, Fraction(2**105, 2*(CUT-1)**2+1), crossing=True)
    for t in (10**28+1, N-1, 102*N//100):
        yield control(214, t, Fraction(1, 3*t), da=1)
        yield control(214, t, Fraction(1, 3*t), dc=1)
        yield control(240, t, Fraction(1, 3*t), h=7, da=3, dc=5)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "CenterInteger.lean").read_text(encoding="utf-8")
    suffix = UPPER["FAMILY"]["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 8, 26)
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = UPPER["replay"]()
    module, expected = prefix
    check_inventory(module, 803, 649)
    if len(module) != 940904 or sha256(module).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected parent source.")
    if len(expected) != 85885 or sha256(expected).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected parent transcript.")
    result = assemble(prefix, stage())
    check_inventory(result[0], 811, 675)
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
