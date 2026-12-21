"""Replay the joint step-three and step-nine compact verdict extension."""

from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PRIMARY = runpy.run_path(str(HERE.parent / "rational-three-range-verdict/replay.py"))
PARENT = PRIMARY["PARENT"]
EXTENSION = PRIMARY["EXTENSION"]
FAMILY = PRIMARY["FAMILY"]
ROUNDING = PRIMARY["ROUNDING"]
compact = PRIMARY["compact"]
assemble = PRIMARY["assemble"]
check_inventory = PRIMARY["check_inventory"]
check_prefix = PRIMARY["check_prefix"]
checked_stage = PRIMARY["checked_stage"]
verify = PRIMARY["verify"]
branch = PRIMARY["branch"]

SIBLINGS = (
    (
        "rational-nine-next", "NineNext.lean",
        5, 14, 67321,
        "e5f45ddc7bf132a297bb91f38f43405e41da6f3d1022b1f4a4773549c00f3256",
        595, "286e2816b6e1fcb975f9f688a62390c40e0ca58a3b3c348d421ce1411ed75f95",
    ),
    (
        "rational-three-427-arithmetic", "Three427Arithmetic.lean",
        5, 151, 337045,
        "a4eb9c399415c4a7e075140c4c2549ddcedd3d962292658d59f457ac6094da5e",
        1288, "0b4d52fbd374fcadded495548d120a7e12fbca0fd00e28731d350695565d2712",
    ),
    (
        "rational-three-427-endpoint", "Three427Endpoint.lean",
        9, 72, 268251,
        "383972adf34a9d3e798bc924c0870d47f316fbf397a36f3be7d886b42768d24c",
        1337, "14489a7effac38abce610bade8433f1e57f5cf39419617242b065508efa87e25",
    ),
    (
        "rational-three-427-geometry", "Three427Geometry.lean",
        8, 61, 120390,
        "6a28599d538a9d12ae9f5e33d7dff350c92faa5a185574971e28419321a282d2",
        1172, "22df400fb745dc9557a4971c39420987486ed5ed4609ec1eb8e457930039d607",
    ),
)


