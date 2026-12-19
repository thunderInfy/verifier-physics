"""Check conditional flux and outer update order with exact rational controls."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
UPPER = run_path(str(HERE.parent / "rational-verdict-upper/replay.py"))
ROUNDING = UPPER["ROUNDING"]
FAMILY = UPPER["FAMILY"]
assemble = UPPER["assemble"]
check_inventory = UPPER["check_inventory"]
verify = UPPER["verify"]
PARENT_SOURCE = "101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c"
PARENT_TRANSCRIPT = "4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c"

PRIVATE = (
    "flux214_step", "flux214_quadratic", "flux214_linear", "flux214_separation",
    "flux214_charge", "flux214_compare", "flux214_first",
)
PUBLIC = ("flux214_order", "flux214_outer")
REPORTS = UPPER["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def compact(*states):
    if not all(FAMILY["fits"](x, 32) and x.denominator.bit_count() == 1 for x in states):
        raise ValueError("Expected compact dyadic states.")


def flux_case(p, s, t, y, *, reverse=False):
    compact(s, t, y)
    rn = ROUNDING["Trace"](p).rn

    def values(x, z):
        exact = FAMILY["flux"](x, z)
        avg = rn(rn(Fraction(1, 4)) * rn(rn(x*x) + rn(z*z)))
        diff = rn(rn(Fraction(1, 2)) * rn(max(abs(x), abs(z)) * rn(z-x)))
        pre = avg - diff
        rounded = ROUNDING["flux"](rn, x, z)
        if rn(pre) != rounded:
            raise ValueError("Inconsistent final rounding.")
        return exact, pre, rounded

    rows = [values(x, z) for x, z in ((s, y), (t, y), (y, t), (y, s))]
    a, b, c, d = rows
    if (s > t or a[0] > b[0] or c[0] > d[0] or (b[2] < a[2]) != reverse
            or (p >= 214 and (a[1] > b[1] or c[1] > d[1] or c[2] > d[2]))):
        raise ValueError(f"Unexpected flux order at {p} bits for {s}, {t}, {y}.")

    def triple(row):
        return "(" + ", ".join(map(str, row)) + ")"

    return (
        f"let s : ℚ := {s}\n  let t : ℚ := {t}\n  let y : ℚ := {y}\n"
        "  let f := fun x z : ℚ => (eval x z Paper.localFlux,\n"
        f"    verdictFluxPre {p} x z, evalRounded {p} x z Paper.localFlux)\n"
        f"  decide (f s y = {triple(a)} ∧ f t y = {triple(b)} ∧\n"
        f"    f y t = {triple(c)} ∧ f y s = {triple(d)} ∧\n"
        f"    decide ((f t y).2.2 < (f s y).2.2) = {str(reverse).lower()})",
        "true",
    )


def outer_case(p, r, a, b, c, d, e):
    compact(a, b, c, d, e)
    rn = ROUNDING["Trace"](p).rn
    u, v = (a, b, c), (d, b, e)
    lo, hi = (ROUNDING["update"](rn, r, w)[-1] for w in (u, v))
    if not (0 < r and a <= d and c <= e and lo <= hi):
        raise ValueError(f"Unexpected outer order at {p} bits for {r}, {u}, {v}.")
    return (
        f"let j := fun x z : ℚ => HRounded {p} Paper.localFlux ({r}) (x,{b},z)\n"
        f"  let lo := j ({a}) ({c})\n  let hi := j ({d}) ({e})\n"
        f"  decide (lo = {lo} ∧ hi = {hi} ∧ lo ≤ hi)",
        "true",
    )


def controls():
    q = Fraction(1, 2**106)
    top = Fraction(10**32-1)
    y = Fraction(19*2**102-1)
    zero, one = Fraction(0), Fraction(1)
    yield flux_case(213, -y, 1-y, y, reverse=True)
    for p in (214, 215, 219):
        yield flux_case(p, -y, 1-y, y)
        yield flux_case(p, -q, zero, top)
        yield flux_case(p, zero, q, -top)
        yield flux_case(p, -top, 1-top, -one)
        yield flux_case(p, -one-q, -one+q, one)
        yield flux_case(p, -q, q, zero)
        yield flux_case(p, zero, zero, zero)
        yield outer_case(p, one/3, -y, y, zero, 1-y, zero)
        yield outer_case(p, 7*one, zero, -y, y-1, zero, y)
        yield outer_case(p, one/(10**45+3), -top, q, -q, one, top)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "FluxOrder.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 9, 31)
    return suffix


def replay() -> tuple[bytes, bytes]:
    source, transcript = UPPER["replay"]()
    check_inventory(source, 803, 649)
    if len(source) != 940904 or sha256(source).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected verdict upper source.")
    if len(transcript) != 85885 or sha256(transcript).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected verdict upper transcript.")
    module, expected = assemble((source, transcript), stage())
    check_inventory(module, 812, 680)
    return module, expected


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
