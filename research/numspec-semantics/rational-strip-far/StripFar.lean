namespace NumSpec.Edge

-- Recover half of the square allowance in the width table.
private theorem stripFar_square {s t M : ℚ} (lt : s < t) (pos : 0 < M)
    (top : M < 10^32) (small : max |s| |t| ≤ 10)
    (gap : 7/4*M*(t-s) < 40*(1/(2 : ℚ)^214)*M^2) :
    |t*t-s*s|/4 ≤ 1/2000 := by
  have step : t-s < 8/(2 : ℚ)^106 := by
    apply lt_of_mul_lt_mul_left _ pos.le
    linarith only [gap, mul_lt_mul_of_pos_right top pos, pos]
  obtain ⟨bs, bt⟩ := max_le_iff.mp small
  have sum := (abs_add_le t s).trans (add_le_add bt bs)
  rw [show t*t-s*s = (t-s)*(t+s) by ring, abs_mul, abs_of_pos (sub_pos.mpr lt)]
  linarith only [step, mul_le_mul_of_nonneg_left sum (sub_nonneg.mpr lt.le)]

/-- Order of the rounded correction for centers in the inner half of the wider box. -/
theorem strip214_far {p : ℕ} (hp : 214 ≤ p) {r a s t c : ℚ}
    (ha : MarginState a) (hs : MarginState s) (ht : MarginState t) (hc : MarginState c)
    (lt : s < t) (hr : 0 < r) :
    let B := max |s| |t|
    let M := max B (max |a| |c|)
    r*M ≤ 33335/100000 → B ≤ M/2 →
    center214J p r a t c - center214J p r a s c ≤ t-s := by
  intro B M box far
  obtain ⟨st, ac⟩ := max_le_iff.mp (le_refl M)
  obtain ⟨sm, tm⟩ := max_le_iff.mp st
  obtain ⟨am, cm⟩ := max_le_iff.mp ac
  obtain ⟨coarse, fine⟩ := center214_far_change (a := a) (c := c) lt far
  have step := sub_nonneg.mpr lt.le
  have bound := mul_le_mul_of_nonneg_right box step
  by_cases gap : 40*(1/(2 : ℚ)^214)*M^2 ≤
      3*M*(t-s) - (center214Delta a t c - center214Delta a s c)
  · have lower := (abs_le.mp (center214_error hp ha hs hc hr am sm cm)).1
    have upper := (abs_le.mp (center214_error hp ha ht hc hr am tm cm)).2
    have change : center214Delta a t c - center214Delta a s c +
        36*(1/(2 : ℚ)^214)*M^2 ≤ 113/40*M*(t-s) := by linarith only [gap, coarse]
    linarith only [lower, upper, mul_le_mul_of_nonneg_left change hr.le, bound, step]
  have pos : 0 < M := by linarith only [lt, (abs_le.mp sm).1, (abs_le.mp tm).2]
  have top : M < 10^32 :=
    max_lt (max_lt (margin_size hs) (margin_size ht)) (max_lt (margin_size ha) (margin_size hc))
  have narrow : 7/4*M*(t-s) < 40*(1/(2 : ℚ)^214)*M^2 := by
    linarith only [coarse, lt_of_not_ge gap]
  obtain ⟨lo, hi, small, _⟩ := centerFar_scale hs ht lt pos top narrow
  have square := stripFar_square lt pos top small narrow
  have big : 100000 ≤ M := by linarith only [lo]
  have change := fine (by linarith only [small, big])
  obtain ⟨U, A, u, _, budget, width, diff⟩ :=
    center214_widths hp (fun h => RN_abs_pow (by omega) h) lo hi
  have cost : A ≤ 3 := by linarith only [hi, budget, u]
  -- Only the last component of the old endpoint estimate depends on the step.
  have half : r/2*M ≤ 1/3 := by linarith only [box]
  obtain ⟨bs, bt⟩ := max_le_iff.mp small
  obtain ⟨rs, ls, ds, _⟩ := centerFar_endpoint hp ha hs hc am sm cm bs
    (half_pos hr) half big hi cost width diff
  obtain ⟨rt, lft, dt, _⟩ := centerFar_endpoint hp ha ht hc am tm cm bt
    (half_pos hr) half big hi cost width diff
  have sums := centerFar_sums hp (d := t*t-s*s) (by ring) (by ring) rs rt ls lft
  have increase : center214D p a t c - center214D p a s c ≤
      M*(t-s) + 16247/10000 * (M / (2 : ℚ)^106) := by
    linarith only [(abs_le.mp dt).2, (abs_le.mp ds).1, sums, square, budget, change, hi]
  -- At the actual step the product still fits below 2^105.
  have product {b : ℚ} (hb : MarginState b) (bm : |b| ≤ M) (smallB : |b| ≤ 10) :
      |center214J p r a b c - r*center214D p a b c| ≤ 1/(16*(2 : ℚ)^106) := by
    obtain ⟨rl, rh, _⟩ := centerFar_face hp hb hc bm cm (Or.inl smallB) big width
    obtain ⟨ll, lh, _⟩ := centerFar_face hp ha hb am bm (Or.inr smallB) big width
    have de : |center214D p a b c - (verdictFluxPre p b c - verdictFluxPre p a b)| ≤ A/2 :=
      diff _ _ rl rh ll lh
    have large := pow_le_pow_left₀ (by norm_num) big 2
    have size : |center214D p a b c| ≤ 1003/1000*M^2 :=
      abs_le.mpr ⟨by linarith only [(abs_le.mp de).1, rl, lh, cost, large],
        by linarith only [(abs_le.mp de).2, rh, ll, cost, large]⟩
    unfold center214J
    refine (center214_cap hp (fun h => RN_abs_pow (by omega) h)
      (z := r*center214D p a b c) (w := 1/(8*(2 : ℚ)^106)) (-107)
      (by decide +kernel) ?_).trans_eq (by decide +kernel)
    rw [abs_mul, abs_of_pos hr]
    exact (mul_le_mul_of_nonneg_left size hr.le).trans (by
      linarith only [mul_le_mul_of_nonneg_right box pos.le, hi])
  linarith only [(abs_le.mp (product ht tm bt)).2, (abs_le.mp (product hs sm bs)).1,
    mul_le_mul_of_nonneg_left increase hr.le, bound, box, centerFar_grid hs ht lt, step]

end NumSpec.Edge
