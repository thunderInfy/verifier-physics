namespace NumSpec.Edge

section VerdictErrors

/-- The two rounded branches before the flux subtraction is rounded. -/
def verdictFluxPre (p : ℕ) (x y : ℚ) : ℚ :=
  RN p (RN p (1/4) * RN p (RN p (x*x) + RN p (y*y))) -
    RN p (RN p (1/2) * RN p (max |x| |y| * RN p (y-x)))

/-- The exact center minus the rounded change, before rounding the update. -/
def verdictUpdatePre (p : ℕ) (r a b c : ℚ) : ℚ :=
  b - RN p (r * RN p (evalRounded p b c Paper.localFlux - evalRounded p a b Paper.localFlux))

/-- Absolute error budget for a rounded value w with exact counterpart z. -/
private def VerdictBound (k n : ℕ) (B z w : ℚ) : Prop :=
  |z| ≤ B ∧ |w - z| ≤ n * (9/8 * (1 / (2 : ℚ)^k)) * B

variable {k n p : ℕ} {B C z w y v : ℚ}

private theorem VerdictBound.input (hz : |z| ≤ B) : VerdictBound k 0 B z z :=
  ⟨hz, by simp⟩

private theorem VerdictBound.add (h : VerdictBound k n B z w) (g : VerdictBound k n C y v) :
    VerdictBound k n (B+C) (z+y) (w+v) := by
  refine ⟨(abs_add_le _ _).trans (add_le_add h.1 g.1), ?_⟩
  rw [show w+v-(z+y) = (w-z)+(v-y) by ring, mul_add]
  exact (abs_add_le _ _).trans (add_le_add h.2 g.2)

private theorem VerdictBound.sub (h : VerdictBound k n B z w) (g : VerdictBound k n C y v) :
    VerdictBound k n (B+C) (z-y) (w-v) := by
  refine ⟨(abs_sub _ _).trans (add_le_add h.1 g.1), ?_⟩
  rw [show w-v-(z-y) = (w-z)-(v-y) by ring, mul_add]
  exact (abs_sub _ _).trans (add_le_add h.2 g.2)

private theorem VerdictBound.scale (h : VerdictBound k n B z w) (hy : |y| ≤ C) :
    VerdictBound k n (C*B) (y*z) (y*w) := by
  have nn := (abs_nonneg y).trans hy
  constructor
  · rw [abs_mul]
    exact mul_le_mul hy h.1 (abs_nonneg _) nn
  · rw [← mul_sub, abs_mul, mul_left_comm]
    exact mul_le_mul hy h.2 (abs_nonneg _) nn

private theorem VerdictBound.round (h : VerdictBound k n B z w) (hk : 219 ≤ k) (hp : k ≤ p)
    (rel : ∀ t : ℚ, |RN p t - t| ≤ (1 / (2 : ℚ)^p) * |t|) (hn : n ≤ 6) :
    VerdictBound k (n+1) B z (RN p w) := by
  have cap : 1 / (2 : ℚ)^p ≤ (1 / (2 : ℚ)^k) :=
    one_div_le_one_div_of_le (by positivity) (pow_le_pow_right₀ (by decide) hp)
  have base : 1 / (2 : ℚ)^k ≤ 1 / (2 : ℚ)^219 :=
    one_div_le_one_div_of_le (by positivity) (pow_le_pow_right₀ (by decide) hk)
  have small : (n : ℚ) * (9/8 * (1 / (2 : ℚ)^k)) ≤ 1/8 :=
    (mul_le_mul_of_nonneg_right (show (n : ℚ) ≤ 6 by exact_mod_cast hn)
      (by positivity : 0 ≤ (9/8 * (1 / (2 : ℚ)^k)))).trans
      ((mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left base (by norm_num : (0 : ℚ) ≤ 9/8))
        (by norm_num : (0 : ℚ) ≤ 6)).trans (by decide +kernel))
  have nn := (abs_nonneg z).trans h.1
  have size : |w| ≤ 9/8 * B := calc
    |w| = |w-z+z| := by rw [sub_add_cancel]
    _ ≤ |w-z| + |z| := abs_add_le _ _
    _ ≤ 1/8 * B + B := add_le_add (h.2.trans (mul_le_mul_of_nonneg_right small nn)) h.1
    _ = _ := by ring
  refine ⟨h.1, (abs_sub_le _ w _).trans ?_⟩
  have err := (rel w).trans (mul_le_mul cap size (abs_nonneg _) (by positivity))
  exact (add_le_add err h.2).trans_eq (by push_cast; ring)

