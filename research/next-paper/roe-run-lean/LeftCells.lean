import Loss

/-!
# The cells to the left of the emptying cell

Real numbers only. A cell has depth `r ^ 2`, momentum `-(r ^ 2 * v)`, and its right neighbour depth `s ^ 2` and
momentum `-(s ^ 2 * z)`. Both are fast to the left: `v ≥ 9/5 + 2 r` and `z ≥ 9/5 + 2 s`.
This is "The left cells stay fast" in the proof of Theorem 3 of research/milestone-sw/ROE_RUN.md.
-/

namespace OneStep

/-- Both Roe speeds between two fast cells are at most 0. -/
theorem fast_face {r s v z b : ℝ} (hr : 0 < r) (hs : 0 < s) (hv : 9 / 5 + 2 * r ≤ v) (hz : 9 / 5 + 2 * s ≤ z)
    (hb : 0 ≤ b) (eb : b ^ 2 = (r ^ 2 + s ^ 2) / 2) : b * (r + s) ≤ r * v + s * z := by
  have h1 : r + s ≤ 2 * b := by
    refine le_of_sq_le_sq ?_ (by linarith)
    linarith [sq_nonneg (r - s), (by ring : (2 * b) ^ 2 = 4 * b ^ 2)]
  have h2 := mul_le_mul_of_nonneg_left h1 hb
  have h3 := mul_le_mul_of_nonneg_left hv hr.le
  have h4 := mul_le_mul_of_nonneg_left hz hs.le
  linarith [sq_nonneg b]

/-- The difference `T - γ(s)` of the note is a square times a positive number. -/
theorem gamma_le {c s : ℝ} (hc : 0 < c) (hs : 0 < s) :
    -(c ^ 3 * (9 / 5 + 3 / 2 * c)) ≤ s ^ 2 * ((9 / 5 + 2 * s) * (2 * s - 3 * c)) + s ^ 4 / 2 := by
  have h : 0 ≤ (c - s) ^ 2 * (9 / 5 * (c + 2 * s) + 3 / 2 * (c ^ 2 + 2 * c * s + 3 * s ^ 2)) := by positivity
  linarith

/-- The term `G_V` of the note: what the right neighbour gives is at least `-T`. -/
theorem right_term {c s z : ℝ} (hc : 0 < c) (hs : 0 < s) (hz : 9 / 5 + 2 * s ≤ z) :
    -(c ^ 3 * (9 / 5 + 3 / 2 * c)) ≤ s ^ 2 * (z * (z - 9 / 5 - 3 * c)) + s ^ 4 / 2 := by
  rcases le_total (9 / 5 + 3 * c) (2 * (9 / 5 + 2 * s)) with h | h
  · have h1 : 0 ≤ (z - (9 / 5 + 2 * s)) * (z + (9 / 5 + 2 * s) - (9 / 5 + 3 * c)) :=
      mul_nonneg (by linarith) (by linarith)
    have h2 := mul_nonneg (sq_nonneg s) h1
    linarith [gamma_le hc hs]
  · obtain ⟨t, ht⟩ : ∃ t, t = (3 * c - 9 / 5) / 4 := ⟨_, rfl⟩
    have hst : s ≤ t := by linarith
    have h1 : 0 ≤ s ^ 2 * (z - (9 / 5 + 3 * c) / 2) ^ 2 := by positivity
    have h2 : 0 ≤ (t - s) * (t + s) * ((9 / 5 + 2 * t) ^ 2 - (t ^ 2 + s ^ 2) / 2) := by
      refine mul_nonneg (mul_nonneg (by linarith) (by linarith)) ?_
      have : s ^ 2 ≤ t ^ 2 := pow_le_pow_left₀ hs.le hst 2
      linarith [sq_nonneg t]
    have h3 := gamma_le hc (hs.trans_le hst)
    have e : 3 * c = 4 * t + 9 / 5 := by linarith
    rw [show z - 9 / 5 - 3 * c = z - (2 * (9 / 5 + 2 * t)) by linarith]
    rw [show 2 * t - 3 * c = -(9 / 5 + 2 * t) by linarith] at h3
    rw [show (9 / 5 + 3 * c) / 2 = 9 / 5 + 2 * t by linarith] at h1
    linarith

