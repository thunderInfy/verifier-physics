"""Replay forward error bounds for the operation-rounded local Rusanov flux and update."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
SHARP = run_path(str(HERE.parent / "rational-dyadic-sharp/replay.py"))
assemble = SHARP["assemble"]
check_inventory = SHARP["check_inventory"]
verify = SHARP["verify"]
ROUNDING = SHARP["ROUNDING"]
FAMILY = SHARP["FAMILY"]
PARENT_SOURCE = "b90748489c458664eb786837406d1528b322db92966cfbbd5a51d6a6bb31fe64"
PARENT_TRANSCRIPT = "5f330a00e6d446d5a28e661eb1babb057586251e4c1478db60a3be1cf6234f4d"

PRIVATE = (
    "VerdictBound", "VerdictBound.input", "VerdictBound.add", "VerdictBound.sub",
    "VerdictBound.scale", "VerdictBound.round", "verdict_flux_bound", "VerdictBound.center",
)
PUBLIC = ("verdict_flux_error", "verdict_update_error")
REPORTS = SHARP["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def control(p, r, u, field=None):
    a, b, c = u
    m = max(map(abs, u))
    cap = Fraction(1, 2**221)
    trace = ROUNDING["Trace"](p)
    right, left, diff, change, result = ROUNDING["update"](trace.rn, r, u)
    fr, fl = FAMILY["flux"](b, c), FAMILY["flux"](a, b)
    exact = FAMILY["update"](r, u)
    if not (p >= 221 and r > 0 and r*m <= Fraction(1, 3)
            and abs(right-fr) <= 8*cap*m**2 and abs(left-fl) <= 8*cap*m**2
            and abs(result-exact) <= 9*cap*m
            and all(abs(w-z)*2**p <= abs(z) for z, (_, w) in trace.rows.items())):
        raise ValueError(f"Unexpected forward error at {p} bits for {r} and {u}.")
    triple = f"({a}, {b}, {c})"
    if field is None:
        inputs = f"let r : ℚ := {r}\n  let t : Triple ℚ := {triple}"
    else:
        inputs = f"let w := operationPair 212\n  let r := w.lam\n  let t := w.{field}"
    return (
        f"{inputs}\n"
        f"  let m : ℚ := {m}\n"
        "  let e : ℚ := 1/2^221\n"
        "  let f := fun (x y : ℚ) => eval x y Paper.localFlux\n"
        f"  let g := fun x y => evalRounded {p} x y Paper.localFlux\n"
        "  let fr := f t.2.1 t.2.2\n"
        "  let fl := f t.1 t.2.1\n"
        "  let gr := g t.2.1 t.2.2\n"
        "  let gl := g t.1 t.2.1\n"
        f"  let d := RN {p} (gr-gl)\n"
        "  let h := H Paper.localFlux r t\n"
        f"  let j := HRounded {p} Paper.localFlux r t\n"
        f"  decide (r = {r} ∧ t = {triple} ∧ 0 < r ∧ r*m ≤ 1/3 ∧\n"
        "    |t.1| ≤ m ∧ |t.2.1| ≤ m ∧ |t.2.2| ≤ m ∧\n"
        f"    fr = {fr} ∧ fl = {fl} ∧ gr = {right} ∧ gl = {left} ∧\n"
        f"    d = {diff} ∧ RN {p} (r*d) = {change} ∧ h = {exact} ∧ j = {result} ∧\n"
        "    |gr-fr| ≤ 8*e*m^2 ∧ |gl-fl| ≤ 8*e*m^2 ∧ |j-h| ≤ 9*e*m)",
        "true",
    )


def controls():
    one = Fraction(1)
    yield control(221, one, (Fraction(0),)*3)
    # Exact cancellation of the center and step, with non-dyadic center.
    yield control(221, one/4, (one, -one/3, one))
    for k in (-160, 160):
        m = Fraction(2)**k
        yield control(229, 1/(3*m), (-m, m/3, 5*m/7))
    # Consecutive large states from a 212-bit reversal, replayed at 221 bits.
    y = Fraction(10**32 - 6)
    x = y - 1
    for b in (x, y):
        yield control(221, 1/(3*y), (-x, b, -x))
    t = one/2**212
    yield control(221, 2*t, (one, -t-2*t*t, one), "u")
    yield control(221, 2*t, (one, -t, one), "v")


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "VerdictErrors.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 10, 8)
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = SHARP["replay"]()
    check_inventory(prefix[0], 763, 595)
    if sha256(prefix[0]).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected sharp module.")
    if len(prefix[1]) != 81511 or sha256(prefix[1]).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected sharp transcript.")
    module, expected = assemble(prefix, stage())
    check_inventory(module, 773, 603)
    return module, expected


if __name__ == "__main__":
    verify(*replay())
