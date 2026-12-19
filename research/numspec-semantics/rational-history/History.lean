namespace NumSpec.Edge.Plateau

/-- The observed bound, retaining unbounded prefixes and discarding witnesses. -/
def value (f : Flux) (B : ℕ) : Option ℚ :=
  (levelOptimum f (levels B)).map Prod.fst

private theorem table_holds {f g : Flux} {xs : List ℚ}
    (table : ∀ p ∈ xs, ∀ q ∈ xs, eval (p : ℝ) q f = eval (p : ℝ) q g) (c : ℚ) :
    HoldsOn ⟨f, c⟩ xs ↔ HoldsOn ⟨g, c⟩ xs := by
  have same (lam : ℝ) (u : Triple ℚ) (hu : OnLevels xs u) :
      H f lam (toReal u) = H g lam (toReal u) := by
    simp only [H, toReal, table _ hu.1 _ hu.2.1, table _ hu.2.1 _ hu.2.2]
  constructor <;> intro mono lam hl u v hu hv bu bv ho
  · simpa only [same lam u hu, same lam v hv] using mono lam hl u v hu hv bu bv ho
  · rw [same lam u hu, same lam v hv]
    exact mono lam hl u v hu hv bu bv ho

private theorem table_value {f g : Flux} {B : ℕ}
    (table : ∀ p ∈ levels B, ∀ q ∈ levels B, eval (p : ℝ) q f = eval (p : ℝ) q g) :
    value f B = value g B := by
  have same := table_holds table
  have absent : levelOptimum f (levels B) = none ↔ levelOptimum g (levels B) = none := by
    rw [levelOptimum_none_iff, levelOptimum_none_iff]
    exact forall_congr' same
  unfold value
  cases hf : levelOptimum f (levels B) with
  | none => rw [absent.mp hf]
  | some pair =>
    obtain ⟨r, w⟩ := pair
    cases hg : levelOptimum g (levels B) with
    | none => exact absurd (hf.symm.trans (absent.mpr hg)) (by simp)
    | some pair =>
      obtain ⟨t, z⟩ := pair
      obtain ⟨_, _, _, _, left⟩ := levelOptimum_spec hf
      obtain ⟨_, _, _, _, right⟩ := levelOptimum_spec hg
      have eq : r = t := le_antisymm
        ((right r).1.mp ((same r).mp ((left r).1.mpr le_rfl)))
        ((left t).1.mp ((same t).mpr ((right t).1.mpr le_rfl)))
      simp only [Option.map_some, eq]

private theorem eventually_three (x y z : ℚ) :
    ∃ A : ℕ, ∀ B ≥ A, x ∈ levels B ∧ y ∈ levels B ∧ z ∈ levels B := by
  let m := max (Encodable.encode x) (max (Encodable.encode y) (Encodable.encode z))
  have h : m < m + 1 := Nat.lt_succ_self _
  simp only [m, max_lt_iff] at h
  refine ⟨m + 1, fun B hB => ?_⟩
  exact ⟨levels_subset hB (mem_levels h.1), levels_subset hB (mem_levels h.2.1),
    levels_subset hB (mem_levels h.2.2)⟩

