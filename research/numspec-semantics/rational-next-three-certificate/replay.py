"""Verify the exact gaps and ties on the next step-three grid offline."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-427-extension/replay.py"))
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRIMARY"]["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

DEFS = ("nextThreeCertValue", "nextThreeCertSlope", "nextThreeCertOffset", "nextThreeCertTest")
PRIVATE = DEFS + ("nextThreeCertTable", "nextThreeCertResidue", "nextThreeCertGap",
                  "nextThreeCertFaces", "nextThreeCertTies")
PUBLIC = ("compactDyadic_next_three_certificate",)
AXIOMS = dict.fromkeys(DEFS, "depends on axioms: [propext]")
AXIOMS["nextThreeCertTable"] = "depends on axioms: [propext, Quot.sound]"
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", AXIOMS.get(name, PRODUCER["STANDARD"]))
     for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B = 2**106
T = 86538280975580460475508272153670
SCALE = 2**323
STEP = F(3, 2**109)


def units(e, i, j, X):
    c, y = (T-i)*B, (j-T)*B
    return 32*B**2*c - 3*(e*(X**2-y**2) + 2*c*(2*c-X-y))


def endpoint(e, i, j, X):
    def face(a, d):
        return (a*a+d*d)/4 + max(abs(a), abs(d))*(a-d)/2

    x, b, y = F(X, B), F(T-i), F(j-T)
    a, d = (x, y) if e == -1 else (y, x)
    h = b - STEP*(face(b, d)-face(a, b))
    if h*SCALE != units(e, i, j, X):
        raise ValueError("Maximum-speed flux disagrees with integer update.")
    return h


def rows():
    for i in range(1, 4):
        for u in range(i):
            stop = 12-2*(i+u)
            for j in range(i, stop):
                for n in range(10):
                    yield -1, i, u, j, j, n
                    for J in range(j, stop):
                        yield 1, i, u, j, J, n


def closest(e, i, u, j, J, n):
    C = units(e, u, J, n) - units(e, i, j, 0)
    L = 6*((i-u)*B-e*n)
    if L <= 64:
        raise ValueError("Unexpected slope.")
    quotient, residue = divmod(C, L)
    for delta in ((-1, 0, 1) if residue == 0 else (-1, 0)):
        X = -quotient + delta
        lo, hi = endpoint(e, i, j, X), endpoint(e, u, J, X+n)
        gap = (hi-lo)*SCALE
        if gap != C + L*X or gap != residue + delta*L:
            raise ValueError("Unexpected signed gap at a bracketing numerator.")
        yield X, int(gap)


TIES = {
    (1, 3, 0, 3, 4, 0): -3*B//2,
    (1, 3, 0, 3, 5, 0): -3*B,
}
MINIMUM = (-1, 1, 0, 3, 3, 5, -135216064024344469492981675240107)
COMPACT = (-1, 1, 0, 2, 2, 5, -54086425609737787797192670096048)


def flux_case(name, e, i, u, j, J, n, X, *, compact, expected=None):
    lo, hi = endpoint(e, i, j, X), endpoint(e, u, J, X+n)
    gap = (hi-lo)*SCALE
    x, y = F(X, B), F(X+n, B)
    if max(abs(x), abs(y)) > 4 or (expected is not None and gap != expected):
        raise ValueError(f"Unexpected control at {name}.")
    if all(PARENT["CLASSIFICATION"]["compact"](z, 32) for z in (x, y)) != compact:
        raise ValueError(f"Unexpected compactness at {name}.")
    gap_check = "hi = lo" if gap == 0 else "64/2^323 < |hi-lo|"
    return (
        f"let nextThreeCert{name} : ℤ := {X}\n"
        f"  let X := nextThreeCert{name}\n"
        "  let T := (first428Lower : ℚ) + 1\n"
        "  let h := fun (a b : ℕ) (z : ℤ) =>\n"
        "    let x := (z : ℚ)/2^106\n"
        "    let c := T-a\n"
        "    let y := (b : ℚ)-T\n"
        f"    H Paper.localFlux first428Step {'(x,c,y)' if e == -1 else '(y,c,x)'}\n"
        f"  let lo := h {i} {j} X\n"
        f"  let hi := h {u} {J} (X+{n})\n"
        f"  let xs := [(X : ℚ)/2^106, ((X : ℚ)+{n})/2^106]\n"
        "  let fits := xs.all fun x => decide (x.num.natAbs < 10^32 ∧ x.den < 10^32 ∧\n"
        "    x.den = 2^x.den.log2)\n"
        f"  decide (lo = {lo} ∧ hi = {hi} ∧ fits = {str(compact).lower()} ∧\n"
        "    (xs.all fun x => decide (|x| ≤ 4)) = true ∧\n"
        f"    lo*2^323 = nextThreeCertValue ({e}) {i} {j} X ∧\n"
        f"    hi*2^323 = nextThreeCertValue ({e}) {u} {J} (X+{n}) ∧\n"
        f"    (hi-lo)*2^323 = {gap} ∧ {gap_check})",
        "true",
    )


def controls():
    table = tuple(rows())
    if len(table) != 1060 or len(set(table)) != 1060:
        raise ValueError("Unexpected row inventory.")
    samples = {(*row, X): gap for row in table for X, gap in closest(*row)}
    zeros = {key for key, gap in samples.items() if not gap}
    if len(samples) != 2122 or zeros != {(*row, X) for row, X in TIES.items()}:
        raise ValueError("Unexpected bracketing samples or exact roots.")
    if min(abs(g) for g in samples.values() if g) != 65 or samples[MINIMUM] != 65:
        raise ValueError("Unexpected minimum nonzero magnitude.")
    for row, root in TIES.items():
        for delta, label in ((-1, "Before"), (0, "Root"), (1, "After")):
            X = root+delta
            if samples[(*row, X)] != 18*B*delta:
                raise ValueError("Unexpected gap next to a tie.")
            yield flux_case(f"{label}{row[4]}", *row, X, compact=(delta == 0),
                            expected=18*B*delta)
    yield flux_case("Minimum", *MINIMUM, compact=False, expected=65)
    yield flux_case("Negative", *COMPACT, compact=True, expected=-85)
    yield flux_case("Positive", 1, 2, 1, 2, 4, 1, -B, compact=True)
    yield flux_case("Edge", 1, 3, 1, 3, 3, 9, 4*B-9, compact=False)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "NextThreeCertificate.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 10, 10, 19532,
        "7a498a57b66fb54b99c0131fb1d0c8dabf23c631b6d40f42d77aea6d9f127344",
        1021, "dc34e4d2ba71d7f5cf8cabc07cec1856c6afa1d87c51a8983c6d577822396414",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    loader = runpy.run_path
    parent = PARENT["replay"]()
    if runpy.run_path is not loader:
        raise ValueError("Parent did not restore the replay loader.")
    check_prefix(
        parent, 1318, 2691, 4985343,
        "0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348",
        148392, "74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1328, 2701, 5004875,
        "16997e70236a21631715d890db492eef5facbfaa8b6fa26f6b6d385d223559da",
        149413, "97368a5a11e98560773e55bcd4ba58c64d9829b1a67686ccd1b6067eb8a120d6",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "NextThreeCertificate.lean", *parent) != suffix:
        raise ValueError("Inconsistent next step-three stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
