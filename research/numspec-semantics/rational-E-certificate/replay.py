"""Replay exact separation for the reduced step-three integer cases."""

from fractions import Fraction
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-428-directions/replay.py"))
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

DEFS = ("eCertValue", "eCertSlope", "eCertOffset", "eCertTest")
PRIVATE = DEFS + ("eCertTable", "eCertResidue", "eCertGap", "eCertFaces")
PUBLIC = ("compactDyadic_E_certificate",)
AXIOMS = dict.fromkeys(DEFS, "depends on axioms: [propext]")
AXIOMS["eCertTable"] = "depends on axioms: [propext, Quot.sound]"
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", AXIOMS.get(name, PRODUCER["STANDARD"]))
     for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B = 2**106
S = 86538280975580460475508272153669
SCALE = 2**323
MINIMA = {
    (1, -1): (28, 665),
    (1, 1): (182, 32451855365842672678315602055801),
    (2, -1): (7, 64903710731685345356631204115139),
    (2, 1): (49, 16225927682921336339157801028640),
}


def units(e, i, k, X):
    # Compute the two faces separately at scale 4 B² with center speed.
    b, y = (S-i)*B, (k-S)*B
    a, d = (X, y) if e == -1 else (y, X)

    def face(u, v):
        return u*u + v*v + 2*b*(u-v)

    return (S-i)*SCALE - 3*(face(b, d) - face(a, b))


def distance(e, i, k, K, n):
    def gap(X):
        return units(e, 0, K, X+n) - units(e, i, k, X)

    C = gap(0)
    L = gap(1) - C
    if L <= 0 or L != 6*(i*B-e*n):
        raise ValueError("Unexpected gap slope.")
    quotient, residue = divmod(C, L)
    if gap(-quotient) != residue or gap(-quotient-1) != residue-L:
        raise ValueError("Incorrect bracketing numerators.")
    return min(residue, L-residue), k, K, n, C, L, -quotient, residue


def nearest(i, e):
    rows = [
        distance(e, i, k, K, n)
        for k in range(i, 7-2*i)
        for K in range(k, k+1 if e == -1 else 9)
        for n in range(7)
    ]
    best, k, K, n, C, L, X, r = min(rows)
    if (len(rows), best) != MINIMA[i, e] or best <= 64:
        raise ValueError("Unexpected row count or minimum.")
    return (
        f"let eCertSign : ℤ := {e}\n"
        f"  let eCertC := eCertOffset eCertSign {i} {k} {K} {n}\n"
        f"  let eCertL := eCertSlope eCertSign {i} {n}\n"
        f"  let eCertX : ℤ := {X}\n"
        f"  let eCertDiff := fun z : ℤ => eCertValue eCertSign 0 {K} (z+{n}) - "
        f"eCertValue eCertSign {i} {k} z\n"
        f"  decide (eCertC = {C} ∧ eCertL = {L} ∧ eCertC % eCertL = {r} ∧\n"
        f"    -(eCertC / eCertL) = eCertX ∧ eCertDiff eCertX = {r} ∧\n"
        f"    eCertDiff (eCertX-1) = {r-L} ∧ min {r} (eCertL-{r}) = {best} ∧\n"
        f"    eCertTest eCertSign {i} {k} {K} {n} = true)",
        "true",
    )


def flux_case(e, i, k, K, n, X):
    def face(u, v):
        return (u*u + v*v)/4 + max(abs(u), abs(v))*(u-v)/2

    def endpoint(j, m, Z):
        x, b, y = Fraction(Z, B), Fraction(S-j), Fraction(m-S)
        a, d = (x, y) if e == -1 else (y, x)
        h = b - Fraction(3, 8*B)*(face(b, d) - face(a, b))
        if abs(x) > 4 or h*SCALE != units(e, j, m, Z):
            raise ValueError("Flux and integer controls disagree.")
        return h

    lower, upper = endpoint(i, k, X), endpoint(0, K, X+n)
    if abs(upper-lower)*SCALE <= 64:
        raise ValueError("Insufficient flux separation.")
    return (
        f"let eCertX : ℤ := {X}\n"
        f"  let eCertH := fun (j m : ℕ) (z : ℤ) =>\n"
        f"    let b := (first428Lower : ℚ) - j\n"
        f"    let y := (m : ℚ) - first428Lower\n"
        f"    let x := (z : ℚ)/2^106\n"
        f"    H Paper.localFlux first428Step {'(x,b,y)' if e == -1 else '(y,b,x)'}\n"
        f"  let eCertLo := eCertH {i} {k} eCertX\n"
        f"  let eCertHi := eCertH 0 {K} (eCertX+{n})\n"
        f"  decide (eCertLo = {lower} ∧ eCertHi = {upper} ∧\n"
        f"    eCertLo*2^323 = eCertValue ({e}) {i} {k} eCertX ∧\n"
        f"    eCertHi*2^323 = eCertValue ({e}) 0 {K} (eCertX+{n}) ∧\n"
        f"    (eCertHi-eCertLo)*2^323 = {(upper-lower)*SCALE} ∧ "
        f"64/2^323 < |eCertHi-eCertLo|)",
        "true",
    )


def controls():
    for i, e in MINIMA:
        yield nearest(i, e)
    for row in (
        (-1, 1, 1, 1, 5, 0),
        (-1, 1, 4, 4, 0, -4*B),
        (-1, 2, 2, 2, 3, -319109911097452948003436753566647),
        (1, 1, 1, 8, 6, 4*B-6),
        (1, 1, 2, 8, 3, -1),
        (1, 2, 2, 7, 2, -4*B),
        (1, 2, 2, 2, 0, 4*B),
    ):
        yield flux_case(*row)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "ECertificate.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 9, 11, 15179,
        "a0275982b753dd0639e522d90e951d804eb1fe465a0e3c33e250732865af75f7",
        843, "366901ae03826ea86d4cff3fca4388fdc03b53a4e7cdae9d8f6428dc9ffec3d9",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1294, 2573, 4698121,
        "ff1c1301880f62a68dfb1cc03d738f02a83a7502f9435f658bfc6810a343eaa6",
        145229, "cd67216883435257e76060b7dacfb96a18cd364ed82b88e00bd586573978f9e7",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1303, 2584, 4713300,
        "a9aaf23a188801b279f9dc1fbc33b5d1451220dd39bd9693c13b2bfee99eebb3",
        146072, "e1c3eade6ee5c9c9c582acf59f7108de93901dd5118bfdd091d733e9aa69f27b",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "ECertificate.lean", *parent) != suffix:
        raise ValueError("Inconsistent certificate stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
