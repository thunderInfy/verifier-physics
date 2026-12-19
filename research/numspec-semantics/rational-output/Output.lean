namespace NumSpec.Edge

/-- Keep all guards exact and round each completed update once, with ties upward. -/
def checkOutput (p : ℕ) (s : Claim) (w : Witness) : Bool :=
  decide (0 < w.lam ∧ inBox w.lam s.bound w.u ∧ inBox w.lam s.bound w.v ∧
    ordered w.u w.v ∧
    proposalIndex p (H s.flux w.lam w.v) < proposalIndex p (H s.flux w.lam w.u))

theorem checkOutput_implies_check {p : ℕ} {s : Claim} {w : Witness}
    (h : checkOutput p s w = true) : check s w = true := by
  rw [checkOutput, decide_eq_true_eq] at h
  rw [check, decide_eq_true_eq]
  obtain ⟨pos, hu, hv, ord, drop⟩ := h
  exact ⟨pos, hu, hv, ord, lt_of_not_ge fun le => drop.not_ge (proposalIndex_mono p le)⟩

theorem checkOutput_sound {p : ℕ} {s : Claim} {w : Witness}
    (h : checkOutput p s w = true) : ¬ s.holds :=
  sound s w (checkOutput_implies_check h)

local notation "outU" => H Paper.localFlux fixedWitness.lam fixedWitness.u
local notation "outV" => H Paper.localFlux fixedWitness.lam fixedWitness.v

theorem fixedWitness_output_binade :
    (1/4 ≤ outU ∧ outU < 1/2) ∧ (1/4 ≤ outV ∧ outV < 1/2) := by
  decide +kernel

/-- Every rounding boundary for p ≤ q becomes an integer at scale 2^(q+2). -/
private theorem no_output_boundary {p q : ℕ} (hp : p ≤ q) {a b : ℚ} {m : ℤ}
    (lo : (m : ℚ) < 2^(q+2) * b) (hi : 2^(q+2) * a < (m : ℚ) + 1) :
    ¬ proposalIndex p b < proposalIndex p a := by
  intro drop
  let j := proposalIndex p a
  have lower : 2^(p+1) * b + 1/2 < (j : ℚ) := Int.floor_lt.mp drop
  have upper : (j : ℚ) ≤ 2^(p+1) * a + 1/2 := Int.floor_le _
  have scale (x : ℚ) :
      2^(q+2) * x = (2^(p+1) * x * 2) * 2^(q-p) := by
    rw [show q + 2 = (p + 1 + 1) + (q - p) by omega, pow_add, pow_succ]
    ring
  rw [scale] at lo hi
  have left : (m : ℚ) < (2 * (j : ℚ) - 1) * 2^(q-p) :=
    lo.trans (mul_lt_mul_of_pos_right (by linarith only [lower]) (by positivity))
  have right : (2 * (j : ℚ) - 1) * 2^(q-p) < (m : ℚ) + 1 :=
    lt_of_le_of_lt (mul_le_mul_of_nonneg_right (by linarith only [upper]) (by positivity)) hi
  have h₁ : m < (2*j - 1) * 2^(q-p) := by exact_mod_cast left
  have h₂ : (2*j - 1) * 2^(q-p) < m + 1 := by exact_mod_cast right
  exact h₂.not_ge (Int.add_one_le_iff.mpr h₁)

theorem fixedWitness_output_lt_iff (p : ℕ) :
    proposalIndex p outV < proposalIndex p outU ↔ 264 ≤ p := by
  constructor
  · intro drop
    by_contra small
    let m : ℤ := 19761849896501961598633683779697938320771083805642044150525956861200027562375929
    have cell : (m : ℚ) < 2^265 * outV ∧ 2^265 * outV < 2^265 * outU ∧
        2^265 * outU < (m : ℚ) + 1 := by decide +kernel
    exact no_output_boundary (p := p) (q := 263) (by omega) cell.1 cell.2.2 drop
  · intro large
    by_cases boundary : p = 264
    · subst p
      decide +kernel
    have scale : (2 : ℚ)^266 ≤ 2^(p+1) := pow_le_pow_right₀ (by decide) (by omega)
    have gap : 1 < 2^(p+1) * (outU - outV) :=
      lt_of_lt_of_le (by decide +kernel)
        (mul_le_mul_of_nonneg_right scale (sub_nonneg.mpr fixedWitness_drop.2.2.le))
    rw [mul_sub] at gap
    unfold proposalIndex
    rw [← Int.add_one_le_iff, ← Int.floor_add_one]
    apply Int.floor_mono
    linarith only [gap]

theorem fixedWitness_checkOutput_iff (p : ℕ) {arg : List ℕ} {c : ℚ}
    (decoded : unpackProposal arg = some c) :
    checkOutput p ⟨Paper.localFlux, c⟩ fixedWitness = true ↔
      264 ≤ p ∧ ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  rw [← fixedWitness_check_iff decoded, ← fixedWitness_output_lt_iff]
  constructor
  · intro h
    refine ⟨?_, checkOutput_implies_check h⟩
    rw [checkOutput, decide_eq_true_eq] at h
    exact h.2.2.2.2
  · rintro ⟨drop, exactCheck⟩
    rw [check, decide_eq_true_eq] at exactCheck
    obtain ⟨pos, hu, hv, ord, _⟩ := exactCheck
    rw [checkOutput, decide_eq_true_eq]
    exact ⟨pos, hu, hv, ord, drop⟩

theorem fixedWitness_output_correct_iff (p : ℕ) :
    (∀ arg c, unpackProposal arg = some c →
      (checkOutput p ⟨Paper.localFlux, c⟩ fixedWitness = true ↔
        ¬ (⟨Paper.localFlux, c⟩ : Claim).holds)) ↔ 264 ≤ p := by
  constructor
  · intro correct
    have half : unpackProposal [49, 47, 50] = some (1/2) := by decide +kernel
    have hit := (correct _ _ half).mpr Paper.refuted
    exact ((fixedWitness_checkOutput_iff p half).mp hit).1
  · intro large arg c decoded
    rw [fixedWitness_checkOutput_iff p decoded, and_iff_right large]

end NumSpec.Edge
