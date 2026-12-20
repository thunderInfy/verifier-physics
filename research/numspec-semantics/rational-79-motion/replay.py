"""Check both neighbor motions at the step-seven and step-nine half grids."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-427-extension/replay.py"))
FAMILY = PARENT["FAMILY"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
ROUNDING = PARENT["ROUNDING"]
PRIMARY = PARENT["PRIMARY"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("grid79Motion" + name for name in (
    "Budget", "Split", "Inside", "Short", "Small", "Index", "Outside", "Far",
))
PUBLIC = ("compactDyadic_79_motion",)
REPORTS = PRIMARY["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B = 2**106
STEPS = ((7, 74175669407640394693292804703145), (9, 57692187317053640317005514769113))


def samples(upper, small_left):
    # m, j, far indices, small start, fine displacement, failed tests
    for m in (1, 2):
        for n in (0, 2, 3):
            yield m, m, m, m, F(-1, B), n, ("budget", "shape") if n == 3 else ()
    # Isolate the forbidden right step. Pair a left step with a fine step.
    j = 2 if upper else 1
    if small_left:
        yield 1, j, 1, 2, F(0), 0, ("budget", "shape")
    else:
        yield 1, j, 1, 2, F(0), 1, ()
    if upper:
        yield 2, 2, 1, 2, F(0), 0, ("budget", "shape")
    else:
        yield 2, 4, 4, 8, F(0), 0, ("budget", "shape") if small_left else ("budget",)
    yield 1, 1, 1, 1, F(5, 4), 0, ("near",)
    yield 1, 1, 1, 1, F(1, 3), 0, ("compact", "shape")
    yield 2, 1, 1, 1, F(0), 0, ("indices", "shape")
    yield 1, 1, 1, 1, F(0), -1, ("order", "shape")
    yield 1, 2, 1, 1, F(0), 0, ("near",)
    yield 1, 1, -1, -1, F(0), 0, ("box", "near", "shape")


def control(step, twice, upper, small_left):
    r, t = F(step, 8*B), F(twice, 2)
    calls = []
    for m, j, k, K, x, n, failed in samples(upper, small_left):
        b = t-F(m, 2) if upper else t
        y, p, z = x+F(n, B), F(k, 2)-t, F(K, 2)-t
        a, d, A, D = (x, p, y, z) if small_left else (p, x, z, y)
        cost = 2*(FAMILY["update"](r, (A, b, D))-FAMILY["update"](r, (a, b, d)))/r

        def potential(left, w):
            speed = max(b, abs(w))
            return (1 if left else -1)*w*w/2 + speed*(w-b)

        delta = potential(True, A)-potential(True, a)+potential(False, D)-potential(False, d)
        if cost != delta:
            raise ValueError("Flux and potential differences disagree.")
        s, f = (y, z) if upper else (x, p)
        fields = (a, d, A, D)
        tests = {
            "compact": all(CLASSIFICATION["compact"](w, 32) for w in fields),
            "box": all(abs(w) <= t for w in fields),
            "order": a <= A and d <= D,
            "indices": 1 <= m <= 2 and m <= j <= 4,
            "near": abs(s) < F(5, 4) and f == F(j, 2)-t,
            "budget": cost <= 1,
            "shape": m <= k <= K <= 8 and 0 <= n <= 2 and (B*x).denominator == 1
                     and max(abs(x), abs(y)) <= 4 and (not small_left or k == K),
        }
        if tuple(key for key, ok in tests.items() if not ok) != failed:
            raise ValueError(f"Unexpected motion at step {step} with {m=}, {j=}, {n=}.")
        flags = str(list(tests.values())).lower()
        calls.append(f"probe79 {m} {j} ({k}) ({K}) ({x}) ({y}) ({cost}) {flags}")
    return (
        f"let rate79 : ℚ := {step}/2^109\n  let top79 : ℚ := {twice}/2\n"
        f"  let upper79 := {str(upper).lower()}\n  let left79 := {str(small_left).lower()}\n"
        "  let probe79 := fun (m j k K x y value : ℚ) (flags : List Bool) =>\n"
        "    let b := if upper79 then top79-m/2 else top79\n"
        "    let p := k/2-top79\n    let z := K/2-top79\n"
        "    let (a,d,A,D) := if left79 then (x,p,y,z) else (p,x,z,y)\n"
        "    let (s,f) := if upper79 then (y,z) else (x,p)\n"
        "    let h := H Paper.localFlux rate79\n"
        "    let cost := 2*(h (A,b,D)-h (a,b,d))/rate79\n"
        "    let n := (y-x)*2^106\n    let xs := [a,d,A,D]\n"
        "    decide (cost = value ∧ flags = [\n"
        "      xs.all (fun w => decide (w.num.natAbs < 10^32 ∧ w.den < 10^32 ∧\n"
        "        w.den = 2^w.den.log2)), xs.all (fun w => decide (|w| ≤ top79)),\n"
        "      decide (a ≤ A ∧ d ≤ D), decide (1 ≤ m ∧ m ≤ 2 ∧ m ≤ j ∧ j ≤ 4),\n"
        "      decide (|s| < 5/4 ∧ f = j/2-top79), decide (cost ≤ 1),\n"
        "      decide (m ≤ k ∧ k ≤ K ∧ K ≤ 8 ∧ 0 ≤ n ∧ n ≤ 2 ∧ n.den = 1 ∧\n"
        "        (x*2^106).den = 1 ∧ |x| ≤ 4 ∧ |y| ≤ 4 ∧ (left79 = true → K = k))])\n"
        "  " + " &&\n  ".join(calls),
        "true",
    )


CASES = tuple(control(step, twice, upper, left) for step, twice in STEPS
              for upper in (False, True) for left in (False, True))


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Motion79.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 9, 8, 38747,
        "80b615a8329dafcb2206b121f23db250fe487dd4c7380b568ed1f8c20f6ee083",
        1020, "5c62fb3e02512bbba4f2910a5cd0606a53150d65f12a10cb3dcb83ecea760361",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1318, 2691, 4985343,
        "0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348",
        148392, "74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1327, 2699, 5024090,
        "9cd266a9e534c38f23376b01875a9571a01a6819b6c978159426cb7cbb337bb3",
        149412, "7367cc4c2b3f7fef0b5a3644ec084a93a4516d17f7767d35e3c93e85d5e286df",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Motion79.lean", *parent) != suffix:
        raise ValueError("Inconsistent half-grid motion stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
