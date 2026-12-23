import Loss
import Mathlib.Analysis.SpecificLimits.Basic

/-!
# The recurrence for the emptying cell

Real numbers only: no problem file and no scheme here. Cell 1 has depth `x = s ^ 2` and momentum `-p`. Cell 2 has
depth 1 and momentum `1 / 10`, and its momentum flux is `51 / 100`. `Faces.lean` shows that while `p ≥ P s` one step of
the scheme is

    x' = x - lam * (p + 1 / 10),    p' = p - lam * (p ^ 2 / x + x ^ 2 / 2 - 51 / 100).

This is steps 3 to 7 of "Proof for two cells" in research/milestone-sw/ROE_RUN.md, without derivatives: `slope s` is the
derivative of `P` in `x`, but only the two inequalities `P_tangent` and `P_gap` about it are used.
-/

namespace OneStep

/-- `P(x)` of the note, as a function of `s = √x`: both Roe speeds at the middle face are at most 0 when `P s ≤ p`. -/
noncomputable def P (s : ℝ) : ℝ := s * (1 / 10 + (1 + s) * bRoe s)

/-- `P'(x)` of the note, as a function of `s = √x`. -/
noncomputable def slope (s : ℝ) : ℝ :=
  (1 / 10 + (1 + 2 * s) * bRoe s + s ^ 2 * (1 + s) / (2 * bRoe s)) / (2 * s)

theorem bRoe_gt (s : ℝ) : 7 / 10 < bRoe s := by
  refine lt_of_pow_lt_pow_left₀ 2 (bRoe_pos s).le ?_
  linarith [bRoe_sq s, sq_nonneg s]

theorem slope_pos {s : ℝ} (hs : 0 < s) : 0 < slope s := by
  have := bRoe_pos s
  unfold slope
  positivity

/-- Every state of the region has `p / s > 4 / 5`. -/
theorem P_gt {s : ℝ} (hs : 0 < s) : 4 / 5 * s < P s := by
  have hb := bRoe_gt s
  have : 4 / 5 < 1 / 10 + (1 + s) * bRoe s := by linarith [mul_pos hs (bRoe_pos s)]
  rw [P, mul_comm]
  exact mul_lt_mul_of_pos_left this hs

