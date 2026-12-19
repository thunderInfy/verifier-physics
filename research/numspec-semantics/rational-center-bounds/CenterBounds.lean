namespace NumSpec.Edge

/-- Rounded flux difference before multiplication by the step. -/
def center214D (p : ℕ) (a b c : ℚ) : ℚ :=
  RN p (evalRounded p b c Paper.localFlux - evalRounded p a b Paper.localFlux)

/-- Rounded correction subtracted from the center. -/
def center214J (p : ℕ) (r a b c : ℚ) : ℚ := RN p (r * center214D p a b c)

theorem center214_pre {p : ℕ} (hp : 214 ≤ p) {x y : ℚ}
    (hx : MarginState x) (hy : MarginState y) :
    verdictFluxPre p x y =
      RN p (x*x+y*y)/4 - RN p (max |x| |y| * (y-x))/2 := by
  simpa only [sq] using fluxGrid_pre hp hx hy

theorem center214_face {p : ℕ} (hp : 214 ≤ p) {x y M : ℚ}
    (hx : MarginState x) (hy : MarginState y) (xm : |x| ≤ M) (ym : |y| ≤ M) :
    |verdictFluxPre p x y - eval x y Paper.localFlux| ≤ 3/2 * (1/(2 : ℚ)^214) * M^2 := by
  have squares : x^2 + y^2 ≤ M^2 + M^2 := by
    simpa only [sq_abs] using add_le_add (pow_le_pow_left₀ (abs_nonneg _) xm 2)
      (pow_le_pow_left₀ (abs_nonneg _) ym 2)
  have jump := mul_le_mul (max_le xm ym) ((abs_sub y x).trans (add_le_add ym xm))
    (abs_nonneg _) ((abs_nonneg x).trans xm)
  have cost : (x^2+y^2)/4 + max |x| |y| * |y-x| / 2 ≤ 3/2 * M^2 := by
    linarith only [squares, jump]
  exact (flux214_error hp hx hy).trans
    ((mul_le_mul_of_nonneg_left cost (by positivity : 0 ≤ 1/(2 : ℚ)^214)).trans_eq (by ring))

private theorem center214_round {p : ℕ} (hp : 214 ≤ p) {z B : ℚ} (hz : |z| ≤ B) :
    |RN p z - z| ≤ (1/(2 : ℚ)^214) * B :=
  (RN_relative p (by omega) z).trans (mul_le_mul
    (one_div_le_one_div_of_le (by positivity) (pow_le_pow_right₀ (by decide) hp))
    hz (abs_nonneg _) (by positivity))

/-- Error and magnitude after the final flux rounding. -/
theorem center214_flux {p : ℕ} (hp : 214 ≤ p) {x y M : ℚ}
    (hx : MarginState x) (hy : MarginState y) (xm : |x| ≤ M) (ym : |y| ≤ M) :
    |evalRounded p x y Paper.localFlux - eval x y Paper.localFlux| ≤ 4*(1/(2 : ℚ)^214)*M^2 ∧
    |evalRounded p x y Paper.localFlux| ≤ 2*M^2 := by
  have size {z : ℚ} (err : |z - eval x y Paper.localFlux| ≤ 4*(1/(2 : ℚ)^214)*M^2) :
      |z| ≤ 2*M^2 := by
    calc
      _ = |z - eval x y Paper.localFlux + eval x y Paper.localFlux| := by rw [sub_add_cancel]
      _ ≤ _ := abs_add_le _ _
      _ ≤ 4*(1/(2 : ℚ)^214)*M^2 + 3*M^2/2 := add_le_add err (sharp_flux xm ym)
      _ ≤ _ := by linarith only [sq_nonneg M]
  have face := center214_face hp hx hy xm ym
  have pre := size (z := verdictFluxPre p x y) (by linarith only [face, sq_nonneg M])
  have err : |RN p (verdictFluxPre p x y) - eval x y Paper.localFlux| ≤
      4*(1/(2 : ℚ)^214)*M^2 := by
    apply (abs_sub_le _ (verdictFluxPre p x y) _).trans
    exact (add_le_add (center214_round hp pre) face).trans (by linarith only [sq_nonneg M])
  exact ⟨err, size err⟩