/-- **A fast cell stays fast.** `c ^ 2` is its depth after the step. -/
theorem fast_step {r s v z lam c : ℝ} (hr : 0 < r) (hs : 0 < s) (hv : 9 / 5 + 2 * r ≤ v) (hz : 9 / 5 + 2 * s ≤ z)
    (hl : 0 < lam) (h1 : lam * (v + r) ≤ 1 / 2) (h2 : lam * (z + s) ≤ 1 / 2) (hc : 0 < c)
    (ec : c ^ 2 = r ^ 2 * (1 - lam * v) + lam * (s ^ 2 * z)) :
    (9 / 5 + 2 * c) * c ^ 2 ≤
      r ^ 2 * v + lam * (s ^ 2 * z ^ 2 + (s ^ 2) ^ 2 / 2 - r ^ 2 * v ^ 2 - (r ^ 2) ^ 2 / 2) := by
  have hlr := mul_pos hl hr
  have hls := mul_pos hl hs
  have k1 : lam * (9 / 5 + 3 * r) ≤ 1 / 2 := by linarith [mul_le_mul_of_nonneg_left hv hl.le]
  have k2 : lam * (9 / 5 + 3 * s) ≤ 1 / 2 := by linarith [mul_le_mul_of_nonneg_left hz hl.le]
  -- the larger root `M` bounds `c`
  obtain ⟨M, hrM, hsM, k3⟩ : ∃ M, r ≤ M ∧ s ≤ M ∧ lam * (9 / 5 + 3 * M) ≤ 1 / 2 := by
    rcases le_total r s with h | h
    · exact ⟨s, h, le_rfl, k2⟩
    · exact ⟨r, le_rfl, h, k1⟩
  have hM : 0 < M := hr.trans_le hrM
  have hcM : c ≤ 5 / 4 * M := by
    refine le_of_sq_le_sq ?_ (by linarith)
    have a1 : r ^ 2 ≤ M ^ 2 := pow_le_pow_left₀ hr.le hrM 2
    have a2 : s ^ 2 ≤ M ^ 2 := pow_le_pow_left₀ hs.le hsM 2
    have a3 : 0 ≤ r ^ 2 * (lam * v) := by
      have : 0 < v := by linarith
      positivity
    have a4 : s ^ 2 * (lam * z) ≤ s ^ 2 * (1 / 2) := mul_le_mul_of_nonneg_left (by linarith) (sq_nonneg s)
    linarith [sq_nonneg M]
  have hlc : lam * c ≤ 5 / 24 := by linarith [mul_le_mul_of_nonneg_left hcM hl.le]
  have hlc2 : lam * (9 / 5 + 3 / 2 * c) ≤ 1 / 2 := by linarith [mul_le_mul_of_nonneg_left hcM hl.le, mul_pos hl hM]
  -- `c` is not much smaller than `r`
  have hrc : 7 / 10 * r ≤ c := by
    refine le_of_sq_le_sq ?_ hc.le
    have a1 : r ^ 2 * (lam * v) ≤ r ^ 2 * (1 / 2) := mul_le_mul_of_nonneg_left (by linarith) (sq_nonneg r)
    have a2 : 0 ≤ lam * (s ^ 2 * z) := by
      have : 0 < z := by linarith
      positivity
    linarith [sq_nonneg r]
  -- `Q` is the end `v = 1 / lam` of the note, and `A` the other end `v = 9/5 + 2 r`
  obtain ⟨Q, hQ⟩ : ∃ Q, Q = c ^ 3 - lam * r ^ 4 / 2 - lam * (c ^ 3 * (9 / 5 + 3 / 2 * c)) := ⟨_, rfl⟩
  have hQ0 : 0 ≤ Q := by
    have a1 : (7 / 10 * r) ^ 3 ≤ c ^ 3 := pow_le_pow_left₀ (by linarith) hrc 3
    have a2 := mul_le_mul_of_nonneg_left hlc2 (by positivity : 0 ≤ c ^ 3)
    have a3 := mul_le_mul_of_nonneg_left (by linarith : lam * r ≤ 1 / 6) (by positivity : 0 ≤ r ^ 3)
    have a4 : 0 < r ^ 3 := by positivity
    rw [hQ]
    linarith
  obtain ⟨A, hA⟩ : ∃ A, A = r ^ 2 * ((2 * r - 3 * c) * (1 - lam * (9 / 5 + 2 * r))) + Q := ⟨_, rfl⟩
  have hA0 : 0 ≤ A := by
    have e : A = (c - r) ^ 2 * ((c + 2 * r) * (1 - lam * (9 / 5 + 3 * r) - 3 / 2 * (lam * c)) +
        3 / 2 * lam * (r * (2 * c + r))) := by
      rw [hA, hQ]
      ring
    rw [e]
    have : 0 ≤ 1 - lam * (9 / 5 + 3 * r) - 3 / 2 * (lam * c) := by linarith
    positivity
  have hv0 : 0 < 1 - lam * (9 / 5 + 2 * r) := by linarith
  have hv1 : 0 < 1 - lam * v := by linarith
  have H : 0 ≤ r ^ 2 * ((v - 9 / 5 - 3 * c) * (1 - lam * v)) + Q := by
    refine nonneg_of_mul_nonneg_left (b := 1 - lam * (9 / 5 + 2 * r)) ?_ hv0
    have e : (r ^ 2 * ((v - 9 / 5 - 3 * c) * (1 - lam * v)) + Q) * (1 - lam * (9 / 5 + 2 * r)) =
        (1 - lam * v) * A + lam * (v - (9 / 5 + 2 * r)) * Q +
          r ^ 2 * ((1 - lam * v) * (1 - lam * (9 / 5 + 2 * r)) * (v - (9 / 5 + 2 * r))) := by
      rw [hA]
      ring
    have hd : 0 ≤ v - (9 / 5 + 2 * r) := by linarith
    rw [e]
    positivity
  have G := mul_le_mul_of_nonneg_left (right_term hc hs hz) hl.le
  have e : r ^ 2 * v + lam * (s ^ 2 * z ^ 2 + (s ^ 2) ^ 2 / 2 - r ^ 2 * v ^ 2 - (r ^ 2) ^ 2 / 2) -
      (9 / 5 + 2 * c) * c ^ 2 = r ^ 2 * ((v - 9 / 5 - 3 * c) * (1 - lam * v)) + (c ^ 3 - lam * r ^ 4 / 2) +
        lam * (s ^ 2 * (z * (z - 9 / 5 - 3 * c)) + s ^ 4 / 2) := by
    linear_combination (-(9 / 5 + 3 * c)) * ec
  rw [hQ] at H
  linarith

