namespace NumSpec.Edge

-- At magnitude e, use a signed interval instead of a symmetric bound.
-- Taking e = lo = hi = 0 disables the exception by strictness.
private theorem tableSafe_prefix {B : ℕ} {c cut : ℚ} (ρ e lo hi : ℚ) (hc : c ≤ cut)
    (params : 0 ≤ ρ ∧ cut = 1 / (1 + 2 * ρ) ∧ hi - lo ≤ 2 * ρ * e)
    (bounds : ∀ y ∈ (levels B).dedup, ∀ a ∈ (levels B).dedup, |a| < |y| →
      if |y| = e then lo ≤ a ∧ a ≤ hi else |a| ≤ ρ * |y|) :
    HoldsOn ⟨Paper.localFlux, c⟩ (levels B) := by
  obtain ⟨hρ, rfl, width⟩ := params
  refine local_span_safe hρ ?_ hc
  intro a ha b hb y hy hya hyb
  have small := bounds y (List.mem_dedup.mpr hy)
  have u := small a (List.mem_dedup.mpr ha) hya
  have v := small b (List.mem_dedup.mpr hb) hyb
  by_cases h : |y| = e
  · rw [if_pos h] at u v
    rw [h, abs_le]
    constructor <;> linarith only [u, v, width]
  rw [if_neg h] at u v
  rw [mul_assoc, two_mul]
  exact (abs_sub a b).trans (add_le_add u v)

theorem table_safe_3 (c : ℚ) : HoldsOn ⟨Paper.localFlux, c⟩ (levels 3) := by
  apply refineBound_restrict (show levels 3 ⊆ [0] by decide +kernel)
  apply (searchQuadratic_none_iff _ _).mp
  simp [searchQuadratic]

theorem table_safe_5 {c : ℚ} (hc : c ≤ 1) : HoldsOn ⟨Paper.localFlux, c⟩ (levels 5) :=
  tableSafe_prefix 0 0 0 0 hc (by decide +kernel) (by decide +kernel)

theorem table_safe_8 {c : ℚ} (hc : c ≤ 2/3) : HoldsOn ⟨Paper.localFlux, c⟩ (levels 8) :=
  tableSafe_prefix (1/4) 1 (-1/2) 0 hc (by decide +kernel) (by decide +kernel)

theorem table_safe_11 {c : ℚ} (hc : c ≤ 1/2) : HoldsOn ⟨Paper.localFlux, c⟩ (levels 11) :=
  tableSafe_prefix (1/2) (1/2) (-1/3) 0 hc (by decide +kernel) (by decide +kernel)

theorem table_safe_15 {c : ℚ} (hc : c ≤ 3/7) : HoldsOn ⟨Paper.localFlux, c⟩ (levels 15) :=
  tableSafe_prefix (2/3) 0 0 0 hc (by decide +kernel) (by decide +kernel)

theorem table_safe_27 {c : ℚ} (hc : c ≤ 2/5) : HoldsOn ⟨Paper.localFlux, c⟩ (levels 27) :=
  tableSafe_prefix (3/4) (1/4) (-1/5) 0 hc (by decide +kernel) (by decide +kernel)

theorem table_safe_28 {c : ℚ} (hc : c ≤ 5/13) : HoldsOn ⟨Paper.localFlux, c⟩ (levels 28) :=
  tableSafe_prefix (4/5) 0 0 0 hc (by decide +kernel) (by decide +kernel)

theorem table_safe_34 {c : ℚ} (hc : c ≤ 3/8) : HoldsOn ⟨Paper.localFlux, c⟩ (levels 34) :=
  tableSafe_prefix (5/6) 0 0 0 hc (by decide +kernel) (by decide +kernel)

theorem table_safe_47 {c : ℚ} (hc : c ≤ 9/25) : HoldsOn ⟨Paper.localFlux, c⟩ (levels 47) :=
  tableSafe_prefix (8/9) (2/3) (-3/5) (1/2) hc (by decide +kernel) (by decide +kernel)

theorem table_safe_54 {c : ℚ} (hc : c ≤ 5/14) : HoldsOn ⟨Paper.localFlux, c⟩ (levels 54) :=
  tableSafe_prefix (9/10) 0 0 0 hc (by decide +kernel) (by decide +kernel)

theorem table_safe_61 {c : ℚ} (hc : c ≤ 15/43) : HoldsOn ⟨Paper.localFlux, c⟩ (levels 61) :=
  tableSafe_prefix (14/15) 0 0 0 hc (by decide +kernel) (by decide +kernel)

end NumSpec.Edge
