namespace NumSpec.Edge

/-- Below the given gap bounds, the first successful prefix exceeds the square
threshold and its length times the gap is within ε of 4/9. -/
theorem localLeast_scaled_epsilon {ε : ℝ} {m : ℕ} {δ : ℚ}
    (hε : 0 < ε) (hm : 2 ≤ m) (hscale : 5 < (ε / 2) * (m : ℝ))
    (hδ : 0 < δ) (hsmall : (((2 * m + 2) ^ 2 : ℕ) : ℝ) * (δ : ℝ) ≤ 1 / 4)
    (hhalf : (δ : ℝ) < ε / 2) :
    ∃ N : ℕ, localLeast (1 / 3 + δ) = some N ∧ (2 * m + 2) ^ 2 < N ∧
      |(N : ℝ) * (δ : ℝ) - 4 / 9| < ε := by
  let c : ℚ := 1 / 3 + δ
  let L := (2 * m + 2) ^ 2
  have hc : 1 / 3 < c := lt_add_of_pos_right _ hδ
  obtain ⟨N, result, _, hit⟩ := localLeast_spec hc
  have miss (B : ℕ) : searchQuadratic ⟨Paper.localFlux, c⟩ (levels B) = none ↔ B < N := by
    constructor
    · intro empty
      apply lt_of_not_ge
      intro le
      obtain ⟨w, found, _⟩ := (hit B).mpr le
      rw [empty] at found
      cases found
    · intro lt
      by_contra found
      obtain ⟨w, hw⟩ := Option.ne_none_iff_exists'.mp found
      exact lt.not_ge ((hit B).mp ⟨w, hw, searchQuadratic_sound hw⟩)
  have h36 : 36 ≤ L := Nat.pow_le_pow_left (show 6 ≤ 2 * m + 2 by omega) 2
  have hN : L < N := by
    apply (miss L).mp
    apply (searchQuadratic_local_scaled_budget h36 hc).2
    rw [show c - 1 / 3 = δ from add_sub_cancel_left _ _]
    apply (Rat.cast_le (K := ℝ)).mp
    push_cast
    exact hsmall
  -- At equality the proposal is still safe on this prefix.
  have band (B : ℕ) (hB : L ≤ B) :
      ∃ d : ℝ, |(B : ℝ) * d - 4 / 9| < ε / 2 ∧ (B < N ↔ (δ : ℝ) ≤ d) := by
    obtain ⟨t, w, opt, err⟩ :=
      local_levelOptimum_scaled_epsilon (half_pos hε) hm hscale hB
    obtain ⟨_, _, _, _, spec⟩ := levelOptimum_spec opt
    refine ⟨(t : ℝ) - 1 / 3, err, ?_⟩
    rw [← miss B, searchQuadratic_none_iff, (spec c).1, le_sub_iff_add_le, add_comm (δ : ℝ)]
    unfold c
    rw [← Rat.cast_le (K := ℝ)]
    push_cast
    rfl
  obtain ⟨d, err, safe⟩ := band N hN.le
  obtain ⟨prev, errPrev, safePrev⟩ := band (N - 1) (by omega)
  have hd : d < (δ : ℝ) := lt_of_not_ge (mt safe.mpr (lt_irrefl N))
  have lower := mul_lt_mul_of_pos_left hd (Nat.cast_pos.mpr (show 0 < N by omega))
  have upper := mul_le_mul_of_nonneg_left (safePrev.mp (by omega))
    (Nat.cast_nonneg (N - 1))
  refine ⟨N, result, hN, abs_lt.mpr ⟨?_, ?_⟩⟩
  · linarith only [hε, lower, (abs_lt.mp err).1]
  · rw [Nat.cast_sub (show 1 ≤ N by omega), Nat.cast_one] at upper errPrev
    linarith only [hhalf, upper, (abs_lt.mp errPrev).2]

/-- The least successful prefix length times the positive rational gap tends to 4/9. -/
theorem localLeast_scaled_limit (ε : ℝ) (hε : 0 < ε) :
    ∃ η : ℝ, 0 < η ∧ ∀ δ : ℚ, 0 < δ → (δ : ℝ) < η →
      ∃ N : ℕ, localLeast (1 / 3 + δ) = some N ∧ |(N : ℝ) * (δ : ℝ) - 4 / 9| < ε := by
  obtain ⟨m, hm⟩ := exists_nat_gt (max 2 (5 / (ε / 2)))
  have hm₂ : 2 ≤ m := by exact_mod_cast ((le_max_left _ _).trans hm.le)
  have hscale : 5 < (ε / 2) * (m : ℝ) := by
    rw [mul_comm, ← div_lt_iff₀ (half_pos hε)]
    exact (le_max_right _ _).trans_lt hm
  let L := (2 * m + 2) ^ 2
  have hL : 0 < 4 * (L : ℝ) := by
    unfold L
    positivity
  refine ⟨min (ε / 2) (1 / (4 * (L : ℝ))), lt_min (half_pos hε) (one_div_pos.mpr hL), ?_⟩
  intro δ hδ hη
  obtain ⟨half, small⟩ := lt_min_iff.mp hη
  have bound : (L : ℝ) * (δ : ℝ) ≤ 1 / 4 := by
    linarith only [(lt_div_iff₀ hL).mp small]
  obtain ⟨N, result, _, err⟩ := localLeast_scaled_epsilon hε hm₂ hscale hδ bound half
  exact ⟨N, result, err⟩

end NumSpec.Edge
