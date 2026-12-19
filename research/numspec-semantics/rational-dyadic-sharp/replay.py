"""Replay the sharp uniform bound for operation-rounded local updates."""

from fractions import Fraction
from functools import cache
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
REVERSAL = run_path(str(HERE.parent / "rational-operation-reversal/replay.py"))
LAW = REVERSAL["LAW"]
MINIMUM = REVERSAL["MINIMUM"]
load_driver = MINIMUM["SATURATION"]["load_driver"]
check_inventory = REVERSAL["check_inventory"]
assemble = REVERSAL["assemble"]
verify = REVERSAL["verify"]
ROUNDING = REVERSAL["ROUNDING"]
FAMILY = ROUNDING["FAMILY"]
PARENT_SOURCE = "a98350810b0c969a4f207ef9eace0790c1e702bff3f16dcfa32bf3943df609d5"
PARENT_TRANSCRIPT = "e380143c9314fb918309e3956a4b81d1c51cdab84b91db916e9bffa92dd712c8"
SIBLINGS = (
    ("rational-scaled-integer", "ScaledInteger.lean", 2, 3),
    ("rational-dyadic-exact", "DyadicExact.lean", 20, 15),
    ("rational-dyadic-lower", "DyadicLower.lean", 8, 4),
)


def parents():
    # Let the full reversal driver compute the law inside its own cache scope.
    with patch.dict(LAW, replay=cache(LAW["replay"])):
        reversal = REVERSAL["replay"]()
        common = LAW["replay"]()
        check_inventory(common[0], 700, 508)
        check_inventory(reversal[0], 726, 559)
        if not all(full.startswith(prefix) for full, prefix in zip(reversal, common, strict=True)):
            raise ValueError("Inconsistent operation law prefix in the reversal replay.")
        parts = [reversal]
        for directory, name, reports, evaluations in SIBLINGS:
            driver = load_driver(directory, LAW)
            suffix = MINIMUM["checked_stage"](driver, name, *common)
            check_inventory(suffix[0], reports, evaluations)
            parts.append(suffix)
    module, expected = assemble(*parts)
    check_inventory(module, 756, 581)
    if sha256(module).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected combined parent source.")
    if len(expected) != 80735 or sha256(expected).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected combined parent transcript.")
    return module, expected


PRIVATE = ("sharp_state", "sharp_flux", "sharp_scaled", "sharp_finish")
PUBLIC = ("compactDyadic_update_iff", "compactDyadic_verdict", "compactDyadic_sound")
REPORTS = MINIMUM["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def boundary(p, r):
    m = Fraction(10**32 - 1)
    u = (Fraction(-1, 2**106), m, -m)
    trace = ROUNDING["Trace"](p)
    right, left, diff, change, result = ROUNDING["update"](trace.rn, r, u)
    exact = FAMILY["update"](r, u)
    box = all(r*abs(z) <= Fraction(1, 3) for z in u)
    # At both precisions the flux difference is exact. Test the actual final scale.
    scale = 2**214 * r.denominator
    product = r * diff
    if not (box == (r < 0) and FAMILY["fits"](r, 33) and r.denominator.bit_count() == 1
            and diff == FAMILY["flux"](*u[1:]) - FAMILY["flux"](*u[:2])
            and product.denominator == exact.denominator == scale
            and abs(product.numerator).bit_length() == abs(exact.numerator).bit_length() == 538
            and (change == product) == (result == exact) == (p == 538)
            and (p == 537 or all(t == y for t, (_, y) in trace.rows.items()))):
        raise ValueError(f"Unexpected boundary update at {p} bits for {r}.")
    return (
        "let u := dyadicLowerTriple\n"
        f"  let r : ℚ := {r}\n"
        f"  let f := evalRounded {p}\n"
        "  let a := f u.2.1 u.2.2 Paper.localFlux\n"
        "  let b := f u.1 u.2.1 Paper.localFlux\n"
        f"  let d := RN {p} (a - b)\n"
        f"  decide (u = ({u[0]}, {m}, {-m}) ∧ r.den = {r.denominator} ∧\n"
        f"    a = {right} ∧ b = {left} ∧ d = {diff} ∧ RN {p} (r*d) = {change} ∧\n"
        f"    H Paper.localFlux r u = {exact} ∧ HRounded {p} Paper.localFlux r u = {result} ∧\n"
        f"    decide (inBox r (1/3) u) = {str(box).lower()})",
        "true",
    )


def verdict(p, r, u, v, c, expected):
    for q, digits in [(r, 33)] + [(z, 32) for z in u + v]:
        if not FAMILY["fits"](q, digits) or q.denominator.bit_count() != 1:
            raise ValueError("Expected compact dyadic fields.")
    trace = ROUNDING["Trace"](p)
    exact = tuple(FAMILY["update"](r, t) for t in (u, v))
    rounded = tuple(ROUNDING["update"](trace.rn, r, t)[-1] for t in (u, v))
    guards = (r > 0 and all(r*abs(z) <= c for z in u + v)
              and all(x <= y for x, y in zip(u, v, strict=True)))
    if exact != rounded or (guards and exact[1] < exact[0]) != expected:
        raise ValueError(f"Unexpected verdict at {p} bits for {r} and {c}.")

    def triple(t):
        return "(" + ", ".join(map(str, t)) + ")"

    outcome = str(expected).lower()
    return (
        f"let w : Witness := ⟨{r}, {triple(u)}, {triple(v)}⟩\n"
        f"  let s : Claim := ⟨Paper.localFlux, {c}⟩\n"
        "  let h := H s.flux w.lam\n"
        f"  let g := HRounded {p} s.flux w.lam\n"
        f"  decide (h w.u = {exact[0]} ∧ h w.v = {exact[1]} ∧\n"
        f"    g w.u = {rounded[0]} ∧ g w.v = {rounded[1]} ∧\n"
        f"    check s w = {outcome} ∧ checkRounded {p} s w = {outcome})",
        "true",
    )


def controls():
    n = Fraction(10**33 - 1)
    one, zero = Fraction(1), Fraction(0)
    a = Fraction(3, 8)
    u, v = (-a, a, -a), (-a, one/2, -a)
    tiny = Fraction(1, 2**106)
    for p in (537, 538):
        for step in (n, n/2**109, -n/2**109):
            yield boundary(p, step)
        yield verdict(p, one, u, v, one/2, True)
        yield verdict(p, one, u, v, one/3, False)
        yield verdict(p, zero, u, v, -one, False)
        yield verdict(p, one/2**109, (-tiny, zero, zero), (zero, tiny, one/2), one/3, False)


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = parents()
    source = (HERE / "DyadicSharp.lean").read_text(encoding="utf-8")
    suffix = REVERSAL["FAMILY"]["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 7, 14)
    module, expected = assemble(prefix, suffix)
    check_inventory(module, 763, 595)
    return module, expected


if __name__ == "__main__":
    verify(*replay())
