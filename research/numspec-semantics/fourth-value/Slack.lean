/-! The full fourth-value interval at the greatest matching CFL number. -/

namespace NumSpec.Rigidity.Fourth

open Sharp Joint

noncomputable section

variable {F : ℝ → ℝ → ℝ} {a b z t w e : ℝ}

def slack (a b z : ℝ) := 2 * max (max a b) ((a + b + z) / 2) - (a + b + z)

private theorem active_axis (hs : 0 < slack a b z) :
    (radius a b z = 1 / (1 + a) ∧ slack a b z = a - b - z) ∨
    (radius a b z = 1 / (1 + b) ∧ slack a b z = b - a - z) := by
  unfold slack at hs
  unfold radius slack
  rcases le_total ((a + b + z) / 2) (max a b) with hm | hm
  · rw [max_eq_left hm]
    rcases le_total b a with h | h
    · rw [max_eq_left h]
      exact .inl ⟨rfl, by ring⟩
    · rw [max_eq_right h]
      exact .inr ⟨rfl, by ring⟩
  · rw [max_eq_right hm] at hs
    linarith only [hs]

/-- The W estimate controls the first unit of slack. A single center move
at the active axis bounds the gain independently of any further slack. -/
theorem optimal_upper_bound (ha : 0 ≤ a) (ht : 0 < t)
    (h : Optimal F (radius a b z) t a b z) :
    F t (-t) ≤ (1 + a) * t ^ 2 / 2 + (1 + b) * t ^ 2 / 2 +
      min 1 (slack a b z) * t ^ 2 / 2 := by
  obtain ⟨hf, hcfl, hv, _⟩ := h
  have hc : 0 < radius a b z := radius_pos ha
  rcases le_or_gt (slack a b z) 1 with hs | hs
  · rw [min_eq_right hs]
    have bound := upper_bound hc ht.le hcfl hv
    rw [radius, one_div, div_inv_eq_mul] at bound
    unfold slack
    linarith only [bound]
  rw [min_eq_left hs.le]
  have bp : |t| ≤ t := (abs_of_pos ht).le
  have bn : |-t| ≤ t := by rwa [abs_neg]
  have bz : |(0 : ℝ)| ≤ t := by simpa using ht.le
  rcases active_axis (zero_lt_one.trans hs) with ⟨hr, _⟩ | ⟨hr, _⟩
  · have step := (le_div_iff₀' hc).mpr (hcfl.center hc ht bp bn bz bp ht.le)
    rw [hr, one_div, div_inv_eq_mul] at step
    linarith only [step, hf t, hv.1, hv.2.1]
  · have step := (le_div_iff₀' hc).mpr (hcfl.center hc ht bp bn bn bz (neg_nonpos.mpr ht.le))
    rw [hr, one_div, div_inv_eq_mul, hf (-t), neg_sq] at step
    linarith only [step, hv.1, hv.2.1]

private def K (p q : ℝ) := (P (-q) ^ 2 - P (P (-q) - P p) ^ 2) / 2

private def raised (a b z e p q : ℝ) := flux a a b z p q + e * K p q

variable {p q p' q' l r s x y : ℝ}

private theorem raised_eq (h : p ≤ 0 ∨ 0 ≤ q) :
    raised a b z e p q = flux a a b z p q := by
  unfold raised K
  rcases h with hp | hq
  · rw [show P p = 0 from max_eq_right hp, sub_zero,
      show P (P (-q)) = P (-q) from max_eq_left (P_nonneg _)]
    ring
  · rw [show P (-q) = 0 from max_eq_right (neg_nonpos.mpr hq),
      show P (0 - P p) = 0 from max_eq_right (sub_nonpos.mpr (P_nonneg _))]
    ring

private theorem K_mono (hp : p ≤ p') (hq : q' ≤ q) : K p q ≤ K p' q' := by
  have inc := shifted_sq (P_nonneg (-q)) (P_mono (neg_le_neg hq)) (P_nonneg p)
  have out := P_sq_mono (sub_le_sub_left (P_mono hp) (P (-q')))
  unfold K
  linarith only [inc, out]

/-- The outgoing correction fits into the difference between the linear
bound and the positive square increment of E. Only the negative increment
needs an extra coefficient. -/
private theorem EK_center (he : 0 ≤ e) (h1 : e ≤ 1)
    (hr : |r| ≤ s) (hx : |x| ≤ s) (hy : |y| ≤ s) (hxy : x ≤ y) (l : ℝ) :
    E y r - E x r + E l x - E l y + e * (K y r - K x r + K l x - K l y) ≤
      s * (P y - P x) + (1 + e) * (s * (P (-x) - P (-y))) := by
  have out := shifted_sq (sub_nonneg.mpr (P_le hy)) (sub_le_sub_left (P_mono hxy) s)
    (sub_nonneg.mpr (P_le (show |-r| ≤ s by rwa [abs_neg])))
  rw [show s - P x - (s - P (-r)) = P (-r) - P x by ring,
      show s - P y - (s - P (-r)) = P (-r) - P y by ring] at out
  have pos : e * (K y r - K x r) ≤ ((s - P x) ^ 2 - (s - P y) ^ 2) / 2 := by
    apply (mul_le_of_le_one_left (sub_nonneg.mpr (K_mono hxy (le_refl r))) h1).trans
    unfold K
    linarith only [out]
  have neg := sq_increment (P_mono (neg_le_neg hxy)) (P_le (show |-x| ≤ s by rwa [abs_neg]))
  have inc : K l x - K l y ≤ s * (P (-x) - P (-y)) := by
    unfold K
    linarith only [neg, P_sq_mono (sub_le_sub (P_mono (neg_le_neg hxy)) (le_refl (P l)))]
  unfold E
  linarith only [pos, neg, mul_le_mul_of_nonneg_left inc he]

private theorem raised_center (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z)
    (he : 0 ≤ e) (h1 : e ≤ 1) (hbudget : b + z + e ≤ a)
    (hl : |l| ≤ s) (hr : |r| ≤ s) (hx : |x| ≤ s) (hy : |y| ≤ s) (hxy : x ≤ y) :
    raised a b z e y r - raised a b z e x r + raised a b z e l x - raised a b z e l y ≤
      (1 + a) * (s * (y - x)) := by
  -- With d = a, the two H terms use u = 0 and v = z.
  have pos := H_center ha le_rfl (add_zero a).le hl hr hy hxy
  have neg := H_center hb hz le_rfl (show |-r| ≤ s by rwa [abs_neg])
    (show |-l| ≤ s by rwa [abs_neg]) (show |-x| ≤ s by rwa [abs_neg]) (neg_le_neg hxy)
  have budget := mul_le_mul_of_nonneg_right hbudget
    (mul_nonneg ((abs_nonneg x).trans hx) (sub_nonneg.mpr (P_mono (neg_le_neg hxy))))
  dsimp only [raised, flux]
  rw [sub_self, min_eq_right hz, sub_zero, ← split_increment x y]
  linarith only [EK_center he h1 hr hx hy hxy l, pos, neg, budget]

private theorem raised_underCFL (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z)
    (he : 0 ≤ e) (h1 : e ≤ 1) (hbudget : b + z + e ≤ a) :
    UnderCFL (raised a b z e) (1 / (1 + a)) := by
  let c := 1 / (1 + a)
  have hc : 0 < c := one_div_pos.mpr (add_pos_of_pos_of_nonneg zero_lt_one ha)
  have inv : 1 / c = 1 + a := one_div_one_div _
  have hd : 1 / c - 1 = a := by rw [inv, add_comm, add_sub_cancel_right]
  have base : UnderCFL (flux a a b z) c := by
    have feasible : Feasible (1 / c - 1) a b z := by
      rw [hd]
      exact ⟨ha, hb, hz, le_rfl, by linarith only [hbudget, hz, he],
        by linarith only [hbudget, he]⟩
    simpa only [hd] using flux_underCFL hc feasible
  let f := raised a b z e
  have mono {p q p' q' : ℝ} (hp : p ≤ p') (hq : q' ≤ q) : f p q ≤ f p' q' :=
    add_le_add ((base.right_anti hc p hq).trans (base.left_mono hc q' hp))
      (mul_le_mul_of_nonneg_left (K_mono hp hq) he)
  rintro lam hlam ⟨l, x, r⟩ ⟨l', y, r'⟩ ⟨hl, hx, hr⟩ ⟨_, hy, _⟩ ⟨hll, hxy, hrr⟩
  let s := c / lam
  have box {w : ℝ} (hw : lam * |w| ≤ c) : |w| ≤ s := (le_div_iff₀' hlam).mpr hw
  have total : f y r' - f l' y - (f x r - f l x) ≤ 1 / c * (s * (y - x)) := by
    have loss : f y r - f x r + f l x - f l y ≤ (1 + a) * (s * (y - x)) :=
      raised_center ha hb hz he h1 hbudget (box hl) (box hr) (box hx) (box hy) hxy
    rw [inv]
    linarith only [loss, mono hll (le_refl y), mono (le_refl y) hrr]
  have step := mul_le_mul_of_nonneg_left total hlam.le
  rw [mul_left_comm lam (1 / c), ← mul_assoc lam s, show lam * s = c from
    mul_div_cancel₀ c hlam.ne', ← mul_assoc, div_mul_cancel₀ _ hc.ne', one_mul] at step
  change x - lam * (f x r - f l x) ≤ y - lam * (f y r' - f l' y)
  linarith only [step]

private theorem raised_match (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z)
    (he : 0 ≤ e) (h1 : e ≤ 1) (hbudget : b + z + e ≤ a) (ht : 0 < t) :
    let f := raised a b z e
    Consistent f ∧ UnderCFL f (1 / (1 + a)) ∧ Values f t a b z ∧
      f t (-t) = (1 + a) * t ^ 2 / 2 + (1 + b) * t ^ 2 / 2 + e * t ^ 2 / 2 := by
  refine ⟨?_, raised_underCFL ha hb hz he h1 hbudget, ?_, ?_⟩
  · intro x
    rw [raised_eq (le_total x 0), flux_consistent a a b z x]
  · unfold Values
    rw [raised_eq (.inr le_rfl), raised_eq (.inl le_rfl), raised_eq (.inr ht.le)]
    exact flux_values a a b z ht.le
  · rw [raised, shock ht.le (neg_nonpos.mpr ht.le)]
    simp only [K, neg_neg, U, P, max_eq_left ht.le, sub_self, max_self]
    ring

private theorem above_sum (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z)
    (he : 0 < e) (hu : e ≤ min 1 (slack a b z)) :
    ∃ F, ∀ s : ℝ, 0 < s → Optimal F (radius a b z) s a b z ∧
      F s (-s) = (1 + a) * s ^ 2 / 2 + (1 + b) * s ^ 2 / 2 + e * s ^ 2 / 2 := by
  obtain ⟨h1, hs⟩ := le_min_iff.mp hu
  rcases active_axis (he.trans_le hs) with ⟨hr, hd⟩ | ⟨hr, hd⟩
  · refine ⟨raised a b z e, fun s h => ?_⟩
    obtain ⟨hf, hc, hv, eq⟩ := raised_match ha hb hz he.le h1 (by linarith only [hs, hd]) h
    exact ⟨⟨hf, hr.symm ▸ hc, hv, radius_isGreatest h ha hb hz⟩, eq⟩
  · refine ⟨reflect (raised b a z e), fun s h => ?_⟩
    obtain ⟨hf, hc, hv, eq⟩ := raised_match hb ha hz he.le h1 (by linarith only [hs, hd]) h
    refine ⟨⟨hf.reflect, ?_, ?_, radius_isGreatest h ha hb hz⟩, ?_⟩
    · rw [hr]
      exact hc.reflect
    · simp only [Values, reflect, neg_zero, neg_neg]
      exact ⟨hv.2.1, hv.1, hv.2.2⟩
    · rw [reflect, neg_neg, eq, add_comm ((1 + b) * s ^ 2 / 2)]

/-- Realize the entire sharp interval with one flux per normalized fourth value. -/
theorem simultaneous_full_interval (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) (ht : 0 < t)
    (hl : max ((1 + a) * t ^ 2 / 2) ((1 + b) * t ^ 2 / 2) ≤ w)
    (hu : w ≤ (1 + a) * t ^ 2 / 2 + (1 + b) * t ^ 2 / 2 +
      min 1 (slack a b z) * t ^ 2 / 2) :
    ∃ F, ∀ s : ℝ, 0 < s → Optimal F (radius a b z) s a b z ∧ F s (-s) = w / t ^ 2 * s ^ 2 := by
  let total := (1 + a) * t ^ 2 / 2 + (1 + b) * t ^ 2 / 2
  rcases le_or_gt w total with h | h
  · exact simultaneous_interval ha hb hz ht hl h
  let e := (w - total) / (t ^ 2 / 2)
  have hp : 0 < t ^ 2 / 2 := div_pos (pow_pos ht 2) (by norm_num)
  have he : 0 < e := div_pos (sub_pos.mpr h) hp
  have hcap : e ≤ min 1 (slack a b z) := by
    apply (div_le_iff₀ hp).mpr
    unfold total
    linarith only [hu]
  have at_t : total + e * t ^ 2 / 2 = w := by
    rw [mul_div_assoc, show e * (t ^ 2 / 2) = w - total from div_mul_cancel₀ _ hp.ne']
    ring
  obtain ⟨F, hF⟩ := above_sum ha hb hz he hcap
  refine ⟨F, fun s hs => ⟨(hF s hs).1, ?_⟩⟩
  rw [div_mul_eq_mul_div, eq_div_iff (pow_pos ht 2).ne', (hF s hs).2, ← at_t]
  unfold total
  ring

/-- Each admissible coefficient is attained at every positive scale simultaneously. -/
theorem simultaneous_coefficient (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) {k : ℝ}
    (hl : max ((1 + a) / 2) ((1 + b) / 2) ≤ k)
    (hu : k ≤ (1 + a) / 2 + (1 + b) / 2 + min 1 (slack a b z) / 2) :
    ∃ F, ∀ t : ℝ, 0 < t → Optimal F (radius a b z) t a b z ∧ F t (-t) = k * t ^ 2 := by
  simpa only [one_pow, div_one] using simultaneous_full_interval (w := k) ha hb hz zero_lt_one
    (by simpa only [one_pow, mul_one] using hl) (by simpa only [one_pow, mul_one] using hu)

/-- Exact fourth values at the optimum, including strict slack in the sum constraint. -/
theorem full_interval_iff (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) (ht : 0 < t) :
    (∃ F, Optimal F (radius a b z) t a b z ∧ F t (-t) = w) ↔
      max ((1 + a) * t ^ 2 / 2) ((1 + b) * t ^ 2 / 2) ≤ w ∧
      w ≤ (1 + a) * t ^ 2 / 2 + (1 + b) * t ^ 2 / 2 +
        min 1 (slack a b z) * t ^ 2 / 2 := by
  constructor
  · rintro ⟨F, h, rfl⟩
    exact ⟨lower_bound (radius_pos ha) ht.le h.2.1 h.2.2.1, optimal_upper_bound ha ht h⟩
  · rintro ⟨hl, hu⟩
    obtain ⟨F, hF⟩ := simultaneous_full_interval ha hb hz ht hl hu
    exact ⟨F, by simpa only [div_mul_cancel₀ _ (pow_pos ht 2).ne'] using hF t ht⟩

theorem slack_one_interval :
    (∃ F, Optimal F (1/3) 1 2 0 1 ∧ F 1 (-1) = w) ↔ 3/2 ≤ w ∧ w ≤ 5/2 := by
  have result := full_interval_iff (w := w) (a := 2) (by norm_num) le_rfl zero_le_one zero_lt_one
  norm_num [radius, slack, max_def, min_def] at result
  exact result

theorem slack_four_interval :
    ((∃ F, Optimal F (1/6) 1 5 0 1 ∧ F 1 (-1) = w) ↔ 3 ≤ w ∧ w ≤ 4) ∧
    1 ^ 2 / radius 5 0 1 - 1 * 1 ^ 2 / 2 = 11/2 ∧ (4 : ℝ) < 11/2 := by
  have result := full_interval_iff (w := w) (a := 5) (by norm_num) le_rfl zero_le_one zero_lt_one
  norm_num [radius, slack, max_def, min_def] at result
  exact ⟨result, by norm_num [radius, max_def], by norm_num⟩

end

end NumSpec.Rigidity.Fourth
