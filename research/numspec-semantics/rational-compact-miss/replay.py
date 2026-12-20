"""Replay the compact dyadic verdict lower bound and precision bracket."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-compact-exact/replay.py"))
CLASSIFICATION = PARENT["PARENT"]
SHARP = CLASSIFICATION["SHARP"]
FAMILY = PARENT["FAMILY"]
ROUNDING = CLASSIFICATION["ROUNDING"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PUBLIC = (
    "compactMissM", "compactMissB", "compactMissWitness", "compactMiss_compact",
    "compactMiss_exact", "compactMiss_equal", "compactMiss_verdicts", "compactMiss_detected",
    "compactDyadic_sample_lower", "compactDyadicPrecisions", "compactDyadic_sample_bracket",
    "compactDyadic_half_bracket",
)
PRODUCER = PARENT["PRODUCER"]
REPORTS = PRODUCER["reports"](
    (f"NumSpec.Edge.{name}", "depends on axioms: [propext]" if name == "compactMissM"
     else PRODUCER["STANDARD"]) for name in PUBLIC
)

N, T = 10**32, 2**215
INDEX = N - 613518
K = T // (3*INDEX - 2) + 1
B, C = F(INDEX*K, T), F(N, 3*N - 2)


def controls():
    s, t, r = F(INDEX-1, 2**106), F(INDEX, 2**106), F(K, 2**109)
    u, v = (-s, s, -s), (-s, t, -s)
    compact = CLASSIFICATION["compact"]
    if not compact(r, 33) or not all(compact(z, 32) for z in u+v):
        raise ValueError("Expected compact dyadic step and states.")
    h, j = (FAMILY["update"](r, z) for z in (u, v))
    if not (h > j > 0 and h-j == (t-s)*(r*(t+2*s)-1) and r*t == B
            and r*s < C < B-F(1, T) < B < F(1, 2)):
        raise ValueError("Unexpected exact drop or sample guard.")

    for p in range(214, 236):
        rn = ROUNDING["Trace"](p).rn
        a, b = (ROUNDING["update"](rn, r, z)[-1] for z in (u, v))
        if not (a >= b > 0 and (a > b) == (p == 235)):
            raise ValueError(f"Unexpected rounded order at {p} bits.")
        for c in (B, B-F(1, T), C, F(1, 2)):
            guards = (
                r > 0, all(r*abs(z) <= c for z in u), all(r*abs(z) <= c for z in v),
                all(x <= y for x, y in zip(u, v, strict=True)),
            )
            if guards != (True, True, c >= B, True):
                raise ValueError("Unexpected guard failure.")
            verdicts = all(guards) and h > j, all(guards) and a > b
            yield (
                f"let p := {p}\n  let c : ℚ := {c}\n"
                "  let w := compactMissWitness\n  let g : Claim := ⟨Paper.localFlux,c⟩\n"
                "  let r := w.lam\n  let u := w.u\n  let v := w.v\n"
                "  let guards := (decide (0 < r), decide (inBox r c u), decide (inBox r c v),\n"
                "    decide (ordered u v))\n"
                "  let h := H g.flux r u\n  let j := H g.flux r v\n"
                "  let a := HRounded p g.flux r u\n  let b := HRounded p g.flux r v\n"
                f"  decide (compactMissM = {INDEX} ∧ compactMissB = {B} ∧ r = {r} ∧\n"
                f"    u = ({-s},{s},{-s}) ∧ v = ({-s},{t},{-s})) &&\n"
                f"  decide (guards = {str(guards).lower()}) &&\n"
                f"  decide (h = {h} ∧ j = {j} ∧ 0 < j ∧ j < h) &&\n"
                f"  decide (a = {a} ∧ b = {b} ∧ 0 < b ∧ {'b < a' if b < a else 'b = a'}) &&\n"
                f"  decide ((check g w, checkRounded p g w) = {str(verdicts).lower()})",
                "true",
            )


CASES = tuple(controls())


def guard_stage(parent):
    # The exact replay already starts with the complete dyadic sharp replay.
    sharp = parent[0][:777373], parent[1][:81511]
    cached = dict(SHARP, replay=lambda: sharp)
    guard = SHARP["load_driver"]("rational-dyadic-guard", cached)
    suffix = checked_stage(guard, "DyadicGuard.lean", *sharp)
    check_prefix(
        suffix, 11, 20, 30524,
        "b38cac7178ab281a6d0e2de1687c851a18d639171039ae91c452e2cd1294da85",
        1175, "e2dfffb5974b2f3eca3c99f15d2c20d51a42c6ed7d322ce216327efaa51fe2c5",
    )
    return suffix


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "CompactMiss.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 12, 88, 183574,
        "9d93ce583948d4b0eab0ecad7fb359258d376f1fde497df09fd99e3e2942bcf6",
        1548, "7bbfc865067d6b204e788d1a58227da29d6f2218a103012bfddd7d01a232f01e",
    )
    return suffix


def parents():
    parent = PARENT["replay"]()
    check_prefix(
        parent, 987, 1366, 2399020,
        "2f13d42c4263e928ecdc66c516d47b7e05ed4b907cd416b40e588f38f362ed28",
        108919, "5200228c32ce4fcc0857e994eaed84818f1bd827f55ecc717faa63e22172c127",
    )
    common = assemble(parent, guard_stage(parent))
    check_prefix(
        common, 998, 1386, 2429544,
        "014711bced1451f8e40df526a983d84ccf1b61753a0650756069e4ace3042dfc",
        110094, "4ffab8c4515475ad355b1d42bccd2622b1d51951ef3b1feaf99db22ca1a4a94a",
    )
    return common


def replay() -> tuple[bytes, bytes]:
    result = assemble(parents(), stage())
    check_prefix(
        result, 1010, 1474, 2613118,
        "0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5",
        111642, "b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
