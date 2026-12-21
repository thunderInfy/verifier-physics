"""Replay ordered neighbor motion over the step-three guard range."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("threeRangeMotion" + name for name in (
    "Budget", "Split", "Inside", "Local", "Small", "Trial", "Exterior", "Unit", "Far",
))
PUBLIC = ("compactDyadic_three_range_motion",)
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, K = 2**106, 1027000
S = 86538280975580460475508272153669
T, R = S+K, F(3, 8*B)


def flux(p, q):
    return (p*p + q*q)/4 + max(abs(p), abs(q))*(p-q)/2


def margin(x):
    return (abs(x.numerator) < 10**32 and x.denominator < 10**32
            and x.denominator.bit_count() == 1)


def control(left, upper, X, n, offset, distance, C, *, s=S, t=T, failed=(), far_cost=None):
    # x and y are small. The far interval starts at offset from the lower speed tie.
    s, t, C = map(F, (s, t, C))
    x, y = F(X, B), F(X+n, B)
    z, w = offset-s, offset-s+distance
    b = s if upper else t

    def cost(p, q, on_left):
        if on_left:
            return 2*(flux(q, b)-flux(p, b))
        return 2*(flux(b, p)-flux(b, q))

    small = cost(x, y, left)
    far = cost(z, w, not left)
    if far_cost is not None and far != far_cost:
        raise ValueError(f"Expected far cost {far_cost}, got {far}.")
    u, v = (y, w) if upper else (x, z)
    checks = {
        "fields": all(map(margin, (x, y, z, w, s))),
        "centers": S-K < s < t,
        "order": x <= y and z <= w,
        "cap": C < 3*K*K,
        "near": abs(u) < F(5, 4) and v < -T+7*K and abs(v) <= s,
        "budget": small+far <= C,
    }
    bad = tuple(name for name, ok in checks.items() if not ok)
    if bad != failed:
        raise ValueError(f"Expected {failed}, got {bad} at {(x, y, z, w, b, C)}.")
    cover = (0 <= n and 1066*n <= 1000*C and max(abs(x), abs(y)) <= 3
             and -s <= z and w < -T+11*K and (not left or z == w))
    if not bad and (not cover or min(small, far) < 0):
        raise ValueError("Admissible motion outside the stated bounds.")

    def triple(p, q):
        return f"({p},b,{q})" if left else f"({q},b,{p})"

    tags = ", ".join(str(ok).lower() for ok in checks.values())
    endpoint = "Upper" if upper else "Lower"
    fields = "threeRangeMotion" + ("Left" if left else "Right") + endpoint
    return f"""let {fields} : List ℚ := [{x}, {y}, {z}, {w}, {s}]
  let K : ℚ := {K}
  let T := (first428Lower : ℚ)+K
  let s : ℚ := {s}
  let t : ℚ := {t}
  let C : ℚ := {C}
  let b := {'s' if upper else 't'}
  let x : ℚ := {x}
  let y : ℚ := {y}
  let z : ℚ := {z}
  let w : ℚ := {w}
  let r := first428Step
  let h := H Paper.localFlux r
  let lo := h {triple('x', 'z')}
  let mid := h {triple('y', 'z')}
  let hi := h {triple('y', 'w')}
  let tests := [{fields}.all (fun a => decide
    (a.num.natAbs < 10^32 ∧ a.den < 10^32 ∧ a.den = 2^a.den.log2)),
    decide ((first428Lower : ℚ)-K < s ∧ s < t), decide (x ≤ y ∧ z ≤ w),
    decide (C < 3*K^2),
    decide (|{'y' if upper else 'x'}| < 5/4 ∧ {'w' if upper else 'z'} < -T+7*K ∧ |{'w' if upper else 'z'}| ≤ s),
    decide (2*(hi-lo)/r ≤ C)]
  let X : ℤ := {X}
  let n : ℤ := {n}
  let cover := decide (0 ≤ n ∧ (1066:ℚ)*n ≤ 1000*C ∧
    x = (X : ℚ)/2^106 ∧ y = ((X : ℚ)+n)/2^106 ∧ |x| ≤ 3 ∧ |y| ≤ 3 ∧
    -s ≤ z ∧ w < -T+11*K{' ∧ z = w' if left else ''})
  decide (first428Lower = {S} ∧ r = {R} ∧ tests = [{tags}] ∧
    2*(mid-lo)/r = {small} ∧ 2*(hi-mid)/r = {far} ∧
    2*(hi-lo)/r = {small+far} ∧ cover = {str(cover).lower()})""", "true"


def controls():
    over = ("budget",)
    for left in (True, False):
        for upper in (True, False):
            yield control(left, upper, -B, 0, 0, 0, 0)
            yield control(left, upper, -1, 1, 0, 0, 2, s=S-K+1)
            yield control(left, upper, B//2, K*K, 1, 0, 2*K*K)
            yield control(left, upper, -B, 1, 0, 0, F(1066, 1000), failed=over)
            # A unit at the small endpoint cannot fit even just below the cap.
            yield control(left, upper, -B, B, 0, 0, 3*K*K-1, failed=over)
        # Both far orientations at the speed tie and on the exterior unit.
        yield control(left, True, 0, 0, 0, 1, 1, failed=over if left else (),
                      far_cost=2*S-F(1, 2) if left else F(1, 2))
        yield control(left, True, 0, 0, -1, 1, 3*K*K-1, failed=over,
                      far_cost=4*S+F(3, 2) if left else 2*S+F(1, 2))
        yield control(left, False, 0, 0, 0, 4*K, 3*K*K-1, t=S+1, failed=over,
                      far_cost=4*K*(2*S+1-2*K) if left else 4*K*(1+2*K))
    # Moving far left. At the tie the 4K trial costs exactly 8K².
    yield control(False, True, 0, 0, 0, 4*K, 3*K*K-1, failed=over, far_cost=8*K*K)
    yield control(False, False, -5, 17, 0, K, 2*K*K, far_cost=F(3*K*K, 2))
    yield control(False, True, -B, 1, 0, 2*K, 2*K*K+2, far_cost=2*K*K)
    yield control(True, False, 0, 0, 0, 0, 3*K*K, failed=("cap",))
    yield control(False, True, 0, 0, 6*K, 0, 0, failed=("near",))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "ThreeRangeMotion.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 10, 31, 62401,
        "2294e1a77cb3b82d43eba4f14366447ec3062daee97d5c46f1b7e630a3968736",
        1290, "6c49d890adf03439558a868039b81ef5a2cccda30c033444933e5ca661d8364a",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    loader, original = runpy.run_path, PARENT["replay"]
    parent = original()
    check_prefix(
        parent, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1496, 3524, 6946046,
        "ac4bc187f7899481cfb03ec70c61b90a036bbe05a0f474e7fc8527a77547c037",
        172585, "ae761cc49ea1e1c9c7603abc7f08ffd287ec73af158ff06c2e6b53dd9654a4ba",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "ThreeRangeMotion.lean", *parent) != suffix:
        raise ValueError("Inconsistent step-three range motion stage.")
    if PARENT["replay"] is not original or runpy.run_path is not loader:
        raise ValueError("Parent replay or loader was not restored.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
