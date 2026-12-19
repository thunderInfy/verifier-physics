namespace NumSpec.Invisible

/-- A tent supported between the rays q = 0 and q = e*p.
    Negating the maximum of two negatives implements the minimum. -/
def tent (e : ℚ) : Flux :=
  let z := Flux.sub .L .L
  let r := Flux.sub (.scale e .L) .R
  .max z (.sub z (.max (.sub z .R) (.sub z r)))

def flux (e : ℚ) : Flux :=
  .add Paper.localFlux (.scale e⁻¹ (.square (tent e)))

private theorem min_eq (a b : ℝ) : -max (-a) (-b) = min a b := by
  rcases le_total a b with h | h
  · rw [max_eq_left (neg_le_neg h), neg_neg, min_eq_left h]
  · rw [max_eq_right (neg_le_neg h), neg_neg, min_eq_right h]

theorem perturbation (e : ℚ) (p q : ℝ) :
    eval p q (flux e) = eval p q Paper.localFlux +
      (max 0 (min q (e * p - q)))^2 / (e : ℝ) := by
  simp only [flux, tent, eval, sub_self, zero_sub, min_eq, Rat.cast_inv, div_eq_inv_mul]

theorem formula (e : ℚ) (p q : ℝ) :
    eval p q (flux e) = (p^2 + q^2)/4 - max |p| |q| * (q-p)/2 +
      (max 0 (min q (e * p - q)))^2 / (e : ℝ) := by
  rw [perturbation]
  norm_num [Paper.localFlux, Paper.rusanov, eval]
  ring

theorem homogeneous (e : ℚ) (t p q : ℝ) (ht : 0 ≤ t) :
    eval (t*p) (t*q) (flux e) = t^2 * eval p q (flux e) := by
  have h : (e : ℝ) * (t*p) - t*q = t * (e*p - q) := by ring
  have scale (x : ℝ) : max 0 (t*x) = t * max 0 x := by
    rw [mul_max_of_nonneg _ _ ht, mul_zero]
  rw [formula, formula, abs_mul, abs_mul, abs_of_nonneg ht,
    ← mul_max_of_nonneg _ _ ht, h, ← mul_min_of_nonneg _ _ ht, scale]
  ring

theorem outside (e : ℚ) (p q : ℝ) (h : q ≤ 0 ∨ e*p ≤ q) :
    eval p q (flux e) = eval p q Paper.localFlux := by
  have hm : min q (e*p - q) ≤ 0 := by
    rcases h with h | h
    · exact (min_le_left _ _).trans h
    · exact (min_le_right _ _).trans (sub_nonpos.mpr h)
  rw [perturbation, max_eq_left hm]
  simp

variable {e : ℚ}

theorem consistent (he : (e : ℝ) ≤ 1/2) (x : ℝ) :
    eval x x (flux e) = x^2/2 := by
  have h : x ≤ 0 ∨ e*x ≤ x := by
    rcases le_total x 0 with hx | hx
    · exact Or.inl hx
    · exact Or.inr (mul_le_of_le_one_left hx (by linarith))
  rw [outside e x x h]
  norm_num [Paper.localFlux, Paper.rusanov, eval]
  ring

private theorem midpoint_bounds (he : 0 < (e : ℝ)) (hb : (e : ℝ) ≤ 1/2)
    {p : ℝ} (hp : 0 < p) : 0 < e*p/2 ∧ e*p/2 ≤ p := by
  constructor
  · exact div_pos (mul_pos he hp) (by norm_num)
  · linarith only [mul_le_mul_of_nonneg_right hb hp.le, hp]

/-- At the peak, the linear-in-e part of the local flux change cancels. -/
theorem gap (he : 0 < (e : ℝ)) (hb : (e : ℝ) ≤ 1/2) {p : ℝ} (hp : 0 < p) :
    eval p (e*p/2) (flux e) - eval p 0 (flux e) = p^2 * e^2 / 16 := by
  obtain ⟨hq, hqp⟩ := midpoint_bounds he hb hp
  have peak : (e*p/2)^2 / (e : ℝ) = e*p^2/4 := by
    apply (div_eq_iff he.ne').mpr
    ring
  rw [formula, formula, abs_of_pos hp, abs_of_pos hq, abs_zero,
    max_eq_left hqp, max_eq_left hp.le, sub_zero, min_eq_left (mul_pos he hp).le,
    show (e : ℝ)*p - e*p/2 = e*p/2 by ring, min_self, max_eq_right hq.le, peak]
  rw [max_self, zero_pow (by decide : 2 ≠ 0), zero_div]
  ring

/-- Raising just the right state strictly decreases the update. -/
theorem drop (he : 0 < (e : ℝ)) (hb : (e : ℝ) ≤ 1/2)
    {c lam : ℝ} (hc : 0 < c) (hl : 0 < lam) :
    let p := c/lam
    let u : Triple ℝ := (0, p, 0)
    let v : Triple ℝ := (0, p, e*p/2)
    ordered u v ∧ inBox lam c u ∧ inBox lam c v ∧ H (flux e) lam v < H (flux e) lam u := by
  let p := c/lam
  have hp : 0 < p := div_pos hc hl
  obtain ⟨hq, hqp⟩ := midpoint_bounds he hb hp
  have hzero : lam * |(0 : ℝ)| ≤ c := by simpa using hc.le
  have hcenter : lam * |p| ≤ c := by
    rw [abs_of_pos hp, mul_div_cancel₀ c hl.ne']
  have hright : lam * |e*p/2| ≤ c := by
    rw [abs_of_pos hq]
    exact (mul_le_mul_of_nonneg_left hqp hl.le).trans (by rw [mul_div_cancel₀ c hl.ne'])
  refine ⟨⟨le_rfl, le_rfl, hq.le⟩, ⟨hzero, hcenter, hzero⟩, ⟨hzero, hcenter, hright⟩, ?_⟩
  have increase : eval p 0 (flux e) < eval p (e*p/2) (flux e) := by
    apply sub_pos.mp
    rw [gap he hb hp]
    exact div_pos (mul_pos (pow_pos hp _) (pow_pos he _)) (by norm_num)
  exact sub_lt_sub_left (mul_lt_mul_of_pos_left (sub_lt_sub_right increase _) hl) p

#print axioms perturbation
#print axioms formula
#print axioms homogeneous
#print axioms outside
#print axioms consistent
#print axioms gap
#print axioms drop

end NumSpec.Invisible
