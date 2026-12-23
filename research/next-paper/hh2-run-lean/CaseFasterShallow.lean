import HalfJump
import CertShallow
import Mathlib.Tactic.LinearCombination

/-!
# Case 3 without 3e: the velocity grows and the right cell is shallower, `e > 0`, `t ≤ 1`

At most one wave is fixed. The loss is at most `9/8 W`; only 3c, where the first wave is fixed and the second runs to the
right, needs more than `W`.
-/

namespace OneStep

/-- 3b: the first wave runs to the left, the second to the right. -/
theorem faster_left {t c a e W : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1) (he : 0 < e)
    (w0 : 1 ≤ W) (w1 : 1 + 2 * a + 2 * t * e ≤ W) (w3 : t + (1 + t) * e ≤ W) (ha : e - t ≤ a) (hac : a ≤ c)
    (hn : e + a ≤ 2 * c - t) : (a + c) * (c * (1 - t ^ 2) + t * (1 + t) * e) ≤ c * W := by
  obtain ⟨t1, ct, c1, cb⟩ := shallow_facts ht hc hcc h1
  have hA : 0 ≤ c * (1 - t ^ 2) + t * (1 + t) * e :=
    add_nonneg (mul_nonneg hc.le (by nlinarith)) (by positivity)
  rcases le_total a 0 with h | h
  · have r1 := cert_3b_neg ht.le t1 cb he.le (by linarith) (sub_nonneg.2 w0) (by linarith) hcc
    have r2 := mul_nonneg (neg_nonneg.2 h) hA
    have r3 := mul_nonneg hc.le r1
    linarith
  · have r1 := cert_3b_pos ht.le t1 ct c1 cb he.le h (by linarith) (by linarith) (sub_nonneg.2 hac) hcc
    have r2 := mul_le_mul_of_nonneg_left w1 hc.le
    linarith

