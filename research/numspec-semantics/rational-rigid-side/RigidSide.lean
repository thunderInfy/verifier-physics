namespace NumSpec.Edge

private theorem rigidSide_num_bound {a : ℚ} (hn : a.num.natAbs < 10^32) :
    |a| * a.den ≤ refutationLimit := by
  rw [abs_fraction, div_mul_cancel₀ _ (by exact_mod_cast a.den_ne_zero)]
  calc
    _ ≤ ((10^32 - 1 : ℕ) : ℚ) := by
      exact_mod_cast (show a.num.natAbs ≤ 10^32 - 1 by omega)
    _ = refutationLimit := by decide +kernel

private theorem rigidSide_integer {a : ℚ} (hn : a.num.natAbs < 10^32)
    (large : refutationLimit / 2 < |a|) : ∃ i : ℤ, a = i := by
  have hd : a.den = 1 := by
    by_contra h
    have two : (2 : ℚ) ≤ a.den := by
      exact_mod_cast (show 2 ≤ a.den from by have := a.pos; omega)
    linarith only [large, rigidSide_num_bound hn,
      mul_le_mul_of_nonneg_left two (abs_nonneg a)]
  exact ⟨a.num, by simpa only [hd, Nat.cast_one, div_one] using (Rat.num_div_den a).symm⟩

-- The box and the numerator cap together give the cost of losing one unit.
private theorem rigidSide_unit {r T : ℚ} (hr : 0 < r) (box : r * T ≤ heightProposal)
    (hm : T ≤ refutationLimit) : 3 * r * (T - 1) ≤ 1 := by
  apply le_of_mul_le_mul_left _ (by decide +kernel : 0 < refutationLimit)
  have cap := mul_le_mul_of_nonneg_left box (by decide +kernel : 0 ≤ refutationLimit - 1)
  have value : 3 * (refutationLimit - 1) * heightProposal = refutationLimit := by
    decide +kernel
  linarith only [cap, value, mul_le_mul_of_nonneg_left hm hr.le]

-- Keep the actual distance to z in the speed increment.
private theorem rigidSide_distances {r x y z : ℚ} (hr : 0 < r)
    (hs : speed x z ≤ speed y z) (box : r * speed y z ≤ heightProposal)
    (hit : 0 < r * |g z y - g z x| - |y - x|) :
    speed x z < |y| ∧ 1 < r * (|y| + |x - z|) ∧ |y - x| < 2 * (|y| - |x|) := by
  let T := speed y z
  let D := T - speed x z
  have ht : 0 ≤ T := (abs_nonneg y).trans (le_max_left _ _)
  have hd : 0 ≤ D := sub_nonneg.mpr hs
  have diff : D ≤ |y - x| :=
    (max_sub_max_le_max |y| |z| |x| |z|).trans
      (max_le (abs_sub_abs_le_abs_sub y x) ((sub_self _).le.trans (abs_nonneg _)))
  have inc : |g z y - g z x| ≤ T * |y - x| + D * |x - z| := by
    rw [show g z y - g z x = T * (y - x) + D * (x - z) by
      unfold g D T
      ring]
    refine (abs_add_le _ _).trans ?_
    rw [abs_mul, abs_mul, abs_of_nonneg ht, abs_of_nonneg hd]
  have gain : (1 - r * T) * |y - x| < r * |x - z| * D := by
    linarith only [hit, mul_le_mul_of_nonneg_left inc hr.le]
  have small : r * T < 1/2 := box.trans_lt (by decide +kernel)
  have cost : 0 < 1 - r * T := by linarith only [small]
  have pos : 0 < D := pos_of_mul_pos_right
    ((mul_nonneg cost.le (abs_nonneg _)).trans_lt gain) (by positivity)
  have fast : speed x z < |y| := by
    have higher : speed x z < max |y| |z| := sub_pos.mp pos
    exact (lt_max_iff.mp higher).resolve_right (not_lt.mpr (le_max_right _ _))
  have eq : T = |y| := max_eq_left ((le_max_right _ _).trans fast.le)
  refine ⟨fast, ?_, ?_⟩
  · have marginal := lt_of_mul_lt_mul_right
      ((mul_le_mul_of_nonneg_left diff cost.le).trans_lt gain) pos.le
    rw [← eq]
    linarith only [marginal]
  · have dist : |x - z| ≤ 2 * T := by
      rw [two_mul]
      exact (abs_sub x z).trans (add_le_add ((le_max_left _ _).trans hs)
        ((le_max_right _ _).trans hs))
    have cheap : r * |x - z| ≤ 2 * (1 - r * T) := by
      linarith only [small, mul_le_mul_of_nonneg_left dist hr.le]
    have step : |y - x| < 2 * D := by
      apply lt_of_mul_lt_mul_left _ cost.le
      linarith only [gain, mul_le_mul_of_nonneg_right cheap hd]
    rw [← eq]
    unfold D at step
    linarith only [step, show |x| ≤ speed x z from le_max_left _ _]

