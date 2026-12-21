"""Replay the 422-bit agreement interval and the fixed 406-bit discrepancy and tail."""

from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-range-423/replay.py"))
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_prefix = PARENT["check_prefix"]
check_declarations = PARENT["check_declarations"]
checked_file = PARENT["checked_file"]
verify = PARENT["verify"]

PARENT_PINS = (
    2136, 4877, 10779267,
    "16466652ba40ce65ef4bc83367668631f3debcdb994426d3d47a67d5bf58a74e",
    242808, "9d43e7dd4281e1a48063327995908882c597c5754998bf220d4a49f13cdc5337",
)

NAMES = {
    "Exclude": (
        "r422ExcludeResidue", "r422ExcludeSmall", "r422ExcludeGap", "r422ExcludeSquare",
        "r422ExcludeMargin", "compactDyadic_422_exclude",
    ),
    "Reject": (
        "compactDyadic_422_reject",
    ),
    "Agreement": (
        "compactDyadic_422_agree_iff", "compactDyadic_422_through_range",
    ),
    "Spurious": (
        "spurious406Guard", "spurious406", "spurious406_compact", "spurious406_gaps",
        "spurious406_verdicts", "compactDyadic_406_cutoff",
    ),
    "Tail": (
        "r406TailFits", "r406TailFixed", "r406TailFace", "r406TailFaceExact",
        "r406TailAudit", "r406TailExact", "spurious406_exact_tail", "spurious406_tail",
        "spurious406_least_cutoff",
    ),
}


def axioms(name):
    if name == "r422ExcludeResidue":
        return "depends on axioms: [propext, Quot.sound]"
    if name == "r406TailFits":
        return "depends on axioms: [propext]"
    return PRODUCER["STANDARD"]


AGREEMENT = """namespace NumSpec.Edge

example {c : ℚ} : 422 ∈ compactDyadicCutoffs c ↔ c < first428E + first428Step := by
  constructor
  · intro h
    exact compactDyadic_422_agree_iff.mp (h.2 422 le_rfl)
  · intro hi
    exact ⟨by decide, fun _ hp => compactDyadic_422_through_range hp hi⟩

example : compactDyadicAgrees 422 first428E :=
  compactDyadic_422_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 423 first428E :=
  compactDyadic_422_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 424 first428E :=
  compactDyadic_422_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 512 first428E :=
  compactDyadic_422_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 422 (first428E + 9/2^111) :=
  compactDyadic_422_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 423 (first428E + 9/2^111) :=
  compactDyadic_422_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 424 (first428E + 9/2^111) :=
  compactDyadic_422_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 512 (first428E + 9/2^111) :=
  compactDyadic_422_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 422 (first428E + 3/2^109 - 1/2^215) :=
  compactDyadic_422_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 423 (first428E + 3/2^109 - 1/2^215) :=
  compactDyadic_422_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 424 (first428E + 3/2^109 - 1/2^215) :=
  compactDyadic_422_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 512 (first428E + 3/2^109 - 1/2^215) :=
  compactDyadic_422_through_range (by decide) (by decide +kernel)

example : ¬ compactDyadicAgrees 422 (first428E + 3/2^109) := by
  rw [compactDyadic_422_agree_iff]
  decide +kernel

example : compactDyadicAgrees 423 (first428E + 3/2^109) :=
  compactDyadic_423_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 424 (first428E + 3/2^109) :=
  compactDyadic_423_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 512 (first428E + 3/2^109) :=
  compactDyadic_423_through_range (by decide) (by decide +kernel)

example : ¬ compactDyadicAgrees 422 (first428E + 4/2^109) := by
  rw [compactDyadic_422_agree_iff]
  decide +kernel

example : compactDyadicAgrees 423 (first428E + 4/2^109) :=
  compactDyadic_423_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 424 (first428E + 4/2^109) :=
  compactDyadic_423_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 512 (first428E + 4/2^109) :=
  compactDyadic_423_through_range (by decide) (by decide +kernel)

example : CompactDyadicWitness tExA := tExAtA.1

example : tExA.lam * |tExA.v.2.1| = first428E + first428Step := by decide +kernel

example : H Paper.localFlux tExA.lam tExA.v - H Paper.localFlux tExA.lam tExA.u =
    (-85) / 2^323 := by decide +kernel

example : HRounded 422 Paper.localFlux tExA.lam tExA.v -
    HRounded 422 Paper.localFlux tExA.lam tExA.u = (0) / 2^323 := by decide +kernel

example : check ⟨Paper.localFlux, first428E + first428Step⟩ tExA = true := by decide +kernel

example : checkRounded 422 ⟨Paper.localFlux, first428E + first428Step⟩ tExA = false := by
  decide +kernel

example : CompactDyadicWitness tExB := tExAtB.1

example : tExB.lam * |tExB.v.2.1| = first428E + first428Step := by decide +kernel

example : H Paper.localFlux tExB.lam tExB.v - H Paper.localFlux tExB.lam tExB.u =
    (-235) / 2^323 := by decide +kernel

example : HRounded 422 Paper.localFlux tExB.lam tExB.v -
    HRounded 422 Paper.localFlux tExB.lam tExB.u = (-256) / 2^323 := by decide +kernel

example : check ⟨Paper.localFlux, first428E + first428Step⟩ tExB = true := by decide +kernel

example : checkRounded 422 ⟨Paper.localFlux, first428E + first428Step⟩ tExB = true := by
  decide +kernel

end NumSpec.Edge
"""

