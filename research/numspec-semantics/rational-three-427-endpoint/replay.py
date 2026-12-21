"""Replay the step-three endpoint bound at 427 bits."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
ROUNDING = PARENT["ROUNDING"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("NumSpec.Edge.three427End" + name for name in (
    "Faces", "Bounds", "Field", "Mod", "Units", "Binade", "Round", "Last",
))
REPORTS = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]["standard"](
    PRIVATE + ("NumSpec.Edge.compactDyadic_three427_endpoint",), PRIVATE,
)

B, S = 2**106, 86538280975580460475508272153669
R, Q = F(3, 8*B), F(1, 2**323)


def trace(index, offset, gap, X, left):
    b, x = F(S+offset), F(X, B)
    y = gap-b
    a, d = (x, y) if left else (y, x)
    states = a, b, d
    if not (all(CLASSIFICATION["compact"](v, 32) for v in states)
            and 1066*B <= -1000*y <= 1000*b <= 1067*B and abs(x) <= 3
            and max(abs(a), b) == max(b, abs(d)) == b):
        raise ValueError(f"Unexpected endpoint inputs at {states}.")

    east, west = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    h = FAMILY["update"](R, states)
    rn = ROUNDING["Trace"](427).rn
    east_rn, west_rn, diff, change, z = ROUNDING["update"](rn, R, states)
    error = z-h
    if not (east_rn == east and west_rn == west and diff == east-west
            and F(B, 2) < R*diff < F(4*B, 5) and z == b-change
            and (z*2**321).denominator == 1 and 0 < z < B
            and error == (1 if left else -1)*(X % 2)*Q
            and (not error or abs(x) < F(5, 4))):
        raise ValueError(f"Unexpected 427-bit trace at {states}.")

    expr = f"""let ep_Base : ℚ := 2^106
  let ep_B : ℚ := first428Lower + {offset}
  let ep_Y := {gap}-ep_B
  let ep_X : ℚ := ({X})/ep_Base
  let (ep_A,ep_D) := {'(ep_X,ep_Y)' if left else '(ep_Y,ep_X)'}
  let ep_F := Paper.localFlux
  let ep_R := first428Step
  let ep_Right := evalRounded 427 ep_B ep_D ep_F
  let ep_Left := evalRounded 427 ep_A ep_B ep_F
  let ep_Diff := RN 427 (ep_Right-ep_Left)
  let ep_Change := RN 427 (ep_R*ep_Diff)
  let ep_H := H ep_F ep_R (ep_A,ep_B,ep_D)
  let ep_Z := HRounded 427 ep_F ep_R (ep_A,ep_B,ep_D)
  [ep_A,ep_B,ep_D].all (fun ep_V => decide (ep_V.num.natAbs < 10^32 ∧
    ep_V.den < 10^32 ∧ ep_V.den = 2^ep_V.den.log2)) &&
  decide (ep_R = {R} ∧ ep_B = {b} ∧ ep_Y = {y} ∧ ep_X = {x} ∧
    1066*ep_Base/1000 ≤ -ep_Y ∧ |ep_Y| ≤ ep_B ∧ ep_B ≤ 1067*ep_Base/1000 ∧ |ep_X| ≤ 3 ∧
    max |ep_A| |ep_B| = ep_B ∧ max |ep_B| |ep_D| = ep_B) &&
  decide (eval ep_B ep_D ep_F = {east} ∧ eval ep_A ep_B ep_F = {west} ∧
    ep_Right = {east_rn} ∧ ep_Left = {west_rn} ∧ ep_Right-ep_Left = {east-west} ∧
    ep_Diff = {diff} ∧ ep_R*ep_Diff = {R*diff} ∧ ep_Change = {change}) &&
  decide (ep_H = {h} ∧ ep_Z = {z} ∧ ep_Z = ep_B-ep_Change ∧ ep_Z-ep_H = {error} ∧
    (ep_Z*2^321).den = 1 ∧ |ep_Z-ep_H| ≤ 1/2^323 ∧ (ep_Z ≠ ep_H → |ep_X| < 5/4))"""
    return expr.replace("ep_", f"three427End{index}_"), "true"


def controls():
    index = 0
    for offset in (0, 1027000):
        for gap in (0, 1):
            for left in (False, True):
                for X in (-3*B, -5*B//4, -2, -1, 0, 1, 2, 5*B//4, 3*B):
                    yield trace(index, offset, gap, X, left)
                    index += 1


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Three427Endpoint.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 9, 72, 268251,
        "383972adf34a9d3e798bc924c0870d47f316fbf397a36f3be7d886b42768d24c",
        1337, "14489a7effac38abce610bade8433f1e57f5cf39419617242b065508efa87e25",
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
        result, 1495, 3565, 7151896,
        "d247485000d0072de3707ddd01d4dbd40f4553056d7ab0d27460965764fe7a20",
        172632, "17ac4d76d5c6c0587ecb45159a8352677a2e4ec7cb6661effcdfc9114bdc48ed",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Three427Endpoint.lean", *parent) != suffix:
        raise ValueError("Inconsistent step-three endpoint stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
