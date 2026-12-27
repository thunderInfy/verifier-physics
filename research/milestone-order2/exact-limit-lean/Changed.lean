import ClassLimitTV
import Uncut
import AnyFlux

/-!
# Twelve changed statements are false

`check.py` changes one thing in `Enough.lean`, `ClassLimitFull.lean`, `LimitFormula.lean`, `ClassLimitTV.lean`,
`Uncut.lean` or `AnyFlux.lean` at a time and records that the proof then fails. A failing proof does not show that the
changed statement is false. This file does, for each of the twelve changes, over the rationals: four with exact data and the entropy fix off,
three with `quad`, one with exact data and the fix on, one with numbers for the cells in `two_speeds_room`,
three with minmod and one number `C` for the flux.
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

/-- `uncut_fails` with the entropy fix on: `phi = 1` at `r = -2` and 0 elsewhere, `nu = 1`, `lam = 1/2`, the data
`[-1/2, -1/2, 1/2, 0, 0]`. The step gives `[-1/2, -3/8, 27/64, 5/64, -1/8]`, which is in range. -/
theorem changed_fix : ¬ ∀ (φ : ℚ → ℚ) (r0 nu lam : ℚ), r0 < -1 → 0 < φ r0 → 0 < nu → 0 < lam → lam ≤ 1 →
    (∀ j, nu * |uncutData (lam / nu) r0 j| ≤ lam) ∧
    ¬ InRange (uncutData (lam / nu) r0) (classStep φ true nu (uncutData (lam / nu) r0)) ∧
    ¬ TV (classStep φ true nu (uncutData (lam / nu) r0)) ≤ TV (uncutData (lam / nu) r0) := by
  intro h
  obtain ⟨φ, hφ⟩ : ∃ φ : ℚ → ℚ, φ = fun r => if r = -2 then 1 else 0 := ⟨_, rfl⟩
  have p2 : φ (-2) = 1 := by rw [hφ]; exact if_pos rfl
  have p0 : φ 0 = 0 := by rw [hφ]; exact if_neg (by norm_num)
  refine (h φ (-2) 1 (1 / 2) (by norm_num) (by rw [p2]; norm_num) one_pos (by norm_num) (by norm_num)).2.1 ?_
  obtain ⟨u, hu⟩ : ∃ u, u = uncutData ((1 / 2 : ℚ) / 1) (-2) := ⟨_, rfl⟩
  rw [← hu]
  have u0 : u 0 = -(1 / 2) := by rw [hu]; change -((1 / 2 : ℚ) / 1) = _; norm_num
  have u1 : u 1 = -(1 / 2) := by rw [hu]; change -((1 / 2 : ℚ) / 1) = _; norm_num
  have u2 : u 2 = 1 / 2 := by rw [hu]; change (1 / 2 : ℚ) / 1 = _; norm_num
  have u3 : u 3 = 0 := by rw [hu]; change (1 / 2 : ℚ) / 1 + 2 * (1 / 2 / 1) / -2 = _; norm_num
  have u4 : u 4 = 0 := by rw [hu]; change (1 / 2 : ℚ) / 1 + 2 * (1 / 2 / 1) / -2 = _; norm_num
  have a0 : (0 + 1 : ZMod 5) = 1 := rfl
  have a1 : (1 + 1 : ZMod 5) = 2 := rfl
  have a2 : (2 + 1 : ZMod 5) = 3 := rfl
  have a3 : (3 + 1 : ZMod 5) = 4 := rfl
  have a4 : (4 + 1 : ZMod 5) = 0 := rfl
  have b0 : (0 - 1 : ZMod 5) = 4 := rfl
  have b1 : (1 - 1 : ZMod 5) = 0 := rfl
  have b2 : (2 - 1 : ZMod 5) = 1 := rfl
  have b3 : (3 - 1 : ZMod 5) = 2 := rfl
  have b4 : (4 - 1 : ZMod 5) = 3 := rfl
  have v0 : burgersStepFix φ 1 u 0 = -(1 / 2) := by
    simp only [burgersStepFix, fixPlus, fixMinus, bCorr, bRatio, bSpeed, a0, a1, a4, b0, b4, u0, u1, u2, u3, u4]
    norm_num [p0]
  have v1 : burgersStepFix φ 1 u 1 = -(3 / 8) := by
    simp only [burgersStepFix, fixPlus, fixMinus, bCorr, bRatio, bSpeed, a0, a1, a2, b0, b1, u0, u1, u2, u3, u4]
    norm_num [p0]
  have v2 : burgersStepFix φ 1 u 2 = 27 / 64 := by
    simp only [burgersStepFix, fixPlus, fixMinus, bCorr, bRatio, bSpeed, a1, a2, a3, b1, b2, u0, u1, u2, u3, u4]
    norm_num [p2]
  have v3 : burgersStepFix φ 1 u 3 = 5 / 64 := by
    simp only [burgersStepFix, fixPlus, fixMinus, bCorr, bRatio, bSpeed, a2, a3, a4, b2, b3, u0, u1, u2, u3, u4]
    norm_num [p2]
  have v4 : burgersStepFix φ 1 u 4 = -(1 / 8) := by
    simp only [burgersStepFix, fixPlus, fixMinus, bCorr, bRatio, bSpeed, a0, a3, a4, b3, b4, u0, u1, u2, u3, u4]
    norm_num [p0]
  intro i
  change min (u (i - 1)) (min (u i) (u (i + 1))) ≤ burgersStepFix φ 1 u i ∧
    burgersStepFix φ 1 u i ≤ max (u (i - 1)) (max (u i) (u (i + 1)))
  have cells : ∀ j : ZMod 5, j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 ∨ j = 4 := by decide
  rcases cells i with e | e | e | e | e <;> rw [e]
  · rw [v0, b0, a0, u0, u1, u4]; norm_num
  · rw [v1, b1, a1, u0, u1, u2]; norm_num
  · rw [v2, b2, a2, u1, u2, u3]; norm_num
  · rw [v3, b3, a3, u2, u3, u4]; norm_num
  · rw [v4, b4, a4, u3, u4, u0]; norm_num

