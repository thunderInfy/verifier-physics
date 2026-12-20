"""Replay ordered neighbor motion at the next step-three grid point."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-427-extension/replay.py"))
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRIMARY"]["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("nextThreeMotion" + name for name in (
    "Budget", "Split", "Inside", "Trial", "Small", "Eleven", "Deficit", "Exterior",
    "Right", "Far", "Cap",
))
PUBLIC = ("compactDyadic_next_three_motion",)
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, T = 2**106, 86538280975580460475508272153670
R = F(3, 8*B)


def control(left, upper, i, u, k, K, x, n, expected, *, tie=False):
    # x and y are the small values. j selects the localized endpoint.
    x, y = F(x), F(x) + F(n, B)
    z, w = F(k-T), F(K-T)
    j = K if upper else k
    b = F(T-i if upper else T-u)

    def potential(t, on_left):
        return (1 if on_left else -1)*t*t/2 + max(abs(t), b)*(t-b)

    def update(s, c, f):
        a, d = (s, f) if left else (f, s)
        return c - R*((d*d-a*a)/4 + (max(c, abs(d))*(c-d) + max(c, abs(a))*(c-a))/2)

    small = potential(y, left) - potential(x, left)
    far = potential(w, not left) - potential(z, not left)
    gap = update(y, T-u, w) - update(x, T-i, z)
    frozen = 2*(update(y, T-u, w) - update(y, T-i, w))/R
    states = (x, y, z, w)
    checks = {
        "fields": all(abs(t.numerator) < 10**32 and t.denominator < 10**32
                      and t.denominator.bit_count() == 1 for t in states),
        "box": max(map(abs, states)) <= T,
        "order": x <= y and z <= w,
        "indices": u < i <= j and 2*(i+u)+j <= 11,
        "near": abs(y if upper else x) < F(5, 2) and (w if upper else z) == j-T,
        "budget": small + far <= F(21, 2),
        "signed": gap <= F(64, 2**323),
    }
    failed = tuple(name for name, ok in checks.items() if not ok)
    if failed != expected or (tie and gap != 0):
        raise ValueError(f"Unexpected conditions {failed} or gap {gap} for {states}.")
    X = B*x
    cover = (X.denominator == 1 and 0 <= n <= 9 and max(abs(x), abs(y)) <= 4
             and i <= k <= K and 2*(i+u)+K <= 11 and (not left or K == k))
    if not failed and (not cover or min(small, far) < 0):
        raise ValueError("Admissible motion outside the cover.")
    if tie and not cover:
        raise ValueError("Missing tie from the cover.")
    if max(abs(y), abs(w)) <= T-i and frozen != (i-u)*(2*(i+u)+K+y-F(26, 3)):
        raise ValueError("Unexpected fixed upper center change.")

    def triple(s, c, f):
        return f"({s},{c},{f})" if left else f"({f},{c},{s})"

    tags = ", ".join(str(ok).lower() for ok in checks.values())
    side = "Left" if left else "Right"
    endpoint = "Upper" if upper else "Lower"
    fields = (f"nextThreeMotion{side}{endpoint}_{i}_{u}_{k}_{K}_{n}_"
              f"{abs(x.numerator)}_{x.denominator}")
    return f"""let {fields} : List ℚ := [{x}, {y}, {z}, {w}]
  let T : ℚ := first428Lower+1
  let r := first428Step
  let h := H Paper.localFlux r
  let i : ℕ := {i}
  let u : ℕ := {u}
  let j : ℕ := {j}
  let k : ℕ := {k}
  let K : ℕ := {K}
  let n : ℕ := {n}
  let x : ℚ := {x}
  let y : ℚ := {y}
  let z : ℚ := {z}
  let w : ℚ := {w}
  let b := T-{'i' if upper else 'u'}
  let lo := h {triple('x', 'b', 'z')}
  let mid := h {triple('y', 'b', 'z')}
  let hi := h {triple('y', 'b', 'w')}
  let v := h {triple('y', 'T-u', 'w')}
  let gap := v - h {triple('x', 'T-i', 'z')}
  let frozen := 2*(v - h {triple('y', 'T-i', 'w')})/r
  let tests := [{fields}.all (fun t => decide
    (t.num.natAbs < 10^32 ∧ t.den < 10^32 ∧ t.den ∣ 2^106)),
    {fields}.all (fun t => decide (|t| ≤ T)),
    decide (x ≤ y ∧ z ≤ w), decide (u < i ∧ i ≤ j ∧ 2*(i+u)+j ≤ 11),
    decide (|{'y' if upper else 'x'}| < 5/2 ∧ {'w' if upper else 'z'} = (j : ℚ)-T),
    decide (2*(hi-lo)/r ≤ 21/2), decide (gap ≤ 64/2^323)]
  let X : ℤ := {int(X)}
  let cover := decide (i ≤ k ∧ k ≤ K ∧ 2*(i+u)+K ≤ 11 ∧ n ≤ 9 ∧
    |x| ≤ 4 ∧ |y| ≤ 4 ∧ x = (X : ℚ)/2^106 ∧ y = ((X : ℚ)+n)/2^106 ∧
    z = (k : ℚ)-T ∧ w = (K : ℚ)-T{' ∧ K = k' if left else ''})
  decide (tests = [{tags}] ∧ cover = {str(cover).lower()} ∧
    2*(mid-lo)/r = {small} ∧ 2*(hi-mid)/r = {far} ∧ gap = {gap} ∧ frozen = {frozen})""", "true"


def controls():
    over = ("budget", "signed")
    for left in (True, False):
        for upper in (True, False):
            yield control(left, upper, 2, 1, 2, 2, -1, 1, ())
            yield control(left, upper, 2, 0, 2, 2, -1, 6, ())
            for n in (9, 10):
                x = -F(n, B) if upper else 0
                yield control(left, upper, 1, 0, 1, 1, x, n, ("signed",) if n == 9 else over)
        yield control(left, True, 2, 0, 1, 2, 0, 0, over)
        yield control(left, False, 1, 0, 9, 11, 0, 0, over)
        yield control(left, False, 1, 0, 1, 2, 0, 0, over if left else ())
        yield control(left, False, 2, 1, 9, 11, 0, 0, ("indices", *over))
    for upper in (True, False):
        yield control(False, upper, 2, 1, 2, 3, -2, 0, ())
    yield control(False, False, 3, 0, 3, 4, -F(3, 2), 0, (), tie=True)
    yield control(False, False, 3, 0, 3, 5, -3, 0, ("near",), tie=True)
    yield control(False, False, 1, 0, 9, 10, 0, 0, ("signed",))
    yield control(True, False, 1, 0, 1, 1, F(1, 3), 0, ("fields",))
    yield control(False, True, 1, 0, 2, 1, 0, 0, ("order",))
    yield control(True, True, 3, 1, 4, 4, -2, 0, ("indices", "signed"))
    yield control(False, False, 1, 0, 1, 2*T+1, 0, 0, ("box", *over))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "NextThreeMotion.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 12, 33, 72888,
        "8f26d7ea9413bc52e9e3967e1018ace539815de167fd7eaa3c870b56aeefc27e",
        1518, "7af3cad234612fc7336efbdd54ba63722276cc4e4978af5c445689a026f24f42",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    loader, original = runpy.run_path, PARENT["replay"]
    parent = original()
    check_prefix(
        parent, 1318, 2691, 4985343,
        "0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348",
        148392, "74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1330, 2724, 5058231,
        "c0152eeb4e3253d6142b2db9a149d0b7f2c23daed40bc948f1be024aafae5e6e",
        149910, "3736edb3544daa005c107ebdcc614e0d69eecada35d308bebffa2ea422cb2090",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "NextThreeMotion.lean", *parent) != suffix:
        raise ValueError("Inconsistent next step-three motion stage.")
    if PARENT["replay"] is not original or runpy.run_path is not loader:
        raise ValueError("Parent replay or loader was not restored.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
