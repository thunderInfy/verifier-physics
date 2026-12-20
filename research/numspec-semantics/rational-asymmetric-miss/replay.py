"""Replay the asymmetric compact dyadic verdict lower bound."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-compact-miss/replay.py"))
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PUBLIC = (
    "asymmetricCenter", "asymmetricGuard", "asymmetricWitness", "asymmetric_cancellation",
    "asymmetric_guard", "asymmetric_compact", "asymmetric_gap", "asymmetric_exact",
    "asymmetric_equal", "asymmetric_verdicts", "asymmetric_strict", "asymmetric_detected",
    "compactDyadic_asymmetric_lower", "compactDyadic_asymmetric_bracket",
    "compactDyadic_asymmetric_half_bracket",
)
PRIVATE = ("asymmetric_triple",)
SMALLER = {
    "asymmetricCenter": "depends on axioms: [propext]",
    "asymmetric_cancellation": "depends on axioms: [propext]",
    "asymmetric_triple": "depends on axioms: [propext, Quot.sound]",
}
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", SMALLER.get(name, PRODUCER["STANDARD"])) for name in PUBLIC + PRIVATE),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

A = F(2, 5) + F(4, 5*2**107)


def controls():
    a = F(2**108 - 1, 5)
    z, e, r = a-1, F(1, 2**106), F(1, 2**107)
    u, v = (-e, a, -z), (-e, a+1, -z)
    compact = PARENT["CLASSIFICATION"]["compact"]
    if not (a.denominator == 1 and compact(r, 33) and all(compact(x, 32) for x in u+v)):
        raise ValueError("Expected compact dyadic step and states.")
    h, j = (FAMILY["update"](r, t) for t in (u, v))
    slope = (4*a+2+z+e)/2
    below = A - F(1, 2**215)
    if not (5*a+1 == 2**108 and r*(a+1) == A and r*a < F(2, 5) < below < A < F(1, 2)
            and h > j > 0 and h-j == r*slope-1 == r*e/2 == F(1, 2**214)):
        raise ValueError("Unexpected asymmetric guard or exact gap.")

    for p in range(214, 321):
        rn = ROUNDING["Trace"](p).rn
        x, y = (ROUNDING["update"](rn, r, t)[-1] for t in (u, v))
        if not (x >= y > 0 and (x > y) == (p == 320)):
            raise ValueError(f"Unexpected rounded order at {p} bits.")
        bounds = (A, below, F(2, 5), F(1, 2)) if p in (214, 319, 320) else (A,)
        for c in bounds:
            guards = (
                r > 0, all(r*abs(t) <= c for t in u), all(r*abs(t) <= c for t in v),
                all(s <= t for s, t in zip(u, v, strict=True)),
            )
            if guards != (True, True, c >= A, True):
                raise ValueError("Unexpected asymmetric box or order guard.")
            verdicts = all(guards) and h > j, all(guards) and x > y
            yield (
                f"let p := {p}\n  let c : ℚ := {c}\n"
                "  let w := asymmetricWitness\n  let g : Claim := ⟨Paper.localFlux,c⟩\n"
                "  let r := w.lam\n  let u := w.u\n  let v := w.v\n"
                "  let guards := (decide (0 < r), decide (inBox r c u), decide (inBox r c v),\n"
                "    decide (ordered u v))\n"
                "  let h := H g.flux r u\n  let j := H g.flux r v\n"
                "  let x := HRounded p g.flux r u\n  let y := HRounded p g.flux r v\n"
                f"  decide (asymmetricCenter = {a} ∧ asymmetricGuard = {A} ∧ r = {r} ∧\n"
                f"    u = ({-e},{a},{-z}) ∧ v = ({-e},{a+1},{-z})) &&\n"
                f"  decide (guards = {str(guards).lower()}) &&\n"
                f"  decide (h = {h} ∧ j = {j} ∧ h-j = {h-j} ∧ 0 < j ∧ j < h) &&\n"
                f"  decide (x = {x} ∧ y = {y} ∧ 0 < y ∧ {'y < x' if y < x else 'y = x'}) &&\n"
                f"  decide ((check g w, checkRounded p g w) = {str(verdicts).lower()})",
                "true",
            )


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "AsymmetricMiss.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 16, 116, 221616,
        "c29193ef166db9b90da1520d70de597a8ec9b6c0cb6578801cc188133e144a31",
        2042, "d96b0c309af0df4e3507fce1dbcbdc36fb0b95caab1bb8e0cab016357d4e11e3",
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
        result, 1026, 1590, 2834734,
        "30aacfa6ce7ac8a6ed0282284920bf4527cbd816c9fd52dcc10e2691cf96d300",
        113684, "42a07a1303335d8ff36aecd5395bad02f3c452434005a20dec9675f71870dfdb",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
