/-! Supplement to Interface.lean, concatenated by replay.py. -/

namespace PinnedInterface

/-- The factorization in `viscous` at the LF viscosity 1/λ. -/
theorem lfFactor (x y lam : ℝ) (hl : 0 < lam) :
    Q (fun u => u^2/2) (fun u => u^3/3) (fun u => u) x y (lf x y lam) =
      (y - x)^2 * (6/lam - (y - x)) / 12 := by
  rw [(standardQ ..).1]
  unfold residual lf
  field_simp
  ring

/-- The increasing corner gives strict failure above the threshold. -/
theorem lfFailure (lam c : ℝ) (hl : 0 < lam) (hc : 3 < c) :
    let r := c/lam
    Q (fun u => u^2/2) (fun u => u^3/3) (fun u => u) (-r) r (lf (-r) r lam) < 0 := by
  intro r
  rw [lfFactor _ _ _ hl]
  have hr : 0 < r := div_pos (by linarith) hl
  have hj : 6/lam < r - (-r) := by
    rw [sub_neg_eq_add, show r + r = (c+c)/lam from (add_div ..).symm]
    exact div_lt_div_of_pos_right (by linarith) hl
  exact div_neg_of_neg_of_pos
    (mul_neg_of_pos_of_neg (pow_pos (by linarith) 2) (sub_neg.mpr hj)) (by norm_num)

/-- Sharp symmetric state bound for the semi-discrete interface inequality. -/
theorem lfThreshold (lam c : ℝ) (hl : 0 < lam) (hc : 0 ≤ c) :
    (∀ x y : ℝ, lam * |x| ≤ c → lam * |y| ≤ c →
      Interface (fun u => u^2/2) (fun u => u^2/2) (fun u => u^3/3) (fun u => u)
        x y (lf x y lam)) ↔ c ≤ 3 := by
  constructor
  · intro hall
    by_contra! h
    have hr := div_nonneg hc hl.le
    have he : lam * |c/lam| ≤ c := by
      rw [abs_of_nonneg hr, mul_div_cancel₀ _ hl.ne']
    exact (lfFailure lam c hl h).not_ge
      (hall (-(c/lam)) (c/lam) (by rw [abs_neg]; exact he) he).2
  intro h x y hx hy
  refine ⟨standardPair, ?_⟩
  rw [lfFactor _ _ _ hl]
  have hj : 0 ≤ 6/lam - (y - x) := by
    apply sub_nonneg.mpr
    apply (le_div_iff₀ hl).mpr
    linarith [mul_le_mul_of_nonneg_left (neg_le_abs x) hl.le,
      mul_le_mul_of_nonneg_left (le_abs_self y) hl.le]
  positivity

#print axioms lfFactor
#print axioms lfFailure
#print axioms lfThreshold

end PinnedInterface
