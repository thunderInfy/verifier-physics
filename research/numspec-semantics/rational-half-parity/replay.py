"""Check the two neighbor restrictions for exact updates on the 428-bit grid."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-penultimate-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = ("halfParity_square", "halfParity_remainder", "halfParity_obstruction")
PUBLIC = ("compactDyadic_half_parity",)
PRODUCER = PARENT["PRODUCER"]
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", "depends on axioms: [propext, Quot.sound]"
      if name == "halfParity_square" else PRODUCER["STANDARD"]) for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B = 2**106
CUT = F(5, 4)


def control(k, a, b, d, residue, *, compact=True):
    r = F(k, 2**109)
    v = a, b, d = tuple(map(F, (a, b, d)))
    if any(x.denominator.bit_count() != 1 for x in v):
        raise ValueError("Expected power-of-two denominators.")
    if all(PARENT["CLASSIFICATION"]["compact"](x, 32) for x in v) != compact:
        raise ValueError(f"Unexpected compactness for {v}.")
    powers = ", ".join(f"2^{x.denominator.bit_length()-1}" for x in v)
    h = FAMILY["update"](r, v)
    units = h * 2**323
    if units.denominator != 1 or units % 4 != residue:
        raise ValueError(f"Unexpected grid value at {k} for {v}.")
    left, right, high = abs(a) < CUT, abs(d) < CUT, b > 2
    hypotheses = k in (3, 7), compact, residue == 1
    conclusions = left or right, not high or right
    if all(hypotheses) and not all(conclusions):
        raise ValueError(f"Unexpected neighbor at {k} for {v}.")
    diff = FAMILY["flux"](b, d) - FAMILY["flux"](a, b)
    grids = tuple((x * 2**105).denominator == 1 for x in v) + (
        (diff * 2**213).denominator == 1,
        ((diff + a*a/4) * 2**212).denominator == 1,
    )
    if compact and not left and not right and not (grids[0] and grids[2] and grids[3]):
        raise ValueError("Expected a coarse flux difference.")
    if compact and high and left and not right and not (grids[1] and grids[2] and grids[4]):
        raise ValueError("Expected a coarse remainder.")

    return (
        f"let halfParityStep : ℚ := {r}\n"
        f"  let v : Triple ℚ := ({a}, {b}, {d})\n"
        "  let (a, b, d) := v\n"
        "  let h := H Paper.localFlux halfParityStep v\n"
        "  let u : ℚ := h * 2^323\n"
        "  let diff := eval b d Paper.localFlux - eval a b Paper.localFlux\n"
        "  let grid := fun (x : ℚ) (s : ℕ) => decide ((x * 2^s).den = 1)\n"
        "  let step := decide (halfParityStep = 3/2^109 ∨ halfParityStep = 7/2^109)\n"
        "  let hypotheses := (step, decide (CompactStates v), decide (u.num % 4 = 1))\n"
        "  let conclusions := (decide (|a| < 5/4 ∨ |d| < 5/4), decide (2 < b → |d| < 5/4))\n"
        "  let grids := (grid a 105, grid b 105, grid d 105, grid diff 213, grid (diff+a^2/4) 212)\n"
        f"  decide ((a.den, b.den, d.den) = ({powers}) ∧ h = {h} ∧\n"
        f"    u.den = 1 ∧ u.num % 4 = {residue} ∧ grids = {str(grids).lower()} ∧\n"
        f"    hypotheses = {str(hypotheses).lower()} ∧ conclusions = {str(conclusions).lower()})",
        "true",
    )


def controls():
    t = F(1, B)
    x = (10**32-1)*t
    for k in (3, 7):
        for i in (0, 1):
            for j in (0, 1):
                yield control(k, i*t, 3, j*t, k*(i-j) % 4)
        yield control(k, -CUT, 3, -x, 1)
        yield control(k, CUT, -3, t, 1)
        yield control(k, -t, 0, -CUT, 1)
        yield control(k, t, 2-4*t, CUT, 3)
        yield control(k, t, 2, -CUT, 3)
        yield control(k, -x, 2+4*t, CUT, 3)
        yield control(k, CUT-2*t, 3, -CUT, 0)
        yield control(k, CUT, t, -CUT-2*t, 0)
        yield control(k, -CUT-2*t, 3, CUT, 0)
        yield control(k, CUT, 3, CUT+t, 1, compact=False)
    yield control(5, t, 3, 0, 1)
    yield control(5, t, 3, CUT, 1)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "HalfParity.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 4, 30, 37598,
        "de20b98c1a2656a5447646000735beae491cefd062fa78ba26bc74d09070272c",
        570, "dd214a8a4b473939dcfbaac67a7fd086a0832041511cfaa2ecf330892207deba",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_prefix(
        prefix, 1132, 2088, 3732746,
        "6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3",
        126799, "d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3",
    )
    suffix = stage()
    result = assemble(prefix, suffix)
    check_prefix(
        result, 1136, 2118, 3770344,
        "0b16ca0275af7759d5cd55b9a381d13dd68a06c687606c6c6406a68137579237",
        127369, "432300b93e537f3f1c23bdf6c32712d09518e4c19ce7e8511ebe50e2efde9ed3",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "HalfParity.lean", *prefix) != suffix:
        raise ValueError("Inconsistent half parity stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