private theorem verdict_flux_pre_bound (hk : 219 ≤ k) (hp : k ≤ p)
    (rel : ∀ t : ℚ, |RN p t - t| ≤ (1 / (2 : ℚ)^p) * |t|) {x M : ℚ}
    (hx : |x| ≤ M) (hy : |y| ≤ M) :
    VerdictBound k 3 (3 * M^2 / 2) (eval x y Paper.localFlux)
      (verdictFluxPre p x y) := by
  have unit (j : ℕ) : RN p (1 / 2^j) = 1 / 2^j := by
    have small : (1 : ℤ).natAbs < 2^p :=
      lt_of_lt_of_le (by decide : (1 : ℤ).natAbs < 2^1) (Nat.pow_le_pow_right (by decide) (by omega))
    simpa only [Int.cast_one] using RN_fixed_scaled_int (by omega : 3 ≤ p) 1 j small
  have quarter := unit 2
  have half := unit 1
  norm_num at quarter half
  have xx := ((VerdictBound.input hx).scale hx).round hk hp rel (by decide)
  have yy := ((VerdictBound.input hy).scale hy).round hk hp rel (by decide)
  have sum := (xx.add yy).round hk hp rel (by decide)
  have avg := (sum.scale (by norm_num : |(1/4 : ℚ)| ≤ 1/4)).round hk hp rel (by decide)
  have jump := ((VerdictBound.input hy).sub (VerdictBound.input hx)).round hk hp rel (by decide)
  have speed : |(max |x| |y|)| ≤ M := by
    rw [abs_of_nonneg (le_max_of_le_left (abs_nonneg x))]
    exact max_le hx hy
  have prod := (jump.scale speed).round hk hp rel (by decide)
  have loss := (prod.scale (by norm_num : |(1/2 : ℚ)| ≤ 1/2)).round hk hp rel (by decide)
  have flux := avg.sub loss
  rw [show 1/4 * (M*M + M*M) + 1/2 * (M*(M+M)) = 3 * M^2 / 2 by ring] at flux
  simp only [Paper.localFlux, Paper.rusanov, verdictFluxPre, eval, Rat.cast_id, pow_two, quarter, half]
  simpa only [pow_two] using flux

theorem verdict_flux_pre_error (hp : 219 ≤ p)
    (rel : ∀ z : ℚ, |RN p z - z| ≤ (1 / (2 : ℚ)^p) * |z|) {x y M : ℚ}
    (hx : |x| ≤ M) (hy : |y| ≤ M) :
    |verdictFluxPre p x y - eval x y Paper.localFlux| ≤ 81/16 * (1/(2:ℚ)^219) * M^2 :=
  (verdict_flux_pre_bound le_rfl hp rel hx hy).2.trans_eq (by push_cast; ring)

private theorem verdict_flux_bound (hk : 219 ≤ k) (hp : k ≤ p)
    (rel : ∀ z : ℚ, |RN p z - z| ≤ (1 / (2 : ℚ)^p) * |z|) {x M : ℚ}
    (hx : |x| ≤ M) (hy : |y| ≤ M) :
    VerdictBound k 4 (3 * M^2 / 2) (eval x y Paper.localFlux)
      (evalRounded p x y Paper.localFlux) :=
  (verdict_flux_pre_bound hk hp rel hx hy).round hk hp rel (by decide)

