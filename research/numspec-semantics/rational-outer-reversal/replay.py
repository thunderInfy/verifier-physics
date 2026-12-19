"""Replay the outer reversal with independent rational controls on both triples."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
COMPACT = run_path(str(HERE.parent / "rational-compact-reversal/replay.py"))
ROUNDING = COMPACT["ROUNDING"]
FAMILY = COMPACT["FAMILY"]
check_inventory = COMPACT["check_inventory"]
verify = COMPACT["verify"]
PARENT_SOURCE = "cb810f803859147a84702d3808e79051057c5642a3280654d0371a49090e70c8"
PARENT_TRANSCRIPT = "ddfdfff9a914f66bb38ff94631c1785db2d9ecee937e6a0d80ec675a5a742652"
PRIVATE = ("outer_integer_states",)
PUBLIC = (
    "compactOuter", "compactOuter_fields", "compactOuter_inputs", "compactOuter_ties",
    "compactOuter_flux", "compactOuter_gaps", "compactDyadic_false_refutation_213",
    "compactDyadic_verdict_lower_214",
)
REPORTS = COMPACT["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def branch(p, rn, step, field, t, exact, row):
    a, b, c = t
    aa, bb = rn(a*a), rn(b*b)
    total = rn(aa + bb)
    speed, jump = max(abs(a), abs(b)), rn(b-a)
    product = rn(speed*jump)
    average, diffusion = rn(total/4), rn(product/2)
    right, left, diff, change, result = row
    if not (speed == b and jump == b-a and left == rn(average-diffusion)
            and change == step*diff and result == rn(b-change)):
        raise ValueError(f"Unexpected {field} branch at {p} bits.")
    if p == 213:
        offset = int(field == "v")
        if not (aa == a*a and bb == b*b and total == aa+bb-offset
                and product == speed*jump+offset and result == b-change-offset*step):
            raise ValueError(f"Incorrect tie decisions on {field}.")
    return (
        "let w := compactOuter\n"
        f"  let t := w.{field}\n"
        "  let a := t.1\n"
        "  let b := t.2.1\n"
        f"  let R := RN {p}\n"
        "  let total := R (R (a*a) + R (b*b))\n"
        "  let speed := max |a| |b|\n"
        "  let jump := R (b-a)\n"
        "  let product := R (speed*jump)\n"
        f"  let f := evalRounded {p}\n"
        "  let x := f b t.2.2 Paper.localFlux\n"
        "  let y := f a b Paper.localFlux\n"
        f"  decide (w.lam = {step} ∧ t = ({a}, {b}, {c}) ∧\n"
        "    R w.lam = w.lam ∧ Prod.map R (Prod.map R R) t = t ∧\n"
        f"    R (a*a) = {aa} ∧ R (b*b) = {bb} ∧ total = {total} ∧\n"
        f"    speed = {speed} ∧ jump = {jump} ∧ product = {product} ∧\n"
        f"    R (total/4) = {average} ∧ R (product/2) = {diffusion} ∧\n"
        f"    eval a b Paper.localFlux = {FAMILY['flux'](a, b)} ∧\n"
        f"    eval b t.2.2 Paper.localFlux = {FAMILY['flux'](b, c)} ∧\n"
        f"    x = {right} ∧ y = {left} ∧ R (x-y) = {diff} ∧\n"
        f"    R (w.lam * R (x-y)) = {change} ∧ H Paper.localFlux w.lam t = {exact} ∧\n"
        f"    HRounded {p} Paper.localFlux w.lam t = {result})",
        "true",
    )


def verdicts(p, step, u, v, exact, rows):
    # Straddle the actual guard, then sample the interval and a larger bound.
    limit = step*u[1]
    bounds = (limit-step, limit, Fraction(19, 64), Fraction(5, 16), Fraction(1, 3), Fraction(3, 8))
    outputs = []
    for c in bounds:
        guard = (step > 0 and all(step*abs(z) <= c for z in u+v)
                 and all(a <= b for a, b in zip(u, v, strict=True)))
        pair = (guard and exact[1] < exact[0], guard and rows[1][-1] < rows[0][-1])
        if guard != (limit <= c) or pair != (False, p == 213 and limit <= c):
            raise ValueError(f"Unexpected guard or verdict at {p} bits and bound {c}.")
        outputs.append(pair)
    return (
        "let w := compactOuter\n"
        f"  let bounds : List ℚ := [{', '.join(map(str, bounds))}]\n"
        "  bounds.map fun c =>\n"
        "    let s : Claim := ⟨Paper.localFlux, c⟩\n"
        f"    (check s w, checkRounded {p} s w)",
        str(outputs).lower(),
    )


def controls():
    q = Fraction(1, 2**106)
    step = q/4
    s = Fraction(19*2**102 - 1)
    u, v = (-s, s, Fraction(1)), (1-s, s, Fraction(1))
    exact = tuple(FAMILY["update"](step, t) for t in (u, v))
    if not (FAMILY["fits"](step, 33) and step.denominator == 2**108
            and all(FAMILY["fits"](z, 32) and z.denominator == 1 for z in u+v)
            and s % 4 == 3 and step*s == Fraction(19, 64)-step
            and FAMILY["flux"](*v[:2])-FAMILY["flux"](*u[:2]) == Fraction(1, 4)
            and exact[1]-exact[0] == q/16 > 0):
        raise ValueError("Invalid outer inputs or exact gaps.")

    # Changes from u to v in the left flux, flux difference and update.
    for p, dl, dd, dh in (
        (212, -1, 0, 0),
        (213, Fraction(-1, 2), 1, -q/2),
        (214, Fraction(1, 4), 0, 0),
        (215, Fraction(1, 4), Fraction(-1, 4), 0),
        (216, Fraction(1, 4), Fraction(-1, 4), q/16),
    ):
        trace = ROUNDING["Trace"](p)
        rn = trace.rn
        rows = tuple(ROUNDING["update"](rn, step, t) for t in (u, v))
        if not (all(rn(z) == z for z in (step,)+u+v)
                and tuple(y-x for x, y in zip(*rows, strict=True)) == (0, dl, dd, step*dd, dh)):
            raise ValueError(f"Incorrect inputs or rounded gaps at {p} bits.")
        for field, t, h, row in zip(("u", "v"), (u, v), exact, rows, strict=True):
            yield branch(p, rn, step, field, t, h, row)
        yield trace.comparison()
        yield verdicts(p, step, u, v, exact, rows)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "OuterReversal.lean").read_text(encoding="utf-8")
    suffix = COMPACT["SHARP"]["REVERSAL"]["FAMILY"]["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 9, 20)
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = COMPACT["replay"]()
    check_inventory(prefix[0], 785, 638)
    if sha256(prefix[0]).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected compact source.")
    if len(prefix[1]) != 84264 or sha256(prefix[1]).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected compact transcript.")
    module, expected = COMPACT["SHARP"]["assemble"](prefix, stage())
    check_inventory(module, 794, 658)
    return module, expected


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
