"""Check the quadratic residual and the compact dyadic precision bracket."""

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

PUBLIC = (
    "quadraticMissWitness", "quadraticMiss_compact", "quadraticMiss_gap",
    "quadraticMiss_exact", "quadraticMiss_equal", "quadraticMiss_verdicts",
    "quadraticMiss_rounded_gap", "quadraticMiss_detected",
    "compactDyadic_quadratic_lower", "compactDyadic_quadratic_bracket",
)
REPORTS = PRODUCER["standard"](f"NumSpec.Edge.{name}" for name in PUBLIC)


def controls():
    L, e, r = F(2**104), F(1, 2**106), F(1, 2**107)
    u, v = (-4*e, 3*L, -2*L), (-3*e, 4*L, -2*L)
    compact = CLASSIFICATION["compact"]
    if not compact(r, 33) or not all(compact(z, 32) for z in u+v):
        raise ValueError("Expected compact dyadic step and states.")
    half, delta = F(1, 2), F(1, 2**215)
    h, j = (FAMILY["update"](r, z) for z in (u, v))
    common = 11*L/8 - 3*e/4
    unit = r*e**2/4
    if not (r*4*L == half and unit == F(1, 2**321) and h > j > 0
            and (h, j) == (common + 16*unit, common + 9*unit)):
        raise ValueError("Unexpected exact updates or box threshold.")

    for p in range(214, 423):
        rn = ROUNDING["Trace"](p).rn
        a, b = (ROUNDING["update"](rn, r, z)[-1] for z in (u, v))
        if not (a >= b > 0 and a-b == (16*unit if p == 422 else 0)):
            raise ValueError(f"Unexpected rounded drop at {p} bits.")
        bounds = (half, half-delta, half+delta) if p in (214, 421, 422) else (half,)
        for c in bounds:
            guards = (
                r > 0, all(r*abs(z) <= c for z in u), all(r*abs(z) <= c for z in v),
                all(x <= y for x, y in zip(u, v, strict=True)),
            )
            if guards != (True, True, c >= half, True):
                raise ValueError("Unexpected guard failure.")
            verdicts = all(guards) and h > j, all(guards) and a > b
            yield (
                f"let p := {p}\n  let c : ℚ := {c}\n"
                "  let w := quadraticMissWitness\n  let g : Claim := ⟨Paper.localFlux,c⟩\n"
                "  let r := w.lam\n  let u := w.u\n  let v := w.v\n"
                "  let guards := (decide (0 < r), decide (inBox r c u), decide (inBox r c v),\n"
                "    decide (ordered u v))\n"
                "  let h := H g.flux r u\n  let j := H g.flux r v\n"
                "  let a := HRounded p g.flux r u\n  let b := HRounded p g.flux r v\n"
                f"  decide (r = {r} ∧ u = ({-4*e},{3*L},{-2*L}) ∧ v = ({-3*e},{4*L},{-2*L})) &&\n"
                f"  decide (guards = {str(guards).lower()}) &&\n"
                f"  decide (h = {h} ∧ j = {j} ∧ 0 < j ∧ j < h) &&\n"
                f"  decide (a = {a} ∧ b = {b} ∧ 0 < b ∧ {'b < a' if b < a else 'b = a'}) &&\n"
                f"  decide ((check g w, checkRounded p g w) = {str(verdicts).lower()})",
                "true",
            )


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "QuadraticMiss.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 10, 215, 330438,
        "a3aa988b7af6129a8e32f4682d7efc3acbd26c7aba832984e673d39852d4ca32",
        2050, "7733b5c99f5142375c6b3e3c89965a2ecf44af23e390e2bd2e886b64bdf64027",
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
        result, 1020, 1689, 2943556,
        "1ea7da2090654f886bf848aa14add4e9eb827c2d34be96a433d1449381e5c985",
        113692, "11ab487b7db760c82b40698177bbed913618869c291da17ae8cfc2404519d5e4",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
