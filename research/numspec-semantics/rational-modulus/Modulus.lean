namespace NumSpec.Edge

open Paper

private theorem local_cast_third : ((1/3 : ℚ) : ℝ) = 1/3 := by norm_num

theorem local_real_iff (c : ℝ) :
    MonotoneUnderCFL localFlux c ↔ c ≤ 1/3 := by
  rw [real_holds_iff, ← local_cast_third]
  constructor
  · intro h
    by_contra! hc
    obtain ⟨q, hq, hqc⟩ := exists_rat_btwn hc
    have le := (local_holds_iff q).mp (h q hqc)
    exact hq.not_ge (Rat.cast_le.mpr le)
  · intro hc q hq
    apply (local_holds_iff q).mpr
    exact Rat.cast_le.mp (hq.le.trans hc)

/-- Prefix length sufficient to include the three test levels for tolerance ε. -/
def localBudget (ε : ℚ) : ℕ :=
  max (Encodable.encode (-1 : ℚ))
    (max (Encodable.encode (1 : ℚ)) (Encodable.encode (1 + ε))) + 1

private theorem local_three_subset {ε : ℚ} {B : ℕ} (hB : localBudget ε ≤ B) :
    [-1, 1, 1 + ε] ⊆ levels B := by
  unfold localBudget at hB
  have lt := Nat.lt_of_succ_le hB
  rw [max_lt_iff, max_lt_iff] at lt
  obtain ⟨neg, pos, top⟩ := lt
  intro q hq
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hq
  rcases hq with rfl | rfl | rfl
  · exact mem_levels neg
  · exact mem_levels pos
  · exact mem_levels top

/-- Refinement can improve on the three-level value while keeping the lower bound strict. -/
theorem local_levelOptimum_budget {ε : ℚ} (hε : 0 < ε) {B : ℕ} (hB : localBudget ε ≤ B) :
    ∃ (t : ℚ) (w : Witness), levelOptimum localFlux (levels B) = some (t, w) ∧
      1/3 < t ∧ t < 1/3 + ε := by
  obtain ⟨w, opt⟩ := local_levelOptimum_three zero_lt_one (lt_add_of_pos_right 1 hε)
  rw [show 1 + ε + 2 * 1 = 3 + ε by ring] at opt
  have upper : (1 + ε) / (3 + ε) < 1/3 + ε := by
    apply (div_lt_iff₀ (by linarith only [hε] : 0 < 3 + ε)).mpr
    linarith only [hε, sq_nonneg ε]
  obtain ⟨t, z, hit, le⟩ := levelOptimum_refine (local_three_subset hB) opt
  exact ⟨t, z, hit, local_levelOptimum_strict hit, le.trans_lt upper⟩

theorem local_finiteRadii_nonempty : (finiteRadii localFlux).Nonempty := by
  obtain ⟨t, w, hit, _⟩ := local_levelOptimum_budget zero_lt_one le_rfl
  exact ⟨(t : ℝ), localBudget 1, t, w, hit, rfl⟩

theorem local_real_radius : sInf (finiteRadii localFlux) = 1/3 := by
  have radius := real_radius_iff local_finiteRadii_nonempty
  exact le_antisymm ((local_real_iff _).mp ((radius _).mpr le_rfl))
    ((radius _).mp ((local_real_iff _).mpr le_rfl))

theorem local_no_stabilization :
    ¬ ∃ (N : ℕ) (t : ℚ), ∀ B ≥ N, ∃ w, levelOptimum localFlux (levels B) = some (t, w) := by
  rw [← finiteRadii_stabilize_iff local_finiteRadii_nonempty, local_real_radius]
  rintro ⟨_, t, _, opt, eq⟩
  rw [← local_cast_third] at eq
  exact (Rat.cast_lt.mpr (local_levelOptimum_strict opt)).ne eq

theorem searchQuadratic_local_budget {c : ℚ} (hc : 1/3 < c) {B : ℕ}
    (hB : localBudget (c - 1/3) ≤ B) :
    ∃ w, searchQuadratic ⟨localFlux, c⟩ (levels B) = some w ∧ check ⟨localFlux, c⟩ w = true := by
  obtain ⟨t, w, opt, _, lt⟩ := local_levelOptimum_budget (sub_pos.mpr hc) hB
  rw [add_sub_cancel] at lt
  obtain ⟨_, _, _, _, spec⟩ := levelOptimum_spec opt
  have fail := mt (spec c).1.mp lt.not_ge
  obtain ⟨z, hit⟩ := Option.ne_none_iff_exists'.mp (mt (searchQuadratic_none_iff _ _).mp fail)
  exact ⟨z, hit, searchQuadratic_sound hit⟩

end NumSpec.Edge