def parents():
    primary = PRIMARY["replay"]()
    check_prefix(
        primary, 1570, 3760, 7546165,
        "f56fe16e2683a907e5431f4e3053091dcf299c1f5337486ab8d6546809e92422",
        181681, "cc4a743bd2e8fe996ad6621bc1cca0176759b8f79a575b0befa7c4de53eeb86e",
    )
    prefix = primary[0][:6883645], primary[1][:171295]
    check_prefix(
        prefix, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffixes = []
    for directory, name, *pins in SIBLINGS:
        _, suffix = branch(directory, name, PARENT, prefix)
        check_prefix(suffix, *pins)
        suffixes.append(suffix)
    joint = assemble(primary, *suffixes)
    check_prefix(
        joint, 1597, 4058, 8339172,
        "9d9d7ca73b46cd24fc5d35d48d1da795607799b7f2480e85ee3a67777ad6d2fa",
        186073, "4cf267c439c2ee8b7ebfa3bf05738fa2d51356c6d389a2d308917aca1eb4c050",
    )
    return joint


PRIVATE = (
    "three427RedScalar", "three427RedField", "three427RedEnd", "three427RedMotion",
    "three427RedForward", "three427Box", "three427V", "jointBox", "jointWide",
)
PUBLIC = (
    "compactDyadic_three427_reduction", "compactDyadic_three427_verdict",
    "compactDyadic_427_through_joint", "compactDyadic_427_at_joint",
    "compactDyadic_427_joint_cutoff", "compactDyadic_427_joint_mem",
    "compactDyadic_427_joint_bracket", "compactDyadic_427_joint_asym_bracket",
)
REPORTS = PRIMARY["PRIMARY"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, Q, CELL = PRIMARY["B"], PRIMARY["Q"], PRIMARY["CELL"]
U, E = PARENT["UNIT"], PARENT["E"]
AT, LIMIT = PRIMARY["AT"], PRIMARY["LIMIT"]
JOINT, STOP = E+6*U, E+15*U/2


def scalar_grid():
    # These independent errors need not occur at compact endpoints.
    gaps = [i*Q/4 for i in range(-72, 73)]
    errors = [i*Q/4 for i in range(-4, 5)]
    rounded = [4*i*Q for i in range(-5, 6)]
    consistent = misses = 0
    edges = set()
    for gap, a, b, delta in product(gaps, errors, errors, rounded):
        if gap+b-a != delta:
            continue
        consistent += 1
        if (delta < 0) != (gap < 0):
            if not (-2*Q <= gap < 0 and delta == 0):
                raise ValueError("Unexpected scalar disagreement.")
            misses += 1
        if abs(delta-gap) > 2*Q or (gap == 0 and delta != 0):
            raise ValueError("Unexpected scalar gap.")
        if abs(delta-gap) == 2*Q or gap == delta == 0:
            edges.add((gap/Q, a/Q, b/Q, delta/Q))
    if not {(-2,-1,1,0), (2,1,-1,0), (0,0,0,0), (-2,1,-1,-4), (2,-1,1,4)} <= edges:
        raise ValueError("Missing scalar boundary cases.")
    if (consistent, misses) != (731, 36):
        raise ValueError("Unexpected scalar inventory.")


def witnesses():
    # Includes the old tie, the 85-unit drop, both far-field layouts and pairOne.
    for u, v, gap in PRIMARY["examples"]():
        yield 3, u, v, gap
    top = F(28846093658526820158502757384557)
    for k, x, gap in ((2, -18028808536579262599064223365351, -85),
                      (4, -99158446951185944294853228509410, 365)):
        far = F(k, 2)-top
        yield 9, (F(x, B), top-1, far), (F(x+5, B), top, far), gap
    for k, n, h in ((5, 51922968585348276285304963292202, F(1)),
                    (7, 37087834703820197346646402351573, F(1, 2))):
        if not (k*U*n <= E+4*U < JOINT < STOP <= k*U*(n+h)):
            raise ValueError("Unexpected last or next product.")
        for b in (n, n+h):
            yield k, (0, b-h, h-b), (F(1, B), b, h-b), None


def compare(k, p, u, v, gap):
    r = k*U
    if not (compact(r, 33) and all(compact(z, 32) for z in u+v)
            and all(x <= y for x, y in zip(u, v, strict=True)) and u[1] < v[1]):
        raise ValueError("Unexpected compactness or order.")
    lo, hi = (FAMILY["update"](r, z) for z in (u, v))
    a, b = (ROUNDING["update"](ROUNDING["Trace"](p).rn, r, z)[-1] for z in (u, v))
    guards = tuple(r*max(map(abs, z)) for z in (u, v))
    at = max(guards)
    if gap is not None and hi-lo != gap*Q:
        raise ValueError("Unexpected exact gap.")
    miss = gap == -1
    if miss != (at > LIMIT) or (miss and a != b) or (b < a) != (hi < lo and not miss):
        raise ValueError("Unexpected rounded comparison.")
    tests = []
    for c in sorted({at-CELL, at, E+4*U, JOINT-CELL, JOINT, STOP-CELL, STOP, AT, LIMIT-CELL, LIMIT}):
        left, right = (g <= c for g in guards)
        exact = left and right and hi < lo
        rounded = left and right and b < a
        if k in (5, 7) and E+4*U <= c < STOP and (left, right) != tuple(g <= E+4*U for g in guards):
            raise ValueError("Box reduction failed.")
        if exact != (at <= c and hi < lo) or rounded != (exact and not miss):
            raise ValueError("Unexpected guarded verdict.")
        tests.append(f"probe ({c}) {left} {right} {exact} {rounded}".lower())
    return (
        f"let jointP := {p}\n  let p := jointP\n  let r : ℚ := {k}/2^109\n"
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
        "  fits (10^33) r && fields.all (fits (10^32)) &&\n"
        f"  decide (r = {r} ∧ threshold u = {guards[0]} ∧ threshold v = {guards[1]} ∧\n"
        f"    first428E + 6/2^109 = {JOINT} ∧ first428E + 15/2^110 = {STOP} ∧\n"
        f"    first428Step*((first428Lower : ℚ)+1027000) = {AT} ∧\n"
        f"    first428Step*((first428Lower : ℚ)+1027001) = {LIMIT} ∧\n"
        "    0 < r ∧ ordered u v ∧ ¬ordered v u) &&\n"
        f"  decide (h u = {lo} ∧ h v = {hi} ∧ t u = {a} ∧ t v = {b} ∧\n"
        f"    (h v-h u)*2^323 = {(hi-lo)/Q} ∧ (t v-t u)*2^323 = {(b-a)/Q}) &&\n"
        "  reject ⟨r,v,u⟩ && reject ⟨r,u,u⟩ && reject ⟨r,v,v⟩ &&\n  "
        + " &&\n  ".join(tests),
        "true",
    )


def controls():
    scalar_grid()
    for k, low, high, gap in witnesses():
        lo, hi = tuple(map(F, low)), tuple(map(F, high))
        for u, v in ((lo, hi), (EXTENSION["reflect"](hi), EXTENSION["reflect"](lo))):
            for p in (427, 428):
                yield compare(k, p, u, v, gap)


CASES = tuple(controls())


def stage():
    source = (HERE / "Three427Verdict.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 17, 72, 308546,
        "3331cf992ad4a72bd33eb594ee10d1d4a24ca7a035fbb87e5110be09724b82c8",
        2159, "75f7c99e88cf69ea618890f65f5a550e8417883c494fab01769f0800f03c67c8",
    )
    return suffix


def replay():
    joint = parents()
    suffix = stage()
    result = assemble(joint, suffix)
    check_prefix(
        result, 1614, 4130, 8647718,
        "499d8cc5bb2924f69df67b70c2e8f6c3bd7c1ade22096ae419adc8f90effd301",
        188232, "0335dd4fb0c5593a637b4c6c2dbc2ee5bba7bd28c82a4abd02c086fc8a8cbdb4",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Three427Verdict.lean", *joint) != suffix:
        raise ValueError("Inconsistent joint verdict stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
