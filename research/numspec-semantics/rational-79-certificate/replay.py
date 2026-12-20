"""Check the two half-grid certificates and sample the signed rational gaps."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-427-extension/replay.py"))
FAMILY = PARENT["FAMILY"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRODUCER = PARENT["PRIMARY"]["PRODUCER"]
PRIVATE = ("Steps", "Update", "Slope", "Row", "Table", "Distance", "Gap", "Faces")
AXIOMS = {
    "Steps": "does not depend on any axioms",
    **dict.fromkeys(("Update", "Slope", "Row"), "depends on axioms: [propext]"),
    "Table": "depends on axioms: [propext, Quot.sound]",
}
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.grid79Cert{name}", AXIOMS.get(name, PRODUCER["STANDARD"])) for name in PRIVATE),
    {f"NumSpec.Edge.grid79Cert{name}" for name in PRIVATE},
) + PRODUCER["standard"](("NumSpec.Edge.compactDyadic_79_certificate",))

B, N, Q = 2**106, 10**32, F(1, 2**323)
STEPS = (
    (7, F(74175669407640394693292804703145, 2)),
    (9, F(57692187317053640317005514769113, 2)),
)


def rows(side):
    for m in (1, 2):
        for k in range(m, 9):
            for upper in ((k,) if side == -1 else range(k, 9)):
                for n in range(3):
                    yield m, k, upper, n


def bracket(ell, top, side, row):
    m, k, upper, n = row
    r = F(ell, 8*B)
    a = top.numerator * (B//2)

    def units(i, j, x):
        c, y = a - i*(B//2), j*(B//2) - a
        return 32*B**2*c - ell*(side*(x*x-y*y) + 2*c*(2*c-x-y))

    def state(i, j, x):
        field, center, far = F(x, B), top - F(i, 2), F(j, 2) - top
        if not abs(field) < center or not abs(far) <= center:
            raise ValueError("A bracketing sample left the center branch.")
        return (field, center, far) if side == -1 else (far, center, field)

    offset = units(0, upper, n) - units(m, k, 0)
    slope = ell*(m*B - 2*side*n)
    if slope <= 0:
        raise ValueError("Expected a positive slope.")
    quotient, residue = divmod(offset, slope)
    if min(residue, slope-residue) <= 2**24:
        raise ValueError("Insufficient integer separation.")
    for x, signed in ((-quotient-1, residue-slope), (-quotient, residue)):
        lo, hi = state(m, k, x), state(0, upper, x+n)
        # Evaluate each original local flux with its own maximum speed.
        lower, higher = (FAMILY["update"](r, z) for z in (lo, hi))
        if not (lower == Q*units(m, k, x) and higher == Q*units(0, upper, x+n)
                and (higher-lower)/Q == offset + slope*x == signed
                and abs(higher-lower) > F(1, 2**299)):
            raise ValueError(f"Flux mismatch at {(ell, side, row, x)}.")
        yield lo, hi, signed


def sample(ell, side, lo, hi, signed):
    def triple(z):
        return "(" + ", ".join(map(str, z)) + ")"

    compact = all(CLASSIFICATION["compact"](x, 32) for x in lo + hi)
    index = 0 if side == -1 else 2
    inside = max(abs(lo[index]), abs(hi[index])) <= 4
    field = "1" if side == -1 else "2.2"
    return (
        f"let grid79CertLo : Triple ℚ := {triple(lo)}\n"
        f"  let grid79CertHi : Triple ℚ := {triple(hi)}\n"
        f"  let grid79CertH := H Paper.localFlux (({ell} : ℚ)/2^109)\n"
        "  let grid79CertD := (grid79CertH grid79CertHi - grid79CertH grid79CertLo) * 2^323\n"
        "  let grid79CertFields := [grid79CertLo.1, grid79CertLo.2.1, grid79CertLo.2.2,\n"
        "    grid79CertHi.1, grid79CertHi.2.1, grid79CertHi.2.2]\n"
        "  (grid79CertD.num, decide (grid79CertD.den = 1 ∧\n"
        f"    decide (|grid79CertLo.{field}| ≤ 4 ∧ |grid79CertHi.{field}| ≤ 4) = {str(inside).lower()} ∧\n"
        "    grid79CertFields.all (fun z => decide (z.num.natAbs < 10^32 ∧ z.den < 10^32 ∧\n"
        f"      z.den = 2^z.den.log2)) = {str(compact).lower()}))",
        f"({signed}, true)",
    )


def controls():
    for ell, top in STEPS:
        if not (top.denominator == 2 and 4*(top-10) > N > 2*top and 3*(top-3) > B
                and CLASSIFICATION["compact"](F(ell, 8*B), 33)):
            raise ValueError("Unexpected half-grid parameters.")
        for side, count, minimum in (
            (-1, 45, 81129638414606681695789005144064),
            (1, 192, 52734264969494343102262853343701),
        ):
            distances = {}
            for row in rows(side):
                below, above = bracket(ell, top, side, row)
                if not below[2] < 0 < above[2]:
                    raise ValueError("The adjacent integers must straddle the root.")
                distances[row] = min(-below[2], above[2])
                # Include both signs at a tie of speeds, a moving far field
                # and the minimum over the unrestricted right-hand rows.
                if row in ((1, 1, 1 if side == -1 else 2, 0), (2, 2, 2, 2)) or (
                        side == 1 and distances[row] == minimum):
                    yield sample(ell, side, *below)
                    yield sample(ell, side, *above)
            if len(distances) != count or min(distances.values()) != minimum:
                raise ValueError(f"Unexpected row count or minimum at {(ell, side)}.")


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Certificate79.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 9, 20, 24758,
        "28152e6671684972291a3ae8a6f3711566b9f2b285325804c5d8bce2f9e2e5d2",
        1678, "4ab2e7c23070ce123ca0e7aad1b3e7c383f4fd8ce1bbf0a49244d10d3a5b6ccf",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1318, 2691, 4985343,
        "0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348",
        148392, "74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1327, 2711, 5010101,
        "ff556ee85492274298b7a86afd9a0c5e899f537b88cfab4db9127c35dccb4aab",
        150070, "5b432e92538e2facc795a0ab34bc50e9530ee22a0adc26ecd8bcefa8838d3430",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Certificate79.lean", *parent) != suffix:
        raise ValueError("Inconsistent half-grid certificate stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