/-- Both faces and one rounded subtraction. -/
theorem center214_diff {p : ℕ} (hp : 214 ≤ p) {a b c M : ℚ}
    (ha : MarginState a) (hb : MarginState b) (hc : MarginState c)
    (am : |a| ≤ M) (bm : |b| ≤ M) (cm : |c| ≤ M) :
    |center214D p a b c - center214Delta a b c| ≤ 12*(1/(2 : ℚ)^214)*M^2 ∧
    |center214D p a b c| ≤ 5*M^2 := by
  obtain ⟨right, rs⟩ := center214_flux hp hb hc bm cm
  obtain ⟨left, ls⟩ := center214_flux hp ha hb am bm
  let d := evalRounded p b c Paper.localFlux - evalRounded p a b Paper.localFlux
  have size : |d| ≤ 2*M^2 + 2*M^2 := (abs_sub _ _).trans (add_le_add rs ls)
  have rnd := center214_round hp size
  constructor
  · apply (abs_sub_le _ d _).trans
    unfold d center214Delta
    rw [sub_sub_sub_comm (evalRounded p b c Paper.localFlux)]
    exact (add_le_add rnd ((abs_sub _ _).trans (add_le_add right left))).trans_eq (by ring)
  · change |RN p d| ≤ _
    calc
      _ = |RN p d - d + d| := by rw [sub_add_cancel]
      _ ≤ _ := abs_add_le _ _
      _ ≤ _ := add_le_add rnd size
      _ ≤ _ := by linarith only [sq_nonneg M]

theorem center214_error {p : ℕ} (hp : 214 ≤ p) {r a b c M : ℚ}
    (ha : MarginState a) (hb : MarginState b) (hc : MarginState c) (hr : 0 < r)
    (am : |a| ≤ M) (bm : |b| ≤ M) (cm : |c| ≤ M) :
    |center214J p r a b c - r * center214Delta a b c| ≤ 18*r*(1/(2 : ℚ)^214)*M^2 := by
  obtain ⟨diff, size⟩ := center214_diff hp ha hb hc am bm cm
  have prod : |r * center214D p a b c| ≤ r * (5*M^2) := by
    rw [abs_mul, abs_of_pos hr]
    exact mul_le_mul_of_nonneg_left size hr.le
  apply (abs_sub_le _ (r * center214D p a b c) _).trans
  rw [← mul_sub, abs_mul, abs_of_pos hr]
  exact (add_le_add (center214_round hp prod) (mul_le_mul_of_nonneg_left diff hr.le)).trans
    (by linarith only [mul_nonneg hr.le (sq_nonneg M)])

theorem center214_large_gap {p : ℕ} (hp : 214 ≤ p) {r a s t c : ℚ}
    (ha : MarginState a) (hs : MarginState s) (ht : MarginState t) (hc : MarginState c)
    (lt : s < t) (hr : 0 < r) :
    let M := max (max |s| |t|) (max |a| |c|)
    r*M ≤ 1/3 →
    40*(1/(2 : ℚ)^214)*M^2 ≤ 3*M*(t-s) - (center214Delta a t c - center214Delta a s c) →
    center214J p r a t c - center214J p r a s c ≤ t-s := by
  intro M box gap
  obtain ⟨st, ac⟩ := max_le_iff.mp (le_refl M)
  obtain ⟨sm, tm⟩ := max_le_iff.mp st
  obtain ⟨am, cm⟩ := max_le_iff.mp ac
  have lower := (abs_le.mp (center214_error hp ha hs hc hr am sm cm)).1
  have upper := (abs_le.mp (center214_error hp ha ht hc hr am tm cm)).2
  linarith only [lower, upper, mul_le_mul_of_nonneg_left gap hr.le,
    mul_le_mul_of_nonneg_right box (sub_nonneg.mpr lt.le), mul_nonneg hr.le (sq_nonneg M)]

end NumSpec.Edge
