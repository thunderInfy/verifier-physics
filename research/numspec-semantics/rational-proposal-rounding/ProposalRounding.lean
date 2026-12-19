namespace NumSpec.Edge

/-- Nearest cell in [1/4, 1/2) at p significant bits, with ties upward. -/
def proposalIndex (p : ℕ) (c : ℚ) : ℤ :=
  ⌊2 ^ (p + 1) * c + 1/2⌋

/-- True reports failure. Calibrate at the rounded threshold. -/
def roundedRefutes (p : ℕ) (i : ℤ) : Bool :=
  decide (proposalIndex p (1/3) < i)

theorem proposalIndex_mono (p : ℕ) : Monotone (proposalIndex p) := by
  intro a b h
  exact Int.floor_mono (add_le_add_left (mul_le_mul_of_nonneg_left h (by positivity)) _)

private theorem proposalIndex_gap {p : ℕ} (good : p = 105 ∨ 107 ≤ p) :
    proposalIndex p (1/3) < proposalIndex p ((1 + 1 / refutationLimit) / 3) := by
  rcases good with rfl | large
  · decide +kernel
  by_cases boundary : p = 107
  · subst p
    decide +kernel
  have scale : (2 : ℚ) ^ 109 ≤ 2 ^ (p + 1) := pow_le_pow_right₀ (by decide) (by omega)
  have gap : 1 < (2 : ℚ) ^ (p + 1) * ((1 + 1 / refutationLimit) / 3 - 1/3) :=
    lt_of_lt_of_le (by decide +kernel) (mul_le_mul_of_nonneg_right scale (by decide +kernel))
  rw [mul_sub] at gap
  unfold proposalIndex
  rw [← Int.add_one_le_iff, ← Int.floor_add_one]
  apply Int.floor_mono
  linarith only [gap]

theorem roundedRefutes_iff {p : ℕ} (good : p = 105 ∨ 107 ≤ p)
    {arg : List ℕ} {c : ℚ} (decoded : unpackProposal arg = some c) :
    roundedRefutes p (proposalIndex p c) = true ↔ ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  rw [roundedRefutes, decide_eq_true_eq, local_holds_iff, not_le]
  constructor
  · exact fun h => lt_of_not_ge fun le => h.not_ge (proposalIndex_mono p le)
  · intro fail
    have den := ((unpackProposal_iff _ _).mp decoded).2.2.1
    apply (proposalIndex_gap good).trans_le
    apply proposalIndex_mono
    rw [div_le_iff₀ (by norm_num), mul_comm]
    exact refutation_gap den fail

theorem proposalIndex_collision {p : ℕ} (hp : 1 ≤ p) (bad : p ≤ 104 ∨ p = 106) :
    proposalIndex p (1/3) = proposalIndex p heightProposal := by
  rcases bad with small | rfl
  · have cells : (List.range' 1 104).all (fun k =>
        decide (proposalIndex k (1/3) = proposalIndex k heightProposal)) = true := by
      decide +kernel
    apply of_decide_eq_true
    exact List.all_eq_true.mp cells p (List.mem_range'_1.mpr ⟨hp, by omega⟩)
  · decide +kernel

theorem proposalIndex_differences :
    [53, 104, 105, 106, 107, 108].map (fun p =>
      proposalIndex p heightProposal - proposalIndex p (1/3)) = [0, 0, 1, 0, 1, 2] := by
  decide +kernel

/-- Exactly when the index alone determines failure throughout the critical binade. -/
theorem proposalPredictor_iff {p : ℕ} (hp : 1 ≤ p) :
    (∃ predict : ℤ → Bool, ∀ arg c, unpackProposal arg = some c → 1/4 ≤ c → c < 1/2 →
      (predict (proposalIndex p c) = true ↔ ¬ (⟨Paper.localFlux, c⟩ : Claim).holds)) ↔
      p = 105 ∨ 107 ≤ p := by
  constructor
  · rintro ⟨predict, correct⟩
    by_contra bad
    have same := proposalIndex_collision hp (by omega)
    have third : unpackProposal [49, 47, 51] = some (1/3) := by decide +kernel
    obtain ⟨decoded, _, fails⟩ := heightProposal_missed (xs := []) (by simp [HeightBound])
    have yes := (correct _ _ decoded (by decide +kernel) (by decide +kernel)).mpr fails
    rw [← same] at yes
    exact (correct _ _ third (by decide +kernel) (by decide +kernel)).mp yes
      ((local_holds_iff _).mpr le_rfl)
  · exact fun good => ⟨roundedRefutes p, fun _ _ decoded _ _ => roundedRefutes_iff good decoded⟩

/-- Outside the critical binade retain only the side. Inside retain only the index. -/
def proposalObservation (p : ℕ) (c : ℚ) : Bool ⊕ ℤ :=
  if c < 1/4 then .inl false else if 1/2 ≤ c then .inl true else .inr (proposalIndex p c)

theorem proposalObservation_iff {p : ℕ} (hp : 1 ≤ p) :
    (∃ predict : Bool ⊕ ℤ → Bool, ∀ arg c, unpackProposal arg = some c →
      (predict (proposalObservation p c) = true ↔ ¬ (⟨Paper.localFlux, c⟩ : Claim).holds)) ↔
      p = 105 ∨ 107 ≤ p := by
  constructor
  · rintro ⟨predict, correct⟩
    refine (proposalPredictor_iff hp).mp ⟨fun i => predict (.inr i), ?_⟩
    intro arg c decoded lo hi
    simpa only [proposalObservation, if_neg lo.not_gt, if_neg hi.not_ge] using correct arg c decoded
  · intro good
    refine ⟨Sum.elim id (roundedRefutes p), ?_⟩
    intro arg c decoded
    unfold proposalObservation
    split
    · rename_i low
      have pass := (local_holds_iff c).mpr (low.le.trans (by decide +kernel))
      simp [pass]
    split
    · rename_i high
      have fail : (1/3 : ℚ) < c := lt_of_lt_of_le (by decide +kernel) high
      rw [local_holds_iff, not_le]
      exact iff_of_true rfl fail
    exact roundedRefutes_iff good decoded

end NumSpec.Edge
