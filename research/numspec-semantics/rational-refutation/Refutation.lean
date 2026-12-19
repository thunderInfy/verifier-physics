namespace NumSpec.Edge

def refutationLimit : ℚ := 10^32 - 1

def refutationState : ℚ := (refutationLimit - 1) / refutationLimit

def refutationWitness (c : ℚ) : Witness :=
  ⟨c, (refutationState, -1, refutationState), (refutationState, -refutationState, refutationState)⟩

/-- The declaration is a formatting parameter. It never changes the physical witness. -/
def refutationBytes (c : ℚ) (N : ℕ) : List ℕ :=
  certificateBytes N (refutationWitness c)

/-- The positive integer gap between three numerators and one denominator is at least one. -/
theorem refutation_gap {c : ℚ} (den : c.den < 10^32) (hc : 1/3 < c) :
    1 + 1 / refutationLimit ≤ 3 * c := by
  have hq : 0 < (c.den : ℚ) := by exact_mod_cast c.pos
  have upper : (c.den : ℚ) ≤ refutationLimit := by
    calc
      _ ≤ ((10^32 - 1 : ℕ) : ℚ) := by exact_mod_cast (show c.den ≤ 10^32 - 1 by omega)
      _ = refutationLimit := by decide +kernel
  have repr : c * (c.den : ℚ) = c.num := (eq_div_iff hq.ne').mp (Rat.num_div_den c).symm
  have strict : (c.den : ℚ) < 3 * c.num := by
    rw [← repr]
    linarith only [mul_lt_mul_of_pos_right hc hq]
  have integral : (c.den : ℤ) < 3 * c.num := by exact_mod_cast strict
  have gap : (c.den : ℚ) + 1 ≤ 3 * c.num := by
    exact_mod_cast (show (c.den : ℤ) + 1 ≤ 3 * c.num by omega)
  calc
    _ ≤ 1 + 1 / (c.den : ℚ) := by
      exact add_le_add_right (one_div_le_one_div_of_le hq upper) _
    _ ≤ 3 * c := by
      rw [add_comm, ← le_sub_iff_add_le, div_le_iff₀ hq]
      linarith only [gap, repr]

theorem refutation_drop (c z : ℚ) (lo : 0 ≤ z) (hi : z ≤ 1) :
    H Paper.localFlux c (z, -1, z) - H Paper.localFlux c (z, -z, z) =
      (1 - z) * ((1 + 2*z) * c - 1) := by
  simp only [H, local_eval, threeG, abs_neg, abs_one, abs_of_nonneg lo,
    max_eq_left hi, max_eq_right hi, max_self]
  ring

theorem refutationWitness_check {c : ℚ} (den : c.den < 10^32) (hc : 1/3 < c) :
    check ⟨Paper.localFlux, c⟩ (refutationWitness c) = true := by
  have pos : 0 < c := lt_trans (by decide +kernel) hc
  have lo : 0 ≤ refutationState := by decide +kernel
  have hi : refutationState < 1 := by decide +kernel
  have box : c * refutationState ≤ c := mul_le_of_le_one_right pos.le hi.le
  have margin : 3 < (1 + 2 * refutationState) * (1 + 1 / refutationLimit) := by
    decide +kernel
  have strict : 1 < (1 + 2 * refutationState) * c := by
    have bound := mul_le_mul_of_nonneg_left (refutation_gap den hc)
      (by decide +kernel : 0 ≤ 1 + 2 * refutationState)
    linarith only [margin, bound]
  rw [check, decide_eq_true_eq]
  refine ⟨pos, ?_, ?_, ?_, ?_⟩
  · simp [refutationWitness, inBox, abs_of_nonneg lo, box]
  · simp [refutationWitness, inBox, abs_of_nonneg lo, box]
  · exact ⟨le_rfl, neg_le_neg hi.le, le_rfl⟩
  · apply sub_pos.mp
    dsimp only [refutationWitness]
    rw [refutation_drop c _ lo hi.le]
    exact mul_pos (sub_pos.mpr hi) (sub_pos.mpr strict)

theorem refutationWitness_fields (c : ℚ) :
    CompactStates (refutationWitness c).u ∧ CompactStates (refutationWitness c).v ∧
      64 < witnessDepth (refutationWitness c) := by
  change CompactStates (refutationWitness 0).u ∧ CompactStates (refutationWitness 0).v ∧
    64 < witnessDepth (refutationWitness 0)
  decide +kernel

/-- Count a possible sign on each of the seven fractions and include the final LF. -/
theorem refutationBytes_length {c : ℚ} {N : ℕ} (cap : N ≤ 64)
    (num : c.num.natAbs < 10^32) (den : c.den < 10^32) :
    (refutationBytes c N).length ≤ 492 := by
  have depth : (Nat.toDigits 10 N).length ≤ 2 :=
    (Nat.length_toDigits_le_iff (by decide) (by decide)).mpr (by omega)
  have pair (q : ℚ) (digits : q.num.natAbs < 10^32 ∧ q.den < 10^32) :
      (ratChars q).length ≤ 68 := by
    have hn := (Nat.length_toDigits_le_iff (by decide : 1 < 10) (by decide : 0 < 32)).mpr digits.1
    have hd := (Nat.length_toDigits_le_iff (by decide : 1 < 10) (by decide : 0 < 32)).mpr digits.2
    unfold ratChars
    split <;> simp only [List.length_append, List.length_cons, List.length_nil] <;> omega
  have triple {t : Triple ℚ} (width : CompactStates t) : (tripleChars t).length ≤ 208 := by
    have a := pair t.1 (width _ (by simp))
    have b := pair t.2.1 (width _ (by simp))
    have d := pair t.2.2 (width _ (by simp))
    simp only [tripleChars, List.length_append, List.length_cons, List.length_nil]
    omega
  obtain ⟨hu, hv, _⟩ := refutationWitness_fields c
  have u := triple hu
  have v := triple hv
  have ratio := pair (refutationWitness c).lam ⟨num, den⟩
  simp only [refutationBytes, certificateBytes, List.length_map, List.length_append,
    List.length_cons, List.length_nil]
  omega

/-- Each allowed declaration fails the depth check after one successful physical check. -/
theorem diagnosePair_refutationBytes {arg : List ℕ} {c : ℚ} {N : ℕ}
    (decoded : unpackProposal arg = some c) (hc : 1/3 < c) (lower : 1 ≤ N) (cap : N ≤ 64) :
    diagnosePair arg (refutationBytes c N) = some (c, N, .wrongDepth, 1) := by
  obtain ⟨pos, num, den, spell⟩ := (unpackProposal_iff _ _).mp decoded
  obtain ⟨hu, hv, depth⟩ := refutationWitness_fields c
  have valid := refutationWitness_check den hc
  have report : replayPair arg (certificateBytes N (refutationWitness c)) =
      some (c, N, false, 1) := by
    rw [replayPair_iff]
    refine ⟨spell, spell ▸ proposalBytes_length num den, pos, num, den,
      (refutationBytes_length cap num den).trans (by decide), refutationWitness c, rfl,
      ⟨lower, cap, hu, hv, num.trans (by decide), den.trans (by decide)⟩, ?_⟩
    simp [checkFirstCenter, (cap.trans_lt depth).ne']
  rw [refutationBytes, diagnosePair_of_replayPair report, valid]
  rfl

theorem diagnosePair_refutation_iff (arg : List ℕ) (c : ℚ) :
    (∃ file N d calls, diagnosePair arg file = some (c, N, d, calls) ∧ d ≠ .invalidWitness) ↔
      unpackProposal arg = some c ∧ 1/3 < c := by
  constructor
  · rintro ⟨file, N, d, calls, result, valid⟩
    exact ⟨(diagnosePair_sound result).2.1,
      lt_of_not_ge (mt (local_holds_iff c).mpr (diagnosePair_refutes result valid))⟩
  · rintro ⟨decoded, hc⟩
    exact ⟨refutationBytes c 64, 64, .wrongDepth, 1,
      diagnosePair_refutationBytes decoded hc (by decide) le_rfl, by decide⟩

theorem diagnosePair_refutation_iff_not_holds (arg : List ℕ) (c : ℚ) :
    (∃ file N d calls, diagnosePair arg file = some (c, N, d, calls) ∧ d ≠ .invalidWitness) ↔
      unpackProposal arg = some c ∧ ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  rw [diagnosePair_refutation_iff, local_holds_iff, not_le]

theorem refutation_without_acceptance_iff (arg : List ℕ) (c : ℚ) :
    ((∃ file N d calls, diagnosePair arg file = some (c, N, d, calls) ∧ d ≠ .invalidWitness) ∧
      ¬ ∃ file N calls, replayPair arg file = some (c, N, true, calls)) ↔
      unpackProposal arg = some c ∧ 1/3 < c ∧ c ≤ 8/23 := by
  rw [diagnosePair_refutation_iff, replayPair_exists_iff]
  exact ⟨fun ⟨⟨dec, gt⟩, no⟩ => ⟨dec, gt, le_of_not_gt fun h => no ⟨dec, h⟩⟩,
    fun ⟨dec, gt, le⟩ => ⟨⟨dec, gt⟩, fun h => le.not_gt h.2⟩⟩

end NumSpec.Edge