/-- **`P` is concave in `x`**, inequality (i), in the form used: to the left of `x = s ^ 2` the tangent there lies
above `P`. -/
theorem P_tangent {s t : ℝ} (ht : 0 < t) (hts : t ≤ s) (hs : s ≤ 1 / 2) :
    P t ≤ P s - slope s * (s ^ 2 - t ^ 2) := by
  have hs0 : 0 < s := ht.trans_le hts
  have hb := bRoe_pos s
  have eb := bRoe_sq s
  have ec := bRoe_sq t
  rw [P, P, slope]
  generalize bRoe s = b at *
  generalize bRoe t = c at *
  -- the tangent of the square root
  have hc : c ≤ b - (s ^ 2 - t ^ 2) / (4 * b) := by
    rw [le_sub_iff_add_le, ← le_sub_iff_add_le', div_le_iff₀ (by linarith)]
    linarith [sq_nonneg (b - c)]
  have h1 := mul_le_mul_of_nonneg_left hc (by positivity : 0 ≤ t * (1 + t))
  -- what is left, times `4 * b * s`
  have h2 : (s + t) * (1 + s + t) * s ≤ 1 + s ^ 2 := by
    have a1 : (s + t) * (1 + s + t) ≤ 1 * 2 :=
      mul_le_mul (by linarith) (by linarith) (by linarith) (by norm_num)
    linarith [mul_le_mul_of_nonneg_right a1 hs0.le, sq_nonneg s]
  have key : s * (1 / 10 + (1 + s) * b) - (1 / 10 + (1 + 2 * s) * b + s ^ 2 * (1 + s) / (2 * b)) / (2 * s)
        * (s ^ 2 - t ^ 2) - (t * (1 / 10) + t * (1 + t) * (b - (s ^ 2 - t ^ 2) / (4 * b))) =
      (s - t) ^ 2 * (1 / 10) / (2 * s) + (s - t) ^ 2 * (1 + s ^ 2 - (s + t) * (1 + s + t) * s) / (4 * b * s) := by
    field_simp
    linear_combination (40 * (s - t) ^ 2) * eb
  have h3 : 0 ≤ (s - t) ^ 2 * (1 / 10) / (2 * s) := by positivity
  have h4 : 0 ≤ (s - t) ^ 2 * (1 + s ^ 2 - (s + t) * (1 + s + t) * s) / (4 * b * s) :=
    div_nonneg (mul_nonneg (sq_nonneg _) (sub_nonneg.2 h2)) (by positivity)
  linarith

/-- **Inequality (ii)**: on the curve `p = P s` the momentum falls more slowly than `P`. -/
theorem P_gap {s : ℝ} (hs0 : 0 < s) (hs : s ≤ 1 / 2) :
    P s ^ 2 / s ^ 2 + (s ^ 2) ^ 2 / 2 - 51 / 100 ≤ slope s * (P s + 1 / 10) := by
  have hb := bRoe_pos s
  have eb := bRoe_sq s
  rw [P, slope]
  generalize bRoe s = b at *
  obtain ⟨R, hR⟩ : ∃ R, R = 1 / 10 + (1 + s) * b := ⟨_, rfl⟩
  obtain ⟨e, he⟩ : ∃ e, e = s ^ 2 * (1 + s) / (2 * b) := ⟨_, rfl⟩
  have he0 : 0 < e := he ▸ by positivity
  have heb : 2 * b * e = s ^ 2 * (1 + s) := by
    rw [he]
    field_simp
  have hR0 : 0 < R := hR ▸ by positivity
  rw [← hR, ← he]
  have e1 : (s * R) ^ 2 / s ^ 2 = R ^ 2 := by field_simp
  have e2 : (1 / 10 + (1 + 2 * s) * b + e) / (2 * s) * (s * R + 1 / 10) - (R ^ 2 + (s ^ 2) ^ 2 / 2 - 51 / 100) =
      (R * (1 / (10 * s) + s * b + e - R) + (b + e / s) / 10 + 2 / 100 + 1 - s ^ 4) / 2 := by
    rw [hR]
    field_simp
    ring
  have h1 : 1 / 5 ≤ 1 / (10 * s) := by
    rw [div_le_div_iff₀ (by norm_num) (by positivity)]
    linarith
  -- the two products of the note
  have h2 : R * (1 / 10 - b + e) ≤ R * (1 / (10 * s) + s * b + e - R) :=
    mul_le_mul_of_nonneg_left (by rw [hR]; linarith) hR0.le
  have h3 : R * (b - 1 / 10) ≤ (1 + s) * (1 + s ^ 2) / 2 := by
    have : R * (b - 1 / 10) = (1 + s) * (2 * b ^ 2) / 2 - 1 / 100 - s * b / 10 := by
      rw [hR]
      ring
    rw [this, eb]
    linarith [mul_pos hs0 hb]
  have h4 : s ^ 2 * (1 + s) ^ 2 / 2 ≤ R * e := by
    have : R * e = e / 10 + (1 + s) * (2 * b * e) / 2 := by
      rw [hR]
      ring
    rw [this, heb]
    linarith
  have h5 : 0 < (1 - s) * (1 + s ^ 3) := mul_pos (by linarith) (by positivity)
  have h6 : 0 < e / s := by positivity
  rw [e1]
  linarith

/-- **The region is kept** (step 4). `s ^ 2` and `t ^ 2` are the depths before and after the step. -/
theorem region_step {s t p lam : ℝ} (hs0 : 0 < s) (hs : s ≤ 1 / 2) (hp : P s ≤ p) (hlam : 0 < lam)
    (ha : lam * p / s ^ 2 ≤ 1 / 2) (ht : 0 < t) (e : t ^ 2 = s ^ 2 - lam * (p + 1 / 10)) :
    P t ≤ p - lam * (p ^ 2 / s ^ 2 + (s ^ 2) ^ 2 / 2 - 51 / 100) := by
  have hP := P_gt hs0
  have hts : t ≤ s := by
    refine le_of_sq_le_sq ?_ hs0.le
    linarith [mul_pos hlam (by linarith : 0 < p + 1 / 10)]
  have h1 := P_tangent ht hts hs
  have h2 := mul_le_mul_of_nonneg_left (P_gap hs0 hs) hlam.le
  have h3 := slope_pos hs0
  have ed : s ^ 2 - t ^ 2 = lam * (p + 1 / 10) := by rw [e]; ring
  rw [ed] at h1
  generalize slope s = D at *
  generalize P s = Q at *
  -- with `d = p - Q`, the difference is `lam * (gap on the curve) + d * (1 - lam * (2 * Q + d) / x + lam * D)`
  have h4 : 0 ≤ (p - Q) * ((1 - 2 * (lam * p / s ^ 2)) + lam * (p - Q) / s ^ 2 + lam * D) := by
    have hd := sub_nonneg.2 hp
    refine mul_nonneg hd (add_nonneg (add_nonneg (by linarith) (by positivity)) (by positivity))
  have h5 : p - lam * (p ^ 2 / s ^ 2 + (s ^ 2) ^ 2 / 2 - 51 / 100) - (Q - D * (lam * (p + 1 / 10))) =
      (lam * (D * (Q + 1 / 10)) - lam * (Q ^ 2 / s ^ 2 + (s ^ 2) ^ 2 / 2 - 51 / 100)) +
        (p - Q) * ((1 - 2 * (lam * p / s ^ 2)) + lam * (p - Q) / s ^ 2 + lam * D) := by
    field_simp
    ring
  linarith

/-- The states that a run from our start visits before cell 1 is empty: `0 < x ≤ 1 / 4` and `P(x) ≤ p`. -/
def Region (x p : ℝ) : Prop := 0 < x ∧ x ≤ 1 / 4 ∧ P (√x) ≤ p

/-- The start is in the region (step 2). -/
theorem region_start : Region (1 / 4) (7 / 10) := by
  have e : √(1 / 4 : ℝ) = 1 / 2 := by
    rw [Real.sqrt_eq_iff_mul_self_eq (by norm_num) (by norm_num)]
    norm_num
  refine ⟨by norm_num, le_rfl, ?_⟩
  have hb : bRoe (1 / 2) ≤ 4 / 5 := by
    refine le_of_sq_le_sq ?_ (by norm_num)
    linarith [bRoe_sq (1 / 2)]
  rw [e, P]
  linarith

namespace Region
variable {x p : ℝ} (h : Region x p)
include h

theorem root : 0 < √x ∧ √x ≤ 1 / 2 ∧ √x ^ 2 = x := by
  refine ⟨Real.sqrt_pos.2 h.1, ?_, Real.sq_sqrt h.1.le⟩
  rw [Real.sqrt_le_left (by norm_num)]
  linarith [h.2.1]

theorem p_gt : 4 / 5 * √x < p := (P_gt h.root.1).trans_le h.2.2

theorem p_pos : 0 < p := by linarith [h.p_gt, h.root.1]

/-- The velocity in cell 1 is more than `8 / 5` (step 6). -/
theorem velocity_gt : 8 / 5 < p / x := by
  obtain ⟨h1, h2, h3⟩ := h.root
  rw [lt_div_iff₀ h.1]
  linarith [h.p_gt, mul_le_mul_of_nonneg_left h2 h1.le]

/-- The momentum flux of cell 1 is above that of cell 2, so `p` falls in a step (step 5). The proofs do not use it. -/
theorem flux_gt : 51 / 100 < p ^ 2 / x := by
  have := h.p_gt
  obtain ⟨h1, h2, h3⟩ := h.root
  rw [lt_div_iff₀ h.1]
  have : (4 / 5 * √x) ^ 2 < p ^ 2 := pow_lt_pow_left₀ this (by positivity) (by norm_num)
  linarith [h.1]

/-- `a = lam * p / x` is at least `16 / 21` of the CFL number `lam * (p / x + √x)` (step 6). -/
theorem cfl_le {lam : ℝ} (hlam : 0 < lam) : lam * (p / x + √x) ≤ 21 / 16 * (lam * p / x) := by
  obtain ⟨h1, h2, h3⟩ := h.root
  have : √x ≤ 5 / 16 * (p / x) := by
    rw [← mul_div_assoc, le_div_iff₀ h.1]
    linarith [h.p_gt, mul_le_mul_of_nonneg_left h.2.1 h1.le]
  have := mul_le_mul_of_nonneg_left this hlam.le
  linarith [mul_div_assoc lam p x]

/-- One step from the region stays in it as long as the depth is positive. -/
theorem next {lam : ℝ} (hlam : 0 < lam) (hcfl : lam * (p / x + √x) ≤ 1 / 2) (hx : 0 < x - lam * (p + 1 / 10)) :
    Region (x - lam * (p + 1 / 10)) (p - lam * (p ^ 2 / x + x ^ 2 / 2 - 51 / 100)) := by
  obtain ⟨h1, h2, h3⟩ := h.root
  have hp := h.p_pos
  refine ⟨hx, by linarith [h.2.1, mul_pos hlam (by linarith : 0 < p + 1 / 10)], ?_⟩
  have := region_step h1 h2 h.2.2 hlam (t := √(x - lam * (p + 1 / 10)))
    (by rw [h3, mul_div_assoc]; linarith [mul_pos hlam h1]) (Real.sqrt_pos.2 hx) (by rw [Real.sq_sqrt hx.le, h3])
  rwa [h3] at this

end Region

/-- **Theorem 2 for the recurrence**: with CFL numbers in `(0, 1 / 2]`, and at least `c > 0` from step `N` on, the depth
cannot stay positive. From step `N` on, `p + A * x` falls by a fixed factor, while `p` stays above `16 * c / 210`. -/
theorem recurrence_ends {x p lam : ℕ → ℝ} {c : ℝ} {N : ℕ} (h0 : Region (x 0) (p 0)) (hlam : ∀ k, 0 < lam k)
    (hx : ∀ k, x (k + 1) = x k - lam k * (p k + 1 / 10))
    (hp : ∀ k, Region (x k) (p k) → p (k + 1) = p k - lam k * (p k ^ 2 / x k + x k ^ 2 / 2 - 51 / 100))
    (hcfl : ∀ k, lam k * (p k / x k + √(x k)) ≤ 1 / 2) (hc : 0 < c)
    (hN : ∀ k, N ≤ k → c ≤ lam k * (p k / x k + √(x k))) : ∃ k, x k ≤ 0 := by
  by_contra hn
  simp only [not_exists, not_le] at hn
  have reg : ∀ k, Region (x k) (p k) := by
    intro k
    induction k with
    | zero => exact h0
    | succ k ih =>
      have := hn (k + 1)
      rw [hx] at this
      rw [hx, hp k ih]
      exact ih.next (hlam k) (hcfl k) this
  obtain ⟨d, hd⟩ : ∃ d, d = 16 / 21 * c := ⟨_, rfl⟩
  have hd0 : 0 < d := hd ▸ by positivity
  -- one step from step `N` on
  have one : ∀ k, N ≤ k → d / 10 < p k ∧ x (k + 1) ≤ (1 - d) * x k ∧
      p (k + 1) ≤ (1 - d) * p k + 51 / 100 * (5 / d) * x k ∧ d ≤ 1 / 2 := by
    intro k hk
    have r := reg k
    have hp0 := r.p_pos
    have hx0 := r.1
    have hl := hlam k
    have h1 : d ≤ lam k * p k / x k := by linarith [r.cfl_le hl, hN k hk]
    have h2 : lam k * p k / x k ≤ 1 / 2 := by
      rw [mul_div_assoc]
      linarith [hcfl k, mul_pos hl r.root.1]
    have h3 := hn (k + 1)
    rw [hx] at h3
    have e1 : lam k * p k = lam k * p k / x k * x k := by field_simp
    have e2 : lam k * (p k ^ 2 / x k) = lam k * p k / x k * p k := by ring
    rw [hx, hp k r]
    generalize lam k * p k / x k = a at *
    have h4 : d * x k ≤ a * x k := mul_le_mul_of_nonneg_right h1 hx0.le
    have h5 : d * p k ≤ a * p k := mul_le_mul_of_nonneg_right h1 hp0.le
    have h6 : a * x k ≤ 1 / 2 * x k := mul_le_mul_of_nonneg_right h2 hx0.le
    -- `lam / 10 < x`, and `lam * p ≥ d * x`
    have h7 : d / 10 < p k := by
      by_contra h
      have := mul_le_mul_of_nonneg_left (not_lt.1 h) hl.le
      have h8 : d * (lam k / 10) < d * x k := mul_lt_mul_of_pos_left (by linarith [mul_pos hd0 hx0]) hd0
      linarith
    have h8 : lam k ≤ 5 / d * x k := by
      have := mul_lt_mul_of_pos_left h7 hl
      rw [div_mul_eq_mul_div, le_div_iff₀ hd0]
      linarith
    exact ⟨h7, by linarith, by linarith [mul_nonneg hl.le (sq_nonneg (x k))], h1.trans h2⟩
  -- the quantity that falls by a fixed factor
  have hd1 := (one N le_rfl).2.2.2
  obtain ⟨A, hA⟩ : ∃ A, A = 51 / 100 * (5 / d) * (2 / d) := ⟨_, rfl⟩
  have hA0 : 0 < A := hA ▸ by positivity
  have hAd : 51 / 100 * (5 / d) = A * (d / 2) := by
    rw [hA]
    field_simp
  have geo : ∀ j, p (N + j) + A * x (N + j) ≤ (1 - d / 2) ^ j * (p N + A * x N) := by
    intro j
    induction j with
    | zero => simp
    | succ j ih =>
      obtain ⟨-, h1, h2, -⟩ := one (N + j) (Nat.le_add_right N j)
      have h3 := mul_le_mul_of_nonneg_left h1 hA0.le
      have h4 := mul_le_mul_of_nonneg_left ih (by linarith : 0 ≤ 1 - d / 2)
      have h5 := mul_pos hd0 (reg (N + j)).p_pos
      rw [hAd] at h2
      rw [← add_assoc, pow_succ']
      linarith
  have hV : 0 < p N + A * x N := add_pos (reg N).p_pos (mul_pos hA0 (hn N))
  obtain ⟨j, hj⟩ := exists_pow_lt_of_lt_one (by positivity : 0 < d / 10 / (p N + A * x N))
    (by linarith : 1 - d / 2 < 1)
  rw [lt_div_iff₀ hV] at hj
  linarith [geo j, (one (N + j) (Nat.le_add_right N j)).1, mul_pos hA0 (hn (N + j))]

end OneStep