-- The same two triples refute every positive bound by varying the step ratio.
private theorem outer_failure {K : ℚ} (hK : 1 ≤ K) {xs : List ℚ}
    (hk : K ∈ xs) (hs : K + 1 ∈ xs) (hz : 0 ∈ xs) (c : ℚ) (hc : 0 < c) :
    ¬ HoldsOn ⟨perturbed K, c⟩ xs := by
  intro mono
  have hk' : 0 ≤ (K : ℝ) := by exact_mod_cast (zero_le_one.trans hK)
  have hc' : 0 < (c : ℝ) := Rat.cast_pos.mpr hc
  have hp := add_pos_of_nonneg_of_pos hk' zero_lt_one
  let lam := (c : ℝ) / ((K : ℝ) + 1)
  have hl : 0 < lam := div_pos hc' hp
  have top : lam * ((K : ℝ) + 1) = c := div_mul_cancel₀ _ hp.ne'
  have step : (K : ℝ) ≤ K + 1 := le_add_of_nonneg_right zero_le_one
  have low := (mul_le_mul_of_nonneg_left step hl.le).trans_eq top
  have hu : inBox lam (c : ℝ) ((K : ℝ), 0, 0) := by
    simp [inBox, abs_of_nonneg hk', low, hc'.le]
  have hv : inBox lam (c : ℝ) ((K : ℝ) + 1, 0, 0) := by
    simp [inBox, abs_of_pos hp, top, hc'.le]
  have h := mono lam hl (K, 0, 0) (K + 1, 0, 0) ⟨hk, hz, hz⟩ ⟨hs, hz, hz⟩
  simp only [toReal, Rat.cast_add, Rat.cast_one, Rat.cast_zero] at h
  have order := h hu hv ⟨step, le_rfl, le_rfl⟩
  simp [H, perturbed, base, eval, max_eq_right (neg_nonpos.mpr hk')] at order
  exact hl.not_ge order

private theorem value_zero {K : ℚ} (hK : 1 ≤ K) {B : ℕ}
    (hk : K ∈ levels B) (hs : K + 1 ∈ levels B) (hz : 0 ∈ levels B) :
    value (perturbed K) B = some 0 := by
  have fail := outer_failure hK hk hs hz
  unfold value
  cases h : levelOptimum (perturbed K) (levels B) with
  | none => exact (fail 1 zero_lt_one ((levelOptimum_none_iff _ _).mp h 1)).elim
  | some pair =>
    obtain ⟨r, w⟩ := pair
    obtain ⟨nonneg, _, _, _, spec⟩ := levelOptimum_spec h
    have eq : r = 0 := le_antisymm
      (le_of_not_gt fun hr => fail r hr ((spec r).1.mpr le_rfl)) nonneg
    simp only [Option.map_some, eq]

/-- One fixed base history admits arbitrarily long matches with a different final value. -/
theorem finite_history :
    ∃ A : ℕ, (∀ B ≥ A, value base B = some 1) ∧
      ∀ L : ℕ, ∃ K : ℚ, 1 ≤ K ∧
        (∀ B ≤ A + L, value (perturbed K) B = value base B) ∧
        (∀ p ∈ levels (A + L), ∀ q ∈ levels (A + L),
          eval (p : ℝ) q (perturbed K) = eval (p : ℝ) q base) ∧
        ∃ N > A + L, ∀ B ≥ N, value (perturbed K) B = some 0 := by
  obtain ⟨A, anchors⟩ := eventually_three (-1) 0 1
  refine ⟨A, ?_, fun L => ?_⟩
  · intro B hB
    obtain ⟨hn, hz, hp⟩ := anchors B hB
    obtain ⟨w, hit⟩ := optimum_one (holdsOn_base_iff hn hz hp)
    simp only [value, hit, Option.map_some]
  · obtain ⟨K, hK, table, _⟩ := finite_plateau (levels (A + L))
    obtain ⟨M, outer⟩ := eventually_three K (K + 1) 0
    refine ⟨K, hK, ?_, table, max (A + L + 1) M,
      Nat.lt_of_succ_le (le_max_left _ _), ?_⟩
    · intro B hB
      exact table_value fun p hp q hq =>
        table p (levels_subset hB hp) q (levels_subset hB hq)
    · intro B hB
      obtain ⟨hk, hs, hz⟩ := outer B ((le_max_right _ _).trans hB)
      exact value_zero hK hk hs hz

private theorem radius_of_iff {f : Flux} {r : ℝ}
    (safe : ∀ c : ℝ, MonotoneUnderCFL f c ↔ c ≤ r) :
    (finiteRadii f).Nonempty ∧ sInf (finiteRadii f) = r := by
  have ne : (finiteRadii f).Nonempty := by
    by_contra empty
    apply (lt_add_one r).not_ge
    exact (safe _).mp ((real_lower_bounds_iff f _).mpr fun t ht => (empty ⟨t, ht⟩).elim)
  exact ⟨ne, le_antisymm
    ((safe _).mp ((real_radius_iff ne _).mpr le_rfl))
    ((real_radius_iff ne _).mp ((safe _).mpr le_rfl))⟩

theorem history_radii {K : ℚ} (hK : 1 ≤ K) :
    (finiteRadii base).Nonempty ∧ sInf (finiteRadii base) = 1 ∧
    (finiteRadii (perturbed K)).Nonempty ∧ sInf (finiteRadii (perturbed K)) = 0 := by
  obtain ⟨ne, eq⟩ := radius_of_iff base_iff
  exact ⟨ne, eq, radius_of_iff (perturbed_iff hK)⟩

/-- A decision based only on values through n cannot soundly signal even once on base. -/
theorem no_sound_signal :
    ¬ ∃ T : (ℕ → Option ℚ) → ℕ → Prop,
      (∀ (x y : ℕ → Option ℚ) (n : ℕ), (∀ i ≤ n, x i = y i) → (T x n ↔ T y n)) ∧
      (∃ n, T (value base) n) ∧
      (∀ (f : Flux) (n : ℕ), T (value f) n → MonotoneUnderCFL f 1) := by
  rintro ⟨T, invariant, ⟨n, signal⟩, sound⟩
  obtain ⟨A, _, matchHistory⟩ := finite_history
  obtain ⟨K, hK, same, _⟩ := matchHistory n
  have agree : ∀ i ≤ n, value (perturbed K) i = value base i :=
    fun i hi => same i (hi.trans (Nat.le_add_left n A))
  have safe := sound _ n ((invariant _ _ n agree).mpr signal)
  exact zero_lt_one.not_ge ((perturbed_iff hK 1).mp safe)

end NumSpec.Edge.Plateau
