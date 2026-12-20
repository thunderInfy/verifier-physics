"""Replay the sufficient precision bound for compact states at tiny CFL."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
CLASSIFICATION = run_path(str(HERE.parent / "rational-state-classification/replay.py"))
assemble = CLASSIFICATION["assemble"]
verify = CLASSIFICATION["verify"]
check_inventory = CLASSIFICATION["check_inventory"]
check_prefix = CLASSIFICATION["check_prefix"]
FAMILY = CLASSIFICATION["FAMILY"]
ROUNDING = CLASSIFICATION["ROUNDING"]

PRIVATE = (
    "tinyUp_fixed", "tinyUp_scale", "tinyUp_round", "tinyUp_flux", "tinyUp_correction",
    "tinyUp_integer", "tinyUp_stable", "tinyUp_zeroFace", "tinyUp_left", "tinyUp_zero",
    "tinyUp_mono",
)
PUBLIC = ("compactDyadic_tiny_upper",)
REPORTS = CLASSIFICATION["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)
C = F(1, 2**450)


def trace(p, r, z):
    rounding = ROUNDING["Trace"](p)
    values = []

    def record(x):
        values.append(rounding.rn(x))
        return values[-1]

    update = ROUNDING["update"](record, r, z)
    if len(values) != 23 or (values[9], *values[19:]) != update:
        raise ValueError("Unexpected rounded operation sequence.")
    before = z[1] - update[-2]
    exponent = rounding.rows[before][0] if before else 0
    return values, exponent


def control(p, r, u, v, *, c=C, failed=()):
    u, v = (tuple(map(F, z)) for z in (u, v))
    if not all(CLASSIFICATION["compact"](x, 32) for x in u+v):
        raise ValueError("Expected compact dyadic coordinates.")
    guards = {
        "step": r > 0,
        "lower": all(r*abs(x) <= c for x in u),
        "upper": all(r*abs(x) <= c for x in v),
        "order": all(x <= y for x, y in zip(u, v, strict=True)),
    }
    if tuple(k for k, ok in guards.items() if not ok) != failed:
        raise ValueError("Unexpected guards.")
    exact = [FAMILY["update"](r, z) for z in (u, v)]
    traces, exponents = zip(*(trace(p, r, z) for z in (u, v)), strict=True)
    rounded = [t[-1] for t in traces]
    drops = exact[1] < exact[0], rounded[1] < rounded[0]
    verdicts = tuple(all(guards.values()) and drop for drop in drops)
    if any(verdicts):
        raise ValueError("Unexpected refutation.")
    if not failed:
        for z, t in zip((u, v), traces, strict=True):
            if abs(t[-2]) > F(1, 2**333) or (z[1] and t[-1] != z[1]):
                raise ValueError("Unexpected correction or nonzero center change.")

    def triple(z):
        return "(" + ", ".join(map(str, z)) + ")"

    def row(xs):
        return "[" + ", ".join(map(str, xs)) + "]"

    return (
        f"let p := {p}\n  let c : ℚ := {c}\n"
        f"  let w : Witness := ⟨{r}, {triple(u)}, {triple(v)}⟩\n"
        "  let r := w.lam\n  let u := w.u\n  let v := w.v\n"
        "  let g : Claim := ⟨Paper.localFlux,c⟩\n"
        "  let guards := (decide (0 < r), decide (inBox r c u), decide (inBox r c v),\n"
        "    decide (ordered u v))\n"
        "  let face := fun (x y : ℚ) =>\n"
        "    let xx := RN p (x*x)\n    let yy := RN p (y*y)\n"
        "    let total := RN p (xx+yy)\n    let jump := RN p (y-x)\n"
        "    let prod := RN p (max |x| |y| * jump)\n"
        "    [xx, yy, total, RN p (1/4), RN p (RN p (1/4)*total), jump, prod,\n"
        "      RN p (1/2), RN p (RN p (1/2)*prod), evalRounded p x y g.flux]\n"
        "  let trace : Triple ℚ → List ℚ × ℤ := fun z =>\n"
        "    let (a,b,d) := z\n    let j := center214J p r a b d\n"
        "    (face b d ++ face a b ++ [center214D p a b d, j, HRounded p g.flux r z],\n"
        "      if b-j = 0 then 0 else binaryExponent (b-j))\n"
        "  let results := [u, v].map trace\n"
        f"  decide (guards = {str(tuple(guards.values())).lower()} ∧ r.den = {r.denominator}) &&\n"
        "  decide ([u.1,u.2.1,u.2.2,v.1,v.2.1,v.2.2].all (fun x => RN p x == x) = true) &&\n"
        f"  decide ([u,v].map (H g.flux r) = {row(exact)}) &&\n"
        f"  decide (results.map Prod.fst = {row(map(row, traces))}) &&\n"
        f"  decide (results.map Prod.snd = {row(exponents)}) &&\n"
        f"  decide ((check g w, checkRounded p g w) = {str(verdicts).lower()})",
        "true",
    )


def controls():
    m, q = F(10**32 - 1), F(1, 2**106)
    r = C/m
    if r.denominator < 10**33 or r.denominator.bit_count() == 1:
        raise ValueError("Expected a large nondyadic denominator.")
    for p in (107, 213, 214):
        # The correction approaches the same power of two from both sides.
        for b in (-q, q, -1, 1, -2**106, 2**106):
            yield control(p, r, (-m, b, -m), (m, b, m))
        yield control(p, r, (-m, -m, -q), (q, m, m))
        yield control(p, r, (-m, -q, -q), (m, 0, q))
        yield control(p, r, (-m, 0, -q), (m, q, q))
        yield control(p, r, (-m, 0, -m), (-q, 0, -q))
        yield control(p, r, (q, 0, q), (m, 0, m))
        yield control(p, r, (-m, 0, -q), (q, 0, m))
        yield control(p, C/2, (-1, 1-q, -1), (1, 1+q, 1), c=C*3/4)
        yield control(p, C/q, (-q, 0, 0), (0, 0, q))
    zero = (0, 0, 0)
    yield control(107, F(10**100, 3), zero, zero, c=F(0))
    yield control(107, F(0), zero, (0, 1, 0), failed=("step",))
    yield control(213, -C, (-1, 0, 0), (1, 0, 0), failed=("step",))
    yield control(107, C, (0, 1, 0), zero, failed=("order",))
    yield control(213, C, (-2, 0, 0), zero, failed=("lower",))
    yield control(214, C, zero, (0, 0, 2), failed=("upper",))
    yield control(107, C, zero, zero, c=-C, failed=("lower", "upper"))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "TinyUpper.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 12, 49, 238914,
        "ba6cd561822002748e916e74b5d06947d8678e90e57983cde1aebd7688c85eff",
        1506, "57db794f7026cc60cc6268a496f17050467452af9ae8b84a2923aad40ddc05ee",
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
        result, 980, 1375, 2557779,
        "953869688b17bc46cf8d552f6de38b29e3f48b160cba52591547c45daa471fb1",
        108245, "5e3c81d3237baceeda68e20091e49aa277d8740762d1cc850f64dc7354eccee4",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=2400)
