"""Replay the finite exact threshold for compact dyadic witnesses."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-state-classification/replay.py"))
FAMILY = PARENT["FAMILY"]
MINIMUM = PARENT["SHARP"]["MINIMUM"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = MINIMUM["checked_stage"]
verify = PARENT["verify"]

PUBLIC = (
    "compactExactK", "compactExactB", "compactExactRange", "compactExact_sample",
    "compactDyadicWitness_exact_failure_iff", "compactDyadicWitness_exact_minimum",
)
PRIVATE = (
    "compactExact_field", "compactExact_triple", "compactExact_drop", "compactExact_floor",
    "compactExact_hit", "compactExact_increment", "compactExact_speed", "compactExact_local",
    "compactExact_grid", "compactExact_dvd", "compactExact_scale", "compactExact_recover",
    "compactExact_lower",
)
PRODUCER = MINIMUM["PRODUCER"]
SMALLER = {
    "compactExactK": "depends on axioms: [propext]",
    "compactExact_triple": "depends on axioms: [propext, Quot.sound]",
}
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", SMALLER.get(name, PRODUCER["STANDARD"])) for name in PUBLIC + PRIVATE),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

N, T = 10**32, 2**215
C = F(N, 3*N-2)


def control(m, first, k, c):
    s, t = F(m-1, 2**106), F(m, 2**106)
    u, v = (-s, s, -s), (-s, t, -s)
    r = F(k, 2**109)
    compact = PARENT["compact"]
    if not compact(r, 33) or not all(compact(z, 32) for z in u+v):
        raise ValueError("Expected compact dyadic inputs.")

    guards = (
        r > 0, all(r*abs(z) <= c for z in u), all(r*abs(z) <= c for z in v),
        all(x <= y for x, y in zip(u, v, strict=True)),
    )
    if guards != (True, F(k*(m-1), T) <= c, F(k*m, T) <= c, True):
        raise ValueError("Unexpected guard failure.")
    h, j = (FAMILY["update"](r, z) for z in (u, v))
    if not (h > 0 and j > 0 and h-j == (t-s)*(r*(t+2*s)-1)):
        raise ValueError("Unexpected exact update or difference.")
    if (h > j, h < j) != (k == first, k == first-1):
        raise ValueError("Unexpected order across the first failing step.")
    verdict = all(guards) and j < h
    if verdict != (k == first and F(m*first, T) <= c):
        raise ValueError("Unexpected checker verdict.")

    return (
        f"let m : ℕ := {m}\n  let c : ℚ := {c}\n"
        f"  let w : Witness := ⟨{r}, ({-s},{s},{-s}), ({-s},{t},{-s})⟩\n"
        "  let g : Claim := ⟨Paper.localFlux,c⟩\n"
        "  let r := w.lam\n  let u := w.u\n  let v := w.v\n"
        "  let guards := (decide (0 < r), decide (inBox r c u), decide (inBox r c v),\n"
        "    decide (ordered u v))\n"
        "  let a := H g.flux r u\n  let b := H g.flux r v\n"
        f"  decide (compactExactK m = {first} ∧ compactExactB m = {F(m*first, T)}) &&\n"
        f"  decide (guards = {str(guards).lower()}) &&\n"
        f"  decide (a = {h} ∧ b = {j} ∧ 0 < a ∧ 0 < b ∧ {'b < a' if j < h else 'a < b'}) &&\n"
        f"  decide (check g w = {str(verdict).lower()})",
        "true",
    )


def controls():
    for m in (N//2+1, N-613518, N-1, N):
        first = T // (3*m-2) + 1
        candidate = F(m*first, T)
        if not N//2 < m <= N or not C < candidate:
            raise ValueError("Expected an admissible index above the state limit.")
        for k in (first, first-1):
            box = F(m*k, T)
            for c in dict.fromkeys((candidate, candidate-F(1, T), box, box-F(1, T), C, F(-1))):
                yield control(m, first, k, c)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "CompactExact.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 19, 40, 80155,
        "3932486f4ed15cabd4b4ee554c81dc926c5d5c7022b0d6b500caf50d14d60c6c",
        2180, "9c90fcbca940e254d902e9c9c3a1015338fa80b54dfb50cd7c2555c3fe07882a",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 968, 1326, 2318865,
        "8c8482c64b01f2ab18fd71c71e105becca37f1ae39591e073558a079ffac1603",
        106739, "a11b49fb5c5438256eecaf547ea741a8fde4504a2260b151845795436aaf484e",
    )
    result = assemble(parent, stage())
    check_prefix(
        result, 987, 1366, 2399020,
        "2f13d42c4263e928ecdc66c516d47b7e05ed4b907cd416b40e588f38f362ed28",
        108919, "5200228c32ce4fcc0857e994eaed84818f1bd827f55ecc717faa63e22172c127",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
