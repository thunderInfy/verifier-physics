namespace NumSpec.Edge

open Paper

theorem quantized_step_drop_pos (r x : ℚ) (hx : 0 < x) :
    H localFlux r (-x, x, -x) - H localFlux r (-x, x+1, -x) = r * (3*x+1) - 1 := by
  have h : x < x + 1 := by linarith
  rw [center_change]
  simp only [threeG, abs_neg, abs_of_pos hx, abs_of_pos (hx.trans h), max_self, max_eq_left h.le]
  ring

theorem quantized_step_drop_neg (r x : ℚ) (hx : 0 < x) :
    H localFlux r (x, -x-1, x) - H localFlux r (x, -x, x) = r * (3*x+1) - 1 := by
  have h : x < x + 1 := by linarith
  rw [center_change, show -x-1 = -(x+1) by ring]
  simp only [threeG, abs_neg, abs_of_pos hx, abs_of_pos (hx.trans h), max_self, max_eq_left h.le]
  ring

private theorem quantized_step_integer {r x : ℚ} (hr : 0 < r)
    (small : r * refutationLimit ≤ 41/100) (hx : 0 < x) (cap : x.num.natAbs < 10^32)
    (drop : 1 < 2^108 * (r * (3*x+1) - 1)) : x = (x.num.natAbs : ℚ) := by
  have repr := abs_fraction x
  rw [abs_of_pos hx] at repr
  have den : x.den = 1 := by
    by_contra ne
    have pos := x.pos
    have two : (2 : ℚ) ≤ x.den := by exact_mod_cast (show 2 ≤ x.den by omega)
    have num : (x.num.natAbs : ℚ) < 10^32 := by exact_mod_cast cap
    have eq := (eq_div_iff (by exact_mod_cast x.den_ne_zero : (x.den : ℚ) ≠ 0)).mp repr
    have bound : 3*x+1 ≤ 2 * refutationLimit := by
      unfold refutationLimit
      linarith only [eq, num, mul_le_mul_of_nonneg_left two hx.le]
    linarith only [mul_le_mul_of_nonneg_left bound hr.le, small, drop]
  simpa only [den, Nat.cast_one, div_one] using repr

-- The strict case costs at least one unit in the denominator of r.
private theorem quantized_step_gap {r x : ℚ} (hr : 0 < r)
    (small : r * refutationLimit ≤ 41/100) (den : r.den < 10^33)
    (integer : x = (x.num.natAbs : ℚ)) (strict : 3*r*x < 1) :
    2^108 * (r * (3*x+1) - 1) < 1 := by
  have hb : (0 : ℚ) < r.den := by exact_mod_cast r.pos
  have repr : r * (r.den : ℚ) = r.num.natAbs := by
    apply (eq_div_iff hb.ne').mp
    rw [← abs_fraction, abs_of_pos hr]
  unfold refutationLimit at small
  have four : (r.num.natAbs : ℚ) ≤ 4 := by
    have cap : (r.den : ℚ) < 10^33 := by exact_mod_cast den
    have lt : (r.num.natAbs : ℚ) < 5 := by
      linarith only [repr, cap, mul_le_mul_of_nonneg_right small hb.le]
    have n : r.num.natAbs < 5 := by exact_mod_cast lt
    exact_mod_cast (show r.num.natAbs ≤ 4 by omega)
  have gap : 3 * (r.num.natAbs : ℚ) * x + 1 ≤ r.den := by
    have lt : 3 * (r.num.natAbs : ℚ) * x < r.den := by
      rw [← repr]
      linarith only [mul_lt_mul_of_pos_right strict hb]
    rw [integer] at lt ⊢
    have n : 3 * r.num.natAbs * x.num.natAbs < r.den := by exact_mod_cast lt
    exact_mod_cast (show 3 * r.num.natAbs * x.num.natAbs + 1 ≤ r.den from n)
  have loss : 4 * (r * (3*x+1) - 1) ≤ 3*r := by
    apply le_of_mul_le_mul_right _ hb
    rw [← repr] at four gap
    linarith only [four, gap]
  linarith only [loss, small]

/-- A drop above the cutoff forces both the largest center and its exact step ratio. -/
theorem quantized_step {r x : ℚ} (hr : 0 < r) (small : r * refutationLimit ≤ 41/100)
    (den : r.den < 10^33) (hx : 0 < x) (cap : x.num.natAbs < 10^32)
    (upper : x + 1 ≤ refutationLimit) (box : r * (x+1) ≤ heightProposal)
    (drop : 1 < 2^108 * (r * (3*x+1) - 1)) :
    x = refutationLimit - 1 ∧ r = 1 / (3 * (refutationLimit - 1)) := by
  have integer := quantized_step_integer hr small hx cap drop
  have lower : 1 ≤ 3*r*x := by
    by_contra! strict
    exact drop.not_ge (quantized_step_gap hr small den integer strict).le
  rw [show heightProposal = refutationLimit / (3 * (refutationLimit - 1)) by decide +kernel,
    le_div_iff₀ (by decide +kernel)] at box
  have hM : 0 < refutationLimit := by decide +kernel
  have top : x = refutationLimit - 1 := by
    have slack : 3*r * (refutationLimit - (x+1)) ≤ 0 := by
      linarith only [box, mul_le_mul_of_nonneg_left lower hM.le]
    have h := le_of_mul_le_mul_left (slack.trans_eq (mul_zero (3*r)).symm) (by positivity)
    linarith only [h, upper]
  refine ⟨top, (eq_div_iff (by decide +kernel)).mpr ?_⟩
  rw [← top]
  rw [show x+1 = refutationLimit by linarith only [top], ← top] at box
  have scaled : refutationLimit * (3*r*x) ≤ refutationLimit * 1 := by linarith only [box]
  have h := le_of_mul_le_mul_left scaled hM
  linarith only [lower, h]

/-- At the exceptional step both orientations collide after output rounding. -/
theorem quantized_step_106 :
    let x := refutationLimit - 1
    let r := 1 / (3*x)
    proposalIndex 106 (H localFlux r (-x, x, -x)) =
      proposalIndex 106 (H localFlux r (-x, x+1, -x)) ∧
    proposalIndex 106 (H localFlux r (x, -x-1, x)) =
      proposalIndex 106 (H localFlux r (x, -x, x)) := by
  decide +kernel

end NumSpec.Edge
