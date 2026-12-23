import CaseClosing
import Mathlib.Tactic.LinearCombination

/-!
# One face, the cells move apart and the right one is not deeper: `e > 0`, `t ≤ 1`

The letters are those of `CaseClosing.lean`. One lemma for each pair of ways the two waves can go.
-/

namespace OneStep

/-- Both waves go left. -/
theorem shallow_left_left {t c z e a W : ℝ} (ht : 0 < t) (hz : z * c = t * (1 + t) * e)
    (h : e + t ≤ a) (w1 : 1 + 2 * a + 2 * t * e ≤ W) (w0 : 1 ≤ W) :
    (a + c) * (1 - t ^ 2 + z) + (a - c) * (1 - t ^ 2 - z) < 3 / 2 * W := by
  have e1 : (a + c) * (1 - t ^ 2 + z) + (a - c) * (1 - t ^ 2 - z) = 2 * a + 2 * t * e - 2 * t ^ 2 * (a - e) := by
    linear_combination 2 * hz
  rw [e1]
  nlinarith [mul_nonneg (sq_nonneg t) (by linarith : 0 ≤ a - e)]

/-- Wave 1 goes left, wave 2 goes right. -/
theorem shallow_left_right {t c z e a W : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1)
    (hz : z * c = t * (1 + t) * e) (he : 0 < e) (hN : a + e ≤ 2 * c - t)
    (w0 : 1 ≤ W) (w1 : 1 + 2 * a + 2 * t * e ≤ W) (w3 : t + (1 + t) * e ≤ W) :
    (a + c) * (1 - t ^ 2 + z) < 3 / 2 * W := by
  obtain ⟨-, hc1, h2c⟩ := root_small ht hc hcc h1
  have hD : 0 ≤ 1 - t ^ 2 := by nlinarith
  have hcD : c * (1 - t ^ 2) ≤ 1 - t ^ 2 := by nlinarith
  have hte := mul_pos ht he
  have hz0 : 0 < z := by
    by_contra h
    nlinarith [mul_nonneg (sub_nonneg.2 (not_lt.1 h)) hc.le, mul_pos hte ht]
  have e1 : (a + c) * (1 - t ^ 2 + z) = a * (1 - t ^ 2) + c * (1 - t ^ 2) + a * z + t * (1 + t) * e := by
    linear_combination hz
  rw [e1]
  rcases le_total a 0 with ha | ha
  · have h2 : a * (1 - t ^ 2) ≤ 0 := mul_nonpos_of_nonpos_of_nonneg ha hD
    have h3 : a * z ≤ 0 := mul_nonpos_of_nonpos_of_nonneg ha hz0.le
    have h4 : t * (1 + t) * e ≤ t * (W - t) := by nlinarith
    nlinarith [sq_nonneg (2 * t - 1), mul_nonneg (sub_nonneg.2 h1) (sub_nonneg.2 w0)]
  · -- `a z ≤ (1 + t²) a`
    have h2 : z ≤ 2 * t * e := by
      refine le_of_mul_le_mul_right ?_ hc
      rw [hz]
      nlinarith [mul_nonneg hte.le (sub_nonneg.2 h2c)]
    have h3 : z ≤ 1 + t ^ 2 := by nlinarith [sq_nonneg (c - t), mul_nonneg ht.le ha]
    have h4 := mul_le_mul_of_nonneg_left h3 ha
    nlinarith [mul_nonneg hte.le (sub_nonneg.2 h1)]

/-- The polynomial in `t` behind the next lemma. Its largest value is about 1.4872. -/
theorem quartic {t : ℝ} (ht : 0 < t) (h1 : t ≤ 1) :
    (1 - t ^ 2) * (5 / 7 + 7 / 10 * (1 + t ^ 2) - t) + (2 * t - t ^ 2) * (1 - t) < 3 / 2 := by
  have h0 := ht.le
  have h2 := sub_nonneg.2 h1
  nlinarith [sq_nonneg (t - 3 / 20), mul_nonneg h0 (sq_nonneg (t - 3 / 20)), mul_nonneg h0 h2,
    mul_nonneg (mul_nonneg h0 h2) (sq_nonneg (t - 3 / 20)), sq_nonneg (t ^ 2)]

