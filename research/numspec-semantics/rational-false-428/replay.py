"""Compare an exact tie and its reflection with five operation-rounded traces."""

from fractions import Fraction as F
from math import isqrt
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-penultimate-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PUBLIC = (
    "false428", "false428B", "false428_compact", "false428B_eq", "false428B_bounds",
    "false428_guard", "false428_tie", "false428_gaps", "false428_corrections",
    "false428_outputs", "false428_exact", "false428_rounded_iff", "compactDyadic_false428",
)
REPORTS = PRODUCER["standard"](f"NumSpec.Edge.{name}" for name in PUBLIC)

B, GRID, Q = 2**106, F(1, 2**109), F(1, 2**323)
R = 5*GRID
# Signed correction errors at u and v, then lower minus upper update, all in Q.
ROWS = ((1, -3, -4), (1, 1, 0), (0, 1, 1), (0, 0, 0), (0, 0, 0))


def construct():
    t = 78*B//100
    s, A = 11*B//8-t, B//2+21
    M = 8*s*A + 4*A*A + 16*(t-s)*(F(8*B, 5)-s-t)
    if (t-s) % 5 or M.denominator != 1:
        raise ValueError("Nonintegral quadratic target.")
    y = 1 + isqrt(4*t*t + M.numerator) - 2*t
    p = (y*y + 4*t*y - M)/11
    if p.denominator != 1 or not (0 < p/B < F(y, 2) < A < s < t):
        raise ValueError("Unexpected left numerator or center dominance.")
    u, v = (-p/B, F(s), F(-A)), (p/B, F(t), F(-y, 2))
    bound = R*t
    if not F(21, 50) < bound < F(39, 80) < F(1, 2):
        raise ValueError("Unexpected guard range.")
    for a, b, d in (u, v):
        four_d = 4*b*b + 2*b*(-d-a) + d*d - a*a
        if b - R*four_d/4 != FAMILY["update"](R, (a, b, d)):
            raise ValueError("Expanded difference disagrees with the flux.")
    return u, v, bound


def exact(z):
    a, b, d = z
    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    diff = right - left
    return right, left, diff, R*diff, FAMILY["update"](R, z)


def reflect(z):
    return tuple(-x for x in reversed(z))


def values(row):
    return "(" + ", ".join(map(str, row)) + ")"


def guards(witness, u, v, bound, j, drop, gap):
    cases = []
    for c in (bound-GRID, bound, bound+GRID):
        guard = (R > 0, all(R*abs(x) <= c for x in u), all(R*abs(x) <= c for x in v),
                 all(x <= y for x, y in zip(u, v, strict=True)))
        if guard != (True, R*abs(u[1]) <= c, R*abs(v[1]) <= c, True):
            raise ValueError("Unexpected box or order failure.")
        verdict = all(guard) and drop > 0, all(guard) and gap > 0
        if verdict != (False, j == 428 and c >= bound):
            raise ValueError("Expected only an isolated false positive.")
        cases.append(f"probe ({c}) = ({str(guard).lower()}, {str(verdict).lower()})")
    return (
        witness + "  let probe := fun c : ℚ =>\n"
        "    let claim : Claim := ⟨Paper.localFlux,c⟩\n"
        "    ((decide (0 < w.lam), decide (inBox w.lam c w.u), decide (inBox w.lam c w.v),\n"
        "      decide (ordered w.u w.v)),\n"
        f"      (check claim w, checkRounded {j} claim w))\n"
        "  decide (" + " ∧\n    ".join(cases) + ")",
        "true",
    )


def controls():
    lower, upper, bound = construct()
    for reflected in (False, True):
        if reflected:
            u, v = reflect(upper), reflect(lower)
            witness = (
                "let flip := fun z : Triple ℚ => (-z.2.2, -z.2.1, -z.1)\n"
                "  let w : Witness := ⟨false428.lam, flip false428.v, flip false428.u⟩\n"
            )
        else:
            u, v = lower, upper
            witness = "let w := false428\n"
        compact = CLASSIFICATION["compact"]
        if not (compact(R, 33) and all(compact(x, 32) for x in u+v)
                and all(a < b for a, b in zip(u, v, strict=True))
                and max(R*abs(x) for x in u+v) == bound):
            raise ValueError("Invalid compact pair.")
        x, y = exact(u), exact(v)
        if x[-1] != y[-1] or not 0 < abs(x[-1]) < B//2:
            raise ValueError("Expected a small nonzero common update.")
        if not reflected and not (0 < x[3] < B//2 < y[3] < B and x[3]/Q % 8 == y[3]/Q % 8 == 3):
            raise ValueError("Unexpected correction magnitudes or residues.")
        yield (
            witness + "  let f := Paper.localFlux\n"
            "  let run := fun z : Triple ℚ =>\n"
            "    let r := eval z.2.1 z.2.2 f\n    let l := eval z.1 z.2.1 f\n"
            "    (r, l, r-l, w.lam*(r-l), H f w.lam z)\n"
            f"  decide (w.lam = {R} ∧ w.u = {values(u)} ∧ w.v = {values(v)} ∧\n"
            f"    false428B = {bound} ∧ run w.u = {values(x)} ∧ run w.v = {values(y)})",
            "true",
        )
        for j, (du, dv, g) in enumerate(ROWS, 426):
            trace = ROUNDING["Trace"](j)
            a, b = (ROUNDING["update"](trace.rn, R, z) for z in (u, v))
            gap = a[-1] - b[-1]
            errors = ((a[3]-x[3])/Q, (b[3]-y[3])/Q)
            if (errors != ((-dv, -du) if reflected else (du, dv)) or gap != g*Q
                    or a[:3] != x[:3] or b[:3] != y[:3]
                    or a[-1] != u[1]-a[3] or b[-1] != v[1]-b[3]):
                raise ValueError(f"Unexpected operation trace at {j} bits.")
            yield trace.comparison()
            yield (
                witness + f"  let f := Paper.localFlux\n  let j := {j}\n"
                "  let run := fun z : Triple ℚ =>\n"
                "    let r := evalRounded j z.2.1 z.2.2 f\n"
                "    let l := evalRounded j z.1 z.2.1 f\n"
                "    let d := RN j (r-l)\n"
                "    (r, l, d, RN j (w.lam*d), HRounded j f w.lam z)\n"
                f"  decide (run w.u = {values(a)} ∧ run w.v = {values(b)} ∧\n"
                f"    HRounded j f w.lam w.u - HRounded j f w.lam w.v = {gap})",
                "true",
            )
            yield guards(witness, u, v, bound, j, x[-1]-y[-1], gap)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "False428.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 13, 32, 129268,
        "44e3354a629aabe087a7f5b197f05f459b4d40ed4add9d1e458cc7f0d0dbe80b",
        1327, "260672c3c4ffef46ca22638140eeaf1d883b463d6ad9576c005a0e10dde3a098",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1132, 2088, 3732746,
        "6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3",
        126799, "d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1145, 2120, 3862014,
        "4101627e34964ccc875c8d58b6ebd73cf504062f30cead6116e733e37adba573",
        128126, "6a1454860a93905420f70fcd048fd070307f76f79791e7664c447ea6955ef0dc",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "False428.lean", *parent) != suffix:
        raise ValueError("Inconsistent false positive stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