TAIL = """namespace NumSpec.Edge

-- Check each endpoint before correction rounding, after it and after final rounding.
example :
    let w := spurious406
    let f := Paper.localFlux
    let z := HRounded 405 f w.lam w.u
    let h : ℚ := 8192 / 2^323
    let row := fun (p : ℕ) (t : Triple ℚ) (before step after : ℚ) =>
      let (a, b, d) := t
      let diff := RN p (evalRounded p b d f - evalRounded p a b f)
      let x := w.lam * diff
      2^101 ≤ x ∧ x < 2^102 ∧ 1 / (2 : ℚ)^(p-102) = step*h ∧
      b - x = z + before*h ∧ |RN p x - x| < step*h/2 ∧
      b - RN p x = z + after*h ∧ HRounded p f w.lam t = b - RN p x
    row 405 w.u 56 128 0 ∧ row 405 w.v (-36) 128 0 ∧
    row 406 w.u (-6) 64 0 ∧ row 406 w.v (-36) 64 (-64) ∧
    row 407 w.u (-6) 32 0 ∧ row 407 w.v (-5) 32 0 := by decide +kernel

-- Diagnostic only. Replace the upper right face by the other midpoint neighbor.
example :
    let w := spurious406
    let (a, b, d) := w.v
    let f := Paper.localFlux
    let avg : Flux := .scale (1/4) (.add (.square .L) (.square .R))
    let diss : Flux := .scale (1/2) (.mul (.max (.abs .L) (.abs .R)) (.sub .R .L))
    let raw := evalRounded 406 b d avg - evalRounded 406 b d diss
    let face := evalRounded 406 b d f
    let alt := face - 1/2^200
    let x := w.lam * RN 406 (alt - evalRounded 406 a b f)
    let z := HRounded 405 f w.lam w.u
    2^205 ≤ raw ∧ raw < 2^206 ∧ raw = (face + alt)/2 ∧
    RN 406 raw = face ∧ RN 406 alt = alt ∧
    b - x = z + 26 * (8192/2^323) ∧ RN 406 (b - RN 406 x) = z := by decide +kernel

example :
    let w := spurious406
    let s : Claim := ⟨Paper.localFlux,spurious406Guard⟩
    let c := spurious406Guard - 1/2^215
    0 < w.lam ∧ ordered w.u w.v ∧ inBox w.lam s.bound w.u ∧ inBox w.lam s.bound w.v ∧
    check s w = false ∧ checkRounded 405 s w = false ∧
    checkRounded 406 s w = true ∧ checkRounded 407 s w = false ∧
    c < s.bound ∧ ¬ inBox w.lam c w.v ∧
    checkRounded 406 ⟨Paper.localFlux,c⟩ w = false := by decide +kernel

example :
    let w := spurious406
    let out := fun p => HRounded p Paper.localFlux w.lam
    let gap := fun p => out p w.v - out p w.u
    gap 407 = 0 ∧ gap 408 = 0 ∧ gap 420 = 98944/2^323 ∧ gap 421 = 98960/2^323 ∧
    out 420 w.v ≠ H Paper.localFlux w.lam w.v := by decide +kernel

example {p : ℕ} (hp : 421 ≤ p) :
    let w := spurious406
    HRounded p Paper.localFlux w.lam w.u = H Paper.localFlux w.lam w.u ∧
    HRounded p Paper.localFlux w.lam w.v = H Paper.localFlux w.lam w.v :=
  spurious406_exact_tail hp

example {c : ℚ} (hc : spurious406Guard ≤ c) :
    let s : Claim := ⟨Paper.localFlux,c⟩
    IsLeast {p₀ : ℕ | 1 ≤ p₀ ∧ ∀ p : ℕ, p₀ ≤ p →
      checkRounded p s spurious406 = check s spurious406} 407 :=
  spurious406_least_cutoff hc

example {c : ℚ} (hc : spurious406Guard ≤ c) {p : ℕ}
    (hp : p ∈ compactDyadicCutoffs c) : 407 ≤ p :=
  compactDyadic_406_cutoff hc hp

end NumSpec.Edge
"""


