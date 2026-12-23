import HalfJump
import CertDeep
import Mathlib.Tactic.LinearCombination

/-!
# Case 2: the velocity grows across the face and the right cell is at least as deep, `e > 0`, `t ≥ 1`

The loss is at most `W`.
-/

namespace OneStep

/-- The first wave runs to the left. -/
theorem faster_deep_left {t c a e W m2 : ℝ} (ht : 1 ≤ t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (he : 0 < e)
    (w0 : 1 ≤ W) (w1 : 1 + 2 * a + 2 * t * e ≤ W) (m0 : 0 ≤ a + c) (h : 0 ≤ a - t * e - 1 + 2 * c)
    (x2 : Half m2 (-a + c) (t * e + c - 1)) :
    (a + c) * (c * (1 - t ^ 2) + t * (1 + t) * e) + m2 * (c * (1 - t ^ 2) - t * (1 + t) * e) ≤ c * W := by
  obtain ⟨t1, tc, c1, cb⟩ := deep_facts hc hcc ht
  have t0 : 0 < t := by linarith
  have te : 0 < t * e := mul_pos t0 he
  have d0 : 0 ≤ t * e + c - 1 := by linarith
  have p2 := x2.nonneg d0
  have q2 := x2.neg_le d0
  have b1 : 0 ≤ c * (t ^ 2 - 1) := mul_nonneg hc.le (by nlinarith)
  have b2 : 0 ≤ (1 + t) * (t * e) := by positivity
  have b0 : 0 ≤ (1 + t) * (c * (t - 1) + t * e) := by linarith
  rcases le_total a 0 with ha | ha
  · have := cert_2a_neg t1 tc cb (neg_nonneg.2 ha) m0 h (sub_nonneg.2 w0) (by linarith) hcc
    have := mul_nonneg p2 b0
    linarith
  · -- twice the flux is at most 1
    have flux : 2 * c * t ^ 2 * (e - a) - (m2 + c - a) * ((1 + t) * (c * (t - 1) + t * e)) ≤ c := by
      rcases le_total e a with hv | hv
      · have r1 := mul_nonneg (by linarith : 0 ≤ m2 + c - a) b0
        have r2 := mul_nonneg (by positivity : 0 ≤ 2 * c * t ^ 2) (sub_nonneg.2 hv)
        linarith
      · rcases le_or_gt (t * e) (2 * c - 1) with hq | hq
        · have r1 := cert_2a_pos t1 tc c1 cb ha (sub_nonneg.2 hq) hcc
          have r2 := mul_nonneg p2 b0
          linarith
        · rcases x2 with ⟨k, _⟩ | ⟨k, _⟩ | ⟨k, k', j⟩
          · have := mul_nonneg t1 he.le
            linarith
          · linarith
          · have r0 : 0 ≤ t * (e - a) := mul_nonneg t0.le (sub_nonneg.2 hv)
            have r1 := cert_2a_fixed (q := t * e - (2 * c - 1)) (r := a - (t * e - (2 * c - 1))) t1 tc c1 cb
              (by linarith) (by linarith) (by linarith) hcc
            have dp : 0 < 4 * (t * e + c - 1) := by linarith
            have j' : 4 * (t * e + c - 1) * (m2 + c - a) = (t * e + 2 * c - 1 - a) ^ 2 := by linear_combination j
            refine le_of_mul_le_mul_left ?_ dp
            have r2 := congrArg (· * ((1 + t) * (c * (t - 1) + t * e))) j'
            simp only at r2
            linarith
    have := mul_le_mul_of_nonneg_left w1 hc.le
    linarith

/-- The first wave is fixed. -/
theorem faster_deep_fixed {t c a e W m1 m2 : ℝ} (ht : 1 ≤ t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (he : 0 < e)
    (w0 : 1 ≤ W) (w1 : 1 + 2 * a + 2 * t * e ≤ W) (h : -(t * e + 1 - c) < -a - c) (h' : -a - c < t * e + 1 - c)
    (j1 : 4 * (t * e + 1 - c) * m1 = (t * e + 1 - c - (-a - c)) ^ 2) (x2 : Half m2 (-a + c) (t * e + c - 1)) :
    m1 * (c * (1 - t ^ 2) + t * (1 + t) * e) + m2 * (c * (1 - t ^ 2) - t * (1 + t) * e) ≤ c * W := by
  obtain ⟨t1, tc, c1, cb⟩ := deep_facts hc hcc ht
  have te : 0 < t * e := mul_pos (by linarith) he
  have gap := cert_2_gap t1 c1 cb hcc
  have p1 : 0 ≤ m1 := Half.nonneg (.inr (.inr ⟨h, h', j1⟩)) (by linarith)
  have p2 := x2.nonneg (by linarith)
  have s1 := mul_nonneg (mul_nonneg p1 gap) (by linarith : 0 ≤ 1 + t)
  have s2 := mul_nonneg (mul_nonneg p2 gap) (by linarith : 0 ≤ 1 + t)
  obtain ⟨P, hP⟩ : ∃ P, P = a + t * e := ⟨_, rfl⟩
  have bound : m1 * (c * (1 - t ^ 2) + t * (1 + t) * e) + m2 * (c * (1 - t ^ 2) - t * (1 + t) * e) ≤
      (1 + t) * (m1 * (t * e + 1 - c) - m2 * (t * e + c - 1)) := by linarith
  have j1' : m1 * (t * e + 1 - c) = (1 + P) ^ 2 / 4 := by rw [hP]; linear_combination j1 / 4
  have w1' : 1 + 2 * P ≤ W := by linarith
  have cw0 := mul_le_mul_of_nonneg_left w0 hc.le
  have cw1 := mul_le_mul_of_nonneg_left w1' hc.le
  refine bound.trans ?_
  rw [j1']
  rcases x2 with ⟨k, _⟩ | ⟨k, rfl⟩ | ⟨k, k', j⟩
  · linarith
  · have P1 : P ≤ 1 := by linarith
    have P0 : -1 < P := by linarith
    have r1 := mul_nonneg cb (sq_nonneg (1 + P))
    rcases le_total P 0 with hp | hp
    · have := mul_nonneg hc.le (mul_nonneg (neg_nonneg.2 hp) (by linarith : 0 ≤ 2 + P))
      linarith
    · have := mul_nonneg hc.le (mul_nonneg hp (sub_nonneg.2 P1))
      have := mul_nonneg hc.le hp
      linarith
  · have j' : m2 * (t * e + c - 1) = (P - 1) ^ 2 / 4 := by rw [hP]; linear_combination j / 4
    rw [j']
    rcases le_total P 0 with hp | hp
    · have := mul_nonneg (by linarith : 0 ≤ 1 + t) (neg_nonneg.2 hp)
      linarith
    · have := mul_nonneg cb hp
      linarith

theorem faster_deep {t c a e W m1 m2 d1 d2 : ℝ} (ht : 1 ≤ t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (he : 0 < e)
    (w0 : 1 ≤ W) (w1 : 1 + 2 * a + 2 * t * e ≤ W) (g1 : Gap d1 (t * e + 1 - c) (e + c - t))
    (x1 : Half m1 (-a - c) d1) (g2 : Gap d2 (t * e + c - 1) (e - c + t)) (x2 : Half m2 (-a + c) d2) :
    m1 * (c * (1 - t ^ 2) + t * (1 + t) * e) + m2 * (c * (1 - t ^ 2) - t * (1 + t) * e) ≤ c * W := by
  obtain ⟨t1, tc, c1, cb⟩ := deep_facts hc hcc ht
  have te : 0 < t * e := mul_pos (by linarith) he
  have te' := mul_nonneg t1 he.le
  have z2 : d2 = t * e + c - 1 := by
    rcases g2.2.2.2 with r | r | r
    · linarith [g2.2.1]
    · exact r
    · linarith [g2.2.1]
  have z1 : d1 = 0 ∨ d1 = t * e + 1 - c := by
    rcases g1.2.2.2 with r | r | r
    · exact .inl r
    · exact .inr r
    · rcases le_total (e + c - t) 0 with k | k
      · exact .inl (by linarith [g1.1])
      · have := mul_nonneg t1 k
        have := mul_nonneg hc.le cb
        exact .inr (by linarith [g1.2.1])
  subst z2
  rcases x1 with ⟨k, rfl⟩ | ⟨k, rfl⟩ | ⟨k, k', j⟩
  · have := faster_deep_left ht hc hcc he w0 w1 (by linarith [g1.1]) (by linarith [g1.2.1]) x2
    linarith
  · have p2 := x2.nonneg g2.1
    have b1 : 0 ≤ c * (t ^ 2 - 1) := mul_nonneg hc.le (by nlinarith)
    have b2 : 0 ≤ (1 + t) * (t * e) := mul_nonneg (by linarith) te.le
    have := mul_nonneg p2 (by linarith : 0 ≤ c * (t ^ 2 - 1) + (1 + t) * (t * e))
    have : 0 < c * W := mul_pos hc (by linarith)
    linarith
  · rcases z1 with rfl | rfl
    · linarith
    · exact faster_deep_fixed ht hc hcc he w0 w1 k k' j x2

end OneStep
