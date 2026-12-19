namespace NumSpec.Edge

-- Count a strict step in units of the finest possible compact grid.
private theorem flux214_step {s t : ℚ} (hs : MarginState s) (ht : MarginState t)
    (lt : s < t) : 1 / (2 : ℚ)^106 ≤ t - s := by
  have divides {x : ℚ} (hx : MarginState x) : x.den ∣ 2^106 := by
    obtain ⟨i, hi⟩ := hx.2.2
    have bound := hx.2.1.trans (show 10^32 < 2^107 by decide)
    rw [hi] at bound ⊢
    exact pow_dvd_pow _ (Nat.le_of_lt_succ ((pow_lt_pow_iff_right₀ (by decide : 1 < 2)).mp bound))
  obtain ⟨m, hm⟩ := margin_grid (divides hs)
  obtain ⟨n, hn⟩ := margin_grid (divides ht)
  simp only [Nat.cast_pow, Nat.cast_ofNat] at hm hn
  have ord := mul_lt_mul_of_pos_right lt (by positivity : (0 : ℚ) < 2^106)
  rw [hm, hn] at ord
  have ints : m < n := by exact_mod_cast ord
  rw [div_le_iff₀ (by positivity), sub_mul, hm, hn]
  exact_mod_cast (show (1 : ℤ) ≤ n - m by omega)

private theorem flux214_quadratic {s t : ℚ} (y : ℚ) (lt : s < t) :
    (t-s)^2 / 8 ≤ eval t y Paper.localFlux - eval s y Paper.localFlux := by
  have extra := mul_nonneg (sub_nonneg.mpr lt.le)
    (sub_nonneg.mpr (le_max_left (max |s| |t|) |y|))
  linarith only [margin_residual y lt, margin_signed_square (k := |y|) lt, extra]

-- Away from the join, factor the increment of the signed square.
private theorem flux214_linear {s t y L : ℚ} (lt : s < t) (hl : 0 ≤ L)
    (side : L ≤ s + |y| ∨ t + |y| ≤ -L) :
    (t-s)*L/2 ≤ eval t y Paper.localFlux - eval s y Paper.localFlux := by
  have factor : (t + |y|) * |t + (|y|)| - (s + |y|) * |s + (|y|)| =
      (t-s) * (|s + (|y|)| + |t + (|y|)|) := by
    rcases side with h | h
    · rw [abs_of_nonneg (hl.trans h), abs_of_nonneg (show 0 ≤ t + |y| by linarith)]
      ring
    · rw [abs_of_nonpos (h.trans (neg_nonpos.mpr hl)),
        abs_of_nonpos (show s + |y| ≤ 0 by linarith)]
      ring
  have lower : 2*L ≤ |s + (|y|)| + |t + (|y|)| := by
    rcases side with h | h
    · linarith only [lt, h, le_abs_self (s + |y|), le_abs_self (t + |y|)]
    · linarith only [lt, h, neg_le_abs (s + |y|), neg_le_abs (t + |y|)]
  linarith only [margin_residual y lt, factor, mul_le_mul_of_nonneg_left lower
    (sub_nonneg.mpr lt.le)]

private theorem flux214_separation {s t y M : ℚ} (lt : s < t)
    (top : M = max (max |s| |t|) |y|)
    (apart : ¬ (9*M/10 ≤ |s| ∧ 9*M/10 ≤ |t| ∧ 9*M/10 ≤ |y|)) :
    (t-s)*M/800 ≤ eval t y Paper.localFlux - eval s y Paper.localFlux := by
  have nn : 0 ≤ M := (abs_nonneg y).trans ((le_max_right _ _).trans top.ge)
  rcases le_or_gt (M/100) (t-s) with wide | narrow
  · linarith only [flux214_quadratic y lt, mul_le_mul_of_nonneg_left wide
      (sub_nonneg.mpr lt.le)]
  have side : 9*M/100 ≤ s + |y| ∨ t + |y| ≤ -(9*M/100) := by
    rcases le_max_iff.mp top.le with moving | fixed
    · have dist := abs_sub_abs_le_abs_sub t s
      have rev := abs_sub_abs_le_abs_sub s t
      rw [abs_of_pos (sub_pos.mpr lt)] at dist
      rw [abs_sub_comm, abs_of_pos (sub_pos.mpr lt)] at rev
      have both : 99*M/100 ≤ |s| ∧ 99*M/100 ≤ |t| := by
        rcases le_max_iff.mp moving with h | h <;> constructor <;> linarith
      have small : |y| < 9*M/10 := lt_of_not_ge fun h =>
        apart ⟨by linarith [both.1], by linarith [both.2], h⟩
      rcases le_abs.mp both.1 with pos | neg
      · left
        linarith [abs_nonneg y]
      · right
        rcases le_abs.mp both.2 with pos | neg' <;> linarith
    · left
      by_contra! h
      exact apart ⟨by linarith [neg_le_abs s], by linarith [neg_le_abs t], by linarith⟩
  linarith only [flux214_linear lt (by positivity) side, mul_nonneg (sub_nonneg.mpr lt.le) nn]

