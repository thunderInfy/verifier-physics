"""Replay compact verdict agreement at and beyond the step-three boundary."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PRIMARY = runpy.run_path(str(HERE.parent / "rational-427-extension/replay.py"))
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
        primary, 1318, 2691, 4985343,
        "0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348",
        148392, "74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd",
    )
    prefix = primary[0][:4698121], primary[1][:145229]
    check_prefix(
        prefix, 1294, 2573, 4698121,
        "ff1c1301880f62a68dfb1cc03d738f02a83a7502f9435f658bfc6810a343eaa6",
        145229, "cd67216883435257e76060b7dacfb96a18cd364ed82b88e00bd586573978f9e7",
    )
    parent = PRIMARY["PRIMARY"]
    branch = parent["PRIMARY"]["PRIMARY"]["PRIMARY"]["branch"]
    _, arithmetic = branch("rational-E-arithmetic", "EArithmetic.lean", parent, prefix)
    check_prefix(
        arithmetic, 3, 44, 140902,
        "251217394f1ecb150751e0d4078bf74ac757115a9c53f5a3d2d3456c37b28101",
        528, "fe98a4d2e0bf7cfe121242a7c03fe31003fadf4e3b64cbeb81de1f4d2e7d38b5",
    )
    _, centers = branch("rational-E-centers", "ECenters.lean", parent, prefix)
    check_prefix(
        centers, 9, 31, 35071,
        "59a72a6314860cbd128788715279845c135775feef56260a98b5c5f4a6ffd65d",
        1098, "1a4713fb865dfd396f427e82a881967e9c67ee4e099153eb2ba5e2db99089a7d",
    )
    _, motion = branch("rational-E-motion", "EMotion.lean", parent, prefix)
    check_prefix(
        motion, 11, 41, 67239,
        "355c0357ae1b0f888f97befd4111b8831a81df4041bc800e80c72e93d7f897cd",
        1356, "3f3adaf2657ba77be2387c49e8f0a4997320a82d776327097845377cf86fc71d",
    )
    _, certificate = branch("rational-E-certificate", "ECertificate.lean", parent, prefix)
    check_prefix(
        certificate, 9, 11, 15179,
        "a0275982b753dd0639e522d90e951d804eb1fe465a0e3c33e250732865af75f7",
        843, "366901ae03826ea86d4cff3fca4388fdc03b53a4e7cdae9d8f6428dc9ffec3d9",
    )
    joint = assemble(primary, arithmetic, centers, motion, certificate)
    check_prefix(
        joint, 1350, 2818, 5243734,
        "48898d2a238f14dcb3b24087efdb1a54fbb89a4305d71ebf96479a608d37eef5",
        152217, "5c38bf57d6023c5ef176ae02127cd39cca56318d188d47887d69047383d0ca29",
    )
    return joint


PRIVATE = tuple("eVerdict" + name for name in (
    "Budget", "Positive", "Signed", "Drop", "Grid", "Wide",
))
PUBLIC = (
    "compactDyadic_E_verdict", "First428.next_lower", "compactDyadic_428_beyond_E",
    "compactDyadic_427_beyond_E", "compactDyadic_427_at_E",
    "compactDyadic_427_cutoff_beyond_E", "compactDyadic_427_mem_beyond_E",
    "compactDyadic_427_bracket_beyond_E",
)
REPORTS = PRIMARY["PRIMARY"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, S = 2**106, 86538280975580460475508272153669
UNIT, CELL, Q = F(1, 2**109), F(1, 2**215), F(1, 2**323)
E = 3*S*UNIT
X3, X7 = -32451855365842672678315602057626, -39405824372808959680811802498546


def grid(k, s, h, below, above):
    r = k*UNIT
    if not (r*s == E-below*UNIT and r*(s+h) == E+above*UNIT and
            all(CLASSIFICATION["compact"](x, 32) for x in (s, s+h))):
        raise ValueError("Unexpected compact grid products.")
    guard = E if k == 3 else E-2*UNIT
    limit = E+3*UNIT if k == 3 else E+UNIT/2
    if not r*s <= guard < limit <= r*(s+h):
        raise ValueError("Unexpected next guard.")
    return (
        f"let eVerdictR : ℚ := {k}/2^109\n"
        f"  let s : ℚ := {s}\n  let h : ℚ := {h}\n"
        "  let a := eVerdictR*s\n  let b := eVerdictR*(s+h)\n"
        f"  decide (a = {r*s} ∧ b = {r*(s+h)} ∧\n"
        f"    (first428E-a)*2^109 = {below} ∧ (b-first428E)*2^109 = {above} ∧\n"
        f"    a ≤ {guard} ∧ {limit} ≤ b ∧\n"
        "    inBox eVerdictR a (s,0,0) ∧ ¬inBox eVerdictR (b-1/2^215) (s+h,0,0) ∧\n"
        "    inBox eVerdictR b (s+h,0,0))",
        "true",
    )


def endpoint(p, r, z, delta):
    a, b, d = z
    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    diff = right-left
    exact = FAMILY["update"](r, z)
    trace = ROUNDING["Trace"](p)
    row = ROUNDING["update"](trace.rn, r, z)
    changed = {x: y for x, (_, y) in trace.rows.items() if x != y}
    if (row != (right, left, diff, r*diff-delta*Q, exact+delta*Q)
            or changed != ({r*diff: r*diff-delta*Q} if delta else {})):
        raise ValueError("Unexpected correction or final rounding.")
    return exact, row[-1]


def pair(p, k, u, v, flip, shifts, gap):
    r = k*UNIT
    before, at = (E-CELL, E) if k == 3 else (E, E+UNIT/2)
    if flip:
        u, v = PRIMARY["reflect"](v), PRIMARY["reflect"](u)
        shifts = -shifts[1], -shifts[0]
    compact = CLASSIFICATION["compact"]
    if not (compact(r, 33) and all(compact(x, 32) for x in u+v)
            and all(x <= y for x, y in zip(u, v, strict=True))):
        raise ValueError("Expected ordered compact inputs.")
    lo, a = endpoint(p, r, u, shifts[0])
    hi, b = endpoint(p, r, v, shifts[1])
    rounded = gap + shifts[1]-shifts[0]
    if not (hi-lo == gap*Q and b-a == rounded*Q and gap*rounded > 0
            and abs(rounded) == abs(gap)-abs(shifts[1]-shifts[0])):
        raise ValueError("Unexpected exact or rounded gap.")
    tests = []
    for c, name in ((before, "before"), (at, "atGuard")):
        boxes = tuple(r*max(map(abs, z)) <= c for z in (u, v))
        if boxes != ((True, True) if c == at else (not flip, flip)):
            raise ValueError("Incorrect transition boxes.")
        exact_hit = all(boxes) and hi < lo
        rounded_hit = all(boxes) and b < a
        if exact_hit != (c == at and gap < 0) or exact_hit != rounded_hit:
            raise ValueError("Incorrect verdict at the transition.")
        tests.extend((
            f"decide (inBox r {name} u) = {str(boxes[0]).lower()}",
            f"decide (inBox r {name} v) = {str(boxes[1]).lower()}",
            f"check ⟨f,{name}⟩ w = {str(exact_hit).lower()}",
            f"checkRounded p ⟨f,{name}⟩ w = {str(rounded_hit).lower()}",
        ))
    return (
        f"let eVerdictP := {p}\n  let p := eVerdictP\n  let r : ℚ := {k}/2^109\n"
        f"  let u : Triple ℚ := {PRIMARY['triple'](u)}\n"
        f"  let v : Triple ℚ := {PRIMARY['triple'](v)}\n"
        "  let w : Witness := ⟨r,u,v⟩\n  let f := Paper.localFlux\n"
        f"  let before : ℚ := {before}\n  let atGuard : ℚ := {at}\n"
        "  let fits := fun (n : ℕ) (z : ℚ) => decide\n"
        "    (z.num.natAbs < n ∧ z.den < n ∧ z.den = 2^z.den.log2)\n"
        "  let trace := fun (z : Triple ℚ) (x e : ℚ) =>\n"
        "    let l := evalRounded p z.1 z.2.1 f\n"
        "    let d := evalRounded p z.2.1 z.2.2 f\n"
        "    let change := RN p (r*(d-l))\n"
        "    decide (l = eval z.1 z.2.1 f ∧ d = eval z.2.1 z.2.2 f ∧ RN p (d-l) = d-l ∧\n"
        "      r*(d-l)-change = e ∧ H f r z = x ∧ HRounded p f r z = z.2.1-change ∧\n"
        "      HRounded p f r z = x+e)\n"
        "  fits (10^33) r && [u.1,u.2.1,u.2.2,v.1,v.2.1,v.2.2].all (fits (10^32)) &&\n"
        f"  trace u ({lo}) ({a-lo}) && trace v ({hi}) ({b-hi}) &&\n"
        "  decide (0 < r ∧ ordered u v ∧\n"
        f"    (H f r v - H f r u)*2^323 = {gap} ∧\n"
        f"    (HRounded p f r v - HRounded p f r u)*2^323 = {rounded} ∧\n    "
        + " ∧\n    ".join(tests) + ")",
        "true",
    )


def controls():
    asymmetric = F((2**108-1)//5+1, 2**107)
    if not E+UNIT/2 < asymmetric == E+UNIT < E+3*UNIT:
        raise ValueError("Unexpected order of the guard thresholds.")
    yield (
        "let eVerdictUnit : ℚ := 1/2^109\n"
        f"  decide (first428E = {E} ∧ first428Step = 3*eVerdictUnit ∧\n"
        "    first428E + 1/2^110 < asymmetricGuard ∧\n"
        "    asymmetricGuard = first428E + eVerdictUnit ∧\n"
        "    asymmetricGuard < first428E + first428Step ∧\n"
        "    first428E + first428Step = first428Step * (↑(first428Lower+1 : ℕ) : ℚ))",
        "true",
    )
    yield grid(3, F(S), F(1), 0, 3)
    yield grid(5, F(51922968585348276285304963292201), F(1), 2, 3)
    yield grid(7, F(74175669407640394693292804703144, 2), F(1, 2), 3, F(1, 2))
    yield grid(9, F(57692187317053640317005514769112, 2), F(1, 2), 3, F(3, 2))
    for k in (3, 7):
        t, h = (F(S), F(1)) if k == 3 else ((3*S+F(1, 2))/7, F(1, 2))
        base = X3 if k == 3 else X7
        for i in range(2):
            x = base+i
            u, v = (F(x, B), t-h, h-t), (F(x+1, B), t, h-t)
            if k == 3:
                gap = X3+1 + i*6*(B+1)
            else:
                gap = 7*(B+2)*x - 3*B**2 + 14*t*B + 7
            if (gap < 0) != (i == 0):
                raise ValueError("Expected a drop followed by an increase.")
            for p in range(427, 431 if k == 3 else 430):
                loss = int(p <= (428 if k == 3 else 427))
                for flip in (False, True):
                    yield pair(p, k, u, v, flip, (i*loss, (1-i)*loss), gap)
        if k == 7:
            u, v = (F(1, B), t-h, h-t), (F(1, B), t, h-t)
            gap = (FAMILY["update"](7*UNIT, v) - FAMILY["update"](7*UNIT, u))/Q
            if gap >= 0:
                raise ValueError("Expected a drop with equal left fields.")
            for p in (427, 428, 429):
                for flip in (False, True):
                    yield pair(p, k, u, v, flip, (int(p == 427),)*2, gap)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "EVerdict.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 14, 39, 96544,
        "29a4f6ddfcd338a896da6b82626f419d0b503ba475cada7d0072c972a27a5316",
        1646, "e8abef63801472713c483c67e08c39355d6677ca0faa3e40db3bcdf1f3a34911",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    joint = parents()
    suffix = stage()
    result = assemble(joint, suffix)
    check_prefix(
        result, 1364, 2857, 5340278,
        "270c4322067fc8e7037d3e7f083057c224b35303de0590c79f7df2839bf14dff",
        153863, "8295040420c71f38bcaf7a72e70686f708f4a2ad6b354897e12282b7634ebf4f",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "EVerdict.lean", *joint) != suffix:
        raise ValueError("Inconsistent step-three verdict stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
