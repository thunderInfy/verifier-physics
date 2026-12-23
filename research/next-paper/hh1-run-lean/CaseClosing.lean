import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
# One face, the two cells do not move apart

Letters of the case files, for a left cell of depth 1 and velocity `u` and a right cell of depth `t²` and velocity `v`,
with g = 1: `2c² = 1 + t²`, `e = (v - u)/(1 + t)`, `a = -(u + t v)/(1 + t)` (minus Roe's mean velocity), so that
`u = -a - t e` and `v = e - a`; and `z = t (v - u)/c`, written `z c = t (1 + t) e`.
`m1` and `m2` are half of `q - l` for the two waves. Each is the largest of four linear expressions (`Largest`).
`W` is `S - u`. It enters only through lower bounds. The claim in all cases is
`m1 (1 - t² + z) + m2 (1 - t² - z) < 3/2 W`.
-/

namespace OneStep

/-- `m` is the largest of the four numbers. -/
def Largest (m p q r s : ℝ) : Prop := (m = p ∨ m = q ∨ m = r ∨ m = s) ∧ p ≤ m ∧ q ≤ m ∧ r ≤ m ∧ s ≤ m

/-- Facts about the root `c` for `t ≤ 1`. -/
theorem root_small {t c : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1) :
    t ≤ c ∧ c ≤ 1 ∧ 1 + t ≤ 2 * c := by
  refine ⟨?_, ?_, ?_⟩ <;> nlinarith [sq_nonneg (t - 1)]

/-- Facts about the root `c` for `1 ≤ t`. -/
theorem root_large {t c : ℝ} (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : 1 ≤ t) :
    1 ≤ c ∧ c ≤ t ∧ 1 + t ≤ 2 * c ∧ t ≤ 3 / 2 * c := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> nlinarith [sq_nonneg (t - 1)]

/-- Both waves go left. -/
theorem closing_both {t e a W : ℝ} (ht : 0 < t) (h1 : t ≤ 1) (he : e ≤ 0) (ha : 0 ≤ a)
    (w0 : 1 ≤ W) (w2 : t + 2 * a + (t - 1) * e ≤ W) : 2 * a * (1 - t ^ 2) < 3 / 2 * W := by
  nlinarith [mul_nonneg ha (sq_nonneg t), mul_nonneg (sub_nonneg.2 h1) (neg_nonneg.2 he)]

/-- Wave 1 goes left, wave 2 does not. -/
theorem closing_one {t c e a W : ℝ} (ht : 0 < t) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1)
    (he : e ≤ 0) (w0 : 1 ≤ W) (w2 : t + 2 * a + (t - 1) * e ≤ W) :
    (a + c) * (1 - t ^ 2) < 3 / 2 * W := by
  have h0 : 0 ≤ 1 - t ^ 2 := by nlinarith
  have h : c * (1 - t ^ 2) ≤ 3 / 4 := by
    have h2 : c ≤ (3 + t ^ 2) / 4 := by nlinarith [sq_nonneg (c - 1)]
    nlinarith [mul_le_mul_of_nonneg_right h2 h0, sq_nonneg (t ^ 2), sq_nonneg t]
  have : a * (1 - t ^ 2) < 3 / 2 * W - 3 / 4 := by
    by_cases ha : a ≤ 0
    · nlinarith [mul_nonneg (neg_nonneg.2 ha) h0]
    · nlinarith [mul_nonneg (sub_nonneg.2 h1) (neg_nonneg.2 he), mul_nonneg (not_le.1 ha).le (sq_nonneg t)]
  linarith

/-- The claim for two cells that do not move apart. -/
theorem closing {t c z e a W m1 m2 : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2)
    (hz : z * c = t * (1 + t) * e) (he : e ≤ 0) (w0 : 1 ≤ W)
    (w2 : t + 2 * a + (t - 1) * e ≤ W)
    (h1 : Largest m1 0 (a + c) ((1 + a + t * e) / 2) ((a + e + 2 * c - t) / 2))
    (h2 : Largest m2 0 (a - c) ((a + t * e - 1) / 2) ((a + e + t - 2 * c) / 2)) :
    m1 * (1 - t ^ 2 + z) + m2 * (1 - t ^ 2 - z) < 3 / 2 * W := by
  obtain ⟨o1, p1, q1, r1, s1⟩ := h1
  obtain ⟨o2, p2, q2, r2, s2⟩ := h2
  have hte : t * e ≤ 0 := by nlinarith
  have hz0 : z ≤ 0 := by
    by_contra h
    nlinarith [mul_pos (not_le.1 h) hc, mul_nonneg ht.le (neg_nonneg.2 hte)]
  have h2c : 1 + t ≤ 2 * c := by nlinarith [sq_nonneg (t - 1)]
  have order : m2 ≤ m1 := by rcases o2 with h | h | h | h <;> linarith
  have M : m1 * (1 - t ^ 2 + z) + m2 * (1 - t ^ 2 - z) ≤ (m1 + m2) * (1 - t ^ 2) := by
    nlinarith [mul_nonneg (sub_nonneg.2 order) (neg_nonneg.2 hz0)]
  refine lt_of_le_of_lt M ?_
  rcases le_total 1 t with ht1 | ht1
  · have : 1 ≤ t ^ 2 := by nlinarith
    nlinarith [mul_nonneg (add_nonneg p1 p2) (sub_nonneg.2 this)]
  have hD : 0 ≤ 1 - t ^ 2 := by nlinarith
  obtain ⟨htc, hc1, -⟩ := root_small ht hc hcc ht1
  have one := closing_one ht hcc ht1 he w0 w2
  have two : m2 = 0 ∨ m2 = a - c := by
    rcases o2 with h | h | h | h
    · exact .inl h
    · exact .inr h
    · rcases le_total a (2 * c - 1) with k | k
      · exact .inl (by linarith)
      · exact .inr (by linarith)
    · rcases le_total a t with k | k
      · exact .inl (by linarith)
      · exact .inr (by linarith)
  have up : ∀ x, x < 3 / 2 * W → 0 ≤ x → x * (1 - t ^ 2) < 3 / 2 * W := fun x hx h0 => by
    nlinarith [mul_nonneg h0 (sq_nonneg t)]
  rcases two with h | h
  · rw [h, add_zero]
    rcases o1 with k | k | k | k
    · rw [k]; linarith
    · rw [k]; exact one
    · exact up _ (by linarith) p1
    · rcases le_total (-t) a with j | j
      · rw [show m1 = a + c by linarith]; exact one
      · exact up _ (by linarith) p1
  · have ha : 0 ≤ a := by linarith
    have both := closing_both ht ht1 he ha w0 w2
    rcases o1 with k | k | k | k
    · linarith
    · rw [k, h, show a + c + (a - c) = 2 * a by ring]; exact both
    · exact up _ (by linarith) (by linarith)
    · rw [show m1 + m2 = 2 * a by linarith]; exact both

end OneStep