def fragment(key, prefix):
    bits = 406 if key in ("Spurious", "Tail") else 422
    name = f"Range{bits}{key}.lean"
    reports = PRODUCER["reports"](
        ((f"NumSpec.Edge.{n}", axioms(n)) for n in NAMES[key]),
        {f"NumSpec.Edge.{n}" for n in NAMES[key] if n.startswith(("r422", "r406"))},
    )
    suffix = checked_file(HERE, prefix, name, reports, ())
    if key in ("Agreement", "Tail"):
        examples = AGREEMENT if key == "Agreement" else TAIL
        suffix = assemble(suffix, FAMILY["stage"](examples, (), ()))
    return suffix


PINS = {
    "Exclude": (
        6, 0, 7349,
        "87e34ed9e2dad527e09341e412cb4275562a6e7eb34020f34af363f5d1aa097b",
        629, "bc9f93bcebcc33bb84221a39a2d58a57c7d1f48818f1f7983a9c0c926baf86c6",
    ),
    "Reject": (
        1, 0, 2063,
        "ad0526be45a2750fdbc4dec6d2d4ad14ab6f652f4a8357b6b841f8c168c72d53",
        99, "a6b302ff1be6f88e9d7fa52c21822ff30c9bb9dd7437713fe393e74565afdbea",
    ),
    "Agreement": (
        2, 0, 5716,
        "0ac1f3f8c92e33317de0feec76403dd836d0f2a5a33a673697301e570015dfbd",
        208, "e2e2a41e7fd68b64e9d6a667537295dff64967fac716051dad83337ce3b4db59",
    ),
    "Spurious": (
        6, 0, 3110,
        "ddb3e5e23c9fbadfc1968c5730b1280bbef26aee293d682be8b0f0f8d44b273a",
        556, "6d96f4fb3b58c6d8d51bf9775d2c8ea4b1cbb544a002309763824999a91273f2",
    ),
    "Tail": (
        9, 0, 7249,
        "49d6cfdb8beb098e4d26d585d4e577262e88a18554b3672f363f630e88ef3878",
        895, "62add2efc05a7b09f4db8db1e3383adf051c2ca08be331c7ff8a10bce3784d5b",
    ),
}

PREFIXES = {
    "Exclude": (
        2142, 4877, 10786616,
        "6cfd45959778e6e1e073a671eab20215f75287bda419c54e0bf18e46bc928a7f",
        243437, "0c2cc8d7a6841344aed20ab6f342062fd72b260ad61f77353b6aeab6fe6a3d20",
    ),
    "Reject": (
        2143, 4877, 10788679,
        "dbf9e577d5e433f9b6a25b0fe252052498ab7f3253b38af59f1c9e726ff09f7a",
        243536, "1c2fda27935b229efc3f6afd9a762d469f70e69235614a14c808ca291856ffee",
    ),
    "Agreement": (
        2145, 4877, 10794395,
        "5239ea0097bf9327298c69badc6e06948a06ba3b194124d94e725d474befba64",
        243744, "36f287a147fafa964a4aa79cb183199e3cd5d3996de87fcad62221c7d167f7ca",
    ),
    "Spurious": (
        2151, 4877, 10797505,
        "6a4d219a6f0af72f721aa4017a8f8aa68b55b5a4ea9d9ebd1141bcab6f54b5aa",
        244300, "969e8b743145793314586f6a56dd5466088e5f86f5844dc787fce08e70afd4e4",
    ),
    "Tail": (
        2160, 4877, 10804754,
        "b459b22d094b9130ebe2b08095d4eda37292b236ad6db5359f799f2ca4404fc9",
        245195, "1447ab4fc871208fc98efc9f3968baf5f230fd4f848a913c35729571d6a34ca2",
    ),
}
FINAL_PINS = PREFIXES["Tail"]


def append(prefix, key):
    suffix = fragment(key, prefix)
    check_prefix(suffix, *PINS[key])
    result = assemble(prefix, suffix)
    check_prefix(result, *PREFIXES[key])
    return result


def replay() -> tuple[bytes, bytes]:
    result = PARENT["replay"]()
    check_prefix(result, *PARENT_PINS)
    for key in NAMES:
        result = append(result, key)
    check_declarations(*result)
    check_prefix(result, *FINAL_PINS)
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=10800)
