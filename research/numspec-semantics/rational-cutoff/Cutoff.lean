namespace NumSpec.Edge

/-- The strict lower bound on CFL numbers that give a drop after recomputing the ratio. -/
def cutoff (f : Flux) (w : Witness) : Option ℚ :=
  let k := imbalance f w.v - imbalance f w.u
  if ordered w.u w.v ∧ 0 < m w.u w.v ∧ 0 < k then
    some ((w.v.2.1 - w.u.2.1) * m w.u w.v / k)
  else none

theorem cutoff_nonneg {f : Flux} {w : Witness} {r : ℚ} (h : cutoff f w = some r) :
    0 ≤ r := by
  simp only [cutoff, Option.ite_none_right_eq_some, Option.some.injEq] at h
  obtain ⟨⟨ho, hm, hk⟩, rfl⟩ := h
  exact div_nonneg (mul_nonneg (sub_nonneg.mpr ho.2.1) hm.le) hk.le

theorem cutoff_iff (f : Flux) (w : Witness) (c : ℚ) :
    check ⟨f, c⟩ (candidate ⟨f, c⟩ (w.u, w.v)) = true ↔
      ∃ r, cutoff f w = some r ∧ r < c := by
  have drop (hm : 0 < m w.u w.v) (hk : 0 < imbalance f w.v - imbalance f w.u) :
      H f (c / m w.u w.v) w.v < H f (c / m w.u w.v) w.u ↔
        (w.v.2.1 - w.u.2.1) * m w.u w.v / (imbalance f w.v - imbalance f w.u) < c := by
    rw [drop_iff, div_lt_iff₀ hk, ← lt_div_iff₀ hm, ← div_mul_eq_mul_div]
  simp only [check, decide_eq_true_eq, candidate]
  constructor
  · rintro ⟨hr, _, _, ho, hd⟩
    have hm := m_pos hd
    have hk : 0 < imbalance f w.v - imbalance f w.u := by
      apply lt_of_mul_lt_mul_left _ hr.le
      rw [mul_zero]
      exact (sub_nonneg.mpr ho.2.1).trans_lt ((drop_iff _ _ _ _).mp hd)
    exact ⟨_, if_pos ⟨ho, hm, hk⟩, (drop hm hk).mp hd⟩
  · rintro ⟨r, h, hc⟩
    have hpos := (cutoff_nonneg h).trans_lt hc
    simp only [cutoff, Option.ite_none_right_eq_some, Option.some.injEq] at h
    obtain ⟨⟨ho, hm, hk⟩, rfl⟩ := h
    have hr := div_pos hpos hm
    obtain ⟨hu, hv⟩ := (boxes_iff hr hm).mpr le_rfl
    exact ⟨hr, hu, hv, ho, (drop hm hk).mpr hc⟩

/-- Both scores use only the flux, so changing the bound preserves every endpoint pair. -/
theorem shortlist_rebind (f : Flux) (x y : ℚ) (zs : List ℚ) (c : ℚ) :
    shortlist ⟨f, c⟩ x y zs =
      (shortlist ⟨f, 1⟩ x y zs).map (fun w => candidate ⟨f, c⟩ (w.u, w.v)) := by
  simp only [shortlist, List.map_append, List.map_map]
  rfl

example : cutoff Paper.localFlux Paper.witness = some (5/13) := by decide +kernel

-- At 2/5 the new ratio is 4/5. The original ratio of 1 exceeds the box limit.
example :
    let s : Claim := ⟨Paper.localFlux, 2/5⟩
    check s (candidate s (Paper.witness.u, Paper.witness.v)) = true ∧
      check s Paper.witness = false := by decide +kernel

example :
    let s : Claim := ⟨Paper.localFlux, 5/13⟩
    check s (candidate s (Paper.witness.u, Paper.witness.v)) = false := by decide +kernel

example : cutoff .R ⟨1, (0, 0, 0), (0, 0, 1)⟩ = some 0 := by decide +kernel

example : cutoff (.lit 1) Paper.witness = none := by decide +kernel

end NumSpec.Edge
