namespace NumSpec.UnitRadius

open Fan (Table compile)
open Sectors (generators sign)

/-- The Godunov to Engquist–Osher segment in physical coordinates. -/
noncomputable def flux (θ : ℚ) (p q : ℝ) : ℝ :=
  let U := (max p 0) ^ 2
  let V := (max (-q) 0) ^ 2
  (max U V + θ * min U V) / 2

theorem eval_segment (θ : ℚ) (p q : ℝ) :
    eval p q (compile (segment θ)) = flux θ p q := by
  obtain ⟨i, j, k, x, y, hx, hy, rfl, rfl⟩ := Fan.cover p q
  rw [Fan.eval_compile _ i j k hx hy]
  have hxy := add_nonneg hx hy
  have hs : y ^ 2 ≤ (x + y) ^ 2 := by
    rw [sq, sq]
    exact mul_self_le_mul_self hy (le_add_of_nonneg_left hx)
  have neg : -x + -y = -(x + y) := by ring
  cases i <;> cases j <;> cases k <;>
    simp only [flux, Rays.blend, generators, sign, Bool.false_eq_true, if_false, if_true,
      Rat.cast_zero, Rat.cast_neg, Rat.cast_one, mul_neg, mul_one, mul_zero, zero_add,
      neg, neg_neg, max_eq_left hy, max_eq_left hxy, max_eq_right (neg_nonpos.mpr hy),
      max_eq_right (neg_nonpos.mpr hxy)] <;>
    simp [segment, max_eq_left hs, min_eq_right hs,
      max_eq_right hs, min_eq_left hs, max_eq_left (sq_nonneg _),
      min_eq_right (sq_nonneg _), max_eq_right (sq_nonneg _), min_eq_left (sq_nonneg _)] <;>
    ring

theorem table_iff_formula (t : Table) (θ : ℚ) :
    t = segment θ ↔ ∀ p q : ℝ, eval p q (compile t) = flux θ p q := by
  simp only [← Fan.eval_compile_iff, eval_segment]

theorem formula_iff {t : Table} (hc : Consistent t) :
    MonotoneUnderCFL (compile t) 1 ↔
      ∃! θ : ℚ, 0 ≤ θ ∧ θ ≤ 1 ∧ ∀ p q : ℝ, eval p q (compile t) = flux θ p q := by
  simp only [mono_iff hc, ← table_iff_formula]

#print axioms eval_segment
#print axioms table_iff_formula
#print axioms formula_iff

end NumSpec.UnitRadius
