namespace NumSpec.Edge

-- Pay for the increase in the step bound before charging both correction errors.
private theorem stripNear_large {p : ℕ} (hp : 214 ≤ p) {r a s t c M : ℚ}
    (ha : MarginState a) (hs : MarginState s) (ht : MarginState t) (hc : MarginState c)
    (lt : s < t) (hr : 0 < r) (am : |a| ≤ M) (sm : |s| ≤ M) (tm : |t| ≤ M) (cm : |c| ≤ M)
    (box : r*M ≤ (10:ℚ)^32/(3*10^32-2)) :
    let h := t-s
    let L := 3*M*h - (center214Delta a t c - center214Delta a s c)
    h^2/2 ≤ L → 100*(1/(2 : ℚ)^214)*M^2 ≤ L →
    center214J p r a t c - center214J p r a s c ≤ h := by
  intro h L floor large
  have cost : 2*M*h/10^32 ≤ L/2 + 11*(1/(2 : ℚ)^214)*M^2 := by
    linarith only [sq_nonneg (h/2 - 2*M/10^32), floor, sq_nonneg M]
  have reserve : 39*(1/(2 : ℚ)^214)*M^2 ≤ L - 2*M*h/10^32 := by
    linarith only [large, cost]
  have cap : r*(3*M*h - 2*M*h/10^32) ≤ h := by
    have bound := (le_div_iff₀ (by norm_num)).mp box
    linarith only [mul_le_mul_of_nonneg_right bound (sub_nonneg.mpr lt.le : 0 ≤ h)]
  have lower := (abs_le.mp (center214_error hp ha hs hc hr am sm cm)).1
  have upper := (abs_le.mp (center214_error hp ha ht hc hr am tm cm)).2
  unfold L at reserve
  linarith only [lower, upper, cap, mul_le_mul_of_nonneg_left reserve hr.le,
    mul_nonneg hr.le (sq_nonneg M)]

private theorem stripNear_budget {M h L : ℚ} (pos : 0 < M) (step : 0 < h)
    (rel : M < 2 * 10^32 * h) (small : L < 100*(1/(2 : ℚ)^214)*M^2) :
    L < M * (M / 10^62) ∧ L < M * (h / 10^29) := by
  have coeff : 100*(1/(2 : ℚ)^214) ≤ 1/10^62 := by decide +kernel
  have first : L < M * (M / 10^62) :=
    small.trans_le ((mul_le_mul_of_nonneg_right coeff (sq_nonneg M)).trans_eq (by ring))
  exact ⟨first, first.trans (mul_lt_mul_of_pos_left (by linarith only [rel, step]) pos)⟩

