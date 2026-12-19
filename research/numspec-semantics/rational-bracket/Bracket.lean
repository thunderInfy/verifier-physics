namespace NumSpec.Edge

/-- Index of the square prefix bounds for a rational proposal above 1/3. -/
def localBracketIndex (c : ℚ) : ℕ :=
  (1 + Nat.sqrt ⌊1 + 16 * c / (3 * c - 1)⌋₊) / 4

/-- Equality at the cutoff keeps the index on the safe side. -/
theorem le_localBracketIndex_iff {c : ℚ} (hc : 1/3 < c) {n : ℕ} (hn : 1 ≤ n) :
    let D := (n : ℚ) * (2 * n - 1)
    n ≤ localBracketIndex c ↔ c ≤ D / (3 * D - 2) := by
  have hd : 0 < 3 * c - 1 := by linarith
  have ht : 0 ≤ 1 + 16 * c / (3 * c - 1) :=
    add_nonneg zero_le_one (div_nonneg (by linarith) hd.le)
  have hn' : (1 : ℚ) ≤ n := by exact_mod_cast hn
  have hD : 0 < 3 * ((n : ℚ) * (2 * n - 1)) - 2 := by
    linarith only [one_le_mul_of_one_le_of_one_le hn' (show 1 ≤ 2 * (n : ℚ) - 1 by linarith)]
  have step : n ≤ localBracketIndex c ↔ 4 * n - 1 ≤ Nat.sqrt ⌊1 + 16 * c / (3 * c - 1)⌋₊ := by
    unfold localBracketIndex
    omega
  dsimp only
  rw [step, Nat.le_sqrt', Nat.le_floor_iff ht, Nat.cast_pow,
    Nat.cast_sub (show 1 ≤ 4 * n by omega), ← sub_le_iff_le_add',
    le_div_iff₀ hd, le_div_iff₀ hD]
  push_cast
  constructor <;> intro h <;> linarith only [h]

theorem searchQuadratic_local_bracket_lower {c : ℚ} (hc : 1/3 < c) :
    let r := localBracketIndex c
    searchQuadratic ⟨Paper.localFlux, c⟩ (levels ((2 * r) ^ 2)) = none := by
  intro r
  by_cases zero : r = 0
  · rw [zero, searchQuadratic_none_iff]
    simp [levels, HoldsOn, OnLevels]
  have safe := (le_localBracketIndex_iff hc (show 1 ≤ r by omega)).mp le_rfl
  rw [searchQuadratic_none_iff]
  by_cases one : r = 1
  · rw [one] at safe ⊢
    norm_num at safe
    rw [show levels ((2 * 1) ^ 2) = [0, 0, 0, -1] by decide +kernel]
    apply local_height_one_safe _ safe
    simp only [HeightBound, List.forall_mem_cons]
    refine ⟨⟨0, 1, ?_⟩, ⟨0, 1, ?_⟩, ⟨0, 1, ?_⟩, ⟨1, 1, ?_⟩, by simp⟩ <;> norm_num
  have rect := rectangle_of_mem_levels (n := r - 2) (B := (2 * r) ^ 2)
    (by rw [show 2 * (r - 2) + 4 = 2 * r by omega])
  rw [show r - 2 + 2 = r by omega, show 2 * (r - 2) + 3 = 2 * r - 1 by omega] at rect
  apply local_rectangle_safe (by omega) (by omega) rect
  rw [Nat.cast_sub (show 1 ≤ 2 * r by omega)]
  push_cast
  exact safe

theorem searchQuadratic_local_bracket_upper {c : ℚ} (hc : 1/3 < c) :
    let r := localBracketIndex c
    ∃ w, searchQuadratic ⟨Paper.localFlux, c⟩ (levels ((2 * r + 4) ^ 2)) = some w ∧
      check ⟨Paper.localFlux, c⟩ w = true := by
  intro r
  have above := mt (le_localBracketIndex_iff hc (Nat.succ_pos r)).mpr (Nat.not_succ_le_self r)
  have hit : searchQuadratic ⟨Paper.localFlux, c⟩ (levels ((2 * r + 4) ^ 2)) ≠ none := by
    rw [ne_eq, searchQuadratic_none_iff]
    intro safe
    apply above
    by_cases zero : r = 0
    · rw [zero] at safe ⊢
      have sub : ([0, 1] : List ℚ) ⊆ levels 16 := by decide +kernel
      have height : HeightBound [0, 1] 1 := by
        simp only [HeightBound, List.forall_mem_cons]
        refine ⟨⟨0, 1, ?_⟩, ⟨1, 1, ?_⟩, by simp⟩ <;> norm_num
      norm_num
      exact (local_height_one_iff height (by simp) (by simp) c).mp (refineBound_restrict sub safe)
    obtain ⟨t, w, opt, _, upper⟩ := local_levelOptimum_window
      (show 2 ≤ r + 1 by omega) (B := (2 * r + 4) ^ 2)
      (by rw [show 2 * (r + 1) + 2 = 2 * r + 4 by omega])
      (by apply Nat.pow_lt_pow_left <;> omega)
    obtain ⟨_, _, _, _, spec⟩ := levelOptimum_spec opt
    exact ((spec c).1.mp safe).trans upper
  obtain ⟨w, hw⟩ := Option.ne_none_iff_exists'.mp hit
  exact ⟨w, hw, searchQuadratic_sound hw⟩

/-- The first checked refutation lies strictly above the lower square. -/
theorem localLeast_bracket {c : ℚ} (hc : 1/3 < c) :
    let r := localBracketIndex c
    ∃ N : ℕ, localLeast c = some N ∧ (2 * r) ^ 2 < N ∧ N ≤ (2 * r + 4) ^ 2 := by
  intro r
  obtain ⟨N, result, _, hit⟩ := localLeast_spec hc
  refine ⟨N, result, lt_of_not_ge ?_, (hit _).mp (searchQuadratic_local_bracket_upper hc)⟩
  intro le
  obtain ⟨w, found, _⟩ := (hit _).mpr le
  rw [searchQuadratic_local_bracket_lower hc] at found
  cases found

theorem localBracket_width (r : ℕ) :
    (2 * r + 4) ^ 2 = (2 * r) ^ 2 + 16 * (r + 1) := by ring

end NumSpec.Edge