-- Keep the moving bound B separate so the charge is small when the fixed input dominates.
private theorem flux214_charge {x y B M : ℚ} (hx : |x| ≤ B) (hb : B ≤ M) (hy : |y| ≤ M) :
    (x^2+y^2)/4 + max |x| |y| * |y-x| / 2 ≤ (B^2+M^2)/4 + M*(M+B)/2 := by
  have xx := pow_le_pow_left₀ (abs_nonneg x) hx 2
  have yy := pow_le_pow_left₀ (abs_nonneg y) hy 2
  rw [sq_abs] at xx yy
  have diff := (abs_sub y x).trans (add_le_add hy hx)
  have prod := mul_le_mul (max_le (hx.trans hb) hy) diff (abs_nonneg _)
    ((abs_nonneg y).trans hy)
  linarith only [xx, yy, prod]

private theorem flux214_compare {p : ℕ} (hp : 214 ≤ p) {x y u v e : ℚ}
    (left : |u-x| ≤ e) (right : |v-y| ≤ e) (gap : 2*e ≤ y-x) :
    RN p u ≤ RN p v := by
  by_cases high : 219 ≤ p
  · exact verdict_compare high left right gap
  apply RN_monotone p (by omega)
  linarith only [(abs_le.mp left).2, (abs_le.mp right).1, gap]

private theorem flux214_first {p : ℕ} (hp : 214 ≤ p)
    (err : ∀ {x y : ℚ}, MarginState x → MarginState y →
      |verdictFluxPre p x y - eval x y Paper.localFlux| ≤
        (1 / (2 : ℚ)^214) * ((x^2+y^2)/4 + max |x| |y| * |y-x| / 2))
    (close : ∀ {x y M : ℚ}, MarginState x → MarginState y → |x| ≤ M → |y| ≤ M →
      9*M/10 ≤ |x| → 9*M/10 ≤ |y| → verdictFluxPre p x y = eval x y Paper.localFlux)
    {s t y : ℚ} (hs : MarginState s) (ht : MarginState t) (hy : MarginState y) (le : s ≤ t) :
    evalRounded p s y Paper.localFlux ≤ evalRounded p t y Paper.localFlux := by
  rcases le.eq_or_lt with rfl | lt
  · exact le_rfl
  let M := max (max |s| |t|) |y|
  have sm : |s| ≤ M := le_max_of_le_left (le_max_left _ _)
  have tm : |t| ≤ M := le_max_of_le_left (le_max_right _ _)
  have ym : |y| ≤ M := le_max_right _ _
  have nn := (abs_nonneg y).trans ym
  change RN p (verdictFluxPre p s y) ≤ RN p (verdictFluxPre p t y)
  have pay {B : ℚ} (sb : |s| ≤ B) (tb : |t| ≤ B) (bm : B ≤ M)
      (gap : 2 * ((1 / (2 : ℚ)^214) * ((B^2+M^2)/4 + M*(M+B)/2)) ≤
        eval t y Paper.localFlux - eval s y Paper.localFlux) :
      RN p (verdictFluxPre p s y) ≤ RN p (verdictFluxPre p t y) :=
    flux214_compare hp
      ((err hs hy).trans (mul_le_mul_of_nonneg_left (flux214_charge sb bm ym) (by positivity)))
      ((err ht hy).trans (mul_le_mul_of_nonneg_left (flux214_charge tb bm ym) (by positivity)))
      gap
  by_cases tiny : max |s| |t| ≤ M/100
  · obtain ⟨sb, tb⟩ := max_le_iff.mp tiny
    apply pay sb tb (by linarith)
    have fixed : M ≤ |y| := by
      rcases le_max_iff.mp (show M ≤ max (max |s| |t|) |y| from le_rfl) with h | h
      · linarith [abs_nonneg y]
      · exact h
    have side : 99*M/100 ≤ s + |y| := by linarith [(abs_le.mp sb).1]
    have gain := flux214_linear lt (by positivity : 0 ≤ 99*M/100) (Or.inl side)
    have top : M ≤ 10^32 := fixed.trans (margin_size hy).le
    linarith only [gain, mul_le_mul_of_nonneg_right (flux214_step hs ht lt) nn,
      mul_le_mul_of_nonneg_right top nn, nn]
  by_cases near : 9*M/10 ≤ |s| ∧ 9*M/10 ≤ |t| ∧ 9*M/10 ≤ |y|
  · rw [close hs hy sm ym near.1 near.2.2, close ht hy tm ym near.2.1 near.2.2]
    apply RN_monotone p (by omega)
    linarith only [flux214_quadratic y lt, sq_nonneg (t-s)]
  apply pay sm tm le_rfl
  have relative := (lt_of_not_ge tiny).le.trans (margin_spacing hs ht lt).2
  have gain := flux214_separation lt rfl near
  linarith only [gain, mul_le_mul_of_nonneg_right relative nn, sq_nonneg M]

