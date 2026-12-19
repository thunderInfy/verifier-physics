"""Replay the sharp bound for compact dyadic updates inside the CFL box."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-dyadic-sharp/replay.py"))
FAMILY = PARENT["FAMILY"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
verify = PARENT["verify"]
PARENT_SOURCE = "b90748489c458664eb786837406d1528b322db92966cfbbd5a51d6a6bb31fe64"
PARENT_TRANSCRIPT = "5f330a00e6d446d5a28e661eb1babb057586251e4c1478db60a3be1cf6234f4d"

PRIVATE = ("guard_widen", "guard_range", "guard_sizes")
PUBLIC = (
    "compactDyadic_guarded_update", "dyadicGuardStep", "dyadicGuardTriple",
    "dyadicGuard_fields", "dyadicGuard_exact", "dyadicGuard_ne",
    "compactDyadic_guarded_iff", "compactDyadic_guarded_verdict",
)
REPORTS = PARENT["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

M = Fraction(10**32 - 1)
STEP = Fraction(1, 2**109)
TRIPLE = (M, M, Fraction(-1, 2**106))


def nearest(p, x):
    if not x:
        return Fraction(0)
    unit = Fraction(1)
    while unit > abs(x):
        unit /= 2
    while 2*unit <= abs(x):
        unit *= 2
    # At zero bits the spacing is twice the binade's lower endpoint.
    spacing = 2*unit / 2**p
    return round(x / spacing) * spacing


def compact(r, states):
    for q, digits in [(r, 33)] + [(z, 32) for z in states]:
        if not FAMILY["fits"](q, digits) or q.denominator.bit_count() != 1:
            raise ValueError("Expected compact dyadic fields.")


def triple(u):
    return "(" + ", ".join(map(str, u)) + ")"


def boundary(p):
    compact(STEP, TRIPLE)
    a, b, d = TRIPLE
    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    exact = b - STEP * (right - left)

    def rn(x):
        return nearest(p, x)

    quarter, half = rn(Fraction(1, 4)), rn(Fraction(1, 2))
    # The operation trace rounds both coefficients before multiplying.
    f, g, diff, change, result = PARENT["ROUNDING"]["update"](rn, STEP, TRIPLE)
    if not (0 < STEP and STEP * max(map(abs, TRIPLE)) <= Fraction(1, 3)
            and exact.denominator == 2**323 and exact.numerator % 2 == 1
            and 2**429 < exact.numerator < 2**430
            and (result == exact) == (p >= 430)
            and (p < 429 or (f, g) == (right, left))
            and (p < 430 or (diff, change) == (right-left, STEP*(right-left)))
            and (p != 0 or quarter == half == f == g == 0)):
        raise ValueError(f"Unexpected lower example at {p} bits.")
    return (
        "let r := dyadicGuardStep\n"
        "  let u := dyadicGuardTriple\n"
        f"  let rn := RN {p}\n"
        f"  let flux := evalRounded {p}\n"
        "  let x := flux u.2.1 u.2.2 Paper.localFlux\n"
        "  let y := flux u.1 u.2.1 Paper.localFlux\n"
        f"  decide (r = {STEP} ∧ u = {triple(TRIPLE)} ∧ inBox r (1/3) u ∧\n"
        f"    eval u.2.1 u.2.2 Paper.localFlux = {right} ∧ eval u.1 u.2.1 Paper.localFlux = {left} ∧\n"
        f"    rn (1/4) = {quarter} ∧ rn (1/2) = {half} ∧ x = {f} ∧ y = {g} ∧\n"
        f"    rn (x-y) = {diff} ∧ rn (r * rn (x-y)) = {change} ∧\n"
        f"    H Paper.localFlux r u = {exact} ∧ HRounded {p} Paper.localFlux r u = {result})",
        "true",
    )


def verdict(p, r, c, u, v, failed=None, *, drop=True):
    compact(r, u + v)
    guards = {
        "step": r > 0,
        "u": all(r*abs(z) <= c for z in u),
        "v": all(r*abs(z) <= c for z in v),
        "order": all(x <= y for x, y in zip(u, v, strict=True)),
    }
    if [name for name, ok in guards.items() if not ok] != ([] if failed is None else [failed]):
        raise ValueError("Incorrect guard pattern.")
    exact = tuple(FAMILY["update"](r, t) for t in (u, v))
    rounded = tuple(PARENT["ROUNDING"]["update"](lambda x: nearest(p, x), r, t)[-1]
                    for t in (u, v))
    if (exact[1] < exact[0]) != drop or (rounded[1] < rounded[0]) != drop:
        raise ValueError("Unexpected comparison before applying the guards.")
    # The large negative step exercises rejection even when the updates differ.
    if (exact != rounded) != (failed == "step"):
        raise ValueError("Unexpected update agreement.")
    outcome = str(all(guards.values()) and drop).lower()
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
    for p in (0, 1, 427, 428, 429, 430, 431, 432):
        yield boundary(p)
    one, zero = Fraction(1), Fraction(0)
    a = Fraction(3, 8)
    u, v = (-a, a, -a), (-a, one/2, -a)
    top = (M, M, zero)
    for p in (430, 431):
        yield verdict(p, one, one/2, u, v)
        yield verdict(p, STEP, one/3, TRIPLE, top, drop=False)
        yield verdict(p, one, a, u, v, "v")
        yield verdict(p, one, a, (a, -one/2, a), (a, -a, a), "u")
        yield verdict(p, STEP, one/3, top, TRIPLE, "order")
        yield verdict(p, -Fraction(10**33 - 1), one/3, TRIPLE, top, "step")


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_inventory(prefix[0], 763, 595)
    if sha256(prefix[0]).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected sharp module.")
    if len(prefix[1]) != 81511 or sha256(prefix[1]).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected sharp transcript.")
    source = (HERE / "DyadicGuard.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 11, 20)
    module, expected = assemble(prefix, suffix)
    check_inventory(module, 774, 615)
    return module, expected


if __name__ == "__main__":
    verify(*replay())
