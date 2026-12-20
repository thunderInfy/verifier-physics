"""Replay compact dyadic agreement through both half-grid transitions."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PRIMARY = runpy.run_path(str(HERE.parent / "rational-E-verdict/replay.py"))
EXTENSION = PRIMARY["PRIMARY"]
FAMILY = PRIMARY["FAMILY"]
CLASSIFICATION = PRIMARY["CLASSIFICATION"]
ROUNDING = PRIMARY["ROUNDING"]
assemble = PRIMARY["assemble"]
check_inventory = PRIMARY["check_inventory"]
check_prefix = PRIMARY["check_prefix"]
checked_stage = PRIMARY["checked_stage"]
verify = PRIMARY["verify"]


def parents():
    primary = PRIMARY["replay"]()
    check_prefix(
        primary, 1364, 2857, 5340278,
        "270c4322067fc8e7037d3e7f083057c224b35303de0590c79f7df2839bf14dff",
        153863, "8295040420c71f38bcaf7a72e70686f708f4a2ad6b354897e12282b7634ebf4f",
    )
    prefix = primary[0][:4985343], primary[1][:148392]
    check_prefix(
        prefix, 1318, 2691, 4985343,
        "0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348",
        148392, "74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd",
    )
    branch = EXTENSION["PRIMARY"]["PRIMARY"]["PRIMARY"]["PRIMARY"]["branch"]
    _, centers = branch("rational-79-centers", "Centers79.lean", EXTENSION, prefix)
    check_prefix(
        centers, 9, 66, 103458,
        "088c0aeecca11ddac64473608bb59da2e0c8ba152174ddf8c7dcbdc58fcfc106",
        1291, "82f0e33d7c8313cea5c79ba9270d2551cfdae728dcd27a195dc04ade525f0bdb",
    )
    _, motion = branch("rational-79-motion", "Motion79.lean", EXTENSION, prefix)
    check_prefix(
        motion, 9, 8, 38747,
        "80b615a8329dafcb2206b121f23db250fe487dd4c7380b568ed1f8c20f6ee083",
        1020, "5c62fb3e02512bbba4f2910a5cd0606a53150d65f12a10cb3dcb83ecea760361",
    )
    _, certificate = branch("rational-79-certificate", "Certificate79.lean", EXTENSION, prefix)
    check_prefix(
        certificate, 9, 20, 24758,
        "28152e6671684972291a3ae8a6f3711566b9f2b285325804c5d8bce2f9e2e5d2",
        1678, "4ab2e7c23070ce123ca0e7aad1b3e7c383f4fd8ce1bbf0a49244d10d3a5b6ccf",
    )
    joint = assemble(primary, centers, motion, certificate)
    check_prefix(
        joint, 1391, 2951, 5507241,
        "b5f7f6d6bbc9e31c662d353cb90cc115d7825908d09784da8e4f4c9934c669bc",
        157852, "be3fa4d1aa13f06750cea93145433eaf9ca14b249276cc10e2237d587ae4711e",
    )
    return joint


PRIVATE = tuple("verdict79" + name for name in (
    "Budget", "Positive", "Signed", "Five", "Grid", "Wide",
))
PUBLIC = tuple("compactDyadic_427_" + name for name in (
    "through_79", "at_seven", "at_nine", "cutoff_through_79",
    "mem_through_79", "bracket_through_79",
))
REPORTS = EXTENSION["PRIMARY"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, Q, UNIT, CELL = 2**106, F(1, 2**323), F(1, 2**109), F(1, 2**215)
S = 86538280975580460475508272153669
E, H, T = 3*S*UNIT, F(1, 2), F(57692187317053640317005514769113, 2)
X = -12620165975605483819344956355744


def grid(k, top, mesh, offsets):
    r = k*UNIT
    points = top-mesh, top, top+mesh
    guards = tuple(E+i*UNIT for i in offsets)
    if not (CLASSIFICATION["compact"](r, 33) and all(
            CLASSIFICATION["compact"](z, 32) and r*z == c and
            r*z > c-CELL and ((c < E+3*UNIT) == (z <= top))
            for z, c in zip(points, guards, strict=True))):
        raise ValueError("Unexpected grid product or strict admission.")
    tests = []
    for z, c in zip(points, guards, strict=True):
        tests.append(
            f"probe ({z}) ({c}) {str(c < E+3*UNIT).lower()}"
        )
    return (
        f"let verdict79R : ℚ := {k}/2^109\n"
        "  let probe := fun (z c : ℚ) (inside : Bool) => decide (\n"
        "    z.num.natAbs < 10^32 ∧ z.den < 10^32 ∧ z.den = 2^z.den.log2 ∧\n"
        "    verdict79R*z = c ∧ decide (c < first428E + first428Step) = inside ∧\n"
        "    ¬inBox verdict79R (c-1/2^215) (z,0,0) ∧ inBox verdict79R c (z,0,0))\n  "
        + " &&\n  ".join(tests),
        "true",
    )


def endpoint(p, z, shift):
    r = 9*UNIT
    a, b, d = z
    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    exact = FAMILY["update"](r, z)
    trace = ROUNDING["Trace"](p)
    row = ROUNDING["update"](trace.rn, r, z)
    changed = {x: y for x, (_, y) in trace.rows.items() if x != y}
    if (row != (right, left, right-left, r*(right-left), exact+shift*Q)
            or changed != ({exact: exact+shift*Q} if shift else {})):
        raise ValueError("Unexpected final subtraction or intermediate rounding.")
    return exact, row[-1]


def pair(p, u, v, flip, shifts, gap):
    if flip:
        u, v = EXTENSION["reflect"](v), EXTENSION["reflect"](u)
        shifts = -shifts[1], -shifts[0]
    if not (all(CLASSIFICATION["compact"](x, 32) for x in u+v)
            and all(x <= y for x, y in zip(u, v, strict=True))):
        raise ValueError("Expected ordered compact triples.")
    lo, a = endpoint(p, u, shifts[0])
    hi, b = endpoint(p, v, shifts[1])
    rounded = gap + shifts[1]-shifts[0]
    if not (hi-lo == gap*Q and b-a == rounded*Q and gap*rounded > 0):
        raise ValueError("Incorrect signed gaps.")
    at = E+3*UNIT/2
    tests = []
    for c in (at-CELL, at):
        boxes = tuple(9*UNIT*max(map(abs, z)) <= c for z in (u, v))
        if boxes != ((True, True) if c == at else (not flip, flip)):
            raise ValueError("Incorrect step-nine admission.")
        hit, rounded_hit = all(boxes) and hi < lo, all(boxes) and b < a
        if hit != (c == at and gap < 0) or rounded_hit != hit:
            raise ValueError("Incorrect transition verdict.")
        tests.extend((
            f"decide (inBox r ({c}) u) = {str(boxes[0]).lower()}",
            f"decide (inBox r ({c}) v) = {str(boxes[1]).lower()}",
            f"check ⟨f,{c}⟩ w = {str(hit).lower()}",
            f"checkRounded p ⟨f,{c}⟩ w = {str(rounded_hit).lower()}",
        ))
    return (
        f"let verdict79P := {p}\n  let p := verdict79P\n  let r : ℚ := 9/2^109\n"
        f"  let u : Triple ℚ := {EXTENSION['triple'](u)}\n"
        f"  let v : Triple ℚ := {EXTENSION['triple'](v)}\n"
        "  let w : Witness := ⟨r,u,v⟩\n  let f := Paper.localFlux\n"
        "  let fits := fun (n : ℕ) (z : ℚ) => decide\n"
        "    (z.num.natAbs < n ∧ z.den < n ∧ z.den = 2^z.den.log2)\n"
        "  let trace := fun (z : Triple ℚ) (x e : ℚ) =>\n"
        "    let l := evalRounded p z.1 z.2.1 f\n"
        "    let d := evalRounded p z.2.1 z.2.2 f\n"
        "    let change := r*(d-l)\n"
        "    decide (l = eval z.1 z.2.1 f ∧ d = eval z.2.1 z.2.2 f ∧ RN p (d-l) = d-l ∧\n"
        "      RN p change = change ∧ H f r z = x ∧ z.2.1-change = x ∧\n"
        "      RN p (z.2.1-change) = x+e ∧ HRounded p f r z = x+e)\n"
        "  fits (10^33) r && [u.1,u.2.1,u.2.2,v.1,v.2.1,v.2.2].all (fits (10^32)) &&\n"
        f"  trace u ({lo}) ({a-lo}) && trace v ({hi}) ({b-hi}) &&\n"
        "  decide (0 < r ∧ ordered u v ∧\n"
        f"    (H f r v - H f r u)*2^323 = {gap} ∧\n"
        f"    (HRounded p f r v - HRounded p f r u)*2^323 = {rounded} ∧\n    "
        + " ∧\n    ".join(tests) + ")",
        "true",
    )


def controls():
    seven, nine = E+UNIT/2, E+3*UNIT/2
    asymmetric = F((2**108-1)//5+1, 2**107)
    if not E < seven < asymmetric == E+UNIT < nine < E+3*UNIT < F(13, 32):
        raise ValueError("Unexpected guard order.")
    yield (
        f"let verdict79Seven : ℚ := {seven}\n  let nine : ℚ := {nine}\n"
        f"  decide (first428E = {E} ∧ first428Step = 3/2^109 ∧\n"
        "    verdict79Seven = first428E + 1/2^110 ∧ verdict79Seven < asymmetricGuard ∧\n"
        "    asymmetricGuard = first428E + 1/2^109 ∧ asymmetricGuard < nine ∧\n"
        "    nine = first428E + 3/2^110 ∧ nine < first428E + first428Step ∧\n"
        "    first428E + first428Step < 13/32)",
        "true",
    )
    yield grid(3, F(S), F(1), (-3, 0, 3))
    yield grid(5, F(51922968585348276285304963292201), F(1), (-7, -2, 3))
    yield grid(7, F(74175669407640394693292804703145, 2), H, (-3, H, 4))
    yield grid(9, T, H, (-3, 3*H, 6))
    for x in (X, X+1):
        u, v = (F(x, B), T-H, H-T), (F(x+1, B), T, H-T)
        gap = 9*(B+2)*x-5*B**2+18*T*B+9
        if (gap < 0) != (x == X):
            raise ValueError("Expected a drop then a rise.")
        for p in (427, 428, 429):
            for flip in (False, True):
                yield pair(p, u, v, flip, (0, 0), gap)
    for y in (F(1, B), F(0)):
        u, v = (T-H, T-H, y), (T, T, F(1, B))
        gap = (FAMILY["update"](9*UNIT, v)-FAMILY["update"](9*UNIT, u))/Q
        if gap*Q <= F(3, 8):
            raise ValueError("Expected a large increase.")
        for p in (427, 428, 429):
            loss = int(p == 427)
            for flip in (False, True):
                yield pair(p, u, v, flip, (loss if y else 0, loss), gap)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Verdict79.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 12, 29, 83904,
        "863371ef12a4927e1b2ffd2087ca4be086d47c45ebc6879cbebeeb7b31d10368",
        1421, "0806a34af1eb8dc27fae053e7438f293bf656d779446c0004901d5c161ea5208",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    joint = parents()
    suffix = stage()
    result = assemble(joint, suffix)
    check_prefix(
        result, 1403, 2980, 5591145,
        "1261a664234232d0df0c5401bb24afad8d419c0bd0767f0bc4b7c78ab5812e9f",
        159273, "fb2c8c4b790e159194b30c10a2741f866e397ae0106a99fbabd3d168f0c694d4",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Verdict79.lean", *joint) != suffix:
        raise ValueError("Inconsistent half-grid verdict stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
