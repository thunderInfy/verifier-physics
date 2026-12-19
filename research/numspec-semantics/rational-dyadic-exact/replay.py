"""Replay compact dyadic exactness and compare local updates with Fraction arithmetic."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-operation-law/replay.py"))
ROUNDING = PARENT["PARENT"]
FAMILY = PARENT["FAMILY"]
PRODUCER = ROUNDING["PARENT"]["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
verify = PARENT["verify"]
PARENT_SHA256 = "cf2950d14cf616b392064f31eee61be02b383a7d6c742987525b0d9a0f5a823e"

PREDICATES = ("DyadicField", "CompactDyadicStates", "CompactDyadicStep", "CompactDyadicWitness")
PRIVATE = (
    "DyadicBound", "DyadicBound.round", "DyadicBound.widen", "DyadicBound.of_field",
    "DyadicBound.add", "DyadicBound.sub", "DyadicBound.mul", "DyadicBound.absolute",
    "DyadicBound.maximum", "DyadicBound.shift", "dyadic_step_bound", "dyadic_state_bounds",
    "dyadic_localFlux",
)
PUBLIC = ("compactDyadic_inputs", "compactDyadic_HRounded", "compactDyadic_checkRounded")
REPORTS = PRODUCER["reports"](
    (f"NumSpec.Edge.{name}", "depends on axioms: [propext]") for name in PREDICATES
) + PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def compact(q, digits):
    return FAMILY["fits"](q, digits) and q.denominator.bit_count() == 1


def witness_cases(step, u, v, bound, verdict):
    if not compact(step, 33) or not all(compact(q, 32) for q in u + v):
        raise ValueError("Expected compact dyadic inputs.")
    exact = tuple(FAMILY["update"](step, t) for t in (u, v))
    valid = (step > 0 and all(step * abs(q) <= bound for q in u + v)
             and all(x <= y for x, y in zip(u, v, strict=True)))
    if (valid and exact[1] < exact[0]) != verdict:
        raise ValueError("Unexpected exact checker decision.")

    trace = ROUNDING["Trace"](650)
    for q in (step,) + u + v:
        trace.rn(q)
    rounded = tuple(ROUNDING["update"](trace.rn, step, t)[-1] for t in (u, v))
    if rounded != exact or any(x != y for x, (_, y) in trace.rows.items()):
        raise ValueError("Inexact operation at 650 bits.")
    yield trace.comparison()

    def triple(t):
        return "(" + ", ".join(map(str, t)) + ")"

    outcome = str(verdict).lower()
    yield (
        f"let w : Witness := ⟨{step}, {triple(u)}, {triple(v)}⟩\n"
        f"  let s : Claim := ⟨Paper.localFlux, {bound}⟩\n"
        "  let h := H s.flux w.lam\n"
        "  let g := HRounded 650 s.flux w.lam\n"
        "  let inputs := [w.lam, w.u.1, w.u.2.1, w.u.2.2, w.v.1, w.v.2.1, w.v.2.2]\n"
        "  (inputs.all fun q => decide (RN 650 q = q)) &&\n"
        f"    decide (h w.u = {exact[0]} ∧ h w.v = {exact[1]} ∧\n"
        f"      g w.u = {rounded[0]} ∧ g w.v = {rounded[1]} ∧\n"
        f"      check s w = {outcome} ∧ checkRounded 650 s w = {outcome})",
        "true",
    )


def controls():
    zero, one = Fraction(0), Fraction(1)
    high = Fraction(10**32 - 1)
    large = Fraction(10**33 - 1)
    tiny, small = Fraction(1, 2**106), Fraction(1, 2**109)
    a = Fraction(3, 8)
    yield from witness_cases(one, (-a, a, -a), (-a, one/2, -a), one/2, True)
    yield from witness_cases(small, (-tiny, zero, zero), (zero, tiny, one/2), one/3, False)
    yield from witness_cases(large, (-high, tiny, -tiny), (zero, high, tiny), large*high, True)
    yield from witness_cases(-large, (high, -tiny, zero), (high, tiny, high), zero, False)
    yield from witness_cases(zero, (zero, zero, zero), (zero, zero, zero), zero, False)
    yield from witness_cases(large*small, (-high*tiny, zero, -tiny),
                             (-tiny, high*tiny, high), one/3, False)

    # Compare the same compact pair below and at the sufficient precision.
    step = one/4
    delta = Fraction(1, 2**55)
    u, v = ((one, -step + i*delta, one) for i in (4, 5))
    yield from witness_cases(step, u, v, step, False)
    low = ROUNDING["Trace"](53)
    x, y = (ROUNDING["update"](low.rn, step, t)[-1] for t in (u, v))
    if not (FAMILY["update"](step, u) < FAMILY["update"](step, v) and y < x):
        raise ValueError("Expected the 53-bit reversal.")
    yield (
        "let w := operationWitness 53\n"
        "  let g := HRounded 53 Paper.localFlux w.lam\n"
        f"  decide (w.lam = {step} ∧ w.u = (1, {u[1]}, 1) ∧ w.v = (1, {v[1]}, 1) ∧\n"
        f"    g w.u = {x} ∧ g w.v = {y} ∧ check operationClaim w = false ∧\n"
        "    checkRounded 53 operationClaim w = true ∧ checkRounded 650 operationClaim w = false)",
        "true",
    )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_inventory(prefix[0], 700, 508)
    if len(prefix[1]) != 73375 or sha256(prefix[1]).hexdigest() != PARENT_SHA256:
        raise ValueError("Unexpected operation law transcript.")
    source = (HERE / "DyadicExact.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 20, 15)
    module, expected = assemble(prefix, suffix)
    check_inventory(module, 720, 523)
    return module, expected


if __name__ == "__main__":
    verify(*replay())
