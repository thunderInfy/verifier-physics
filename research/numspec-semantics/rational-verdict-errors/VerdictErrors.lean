namespace NumSpec.Edge

section VerdictErrors

local notation "ε₀" => (1 / (2 : ℚ)^221)
local notation "η₀" => (9/8 * ε₀)

/-- Absolute error budget for a rounded value w with exact counterpart z. -/
private def VerdictBound (n : ℕ) (B z w : ℚ) : Prop :=
  |z| ≤ B ∧ |w - z| ≤ n * η₀ * B

variable {n p : ℕ} {B C z w y v : ℚ}

private theorem VerdictBound.input (hz : |z| ≤ B) : VerdictBound 0 B z z :=
  ⟨hz, by simp⟩

private theorem VerdictBound.add (h : VerdictBound n B z w) (g : VerdictBound n C y v) :
    VerdictBound n (B+C) (z+y) (w+v) := by
  refine ⟨(abs_add_le _ _).trans (add_le_add h.1 g.1), ?_⟩
  rw [show w+v-(z+y) = (w-z)+(v-y) by ring, mul_add]
  exact (abs_add_le _ _).trans (add_le_add h.2 g.2)

private theorem VerdictBound.sub (h : VerdictBound n B z w) (g : VerdictBound n C y v) :
    VerdictBound n (B+C) (z-y) (w-v) := by
  refine ⟨(abs_sub _ _).trans (add_le_add h.1 g.1), ?_⟩
  rw [show w-v-(z-y) = (w-z)-(v-y) by ring, mul_add]
  exact (abs_sub _ _).trans (add_le_add h.2 g.2)

private theorem VerdictBound.scale (h : VerdictBound n B z w) (hy : |y| ≤ C) :
    VerdictBound n (C*B) (y*z) (y*w) := by
  have nn := (abs_nonneg y).trans hy
  constructor
  · rw [abs_mul]
    exact mul_le_mul hy h.1 (abs_nonneg _) nn
  · rw [← mul_sub, abs_mul, mul_left_comm]
    exact mul_le_mul hy h.2 (abs_nonneg _) nn

private theorem VerdictBound.round (h : VerdictBound n B z w) (hp : 221 ≤ p)
    (rel : ∀ t : ℚ, |RN p t - t| ≤ (1 / (2 : ℚ)^p) * |t|) (hn : n ≤ 6) :
    VerdictBound (n+1) B z (RN p w) := by
  have cap : 1 / (2 : ℚ)^p ≤ ε₀ :=
    one_div_le_one_div_of_le (by positivity) (pow_le_pow_right₀ (by decide) hp)
  have small : (n : ℚ) * η₀ ≤ 1/8 :=
    (mul_le_mul_of_nonneg_right (show (n : ℚ) ≤ 6 by exact_mod_cast hn)
      (by positivity : 0 ≤ η₀)).trans (by decide +kernel)
  have nn := (abs_nonneg z).trans h.1
  have size : |w| ≤ 9/8 * B := calc
    |w| = |w-z+z| := by rw [sub_add_cancel]
    _ ≤ |w-z| + |z| := abs_add_le _ _
    _ ≤ 1/8 * B + B := add_le_add (h.2.trans (mul_le_mul_of_nonneg_right small nn)) h.1
    _ = _ := by ring
  refine ⟨h.1, (abs_sub_le _ w _).trans ?_⟩
  have err := (rel w).trans (mul_le_mul cap size (abs_nonneg _) (by positivity))
  exact (add_le_add err h.2).trans_eq (by push_cast; ring)

