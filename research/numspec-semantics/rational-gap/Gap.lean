namespace NumSpec.Edge

open Paper

theorem local_levelOptimum_strict {xs : List ℚ} {r : ℚ} {w : Witness}
    (h : levelOptimum localFlux xs = some (r, w)) : 1/3 < r := by
  have cut := (levelOptimum_spec h).2.1
  simp only [cutoff, Option.ite_none_right_eq_some, Option.some.injEq] at cut
  obtain ⟨⟨ho, _, hk⟩, rfl⟩ := cut
  exact local_cutoff_strict ho hk

private theorem local_safe_interval (xs : List ℚ) :
    ∃ r : ℚ, 1/3 < r ∧ ∀ c : ℚ, c ≤ r → HoldsOn ⟨localFlux, c⟩ xs := by
  cases h : levelOptimum localFlux xs with
  | none => exact ⟨1, by norm_num, fun c _ => (levelOptimum_none_iff _ _).mp h c⟩
  | some pair =>
    obtain ⟨r, w⟩ := pair
    obtain ⟨_, _, _, _, spec⟩ := levelOptimum_spec h
    exact ⟨r, local_levelOptimum_strict h, fun c => (spec c).1.mpr⟩

theorem local_holdsOn_above_third (xs : List ℚ) :
    ∃ c : ℚ, 1/3 < c ∧ HoldsOn ⟨localFlux, c⟩ xs := by
  obtain ⟨r, hr, safe⟩ := local_safe_interval xs
  exact ⟨r, hr, safe r le_rfl⟩

theorem local_levelOptimum_three {x y : ℚ} (hx : 0 < x) (hxy : x < y) :
    ∃ w, levelOptimum localFlux [-x, x, y] = some (y / (y + 2 * x), w) := by
  let t := y / (y + 2 * x)
  cases h : levelOptimum localFlux [-x, x, y] with
  | none =>
    have all := (levelOptimum_none_iff _ _).mp h
    have bad : t + 1 ≤ t := (local_three_iff hx hxy _).mp (all (t + 1))
    exact absurd bad (by simp)
  | some pair =>
    obtain ⟨r, w⟩ := pair
    obtain ⟨_, _, _, _, spec⟩ := levelOptimum_spec h
    have eq : r = t := le_antisymm
      ((local_three_iff hx hxy r).mp ((spec r).1.mpr le_rfl))
      ((spec t).1.mp ((local_three_iff hx hxy t).mpr le_rfl))
    exact ⟨w, by rw [eq]⟩

theorem local_three_between {c : ℚ} (hc : 1/3 < c) :
    ∃ (y r : ℚ) (w : Witness), 1 < y ∧ levelOptimum localFlux [-1, 1, y] = some (r, w) ∧
      1/3 < r ∧ r < c := by
  let y := 1 + (c - 1/3)
  have hy : 1 < y := lt_add_of_pos_right _ (sub_pos.mpr hc)
  obtain ⟨w, h⟩ := local_levelOptimum_three zero_lt_one hy
  refine ⟨y, _, w, hy, h, local_levelOptimum_strict h, ?_⟩
  apply (div_lt_iff₀ (by linarith only [hy] : 0 < y + 2 * 1)).mpr
  dsimp only [y]
  linarith only [hc, sq_nonneg (c - 1/3)]

theorem local_holds_iff (c : ℚ) :
    (⟨localFlux, c⟩ : Claim).holds ↔ c ≤ 1/3 := by
  constructor
  · intro global
    by_contra! hc
    obtain ⟨y, r, w, _, h, _, hrc⟩ := local_three_between hc
    obtain ⟨_, _, _, _, spec⟩ := levelOptimum_spec h
    apply hrc.not_ge
    apply (spec c).1.mp
    exact fun lam hl u v _ _ => global lam hl (toReal u) (toReal v)
  · intro hc
    by_contra fail
    obtain ⟨w, hw⟩ := (check_complete _).mp fail
    obtain ⟨hl, bu, bv, ho, drop⟩ := (check_iff _ _).mp hw
    let xs := [w.u.1, w.u.2.1, w.u.2.2, w.v.1, w.v.2.1, w.v.2.2]
    obtain ⟨r, hr, safe⟩ := local_safe_interval xs
    have pass := safe c (hc.trans hr.le)
    exact drop.not_ge (pass _ hl w.u w.v (by simp [OnLevels, xs]) (by simp [OnLevels, xs])
      bu bv ho)

end NumSpec.Edge
