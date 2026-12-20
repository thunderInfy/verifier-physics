"""Localize compact local verdict disagreements at 428 bits through 21/50."""

from fractions import Fraction as F
from pathlib import Path
import runpy
from unittest.mock import Mock

HERE = Path(__file__).resolve().parent
PRIMARY = runpy.run_path(str(HERE.parent / "rational-penultimate-verdict/replay.py"))
FAMILY = PRIMARY["FAMILY"]
ROUNDING = PRIMARY["ROUNDING"]
CLASSIFICATION = PRIMARY["CLASSIFICATION"]
PRODUCER = PRIMARY["PRODUCER"]
assemble = PRIMARY["assemble"]
check_inventory = PRIMARY["check_inventory"]
check_prefix = PRIMARY["check_prefix"]
checked_stage = PRIMARY["checked_stage"]
verify = PRIMARY["verify"]
load_driver = PRIMARY["PRIMARY"]["PARENT"]["SHARP"]["load_driver"]

PRIVATE = ("threeLocAnd", "threeLocGap", "threeLocEndpoint")
PUBLIC = (
    "compactDyadic_three_localization", "compactDyadic_non_three_verdict",
    "compactDyadic_three_guard",
)
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def branch(directory, name, parent, streams):
    # Give this driver its own cached view, leaving the original driver intact.
    original, loader = parent["replay"], runpy.run_path
    cached = dict(parent, replay=Mock(return_value=streams))
    driver = load_driver(directory, cached)
    if driver["PARENT"] is not cached or runpy.run_path is not loader:
        raise ValueError(f"Unexpected dependency or loader for {directory}.")
    suffix = checked_stage(driver, name, *streams)
    cached["replay"].assert_called_once_with()
    if parent["replay"] is not original or runpy.run_path is not loader:
        raise ValueError(f"Unrestored driver or loader after {directory}.")
    return driver, suffix


def parents():
    primary = PRIMARY["replay"]()
    check_prefix(
        primary, 1132, 2088, 3732746,
        "6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3",
        126799, "d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3",
    )
    source, output = primary
    high = source[:2737383], output[:114607]
    check_prefix(
        high, 1034, 1557, 2737383,
        "1db2c46bdce49f3f0e364c665359c80cc48fb5a7cc5181a82cb4ee43193fb0ff",
        114607, "8cdd424119424e087821a3b6f39a52dbb012e290d60f8b88962bccb38107b160",
    )
    arithmetic = source[3653255:3698068], output[124274:125935]
    check_prefix(
        arithmetic, 14, 18, 44813,
        "81fb87407e49398537daa1f4287aad7d99193b4efb8cb66a3d2580a0e519f2ab",
        1661, "793f725fdc2a20e6dd588ada5fe27dd1b8f471b27a3eb5158e68204158deb438",
    )
    parent = assemble(high, arithmetic)
    check_prefix(
        parent, 1048, 1575, 2782196,
        "7046889396c9dc269a005a092b8e8adf17f3ca215312281075f9e19ae35c7445",
        116268, "f5a316b80e64b7ae00df122cc7dd4496bb1558b8cd070702550f5aaa89a69811",
    )
    driver, suffix = branch("rational-penultimate-arithmetic", "PenultimateArithmetic.lean",
                            PRIMARY["PARENT"], high)
    if suffix != arithmetic:
        raise ValueError("Arithmetic stage differs from the primary slices.")
    _, five = branch("rational-five-verdict", "FiveVerdict.lean", driver, parent)
    check_prefix(
        five, 13, 14, 30547,
        "032d40557c34688e33def2ad923f0fe891cfbddbfc244c5fe0132b87d718841f",
        1484, "0eb61e4b75394a6063b198fe57a5b6976be8a8742859ee3b9a5b04846bd1e934",
    )
    joint = assemble(primary, five)
    check_prefix(
        joint, 1145, 2102, 3763293,
        "200e1d34d5a82153a5a53dc36bb5c9aaf58a44c3386ebd0203ca003d563d0e55",
        128283, "6fbde00856e7002725ce1e176970867ce8850cc706b70b804d15e1ca14a5c329",
    )
    return joint


GRID, C = F(1, 2**109), F(21, 50)


def control(k, u, v, orders, *, c=C, failed=(), changed=None):
    r = k*GRID
    if not CLASSIFICATION["compact"](r, 33) or c > C:
        raise ValueError("Unexpected step or bound.")
    if changed is not None:
        # Verify the signed gaps and identify the changed endpoint even if a guard fails.
        pair = tuple(tuple(map(F, z)) for z in (u, v))
        x, y = (FAMILY["update"](r, z) for z in pair)
        rn = ROUNDING["Trace"](428).rn
        a, b = (ROUNDING["update"](rn, r, z)[-1] for z in pair)
        unit = F(1, 2**323)
        errors = ((-unit, 0), (0, unit))[changed]
        if (x-y, a-b) != (unit, 0) or (a-x, b-y) != errors:
            raise ValueError("Expected a one-unit exact drop and a rounded tie.")
        left, _, right = pair[changed]
        if min(abs(left), abs(right)) >= F(5, 4):
            raise ValueError("Missing small neighbor at the changed endpoint.")
    return CLASSIFICATION["control"](428, c, r, u, v, orders, failed)


def controls():
    B = 2**106
    a = 72682791502051716876094171542330
    b = 72682791502051716876093938113803
    s = 86538281479608847961524266048705
    t = 86538281479608847961524266048709
    d = 86538278959466910531444358821120
    u, v = (-F(a, B), s, -d), (-F(b, B), t, -d)
    bound = 3*t*GRID
    if not F(2, 5) < bound < C or bound != 3*GRID*max(map(abs, u+v)):
        raise ValueError("Unexpected box threshold.")

    def reflect(z):
        return tuple(-x for x in reversed(z))

    for lo, hi, failed, i in ((u, v, "upper", 1), (reflect(v), reflect(u), "lower", 0)):
        yield control(3, lo, hi, (1, 0), changed=i)
        yield control(3, lo, hi, (1, 0), c=bound, changed=i)
        yield control(3, lo, hi, (1, 0), c=bound-GRID, failed=(failed,), changed=i)
    yield control(3, (u[0], t, -d), v, (-1, -1))
    yield control(3, (0, 1, 0), (0, 0, 0), (1, 1), failed=("order",))

    for k in (1, 2, 4, 5, 7):
        yield control(k, (0, 0, 0), (0, 1, 0), (-1, -1))
        if k >= 4:
            m = C // (k*GRID)
            yield control(k, (2-m, m-2, 2-m), (2-m, m, 2-m), (1, 1))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "ThreeLocalization.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 6, 16, 25808,
        "a38c9313f5177fc7d20f7f4ebda30324548f4ce2e1e330ecc442e9bb84057549",
        710, "82e7c75d7bbe39437dfe278eff3313e660a419821a8769777ec8d166c3a780c2",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    joint = parents()
    suffix = stage()
    result = assemble(joint, suffix)
    check_prefix(
        result, 1151, 2118, 3789101,
        "3e1552298ade1443315eab53362e9df228cd9d20c2a6b7f27c61c2dbfb9d985e",
        128993, "cf06a9fae37251ea8f0e9d08b6290753ea7dacec30880cb0d6111e232fd49380",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "ThreeLocalization.lean", *joint) != suffix:
        raise ValueError("Inconsistent localization stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
