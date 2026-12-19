"""Replay compact dyadic verdict agreement from 219 bits."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
SHARP = run_path(str(HERE.parent / "rational-dyadic-sharp/replay.py"))
ROUNDING = SHARP["ROUNDING"]
FAMILY = SHARP["FAMILY"]
assemble = SHARP["assemble"]
check_inventory = SHARP["check_inventory"]
verify = SHARP["verify"]
PARENT_SOURCE = "ac8d83fccd666f0da3fcdf997f36f390692eac8bc821c30e0c64bd067a309048"
PARENT_TRANSCRIPT = "a12bf5a8b9a31ac380c0e776fb659b4b35e87fc5e66c42c9c85fb7ec52a1f3fa"
SIBLINGS = (
    ("rational-round-bounds", "RoundBounds.lean", 7, 9),
    ("rational-verdict-margins", "VerdictMargins.lean", 11, 18),
    ("rational-verdict-errors", "VerdictErrors.lean", 16, 10),
)


def parents():
    common = SHARP["replay"]()
    check_inventory(common[0], 763, 595)
    cached = dict(SHARP, replay=lambda: common)
    parts = [common]
    for directory, name, reports, evaluations in SIBLINGS:
        driver = SHARP["load_driver"](directory, cached)
        suffix = SHARP["MINIMUM"]["checked_stage"](driver, name, *common)
        check_inventory(suffix[0], reports, evaluations)
        parts.append(suffix)
    module, expected = assemble(*parts)
    check_inventory(module, 797, 632)
    if sha256(module).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected combined parent source.")
    if len(expected) != 85159 or sha256(expected).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected combined parent transcript.")
    return module, expected


PRIVATE = ("verdict_budget", "verdict_compare", "verdict_flux_order", "verdict_center_order")
PUBLIC = ("compactDyadic_rounded_mono", "compactDyadic_true_verdict")
REPORTS = SHARP["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def control(r, u, v, *, p=219, c=Fraction(1, 3), valid=True):
    if not all(FAMILY["fits"](x, 32) and x.denominator.bit_count() == 1 for x in u + v):
        raise ValueError("Expected compact dyadic states.")
    guards = (0 < r and all(r*abs(x) <= c for x in u + v)
              and all(x <= y for x, y in zip(u, v, strict=True)))
    trace = ROUNDING["Trace"](p)
    h, k = (FAMILY["update"](r, t) for t in (u, v))
    left, right = (ROUNDING["update"](trace.rn, r, t) for t in (u, v))
    pre, post = u[1] - left[3], v[1] - right[3]
    g, j = left[-1], right[-1]
    reverse = p == 212
    if (c > Fraction(1, 3) or guards != valid or (guards and k < h)
            or (guards and j < g) != reverse or (guards and post < pre) != reverse
            or (u[1] == v[1] and valid and (right[0] > left[0] or right[1] < left[1]))):
        raise ValueError(f"Unexpected order at {p} bits for {r}, {u} and {v}.")

    def triple(t):
        return "(" + ", ".join(map(str, t)) + ")"

    return (
        f"let w : Witness := ⟨{r}, {triple(u)}, {triple(v)}⟩\n"
        f"  let s : Claim := ⟨Paper.localFlux, {c}⟩\n"
        "  let ok := decide (0 < w.lam ∧ inBox w.lam s.bound w.u ∧\n"
        "    inBox w.lam s.bound w.v ∧ ordered w.u w.v)\n"
        "  let h := H s.flux w.lam\n"
        f"  let g := HRounded {p} s.flux w.lam\n"
        f"  let f := fun t : Triple ℚ => verdictUpdatePre {p} w.lam t.1 t.2.1 t.2.2\n"
        f"  decide (ok = {str(valid).lower()} ∧ h w.u = {h} ∧ h w.v = {k} ∧\n"
        f"    f w.u = {pre} ∧ f w.v = {post} ∧ g w.u = {g} ∧ g w.v = {j} ∧\n"
        f"    check s w = false ∧ checkRounded {p} s w = {str(reverse).lower()})",
        "true",
    )


def controls():
    zero, one = Fraction(0), Fraction(1)
    t = 2**106
    q = one/t
    a = 19*t*one/16
    for p in (212, 219):
        yield control(q/4, (a, 90*q, -a), (a, 91*q, -a), p=p)
    # Touch the sonic points and cross them with the outer arguments.
    for y in (-one, one):
        yield control(one/3, (-one, y, one), (-one+q, y, one))
        yield control(one/3, (-one, y, one-q), (-one, y, one))
        yield control(one/4, (-one-q, y, one-q), (-one+q, y, one+q), c=one/4 + q)
    n = 10**32
    yield control(1/(3*n*q), (-n*q, (n-1)*q, -n*q), (-n*q, n*q, -n*q))
    top = Fraction(n-1)
    yield control(1/(3*top), (-top, -q, top), (-top, zero, top))
    yield control(1/(3*top), (-top, zero, top), (-top, q, top))
    yield control(one/(10**50+1), (-q, -one, zero), (zero, q, top))
    z = (zero,)*3
    yield control(one, z, z, c=zero)
    yield control(zero, z, z, valid=False)
    yield control(-one, z, z, c=-one, valid=False)
    yield control(one, z, (zero, one, zero), valid=False)
    yield control(one/3, (one, zero, zero), z, valid=False)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "VerdictUpper.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 6, 17)
    return suffix


def replay() -> tuple[bytes, bytes]:
    module, expected = assemble(parents(), stage())
    check_inventory(module, 803, 649)
    return module, expected


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
