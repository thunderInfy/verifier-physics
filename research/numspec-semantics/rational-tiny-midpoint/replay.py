"""Check midpoint reversals at small positive CFL bounds."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
CLASSIFICATION = run_path(str(HERE.parent / "rational-state-classification/replay.py"))
FAMILY = CLASSIFICATION["FAMILY"]
ROUNDING = CLASSIFICATION["ROUNDING"]
assemble = CLASSIFICATION["assemble"]
verify = CLASSIFICATION["verify"]
check_inventory = CLASSIFICATION["check_inventory"]
check_prefix = CLASSIFICATION["check_prefix"]

PRIVATE = (
    "tinyMidLeft", "tinyMidStates", "tinyMidTest", "tinyMidRange",
    "tinyMidBox", "tinyMidRound", "tinyMidScale",
)
PUBLIC = ("compactDyadic_tiny_spurious", "compactDyadic_tiny_lower")
REPORTS = CLASSIFICATION["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def midpoint(p, n):
    m = F(2**p)
    b = -m - 1
    a = F(-4) if p == 1 else F(-5) if p == 2 else -m - 5
    u, v = (a, b, b), (a+1, b, b)
    r = F(1, 2**n)
    c = F(1, 10**100) if n == 512 else -a*r
    if not (0 < r < 1/(4*m) and a < a+1 and
            all(CLASSIFICATION["compact"](x, 32) and r*abs(x) <= c for x in u+v)):
        raise ValueError(f"Invalid midpoint inputs at {p} bits.")
    if n == 512 and FAMILY["fits"](r, 33):
        raise ValueError("Expected a step outside the compact budget.")

    rn = ROUNDING["Trace"](p).rn
    f, g = (FAMILY["flux"](x, b) for x in (a, a+1))
    h, k = (FAMILY["update"](r, z) for z in (u, v))
    x, y = (ROUNDING["update"](rn, r, z) for z in (u, v))
    diff = (-4, 0) if p == 1 else (-m, m) if p == 4 else (0, m)
    if not (g-f == (F(1, 4) if p <= 2 else F(7, 4)) and k-h == r*(g-f)
            and x[0] == y[0] and (x[2], y[2]) == diff
            and (x[3], y[3]) == tuple(r*d for d in diff)
            and rn(b) == (-m-2 if p == 1 else -m)
            and (x[4], y[4]) == (-m, -m-2)):
        raise ValueError(f"Unexpected midpoint trace at {p} bits.")

    def pair(s, t):
        return f"({s}, {t})"

    return (
        f"let p := {p}\n  let r : ℚ := {r}\n  let c : ℚ := {c}\n"
        f"  let a : ℚ := {a}\n  let b : ℚ := {b}\n"
        "  let w : Witness := ⟨r, (a,b,b), (a+1,b,b)⟩\n"
        "  let s : Claim := ⟨Paper.localFlux,c⟩\n"
        "  let face := fun z => evalRounded p z b s.flux\n"
        "  let D := fun z => center214D p z b b\n"
        "  let J := fun z => center214J p r z b b\n"
        f"  decide (tinyMidLeft p = a ∧ tinyMidTest p = true ∧ r.den = {r.denominator} ∧\n"
        "    0 < r ∧ inBox r c w.u ∧ inBox r c w.v ∧ ordered w.u w.v) &&\n"
        f"  decide ((eval a b s.flux, eval (a+1) b s.flux) = {pair(f, g)} ∧\n"
        f"    (H s.flux r w.u, H s.flux r w.v) = {pair(h, k)}) &&\n"
        f"  decide (face b = {x[0]} ∧ (face a, face (a+1)) = {pair(x[1], y[1])} ∧\n"
        f"    (D a, D (a+1)) = {pair(x[2], y[2])} ∧ (J a, J (a+1)) = {pair(x[3], y[3])} ∧\n"
        f"    RN p b = {rn(b)} ∧ (HRounded p s.flux r w.u, HRounded p s.flux r w.v) = "
        f"{pair(x[4], y[4])}) &&\n"
        f"  decide ((check s w, checkRounded p s w) = {str((k < h, y[4] < x[4])).lower()})",
        "true",
    )


def controls():
    for p in range(1, 107):
        case = midpoint(p, p+3)
        if p in (1, 2, 3, 4, 5, 32, 33, 64, 65, 96, 97, 105, 106):
            yield case
    for p in (1, 4, 106):
        yield midpoint(p, 512)

    # The largest magnitude at 106 bits fits strictly. Probe both sides of the cutoff.
    limit = 10**32
    if not (2**106 + 5 < limit and FAMILY["fits"](F(limit-1), 32)
            and not FAMILY["fits"](F(limit), 32)):
        raise ValueError("Unexpected state budget.")
    yield (
        "let a := tinyMidLeft 106\n"
        "  let fits := fun z : ℚ => decide (CompactStates (z,0,0))\n"
        f"  decide (a.num.natAbs = {2**106+5} ∧ fits a ∧ fits (-{limit-1}) ∧ "
        f"fits (-{limit}) = false)", "true",
    )

    # Isolate one failed guard per case.
    control = CLASSIFICATION["control"]
    c = F(1, 8)
    yield control(4, c, F(0), (-21, -17, -17), (-20, -17, -17), (0, 0), ("step",))
    yield control(4, c, F(-1), (-1, 0, 0), (1, 0, 0), (1, 1), ("step",))
    yield control(4, c, c, (0, 1, 0), (0, 0, 0), (1, 1), ("order",))
    yield control(4, c, F(1), (0, -2, 0), (0, 0, 0), (1, 1), ("lower",))
    yield control(4, c, F(1), (0, 0, 0), (0, 2, 0), (1, 1), ("upper",))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "TinyMidpoint.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 9, 22, 32820,
        "8e7625cf063103c3db6b29fca5ba7777d423e00a188abdf4b43b554f278fa6a0",
        1043, "25b6075f45b21f7871a82e7ed3c1391daa81a713dddb96180a33ffb1328326ff",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = CLASSIFICATION["replay"]()
    check_prefix(
        parent, 968, 1326, 2318865,
        "8c8482c64b01f2ab18fd71c71e105becca37f1ae39591e073558a079ffac1603",
        106739, "a11b49fb5c5438256eecaf547ea741a8fde4504a2260b151845795436aaf484e",
    )
    result = assemble(parent, stage())
    check_prefix(
        result, 977, 1348, 2351685,
        "eea5b4693c3680efe01c707048e51b60c2c1d47e6f2b93a1822d7c5d9e9dc82c",
        107782, "5fd3f86eab70a0aff6b3b2d6df65641dab6ec3a88704eaed948597fa7bb924ab",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=2400)
