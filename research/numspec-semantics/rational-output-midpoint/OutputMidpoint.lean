namespace NumSpec.Edge

local notation "xₘ" => ((9 : ℚ) / 8)
local notation "yₘ" => (((9 : ℚ) * 10^31 - 1) / (8 * 10^31 - 1))

def midpointWitness : Witness :=
  ⟨8/27, (-xₘ, xₘ, -xₘ), (-xₘ, yₘ, -xₘ)⟩

theorem midpointWitness_fields :
    let w := midpointWitness
    ordered w.u w.v ∧ CompactStates w.u ∧ CompactStates w.v ∧
    w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33 ∧ 64 < witnessDepth w := by
  decide +kernel

theorem midpointWitness_ratio :
    0 < midpointWitness.lam ∧ 1/3 < midpointWitness.lam * yₘ ∧
    midpointWitness.lam * yₘ ≤ (1 + 1 / refutationLimit) / 3 := by
  decide +kernel

theorem midpointWitness_outputs :
    let w := midpointWitness
    let a := H Paper.localFlux w.lam w.u
    let b := H Paper.localFlux w.lam w.v
    a = 3/8 ∧ b = 3/8 - w.lam * (yₘ - xₘ)^2 ∧
    1/4 ≤ a ∧ a < 1/2 ∧ 1/4 ≤ b ∧ b < 1/2 ∧ b < a := by
  decide +kernel

theorem midpointWitness_check {c : ℚ} (den : c.den < 10^32) (hc : 1/3 < c) :
    check ⟨Paper.localFlux, c⟩ midpointWitness = true := by
  obtain ⟨pos, _, upper⟩ := midpointWitness_ratio
  have boxY : midpointWitness.lam * yₘ ≤ c := by
    apply upper.trans
    rw [div_le_iff₀ (by norm_num), mul_comm]
    exact refutation_gap den hc
  have boxX := (mul_le_mul_of_nonneg_left (by decide +kernel : xₘ ≤ yₘ) pos.le).trans boxY
  have negX : midpointWitness.lam * |-xₘ| ≤ c := by
    rw [abs_neg, abs_of_nonneg (by decide +kernel : 0 ≤ xₘ)]
    exact boxX
  obtain ⟨_, _, _, _, _, _, drop⟩ := midpointWitness_outputs
  rw [check, decide_eq_true_eq]
  refine ⟨pos, ⟨negX, ?_, negX⟩, ⟨negX, ?_, negX⟩, midpointWitness_fields.1, drop⟩
  · simpa only [abs_of_nonneg (by decide +kernel : 0 ≤ midpointWitness.u.2.1)] using boxX
  · simpa only [abs_of_nonneg (by decide +kernel : 0 ≤ midpointWitness.v.2.1)] using boxY

theorem midpointWitness_check_iff {arg : List ℕ} {c : ℚ} (decoded : unpackProposal arg = some c) :
    check ⟨Paper.localFlux, c⟩ midpointWitness = true ↔
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  refine ⟨sound _ _, fun fail => midpointWitness_check ((unpackProposal_iff _ _).mp decoded).2.2.1 ?_⟩
  exact lt_of_not_ge (mt (local_holds_iff c).mpr fail)

/-- At one bit the upper output is a tie. The ceilings give nearest with ties down. -/
theorem midpointWitness_one_bit :
    let w := midpointWitness
    let a := H Paper.localFlux w.lam w.u
    let b := H Paper.localFlux w.lam w.v
    4*a = 3/2 ∧ 1 < 4*b ∧ 4*b < 3/2 ∧
    proposalIndex 1 b < proposalIndex 1 a ∧ evenProposalIndex 1 b < evenProposalIndex 1 a ∧
    ⌈4*a - 1/2⌉ = (1 : ℤ) ∧ ⌈4*b - 1/2⌉ = (1 : ℤ) := by
  decide +kernel

private theorem midpoint_scaled {p : ℕ} (hp : 2 ≤ p) :
    let w := midpointWitness
    2 ^ (p + 1) * H Paper.localFlux w.lam w.u = ((3 * 2 ^ (p - 2) : ℤ) : ℚ) := by
  dsimp only
  rw [midpointWitness_outputs.1, show p + 1 = p - 2 + 3 by omega, pow_add]
  push_cast
  ring

private theorem midpoint_separation {p : ℕ} {a b : ℚ} {i : ℤ}
    (scaled : 2 ^ (p + 1) * a = (i : ℚ)) :
    proposalIndex p b < proposalIndex p a ↔ 1/2 < 2 ^ (p + 1) * (a - b) := by
  have upper : proposalIndex p a = i := by
    apply Int.floor_eq_iff.mpr
    rw [scaled]
    constructor <;> linarith
  rw [upper, proposalIndex, Int.floor_lt, mul_sub, scaled]
  constructor <;> intro h <;> linarith

/-- Only the two exact outputs are rounded, to nearest with ties up. -/
theorem midpointWitness_output_iff {p : ℕ} (hp : 1 ≤ p) :
    proposalIndex p (H Paper.localFlux midpointWitness.lam midpointWitness.v) <
      proposalIndex p (H Paper.localFlux midpointWitness.lam midpointWitness.u) ↔
    p = 1 ∨ 218 ≤ p := by
  by_cases one : p = 1
  · subst p
    exact iff_of_true midpointWitness_one_bit.2.2.2.1 (.inl rfl)
  rw [midpoint_separation (midpoint_scaled (p := p) (by omega)), or_iff_right one]
  let d := H Paper.localFlux midpointWitness.lam midpointWitness.u -
    H Paper.localFlux midpointWitness.lam midpointWitness.v
  have small : 2^218 * d < 1/2 := by decide +kernel
  have large : 1/2 < 2^219 * d := by decide +kernel
  have mono : Monotone (fun n : ℕ => 2^n * d) := by
    intro m n le
    exact mul_le_mul_of_nonneg_right (pow_le_pow_right₀ (by decide) le) (by decide +kernel)
  constructor
  · intro separated
    by_contra! low
    exact separated.not_ge ((mono (show p + 1 ≤ 218 by omega)).trans small.le)
  · intro high
    exact large.trans_le (mono (show 219 ≤ p + 1 by omega))

end NumSpec.Edge
