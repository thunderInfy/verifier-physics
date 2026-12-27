import LimitFormula

/-!
# Six changed statements are false

`check.py` changes one thing in `Enough.lean`, `ClassLimitFull.lean` or `LimitFormula.lean` at a time and records that the proof then fails.
A failing proof does not show that the changed statement is false; for six of the seven changes this file does, over
the rationals: four with exact data and the entropy fix off, two with `quad`. For the seventh, 9/10 in place of 7/8 in `full_tv_iff`, we do not know.
-/

namespace OrderTwoLimit

open PhysVerify.Harten PhysVerify.BurgersOrder2

/-- With `1 - P/9` in place of `1 - P/8`: minmod, `nu = 8/9`, the data `[1, 1, 71/72, 1/8, 1/8, 1/8]`. -/
theorem changed_ninth : ¬ ∀ (φ : ℚ → ℚ) (P nu : ℚ) (u : ZMod 6 → ℚ), LimiterClass φ P → 0 ≤ nu →
    (∀ j, nu * |u j| ≤ 1 - P / 9) → InRange u (burgersStep φ nu u) := by
  intro h
  obtain ⟨a, -, ⟨b, -⟩, -⟩ := not_above (α := ℚ) .minmod (nu := 8 / 9)
    (by simp only [NamedLimiter.P]; norm_num) (by norm_num)
  refine b (h _ 1 (8 / 9) _ (NamedLimiter.inClass .minmod) (by norm_num) fun j => ?_)
  linarith [a j]

/-- Without `phi r <= P r`: `phi = 2` for `r > 0`, `P = 1`, `nu = 7/8`, the data `[1, 1, 6/7, 1/7, 1/7, 1/7]`. -/
theorem changed_slope : ¬ ∀ (φ : ℚ → ℚ) (P nu : ℚ) (u : ZMod 6 → ℚ), 0 < P → P ≤ 2 → (∀ r, r ≤ 0 → φ r = 0) →
    (∀ r, 0 < r → 0 ≤ φ r) → (∀ r, 0 < r → φ r ≤ 2) → 0 ≤ nu →
    (∀ j, nu * |u j| ≤ 1 - P / 8) → InRange u (burgersStep φ nu u) := by
  intro h
  refine (sharp_fails (fun r : ℚ => if 0 < r then 2 else 0) (by norm_num) (ν := 7 / 8) (e := 1 / 7) (B := 1 / 7)
    (q := 10) (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)
    ![1, 1, 1 - 1 / 7, 1 / 7, 1 / 7, 1 / 7] rfl).1 (h _ 1 (7 / 8) _ one_pos one_le_two
    (fun r hr => if_neg (not_lt.mpr hr)) (fun r hr => ?_) (fun r hr => ?_) (by norm_num) fun j => ?_)
  · simp only [if_pos hr]; norm_num
  · simp only [if_pos hr]; norm_num
  · have a : (7 / 8 : ℚ) * |1| ≤ 1 - 1 / 8 := by norm_num
    have b : (7 / 8 : ℚ) * |1 - 1 / 7| ≤ 1 - 1 / 8 := by norm_num [abs_of_pos]
    have c : (7 / 8 : ℚ) * |1 / 7| ≤ 1 - 1 / 8 := by norm_num [abs_of_pos]
    fin_cases j
    exacts [a, a, b, c, c, c]

/-- With the wave speeds `s_j` in place of the cells: minmod, `nu = 7/4`, `[-1, 2, -1, 0]`; the cell -1 between 2 and 0
becomes 5/2. -/
theorem changed_speed : ¬ ∀ (φ : ℚ → ℚ) (P nu : ℚ) (u : ZMod 4 → ℚ), LimiterClass φ P → 0 ≤ nu →
    (∀ j, nu * |bSpeed u j| ≤ 1 - P / 8) → InRange u (burgersStep φ nu u) := by
  intro h
  obtain ⟨u, hu⟩ : ∃ u : ZMod 4 → ℚ, u = ![-1, 2, -1, 0] := ⟨_, rfl⟩
  have u0 : u 0 = -1 := by rw [hu]; rfl
  have u1 : u 1 = 2 := by rw [hu]; rfl
  have u2 : u 2 = -1 := by rw [hu]; rfl
  have u3 : u 3 = 0 := by rw [hu]; rfl
  have i1 : (2 - 1 : ZMod 4) = 1 := rfl
  have i2 : (1 - 1 : ZMod 4) = 0 := rfl
  have i3 : (2 + 1 : ZMod 4) = 3 := rfl
  have i4 : (1 + 1 : ZMod 4) = 2 := rfl
  have i5 : (3 + 1 : ZMod 4) = 0 := rfl
  have b : ∀ j, (7 / 4 : ℚ) * |bSpeed u j| ≤ 1 - 1 / 8 := by
    have s0 : bSpeed u 0 = 1 / 2 := by
      change (u 0 + u 1) / 2 = _; rw [u0, u1]; norm_num
    have s1 : bSpeed u 1 = 1 / 2 := by
      change (u 1 + u 2) / 2 = _; rw [u1, u2]; norm_num
    have s2 : bSpeed u 2 = -(1 / 2) := by
      change (u 2 + u 3) / 2 = _; rw [u2, u3]; norm_num
    have s3 : bSpeed u 3 = -(1 / 2) := by
      change (u 3 + u 0) / 2 = _; rw [u3, u0]; norm_num
    have hh : |(1 / 2 : ℚ)| = 1 / 2 := abs_of_pos (by norm_num)
    intro j
    have : bSpeed u j = 1 / 2 ∨ bSpeed u j = -(1 / 2) := by
      fin_cases j
      exacts [.inl s0, .inl s1, .inr s2, .inr s3]
    rcases this with e | e <;> rw [e]
    · rw [hh]; norm_num
    · rw [abs_neg, hh]; norm_num
  have p : minmod (-1 : ℚ) = 0 := by unfold minmod; norm_num
  have v : burgersStep minmod (7 / 4) u 2 = 5 / 2 := by
    simp only [burgersStep, bCorr, bRatio, bSpeed, i1, i2, i3, i4, i5, u0, u1, u2, u3]
    norm_num [p]
  have k := (h _ 1 (7 / 4) u (NamedLimiter.inClass .minmod) (by norm_num) b 2).2
  change burgersStep minmod (7 / 4) u 2 ≤ _ at k
  rw [v, i1, i3, u1, u2, u3] at k
  norm_num at k

