"""Check the 429-bit reduction to rounding the exact local update once."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-compact-miss/replay.py"))
CLASSIFICATION = PARENT["CLASSIFICATION"]
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = (
    "highArithCorners", "highArithDiff", "highArithSmall", "highArithStep",
    "highArithFixed", "highArithGuard", "highArithOuter", "highArithCoarse",
    "highArithFinish",
)
PUBLIC = ("compactDyadic_high_arithmetic",)
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, N = 2**106, 10**32


def control(k, states, *, changed=False):
    r = F(k, 8*B)
    a, b, d = u = tuple(map(F, states))
    compact = CLASSIFICATION["compact"]
    if not (compact(r, 33) and all(compact(x, 32) for x in u)
            and 2 < k and r*max(map(abs, u)) <= F(1, 2)):
        raise ValueError("Invalid compact arithmetic sample.")

    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    diff = right - left
    prod = r*diff
    h = b - prod
    rn = ROUNDING["Trace"](429).rn
    result = rn(h)
    trace = ROUNDING["update"](rn, r, u)
    small = min(abs(a), abs(d)) < 2
    if not (trace == (right, left, diff, prod, result)
            and abs(diff) < 2**214 and 2**214 % diff.denominator == 0
            and (small or 2**213 % diff.denominator == 0)
            and (k != 3 or not small or abs(prod) < B)
            and (result != h) == changed
            and (not changed or (k == 3 and abs(h) > B and small))):
        raise ValueError(f"Unexpected arithmetic at step index {k} for {u}.")

    return (
        f"let r : ℚ := {r}\n"
        f"  let u : Triple ℚ := ({a}, {b}, {d})\n"
        "  let f := Paper.localFlux\n"
        "  let x := evalRounded 429 u.2.1 u.2.2 f\n"
        "  let y := evalRounded 429 u.1 u.2.1 f\n"
        "  let z := RN 429 (x-y)\n"
        "  let h := H f r u\n"
        "  decide (2/2^109 < r ∧ inBox r (1/2) u ∧\n"
        f"    eval u.2.1 u.2.2 f = {right} ∧ eval u.1 u.2.1 f = {left} ∧\n"
        f"    x = {right} ∧ y = {left} ∧ z = {diff} ∧ RN 429 (r*z) = {prod} ∧\n"
        f"    h = {h} ∧ RN 429 h = {result} ∧ HRounded 429 f r u = {result})",
        "true",
    )


def controls():
    m = N - 1
    tiny = F(B+1, B)
    for x in (F(-1, B), tiny):
        yield control(3, (m, m, x), changed=True)
        yield control(3, (-x, -m, -m), changed=True)
    yield control(3, (tiny, 0, -2))
    yield control(3, (2, F(1, B), -tiny))
    yield control(3, (m, m, 2))
    yield control(3, (-m, m, -m))
    for s in (1, -1):
        yield control(4, (s*B, s*B, s*B))
        yield control(4, (-s*B, s*B, -s*B))
    yield control(5, (tiny, 4*B//5, -B//2))
    yield control(5, (B//2, -(4*B//5), -tiny))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "HighArithmetic.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 10, 14, 31752,
        "e38dc41ef3e4f95d0aaf72f04315dd1c545c821db3fd7fe7f8c52677996b5693",
        1139, "b8537239609732b30f9b6ed204bf430d12d9c77f043e5b831210a71d583cf4d4",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1010, 1474, 2613118,
        "0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5",
        111642, "b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38",
    )
    result = assemble(parent, stage())
    check_prefix(
        result, 1020, 1488, 2644870,
        "c126f08e885b3e8bbf28ca45107633578c71e798ebd798bb869c57fbb8be5e14",
        112781, "3c5c0733c16f2538a91c982d72ec7eac7408312a3e5e9b327eae484dcdfdcf8d",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
