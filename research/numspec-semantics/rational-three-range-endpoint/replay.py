"""Replay the step-three size and rounding bounds with exact endpoint controls."""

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

PRIVATE = ("NumSpec.Edge.threeRangeEndG", "NumSpec.Edge.threeRangeEndSum")
PUBLIC = ("NumSpec.Edge.compactDyadic_three_range_endpoint",
          "NumSpec.Edge.compactDyadic_three_range_error")
REPORTS = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]["standard"](PRIVATE + PUBLIC, PRIVATE)

B, S = 2**106, 86538280975580460475508272153669
R, Q = F(3, 8*B), F(1, 2**323)


def sample(b, x, left, flip):
    small, far = F(x, B), F(-b)
    u = (small, F(b), far) if left else (far, F(b), small)
    if flip:
        u = tuple(-z for z in reversed(u))
    if not all(CLASSIFICATION["compact"](z, 32) and R*abs(z) <= F(1, 2) for z in u):
        raise ValueError(f"Expected compact states in the half box for {u}.")

    # Both interface speeds equal b. Scale the exact formula by 32 B³.
    side, sign = (1 if left else -1), (-1 if flip else 1)
    c = b*B
    units = sign*(32*B**2*c - 3*(side*(c*c-x*x) + 2*c*(3*c-x)))
    exact = FAMILY["update"](R, u)
    right, left_face, diff, change, output = ROUNDING["update"](ROUNDING["Trace"](428).rn, R, u)
    if not (right == FAMILY["flux"](u[1], u[2]) and left_face == FAMILY["flux"](u[0], u[1])
            and diff == right-left_face and exact == units*Q and abs(exact) < B):
        raise ValueError(f"Unexpected face or exact update for {u} at {units} units.")
    error = sign*side if x == 1 else 0
    final = error if b == B and not left else 0
    correction = final-error
    observed = ((change-R*diff)/Q, (output-(u[1]-change))/Q, (output-exact)/Q)
    if observed != (correction, final, error):
        raise ValueError(f"Unexpected signed errors for {u} in units of 2^(-323) with {observed}.")

    expr = f"""let threeRangeEndState : Triple ℚ := ({u[0]}, {u[1]}, {u[2]})
  let (a,b,d) := threeRangeEndState
  let r := first428Step
  let f := Paper.localFlux
  let h := H f r threeRangeEndState
  let y := HRounded 428 f r threeRangeEndState
  let diff := RN 428 (evalRounded 428 b d f - evalRounded 428 a b f)
  let change := RN 428 (r*diff)
  let fields := [a,b,d]
  let err := (y-h)*2^323
  (err.num, decide (err.den = 1 ∧ first428Lower = {S} ∧
    fields.all (fun z => decide (z.num.natAbs < 10^32 ∧ z.den < 10^32 ∧
      z.den = 2^z.den.log2)) = true ∧ inBox r (1/2) threeRangeEndState ∧
    |h| < 2^106 ∧ h*2^323 = {units} ∧ diff = eval b d f - eval a b f ∧
    (change-r*diff)*2^323 = {correction} ∧ (y-(b-change))*2^323 = {final}))"""
    return expr, f"({error}, true)"


CASES = tuple(sample(b, x, left, flip) for b in (B, S) for x in (1, 2)
              for left in (True, False) for flip in (False, True))


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "ThreeRangeEndpoint.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 4, 16, 20289,
        "4db02fe6474ccfe53294e2cec2295e24821426e55a4b314380e14e28267ddc85",
        595, "316ed492ecc5d43207c26b0ff293da0eea0495d56478664d86e835230a5f731a",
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
        result, 1490, 3509, 6903934,
        "585679f759f6ef90e3f62604e7f7a2b526d39d9aa896a20e6e69ebd1b3953f79",
        171890, "f0243e1db896bd13db926a445031803bf92b302bdd9d6cae277f7ba8951d057c",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "ThreeRangeEndpoint.lean", *parent) != suffix:
        raise ValueError("Inconsistent step-three endpoint stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
