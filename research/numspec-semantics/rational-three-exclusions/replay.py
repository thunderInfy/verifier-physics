"""Replay the compact step-three exclusions and compare full operation rounding."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-three-427-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
assemble = PARENT["assemble"]
check_prefix = PARENT["check_prefix"]
check_inventory = PARENT["check_inventory"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = (
    "tExPair", "tExA", "tExB", "tExC", "tExAt", "tExAtA", "tExAtB", "tExAtC",
    "tExPick", "tExRange",
)
PUBLIC = ("compactDyadic_three_miss_range", "compactDyadic_three_miss_423")
REPORTS = PARENT["PRIMARY"]["PRIMARY"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, U, Q = 2**106, F(1, 2**109), F(1, 2**323)
R, S = 3*U, F(86538280975580460475508272153669)
CELL, CAP = F(1, 2**215), F(801, 2000)
# Store 3X to check divisibility before extracting the grid numerator.
PAIRS = (
    ("A", -(2*B+16), 5, 1, 1, -85, (-64, -96, -96, -88, -84, -84, -85)),
    ("B", B-31, 5, 1, 0, -235, (-256, -224, -224, -232, -236, -236, -235)),
    ("C", -(5*B+16), 10, 2, 4, -20, (0, -32, -16, -16, -20, -20, -20)),
)


def compare(name, u, v, h, gap, tail, precisions, flip):
    if flip:
        reflect = PARENT["EXTENSION"]["reflect"]
        u, v = reflect(v), reflect(u)
    compact = PARENT["compact"]
    if not (compact(R, 33) and all(compact(x, 32) for x in u+v)
            and all(x <= y for x, y in zip(u, v, strict=True)) and u[1] < v[1]):
        raise ValueError("Unexpected compactness or order.")
    lo, hi = (FAMILY["update"](R, z) for z in (u, v))
    guards = tuple(R*max(map(abs, z)) for z in (u, v))
    at = R*(S+h)
    if not (hi-lo == gap*Q < 0 and sorted(guards) == [R*S, at] and at < CAP):
        raise ValueError("Unexpected exact gap or product.")

    rows = []
    for p in precisions:
        a, b = (ROUNDING["update"](ROUNDING["Trace"](p).rn, R, z)[-1] for z in (u, v))
        delta = (b-a)/Q
        if p >= 423 and delta != tail[p-423]:
            raise ValueError(f"Unexpected rounded gap for {name} at {p} bits.")
        if p <= 422 and delta < 0:
            raise ValueError(f"Expected a tie or reversal at {p} bits.")
        # Encode the actual rounded endpoints as offsets from the two exact values.
        rows.append(f"({p}, {(a-lo)/Q}, {(b-hi)/Q}, {delta}, {str(b < a).lower()})")

    probes = []
    for c in (at-CELL, at, CAP):
        left, right = (g <= c for g in guards)
        hit = left and right and hi < lo
        if hit != (c >= at):
            raise ValueError("Unexpected box admission.")
        probes.append(f"probe ({c}) {left} {right} {hit}".lower())

    triple = PARENT["EXTENSION"]["triple"]
    endpoints = "mirror base.v, mirror base.u" if flip else "base.u, base.v"
    mirror = "  let mirror := fun z : Triple ℚ => (-z.2.2, -z.2.1, -z.1)\n" if flip else ""
    return (
        f"let tExRows{name}{int(flip)} : List (ℕ × ℚ × ℚ × ℚ × Bool) := [\n    "
        + ",\n    ".join(rows) + "]\n"
        f"  let base := tEx{name}\n{mirror}"
        f"  let w : Witness := ⟨base.lam, {endpoints}⟩\n"
        "  let r := w.lam\n  let u := w.u\n  let v := w.v\n  let f := Paper.localFlux\n"
        "  let fits := fun (n : ℕ) (x : ℚ) => decide\n"
        "    (x.num.natAbs < n ∧ x.den < n ∧ x.den = 2^x.den.log2)\n"
        "  let size := fun (z : Triple ℚ) => r*max |z.1| (max |z.2.1| |z.2.2|)\n"
        f"  let lo : ℚ := {lo}\n  let hi : ℚ := {hi}\n"
        "  fits (10^33) r && [u.1,u.2.1,u.2.2,v.1,v.2.1,v.2.2].all (fits (10^32)) &&\n"
        f"  decide (r = {R} ∧ u = {triple(u)} ∧ v = {triple(v)} ∧\n"
        f"    size u = {guards[0]} ∧ size v = {guards[1]} ∧ first428E + {3*h}/2^109 = {at} ∧\n"
        "    0 < r ∧ ordered u v ∧ ¬ordered v u ∧ H f r u = lo ∧ H f r v = hi ∧\n"
        f"    (H f r v - H f r u)*2^323 = {gap}) &&\n"
        f"  tExRows{name}{int(flip)}.all fun (p, du, dv, delta, drop) =>\n"
        "    let t := HRounded p f r\n"
        "    let probe := fun (c : ℚ) (l d hit : Bool) =>\n"
        "      let g : Claim := ⟨f,c⟩\n"
        "      let bad : Witness := ⟨r,v,u⟩\n"
        "      decide (decide (inBox r c u) = l ∧ decide (inBox r c v) = d ∧\n"
        "        check g w = hit ∧ checkRounded p g w = (l && d && drop) ∧\n"
        "        check g bad = false ∧ checkRounded p g bad = false)\n"
        "    decide (t u = lo + du/2^323 ∧ t v = hi + dv/2^323 ∧\n"
        "      (t v - t u)*2^323 = delta ∧ decide (t v < t u) = drop) &&\n    "
        + " &&\n    ".join(probes),
        "true",
    )


def controls():
    selected = {p: ("B" if p % 6 in (5, 0) else "A") for p in range(320, 423)}
    selected[423] = "C"
    for name, numerator, n, h, k, gap, tail in PAIRS:
        x, rem = divmod(numerator, 3)
        if rem:
            raise ValueError("Expected an integral grid numerator.")
        u, v = (F(x, B), S, k-S), (F(x+n, B), S+h, k-S)
        ps = {p for p, key in selected.items() if key == name} | set(range(423, 430))
        for flip in (False, True):
            yield compare(name, u, v, h, gap, tail, sorted(ps), flip)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "ThreeExclusions.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 12, 6, 34774,
        "3864583df01fa0e70fd8d75059fd2a7105b14580dd97d806f4837a96ef117150",
        1225, "ecd27c512ac0ee1e47a8e9c3f14f7c43d7501b05edbffa3b3c36964eccecb493",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1614, 4130, 8647718,
        "499d8cc5bb2924f69df67b70c2e8f6c3bd7c1ade22096ae419adc8f90effd301",
        188232, "0335dd4fb0c5593a637b4c6c2dbc2ee5bba7bd28c82a4abd02c086fc8a8cbdb4",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1626, 4136, 8682492,
        "5d13693d874ac4d685747f4be22e4c21612f8e963bdaf9828990cf9d7085b116",
        189457, "029e358e5fd9d50fc7e7046056345f9ee0ae0c9133c9ca6afc926d4c67b38115",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "ThreeExclusions.lean", *parent) != suffix:
        raise ValueError("Inconsistent step-three exclusion stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