/-- `two_speeds_room` with all of `lam - y0` left over, not half: minmod, `lam = 7/8`, the cells `-7/8, 7/8, 7/8`, so
`c0 = 0` and `c1 = 7/8`, and `R = 0`. The changed lemma says `0 <= -3/4`. -/
theorem changed_room : ¬ ∀ (φ : ℚ → ℚ) (P lam y0 y1 y2 c0 c1 R : ℚ), LimiterClass φ P → StepCondition φ lam →
    y0 ≤ lam → y1 ≤ lam → y2 ≤ lam → 2 * c0 = y0 + y1 → 2 * c1 = y1 + y2 → 0 ≤ c1 →
    (0 < R → R * (y2 - y1) = y1 - y0) → c0 + bk c1 * (φ R / R) ≤ 1 - (lam - y0) := by
  intro h
  have cls : LimiterClass (minmod : ℚ → ℚ) 1 := NamedLimiter.inClass .minmod
  have k := h minmod 1 (1 - 1 / 8) (-(7 / 8)) (7 / 8) (7 / 8) 0 (7 / 8) 0 cls cls.stepCondition (by norm_num)
    (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num) fun hr => absurd hr (lt_irrefl 0)
  rw [div_zero, mul_zero] at k
  norm_num at k

/-- With 48/49 in place of 47/48: `quad` at `lam = 48/49`. The changed statement keeps the total variation there,
`quad_tv_iff` says that it does not. -/
theorem changed_quad_tv : ¬ ∀ (efix : Bool) (lam : ℚ),
    (∀ (N : ℕ) [NeZero N] (nu : ℚ) (u : ZMod N → ℚ), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep quad efix nu u) ≤ TV u) ↔ lam ≤ 48 / 49 := by
  intro h
  have k := (quad_tv_iff false (48 / 49 : ℚ)).mp ((h false (48 / 49)).mpr le_rfl)
  norm_num at k

/-- With 19/25 in place of 3/4: minmod at `C = 87/100`, whose square is 0.7569. The changed statement keeps the total
variation there, `anyflux_minmod_tv_iff` says that it does not. -/
theorem changed_minmod_flux : ¬ ∀ C : ℚ, 0 ≤ C →
    ((∀ (N : ℕ) [NeZero N] (nu : ℚ) (f : ℚ → ℚ) (u : ZMod N → ℚ), 0 < nu → FluxBound f nu C →
      TV (fluxStep minmod f nu u) ≤ TV u) ↔ C ^ 2 ≤ 19 / 25) := by
  intro h
  have k := (anyflux_minmod_tv_iff (by norm_num)).mp ((h (87 / 100) (by norm_num)).mpr (by norm_num))
  norm_num at k

/-- With 1/9 in place of 1/8 in the range condition: minmod at `C = 8/9`. The changed condition holds there, and at
`rho = 1` the right one says `8/9 + 1/8 <= 1`. -/
theorem changed_flux_range : ¬ ∀ (φ : ℚ → ℚ) (P C : ℚ), LimiterClass φ P → 0 ≤ C →
    ((∀ (N : ℕ) [NeZero N] (nu : ℚ) (f : ℚ → ℚ) (u : ZMod N → ℚ), 0 < nu → FluxBound f nu C →
      InRange u (fluxStep φ f nu u)) ↔ ∀ ρ, 0 < ρ → C + φ ρ / ρ / 9 ≤ 1) := by
  intro h
  have cls : LimiterClass (minmod : ℚ → ℚ) 1 := NamedLimiter.inClass .minmod
  have k := (anyflux_range_iff cls (by norm_num)).mp ((h minmod 1 (8 / 9) cls (by norm_num)).mpr fun ρ _ => by
    linarith [(slope_bounds cls ρ).2.2.2]) 1 one_pos
  have e : minmod (1 : ℚ) = 1 := by unfold minmod; norm_num
  rw [e] at k
  norm_num at k

/-- With the range condition alone for the total variation: minmod at `C = 7/8`, whose square is 49/64, above 3/4. -/
theorem changed_flux_tv : ¬ ∀ (φ : ℚ → ℚ) (P C : ℚ), LimiterClass φ P → 0 ≤ C →
    ((∀ (N : ℕ) [NeZero N] (nu : ℚ) (f : ℚ → ℚ) (u : ZMod N → ℚ), 0 < nu → FluxBound f nu C →
      TV (fluxStep φ f nu u) ≤ TV u) ↔ RangeCond φ C) := by
  intro h
  have cls : LimiterClass (minmod : ℚ → ℚ) 1 := NamedLimiter.inClass .minmod
  obtain ⟨a, b⟩ := anyflux_minmod_gap (α := ℚ) (C := 7 / 8) (by norm_num) (by norm_num) le_rfl
  exact b ((h minmod 1 (7 / 8) cls (by norm_num)).mpr ((anyflux_range_iff cls (by norm_num)).mp a))

end OrderTwoLimit