/-- The velocity after the step is at most `B`, if `v ≤ B` and `9/8 * z ≤ B`. -/
theorem fast_velocity {r s v z lam B : ℝ} (hs : 0 < s) (hz : 9 / 5 + 2 * s ≤ z) (hl : 0 < lam)
    (h1 : lam * v ≤ 1) (hvB : v ≤ B) (hzB : 9 / 8 * z ≤ B) :
    r ^ 2 * v + lam * (s ^ 2 * z ^ 2 + (s ^ 2) ^ 2 / 2 - r ^ 2 * v ^ 2 - (r ^ 2) ^ 2 / 2) ≤
      B * (r ^ 2 * (1 - lam * v) + lam * (s ^ 2 * z)) := by
  have a1 : 0 ≤ r ^ 2 * (1 - lam * v) * (B - v) :=
    mul_nonneg (mul_nonneg (sq_nonneg r) (by linarith)) (by linarith)
  have a2 : 0 ≤ lam * (s ^ 2 * z) * (B - 9 / 8 * z) := by
    have : 0 ≤ B - 9 / 8 * z := by linarith
    have : 0 < z := by linarith
    positivity
  have a3 : (2 * s) ^ 2 ≤ z ^ 2 := pow_le_pow_left₀ (by linarith) (by linarith) 2
  have a4 := mul_le_mul_of_nonneg_left a3 (by positivity : 0 ≤ lam * s ^ 2 / 8)
  have a5 : 0 ≤ lam * (r ^ 2) ^ 2 := by positivity
  linarith

end OneStep