/-- Near-center correction order at the compact CFL limit, given integer grid order. -/
theorem strip214_near {p : ℕ} (hp : 214 ≤ p)
    (grid : ∀ {r a s t c : ℚ},
      (∃ n : ℤ, a = (n : ℚ)) → (∃ n : ℤ, s = (n : ℚ)) →
      (∃ n : ℤ, t = (n : ℚ)) → (∃ n : ℤ, c = (n : ℚ)) →
      s < t → (10 : ℚ)^28 < t → t ≤ 102/100 * (10 : ℚ)^32 →
      99/100*t < s → a < -(99/100)*t → c < -(99/100)*t →
      |a| ≤ s → |c| ≤ s → 0 < r →
      r*t ≤ (10:ℚ)^32/(3*10^32-2) → t ≤ 10^32*(t-s) →
      center214GridStep p r a t c - center214GridStep p r a s c ≤ t-s)
    {r a s t c : ℚ}
    (ha : MarginState a) (hs : MarginState s) (ht : MarginState t) (hc : MarginState c)
    (lt : s < t) (hr : 0 < r) :
    let B := max |s| |t|
    let M := max B (max |a| |c|)
    r*M ≤ (10:ℚ)^32/(3*10^32-2) → M/2 < B → 0 ≤ s+t →
    center214J p r a t c - center214J p r a s c ≤ t-s := by
  intro B M box near orient
  obtain ⟨bm, ac⟩ := max_le_iff.mp (le_refl M)
  obtain ⟨sm, tm⟩ := max_le_iff.mp bm
  obtain ⟨am, cm⟩ := max_le_iff.mp ac
  have top := (le_abs_self t).trans tm
  have step := sub_pos.mpr lt
  let L := 3*M*(t-s) - (center214Delta a t c - center214Delta a s c)
  let E (y : ℚ) := 3*M*(t-s) - (threeG t y - threeG s y)
  have sum : 2*L = E a + E c := by
    unfold E L
    linarith only [center214_change a s t c]
  have lower {y : ℚ} (ym : |y| ≤ M) : (t-s)*(M-(s+t)/2) ≤ E y := by
    have h := margin_neighbor lt sm tm ym
    rw [abs_of_nonneg (div_nonneg orient (by norm_num))] at h
    unfold E
    linarith only [h]
  have floor : (t-s)^2/2 ≤ (t-s)*(M-(s+t)/2) := by
    linarith only [mul_le_mul_of_nonneg_left top step.le]
  rcases le_or_gt (100*(1/(2 : ℚ)^214)*M^2) L with large | small
  · exact stripNear_large hp ha hs ht hc lt hr am sm tm cm box
      (by linarith only [floor, lower am, lower cm, sum]) large
  have pos : 0 < t := by linarith only [lt, orient]
  have spacing := (margin_spacing hs ht lt).2
  obtain ⟨first, second⟩ := stripNear_budget (pos.trans_le top) step
    (by linarith only [near, spacing]) small
  have mid : M-(s+t)/2 < M/10^29 := by
    apply lt_of_mul_lt_mul_left _ step.le
    linarith only [lower am, lower cm, sum, second]
  have high : 99/100*M < s := by linarith only [mid, top, pos]
  have tiny : t-s < M/10^28 := by linarith only [mid, top, pos]
  have nonneg := (div_nonneg (sq_nonneg (t-s)) (by norm_num : (0 : ℚ) ≤ 2)).trans floor
  obtain ⟨left, sa⟩ := center214_neighbor hs ha lt (pos.trans_le top) high top am first second
    (show E a ≤ 2*L by linarith only [sum, nonneg, lower cm])
  obtain ⟨right, sc⟩ := center214_neighbor hs hc lt (pos.trans_le top) high top cm first second
    (show E c ≤ 2*L by linarith only [sum, nonneg, lower am])
  have tm' : |t| ≤ t := (abs_of_pos pos).le
  have sm' : |s| ≤ t := abs_le.mpr ⟨by linarith only [orient], lt.le⟩
  have eq : M = t := le_antisymm
    (max_le (max_le sm' tm') ((max_le sa sc).trans lt.le)) top
  rw [eq] at box high left right tiny
  have la : 99/100*t ≤ |a| := by linarith only [left, neg_le_abs a]
  have lc : 99/100*t ≤ |c| := by linarith only [right, neg_le_abs c]
  have ls := high.le.trans (le_abs_self s)
  have tl : 99/100*t ≤ |t| := by linarith only [pos, le_abs_self t]
  obtain ⟨k, ia, is', it, ic, hi⟩ := centerNear_grid ha hs ht hc la ls tl lc
  let d := (2 : ℚ)^k
  have hd : 0 < d := by positivity
  have low {x : ℚ} (h : 99/100*t ≤ |x|) : 9*t/10 ≤ |x| := by linarith only [h, pos]
  rw [centerNear_exact hp ha ht hc (sa.trans lt.le) tm' (sc.trans lt.le) (low la) (low tl) (low lc),
    centerNear_exact hp ha hs hc (sa.trans lt.le) sm' (sc.trans lt.le) (low la) (low ls) (low lc)]
  have scaled : d*t ≤ 10^32*(d*t-d*s) := by
    have bound := (le_abs_self t).trans ((le_max_right _ _).trans spacing)
    linarith only [mul_le_mul_of_nonneg_left bound hd.le]
  have box' : r/d * (d*t) ≤ (10:ℚ)^32/(3*10^32-2) := by
    rwa [← mul_assoc, div_mul_cancel₀ _ hd.ne']
  have magn {x : ℚ} (h : |x| ≤ s) : |d*x| ≤ d*s := by
    rw [abs_mul, abs_of_pos hd]
    exact mul_le_mul_of_nonneg_left h hd.le
  have order := grid ia is' it ic (mul_lt_mul_of_pos_left lt hd)
    (centerNear_lower hd lt tiny is' it) hi
    (by linarith only [mul_lt_mul_of_pos_left high hd])
    (by linarith only [mul_lt_mul_of_pos_left left hd])
    (by linarith only [mul_lt_mul_of_pos_left right hd])
    (magn sa) (magn sc) (div_pos hr hd) box' scaled
  rw [centerNear_scale hp hd (k := k) rfl, centerNear_scale hp hd (k := k) rfl,
    ← mul_sub, ← mul_sub] at order
  exact (mul_le_mul_iff_right₀ hd).mp order

end NumSpec.Edge
