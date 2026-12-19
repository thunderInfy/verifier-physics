namespace NumSpec.Edge

/-- Scaled error bounds for the optimum returned on each prefix of length at least 36. -/
theorem local_levelOptimum_scaled {B : ℕ} (hB : 36 ≤ B) :
    ∃ (t : ℚ) (w : Witness), levelOptimum Paper.localFlux (levels B) = some (t, w) ∧
      1 / 4 < (B : ℝ) * ((t : ℝ) - 1 / 3) ∧ (B : ℝ) * ((t : ℝ) - 1 / 3) < 3 ∧
      |(B : ℝ) * ((t : ℝ) - 1 / 3) - 4 / 9| < 5 / (windowIndex B : ℝ) := by
  obtain ⟨hn, lo, hi⟩ := windowIndex_spec hB
  obtain ⟨t, w, opt, lower, upper⟩ := local_levelOptimum_prefix_real hB
  exact ⟨t, w, opt, scaled_cutoff_squeeze hn lo hi lower upper⟩

theorem local_levelOptimum_scaled_epsilon {ε : ℝ} {m B : ℕ}
    (hε : 0 < ε) (hm : 2 ≤ m) (hscale : 5 < ε * (m : ℝ)) (hB : (2 * m + 2) ^ 2 ≤ B) :
    ∃ (t : ℚ) (w : Witness), levelOptimum Paper.localFlux (levels B) = some (t, w) ∧
      |(B : ℝ) * ((t : ℝ) - 1 / 3) - 4 / 9| < ε := by
  have h36 : 36 ≤ B := (Nat.pow_le_pow_left (show 6 ≤ 2 * m + 2 by omega) 2).trans hB
  obtain ⟨hn, lo, hi⟩ := windowIndex_spec h36
  obtain ⟨t, w, opt, lower, upper⟩ := local_levelOptimum_prefix_real h36
  exact ⟨t, w, opt, scaled_cutoff_epsilon hε hm hscale hB hn lo hi lower upper⟩

theorem local_levelOptimum_scaled_limit (ε : ℝ) (hε : 0 < ε) :
    ∃ N : ℕ, ∀ B ≥ N, ∃ (t : ℚ) (w : Witness),
      levelOptimum Paper.localFlux (levels B) = some (t, w) ∧
      |(B : ℝ) * ((t : ℝ) - 1 / 3) - 4 / 9| < ε := by
  obtain ⟨m, hm⟩ := exists_nat_gt (max 2 (5 / ε))
  have hm₂ : 2 ≤ m := by exact_mod_cast ((le_max_left _ _).trans hm.le)
  have hscale : 5 < ε * (m : ℝ) := by
    rw [mul_comm, ← div_lt_iff₀ hε]
    exact (le_max_right _ _).trans_lt hm
  exact ⟨(2 * m + 2) ^ 2, fun _ hB => local_levelOptimum_scaled_epsilon hε hm₂ hscale hB⟩

/-- Assign zero scaled error to unbounded prefixes, which can occur only before 36. -/
theorem local_levelOptimum_scaled_tendsto :
    Filter.Tendsto (fun B : ℕ =>
      match levelOptimum Paper.localFlux (levels B) with
      | some (t, _) => (B : ℝ) * ((t : ℝ) - 1 / 3)
      | none => 0) Filter.atTop (nhds (4 / 9 : ℝ)) := by
  apply Metric.tendsto_nhds.mpr
  intro ε hε
  obtain ⟨N, hN⟩ := local_levelOptimum_scaled_limit ε hε
  refine Filter.eventually_atTop.2 ⟨N, fun B hB => ?_⟩
  obtain ⟨t, w, opt, lt⟩ := hN B hB
  simpa only [opt, Real.dist_eq] using lt

/-- Sufficient conditions for a checked counterexample and for an empty search. -/
theorem searchQuadratic_local_scaled_budget {B : ℕ} (hB : 36 ≤ B) {c : ℚ} (_hc : 1 / 3 < c) :
    (3 < (B : ℚ) * (c - 1 / 3) →
      ∃ w, searchQuadratic ⟨Paper.localFlux, c⟩ (levels B) = some w ∧
        check ⟨Paper.localFlux, c⟩ w = true) ∧
    ((B : ℚ) * (c - 1 / 3) ≤ 1 / 4 →
      searchQuadratic ⟨Paper.localFlux, c⟩ (levels B) = none) := by
  obtain ⟨t, w, opt, lower, upper, _⟩ := local_levelOptimum_scaled hB
  have lo : 1 / 4 < (B : ℚ) * (t - 1 / 3) := by
    apply (Rat.cast_lt (K := ℝ)).mp
    push_cast
    exact lower
  have hi : (B : ℚ) * (t - 1 / 3) < 3 := by
    apply (Rat.cast_lt (K := ℝ)).mp
    push_cast
    exact upper
  obtain ⟨_, _, _, _, spec⟩ := levelOptimum_spec opt
  have none_iff := (searchQuadratic_none_iff _ _).trans (spec c).1
  constructor
  · intro large
    have lt : t < c := (sub_lt_sub_iff_right (1 / 3 : ℚ)).mp
      (lt_of_mul_lt_mul_left (hi.trans large) (Nat.cast_nonneg B))
    obtain ⟨z, hit⟩ := Option.ne_none_iff_exists'.mp (mt none_iff.mp lt.not_ge)
    exact ⟨z, hit, searchQuadratic_sound hit⟩
  · intro small
    have lt : c < t := (sub_lt_sub_iff_right (1 / 3 : ℚ)).mp
      (lt_of_mul_lt_mul_left (small.trans_lt lo) (Nat.cast_nonneg B))
    exact none_iff.mpr lt.le

end NumSpec.Edge
