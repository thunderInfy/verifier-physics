"""Replay the unit-gap comparison with exact rational endpoint traces."""

from fractions import Fraction as F
from math import isqrt
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
VERDICT = run_path(str(HERE.parent / "rational-verdict-sharp/replay.py"))
assemble = VERDICT["assemble"]
check_inventory = VERDICT["check_inventory"]
check_prefix = VERDICT["check_prefix"]
verify = VERDICT["verify"]
PRODUCER = VERDICT["SHARP"]["MINIMUM"]["PRODUCER"]

PRIVATE = (
    "stripQuarterError", "stripQuarterRound", "stripQuarterMesh", "stripQuarterGrid",
    "stripQuarterTotal", "stripQuarterBase", "stripQuarterPeriod", "stripQuarterTable",
    "stripQuarterPair", "stripQuarterEndpoint",
)
AXIOMS = {
    **dict.fromkeys(
        ("stripQuarterError", "stripQuarterMesh", "stripQuarterTotal", "stripQuarterBase"),
        "does not depend on any axioms",
    ),
    **dict.fromkeys(
        ("stripQuarterPeriod", "stripQuarterTable"),
        "depends on axioms: [propext, Quot.sound]",
    ),
}
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", AXIOMS.get(name, PRODUCER["STANDARD"]))
     for name in PRIVATE + ("strip214_quarters",)),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def rounded(p, x):
    """Round an exact nonzero Fraction using its actual binade and even integer ties."""
    d = abs(x.numerator).bit_length() - x.denominator.bit_length()
    if abs(x) < F(2)**d:
        d -= 1
    step = F(2)**(d+1-p)
    return step * round(x/step), step


def control(p, t, i, k, ties, meshes):
    s = t-1
    a, c = i-s, k-s
    if not (10**28 < t <= 102*10**30 and 99*t < 100*s and
            max(a, c)*100 < -99*t and max(abs(a), abs(c)) <= s and i+k < 4):
        raise ValueError("Invalid endpoint assumptions.")

    def trace(b):
        flux = VERDICT["FAMILY"]["flux"]
        right, left = flux(F(b), F(c)), flux(F(a), F(b))
        r, u = rounded(p, right)
        l, _ = rounded(p, left)
        arg = r-l
        d, v = rounded(p, arg)
        if not (l == left and 0 < right <= arg < 2**214 and u <= v):
            raise ValueError("Unexpected flux or mesh order.")
        meshes.add((max(1, 4*u), max(1, 4*v)))
        for x, y, step in ((right, r, u), (arg, d, v)):
            if 2*abs(x-y) == step:
                if (y/step) % 2:
                    raise ValueError("Odd index at a tie.")
                ties.add(y > x)
        return [right, left, r, l, arg, d, 4*(d-(right-left)), u, v]

    low, high = trace(s), trace(t)
    gap = high[5]-low[5]
    if not (gap <= 3*t-2 and high[6]-low[6] <= 2*(i+k)):
        raise ValueError("Unexpected unit-gap rise.")

    def row(xs):
        return "[" + ", ".join(map(str, xs)) + "]"

    return (
        f"let p : ℕ := {p}\n  let t : ℚ := {t}\n  let s := t-1\n"
        f"  let a := {i}-s\n  let c := {k}-s\n"
        "  let step := fun x => (2 : ℚ)^(binaryExponent x + 1 - (p : ℤ))\n"
        "  let trace := fun b =>\n"
        "    let R := eval b c Paper.localFlux\n    let L := eval a b Paper.localFlux\n"
        "    let A := RN p R - RN p L\n    let D := RN p A\n"
        "    [R, L, RN p R, RN p L, A, D, 4*(D-(R-L)), step R, step A]\n"
        f"  decide (trace s = {row(low)} ∧ trace t = {row(high)} ∧\n"
        f"    (trace t)[5]! - (trace s)[5]! = {gap} ∧ ({gap} : ℚ) ≤ 3*t-2)",
        "true",
    )


def controls():
    ties, meshes = set(), set()
    for p in (214, 215, 239):
        for m in range(4):
            for i in range(m+1):
                yield control(p, 102*10**30, i, m-i, ties, meshes)
        for t in (10**28+1, 2**106, 2**106+1, isqrt(2**214//3)+1):
            yield control(p, t, 0, 0, ties, meshes)
            yield control(p, t, 0, 2, ties, meshes)
    if ties != {False, True} or meshes != {(1, 1), (1, 2), (2, 2), (2, 4), (4, 4)}:
        raise ValueError("Incomplete tie or mesh coverage.")


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "StripQuarters.lean").read_text(encoding="utf-8")
    suffix = VERDICT["FAMILY"]["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 11, 54, 88667,
        "6ed2f6e6c697d736e8ad22935abb7beeca8f90d4525c4990cf9b0b88d39adfb3",
        1310, "0200fbf04df2b62f0b06e5a680a81f67bdfa4613dab3b195994fa0a215c7f392",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = VERDICT["replay"]()
    check_prefix(
        prefix, 922, 1052, 1681225,
        "6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239",
        100639, "f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878",
    )
    result = assemble(prefix, stage())
    check_prefix(
        result, 933, 1106, 1769892,
        "abfde61ddd5e4d3d84fd14107b2b860a75ab997d287075c7b86d819758ee1060",
        101949, "02b1ebc1d3dec64790aaa2aeb8cd6640c845f23bfc05ca078783d4c0714a723e",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
