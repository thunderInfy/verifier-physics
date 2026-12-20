"""Replay the compact right-neighbor miss and its recovery."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-compact-miss/replay.py"))
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
assemble = PARENT["assemble"]
verify = PARENT["verify"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]

PUBLIC = (
    "rightMissWitness", "rightMiss_compact", "rightMiss_gap", "rightMiss_residual",
    "rightMiss_equal", "rightMiss_recovered", "rightMiss_exact", "rightMiss_detected",
    "compactDyadic_right_miss",
)
REPORTS = PARENT["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in PUBLIC)

T = F(2**106)
E = 1/T
R = E/2
U, V = (F(-3), T-1, F(0)), (F(-3), T, E)
HALF = F(1, 2)
GRID = F(1, 2**215)


def exact(triple):
    x, b, z = triple
    right, left = FAMILY["flux"](b, z), FAMILY["flux"](x, b)
    diff = right - left
    if 4*diff != 4*b*b - 2*b*(x+z) + z*z - x*x:
        raise ValueError("Unexpected local flux difference.")
    return right, left, diff, R*diff, FAMILY["update"](R, triple)


def values(row):
    return "(" + ", ".join(map(str, row)) + ")"


def controls():
    compact = PARENT["CLASSIFICATION"]["compact"]
    if not compact(R, 33) or not all(compact(z, 32) for z in U+V):
        raise ValueError("Expected compact dyadic inputs.")
    u, v = exact(U), exact(V)
    gap = u[-1] - v[-1]
    if not (max(R*abs(z) for z in U+V) == HALF and
            v[2]-u[2] == 2*T + E**2/4 and gap == F(1, 2**321)):
        raise ValueError("Unexpected guard or exact residual.")

    for p in range(425, 431):
        trace = ROUNDING["Trace"](p)
        a, b = (ROUNDING["update"](trace.rn, R, z) for z in (U, V))
        # The only inexact operation moves from the right flux to the flux difference.
        loss = {x: x-y for x, (_, y) in trace.rows.items() if x != y}
        expected = {v[0]: E**2/4} if p == 425 else {v[2]: E**2/4} if p == 426 else {}
        rounded_gap = a[-1] - b[-1]
        if loss != expected or a != u or rounded_gap != (gap if p >= 427 else 0):
            raise ValueError(f"Unexpected trace at {p} bits.")
        yield (
            f"let p := {p}\n  let w := rightMissWitness\n  let r := w.lam\n"
            "  let f := Paper.localFlux\n"
            "  let exact := fun (t : Triple ℚ) =>\n"
            "    let right := eval t.2.1 t.2.2 f\n"
            "    let left := eval t.1 t.2.1 f\n"
            "    let d := right - left\n"
            "    (right, left, d, r*d, H f r t)\n"
            "  let rounded := fun (t : Triple ℚ) =>\n"
            "    let right := evalRounded p t.2.1 t.2.2 f\n"
            "    let left := evalRounded p t.1 t.2.1 f\n"
            "    let d := RN p (right - left)\n"
            "    (right, left, d, RN p (r*d), HRounded p f r t)\n"
            f"  decide (r = {R} ∧ w.u = {values(U)} ∧ w.v = {values(V)}) &&\n"
            f"  decide (exact w.u = {values(u)} ∧ exact w.v = {values(v)}) &&\n"
            f"  decide (rounded w.u = {values(a)} ∧ rounded w.v = {values(b)}) &&\n"
            f"  decide (H f r w.u - H f r w.v = {gap} ∧\n"
            f"    HRounded p f r w.u - HRounded p f r w.v = {rounded_gap})",
            "true",
        )
        for c in (HALF-GRID, HALF, HALF+GRID):
            guards = (
                R > 0, all(R*abs(z) <= c for z in U), all(R*abs(z) <= c for z in V),
                all(x <= y for x, y in zip(U, V, strict=True)),
            )
            if guards != (True, True, c >= HALF, True):
                raise ValueError("Unexpected guard failure.")
            verdicts = all(guards) and gap > 0, all(guards) and rounded_gap > 0
            yield (
                f"let p := {p}\n  let c : ℚ := {c}\n  let w := rightMissWitness\n"
                "  let g : Claim := ⟨Paper.localFlux,c⟩\n"
                "  let guards := (decide (0 < w.lam), decide (inBox w.lam c w.u),\n"
                "    decide (inBox w.lam c w.v), decide (ordered w.u w.v))\n"
                f"  decide (guards = {str(guards).lower()} ∧\n"
                f"    (check g w, checkRounded p g w) = {str(verdicts).lower()})",
                "true",
            )


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "RightMiss.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 9, 24, 31867,
        "8ec2b3717bd33923ea1b74894f670b1d8f2c2de08ced9fdfb39521ff4c47114b",
        950, "b4d92d547da3303826b129541979526917519d4865b1353b92e43aa95a71d3ca",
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
        result, 1019, 1498, 2644985,
        "1c63b71d2afa6b2730707126c262fb7baf98789fb17ed09b40ad589a797ae5f2",
        112592, "510194538ee162bf1653982aad8bcbe4a502b3a94136e4202ceb5177640eb305",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=2400)
