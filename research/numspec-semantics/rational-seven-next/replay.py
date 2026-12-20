"""Replay compact dyadic verdict agreement through the next step-seven product."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
EXTENSION = PARENT["EXTENSION"]
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
compact = PARENT["CLASSIFICATION"]["compact"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRODUCER = EXTENSION["PRIMARY"]["PRODUCER"]
PRIVATE = tuple("sevenNext" + name for name in (
    "Limits", "Localize", "Sign", "Rows", "Positive", "Centers",
    "Budget", "Split", "Inside", "Short", "Small", "Index", "Outside", "Far", "Motion",
    "Scaled", "Row", "Table", "Gap", "Faces", "Certificate",
    "Cost", "Exclude", "Signed", "Grid", "Box", "Wide",
))
PUBLIC = tuple("compactDyadic_427_" + name for name in (
    "through_seven_next", "at_seven_next", "seven_next_cutoff", "seven_next_mem",
    "seven_next_bracket", "seven_next_asym_bracket",
))
AXIOMS = {
    "sevenNextScaled": "does not depend on any axioms",
    "sevenNextRow": "depends on axioms: [propext]",
    "sevenNextTable": "depends on axioms: [propext, Quot.sound]",
}
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", AXIOMS.get(name, PRODUCER["STANDARD"])) for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, Q, U, CELL = PARENT["B"], PARENT["Q"], PARENT["UNIT"], PARENT["CELL"]
S, E, T = PARENT["S"], PARENT["E"], 37087834703820197346646402351573
R, AT, LIMIT = 7*U, E+4*U, E+6*U
HALF = F(1, 2)
PAIRS = ((1, 0), (2, 0), (2, 1), (3, 0), (3, 1))


def rows(side):
    for m, u in PAIRS:
        for k in range(m, 11):
            for upper in ((k,) if side == -1 else range(k, 11)):
                for n in range(7):
                    yield m, u, k, upper, n


def bracket(side, row):
    m, u, k, upper, n = row

    def units(i, j, x):
        center, far = (2*T-i)*(B//2), (j-2*T)*(B//2)
        return 32*B**2*center - 7*(side*(x*x-far*far) + 2*center*(2*center-x-far))

    def state(i, j, x):
        field, center, far = F(x, B), T-i*HALF, j*HALF-T
        if not max(abs(field), abs(far)) <= center:
            raise ValueError("Unexpected interface speed.")
        return (field, center, far) if side == -1 else (far, center, field)

    offset = units(u, upper, n) - units(m, k, 0)
    slope = 7*((m-u)*B - 2*side*n)
    if slope <= 0:
        raise ValueError("Expected positive slope.")
    below = -offset // slope
    for x in (below, below+1):
        lo, hi = state(m, k, x), state(u, upper, x+n)
        # The independent flux evaluation takes the maximum at each interface.
        a, b = (FAMILY["update"](R, z) for z in (lo, hi))
        gap = offset + slope*x
        if not (a == Q*units(m, k, x) and b == Q*units(u, upper, x+n)
                and b-a == gap*Q and abs(gap) > 2**24 and (gap < 0) == (x == below)):
            raise ValueError(f"Failed rational comparison at {(side, row, x)}.")
        yield lo, hi, gap


def grid(k, top, mesh, offsets):
    r = k*U
    tests = []
    for z, i in zip((top-mesh, top, top+mesh), offsets, strict=True):
        c = E+i*U
        if not (compact(r, 33) and compact(z, 32) and r*z == c and (c < LIMIT) == (z <= top)):
            raise ValueError("Unexpected product or compactness.")
        tests.append(f"probe ({z}) ({c}) {str(c < LIMIT).lower()}")
    return (
        f"let sevenNextR : ℚ := {k}/2^109\n"
        "  let probe := fun (z c : ℚ) (inside : Bool) => decide (\n"
        "    z.num.natAbs < 10^32 ∧ z.den < 10^32 ∧ z.den = 2^z.den.log2 ∧\n"
        "    sevenNextR*z = c ∧ decide (c < first428E + 6/2^109) = inside ∧\n"
        "    ¬inBox sevenNextR (c-1/2^215) (z,0,0) ∧ inBox sevenNextR c (z,0,0) ∧\n"
        "    decide (inBox sevenNextR (first428E + 6/2^109 - 1/2^215) (z,0,0)) = inside)\n  "
        + " &&\n  ".join(tests),
        "true",
    )


def compare(p, u, v, gap):
    if not (u[1] < v[1] and all(x <= y for x, y in zip(u, v, strict=True))):
        raise ValueError("Unexpected order.")
    lo, hi = (FAMILY["update"](R, z) for z in (u, v))
    a, b = (ROUNDING["update"](ROUNDING["Trace"](p).rn, R, z)[-1] for z in (u, v))
    guards = tuple(R*max(map(abs, z)) for z in (u, v))
    at = max(guards)
    if hi-lo != gap*Q or (a < b)-(a > b) != (gap > 0)-(gap < 0):
        raise ValueError("Unexpected signed gap.")
    tests = []
    for c in sorted({AT-CELL, AT, at-CELL, at, LIMIT-CELL}):
        left, right = (g <= c for g in guards)
        exact = left and right and hi < lo
        rounded = left and right and b < a
        if exact != (at <= c and gap < 0) or rounded != exact:
            raise ValueError("Unexpected strict verdict.")
        tests.append(f"probe ({c}) {left} {right} {exact} {rounded}".lower())
    fits = all(compact(z, 32) for z in u+v)
    small = min(map(abs, u+v)) < F(5, 4)
    expr = (
        f"let sevenNextP := {p}\n  let p := sevenNextP\n  let r : ℚ := 7/2^109\n"
        f"  let u : Triple ℚ := {EXTENSION['triple'](u)}\n"
        f"  let v : Triple ℚ := {EXTENSION['triple'](v)}\n"
        "  let w : Witness := ⟨r,u,v⟩\n  let f := Paper.localFlux\n"
        "  let fits := fun (n : ℕ) (z : ℚ) => decide\n"
        "    (z.num.natAbs < n ∧ z.den < n ∧ z.den = 2^z.den.log2)\n"
        "  let fields := [u.1,u.2.1,u.2.2,v.1,v.2.1,v.2.2]\n"
        "  let h := H f r\n  let t := HRounded p f r\n"
        "  let threshold := fun (z : Triple ℚ) => r*max |z.1| (max |z.2.1| |z.2.2|)\n"
        "  let probe := fun (c : ℚ) (l d x y : Bool) => decide (\n"
        "    decide (inBox r c u) = l ∧ decide (inBox r c v) = d ∧\n"
        "    check ⟨f,c⟩ w = x ∧ checkRounded p ⟨f,c⟩ w = y)\n"
        f"  let g : Claim := ⟨f,{at}⟩\n"
        "  let reject := fun (z : Witness) => decide (check g z = false ∧ checkRounded p g z = false)\n"
        "  fits (10^33) r &&\n"
        f"  decide (fields.all (fits (10^32)) = {str(fits).lower()} ∧\n"
        f"    fields.any (fun x => decide (|x| < 5/4)) = {str(small).lower()} ∧\n"
        f"    threshold u = {guards[0]} ∧ threshold v = {guards[1]} ∧\n"
        f"    decide (g.bound < first428E + 6/2^109) = {str(at < LIMIT).lower()} ∧\n"
        "    0 < r ∧ ordered u v ∧ ¬ordered v u) &&\n"
        f"  decide (h u = {lo} ∧ h v = {hi} ∧ t u = {a} ∧ t v = {b} ∧\n"
        f"    (t u-h u)*2^323 = {(a-lo)/Q} ∧ (t v-h v)*2^323 = {(b-hi)/Q} ∧\n"
        f"    (h v-h u)*2^323 = {gap} ∧ (t v-t u)*2^323 = {(b-a)/Q}) &&\n"
        "  reject ⟨r,v,u⟩ && reject ⟨r,u,u⟩ && reject ⟨r,v,v⟩ &&\n  "
        + " &&\n  ".join(tests)
    )
    return (expr, "true"), (a != lo or b != hi)


def controls():
    eps = 2*F(1, 2**299)/R
    triples = [(m, u, j) for m in range(1, 12) for u in range(m) for j in range(m, 12)
               if 2*(m+u)+j <= 11]
    bounds = [F(m-u, 2)*(m+u+j*HALF-F(5, 4)-F(31, 7)) for m, u, j in triples]
    if not (R*T == AT and 5*T-2/R == F(31, 7) and 5*T-2/R+10**32*eps < F(9, 2)
            and len(triples) == 23 and sorted({z[:2] for z in triples}) == list(PAIRS)
            and min(bounds) == -F(75, 28) and eps-min(bounds) < F(11, 4) < F(7*(T-4), B)):
        raise ValueError("Unexpected center or motion bounds.")
    yield grid(3, F(S+1), F(1), (0, 3, 6))
    yield grid(5, F(PARENT["T"]), F(1), (-2, 3, 8))
    yield grid(7, F(T), HALF, (HALF, 4, 15*HALF))
    yield grid(9, F(57692187317053640317005514769113, 2), HALF, (-3, 3*HALF, 6))
    seen = set()
    changed = 0
    for side, count, minimum, moving in (
        (-1, 308, 59495068170711566576911937105896, (1, 0, 1, 1, 2)),
        (1, 1519, 8112963841460668169578900514429, (1, 0, 1, 2, 2)),
    ):
        distances = {}
        for row in rows(side):
            samples = tuple(bracket(side, row))
            distances[row] = min(abs(gap) for _, _, gap in samples)
            for lo, hi, gap in samples:
                fits = all(compact(z, 32) for z in lo+hi)
                small = min(map(abs, lo+hi)) < F(5, 4)
                at = R*max(map(abs, lo+hi))
                if abs(gap) == minimum and (fits or small):
                    raise ValueError("Unexpected minimum inside the restricted rows.")
                keep = fits and small and at == AT
                sample = row in (moving, (2, 0, 2, 2, 5), (2, 1, 2, 2, 0),
                                 (3, 1, 10, 10, 6)) or distances[row] == minimum
                if not (keep or sample):
                    continue
                for u, v in ((lo, hi), (EXTENSION["reflect"](hi), EXTENSION["reflect"](lo))):
                    test, loss = compare(427, u, v, gap)
                    if keep:
                        seen.add((u, v))
                        changed += loss
                    if sample:
                        yield test
                        if row == moving:
                            yield compare(428, u, v, gap)[0]
        if len(distances) != count or min(distances.values()) != minimum:
            raise ValueError("Unexpected certificate inventory.")
    if (len(seen), changed) != (504, 136):
        raise ValueError("Unexpected compact comparison inventory.")
    lo, hi = (F(1-T), F(T), F(0)), (F(1-T), T+HALF, F(0))
    if R*hi[1] != E+15*HALF*U or R*hi[1] <= LIMIT:
        raise ValueError("Unexpected successor.")
    gap = (FAMILY["update"](R, hi)-FAMILY["update"](R, lo))/Q
    yield compare(427, lo, hi, gap)[0]


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "SevenNext.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 33, 53, 200381,
        "a9f281721b03fbc67137b157d602cf689c55fb699cbed075bcb26c60ca60426b",
        3749, "53ead6aa54b5e14b0cbcec9bfcc4bd9524ed6d27d70e61c7b092c42baa471830",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1519, 3546, 7084026,
        "0d3d2ff14ec7b158ea579276deb36e122e8bc8783219817611c3889e58532ed8",
        175044, "6d079c0e64540b3692d3a35251852e30b63b9d8040df2b0505db08229d8cbcac",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "SevenNext.lean", *parent) != suffix:
        raise ValueError("Inconsistent step-seven verdict stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
