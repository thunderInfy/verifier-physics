namespace NumSpec.Edge

/-- Check the error spread and the nonzero signed gaps g = -G needed for
rounded gaps 0, w and -w, respectively. -/
def range424Cover (w : ℤ) (errors gaps : List ℤ) : Bool :=
  decide (0 < w) && errors.all fun x => errors.all fun y =>
    let t := y - x
    decide (|t| < 2*w ∧ (0 < t → t ∈ gaps) ∧
      (w < t → t - w ∈ gaps) ∧ (t < -w → t + w ∈ gaps))

private theorem r424Cover_grid {w Z : ℤ} (hw : 0 < w) (grid : w ∣ Z)
    (lo : -(2*w) < Z) (hi : Z < 2*w) : Z = -w ∨ Z = 0 ∨ Z = w := by
  obtain ⟨n, rfl⟩ := grid
  have left : -2 < n := (mul_lt_mul_iff_right₀ hw).mp (by
    rw [mul_neg, mul_comm w 2]
    exact lo)
  have right : n < 2 := (mul_lt_mul_iff_right₀ hw).mp (by
    rw [mul_comm w 2]
    exact hi)
  rcases show n = -1 ∨ n = 0 ∨ n = 1 by omega with h | h | h <;> simp [h]

/-- A change in the strict comparison on the grid requires an exact tie
or a signed gap covered by the supplied list. -/
theorem compactDyadic_424_cover {w x y G Z : ℤ} {errors gaps : List ℤ}
    (cover : range424Cover w errors gaps = true)
    (hx : x ∈ errors) (hy : y ∈ errors) (grid : w ∣ Z)
    (gap : Z = G + y - x) (bad : ¬ (Z < 0 ↔ G < 0)) :
    G = 0 ∨ -G ∈ gaps := by
  simp only [range424Cover, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true] at cover
  obtain ⟨hw, pairs⟩ := cover
  obtain ⟨spread, zero, pos, neg⟩ := pairs x hx y hy
  obtain ⟨lo, hi⟩ := abs_lt.mp spread
  by_cases tie : G = 0
  · exact Or.inl tie
  right
  rcases r424Cover_grid hw grid (by omega) (by omega) with h | h | h
  · rw [show -G = y - x + w by omega]
    exact neg (by omega)
  · rw [show -G = y - x by omega]
    exact zero (by omega)
  · rw [show -G = y - x - w by omega]
    exact pos (by omega)

end NumSpec.Edge
