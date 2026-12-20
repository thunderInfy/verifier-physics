"""Replay two compact local Rusanov drops missed at 214 through 428 bits."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-compact-miss/replay.py"))
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
verify = PARENT["verify"]

PUBLIC = (
    "macroMissThree", "macroMissOne", "macroMissB", "macroMissOneB",
    "macroMissB_lt_half", "macroMissOneB_lt", "macroMiss_states",
    "macroMissThree_compact", "macroMissOne_compact",
    "macroMissThree_exact", "macroMissOne_exact", "macroMissThree_loss", "macroMissOne_loss",
    "macroMissThree_equal", "macroMissOne_equal", "macroMiss_recovery", "macroMiss_verdicts",
    "compactDyadic_macro_range", "compactDyadic_macro_miss",
)
PRODUCER = PARENT["PRODUCER"]
REPORTS = PRODUCER["reports"](
    (f"NumSpec.Edge.{name}", "depends on axioms: [propext, Quot.sound]"
     if name == "macroMiss_states" else PRODUCER["STANDARD"]) for name in PUBLIC
)

T = 2**106
R, L, Q = F(3, 8*T), F(1, 4*T**2), F(1, 32*T**3)
# Parameters g, m, n, h, k for the two prescribed exact gaps.
SAMPLES = (
    ("macroMissThree", "macroMissB", 3, 3, 63,
     3294071886453136139566329968232, 2706356843595553504419912852289),
    ("macroMissOne", "macroMissOneB", 1, -2, 62,
     2952062052824590157706918724693, 2772558899007913395896762256571),
)
# Signed errors for the two differences, the two corrections and the resulting gap.
ROWS = {
    3: ((1, 0, 3, 0, 0), (1, 0, 3, 0, 0), (0, 0, -1, 0, 4),
        (0, 0, 0, 0, 3), (0, 0, 0, 0, 3)),
    1: ((0, 1, -4, 3, 8), (0, 1, 0, 3, 4), (0, 0, 0, -1, 0),
        (0, 0, 0, 0, 1), (0, 0, 0, 0, 1)),
}


def construct(g, m, n, h, k):
    b = F(2*m*T + g - 27, 18)
    s = F((g-27)*h + 6*m + n*T, 54)
    change = F(96*T*h - 2*m*h + n, 9)
    d = (change - 6*s*h - 3*h*h - k*k) / (2*k) - s
    if any(x.denominator != 1 for x in (b, s, change, d)):
        raise ValueError("Nonintegral construction parameter.")
    u, v = (-(b+3)/T, s, -d), (-b/T, s+h, -(d+k-h))
    compact = PARENT["CLASSIFICATION"]["compact"]
    if not compact(R, 33) or not all(compact(x, 32) for x in u+v):
        raise ValueError("Expected compact step and states.")
    bound = max(R*abs(x) for x in u+v)
    if not (all(x < y for x, y in zip(u, v, strict=True)) and bound == R*v[1] < F(1, 2)):
        raise ValueError("Unexpected order or guard maximum.")
    return u, v, bound


def exact(z):
    a, b, d = z
    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    diff = right - left
    return right, left, diff, R*diff, FAMILY["update"](R, z)


def values(row):
    return "(" + ", ".join(map(str, row)) + ")"


def guards(name, u, v, bound, p, drop, gap):
    cases = []
    for c in (bound-F(1, 2**109), bound, bound+F(1, 2**109), F(1, 2)):
        guard = (R > 0, all(R*abs(x) <= c for x in u), all(R*abs(x) <= c for x in v),
                 all(x <= y for x, y in zip(u, v, strict=True)))
        if guard != (True, True, c >= bound, True):
            raise ValueError("Unexpected guard failure.")
        verdict = all(guard) and drop > 0, all(guard) and gap > 0
        cases.append(f"probe ({c}) = ({str(guard).lower()}, {str(verdict).lower()})")
    return (
        f"let w := {name}\n  let r := w.lam\n  let probe := fun c : ℚ =>\n"
        "    let claim : Claim := ⟨Paper.localFlux,c⟩\n"
        "    ((decide (0 < r), decide (inBox r c w.u), decide (inBox r c w.v),\n"
        "      decide (ordered w.u w.v)),\n"
        f"      (check claim w, checkRounded {p} claim w))\n"
        "  decide (" + " ∧\n    ".join(cases) + ")",
        "true",
    )


def controls():
    for name, limit, g, m, n, h, k in SAMPLES:
        u, v, bound = construct(g, m, n, h, k)
        x, y = exact(u), exact(v)
        drop = x[-1] - y[-1]
        if drop != g*Q:
            raise ValueError("Wrong exact drop.")
        yield (
            f"let w := {name}\n  let f := Paper.localFlux\n"
            "  let run := fun z : Triple ℚ =>\n"
            "    let r := eval z.2.1 z.2.2 f\n    let l := eval z.1 z.2.1 f\n"
            "    (r, l, r-l, w.lam*(r-l), H f w.lam z)\n"
            f"  decide (w.lam = {R} ∧ w.u = {values(u)} ∧ w.v = {values(v)} ∧\n"
            f"    {limit} = {bound} ∧ run w.u = {values(x)} ∧\n"
            f"    run w.v = {values(y)} ∧ H f w.lam w.u - H f w.lam w.v = {drop})",
            "true",
        )
        if g == 3:
            for p in range(214, 428):
                rn = ROUNDING["Trace"](p).rn
                a, b = (ROUNDING["update"](rn, R, z)[-1] for z in (u, v))
                if a != b:
                    raise ValueError(f"Expected a tie at {p} bits.")
            yield (
                f"let w := {name}\n  (List.range 214).all fun i =>\n"
                "    let run := HRounded (214+i) Paper.localFlux w.lam\n"
                "    decide (run w.u = run w.v)",
                "true",
            )
        for p, row in enumerate(ROWS[g], 426):
            trace = ROUNDING["Trace"](p)
            a, b = (ROUNDING["update"](trace.rn, R, z) for z in (u, v))
            gap = a[-1] - b[-1]
            errors = ((a[2]-x[2])/L, (b[2]-y[2])/L, (a[3]-x[3])/Q, (b[3]-y[3])/Q, gap/Q)
            if errors != row or (p >= 429 and (a, b) != (x, y)):
                raise ValueError(f"Unexpected trace for {g} units at {p} bits.")
            yield trace.comparison()
            yield (
                f"let w := {name}\n  let f := Paper.localFlux\n  let p := {p}\n"
                "  let run := fun z : Triple ℚ =>\n"
                "    let r := evalRounded p z.2.1 z.2.2 f\n"
                "    let l := evalRounded p z.1 z.2.1 f\n"
                "    let d := RN p (r-l)\n"
                "    (r, l, d, RN p (w.lam*d), HRounded p f w.lam z)\n"
                f"  decide (run w.u = {values(a)} ∧\n    run w.v = {values(b)} ∧\n"
                f"    HRounded p f w.lam w.u - HRounded p f w.lam w.v = {gap})",
                "true",
            )
            yield guards(name, u, v, bound, p, drop, gap)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "MacroMiss.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 19, 33, 137444,
        "ccf18aa53d98df725fb45b89efce179a82cc5262e7534f58f997ff391f546ded",
        1910, "c07b2b7b2788a7c067660da687a86e7564e75ac4bc3d7f2453d734995c38d584",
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
        result, 1029, 1507, 2750562,
        "8061298f1138ac8d8e85c3cfb78d0abf0e8e8fd43547b23f733b028317d90f3b",
        113552, "018ccbb766bf75f96579f412b0ecb0aa4d4ef11d6dcff26ac9f105ca517d26d3",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