private theorem rigidSide_lattice {i j k : ℤ} (big : 3 < |j|)
    (hi : |i| < |j|) (hk : |k| < |j|) (far : 2 * |j| - 3 < |i - k|)
    (near : |j - i| < 2 * (|j| - |i|)) :
    (0 < i ∧ j = i + 1 ∧ k = -i) ∨ (i < 0 ∧ j = i - 1 ∧ k = -i) := by
  simp only [abs_eq_max_neg] at *
  omega

private theorem rigidSide_oriented {r x y z : ℚ} (hr : 0 < r)
    (cap : r * refutationLimit ≤ 41/100) (hs : speed x z ≤ speed y z)
    (box : r * speed y z ≤ heightProposal)
    (nx : x.num.natAbs < 10^32) (ny : y.num.natAbs < 10^32) (nz : z.num.natAbs < 10^32)
    (hit : 0 < r * |g z y - g z x| - |y - x|) :
    (0 < x ∧ y = x + 1 ∧ z = -x) ∨ (x < 0 ∧ y = x - 1 ∧ z = -x) := by
  obtain ⟨fast, gain, near⟩ := rigidSide_distances hr hs box hit
  have hx : |x| < |y| := (le_max_left _ _).trans_lt fast
  have hz : |z| < |y| := (le_max_right _ _).trans_lt fast
  have dist := abs_sub x z
  have high : 3 * refutationLimit / 4 < |y| := by
    apply lt_of_mul_lt_mul_left _ hr.le
    linarith only [gain, cap, mul_le_mul_of_nonneg_left dist hr.le,
      mul_le_mul_of_nonneg_left hx.le hr.le, mul_le_mul_of_nonneg_left hz.le hr.le]
  have hm : |y| ≤ refutationLimit := by
    have den : (1 : ℚ) ≤ y.den := by exact_mod_cast y.pos
    exact (le_mul_of_one_le_right (abs_nonneg y) den).trans (rigidSide_num_bound ny)
  rw [speed, max_eq_left hz.le] at box
  have far : 2 * |y| - 3 < |x - z| := by
    apply lt_of_mul_lt_mul_left _ hr.le
    linarith only [rigidSide_unit hr box hm, gain]
  have room : refutationLimit / 2 + 3 < |y| := by
    linarith only [high, show 12 < refutationLimit by decide +kernel]
  have big : 3 < |y| := by linarith only [room, show 0 < refutationLimit by decide +kernel]
  obtain ⟨i, rfl⟩ := rigidSide_integer nx (by linarith only [room, dist, far, hz])
  obtain ⟨j, rfl⟩ := rigidSide_integer ny (by linarith only [room])
  obtain ⟨k, rfl⟩ := rigidSide_integer nz (by linarith only [room, dist, far, hx])
  norm_cast at big hx hz far near ⊢
  exact rigidSide_lattice big hx hz far near

/-- A positive contribution at one local interface fixes the center step and neighbor. -/
theorem rigid_side {r p q z : ℚ} (hr : 0 < r) (cap : r * refutationLimit ≤ 41/100)
    (hpq : p ≤ q) (bp : r * |p| ≤ heightProposal) (bq : r * |q| ≤ heightProposal)
    (bz : r * |z| ≤ heightProposal) (np : p.num.natAbs < 10^32)
    (nq : q.num.natAbs < 10^32) (nz : z.num.natAbs < 10^32)
    (hit : 0 < r * (threeG q z - threeG p z) - (q - p)) :
    (0 < p ∧ q = p + 1 ∧ z = -p) ∨ (q < 0 ∧ p = q - 1 ∧ z = -q) := by
  have box {t : ℚ} (bt : r * |t| ≤ heightProposal) : r * speed t z ≤ heightProposal := by
    rw [speed, mul_max_of_nonneg _ _ hr.le]
    exact max_le bt bz
  have gain : 0 < r * |g z q - g z p| - |q - p| := by
    rw [abs_of_nonneg (sub_nonneg.mpr hpq)]
    exact hit.trans_le (sub_le_sub (mul_le_mul_of_nonneg_left (le_abs_self _) hr.le) le_rfl)
  rcases le_total (speed p z) (speed q z) with hs | hs
  · rcases rigidSide_oriented hr cap hs (box bq) np nq nz gain with h | h
    · exact Or.inl h
    · linarith only [hpq, h.2.1]
  · rw [abs_sub_comm, abs_sub_comm q p] at gain
    rcases rigidSide_oriented hr cap hs (box bp) nq np nz gain with h | h
    · linarith only [hpq, h.2.1]
    · exact Or.inr h

end NumSpec.Edge
