"""Check the first failing 428-bit guard and its two complete parent branches."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PRIMARY = runpy.run_path(str(HERE.parent / "rational-three-localization/replay.py"))
FAMILY = PRIMARY["FAMILY"]
CLASSIFICATION = PRIMARY["CLASSIFICATION"]
PRODUCER = PRIMARY["PRODUCER"]
assemble = PRIMARY["assemble"]
check_inventory = PRIMARY["check_inventory"]
check_prefix = PRIMARY["check_prefix"]
checked_stage = PRIMARY["checked_stage"]
verify = PRIMARY["verify"]

PRIVATE = ("first428_move", "first428_coord", "first428_hit", "first428_mono")
PUBLIC = (
    "first428Step", "first428Lower", "first428Upper", "first428E",
    "compactDyadic_first428_order", "Bad428", "First428", "compactDyadicAgrees",
    "compactDyadicCutoffs", "compactDyadic_bad428_floor", "First428.bounds",
    "compactDyadic_first428", "First428.witness", "First428.bad_iff",
    "First428.agree_iff", "First428.below", "First428.cutoff_iff",
    "compactDyadic_below_first428E",
)
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", "does not depend on any axioms"
      if name in ("first428Lower", "first428Upper") else PRODUCER["STANDARD"])
     for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def parents():
    primary = PRIMARY["replay"]()
    check_prefix(
        primary, 1151, 2118, 3789101,
        "3e1552298ade1443315eab53362e9df228cd9d20c2a6b7f27c61c2dbfb9d985e",
        128993, "cf06a9fae37251ea8f0e9d08b6290753ea7dacec30880cb0d6111e232fd49380",
    )
    prefix = primary[0][:3732746], primary[1][:126799]
    check_prefix(
        prefix, 1132, 2088, 3732746,
        "6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3",
        126799, "d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3",
    )
    _, pair = PRIMARY["branch"]("rational-pair-verdict", "PairVerdict.lean",
                                PRIMARY["PRIMARY"], prefix)
    check_prefix(
        pair, 21, 35, 140142,
        "0a693db38fba6652dbb7ca745ab2b6705fdc94cb1ade6f2ba4a9b3c0db4c9cea",
        2073, "56310da171cfc866fa5dbba5f1f252c7852c31ff8406b4ed2666f4efdc0ee542",
    )
    joint = assemble(primary, pair)
    check_prefix(
        joint, 1172, 2153, 3929243,
        "09635a8f4e94ebf07bae23b824d55da4ad9153a8d1391b71f3a0b24a52b95d77",
        131066, "698d404c3b40beeee73a1dbef0aab8b7195a75a2d5c3bcc4b2a34039810da07b",
    )
    return joint


R = F(3, 2**109)
N, U = 86538280975580460475508272153669, 86538281479608847961524266048709
BASE, UNIT = F(2, 5), F(1, 2**215)
D, E, ONE = (BASE//UNIT + 1)*UNIT, R*N, R*U


def controls():
    if not (CLASSIFICATION["compact"](R, 33) and 10**32//2 <= N-1
            and R*(N-1) < BASE < D < E-UNIT < E < ONE):
        raise ValueError("Unexpected step or guard order.")
    yield (
        "let compactGuardNext := fun c : ℚ => ((⌊2^215 * c⌋ : ℚ) + 1) / 2^215\n  "
        f"decide (first428Step = {R} ∧ first428Lower = {N} ∧ first428Upper = {U} ∧\n"
        f"    compactGuardNext (2/5) = {D} ∧ first428E = {E} ∧ pairOneB = {ONE})",
        "true",
    )
    # The same box opens at E for a rise and for a strict drop.
    control = CLASSIFICATION["control"]
    for c, m in ((BASE, N-1), (D, N-1), (E-UNIT, N-1), (E, N), (ONE, U)):
        if c//R != m:
            raise ValueError("Wrong step-three cell.")
        yield (f"decide (⌊({c} : ℚ) / first428Step⌋₊ = {m})", "true")
        for x, order in ((0, -1), (1-N, 1)):
            yield control(428, c, R, (x, N-1, x), (x, N, x), (order, order),
                          ("upper",) if c < E else ())

    # For One the exact drop becomes visible as soon as the second box opens.
    u = (F(-72682791502051716876094171542330, 2**106), U-4, -86538278959466910531444358821120)
    v = (F(-72682791502051716876093938113803, 2**106), U, u[2])
    for c in (ONE-UNIT, ONE, ONE+UNIT, F(1, 2)):
        failed = ("upper",) if c < ONE else ()
        for p, orders in ((428, (1, 0)), (429, (1, 1))):
            expr, result = control(p, c, R, u, v, orders, failed)
            floor = R*(c//R)
            if (floor >= ONE) != (c >= ONE):
                raise ValueError("Unexpected change at the floored guard.")
            nested = expr.replace("\n", "\n  ")
            yield (
                f"let b : ℚ := {c}\n"
                "  let d := first428Step * (⌊b / first428Step⌋₊ : ℚ)\n"
                f"  decide (d = {floor} ∧ check ⟨Paper.localFlux,d⟩ pairOne = {str(c >= ONE).lower()} ∧\n"
                f"    checkRounded {p} ⟨Paper.localFlux,d⟩ pairOne = {str(c >= ONE and p == 429).lower()}) &&\n"
                f"  ({nested})",
                result,
            )


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "First428.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 22, 24, 39905,
        "585f79b930ed38ea38b64b216f9830c9b62b83c649b06666269be9aa403141fd",
        2139, "13d5329f1762be4b055908930ac3856a335e65a662aa3d613d1477365906a334",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    joint = parents()
    suffix = stage()
    result = assemble(joint, suffix)
    check_prefix(
        result, 1194, 2177, 3969148,
        "9fec95bb0a3510f2e1f28148c874e2da605426bad7664620e1a80327138756ae",
        133205, "a016be717fb97866f06d3fbf79be28737fe6936255d83372243c456d43aa7d42",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "First428.lean", *joint) != suffix:
        raise ValueError("Inconsistent first guard stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