theorem verdict_flux_error (hp : 221 ≤ p)
    (rel : ∀ z : ℚ, |RN p z - z| ≤ (1 / (2 : ℚ)^p) * |z|) {x y M : ℚ}
    (hx : |x| ≤ M) (hy : |y| ≤ M) :
    |evalRounded p x y Paper.localFlux - eval x y Paper.localFlux| ≤ 8 * (1/(2:ℚ)^221) * M^2 := by
  apply (verdict_flux_bound (by decide) hp rel hx hy).2.trans
  calc
    _ = 27/4 * (1 / (2 : ℚ)^221) * M^2 := by push_cast; ring
    _ ≤ _ := mul_le_mul_of_nonneg_right
      (mul_le_mul_of_nonneg_right (by norm_num : (27 : ℚ)/4 ≤ 8) (by positivity)) (sq_nonneg M)

/-- The center is exact, so doubling the magnitude budget halves the error coefficient. -/
private theorem VerdictBound.center (h : VerdictBound k 6 B z w) {b M : ℚ}
    (hb : |b| ≤ M) (size : B ≤ M) : VerdictBound k 3 (2*M) (b-z) (b-w) := by
  constructor
  · exact (abs_sub _ _).trans ((add_le_add hb (h.1.trans size)).trans_eq (two_mul M).symm)
  · rw [sub_sub_sub_cancel_left, abs_sub_comm]
    exact (h.2.trans (mul_le_mul_of_nonneg_left size (by positivity))).trans_eq (by push_cast; ring)

private theorem verdict_update_pre_bound (hk : 219 ≤ k) (hp : k ≤ p)
    (rel : ∀ z : ℚ, |RN p z - z| ≤ (1 / (2 : ℚ)^p) * |z|) {a b c r M : ℚ}
    (ha : |a| ≤ M) (hb : |b| ≤ M) (hc : |c| ≤ M) (hr : 0 < r) (box : r*M ≤ 1/3) :
    VerdictBound k 3 (2*M) (H Paper.localFlux r (a,b,c)) (verdictUpdatePre p r a b c) := by
  have right := verdict_flux_bound hk hp rel hb hc
  have left := verdict_flux_bound hk hp rel ha hb
  have diff := (right.sub left).round hk hp rel (by decide)
  have step := (diff.scale (abs_of_pos hr).le).round hk hp rel (by decide)
  have size : r * (3 * M^2 / 2 + 3 * M^2 / 2) ≤ M := calc
    _ = r*M * (3*M) := by ring
    _ ≤ 1/3 * (3*M) := mul_le_mul_of_nonneg_right box
      (mul_nonneg (by decide) ((abs_nonneg b).trans hb))
    _ = M := by ring
  exact step.center hb size

theorem verdict_update_pre_error (hp : 219 ≤ p)
    (rel : ∀ z : ℚ, |RN p z - z| ≤ (1 / (2 : ℚ)^p) * |z|) {a b c r M : ℚ}
    (ha : |a| ≤ M) (hb : |b| ≤ M) (hc : |c| ≤ M) (hr : 0 < r) (box : r*M ≤ 1/3) :
    |verdictUpdatePre p r a b c - H Paper.localFlux r (a,b,c)| ≤ 27/4 * (1/(2:ℚ)^219) * M :=
  (verdict_update_pre_bound le_rfl hp rel ha hb hc hr box).2.trans_eq (by push_cast; ring)

theorem verdict_update_error (hp : 221 ≤ p)
    (rel : ∀ z : ℚ, |RN p z - z| ≤ (1 / (2 : ℚ)^p) * |z|) {a b c r M : ℚ}
    (ha : |a| ≤ M) (hb : |b| ≤ M) (hc : |c| ≤ M) (hr : 0 < r) (box : r*M ≤ 1/3) :
    |HRounded p Paper.localFlux r (a,b,c) - H Paper.localFlux r (a,b,c)| ≤ 9 * (1/(2:ℚ)^221) * M := by
  have pre := verdict_update_pre_bound (by decide) hp rel ha hb hc hr box
  exact (pre.round (by decide) hp rel (by decide)).2.trans_eq (by push_cast; ring)

end VerdictErrors

end NumSpec.Edge