/-- Wave 1 is fixed, wave 2 goes right. -/
theorem shallow_fixed_right {t c z e a W : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1)
    (hz : z * c = t * (1 + t) * e) (he : 0 < e) (hN : a + e ≤ 2 * c - t)
    (w0 : 1 ≤ W) (w3 : t + (1 + t) * e ≤ W) :
    (a + e + 2 * c - t) / 2 * (1 - t ^ 2 + z) < 3 / 2 * W := by
  obtain ⟨htc, hc1, h2c⟩ := root_small ht hc hcc h1
  have hD : 0 ≤ 1 - t ^ 2 := by nlinarith
  have hy : 0 < t * ((1 + t) * e) := by positivity
  have hzy : t * ((1 + t) * e) ≤ z := by
    refine le_of_mul_le_mul_right ?_ hc
    rw [hz]
    nlinarith [mul_nonneg hy.le (sub_nonneg.2 hc1)]
  have h2 : (a + e + 2 * c - t) / 2 * (1 - t ^ 2 + z) ≤ (2 * c - t) * (1 - t ^ 2 + z) :=
    mul_le_mul_of_nonneg_right (by linarith) (by linarith)
  have e1 : (2 * c - t) * (1 - t ^ 2 + z) = (1 - t ^ 2) * (2 * c - t) + 2 * t * ((1 + t) * e) - t * z := by
    linear_combination 2 * hz
  have h3 := mul_le_mul_of_nonneg_left hzy ht.le
  have h4 : 2 * c ≤ 5 / 7 + 7 / 10 * (1 + t ^ 2) := by nlinarith [sq_nonneg (c - 5 / 7)]
  have h5 := mul_le_mul_of_nonneg_left h4 hD
  have h6 : (2 * t - t ^ 2) * ((1 + t) * e) ≤ (2 * t - t ^ 2) * (W - t) :=
    mul_le_mul_of_nonneg_left (by linarith) (by nlinarith)
  have h7 : (2 * t - t ^ 2) * (W - 1) ≤ 1 * (W - 1) :=
    mul_le_mul_of_nonneg_right (by nlinarith [sq_nonneg (t - 1)]) (by linarith)
  nlinarith [quartic ht h1]

/-- Wave 1 goes left, wave 2 is fixed. -/
theorem shallow_left_fixed {t c z e a W : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1)
    (hz : z * c = t * (1 + t) * e) (he : 0 < e) (h2 : e ≤ a + t) (h3 : a ≤ e + t) (hN : 2 * c - t ≤ a + e)
    (w0 : 1 ≤ W) (w1 : 1 + 2 * a + 2 * t * e ≤ W) :
    (a + c) * (1 - t ^ 2 + z) + (a + e + t - 2 * c) / 2 * (1 - t ^ 2 - z) < 3 / 2 * W := by
  obtain ⟨htc, hc1, -⟩ := root_small ht hc hcc h1
  -- `s = v + t` lies between 0 and `2 t`
  obtain ⟨s, hs⟩ : ∃ s, s = e - a + t := ⟨_, rfl⟩
  have s0 : 0 ≤ s := by linarith
  have s1 : s ≤ 2 * t := by linarith
  have hzy : t * (1 + t) * (s / 2) ≤ z := by
    refine le_of_mul_le_mul_right ?_ hc
    rw [hz]
    have : s / 2 * c ≤ e := by nlinarith
    nlinarith [mul_le_mul_of_nonneg_left this (by positivity : 0 ≤ t * (1 + t))]
  have e1 : (a + c) * (1 - t ^ 2 + z) + (a + e + t - 2 * c) / 2 * (1 - t ^ 2 - z) =
      2 * a + 2 * t * e + 2 * t ^ 2 * (s - t) + s / 2 * (1 - t ^ 2) - s / 2 * z := by
    rw [hs]
    linear_combination 2 * hz
  have h4 := mul_le_mul_of_nonneg_left hzy (by linarith : 0 ≤ s / 2)
  have h5 : 2 * t ^ 2 * (s - t) + s / 2 * (1 - t ^ 2) - s / 2 * (t * (1 + t) * (s / 2)) < 3 / 2 := by
    nlinarith [mul_nonneg s0 (sub_nonneg.2 s1), mul_pos ht ht, sq_nonneg (s - 2 * t),
      mul_nonneg (mul_nonneg ht.le s0) (sub_nonneg.2 s1), mul_nonneg (sub_nonneg.2 h1) (sub_nonneg.2 s1),
      mul_nonneg (mul_nonneg (mul_nonneg ht.le ht.le) s0) (sub_nonneg.2 s1), sq_nonneg (t - 1), sq_nonneg (t ^ 2)]
  rw [e1]
  linarith