private theorem verdict_flux_bound (hp : 221 ≤ p)
    (rel : ∀ t : ℚ, |RN p t - t| ≤ (1 / (2 : ℚ)^p) * |t|) {x M : ℚ}
    (hx : |x| ≤ M) (hy : |y| ≤ M) :
    VerdictBound 4 (3 * M^2 / 2) (eval x y Paper.localFlux)
      (evalRounded p x y Paper.localFlux) := by
  have unit (j : ℕ) : RN p (1 / 2^j) = 1 / 2^j := by
    have small : (1 : ℤ).natAbs < 2^p :=
      lt_of_lt_of_le (by decide : (1 : ℤ).natAbs < 2^1) (Nat.pow_le_pow_right (by decide) (by omega))
    simpa only [Int.cast_one] using RN_fixed_scaled_int (by omega : 3 ≤ p) 1 j small
  have quarter := unit 2
  have half := unit 1
  norm_num at quarter half
  have xx := ((VerdictBound.input hx).scale hx).round hp rel (by decide)
  have yy := ((VerdictBound.input hy).scale hy).round hp rel (by decide)
  have sum := (xx.add yy).round hp rel (by decide)
  have avg := (sum.scale (by norm_num : |(1/4 : ℚ)| ≤ 1/4)).round hp rel (by decide)
  have jump := ((VerdictBound.input hy).sub (VerdictBound.input hx)).round hp rel (by decide)
  have speed : |(max |x| |y|)| ≤ M := by
    rw [abs_of_nonneg (le_max_of_le_left (abs_nonneg x))]
    exact max_le hx hy
  have prod := (jump.scale speed).round hp rel (by decide)
  have loss := (prod.scale (by norm_num : |(1/2 : ℚ)| ≤ 1/2)).round hp rel (by decide)
  have flux := (avg.sub loss).round hp rel (by decide)
  rw [show 1/4 * (M*M + M*M) + 1/2 * (M*(M+M)) = 3 * M^2 / 2 by ring] at flux
  simp only [Paper.localFlux, Paper.rusanov, evalRounded, eval, Rat.cast_id, pow_two, quarter, half]
  simpa only [pow_two] using flux

theorem verdict_flux_error {p : ℕ} (hp : 221 ≤ p)
    (rel : ∀ z : ℚ, |RN p z - z| ≤ (1 / (2 : ℚ)^p) * |z|) {x y M : ℚ}
    (hx : |x| ≤ M) (hy : |y| ≤ M) :
    |evalRounded p x y Paper.localFlux - eval x y Paper.localFlux| ≤ 8 * (1/(2:ℚ)^221) * M^2 := by
  apply (verdict_flux_bound hp rel hx hy).2.trans
  calc
    _ = 27/4 * ε₀ * M^2 := by push_cast; ring
    _ ≤ _ := mul_le_mul_of_nonneg_right
      (mul_le_mul_of_nonneg_right (by norm_num : (27 : ℚ)/4 ≤ 8) (by positivity)) (sq_nonneg M)

/-- The center is exact, so doubling the magnitude budget halves the error coefficient. -/
private theorem VerdictBound.center (h : VerdictBound 6 B z w) {b M : ℚ}
    (hb : |b| ≤ M) (size : B ≤ M) : VerdictBound 3 (2*M) (b-z) (b-w) := by
  constructor
  · exact (abs_sub _ _).trans ((add_le_add hb (h.1.trans size)).trans_eq (two_mul M).symm)
  · rw [sub_sub_sub_cancel_left, abs_sub_comm]
    exact (h.2.trans (mul_le_mul_of_nonneg_left size (by positivity))).trans_eq (by push_cast; ring)

theorem verdict_update_error {p : ℕ} (hp : 221 ≤ p)
    (rel : ∀ z : ℚ, |RN p z - z| ≤ (1 / (2 : ℚ)^p) * |z|) {a b c r M : ℚ}
    (ha : |a| ≤ M) (hb : |b| ≤ M) (hc : |c| ≤ M) (hr : 0 < r) (box : r*M ≤ 1/3) :
    |HRounded p Paper.localFlux r (a,b,c) - H Paper.localFlux r (a,b,c)| ≤ 9 * (1/(2:ℚ)^221) * M := by
  have right := verdict_flux_bound hp rel hb hc
  have left := verdict_flux_bound hp rel ha hb
  have diff := (right.sub left).round hp rel (by decide)
  have step := (diff.scale (abs_of_pos hr).le).round hp rel (by decide)
  have size : r * (3 * M^2 / 2 + 3 * M^2 / 2) ≤ M := calc
    _ = r*M * (3*M) := by ring
    _ ≤ 1/3 * (3*M) := mul_le_mul_of_nonneg_right box
      (mul_nonneg (by decide) ((abs_nonneg b).trans hb))
    _ = M := by ring
  have result := (step.center hb size).round hp rel (by decide)
  exact result.2.trans_eq (by push_cast; ring)

end VerdictErrors

end NumSpec.Edge
