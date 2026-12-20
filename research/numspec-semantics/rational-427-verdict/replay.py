"""Check the direction of 428-bit disagreement and the 427-bit cutoff."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PRIMARY = runpy.run_path(str(HERE.parent / "rational-first-428/replay.py"))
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
        primary, 1194, 2177, 3969148,
        "9fec95bb0a3510f2e1f28148c874e2da605426bad7664620e1a80327138756ae",
        133205, "a016be717fb97866f06d3fbf79be28737fe6936255d83372243c456d43aa7d42",
    )
    prefix = primary[0][:3732746], primary[1][:126799]
    check_prefix(
        prefix, 1132, 2088, 3732746,
        "6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3",
        126799, "d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3",
    )
    branch = PRIMARY["PRIMARY"]["branch"]
    parent = PRIMARY["PRIMARY"]["PRIMARY"]
    _, rounding = branch("rational-cross-round", "CrossRound.lean", parent, prefix)
    check_prefix(
        rounding, 10, 42, 60220,
        "d48a073ba27178413f18528e9e3ee85801a4e0ed75ff40ed1fe87db6052f8217",
        1283, "39adeb5236c06f3c37a8651fec48e5382912d2864ffbdc6157198b9938506b1b",
    )
    _, geometry = branch("rational-cross-geometry", "CrossGeometry.lean", parent, prefix)
    check_prefix(
        geometry, 6, 18, 31377,
        "b27f2382e4daad1b63702b693abf93a68f9a0503905341c61a8156ee1f448733",
        743, "8a27bedb0eb11dc2bb84f354000fe9d2dcabb97da6fb3fcbc3d12fb7c7165248",
    )
    _, arithmetic = branch("rational-427-arithmetic", "Arithmetic427.lean", parent, prefix)
    check_prefix(
        arithmetic, 11, 35, 79417,
        "29bc07643c881365fd9a65e9570d24815110ab1a7e9a929dbc22801304ff0016",
        1316, "ec2b2c2613b3bec164b0c70db7c7ae1134a5d83b9ecf3fe099cc98ce998c65c5",
    )
    _, secant = branch("rational-427-secant", "Secant427.lean", parent, prefix)
    check_prefix(
        secant, 7, 72, 89305,
        "eaf5a712a67c1528880c334edf60dcf9e2590beca8fde71ef9dc6b305346ccf7",
        1088, "115a6ae0442ec4e18114681d045eab052452372a7358e44e5af30a257d27998f",
    )
    joint = assemble(primary, rounding, geometry, arithmetic, secant)
    check_prefix(
        joint, 1228, 2344, 4229467,
        "4a21d3360896967e7c2c675de52e7dbaa312d3d86ca1d9561f558a6c6810f568",
        137635, "43f2b6a54f09f8571ccd08dfa89f2afb69cc22d8b3226179d63ba5d96e891c49",
    )
    return joint


PRIVATE = ("verdict427_drop", "guardGrid_scaled", "guardGrid_floor")
PUBLIC = (
    "compactDyadic_428_sound", "compactDyadic_428_disagreement",
    "First428.missed", "First428.missed_iff", "compactDyadic_427_verdict",
    "compactGuardNext", "compactDyadic_guard_product", "compactDyadic_inBox_iff",
    "compactDyadic_guard_verdicts", "compactDyadic_427_below_next",
    "compactDyadic_427_cutoff", "compactDyadic_427_mem", "compactDyadic_427_bracket",
)
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

BASE, T, B = F(2, 5), 2**215, 2**106
D = F(T*2//5 + 1, T)
R, U = F(3, 2**109), 86538281479608847961524266048709
ONE = R*U


def control(p, c, r, u, v, orders, failed=(), errors=None):
    if not CLASSIFICATION["compact"](r, 33):
        raise ValueError("Expected a compact dyadic step.")
    # The shared oracle checks the states, guards, orders, four updates and two Booleans.
    expr, result = CLASSIFICATION["control"](p, c, r, u, v, orders, failed)
    if errors is not None:
        rounding = CLASSIFICATION["ROUNDING"]
        rn = rounding["Trace"](p).rn
        pair = tuple(tuple(map(F, z)) for z in (u, v))
        exact = tuple(FAMILY["update"](r, z) for z in pair)
        rounded = tuple(rounding["update"](rn, r, z)[-1] for z in pair)
        if tuple((a-h)*2**323 for a, h in zip(rounded, exact, strict=True)) != errors:
            raise ValueError("Wrong signed update errors.")
        if u[1] < v[1] and not exact[1]-exact[0] >= F(1, 2**219) > F(2, 2**300):
            raise ValueError("Missing separation at a changed endpoint.")
    k = c*T // 1
    nested = expr.replace("\n", "\n  ")
    return (
        f"let bound : ℚ := {c}\n"
        f"  decide (⌊2^215 * bound⌋ = {k} ∧ compactGuardNext bound = {F(k+1, T)}) &&\n"
        f"  ({nested})",
        result,
    )


def controls():
    # One misses a drop as soon as its upper box opens, even beyond the soundness range.
    u = (F(-72682791502051716876094171542330, B), U-4, -86538278959466910531444358821120)
    v = (F(-72682791502051716876093938113803, B), U, u[2])
    for c in (ONE-F(1, T), ONE, ONE+F(1, T), F(21, 50), F(1, 2), F(1)):
        failed = ("upper",) if c < ONE else ()
        yield control(428, c, R, u, v, (1, 0), failed)
        yield control(429, c, R, u, v, (1, 1), failed)

    # A compact product attains D since (2^107 + 1)^2 - 2^108 = 2^214 + 1.
    r = F(2**107 + 2**54 + 1, 2**109)
    x = F(2**107 - 2**54 + 1, 5*2**104)
    y = x - F(1, 2**104)
    mid = (BASE+D)/2
    if not (r*y < BASE < mid < D == r*x and BASE*T//1 == mid*T//1 == D*T-1):
        raise ValueError("Wrong guard cell.")
    for c in (BASE, mid, D, D+F(1, T)):
        for p in (427, 428):
            yield control(p, c, r, (-y, y, -y), (-y, x, -y), (1, 1),
                          ("upper",) if c < D else ())

    e = F(1, B)
    for k, q, sign in ((3, 1, -1), (5, 1, 1), (7, 2, -1), (9, 2, 1), (11, 4, -1)):
        r = F(k, 8*B)
        s = F(16*B*q//(5*k), q)
        # Increasing centers with two losses, then equal centers with just one loss.
        yield control(427, BASE, r, (s, s-1, e), (s, s, e), (-1, -1), errors=(sign, sign))
        yield control(427, mid, r, (s, s, 0), (s, s, e), (-1, -1), errors=(0, sign))
        for p in (427, 428):
            yield control(p, BASE, r, (1-s, s-1, 1-s), (1-s, s, 1-s), (1, 1))

    z = (0, 0, 0)
    yield control(427, BASE, F(2, 2**109), z, (0, 1, 0), (-1, -1))
    yield control(427, BASE, F(0), z, z, (0, 0), ("step",))
    yield control(427, BASE, R, (0, 1, 0), z, (1, 1), ("order",))
    yield control(428, F(-1, T), R, z, z, (0, 0), ("lower", "upper"))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Verdict427.lean").read_text(encoding="utf-8")
    # The pinned parent omits GuardGrid. Check the two reused blocks against that proof.
    grid = (HERE.parent / "rational-guard-grid/GuardGrid.lean").read_text(encoding="utf-8")
    definition = grid[grid.index("/-- The first grid"):grid.index("/-- The exact safety")]
    lemmas = grid[grid.index("private theorem guardGrid_scaled"):grid.index("/-- A passing box")]
    if definition + lemmas not in source:
        raise ValueError("Unexpected guard grid declarations.")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 16, 44, 93656,
        "d842cc6d1f4b42a2d6bbf005a4fb3ace666989cb901ec0f81e8fce552b17051a",
        1824, "5cbf7f3a6675ebcec6a93dc4c3428fc1378dfc9255852fd36077f88e79a2cfcf",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    joint = parents()
    suffix = stage()
    result = assemble(joint, suffix)
    check_prefix(
        result, 1244, 2388, 4323123,
        "2f441083a49f7a26cc7b692ca7630916708a168460fc37ea88f5dba168fb4d3c",
        139459, "49c98a965086ec072532bcccfbf5fc46004e30dac7a6eab422c97713f16708bb",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Verdict427.lean", *joint) != suffix:
        raise ValueError("Inconsistent verdict stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
