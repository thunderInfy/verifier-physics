"""Check the 428-bit local update reduction and its absolute error bound."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-high-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("penultimateArith" + name for name in (
    "Size", "Flux", "Diff", "Fixed", "Exact", "Guard", "Outer", "Center", "Neighbors", "Steps",
))
PUBLIC = (
    "compactDyadic_penultimate_faces", "compactDyadic_penultimate_arithmetic",
    "compactDyadic_penultimate_error", "compactDyadic_penultimate_small",
)
REPORTS = PARENT["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, N = 2**106, 10**32


def control(k, states, *, loss=None, outside=False):
    r = F(k, 8*B)
    a, b, d = u = tuple(map(F, states))
    compact = PARENT["CLASSIFICATION"]["compact"]
    guard = r * max(map(abs, u))
    tight = guard <= F(2, 5)
    if not (k > 2 and compact(r, 33) and all(compact(x, 32) for x in u)
            and (guard > F(1, 2)) == outside):
        raise ValueError("Unexpected input or half box.")

    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    diff = right - left
    prod = r*diff
    h = b - prod
    rn = ROUNDING["Trace"](428).rn
    change = rn(prod)
    result = rn(b-change)
    error = abs(result-h)
    small = min(abs(a), abs(d)) < F(5, 4)
    if not (ROUNDING["update"](rn, r, u) == (right, left, diff, change, result)
            and (change != prod) == (loss == "product")
            and (result != b-change) == (loss == "final")
            and bool(error) == (loss is not None)
            and (outside or error <= F(1, 2**300))
            and (outside or not error or (small and max(abs(prod), abs(h)) > B//2
                 and k in ((3, 5) if tight else (3, 5, 7))))):
        raise ValueError(f"Unexpected arithmetic at step {k} for {u}.")

    return (
        f"let r : ℚ := {r}\n"
        f"  let u : Triple ℚ := ({a}, {b}, {d})\n"
        "  let f := Paper.localFlux\n"
        "  let x := evalRounded 428 u.2.1 u.2.2 f\n"
        "  let y := evalRounded 428 u.1 u.2.1 f\n"
        "  let z := RN 428 (x-y)\n"
        "  let h := H f r u\n"
        "  let t := HRounded 428 f r u\n"
        f"  decide (2/2^109 < r ∧ decide (inBox r (1/2) u) = {str(not outside).lower()} ∧\n"
        f"    decide (inBox r (2/5) u) = {str(tight).lower()} ∧\n"
        f"    eval u.2.1 u.2.2 f = {right} ∧ eval u.1 u.2.1 f = {left} ∧\n"
        f"    x = {right} ∧ y = {left} ∧ z = {diff} ∧ RN 428 (r*z) = {change} ∧\n"
        f"    h = {h} ∧ t = {result} ∧ |t-h| = {error})",
        "true",
    )


def controls():
    m = N-1
    x = F(m, B)
    # Largest full-denominator state, with each of the two losses isolated.
    yield control(3, (m, m, x), loss="final")
    yield control(3, (-m, m, x), loss="product")
    s = 16*B//15
    yield control(3, (-x, -s, s), loss="product")
    yield control(3, (F(5, 4), F(1, B), -m))
    yield control(3, (m, 2, -m))
    yield control(3, (-m, m, -m))
    for k in (4, 8):
        s = 4*B//k
        yield control(k, (s, s, s))
        yield control(k, (-s, s, -s))
        yield control(k, (s, s, x))
    yield control(5, (16*B//25, 16*B//25, x), loss="final")
    yield control(6, (2*B//3, 2*B//3, x))
    s = 4*B//7
    yield control(7, (s, s, x), loss="final")
    yield control(7, (s, s, -x))
    yield control(7, (16*B//35, 16*B//35, x))
    yield control(8, (B//2+1, B//2, -x), outside=True)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "PenultimateArithmetic.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 14, 18, 44813,
        "81fb87407e49398537daa1f4287aad7d99193b4efb8cb66a3d2580a0e519f2ab",
        1661, "793f725fdc2a20e6dd588ada5fe27dd1b8f471b27a3eb5158e68204158deb438",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1034, 1557, 2737383,
        "1db2c46bdce49f3f0e364c665359c80cc48fb5a7cc5181a82cb4ee43193fb0ff",
        114607, "8cdd424119424e087821a3b6f39a52dbb012e290d60f8b88962bccb38107b160",
    )
    result = assemble(parent, stage())
    check_prefix(
        result, 1048, 1575, 2782196,
        "7046889396c9dc269a005a092b8e8adf17f3ca215312281075f9e19ae35c7445",
        116268, "f5a316b80e64b7ae00df122cc7dd4496bb1558b8cd070702550f5aaa89a69811",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
