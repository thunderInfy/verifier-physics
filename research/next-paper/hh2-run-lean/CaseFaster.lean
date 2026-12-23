import CaseFasterShallow
import CaseBothFixed

/-!
# Case 3 put together: `e > 0`, `t ≤ 1`

The gaps of the two waves are found here, then each pair of branches goes to its lemma.
-/

namespace OneStep

/-- From `9/8` to `kappa2`. -/
theorem below_kappa2 {x y : ℝ} (hy : 0 < y) (h : x ≤ 9 / 8 * y) : x < kappa2 * y :=
  h.trans_lt (mul_lt_mul_of_pos_right nine_eighths_lt_kappa2 hy)

/-- The gap of the first wave: the right cell decides it. -/
theorem gap_first {t c e d : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1) (he : 0 < e)
    (g : Gap d (t * e + 1 - c) (e + c - t)) : d = e + c - t := by
  obtain ⟨t1, ct, c1, cb⟩ := shallow_facts ht hc hcc h1
  have := mul_nonneg t1 he.le
  rcases g.2.2.2 with r | r | r
  · linarith [g.2.2.1]
  · linarith [g.2.2.1]
  · exact r

/-- The gap of the second wave: it is 0 or the right cell decides it. -/
theorem gap_second {t c e d : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1)
    (g : Gap d (t * e + c - 1) (e - c + t)) : d = 0 ∨ d = e - c + t := by
  obtain ⟨t1, ct, c1, cb⟩ := shallow_facts ht hc hcc h1
  rcases g.2.2.2 with r | r | r
  · exact .inl r
  · refine .inr (le_antisymm ?_ g.2.2.1)
    have h2 : 0 ≤ t * e + c - 1 := r ▸ g.1
    have := mul_nonneg t1 h2
    have := mul_nonneg hc.le cb
    rw [r]
    refine le_of_mul_le_mul_left ?_ ht
    linarith
  · exact .inr r

theorem faster_shallow {t c a e W m1 m2 d1 d2 : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1)
    (he : 0 < e) (w0 : 1 ≤ W) (w1 : 1 + 2 * a + 2 * t * e ≤ W) (w3 : t + (1 + t) * e ≤ W)
    (g1 : Gap d1 (t * e + 1 - c) (e + c - t)) (x1 : Half m1 (-a - c) d1)
    (g2 : Gap d2 (t * e + c - 1) (e - c + t)) (x2 : Half m2 (-a + c) d2) :
    m1 * (c * (1 - t ^ 2) + t * (1 + t) * e) + m2 * (c * (1 - t ^ 2) - t * (1 + t) * e) < kappa2 * (c * W) := by
  obtain ⟨t1, ct, c1, cb⟩ := shallow_facts ht hc hcc h1
  have cW : 0 < c * W := mul_pos hc (by linarith)
  have z1 := gap_first ht hc hcc h1 he g1
  have z2 := gap_second ht hc hcc h1 g2
  have y2 := g2.2.2.1
  have d0 := g2.1
  subst z1
  rcases x1 with ⟨k, rfl⟩ | ⟨k, rfl⟩ | ⟨k, k', j⟩
  · rcases x2 with ⟨l, rfl⟩ | ⟨l, rfl⟩ | ⟨l, l', i⟩
    · -- 3a: both waves run to the left
      have r1 := mul_le_mul_of_nonneg_left w1 hc.le
      have r2 := mul_nonneg (mul_nonneg hc.le (sq_nonneg t)) (by linarith : 0 ≤ a - e)
      exact below_kappa2 cW (by linarith)
    · have := faster_left ht hc hcc h1 he w0 w1 w3 (by linarith) (by linarith) (by linarith)
      exact below_kappa2 cW (by linarith)
    · rcases z2 with rfl | rfl
      · linarith
      · have := faster_left_fixed ht hc hcc h1 w1 (by linarith) l l' i
        exact below_kappa2 cW (by linarith)
  · -- the first wave runs to the right, and so does the second
    have : m2 = 0 := by
      rcases x2 with ⟨l, _⟩ | ⟨_, i⟩ | ⟨l, l', _⟩
      · linarith
      · exact i
      · rcases z2 with rfl | rfl <;> linarith
    rw [this]
    exact below_kappa2 cW (by linarith)
  · rcases x2 with ⟨l, _⟩ | ⟨l, rfl⟩ | ⟨l, l', i⟩
    · linarith
    · have pos : 0 < 4 * (e + c - t) := by linarith
      have r : (e + a + (2 * c - t)) ^ 2 * (c * (1 - t ^ 2) + t * (1 + t) * e) ≤ 9 / 2 * (e + c - t) * (c * W) := by
        rcases le_total e c with hec | hec
        · exact faster_fixed_small ht hc hcc h1 he w0 w1 w3 (by linarith) (by linarith) hec
        · exact faster_fixed_large ht hc hcc h1 w0 w1 w3 (by linarith) (by linarith) hec
      have r1 := congrArg (· * (c * (1 - t ^ 2) + t * (1 + t) * e)) j
      simp only at r1
      refine below_kappa2 cW (le_of_mul_le_mul_left ?_ pos)
      linarith
    · rcases z2 with rfl | rfl
      · linarith
      · exact both_fixed ht hc hcc h1 w1 w3 (by linarith) (by linarith) (by linear_combination j) (by linear_combination i)

end OneStep
