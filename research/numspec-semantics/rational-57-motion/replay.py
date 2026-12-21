"""Check ordered rational neighbor motion at steps five and seven."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
_loader = runpy.run_path
PARENT = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
if runpy.run_path is not _loader:
    raise ValueError("Parent load changed the replay loader.")
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("r57Motion" + name for name in (
    "Budget", "Split", "Inside", "Local", "Small", "Trial", "Exterior", "Grid", "Unit", "Far",
))
PUBLIC = ("compactDyadic_57_motion",)
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

PARENT_PINS = (
    1486, 3493, 6883645,
    "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
    171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
)

B, CAP = 2**106, 10**12
HALF = F(1, 2)


def flux(x, y):
    return (x*x+y*y-2*max(abs(x), abs(y))*(y-x))/4


def compact(x):
    return (abs(x.numerator) < 10**32 and x.denominator < 10**32
            and x.denominator.bit_count() == 1)


def control(k, s, t, small_left, upper, X, n, y, Y, kind):
    r = F(k, 2**109)
    T = F(16*B, 5*k)+F(3081006, k)
    x, z = F(X, B), F(X+n, B)
    a, d, A, D = (x, y, z, Y) if small_left else (y, x, Y, z)
    b = s if upper else t

    def update(left, center, right):
        return center-r*(flux(center, right)-flux(left, center))

    lo, hi = update(a, b, d), update(A, b, D)
    cost = 2*(hi-lo)/r
    gap = update(A, t, D)-update(a, s, d)
    left = 2*(flux(A, b)-flux(a, b))
    right = 2*(flux(b, d)-flux(b, D))
    if cost != left+right or min(left, right) < 0:
        raise ValueError("Unexpected split cost.")
    if kind == "exterior":
        trial = 2*b+F(3, 8) if small_left else b+F(1, 8)
        if (y, Y, cost) != (-b-HALF, -b, trial):
            raise ValueError("Unexpected exterior half step.")
    elif (left, right) != ((A-a)*(b+(a+A)/2), (D-d)*(b-(d+D)/2)):
        raise ValueError("Unexpected interior cost.")
    if (gap == 0) != (kind == "tie"):
        raise ValueError("Unexpected exact tie.")

    near_x, near_y = (z, Y) if upper else (x, y)
    if not (a <= A and d <= D and T-2000000 < s < t and abs(near_x) < F(5, 4)
            and abs(near_y) <= s and near_y < -T+8000000):
        raise ValueError("Unexpected order or frozen endpoint.")
    fits = list(map(compact, (a, d, A, D, s)))
    # At five, an odd half step here exceeds the reduced numerator limit.
    if all(fits) != (k != 5 or kind not in ("exterior", "rightHalf")):
        raise ValueError("Unexpected compactness.")
    if kind == "short":
        C = cost-F(1, B)
    elif kind == "cap":
        C = F(CAP)
    elif kind in ("trial", "exterior", "smallHalf", "rightHalf"):
        C = F(CAP-1)
        if cost < CAP:
            raise ValueError("Expected an excessive trial cost.")
    else:
        C = cost
    accept = all(fits) and cost <= C < CAP
    if accept != (kind in ("tie", "still", "move", "free")):
        raise ValueError("Unexpected motion budget decision.")
    if accept and not (0 <= n and 319*n <= 100*k*C and max(abs(x), abs(z)) <= 2
                       and -s <= y <= Y < -T+20000000 and (not small_left or y == Y)):
        raise ValueError("Unexpected motion witness.")

    fixed = " ∧ y = Y" if small_left else ""
    return (
        f"let r57MotionK : ℚ := {k}\n"
        "  let k := r57MotionK\n"
        "  let r := k/2^109\n"
        "  let T := 16*2^106/(5*k)+3081006/k\n"
        f"  let s : ℚ := {s}\n  let t : ℚ := {t}\n"
        f"  let a : ℚ := {a}\n  let d : ℚ := {d}\n"
        f"  let A : ℚ := {A}\n  let D : ℚ := {D}\n"
        f"  let b := {'s' if upper else 't'}\n"
        f"  let C : ℚ := {C}\n"
        f"  let x := {'a' if small_left else 'd'}\n"
        f"  let z := {'A' if small_left else 'D'}\n"
        f"  let y := {'d' if small_left else 'a'}\n"
        f"  let Y := {'D' if small_left else 'A'}\n"
        "  let f := Paper.localFlux\n  let h := H f r\n"
        "  let cost := 2*(h (A,b,D)-h (a,b,d))/r\n"
        "  let fits := [a,d,A,D,s].map fun u => decide (u.num.natAbs < 10^32 ∧\n"
        "    u.den < 10^32 ∧ u.den = 2^u.den.log2)\n"
        "  let near := fun p q : ℚ => decide (|p| < 5/4 ∧ q < -T+8000000 ∧ |q| ≤ s)\n"
        f"  decide (T = {T} ∧ T-2000000 < s ∧ s < t ∧ a ≤ A ∧ d ≤ D ∧\n"
        f"    fits = {str(fits).lower()} ∧ near {'z Y' if upper else 'x y'} = true ∧\n"
        f"    h (a,b,d) = {lo} ∧ h (A,b,D) = {hi} ∧ h (A,t,D)-h (a,s,d) = {gap} ∧\n"
        f"    2*(eval A b f-eval a b f) = {left} ∧ 2*(eval b d f-eval b D f) = {right} ∧\n"
        f"    cost = {cost} ∧ decide (cost ≤ C) = {str(cost <= C).lower()} ∧\n"
        f"    decide (C < 10^12) = {str(C < CAP).lower()} ∧\n"
        f"    x*2^106 = {X} ∧ (z-x)*2^106 = {n} ∧\n"
        f"    (cost ≤ C → C < 10^12 → 319*{n} ≤ 100*k*C ∧ |x| ≤ 2 ∧ |z| ≤ 2 ∧\n"
        f"      -s ≤ y ∧ Y < -T+20000000{fixed}))",
        "true",
    )


def controls():
    for k, mesh, h, i, X in ((5, 1, 5, 3, B//2), (7, 2, 7, 2, -B//4)):
        j = (16*mesh*B)//(5*k)
        s, t = F(j, mesh), F(j+5, mesh)
        unit = F(1, mesh)
        for upper in (False, True):
            # Exact ties with a moving left neighbor and a stationary small right one.
            tie_s = t-h*unit
            yield control(k, tie_s, t, False, upper, X, 0,
                          i*unit-tie_s, (i+1)*unit-tie_s, "tie")
            # Synthetic controls isolate the two motion costs.
            for small_left in (False, True):
                def sample(kind, start, n, u=-s, v=-s):
                    return control(k, s, t, small_left, upper, start, n, u, v, kind)

                yield sample("still", 0, 0)
                far = -s if small_left else -s+unit
                yield sample("move", -B//2, 10**12, -s, far)
                yield sample("short", 0, 1)
                yield sample("cap", 0, 1)
                yield sample("smallHalf", -3*B//2 if upper else B, B//2)
                if upper:
                    yield sample("exterior", 0, 0, -s-HALF, -s)
                else:
                    yield sample("trial", 0, 0, -s, -s+12000000)
                    yield control(k, s, 10**40+F(1, 3), small_left, upper,
                                  0, 1, -s, -s, "free")
                if small_left:
                    yield sample("rightHalf", 0, 0, -s, -s+HALF)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Range57Motion.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 11, 60, 125273,
        "5f3fb05247aab5bb16a981c52b83b4d7284064b73809d9c74047f69803b21dec",
        1469, "ae0da821432cbe3f22b4d90adf9dadce9497c4d60c2f0c60c58c62b60b88ffea",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    loader = runpy.run_path
    parent = PARENT["replay"]()
    if runpy.run_path is not loader:
        raise ValueError("Parent replay changed the replay loader.")
    check_prefix(parent, *PARENT_PINS)
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1497, 3553, 7008918,
        "952428c20d62a4523140853a3f395a73c6c7156d6c5595f6c5303e49007f8b5c",
        172764, "94cff01a0efdb50e63d174d39d75c645c015a8bf6370f3e57354f5471fd7bf49",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Range57Motion.lean", *parent) != suffix:
        raise ValueError("Inconsistent motion stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
