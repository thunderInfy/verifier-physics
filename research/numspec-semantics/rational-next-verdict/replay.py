"""Replay compact dyadic agreement through the simultaneous transition."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PRIMARY = runpy.run_path(str(HERE.parent / "rational-79-verdict/replay.py"))
EXTENSION = PRIMARY["EXTENSION"]
FAMILY = PRIMARY["FAMILY"]
CLASSIFICATION = PRIMARY["CLASSIFICATION"]
ROUNDING = PRIMARY["ROUNDING"]
assemble = PRIMARY["assemble"]
check_inventory = PRIMARY["check_inventory"]
check_prefix = PRIMARY["check_prefix"]
checked_stage = PRIMARY["checked_stage"]
verify = PRIMARY["verify"]


SIBLINGS = (
    (
        "rational-next-three-arithmetic", "NextThreeArithmetic.lean",
        6, 141, 361639,
        "3a471091710436a12021673b82f1f0d3b0609b1f629fe37aa42034adbc1bcf2b",
        1369, "1425bff127a8de82603c98aac4e06eab40289e1345c5ea08c2f1627e9981364c",
    ),
    (
        "rational-next-three-centers", "NextThreeCenters.lean",
        10, 170, 404959,
        "d0faec3be7e7f309e3770282cab8f1fc966c315f45a055fa8592e32c8403917b",
        1982, "925ed1d0f789574a0054012ca6b8fe6543aa55bfe6d5afadb508f83cb0714fef",
    ),
    (
        "rational-next-three-motion", "NextThreeMotion.lean",
        12, 33, 72888,
        "8f26d7ea9413bc52e9e3967e1018ace539815de167fd7eaa3c870b56aeefc27e",
        1518, "7af3cad234612fc7336efbdd54ba63722276cc4e4978af5c445689a026f24f42",
    ),
    (
        "rational-next-three-certificate", "NextThreeCertificate.lean",
        10, 10, 19532,
        "7a498a57b66fb54b99c0131fb1d0c8dabf23c631b6d40f42d77aea6d9f127344",
        1021, "dc34e4d2ba71d7f5cf8cabc07cec1856c6afa1d87c51a8983c6d577822396414",
    ),
    (
        "rational-five-next-centers", "FiveNextCenters.lean",
        9, 54, 104465,
        "c64abf38a823a20fc64219d227dd24b0667ac57fae1cd00e69042591bf28b993",
        1278, "0ecbf58745f579f5f94653e4e52f19424f61b1194d81aa08bfaa7d3416e43043",
    ),
    (
        "rational-five-next-gap", "FiveNextGap.lean",
        17, 16, 44537,
        "fd59a468a9dbee6b9e0d56022aedd7748bacb7bd3f29cf67cb89ba5e96a14c55",
        2304, "66ae19d0a93114899cd52feb042abadb01b42c4b66ee7aa6bc410ce73968d9ac",
    ),
)


def parents():
    primary = PRIMARY["replay"]()
    check_prefix(
        primary, 1403, 2980, 5591145,
        "1261a664234232d0df0c5401bb24afad8d419c0bd0767f0bc4b7c78ab5812e9f",
        159273, "fb2c8c4b790e159194b30c10a2741f866e397ae0106a99fbabd3d168f0c694d4",
    )
    prefix = primary[0][:4985343], primary[1][:148392]
    check_prefix(
        prefix, 1318, 2691, 4985343,
        "0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348",
        148392, "74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd",
    )
    branch = EXTENSION["PRIMARY"]["PRIMARY"]["PRIMARY"]["PRIMARY"]["branch"]
    suffixes = []
    # Each cached driver sees only the original extension, even after earlier siblings.
    for directory, name, *pins in SIBLINGS:
        _, suffix = branch(directory, name, EXTENSION, prefix)
        check_prefix(suffix, *pins)
        suffixes.append(suffix)
    joint = assemble(primary, *suffixes)
    check_prefix(
        joint, 1467, 3404, 6599165,
        "5f41e56d59e4960059bbffac4dd53b13eec7234dd3802af7e3aab3271f8c15e9",
        168745, "32d50f5b4692ba43edae6fdaee65e811c2f7ed9efaca3d2e94c711763b3d258a",
    )
    return joint


PRIVATE = tuple("nextVerdict" + name for name in (
    "ThreeBudget", "ThreePositive", "ThreeSigned", "ThreeDrop",
    "FiveBudget", "FivePositive", "FiveSigned", "FiveGrid", "Half", "Wide",
))
PUBLIC = (
    "compactDyadic_next_three_verdict", "First428.next_two_lower",
    "compactDyadic_428_through_next", "compactDyadic_427_through_next",
    "compactDyadic_427_at_simultaneous", "compactDyadic_427_cutoff_through_next",
    "compactDyadic_427_mem_through_next", "compactDyadic_427_bracket_through_next",
    "compactDyadic_427_asymmetric_bracket_through_next",
)
REPORTS = EXTENSION["PRIMARY"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, Q, UNIT, CELL = 2**106, F(1, 2**323), F(1, 2**109), F(1, 2**215)
S = 86538280975580460475508272153669
E, T = 3*S*UNIT, (3*S+3)//5
AT = E+3*UNIT
X = 22716298756089870874820921440334
Y = -47055190280471875383557622983561


def grid(k, top, mesh, offsets):
    r = k*UNIT
    points = top-mesh, top, top+mesh
    guards = tuple(E+i*UNIT for i in offsets)
    if not (CLASSIFICATION["compact"](r, 33) and all(
            CLASSIFICATION["compact"](z, 32) and r*z == c and
            r*z > c-CELL and ((c < E+4*UNIT) == (z <= top))
            for z, c in zip(points, guards, strict=True))):
        raise ValueError("Unexpected grid product or strict admission.")
    tests = []
    for z, c in zip(points, guards, strict=True):
        tests.append(f"probe ({z}) ({c}) {str(c < E+4*UNIT).lower()}")
    return (
        f"let nextVerdictR : ℚ := {k}/2^109\n"
        "  let probe := fun (z c : ℚ) (inside : Bool) => decide (\n"
        "    z.num.natAbs < 10^32 ∧ z.den < 10^32 ∧ z.den = 2^z.den.log2 ∧\n"
        "    nextVerdictR*z = c ∧ decide (c < first428E + 4/2^109) = inside ∧\n"
        "    ¬inBox nextVerdictR (c-1/2^215) (z,0,0) ∧ inBox nextVerdictR c (z,0,0))\n  "
        + " &&\n  ".join(tests),
        "true",
    )


def pair(k, p, u, v, gap, errors, flip, *, compact=True, small=True, outside=False):
    r = k*UNIT
    u, v = tuple(map(F, u)), tuple(map(F, v))
    if flip:
        u, v = EXTENSION["reflect"](v), EXTENSION["reflect"](u)
        errors = -errors[1], -errors[0]
    fits = CLASSIFICATION["compact"]
    if (not fits(r, 33) or all(fits(x, 32) for x in u+v) != compact
            or not all(a <= b for a, b in zip(u, v, strict=True)) or u == v):
        raise ValueError("Unexpected compactness or order.")
    limit = F(5, 2) if k == 3 else F(5, 4)
    if (min(map(abs, u+v)) < limit) != small:
        raise ValueError("Unexpected small-field premise.")

    def updates(z):
        exact = FAMILY["update"](r, z)
        rounded = ROUNDING["update"](ROUNDING["Trace"](p).rn, r, z)[-1]
        return exact, rounded

    lo, a = updates(u)
    hi, b = updates(v)
    rounded_gap = gap+errors[1]-errors[0]
    if (hi-lo, a-lo, b-hi, b-a) != (gap*Q, errors[0]*Q, errors[1]*Q, rounded_gap*Q):
        raise ValueError(f"Unexpected signed differences for step {k} at {p} bits.")
    if (gap > 0)-(gap < 0) != (rounded_gap > 0)-(rounded_gap < 0):
        raise ValueError("Unexpected change of sign.")
    guards = tuple(r*max(map(abs, z)) for z in (u, v))
    at = E+8*UNIT if outside else AT
    if max(guards) != at or (at < E+4*UNIT) == outside:
        raise ValueError("Unexpected first passing guard.")
    tests = []
    for c in sorted({AT-CELL, AT, at-CELL, at, at+CELL}):
        left, right = (g <= c for g in guards)
        exact = left and right and hi < lo
        rounded = left and right and b < a
        if exact != (at <= c and gap < 0) or rounded != exact:
            raise ValueError("Unexpected strict verdict.")
        tests.append(f"probe ({c}) {left} {right} {exact} {rounded}".lower())
    return (
        f"let nextVerdictP := {p}\n  let p := nextVerdictP\n  let r : ℚ := {k}/2^109\n"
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
        f"  decide (fields.all (fits (10^32)) = {str(compact).lower()} ∧\n"
        f"    fields.any (fun x => decide (|x| < {limit})) = {str(small).lower()} ∧\n"
        f"    threshold u = {guards[0]} ∧ threshold v = {guards[1]} ∧\n"
        f"    decide (g.bound < first428E + 4/2^109) = {str(not outside).lower()} ∧\n"
        "    0 < r ∧ ordered u v ∧ ¬ordered v u ∧ ordered u u) &&\n"
        f"  decide (h u = {lo} ∧ h v = {hi} ∧ t u = {a} ∧ t v = {b} ∧\n"
        f"    (t u-h u)*2^323 = {errors[0]} ∧ (t v-h v)*2^323 = {errors[1]} ∧\n"
        f"    (h v-h u)*2^323 = {gap} ∧ (t v-t u)*2^323 = {rounded_gap}) &&\n"
        "  reject ⟨r,v,u⟩ && reject ⟨r,u,u⟩ && reject ⟨r,v,v⟩ &&\n  "
        + " &&\n  ".join(tests),
        "true",
    )


def controls():
    half = F(1, 2)
    if not (AT == 3*(S+1)*UNIT == 5*T*UNIT and
            E+UNIT < AT < E+4*UNIT < E+6*UNIT < E+8*UNIT < F(13, 32)):
        raise ValueError("Unexpected product order.")
    yield (
        f"let nextVerdictAt : ℚ := {AT}\n"
        f"  decide (first428Lower = {S} ∧ first428E = {E} ∧ asymmetricGuard = {E+UNIT} ∧\n"
        "    nextVerdictAt = first428E + first428Step ∧\n"
        f"    nextVerdictAt = 5/2^109*{T} ∧ asymmetricGuard < nextVerdictAt ∧\n"
        "    nextVerdictAt < first428E + 4/2^109 ∧ first428E + 4/2^109 < first428E + 6/2^109 ∧\n"
        "    first428E + 6/2^109 < first428E + 8/2^109 ∧ first428E + 8/2^109 < 13/32)",
        "true",
    )
    yield grid(3, F(S+1), F(1), (0, 3, 6))
    yield grid(5, F(T), F(1), (-2, 3, 8))
    yield grid(7, F(74175669407640394693292804703145, 2), half, (-3, half, 4))
    yield grid(9, F(57692187317053640317005514769113, 2), half, (-3, 3*half, 6))
    for p in (427, 428, 429):
        loss = int(p == 427)
        for flip in (False, True):
            for j, root in ((4, F(-3, 2)), (5, F(-3))):
                # One numerator unit is outside compactness. Four units stay compact.
                for offset in (-4, -1, 0, 1, 4):
                    x = root+F(offset, B)
                    error = -int(p < 429 and abs(offset) == 1)
                    yield pair(3, p, (2-S, S-2, x), (j-S-1, S+1, x),
                               18*B*offset, (error, error), flip,
                               compact=abs(offset) != 1, small=j == 4)
            for x, gap, shifts in (
                (X, 32451855365842672678315602057553, (0, -loss)),
                (X-1, -778844528780224144279574449383117, (-loss, 0)),
            ):
                yield pair(5, p, (F(x, B), T-1, 1-T), (F(x+3, B), T, 1-T),
                           gap, shifts, flip)
            yield pair(5, p, (1-T, T-1, F(Y, B)), (2-T, T, F(Y+2, B)),
                       -519229685853482762853049632921952, (loss, loss), flip)
            # This successor requires T+1 and falls outside the guard theorem.
            u, v = (F(1-T), F(T), F(0)), (F(2-T), F(T+1), F(0))
            gap = (FAMILY["update"](5*UNIT, v)-FAMILY["update"](5*UNIT, u))/Q
            yield pair(5, p, u, v, gap, (0, 0), flip, outside=True)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "NextVerdict.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 19, 89, 284496,
        "728999cf8b6674d56970529dc5f6963b0d1f41423c43182a1983ab2beaaff297",
        2558, "90a710bc2c4c5efc6ff40efeda4703bf1d754781b68aadb317c10a9aeafb8124",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    joint = parents()
    suffix = stage()
    result = assemble(joint, suffix)
    check_prefix(
        result, 1486, 3493, 6883661,
        "5651d2e1527600eca198e124ad6b9110719764c9df6c1615fc5d5eaa950ad5a4",
        171303, "8314e469b5b232e5dfc9df2c0a3f400980c14db3aac445cf0be1a5aaa766221a",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "NextVerdict.lean", *joint) != suffix:
        raise ValueError("Inconsistent simultaneous verdict stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
