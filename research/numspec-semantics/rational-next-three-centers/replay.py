"""Check the next step-three center reduction and signed fixed-neighbor gaps."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
_loader = runpy.run_path
PARENT = runpy.run_path(str(HERE.parent / "rational-427-extension/replay.py"))
if runpy.run_path is not _loader:
    raise ValueError("Parent load changed the replay loader.")
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRIMARY"]["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("nextThreeCenters_" + name for name in (
    "change", "sum", "near", "deficit", "inside", "branch", "floor", "rows",
))
PUBLIC = ("compactDyadic_next_three_sign", "compactDyadic_next_three_centers")
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

T = 86538280975580460475508272153670
R, LIMIT, SMALL = F(3, 2**109), F(64, 2**323), F(5, 2)
ROWS = [(i, u, j) for i, u, last in ((1, 0, 9), (2, 0, 7), (2, 1, 5), (3, 0, 5), (3, 1, 3))
        for j in range(i, last+1)]


def flux(a, b):
    return (a*a+b*b)/4 + max(abs(a), abs(b))*(a-b)/2


def compact(x):
    return (abs(x.numerator) < 10**32 and x.denominator < 10**32
            and x.denominator.bit_count() == 1)


def control(index, fields, row, reflected, expected):
    a, s, t, d = fields = tuple(map(F, fields))
    lo = s - R*(flux(s, d)-flux(a, s))
    hi = t - R*(flux(t, d)-flux(a, t))
    gap = hi-lo
    w = 2*gap/R
    fits = list(map(compact, fields))
    box = max(map(abs, fields)) <= T
    small = min(map(abs, fields)) < SMALL
    signed, absolute = gap <= LIMIT, abs(gap) <= LIMIT
    inputs = all(fits) and box and s < t and small and signed
    i, u, j = row
    cover = row in ROWS
    if (cover, inputs, signed, absolute) != expected:
        raise ValueError(f"Unexpected control flags at {index}.")
    if inputs and not (cover and (s > 0 or t < 0) and -F(31, 3) <= w):
        raise ValueError(f"Unexpected fixed-neighbor gap at {index}.")
    if cover:
        x = a if abs(a) < abs(d) else d
        x = -x if reflected else x
        if w != (i-u)*(2*(i+u)+j+x-F(26, 3)):
            raise ValueError(f"Unexpected center coefficient at {row}.")

    p = f"nextThreeCenters{index}"
    left, right = (f"(-{p}T)", f"(-{p}S)") if reflected else (f"{p}S", f"{p}T")
    outer = f"{T}-{j}" if reflected else f"{j}-{T}"
    return (
        f"let {p}A : ℚ := {a}\n  let {p}S : ℚ := {s}\n"
        f"  let {p}T : ℚ := {t}\n  let {p}D : ℚ := {d}\n"
        f"  let {p}Fields := [{p}A, {p}S, {p}T, {p}D]\n"
        f"  let {p}Fits := {p}Fields.map fun {p}X => decide ({p}X.num.natAbs < 10^32 ∧\n"
        f"    {p}X.den < 10^32 ∧ {p}X.den = 2^{p}X.den.log2)\n"
        f"  let {p}Box := {p}Fields.all fun {p}X => decide (|{p}X| ≤ (first428Lower : ℚ)+1)\n"
        f"  let {p}Small := {p}Fields.any fun {p}X => decide (|{p}X| < 5/2)\n"
        f"  let {p}H := fun {p}B => H Paper.localFlux first428Step ({p}A,{p}B,{p}D)\n"
        f"  let {p}Gap := {p}H {p}T - {p}H {p}S\n"
        f"  decide ({p}Fits = {str(fits).lower()} ∧ {p}Box = {str(box).lower()} ∧\n"
        f"    {p}Small = {str(small).lower()} ∧ decide ({p}S < {p}T) = {str(s < t).lower()} ∧\n"
        f"    {p}H {p}S = {lo} ∧ {p}H {p}T = {hi} ∧ {p}Gap = {gap} ∧\n"
        f"    2*{p}Gap/first428Step = {w} ∧\n"
        f"    decide ({p}Gap ≤ 64/2^323) = {str(signed).lower()} ∧\n"
        f"    decide (|{p}Gap| ≤ 64/2^323) = {str(absolute).lower()} ∧\n"
        f"    decide (0 < {p}S ∨ {p}T < 0) = {str(s > 0 or t < 0).lower()} ∧\n"
        f"    decide ({u} < {i} ∧ {i} ≤ {j} ∧ 2*({i}+{u})+{j} ≤ 11) = {str(cover).lower()} ∧\n"
        f"    {left} = {T}-{i} ∧ {right} = {T}-{u} ∧ ({p}A = {outer} ∨ {p}D = {outer}))",
        "true",
    )


def samples():
    # Parameter cover, all sign hypotheses, signed gap, absolute gap.
    x = -F(19, 8)
    for row in ROWS:
        yield row, x, (True, True, True, False)
    # Beyond the cap, an interior speed change, a tie at t and a fixed outer speed.
    for row in ((1, 0, 10), (4, 0, 4), (3, 2, 3), (3, 0, 2), (1, 0, 0), (2, 1, 0)):
        yield row, x, (False, False, False, False)
    yield (1, 0, 9), F(0), (True, False, False, False)
    for x in (-SMALL, SMALL, -SMALL-F(1, 8), SMALL+F(1, 8)):
        yield (2, 0, 2), x, (True, False, True, False)
    yield (2, 0, 2), F(19, 8), (True, True, True, False)
    # A zero gap with a nondyadic field, then two compactness failures on dyadic fields.
    yield (1, 0, 9), -F(7, 3), (True, False, True, True)
    yield (1, 0, 1), F(1, 2**107), (True, False, True, False)
    yield (1, 0, 1), F(10**32+1, 2**106), (True, False, True, False)
    yield (1, 1, 1), F(0), (False, False, True, True)
    yield (1, 0, 2*T+1), F(0), (False, False, False, False)
    yield (2*T, 0, 0), F(0), (False, False, False, False)
    yield (T, 0, 0), F(0), (False, False, False, False)


def controls():
    eps = 2*LIMIT/R
    if 5*T-2/R != F(26, 3) or eps*10**32 >= F(1, 3):
        raise ValueError("Unexpected step-three constants.")
    yield (
        "let nextThreeCentersTop := (first428Lower : ℚ)+1\n"
        f"  decide (nextThreeCentersTop = {T} ∧ first428Step = {R} ∧\n"
        "    5*nextThreeCentersTop-2/first428Step = 26/3 ∧\n"
        f"    (128/2^323)/first428Step = {eps} ∧ {eps}*(10:ℚ)^32 < 1/3)",
        "true",
    )
    rows = [(i, u, j) for i in range(12) for u in range(i) for j in range(i, 12)
            if 2*(i+u)+j <= 11]
    if rows != ROWS or len(rows) != 23:
        raise ValueError("Unexpected parameter cover.")
    yield (
        "let nextThreeCentersRange := List.range 12\n"
        "  let nextThreeCentersRows := nextThreeCentersRange.flatMap fun nextThreeCentersI =>\n"
        "    (List.range nextThreeCentersI).flatMap fun nextThreeCentersU =>\n"
        "      nextThreeCentersRange.filterMap fun nextThreeCentersJ =>\n"
        "        if nextThreeCentersI ≤ nextThreeCentersJ ∧\n"
        "            2*(nextThreeCentersI+nextThreeCentersU)+nextThreeCentersJ ≤ 11 then\n"
        "          some (nextThreeCentersI,nextThreeCentersU,nextThreeCentersJ) else none\n"
        f"  decide (nextThreeCentersRows.length = 23 ∧ nextThreeCentersRows = {rows})",
        "true",
    )
    index = 0
    for row, x, flags in samples():
        i, u, j = row
        for a, d in ((x, j-T), (j-T, x)):
            for reflected in (False, True):
                fields = (-d, u-T, i-T, -a) if reflected else (a, T-i, T-u, d)
                yield control(index, fields, row, reflected, flags)
                index += 1


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "NextThreeCenters.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 10, 170, 404959,
        "d0faec3be7e7f309e3770282cab8f1fc966c315f45a055fa8592e32c8403917b",
        1982, "925ed1d0f789574a0054012ca6b8fe6543aa55bfe6d5afadb508f83cb0714fef",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    loader = runpy.run_path
    parent = PARENT["replay"]()
    if runpy.run_path is not loader:
        raise ValueError("Parent replay changed the replay loader.")
    check_prefix(
        parent, 1318, 2691, 4985343,
        "0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348",
        148392, "74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1328, 2861, 5390302,
        "3045d536ef0ce892436d135508ffb85da975783000dfe4dbcb0cee03f47549f7",
        150374, "63f1fb28066f4955c3a1a8ad5aaf2f3258e1c6002c0beea60d0ac155a5dbac1a",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "NextThreeCenters.lean", *parent) != suffix:
        raise ValueError("Inconsistent step-three center stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
