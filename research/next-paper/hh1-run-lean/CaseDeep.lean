import CaseClosing
import Mathlib.Tactic.LinearCombination

/-!
# One face, the cells move apart and the right one is not less deep: `e > 0`, `1 ≤ t`

The letters are those of `CaseClosing.lean`.
-/

namespace OneStep

/-- Wave 1 is fixed. -/
theorem deep_fixed {t c z e a W m2 : ℝ} (ht1 : 1 ≤ t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2)
    (hz : z * c = t * (1 + t) * e) (he : 0 < e) (hz0 : 0 ≤ z) (p2 : 0 ≤ m2) (r2 : (a + t * e - 1) / 2 ≤ m2)
    (p1 : 0 ≤ (1 + a + t * e) / 2) (w3 : t + (1 + t) * e ≤ W) :
    (1 + a + t * e) / 2 * (1 - t ^ 2 + z) + m2 * (1 - t ^ 2 - z) < 3 / 2 * W := by
  obtain ⟨-, -, -, h3⟩ := root_large hc hcc ht1
  have hzy : z ≤ 3 / 2 * ((1 + t) * e) := by
    refine le_of_mul_le_mul_right ?_ hc
    rw [hz]
    nlinarith [mul_nonneg (by positivity : 0 ≤ (1 + t) * e) (sub_nonneg.2 h3)]
  have hD : 1 - t ^ 2 ≤ 0 := by nlinarith
  nlinarith [mul_nonneg (add_nonneg p1 p2) (neg_nonneg.2 hD),
    mul_nonneg (by linarith : 0 ≤ 1 - ((1 + a + t * e) / 2 - m2)) hz0]

/-- Wave 1 goes left and Roe's mean velocity is not negative. -/
theorem deep_left_pos {t c z e a W : ℝ} (ht1 : 1 ≤ t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2)
    (hz : z * c = t * (1 + t) * e) (he : 0 < e) (ha : a ≤ 0) (hac : 0 ≤ a + c) (hE : t * e ≤ a + 2 * c - 1)
    (w0 : 1 ≤ W) (w3 : t + (1 + t) * e ≤ W) :
    (a + c) * (1 - t ^ 2 + z) < 3 / 2 * W := by
  obtain ⟨hc1, hct, h2c, h3⟩ := root_large hc hcc ht1
  rcases le_total (1 - t ^ 2 + z) 0 with h | h
  · nlinarith [mul_nonneg hac (neg_nonneg.2 h)]
  have h1 : (a + c) * (1 - t ^ 2 + z) ≤ c * (1 - t ^ 2 + z) := mul_le_mul_of_nonneg_right (by linarith) h
  have e1 : c * (1 - t ^ 2 + z) = (1 + t) * (t * e - c * (t - 1)) := by linear_combination hz
  have key : t * e - c * (t - 1) < 3 / 2 * e + 3 / 4 := by
    rcases le_total t (3 / 2) with h4 | h4
    · nlinarith [mul_nonneg (sub_nonneg.2 h4) he.le, mul_nonneg hc.le (sub_nonneg.2 ht1)]
    · -- multiply by `t` and use `t e ≤ 2 c - 1`
      have h5 : t * e ≤ 2 * c - 1 := by linarith
      have h6 := mul_le_mul_of_nonneg_left h5 (sub_nonneg.2 h4)
      refine lt_of_mul_lt_mul_left ?_ (by linarith : 0 ≤ t)
      nlinarith [mul_nonneg hc.le (sq_nonneg (t - 3 / 2)), mul_nonneg hc.le (sub_nonneg.2 h4)]
  have h7 := mul_lt_mul_of_pos_left key (by linarith : 0 < 1 + t)
  nlinarith

/-- The quadratic in `v` behind the next lemma, by completing the square. -/
theorem deep_square {t : ℝ} (ht1 : 1 ≤ t) (v : ℝ) :
    0 < (1 + t) * (v - t) ^ 2 + (3 * t - 1) * (v - t) + 2 * t * (t - 1) + 3 := by
  have h : 0 < 8 * t ^ 3 - 9 * t ^ 2 + 10 * t + 11 := by
    linarith [mul_nonneg (by linarith : 0 ≤ t) (sq_nonneg (t - 1)), sq_nonneg t]
  refine pos_of_mul_pos_right (a := 4 * (1 + t)) ?_ (by linarith)
  linarith [sq_nonneg (2 * (1 + t) * (v - t) + 3 * t - 1)]

