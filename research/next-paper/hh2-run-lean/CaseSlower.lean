import HalfJump
import CertClosing

/-!
# Case 1: the velocity does not grow across the face, `e ≤ 0`

The letters are those of `loss_scaled` in SchemeFace.lean: the left cell has depth 1, the right cell `t^2`, `W = S - u`.
Here the loss is at most `W`, not only `9/8 W`.
-/

namespace OneStep

/-- The right cell is at least as deep. -/
theorem slower_deep {t c a e W m1 m2 d1 d2 : ℝ} (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : 1 ≤ t) (he : e ≤ 0)
    (w0 : 1 ≤ W) (g1 : Gap d1 (t * e + 1 - c) (e + c - t)) (x1 : Half m1 (-a - c) d1)
    (g2 : Gap d2 (t * e + c - 1) (e - c + t)) (x2 : Half m2 (-a + c) d2) :
    m1 * (c * (1 - t ^ 2) + t * (1 + t) * e) + m2 * (c * (1 - t ^ 2) - t * (1 + t) * e) ≤ c * W := by
  obtain ⟨t1, tc, c1, cb⟩ := deep_facts hc hcc h1
  have te : t * e ≤ 0 := mul_nonpos_of_nonneg_of_nonpos (by linarith) he
  have p1 := x1.nonneg g1.1
  have p2 := x2.nonneg g2.1
  have q1 := x1.neg_le g1.1
  have le : m2 ≤ m1 := by
    rcases x2 with ⟨h, rfl⟩ | ⟨h, rfl⟩ | ⟨h, h', k⟩
    · linarith
    · exact p1
    · have := fixed_le h h' k
      rcases g2.2.2.2 with r | r | r <;> linarith
  have r1 : c * (t ^ 2 - 1) ≥ 0 := mul_nonneg hc.le (by nlinarith)
  have r2 : (1 + t) * (t * e) ≤ 0 := mul_nonpos_of_nonneg_of_nonpos (by linarith) te
  have r3 := mul_nonneg (add_nonneg p1 p2) r1
  have r4 := mul_nonneg (sub_nonneg.2 le) (neg_nonneg.2 r2)
  have r5 : 0 < c * W := mul_pos hc (by linarith)
  linarith

/-- The common end of the cases with a shallower right cell. -/
theorem slower_end {t c e W m1 m2 Q : ℝ} (ht : 0 < t) (hc : 0 < c) (t1 : 0 ≤ 1 - t) (he : e ≤ 0) (le : m2 ≤ m1)
    (hQ : m1 + m2 ≤ Q) (h : 0 ≤ W - Q * (1 - t ^ 2)) :
    m1 * (c * (1 - t ^ 2) + t * (1 + t) * e) + m2 * (c * (1 - t ^ 2) - t * (1 + t) * e) ≤ c * W := by
  have r1 : 0 ≤ c * (1 - t ^ 2) := mul_nonneg hc.le (by nlinarith)
  have r2 := mul_le_mul_of_nonneg_right hQ r1
  have r3 : 0 ≤ t * (1 + t) * -e := mul_nonneg (by positivity) (by linarith)
  have r4 := mul_nonneg (sub_nonneg.2 le) r3
  have r5 := mul_nonneg hc.le h
  linarith

/-- The right cell is shallower. -/
theorem slower_shallow {t c a e W m1 m2 d1 d2 : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2)
    (h1 : t ≤ 1) (he : e ≤ 0) (w0 : 1 ≤ W) (w1 : 1 + 2 * a + 2 * t * e ≤ W) (w2 : t + 2 * a + (t - 1) * e ≤ W)
    (g1 : Gap d1 (t * e + 1 - c) (e + c - t)) (x1 : Half m1 (-a - c) d1)
    (g2 : Gap d2 (t * e + c - 1) (e - c + t)) (x2 : Half m2 (-a + c) d2) :
    m1 * (c * (1 - t ^ 2) + t * (1 + t) * e) + m2 * (c * (1 - t ^ 2) - t * (1 + t) * e) ≤ c * W := by
  obtain ⟨t1, ct, c1, cb⟩ := shallow_facts ht hc hcc h1
  have te : t * e ≤ 0 := mul_nonpos_of_nonneg_of_nonpos ht.le he
  have p1 := x1.nonneg g1.1
  have q1 := x1.neg_le g1.1
  have z2 : d2 = 0 := by rcases g2.2.2.2 with r | r | r <;> linarith [g2.1]
  have w0' := sub_nonneg.2 w0
  have w1' : 0 ≤ W - 1 - 2 * a - 2 * t * e := by linarith
  have w2' : 0 ≤ W - t - 2 * a - (t - 1) * e := by linarith
  have e0 := neg_nonneg.2 he
  have cW : 0 < c * W := mul_pos hc (by linarith)
  subst z2
  rcases x2 with ⟨h, rfl⟩ | ⟨h, rfl⟩ | ⟨h, h', _⟩
  · -- the second wave runs to the left
    have ac : 0 ≤ a - c := by linarith
    rcases x1 with ⟨k, rfl⟩ | ⟨k, rfl⟩ | ⟨k, k', j⟩
    · have := mul_nonneg hc.le (cert_1_both ht.le t1 ct cb e0 w1' ac hcc)
      linarith
    · linarith [g1.1]
    · have := fixed_le k k' j
      rcases g1.2.2.2 with r | r | r
      · linarith
      · exact slower_end ht hc t1 he (by linarith) (by linarith)
          (cert_1_fixL_both ht.le t1 cb e0 w0' w1' w2' ac)
      · exact slower_end ht hc t1 he (by linarith) (by linarith)
          (cert_1_fixR_both ht.le t1 ct cb e0 w0' w1' w2' ac hcc)
  · -- the second wave runs to the right
    rcases x1 with ⟨k, rfl⟩ | ⟨k, rfl⟩ | ⟨k, k', j⟩
    · exact slower_end ht hc t1 he p1 (by linarith)
        (cert_1_left ht.le t1 c1 cb e0 w0' w1' w2' (by linarith) hcc)
    · linarith
    · have := fixed_le k k' j
      rcases g1.2.2.2 with r | r | r
      · linarith
      · exact slower_end ht hc t1 he p1 (by linarith) (cert_1_fixL ht.le w0' w1' (by linarith))
      · exact slower_end ht hc t1 he p1 (by linarith) (cert_1_fixR ht.le t1 c1 e0 w0' w1' (by linarith))
  · linarith

end OneStep
