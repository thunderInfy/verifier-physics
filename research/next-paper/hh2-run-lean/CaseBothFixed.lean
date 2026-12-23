import HalfJump
import CertShallow
import Kappa
import Mathlib.Tactic.LinearCombination

/-!
# Case 3e: both waves are fixed

This is the only case that needs `kappa2`. With `N = e + a`, `n = 2c - t`, `J = c - 2tc + t^2` the loss times `c` is
`(1 + t)(t n N + J (m1 + m2))`, where `m1 = (N + n)^2/(4 (e + c - t))` and `m2 = (N - n)^2/(4 (e - c + t))`.
Go back from `(N, e, W)` by `s ((3 - t)/2, 1, 1 + t)` until the region of the case ends: `N = n`, or `N = 2e - t`. Both
lower bounds on `W` keep their form on the way. By `(X + s b)^2/(p + s) ≤ X^2/p + s b^2`, used for `m1` and for `m2`, the
loss grows by at most `s (1 + t) K(t)/8` from the end point to `(N, e)`. At the end point it is at most `9/8 W`.
-/

namespace OneStep

/-- `(X + s b)^2/(p + s) ≤ X^2/p + s b^2` for a quarter of these numbers, without a quotient. -/
theorem quarter_le {X b p s m m' : ℝ} (hp : 0 < p) (hs : 0 ≤ s) (h : 4 * (p + s) * m = (X + s * b) ^ 2)
    (h' : 4 * p * m' = X ^ 2) : m ≤ m' + s * b ^ 2 / 4 := by
  have k : 0 ≤ 4 * m' + p * b ^ 2 - 2 * X * b := by
    refine nonneg_of_mul_nonneg_right ?_ hp
    linarith [sq_nonneg (X - p * b)]
  refine le_of_mul_le_mul_left ?_ (by linarith : 0 < 4 * (p + s))
  linarith [mul_nonneg hs k]

theorem K_eq {t c : ℝ} (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    c * K t = 4 * t * (2 * c - t) * (3 - t) + (c - 2 * t * c + t ^ 2) * (3 - t) ^ 2 := by
  have h : √((1 + t ^ 2) / 2) = c := by rw [← hcc, mul_div_cancel_left₀ _ two_ne_zero, Real.sqrt_sq hc.le]
  rw [K, h]
  field_simp
  ring

/-- The end point `N = n`, where the second wave is no longer fixed. -/
theorem end_low {t c e W m1 : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1) (hec : c ≤ e)
    (w1 : 1 + 2 * (2 * c - t) - 2 * (1 - t) * e ≤ W) (w3 : t + (1 + t) * e ≤ W)
    (j1 : 4 * (e + c - t) * m1 = (2 * c - t + (2 * c - t)) ^ 2) :
    (1 + t) * (t * (2 * c - t) * (2 * c - t) + (c - 2 * t * c + t ^ 2) * m1) ≤ 9 / 8 * (c * W) := by
  obtain ⟨t1, ct, c1, cb⟩ := shallow_facts ht hc hcc h1
  have hJ : 0 ≤ c - 2 * t * c + t ^ 2 := by nlinarith [mul_nonneg t1 c1]
  have n0 : 0 < 2 * c - t := by linarith
  have r1 : m1 ≤ 2 * c - t := by
    refine le_of_mul_le_mul_left ?_ (by linarith : 0 < 4 * (e + c - t))
    have := mul_nonneg n0.le (sub_nonneg.2 hec)
    linarith
  have r2 := mul_le_mul_of_nonneg_left r1 (mul_nonneg (by linarith : 0 ≤ 1 + t) hJ)
  have r3 : (1 + t) * (1 + 2 * (2 * c - t)) ≤ (3 - t) * W := by
    have := mul_nonneg (by linarith : 0 ≤ 1 + t) (sub_nonneg.2 w1)
    have := mul_nonneg t1 (sub_nonneg.2 w3)
    have := mul_nonneg ht.le t1
    linarith
  have r4 : (1 + t) * (2 * c - t) ≤ 9 / 8 * W := by
    refine le_of_mul_le_mul_left ?_ (by linarith : 0 < 3 - t)
    have := mul_nonneg (by linarith : 0 ≤ 1 + t) (cert_3e_low ht.le t1 c1 cb hcc)
    linarith
  have r5 := mul_le_mul_of_nonneg_left r4 hc.le
  linarith

/-- The end point `N = 2e - t`, where the first wave is no longer fixed. -/
theorem end_high {t c e W m1 m2 : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1) (hec : c ≤ e)
    (w1 : 1 + 2 * (2 * e - t) - 2 * (1 - t) * e ≤ W)
    (j1 : 4 * (e + c - t) * m1 = (2 * e - t + (2 * c - t)) ^ 2)
    (j2 : 4 * (e - c + t) * m2 = (2 * e - t - (2 * c - t)) ^ 2) :
    (1 + t) * (t * (2 * c - t) * (2 * e - t) + (c - 2 * t * c + t ^ 2) * (m1 + m2)) ≤ 9 / 8 * (c * W) := by
  obtain ⟨t1, ct, c1, cb⟩ := shallow_facts ht hc hcc h1
  have hJ : 0 ≤ c - 2 * t * c + t ^ 2 := by nlinarith [mul_nonneg t1 c1]
  have r1 : m1 ≤ e + c - t := by
    refine le_of_mul_le_mul_left ?_ (by linarith : 0 < 4 * (e + c - t))
    linarith
  have r2 : m2 ≤ e - c := by
    refine le_of_mul_le_mul_left ?_ (by linarith : 0 < 4 * (e - c + t))
    have := mul_nonneg ht.le (sub_nonneg.2 hec)
    linarith
  have r3 := mul_le_mul_of_nonneg_left (add_le_add r1 r2) (mul_nonneg (by linarith : 0 ≤ 1 + t) hJ)
  have r4 : (1 + t) * (2 * e - t) ≤ W := by linarith [sq_nonneg t]
  have r5 := mul_le_mul_of_nonneg_left r4 hc.le
  have r6 : 0 ≤ (1 + t) * (2 * e - t) := mul_nonneg (by linarith) (by linarith)
  have r7 := mul_nonneg hc.le (r6.trans r4)
  linarith

/-- **3e**: both waves are fixed. -/
theorem both_fixed {t c a e W m1 m2 : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1)
    (w1 : 1 + 2 * a + 2 * t * e ≤ W) (w3 : t + (1 + t) * e ≤ W) (hn : 2 * c - t < e + a) (ha : a < e - t)
    (j1 : 4 * (e + c - t) * m1 = (e + a + (2 * c - t)) ^ 2)
    (j2 : 4 * (e - c + t) * m2 = (e + a - (2 * c - t)) ^ 2) :
    m1 * (c * (1 - t ^ 2) + t * (1 + t) * e) + m2 * (c * (1 - t ^ 2) - t * (1 + t) * e) < kappa2 * (c * W) := by
  obtain ⟨t1, ct, c1, cb⟩ := shallow_facts ht hc hcc h1
  have hJ : 0 ≤ c - 2 * t * c + t ^ 2 := by nlinarith [mul_nonneg t1 c1]
  have hK := kappa2_attained.2 t ⟨ht.le, h1⟩
  have hk := nine_eighths_lt_kappa2
  have form : m1 * (c * (1 - t ^ 2) + t * (1 + t) * e) + m2 * (c * (1 - t ^ 2) - t * (1 + t) * e) =
      (1 + t) * (t * (2 * c - t) * (e + a) + (c - 2 * t * c + t ^ 2) * (m1 + m2)) := by
    linear_combination t * (1 + t) / 4 * j1 - t * (1 + t) / 4 * j2
  rw [form]
  -- it is enough to have an end point `e' = e - s`, `N' = e + a - s (3 - t)/2`, `W' = W - (1 + t) s`
  have enough : ∀ s m1' m2' : ℝ, 0 ≤ s → c ≤ e - s →
      4 * (e - s + c - t) * m1' = (e + a - s * ((3 - t) / 2) + (2 * c - t)) ^ 2 →
      4 * (e - s - c + t) * m2' = (e + a - s * ((3 - t) / 2) - (2 * c - t)) ^ 2 →
      (1 + t) * (t * (2 * c - t) * (e + a - s * ((3 - t) / 2)) + (c - 2 * t * c + t ^ 2) * (m1' + m2')) ≤
        9 / 8 * (c * (W - (1 + t) * s)) →
      (1 + t) * (t * (2 * c - t) * (e + a) + (c - 2 * t * c + t ^ 2) * (m1 + m2)) < kappa2 * (c * W) := by
    intro s m1' m2' hs hec k1 k2 h
    have q1 := quarter_le (m := m1) (b := (3 - t) / 2) (by linarith) hs (by linear_combination j1) k1
    have q2 := quarter_le (m := m2) (b := (3 - t) / 2) (by linarith) hs (by linear_combination j2) k2
    have r1 := mul_le_mul_of_nonneg_left (add_le_add q1 q2) (mul_nonneg (by linarith : 0 ≤ 1 + t) hJ)
    have r2 := mul_le_mul_of_nonneg_left hK (mul_nonneg (mul_nonneg hs (by linarith : 0 ≤ 1 + t)) hc.le)
    have r3 := congrArg (· * (s * (1 + t) / 8)) (K_eq hc hcc)
    simp only at r3
    have W0 : 0 < W - (1 + t) * s := by linarith [mul_pos (by linarith : 0 < 1 + t) (by linarith : 0 < e - s)]
    have r4 := mul_lt_mul_of_pos_right hk (mul_pos hc W0)
    linarith
  have b0 : 0 < (3 - t) / 2 := by linarith
  have d0 : 0 < (1 + t) / 2 := by linarith
  obtain ⟨s1, e1⟩ : ∃ s, s * ((3 - t) / 2) = e + a - (2 * c - t) := ⟨_, div_mul_cancel₀ _ b0.ne'⟩
  obtain ⟨s2, e2⟩ : ∃ s, s * ((1 + t) / 2) = 2 * e - t - (e + a) := ⟨_, div_mul_cancel₀ _ d0.ne'⟩
  have p1 : 0 ≤ s1 := (pos_of_mul_pos_left (by linarith : 0 < s1 * ((3 - t) / 2)) b0.le).le
  have p2 : 0 ≤ s2 := (pos_of_mul_pos_left (by linarith : 0 < s2 * ((1 + t) / 2)) d0.le).le
  rcases le_total s1 s2 with h | h
  · have hec : c ≤ e - s1 := by linarith [mul_le_mul_of_nonneg_right h d0.le]
    have pos : 4 * (e - s1 + c - t) ≠ 0 := by linarith
    have eN : e + a - s1 * ((3 - t) / 2) = 2 * c - t := by linarith
    refine enough s1 ((2 * c - t + (2 * c - t)) ^ 2 / (4 * (e - s1 + c - t))) 0 p1 hec ?_ ?_ ?_
    · rw [mul_div_cancel₀ _ pos, eN]
    · rw [eN]; ring
    · rw [eN, add_zero]
      exact end_low ht hc hcc h1 hec (by linarith) (by linarith) (mul_div_cancel₀ _ pos)
  · have hec : c ≤ e - s2 := by linarith [mul_le_mul_of_nonneg_right h b0.le]
    have pos : 4 * (e - s2 + c - t) ≠ 0 := by linarith
    have pos' : 4 * (e - s2 - c + t) ≠ 0 := by linarith
    have eN : e + a - s2 * ((3 - t) / 2) = 2 * (e - s2) - t := by linarith
    refine enough s2 ((2 * (e - s2) - t + (2 * c - t)) ^ 2 / (4 * (e - s2 + c - t)))
      ((2 * (e - s2) - t - (2 * c - t)) ^ 2 / (4 * (e - s2 - c + t))) p2 hec ?_ ?_ ?_
    · rw [mul_div_cancel₀ _ pos, eN]
    · rw [mul_div_cancel₀ _ pos', eN]
    · rw [eN]
      exact end_high ht hc hcc h1 hec (by linarith) (mul_div_cancel₀ _ pos) (mul_div_cancel₀ _ pos')

end OneStep