/-- Wave 1 goes left and Roe's mean velocity is negative. -/
theorem deep_left_neg {t c z e a W m2 : ℝ} (ht1 : 1 ≤ t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2)
    (hz : z * c = t * (1 + t) * e) (he : 0 < e) (ha : 0 ≤ a) (hB : 1 - t ^ 2 - z ≤ 0)
    (q2 : a - c ≤ m2) (s2 : (a + e + t - 2 * c) / 2 ≤ m2) (w1 : 1 + 2 * a + 2 * t * e ≤ W) :
    (a + c) * (1 - t ^ 2 + z) + m2 * (1 - t ^ 2 - z) < 3 / 2 * W := by
  obtain ⟨hc1, hct, h2c, h3⟩ := root_large hc hcc ht1
  have hte : 0 < t * e := by positivity
  rcases le_total e a with h | h
  · -- the right cell moves left
    have h1 := mul_le_mul_of_nonpos_right q2 hB
    have e1 : (a + c) * (1 - t ^ 2 + z) + (a - c) * (1 - t ^ 2 - z) =
        2 * a + 2 * t * e - 2 * t ^ 2 * (a - e) := by linear_combination 2 * hz
    nlinarith [mul_nonneg (sq_nonneg t) (sub_nonneg.2 h)]
  · have h1 := mul_le_mul_of_nonpos_right s2 hB
    obtain ⟨v, hv⟩ : ∃ v, v = e - a := ⟨_, rfl⟩
    have v0 : 0 ≤ v := by linarith
    have e1 : (a + c) * (1 - t ^ 2 + z) + (a + e + t - 2 * c) / 2 * (1 - t ^ 2 - z) =
        2 * a + 2 * t * e + 2 * t ^ 2 * v - (v + t) / 2 * (z - (1 - t ^ 2)) := by
      rw [hv]
      linear_combination 2 * hz
    have hzv : (1 + t) * v ≤ z := by
      refine le_of_mul_le_mul_right ?_ hc
      rw [hz]
      have h4 : v * c ≤ e * t := mul_le_mul (by linarith) hct hc.le he.le
      nlinarith [mul_le_mul_of_nonneg_left h4 (by linarith : 0 ≤ 1 + t)]
    have h5 := mul_le_mul_of_nonneg_left hzv (by linarith : 0 ≤ (v + t) / 2)
    have h6 : 2 * t ^ 2 * v - (v + t) / 2 * ((1 + t) * v - (1 - t ^ 2)) < 3 / 2 := by
      linarith [deep_square ht1 v]
    linarith

/-- The claim for `e > 0` and `1 ≤ t`. -/
theorem deep {t c z e a W m1 m2 : ℝ} (ht1 : 1 ≤ t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2)
    (hz : z * c = t * (1 + t) * e) (he : 0 < e)
    (w0 : 1 ≤ W) (w1 : 1 + 2 * a + 2 * t * e ≤ W) (w3 : t + (1 + t) * e ≤ W)
    (h1 : Largest m1 0 (a + c) ((1 + a + t * e) / 2) ((a + e + 2 * c - t) / 2))
    (h2 : Largest m2 0 (a - c) ((a + t * e - 1) / 2) ((a + e + t - 2 * c) / 2)) :
    m1 * (1 - t ^ 2 + z) + m2 * (1 - t ^ 2 - z) < 3 / 2 * W := by
  obtain ⟨o1, p1, q1, r1, s1⟩ := h1
  obtain ⟨-, p2, q2, r2, s2⟩ := h2
  obtain ⟨hc1, hct, h2c, -⟩ := root_large hc hcc ht1
  have hy : 0 < t * (1 + t) * e := by positivity
  have hz0 : 0 ≤ z := by
    by_contra h
    nlinarith [mul_pos (neg_pos.2 (not_le.1 h)) hc]
  have hB : 1 - t ^ 2 - z ≤ 0 := by nlinarith
  have hm2 : m2 * (1 - t ^ 2 - z) ≤ 0 := mul_nonpos_of_nonneg_of_nonpos p2 hB
  -- the right cell never decides the size of the fix of wave 1
  have o1' : m1 = 0 ∨ m1 = a + c ∨ m1 = (1 + a + t * e) / 2 := by
    rcases o1 with h | h | h | h
    · exact .inl h
    · exact .inr (.inl h)
    · exact .inr (.inr h)
    · rcases le_total e (t - c) with k | k
      · rcases le_total (a + c) 0 with j | j
        · exact .inl (by linarith)
        · exact .inr (.inl (by linarith))
      · refine .inr (.inr ?_)
        nlinarith [mul_le_mul_of_nonneg_left k (sub_nonneg.2 ht1), mul_nonneg hc.le (sub_nonneg.2 h2c)]
  rcases o1' with h | h | h
  · rw [h, zero_mul]
    linarith
  · rw [h]
    rcases le_total a 0 with ha | ha
    · have := deep_left_pos ht1 hc hcc hz he ha (by linarith) (by linarith) w0 w3
      linarith
    · exact deep_left_neg ht1 hc hcc hz he ha hB q2 s2 w1
  · rw [h]
    exact deep_fixed ht1 hc hcc hz he hz0 p2 r2 (by linarith) w3

end OneStep