/-- Both waves are fixed. This is the case that decides the constant 3/2. -/
theorem shallow_fixed_fixed {t c z e a W : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1)
    (hz : z * c = t * (1 + t) * e) (he : 0 < e)
    (w0 : 1 ≤ W) (w1 : 1 + 2 * a + 2 * t * e ≤ W) (w3 : t + (1 + t) * e ≤ W) :
    (a + e + 2 * c - t) / 2 * (1 - t ^ 2 + z) + (a + e + t - 2 * c) / 2 * (1 - t ^ 2 - z) < 3 / 2 * W := by
  obtain ⟨-, hc1, -⟩ := root_small ht hc hcc h1
  have hD : 0 ≤ 1 - t ^ 2 := by nlinarith
  have hy : 0 < t * ((1 + t) * e) := by positivity
  have hzy : t * ((1 + t) * e) ≤ z := by
    refine le_of_mul_le_mul_right ?_ hc
    rw [hz]
    nlinarith [mul_nonneg hy.le (sub_nonneg.2 hc1)]
  have e1 : (a + e + 2 * c - t) / 2 * (1 - t ^ 2 + z) + (a + e + t - 2 * c) / 2 * (1 - t ^ 2 - z) =
      (a + t * e) * (1 - t ^ 2) + (1 - t) ^ 2 * ((1 + t) * e) + 2 * t * ((1 + t) * e) - t * z := by
    linear_combination 2 * hz
  have h2 := mul_le_mul_of_nonneg_left hzy ht.le
  have h3 : (a + t * e) * (1 - t ^ 2) ≤ (W - 1) / 2 * (1 - t ^ 2) := mul_le_mul_of_nonneg_right (by linarith) hD
  have h4 : (W - 1) / 2 * (1 - t ^ 2) ≤ (W - 1) / 2 := by nlinarith [mul_nonneg (sub_nonneg.2 w0) (sq_nonneg t)]
  rw [e1]
  nlinarith

/-- The claim for `e > 0` and `t ≤ 1`. -/
theorem shallow {t c z e a W m1 m2 : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (ht1 : t ≤ 1)
    (hz : z * c = t * (1 + t) * e) (he : 0 < e)
    (w0 : 1 ≤ W) (w1 : 1 + 2 * a + 2 * t * e ≤ W) (w3 : t + (1 + t) * e ≤ W)
    (h1 : Largest m1 0 (a + c) ((1 + a + t * e) / 2) ((a + e + 2 * c - t) / 2))
    (h2 : Largest m2 0 (a - c) ((a + t * e - 1) / 2) ((a + e + t - 2 * c) / 2)) :
    m1 * (1 - t ^ 2 + z) + m2 * (1 - t ^ 2 - z) < 3 / 2 * W := by
  obtain ⟨o1, p1, q1, r1, s1⟩ := h1
  obtain ⟨o2, p2, q2, r2, s2⟩ := h2
  obtain ⟨htc, hc1, h2c⟩ := root_small ht hc hcc ht1
  -- the left cell never decides the size of the fix
  have k1 : 0 ≤ e * (1 - t) := mul_nonneg he.le (sub_nonneg.2 ht1)
  have o1' : m1 = 0 ∨ m1 = a + c ∨ m1 = (a + e + 2 * c - t) / 2 := by
    rcases o1 with h | h | h | h
    · exact .inl h
    · exact .inr (.inl h)
    · exact .inr (.inr (by linarith))
    · exact .inr (.inr h)
  have o2' : m2 = 0 ∨ m2 = a - c ∨ m2 = (a + e + t - 2 * c) / 2 := by
    rcases o2 with h | h | h | h
    · exact .inl h
    · exact .inr (.inl h)
    · rcases le_total (t * e) (1 - c) with k | k
      · rcases le_total (a - c) 0 with j | j
        · exact .inl (by linarith)
        · exact .inr (.inl (by linarith))
      · have : 2 * c - 1 - t ≤ e * (1 - t) := by
          refine le_of_mul_le_mul_left ?_ ht
          nlinarith [mul_le_mul_of_nonneg_right k (sub_nonneg.2 ht1), mul_nonneg hc.le (sub_nonneg.2 h2c)]
        exact .inr (.inr (by linarith))
    · exact .inr (.inr h)
  rcases o1' with h | h | h
  · have : m2 = 0 := by rcases o2' with k | k | k <;> linarith
    rw [h, this]
    linarith
  · rcases o2' with k | k | k
    · rw [h, k, zero_mul, add_zero]
      exact shallow_left_right ht hc hcc ht1 hz he (by linarith) w0 w1 w3
    · rw [h, k]
      exact shallow_left_left ht hz (by linarith) w1 w0
    · rw [h, k]
      exact shallow_left_fixed ht hc hcc ht1 hz he (by linarith) (by linarith) (by linarith) w0 w1
  · rcases o2' with k | k | k
    · rw [h, k, zero_mul, add_zero]
      exact shallow_fixed_right ht hc hcc ht1 hz he (by linarith) w0 w3
    · linarith       -- not possible: it needs `e + t ≤ a` and `a + t ≤ e`
    · rw [h, k]
      exact shallow_fixed_fixed ht hc hcc ht1 hz he w0 w1 w3

end OneStep
