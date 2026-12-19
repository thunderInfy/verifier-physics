namespace NumSpec.Edge

def probeLevels : List ℚ := [refutationState, -1, -refutationState]

def CapturesLocal (xs : List ℚ) : Prop :=
  ∀ arg c, unpackProposal arg = some c →
    (HoldsOn ⟨Paper.localFlux, c⟩ xs ↔ (⟨Paper.localFlux, c⟩ : Claim).holds)

/-- Only the reverse implication needs the denominator policy. -/
theorem refutationWitness_check_iff {c : ℚ} (den : c.den < 10^32) :
    check ⟨Paper.localFlux, c⟩ (refutationWitness c) = true ↔
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  refine ⟨sound _ _, fun fail => refutationWitness_check den ?_⟩
  exact lt_of_not_ge (mt (local_holds_iff c).mpr fail)

theorem probeLevels_captures : CapturesLocal probeLevels := by
  intro arg c decoded
  constructor
  · intro pass
    by_contra fail
    have den := ((unpackProposal_iff _ _).mp decoded).2.2.1
    apply (not_holdsOn_iff _ _).mpr _ pass
    exact ⟨refutationWitness c, by simp [OnLevels, probeLevels, refutationWitness],
      by simp [OnLevels, probeLevels, refutationWitness], (refutationWitness_check_iff den).mpr fail⟩
  · exact fun global lam hl u v _ _ => global lam hl (toReal u) (toReal v)

theorem probeLevels_card : probeLevels.toFinset.card = 3 := by decide +kernel

theorem signedSpan_of_card_le_two {xs : List ℚ} (small : xs.toFinset.card ≤ 2) :
    SignedSpan xs 0 := by
  intro a ha b hb y hy ay by'
  have eq : a = b := by
    by_contra ab
    have sub : ({a, b, y} : Finset ℚ) ⊆ xs.toFinset := by
      intro x hx
      simp only [Finset.mem_insert, Finset.mem_singleton] at hx
      apply List.mem_toFinset.mpr
      rcases hx with rfl | rfl | rfl <;> assumption
    have bound := (Finset.card_le_card sub).trans small
    have ne₁ : a ≠ y := ne_of_apply_ne abs ay.ne
    have ne₂ : b ≠ y := ne_of_apply_ne abs by'.ne
    simp [ab, ne₁, ne₂] at bound
  simp [eq]

theorem local_safe_of_card_le_two {xs : List ℚ} {c : ℚ}
    (small : xs.toFinset.card ≤ 2) (hc : c ≤ 1) :
    HoldsOn ⟨Paper.localFlux, c⟩ xs := by
  exact local_span_safe le_rfl (signedSpan_of_card_le_two small) (by simpa using hc)

theorem CapturesLocal.three_le_card {xs : List ℚ} (captures : CapturesLocal xs) :
    3 ≤ xs.toFinset.card := by
  by_contra! small
  have pass := local_safe_of_card_le_two (Nat.le_of_lt_succ small) (by norm_num : (1/2 : ℚ) ≤ 1)
  have global := (captures _ _ halfProposal_unpacked).mp pass
  norm_num [local_holds_iff] at global

theorem capturesLocal_isLeast :
    IsLeast {n : ℕ | ∃ xs, CapturesLocal xs ∧ xs.toFinset.card = n} 3 := by
  refine ⟨⟨probeLevels, probeLevels_captures, probeLevels_card⟩, ?_⟩
  rintro _ ⟨xs, captures, rfl⟩
  exact captures.three_le_card

theorem no_finite_capture_local (xs : List ℚ) :
    ¬ ∀ c : ℚ, 0 < c →
      (HoldsOn ⟨Paper.localFlux, c⟩ xs ↔ (⟨Paper.localFlux, c⟩ : Claim).holds) := by
  obtain ⟨c, hc, pass⟩ := local_holdsOn_above_third xs
  intro captures
  exact hc.not_ge ((local_holds_iff c).mp ((captures c (by linarith)).mp pass))

/-- At the span bound the listed states still pass, beyond the decoder's reach. -/
theorem probeLevels_miss :
    let c := refutationLimit / (3 * refutationLimit - 2)
    1/3 < c ∧ 10^32 ≤ c.den ∧ HoldsOn ⟨Paper.localFlux, c⟩ probeLevels ∧
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  have span : SignedSpan probeLevels refutationState := by
    unfold SignedSpan
    decide +kernel
  refine ⟨by decide +kernel, by decide +kernel, ?_, ?_⟩
  · exact local_span_safe (by decide +kernel) span (by decide +kernel)
  · rw [local_holds_iff]
    decide +kernel

/-- True reports a physical refutation. A decoding failure has no Boolean result. -/
def probeProposal (arg : List ℕ) : Option (ℚ × Bool) :=
  (unpackProposal arg).map fun c => (c, check ⟨Paper.localFlux, c⟩ (refutationWitness c))

theorem probeProposal_eq_some (arg : List ℕ) (c : ℚ) (b : Bool) :
    probeProposal arg = some (c, b) ↔
      unpackProposal arg = some c ∧ check ⟨Paper.localFlux, c⟩ (refutationWitness c) = b := by
  simp [probeProposal, Option.map_eq_some_iff]

theorem probeProposal_true_iff (arg : List ℕ) (c : ℚ) :
    probeProposal arg = some (c, true) ↔
      unpackProposal arg = some c ∧ ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  rw [probeProposal_eq_some]
  exact and_congr_right fun decoded =>
    refutationWitness_check_iff ((unpackProposal_iff _ _).mp decoded).2.2.1

theorem probeProposal_false_iff (arg : List ℕ) (c : ℚ) :
    probeProposal arg = some (c, false) ↔
      unpackProposal arg = some c ∧ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  rw [probeProposal_eq_some]
  apply and_congr_right
  intro decoded
  rw [← Bool.not_eq_true, refutationWitness_check_iff ((unpackProposal_iff _ _).mp decoded).2.2.1,
    not_not]

theorem probeProposal_none_iff (arg : List ℕ) :
    probeProposal arg = none ↔ unpackProposal arg = none := by
  simp [probeProposal]

end NumSpec.Edge