/-- With the term `r/(1 + 2r) (lam - c)` of `StepCondition` doubled: `phi = 2` at `r = 1` and 0 elsewhere, `lam = 9/10`,
`nu = 1`, the data `[9/10, 9/10, 67/90, 53/90, 53/90, 53/90]`. -/
theorem changed_step : ¬ ∀ (φ : ℚ → ℚ) (P lam nu : ℚ) (u : ZMod 6 → ℚ), LimiterClass φ P →
    (∀ r c, 0 < r → 0 < c → c < lam →
      φ r / r * (c * (1 - c) / 2) ≤ 1 - lam + 2 * (r / (1 + 2 * r) * (lam - c))) →
    0 < nu → (∀ j, nu * |u j| ≤ lam) → InRange u (burgersStep φ nu u) := by
  intro h
  obtain ⟨φ, hφ⟩ : ∃ φ : ℚ → ℚ, φ = fun r => if r = 1 then 2 else 0 := ⟨_, rfl⟩
  have h1 : φ 1 = 2 := by rw [hφ]; exact if_pos rfl
  have h0 : ∀ r, r ≠ 1 → φ r = 0 := fun r hr => by rw [hφ]; exact if_neg hr
  have cls : LimiterClass φ 2 := by
    refine ⟨two_pos, le_rfl, fun r hr => h0 r (by linarith), fun r hr => ?_, fun r hr => ?_, fun r hr => ?_⟩ <;>
      rcases eq_or_ne r 1 with e | e
    · rw [e, h1]; norm_num
    · rw [h0 r e]
    · rw [e, h1]
    · rw [h0 r e]; norm_num
    · rw [e, h1]; norm_num
    · rw [h0 r e]; positivity
  obtain ⟨a, b⟩ := failData_fails (φ := φ) (lam := 9 / 10) (r := 1) (c := 2 / 3) (h0 0 (by norm_num)) (by norm_num)
    (by norm_num) (by norm_num) (by rw [h1]; norm_num)
  refine (b false).1 (h φ 2 (9 / 10) 1 _ cls (fun r c hr hc hcl => ?_) one_pos a)
  rcases eq_or_ne r 1 with e | e
  · rw [e, h1]
    norm_num
    nlinarith [sq_nonneg (c - 5 / 6)]
  · rw [h0 r e, zero_div, zero_mul]
    have : 0 < r / (1 + 2 * r) * (9 / 10 - c) := mul_pos (ratio_part hr).1 (by linarith)
    linarith

/-- With 23/24 in place of 47/48: `quad` at `lam = 47/48`. -/
theorem changed_bound : ¬ ∀ (φ : ℚ → ℚ) (P lam : ℚ), LimiterClass φ P → φ 1 = 1 → StepCondition φ lam →
    lam ≤ 23 / 24 := by
  intro h
  have k := h quad 1 (47 / 48) quad_inClass quad_one ((quad_condition_iff _).mpr le_rfl)
  norm_num at k

/-- With 16 in place of 8 in the formula: `quad` at `lam = 95/96`. The changed formula allows it, the condition fails. -/
theorem changed_formula : ¬ ∀ (φ : ℚ → ℚ) (P lam : ℚ), LimiterClass φ P →
    (StepCondition φ lam ↔ lam ≤ 1 ∧ ∀ r, 0 < r → 2 * (r / (1 + 2 * r)) < φ r / r →
      lam ≤ 1 - (φ r / r - 2 * (r / (1 + 2 * r))) ^ 2 / (16 * (φ r / r) * (1 - r / (1 + 2 * r)))) := by
  intro h
  have k : StepCondition (quad : ℚ → ℚ) (95 / 96) := by
    refine (h quad 1 (95 / 96) quad_inClass).mpr ⟨by norm_num, fun r hr hpq => ?_⟩
    have e : 16 * (quad r / r) * (1 - r / (1 + 2 * r)) = 8 * (quad r / r) * (1 - r / (1 + 2 * r)) * 2 := by ring
    rw [e, ← div_div]
    linarith [quad_loss hr hpq]
  have := (quad_condition_iff _).mp k
  norm_num at this

end OrderTwoLimit
