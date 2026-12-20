"""Check the one-unit compact dyadic drop and its five rounded gaps."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-compact-miss/replay.py"))
assemble = PARENT["assemble"]
verify = PARENT["verify"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]

PUBLIC = (
    "unitMissWitness", "unitMiss_compact", "unitMiss_guard", "unitMiss_gap",
    "unitMiss_exact", "unitMissRoundedGap", "unitMiss_422", "unitMiss_423",
    "unitMiss_424", "unitMiss_425", "unitMiss_426", "unitMiss_detected",
    "compactDyadic_unit_miss",
)
REPORTS = PARENT["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in PUBLIC)


def exact(r, t):
    x, b, z = t
    flux = PARENT["FAMILY"]["flux"]
    right, left = flux(b, z), flux(x, b)
    diff = right - left
    if not (max(abs(x), abs(z)) <= b and 4*diff == 4*b*b - 2*b*(x+z) + z*z - x*x):
        raise ValueError("Unexpected local flux difference.")
    return right, left, diff, r*diff, b - r*diff


def rationals(values):
    return "(" + ", ".join(map(str, values)) + ")"


def controls():
    T = F(2**106)
    e = 1/T
    r = e/2
    u, v = (-1-e, T-1, -2+2*e), (F(-1), T, -2+2*e)
    compact = PARENT["CLASSIFICATION"]["compact"]
    if not compact(r, 33) or not all(compact(q, 32) for q in u+v):
        raise ValueError("Expected compact dyadic inputs.")
    half, tick, unit = F(1, 2), r*e, F(1, 2**321)
    if max(r*abs(q) for q in u+v) != half or r*v[1] != half:
        raise ValueError("Unexpected guard maximum.")
    h, j = exact(r, u), exact(r, v)
    if 4*(j[2]-h[2]) != 8*T + e*e or h[-1]-j[-1] != unit:
        raise ValueError("Unexpected exact cancellation.")

    rounding = PARENT["ROUNDING"]
    for p, units in enumerate((0, 0, -4, 0, 1), 422):
        rn = rounding["Trace"](p).rn
        a, b = (rounding["update"](rn, r, t) for t in (u, v))
        if a[-1]-b[-1] != units*unit:
            raise ValueError(f"Unexpected rounded gap at {p} bits.")
        for c in (half-tick, half, half+tick):
            guards = (
                r > 0, all(r*abs(q) <= c for q in u), all(r*abs(q) <= c for q in v),
                all(x <= y for x, y in zip(u, v, strict=True)),
            )
            if guards != (True, True, c >= half, True):
                raise ValueError("Unexpected guard failure.")
            verdicts = all(guards) and h[-1] > j[-1], all(guards) and a[-1] > b[-1]
            yield (
                f"let p := {p}\n  let c : ℚ := {c}\n"
                "  let w := unitMissWitness\n  let g : Claim := ⟨Paper.localFlux,c⟩\n"
                "  let f := g.flux\n  let r := w.lam\n  let u := w.u\n  let v := w.v\n"
                "  let guards := (decide (0 < r), decide (inBox r c u), decide (inBox r c v),\n"
                "    decide (ordered u v))\n"
                "  let exactRow : Triple ℚ → ℚ × ℚ × ℚ × ℚ × ℚ := fun t =>\n"
                "    let (x, y, z) := t\n"
                "    let R := eval y z f\n    let L := eval x y f\n"
                "    let d := R - L\n    (R, L, d, r*d, H f r t)\n"
                "  let roundedRow : Triple ℚ → ℚ × ℚ × ℚ × ℚ × ℚ := fun t =>\n"
                "    let (x, y, z) := t\n"
                "    let R := evalRounded p y z f\n    let L := evalRounded p x y f\n"
                "    let d := RN p (R - L)\n    (R, L, d, RN p (r*d), HRounded p f r t)\n"
                f"  decide (r = {r} ∧ u = {rationals(u)} ∧ v = {rationals(v)}) &&\n"
                f"  decide (r * |v.2.1| = {half} ∧ guards = {str(guards).lower()}) &&\n"
                f"  decide (exactRow u = {rationals(h)} ∧ exactRow v = {rationals(j)}) &&\n"
                f"  decide (roundedRow u = {rationals(a)} ∧ roundedRow v = {rationals(b)}) &&\n"
                f"  decide (H f r u - H f r v = {unit} ∧ unitMissRoundedGap p = {units*unit}) &&\n"
                f"  decide ((check g w, checkRounded p g w) = {str(verdicts).lower()})",
                "true",
            )


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "UnitMiss.lean").read_text(encoding="utf-8")
    suffix = PARENT["FAMILY"]["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 13, 15, 81855,
        "fa91f180bf3cb9c6a613310682115193caf3a49f0d7d18f79be19899abc2c997",
        1239, "709459a7f1c269d2a6300eefdec1cd006b9d5d21d453868770a26ae34ea88df6",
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
        result, 1023, 1489, 2694973,
        "acf741fa9d28e1a41cf317e5eaf611c59b6851db84818695a9b547fb9ac520f7",
        112881, "fe283aa06a772787651dcbb5120d693fe7b0c68ff7cdefdc699ed8c8df01cac6",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=2400)
