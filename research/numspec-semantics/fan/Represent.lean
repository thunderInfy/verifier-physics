namespace NumSpec.Fan

open Rays (Quad blend form)
open Sectors (generators sign)

private theorem signed_abs (p : ℝ) : ∃ i : Bool, |p| * (sign i : ℝ) = p := by
  rcases le_total 0 p with h | h
  · exact ⟨true, by simp [sign, abs_of_nonneg h]⟩
  · exact ⟨false, by simp [sign, abs_of_nonpos h]⟩

/-- The smaller magnitude is the diagonal weight, and the difference is the axis weight. -/
theorem cover (p q : ℝ) :
    ∃ (i j first : Bool) (x y : ℝ), 0 ≤ x ∧ 0 ≤ y ∧
      blend x y (generators i j first).1 = p ∧ blend x y (generators i j first).2 = q := by
  obtain ⟨i, hi⟩ := signed_abs p
  obtain ⟨j, hj⟩ := signed_abs q
  rcases le_total |p| |q| with h | h
  · refine ⟨i, j, false, |q| - |p|, |p|, sub_nonneg.mpr h, abs_nonneg _, ?_⟩
    simp [blend, generators, sub_mul, hi, hj]
  · refine ⟨i, j, true, |p| - |q|, |q|, sub_nonneg.mpr h, abs_nonneg _, ?_⟩
    simp [blend, generators, sub_mul, hi, hj]

/-- A single function with rational homogeneous quadratic pieces on the closed cones
    has a compiled representative. Agreement on the shared rays follows from the
    closed-cone hypotheses, even when the coefficients are supplied independently. -/
theorem represent (g : ℝ → ℝ → ℝ)
    (h : ∀ i j first : Bool, ∃ c : Quad, ∀ x y : ℝ, 0 ≤ x → 0 ≤ y →
      g (blend x y (generators i j first).1) (blend x y (generators i j first).2) =
        form x y c) :
    ∃ t : Table, ∀ p q : ℝ, eval p q (compile t) = g p q := by
  let c := fun i j first => (h i j first).choose
  have hc (i j first : Bool) (x y : ℝ) (hx : 0 ≤ x) (hy : 0 ≤ y) :
      g (blend x y (generators i j first).1) (blend x y (generators i j first).2) =
        form x y (c i j first) := (h i j first).choose_spec x y hx hy
  let t : Table := {
    A := fun a s => (c s s a).1
    D := fun i j => (c i j true).2.2
    B := fun i j first => (c i j first).2.1
  }
  refine ⟨t, ?_⟩
  intro p q
  obtain ⟨i, j, first, x, y, hx, hy, rfl, rfl⟩ := cover p q
  have cast_inj {a b : ℚ} (e : (a : ℝ) = (b : ℝ)) : a = b := by exact_mod_cast e
  have axis : t.A first (if first then i else j) = (c i j first).1 := by
    apply cast_inj
    let s := if first then i else j
    have left := hc s s first 1 0 zero_le_one le_rfl
    have right := hc i j first 1 0 zero_le_one le_rfl
    cases first <;> simp [s, blend, generators, form] at left right <;>
      exact left.symm.trans right
  have diag : t.D i j = (c i j first).2.2 := by
    apply cast_inj
    have left := hc i j true 0 1 le_rfl zero_le_one
    have right := hc i j first 0 1 le_rfl zero_le_one
    simp [blend, generators, form] at left right
    exact left.symm.trans right
  rw [Rays.quadratic_sound hx hy (quadratic_compile t i j first), axis, diag]
  exact (hc i j first x y hx hy).symm

#print axioms cover
#print axioms represent

end NumSpec.Fan
