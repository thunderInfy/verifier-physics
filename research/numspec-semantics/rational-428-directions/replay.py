"""Replay the two guard thresholds for opposite 428-bit verdict errors."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PRIMARY = runpy.run_path(str(HERE.parent / "rational-427-verdict/replay.py"))
FAMILY = PRIMARY["FAMILY"]
CLASSIFICATION = PRIMARY["CLASSIFICATION"]
PRODUCER = PRIMARY["PRODUCER"]
assemble = PRIMARY["assemble"]
check_inventory = PRIMARY["check_inventory"]
check_prefix = PRIMARY["check_prefix"]
checked_stage = PRIMARY["checked_stage"]
verify = PRIMARY["verify"]


def parents():
    primary = PRIMARY["replay"]()
    check_prefix(
        primary, 1244, 2388, 4323123,
        "2f441083a49f7a26cc7b692ca7630916708a168460fc37ea88f5dba168fb4d3c",
        139459, "49c98a965086ec072532bcccfbf5fc46004e30dac7a6eab422c97713f16708bb",
    )
    prefix = primary[0][:3732746], primary[1][:126799]
    check_prefix(
        prefix, 1132, 2088, 3732746,
        "6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3",
        126799, "d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3",
    )
    localization = PRIMARY["PRIMARY"]["PRIMARY"]
    branch, parent = localization["branch"], localization["PRIMARY"]
    cross, rounding = branch("rational-cross-round", "CrossRound.lean", parent, prefix)
    check_prefix(
        rounding, 10, 42, 60220,
        "d48a073ba27178413f18528e9e3ee85801a4e0ed75ff40ed1fe87db6052f8217",
        1283, "39adeb5236c06f3c37a8651fec48e5382912d2864ffbdc6157198b9938506b1b",
    )
    if rounding != (primary[0][3969148:4029368], primary[1][133205:134488]):
        raise ValueError("CrossRound differs from the primary slices.")
    split_parent = assemble(prefix, rounding)
    check_prefix(
        split_parent, 1142, 2130, 3792966,
        "8fe2ec7ee3034f3421d99c21c0a4a83cf24d0b78accc76143bab5f11fc7f9d34",
        128082, "43743b97c3fc8d5a3b78da74d2e4a2092af6e170a8565e8eb986a32b2d53cb4d",
    )
    _, example = branch("rational-false-428", "False428.lean", parent, prefix)
    check_prefix(
        example, 13, 32, 129268,
        "44e3354a629aabe087a7f5b197f05f459b4d40ed4add9d1e458cc7f0d0dbe80b",
        1327, "260672c3c4ffef46ca22638140eeaf1d883b463d6ad9576c005a0e10dde3a098",
    )
    _, split = branch("rational-half-split", "HalfSplit.lean", cross, split_parent)
    check_prefix(
        split, 6, 28, 39831,
        "9a5ea0eb2cf923a6b719d1cc1d82744d4dc1417001cb99a19eff03ee438d8333",
        783, "45807ddd032620ba6d9f099a4f891db174a1af3925ee22772f9f727a2efd2120",
    )
    _, parity = branch("rational-half-parity", "HalfParity.lean", parent, prefix)
    check_prefix(
        parity, 4, 30, 37598,
        "de20b98c1a2656a5447646000735beae491cefd062fa78ba26bc74d09070272c",
        570, "dd214a8a4b473939dcfbaac67a7fd086a0832041511cfaa2ecf330892207deba",
    )
    _, geometry = branch("rational-half-geometry-sign", "HalfGeometrySign.lean", parent, prefix)
    check_prefix(
        geometry, 6, 41, 39679,
        "a376a81b36dc8daaf819f3f2c313bc111c462097fe8c74232da7d59fc9023397",
        848, "8304ba228bfc67b4e5f7f576f4a6a1176aac5cfbe5acb5ed79dc85a5f24617b7",
    )
    joint = assemble(primary, example, split, parity, geometry)
    check_prefix(
        joint, 1273, 2519, 4569499,
        "555695169bc6ec505ec64a8af5e9439bcd568fc93c77566d4b2d17991d6b2778",
        142987, "12611a04e9edb59180c88bdc34c29636d628ba89388a30a7521af9f685a1b253",
    )
    return joint


PRIVATE = (
    "plus428_reflect", "plus428_split", "plus428_shrink", "plus428_bound",
    "plus428_move", "plus428_mono", "plus428_hit",
)
PUBLIC = (
    "plus428Step", "plus428Radius", "plus428Lower", "plus428Upper",
    "compactDyadic_plus428_order", "compactDyadic_plus428_localization",
    "BadPlus", "FirstPlus428", "compactDyadic_plus428_floor", "FirstPlus428.bounds",
    "compactDyadic_firstPlus428", "FirstPlus428.witness", "FirstPlus428.bad_iff",
    "compactDyadic_428_directions",
)
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", "does not depend on any axioms"
      if name in ("plus428Radius", "plus428Lower", "plus428Upper") else PRODUCER["STANDARD"])
     for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, R, S = 2**106, F(5, 2**109), F(3, 2**109)
M, U = 54853647272552751427537703010347, 63281117963393211722715424012369
L = M + 1
ONE = 86538281479608847961524266048709


def estimate(m):
    value = R * (7*m*m + 4*m + 4)/4
    if not (value < B//2 if m == M else B//2 < value):
        raise ValueError("Unexpected correction estimate.")
    name = "plus428Radius" if m == M else "plus428Lower"
    return (
        f"let x : ℚ := {name}\n"
        "  let estimate := plus428Step * ((7*x^2 + 4*x + 4)/4)\n"
        f"  decide (x = {m} ∧ estimate = {value} ∧ decide (estimate < 2^105) = "
        f"{str(m == M).lower()})",
        "true",
    )


def control(c, r, index, u, v, orders, reflected):
    if reflected:
        u, v = (tuple(-x for x in reversed(z)) for z in (v, u))
    if not CLASSIFICATION["compact"](r, 33) or max(map(abs, u+v)) != index:
        raise ValueError("Wrong step or witness boundary.")
    failed = () if c >= r*index else ("lower" if reflected else "upper",)
    expr, result = CLASSIFICATION["control"](428, c, r, u, v, orders, failed)
    m = c // r
    if not r*m <= c < r*(m+1) or (index <= m) != (not failed):
        raise ValueError("Incorrect guard cell.")
    step = "plus428Step" if r == R else "first428Step"
    nested = expr.replace("\n", "\n  ")
    return (
        f"let guard : ℚ := {c}\n"
        f"  let m := ⌊guard / {step}⌋₊\n"
        f"  decide (m = {m} ∧ {step} * m = {r*m} ∧ {step} * m ≤ guard ∧\n"
        f"    guard < {step} * (m+1)) &&\n"
        f"  ({nested})",
        result,
    )


def controls():
    if not 10**32 // 2 <= M < B or not F(21, 50) < R*M < R*L < R*U < F(39, 80) < F(1, 2):
        raise ValueError("Unexpected lower or upper index.")
    yield estimate(M)
    yield estimate(L)
    a = F(28243607351630552943213545352635, B)
    u = (-a, 48272134856690975608994458060719, -40564819207303340847894502572053)
    v = (a, U, F(-79953732749909245494494235393403, 2))
    x = (F(-72682791502051716876094171542330, B), ONE-4, -86538278959466910531444358821120)
    y = (F(-72682791502051716876093938113803, B), ONE, x[2])
    e = F(1, 2**215)
    for c in (S*ONE-e, S*ONE, S*ONE+e, F(21, 50), R*M, R*L-e, R*L, R*(L+F(1, 2)),
              R*U-e, R*U, R*U+e, F(1, 2), F(1)):
        for reflected in (False, True):
            yield control(c, S, ONE, x, y, (1, 0), reflected)
            yield control(c, R, U, u, v, (0, 1), reflected)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Directions428.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 21, 54, 128622,
        "a6f1682245c3d568625101e49c773ca306cf4815a3793e197dfd0115df0ec921",
        2242, "f4f34367704e2cbdccdba88ac752ecd847dc0d25055236cefa557a9084d873b7",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    joint = parents()
    suffix = stage()
    result = assemble(joint, suffix)
    check_prefix(
        result, 1294, 2573, 4698121,
        "ff1c1301880f62a68dfb1cc03d738f02a83a7502f9435f658bfc6810a343eaa6",
        145229, "cd67216883435257e76060b7dacfb96a18cd364ed82b88e00bd586573978f9e7",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Directions428.lean", *joint) != suffix:
        raise ValueError("Inconsistent direction stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