/-- 3d: the first wave runs to the left, the second is fixed. -/
theorem faster_left_fixed {t c a e W m2 : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1)
    (w1 : 1 + 2 * a + 2 * t * e ≤ W) (ha : e - t ≤ a)
    (h : -(e - c + t) < -a + c) (h' : -a + c < e - c + t)
    (j : 4 * (e - c + t) * m2 = (e - c + t - (-a + c)) ^ 2) :
    (a + c) * (c * (1 - t ^ 2) + t * (1 + t) * e) + m2 * (c * (1 - t ^ 2) - t * (1 + t) * e) ≤ c * W := by
  obtain ⟨t1, ct, c1, cb⟩ := shallow_facts ht hc hcc h1
  -- `p = (q + l)/2` of the second wave
  obtain ⟨p, hp⟩ : ∃ p, p = m2 + c - a := ⟨_, rfl⟩
  have j' : 4 * (e - c + t) * p = (e - a + t) ^ 2 := by rw [hp]; linear_combination j
  have pos : 0 < 4 * (e - c + t) := by linarith
  have half : p ≤ (e - a + t) / 2 := by
    refine le_of_mul_le_mul_left ?_ pos
    have := mul_nonneg (by linarith : 0 ≤ e - a + t) (by linarith : 0 ≤ e + a + t - 2 * c)
    linarith
  have hJ : 0 ≤ c - 2 * t * c + t ^ 2 := by nlinarith [mul_nonneg t1 c1]
  have r1 := mul_le_mul_of_nonneg_left half (mul_nonneg (by linarith : 0 ≤ 1 + t) hJ)
  have r2 := cert_3d (v := e - a) ht.le t1 ct c1 cb (by linarith) (by linarith) hcc
  have r3 := mul_le_mul_of_nonneg_left w1 hc.le
  have r4 := congrArg (· * (t * (1 + t) / 4)) j'
  simp only at r4
  have r5 : m2 = p - c + a := by linarith
  rw [r5]
  linarith

/-- 3c with `e < c`. -/
theorem faster_fixed_small {t c a e W : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1)
    (he : 0 < e) (w0 : 1 ≤ W) (w1 : 1 + 2 * a + 2 * t * e ≤ W) (w3 : t + (1 + t) * e ≤ W) (ha : a ≤ e - t)
    (hN : 0 ≤ e + a + (2 * c - t)) (hec : e ≤ c) :
    (e + a + (2 * c - t)) ^ 2 * (c * (1 - t ^ 2) + t * (1 + t) * e) ≤ 9 / 2 * (e + c - t) * (c * W) := by
  obtain ⟨t1, ct, c1, cb⟩ := shallow_facts ht hc hcc h1
  have hA : 0 ≤ c * (1 - t ^ 2) + t * (1 + t) * e :=
    add_nonneg (mul_nonneg hc.le (by nlinarith)) (by positivity)
  have hk : 0 < e + c - t := by linarith
  have cW : 0 < c * W := mul_pos hc (by linarith)
  rcases le_total e t with h | h
  · -- compare with `a = e - t`
    have r1 := cert_3b_neg ht.le t1 cb he.le (sub_nonneg.2 h) (sub_nonneg.2 w0) (by linarith) hcc
    have r2 : (e + a + (2 * c - t)) ^ 2 ≤ (2 * (e + c - t)) ^ 2 := pow_le_pow_left₀ hN (by linarith) 2
    have r3 := mul_le_mul_of_nonneg_right r2 hA
    have r4 := mul_nonneg (mul_nonneg hk.le hk.le) r1
    have r5 := mul_nonneg (mul_nonneg hk.le (by linarith : 0 ≤ W)) (sub_nonneg.2 h)
    have r6 := mul_nonneg hk.le cW.le
    linarith
  · -- the value at `a = 0`
    have r0 : (e + (2 * c - t)) ^ 2 ≤ (e + c - t) * (5 * c - t) := by
      have := mul_nonneg (sub_nonneg.2 h) (sub_nonneg.2 hec)
      have := mul_nonneg hc.le ct
      linarith
    have r1 := mul_le_mul_of_nonneg_right r0 hA
    rcases le_total a 0 with k | k
    · have r2 := cert_3c_zero ht.le t1 ct c1 cb (sub_nonneg.2 h) (sub_nonneg.2 hec) (sub_nonneg.2 w0) (by linarith) hcc
      have r3 : (e + a + (2 * c - t)) ^ 2 ≤ (e + (2 * c - t)) ^ 2 := pow_le_pow_left₀ hN (by linarith) 2
      have r4 := mul_le_mul_of_nonneg_right r3 hA
      have r5 := mul_nonneg hk.le r2
      linarith
    · -- between `a = 0` and `a = e - t`: the difference of the two sides is concave in `a`
      have te : 0 < t * e := mul_pos ht he
      have s0 := cert_3c_zero (W := 1 + 2 * t * e) ht.le t1 ct c1 cb (sub_nonneg.2 h) (sub_nonneg.2 hec) (by linarith)
        (by linarith [mul_nonneg t1 (by linarith : 0 ≤ 1 - e)]) hcc
      have s1 := cert_3b_pos (a := e - t) ht.le t1 ct c1 cb he.le (sub_nonneg.2 h) (by linarith) (by linarith)
        (by linarith) hcc
      have g0 : 0 ≤ 9 / 2 * (e + c - t) * (c * (1 + 2 * t * e)) -
          (e + (2 * c - t)) ^ 2 * (c * (1 - t ^ 2) + t * (1 + t) * e) := by
        linarith [mul_nonneg hk.le s0]
      have g1 : 0 ≤ 9 / 2 * (e + c - t) * (c * (1 + 2 * (e - t) + 2 * t * e)) -
          (2 * (e + c - t)) ^ 2 * (c * (1 - t ^ 2) + t * (1 + t) * e) := by
        have := mul_nonneg hk.le s1
        have := mul_nonneg (mul_nonneg hk.le hk.le) hA
        linarith
      have goal : 0 ≤ 9 / 2 * (e + c - t) * (c * (1 + 2 * a + 2 * t * e)) -
          (e + a + (2 * c - t)) ^ 2 * (c * (1 - t ^ 2) + t * (1 + t) * e) := by
        rcases h.eq_or_lt with rfl | h
        · have : a = 0 := by linarith
          subst this
          linarith
        · refine nonneg_of_mul_nonneg_right ?_ (sub_pos.2 h)
          have s2 := mul_nonneg (by linarith : 0 ≤ e - t - a) g0
          have s3 := mul_nonneg k g1
          have s4 := mul_nonneg (mul_nonneg (mul_nonneg k (by linarith : 0 ≤ e - t - a)) (sub_pos.2 h).le) hA
          linarith
      have := mul_le_mul_of_nonneg_left w1 (mul_nonneg hk.le hc.le)
      linarith

/-- 3c with `e ≥ c`. -/
theorem faster_fixed_large {t c a e W : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1)
    (w0 : 1 ≤ W) (w1 : 1 + 2 * a + 2 * t * e ≤ W) (w3 : t + (1 + t) * e ≤ W)
    (hN : 0 ≤ e + a + (2 * c - t)) (hn : e + a ≤ 2 * c - t) (hec : c ≤ e) :
    (e + a + (2 * c - t)) ^ 2 * (c * (1 - t ^ 2) + t * (1 + t) * e) ≤ 9 / 2 * (e + c - t) * (c * W) := by
  obtain ⟨t1, ct, c1, cb⟩ := shallow_facts ht hc hcc h1
  obtain ⟨n, n0⟩ : ∃ n, n = 2 * c - t := ⟨_, rfl⟩
  obtain ⟨N, N0⟩ : ∃ N, N = e + a := ⟨_, rfl⟩
  have npos : 0 < n := by linarith
  have hk : 0 < e + c - t := by linarith
  have hJ : 0 ≤ c - 2 * t * c + t ^ 2 := by nlinarith [mul_nonneg t1 c1]
  have r1 : n * (c * (1 - t ^ 2) + t * (1 + t) * e) ≤ (1 + t) * (c * (e + c - t)) := by
    have := mul_nonneg (mul_nonneg (by linarith : 0 ≤ 1 + t) hJ) (sub_nonneg.2 hec)
    rw [n0]
    linarith
  have r2 : (1 + t) * (N + n) ^ 2 ≤ 9 / 2 * n * W := by
    rcases le_total N 0 with h | h
    · have s1 := cert_3c_neg ht.le t1 cb hcc
      have s2 : (N + n) ^ 2 ≤ n ^ 2 := pow_le_pow_left₀ (by linarith) (by linarith) 2
      have s3 := mul_le_mul_of_nonneg_left s2 (by linarith : 0 ≤ 1 + t)
      have s4 := mul_nonneg npos.le s1
      have s5 := mul_nonneg npos.le (sub_nonneg.2 w0)
      rw [← n0] at s4
      linarith
    · have s1 := cert_3c_pos ht.le t1 ct c1 cb h (by linarith) hcc
      have s2 : (1 + t) * (1 + 2 * N) ≤ (3 - t) * W := by
        have := mul_nonneg (by linarith : 0 ≤ 1 + t) (sub_nonneg.2 w1)
        have := mul_nonneg t1 (sub_nonneg.2 w3)
        have := mul_nonneg ht.le t1
        rw [N0]
        linarith
      refine le_of_mul_le_mul_left ?_ (by linarith : 0 < 3 - t)
      have s3 := mul_le_mul_of_nonneg_left s2 (by linarith : 0 ≤ 9 / 2 * n)
      have s4 := mul_nonneg (by linarith : 0 ≤ 1 + t) s1
      rw [show N + 2 * c - t = N + n by linarith, ← n0] at s4
      linarith
  rw [← n0, ← N0]
  refine le_of_mul_le_mul_left ?_ npos
  have s1 := mul_le_mul_of_nonneg_left r1 (sq_nonneg (N + n))
  have s2 := mul_le_mul_of_nonneg_right r2 (mul_pos hc hk).le
  linarith

end OneStep