/-- Both flux orders use the two local estimates at just the precision being compared. -/
theorem flux214_order {p : ℕ} (hp : 214 ≤ p)
    (err : ∀ {x y : ℚ}, MarginState x → MarginState y →
      |verdictFluxPre p x y - eval x y Paper.localFlux| ≤
        (1 / (2 : ℚ)^214) * ((x^2+y^2)/4 + max |x| |y| * |y-x| / 2))
    (close : ∀ {x y M : ℚ}, MarginState x → MarginState y → |x| ≤ M → |y| ≤ M →
      9*M/10 ≤ |x| → 9*M/10 ≤ |y| → verdictFluxPre p x y = eval x y Paper.localFlux)
    {s t y : ℚ} (hs : MarginState s) (ht : MarginState t) (hy : MarginState y) (le : s ≤ t) :
    evalRounded p s y Paper.localFlux ≤ evalRounded p t y Paper.localFlux ∧
    evalRounded p y t Paper.localFlux ≤ evalRounded p y s Paper.localFlux := by
  have neg {x : ℚ} (hx : MarginState x) : MarginState (-x) := by
    simpa [MarginState, DyadicField] using hx
  have reflect (x : ℚ) :
      evalRounded p y x Paper.localFlux = evalRounded p (-x) (-y) Paper.localFlux := by
    change RN p (verdictFluxPre p y x) = RN p (verdictFluxPre p (-x) (-y))
    rw [verdictFluxPre, verdictFluxPre, neg_mul_neg, neg_mul_neg, abs_neg, abs_neg,
      neg_sub_neg, max_comm, add_comm]
  refine ⟨flux214_first hp err close hs ht hy le, ?_⟩
  rw [reflect t, reflect s]
  exact flux214_first hp err close (neg ht) (neg hs) (neg hy) (neg_le_neg le)

/-- Increasing either or both neighbors at a fixed center needs no step size bound. -/
theorem flux214_outer {p : ℕ} (hp : 214 ≤ p)
    (err : ∀ {x y : ℚ}, MarginState x → MarginState y →
      |verdictFluxPre p x y - eval x y Paper.localFlux| ≤
        (1 / (2 : ℚ)^214) * ((x^2+y^2)/4 + max |x| |y| * |y-x| / 2))
    (close : ∀ {x y M : ℚ}, MarginState x → MarginState y → |x| ≤ M → |y| ≤ M →
      9*M/10 ≤ |x| → 9*M/10 ≤ |y| → verdictFluxPre p x y = eval x y Paper.localFlux)
    {a b c d e r : ℚ} (ha : MarginState a) (hb : MarginState b) (hc : MarginState c)
    (hd : MarginState d) (he : MarginState e) (ad : a ≤ d) (ce : c ≤ e) (hr : 0 < r) :
    HRounded p Paper.localFlux r (a,b,c) ≤ HRounded p Paper.localFlux r (d,b,e) := by
  have left := (flux214_order hp err close ha hd hb ad).1
  have right := (flux214_order hp err close hc he hb ce).2
  have mono := RN_monotone p (by omega)
  exact mono (sub_le_sub le_rfl (mono (mul_le_mul_of_nonneg_left
    (mono (sub_le_sub right left)) hr.le)))

end NumSpec.Edge
