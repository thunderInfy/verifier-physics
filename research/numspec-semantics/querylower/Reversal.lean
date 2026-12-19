namespace NumSpec.QueryLower

open Language (Quadratic Resolved)

/-- Vanishing at the two signed unit states forces vanishing on the real diagonal. -/
theorem diagonal_zero {h : Flux} (hr : Resolved h)
    (hp : eval (1 : ℚ) 1 h = 0) (hn : eval (-1 : ℚ) (-1) h = 0) (x : ℝ) :
    eval x x h = 0 := by
  rcases le_total 0 x with hx | hx
  · simpa [Sectors.sign, hp] using hr.diagonal true x hx
  · simpa [Sectors.sign, hn] using hr.diagonal false (-x) (neg_nonneg.mpr hx)

/-- A perturbation of any promised flux can force a strict decrease in its first input. -/
theorem reversal {n : ℕ} (hn : n < 14) (S : Fin n → ℚ × ℚ)
    {f : Flux} (hf : Quadratic f) (hc : ∀ x : ℝ, eval x x f = x ^ 2 / 2) :
    ∃ g : Flux, Quadratic g ∧ (∀ x : ℝ, eval x x g = x ^ 2 / 2) ∧
      (∀ i, eval (S i).1 (S i).2 g = eval (S i).1 (S i).2 f) ∧
      ∃ a b z : ℝ, a < b ∧ eval b z g < eval a z g := by
  obtain ⟨t, hS, hp, hm, p, q, hne⟩ := invisible_table hn S
  let h := Fan.compile t
  have hd : ∀ x : ℝ, eval x x h = 0 := diagonal_zero (Fan.compile_resolved t) hp hm
  have hq : eval q q h = 0 := by
    have he := hd q
    rw [eval_cast] at he
    exact_mod_cast he
  have hpq : p ≠ q := by
    rintro rfl
    exact hne hq
  let k := (q - p - (eval p q f - eval q q f)) / eval p q h
  let g := Flux.add f (.scale k h)
  refine ⟨g, .add hf (.scale k (Fan.compile_mem t)), ?_, ?_, ?_⟩
  · intro x
    simp only [g, eval, hc x, hd x, mul_zero, add_zero]
  · intro i
    simp only [g, eval, show eval (S i).1 (S i).2 h = 0 from hS i, mul_zero, add_zero]
  · have diff : eval p q g - eval q q g = q - p := by
      have nz : eval p q h ≠ 0 := hne
      simp only [g, eval, Rat.cast_id, hq, mul_zero, add_zero, k, div_mul_cancel₀ _ nz]
      ring
    have realDiff : eval (p : ℝ) (q : ℝ) g - eval (q : ℝ) q g = (q : ℝ) - p := by
      rw [eval_cast, eval_cast]
      exact_mod_cast diff
    rcases lt_or_gt_of_ne hpq with hlt | hlt
    · have lt : (p : ℝ) < q := by exact_mod_cast hlt
      exact ⟨p, q, q, lt, by linarith only [realDiff, lt]⟩
    · have lt : (q : ℝ) < p := by exact_mod_cast hlt
      exact ⟨q, p, q, lt, by linarith only [realDiff, lt]⟩

#print axioms diagonal_zero
#print axioms reversal

end NumSpec.QueryLower
