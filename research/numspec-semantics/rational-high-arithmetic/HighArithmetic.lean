namespace NumSpec.Edge

/-- Both extremal faces on a rectangle use the same speed. -/
private theorem highArithCorners {x y X Y M : ℚ} (hx : |x| ≤ X) (hy : |y| ≤ Y)
    (hm : max X Y = M) :
    X^2 + Y^2 - 2*M*(X+Y) ≤ 4 * eval x y Paper.localFlux ∧
    4 * eval x y Paper.localFlux ≤ X^2 + Y^2 + 2*M*(X+Y) := by
  obtain ⟨xl, xu⟩ := abs_le.mp hx
  obtain ⟨yl, yu⟩ := abs_le.mp hy
  have lower := (local_mono Y xl).trans (local_anti x yu)
  have upper := (local_mono y xu).trans (local_anti X yl)
  rw [local_formula (-X) Y, speed, abs_neg, abs_of_nonneg ((abs_nonneg x).trans hx),
    abs_of_nonneg ((abs_nonneg y).trans hy), hm] at lower
  rw [local_formula X (-Y), speed, abs_neg, abs_of_nonneg ((abs_nonneg x).trans hx),
    abs_of_nonneg ((abs_nonneg y).trans hy), hm] at upper
  constructor <;> linarith only [lower, upper]

private theorem highArithDiff {a b d S : ℚ} (ha : |a| ≤ S) (hb : |b| ≤ S) (hd : |d| ≤ S) :
    |eval b d Paper.localFlux - eval a b Paper.localFlux| ≤ 2*S^2 := by
  obtain ⟨rl, ru⟩ := highArithCorners hb hd (max_self S)
  obtain ⟨ll, lu⟩ := highArithCorners ha hb (max_self S)
  apply abs_le.mpr
  constructor <;> linarith only [rl, ru, ll, lu]

/-- Restrict one face to a rectangle of half-width 2 in the outer coordinate. -/
private theorem highArithSmall {a b d N : ℚ} (hn : 2 ≤ N)
    (ha : |a| ≤ N) (hb : |b| ≤ N) (hd : |d| ≤ N) (small : |a| < 2 ∨ |d| < 2) :
    |eval b d Paper.localFlux - eval a b Paper.localFlux| ≤ (7*N^2 + 4*N + 4)/4 := by
  have sq := pow_le_pow_left₀ (by decide : (0 : ℚ) ≤ 2) hn 2
  apply abs_le.mpr
  rcases small with h | h
  · obtain ⟨rl, ru⟩ := highArithCorners hb hd (max_self N)
    obtain ⟨ll, lu⟩ := highArithCorners h.le hb (max_eq_right hn)
    constructor <;> linarith only [rl, ru, ll, lu, sq]
  · obtain ⟨rl, ru⟩ := highArithCorners hb h.le (max_eq_left hn)
    obtain ⟨ll, lu⟩ := highArithCorners ha hb (max_self N)
    constructor <;> linarith only [rl, ru, ll, lu, sq]

private theorem highArithStep {r : ℚ} (hr : CompactDyadicStep r) (lo : 2/2^109 < r) :
    r = 3/2^109 ∨ 4/2^109 ≤ r := by
  obtain ⟨k, hk⟩ := (dyadic_step_bound hr).2
  have pos : (0 : ℚ) < 2^109 := by decide
  rw [div_lt_iff₀ pos, hk] at lo
  have large : (2 : ℤ) < k := by exact_mod_cast lo
  rw [eq_div_iff pos.ne', div_le_iff₀ pos, hk]
  exact_mod_cast (show k = 3 ∨ 4 ≤ k by omega)

/-- The two endpoints have short representations on the integer grid. -/
private theorem highArithFixed {x : ℚ} (size : |x| ≤ 2^106)
    (grid : ∃ n : ℤ, x * 2^323 = (n : ℚ)) : RN 429 x = x := by
  rcases size.eq_or_lt with eq | lt
  · rcases (abs_eq (by decide : (0 : ℚ) ≤ 2^106)).mp eq with h | h <;>
      rw [h] <;> decide +kernel
  exact (show DyadicBound 323 106 x from ⟨lt, grid⟩).round
    (RN_fixed_scaled_int (by decide)) (by decide)

private theorem highArithGuard {r : ℚ} {u : Triple ℚ} (step : 4/2^109 ≤ r)
    (box : inBox r (1/2) u) :
    |r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)| ≤ 2^106 ∧
    |H Paper.localFlux r u| ≤ 2^106 := by
  let S := max |u.1| (max |u.2.1| |u.2.2|)
  have ha : |u.1| ≤ S := le_max_left _ _
  have hb : |u.2.1| ≤ S := le_max_of_le_right (le_max_left _ _)
  have hd : |u.2.2| ≤ S := le_max_of_le_right (le_max_right _ _)
  have nonneg := (abs_nonneg _).trans ha
  have pos := lt_of_lt_of_le (by decide +kernel : (0 : ℚ) < 4/2^109) step
  have small : r*S ≤ 1/2 := by
    unfold S
    rw [mul_max_of_nonneg _ _ pos.le, mul_max_of_nonneg _ _ pos.le]
    exact max_le box.1 (max_le box.2.1 box.2.2)
  have bound : S ≤ 2^106 := by
    linarith only [(mul_le_mul_of_nonneg_right step nonneg).trans small]
  refine ⟨?_, (guard_range pos small ha hb hd).trans bound⟩
  rw [abs_mul, abs_of_pos pos]
  apply (mul_le_mul_of_nonneg_left (highArithDiff ha hb hd) pos.le).trans
  apply le_trans _ bound
  linarith only [mul_le_mul_of_nonneg_right small nonneg]

private theorem highArithOuter {x : ℚ} (field : DyadicField x)
    (num : x.num.natAbs < 10^32) (large : 2 ≤ |x|) : DyadicBound 105 107 x := by
  apply DyadicBound.of_field field (num.trans (by decide))
  rw [abs_fraction, le_div_iff₀ (by exact_mod_cast x.den_pos)] at large
  have h : 2 * x.den ≤ x.num.natAbs := by exact_mod_cast large
  omega

/-- Cancel the center square before applying the factor of one quarter. -/
private theorem highArithCoarse {a b d : ℚ} (ha : DyadicBound 105 107 a)
    (hb : DyadicBound 106 107 b) (hd : DyadicBound 105 107 d) :
    DyadicBound 213 216 (eval b d Paper.localFlux - eval a b Paper.localFlux) := by
  have term {x y : ℚ} (hx : DyadicBound 106 107 x) (hy : DyadicBound 106 107 y) :
      DyadicBound 212 215 (speed x y * (x-y)) :=
    (hx.absolute.maximum hy.absolute).mul (hx.sub hy)
  have squares := (hd.mul hd).sub (ha.mul ha)
  have jump := (term hb (hd.widen (by decide) le_rfl)).sub
    (term (ha.widen (by decide) le_rfl) hb)
  have avg := DyadicBound.shift (b := 213) (d := 2) squares
  have loss := DyadicBound.shift (b := 215) (d := 1) jump
  have sum := (avg.widen (by decide : 212 ≤ 213) (by decide : 213 ≤ 215)).add loss
  rw [local_formula, local_formula]
  convert sum using 1
  ring

private theorem highArithFinish {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (lo : 2/2^109 < r)
    (box : inBox r (1/2) u) (ha : |u.1| ≤ 10^32) (hb : |u.2.1| ≤ 10^32)
    (hd : |u.2.2| ≤ 10^32) (center : DyadicBound 106 107 u.2.1)
    (diff : DyadicBound 214 214
      (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)) :
    let D := eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux
    RN 429 (r*D) = r*D ∧
    (RN 429 (H Paper.localFlux r u) ≠ H Paper.localFlux r u →
      r = 3/2^109 ∧ 2^106 ≤ |H Paper.localFlux r u| ∧ (|u.1| < 2 ∨ |u.2.2| < 2)) := by
  intro D
  have pos := lt_of_lt_of_le (by decide +kernel : (0 : ℚ) < 2/2^109) lo.le
  have fixed := RN_fixed_scaled_int (p := 429) (by decide)
  have change := (dyadic_step_bound hr).mul diff
  have result := (center.widen (by decide : 106 ≤ 323) (by decide : 107 ≤ 324)).sub change
  rcases highArithStep hr lo with step | step
  · by_cases small : |u.1| < 2 ∨ |u.2.2| < 2
    · have bound : |r*D| < 2^106 := by
        rw [abs_mul, abs_of_pos pos]
        apply (mul_le_mul_of_nonneg_left (highArithSmall (by decide) ha hb hd small) pos.le).trans_lt
        rw [step]
        decide +kernel
      refine ⟨highArithFixed bound.le change.2, fun ne => ⟨step, ?_, small⟩⟩
      exact le_of_not_gt fun lt => ne (highArithFixed lt.le result.2)
    replace small := not_or.mp small
    have coarse := highArithCoarse
      (highArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 (le_of_not_gt small.1)) center
      (highArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 (le_of_not_gt small.2))
    obtain ⟨hc, hh⟩ := guard_sizes hu pos box
    have prod : DyadicBound 322 107 (r*D) := ⟨hc, ((dyadic_step_bound hr).mul coarse).2⟩
    have out : DyadicBound 322 107 (H Paper.localFlux r u) :=
      ⟨hh, ((center.widen (by decide : 106 ≤ 322) le_rfl).sub prod).2⟩
    exact ⟨prod.round fixed (by decide), fun ne => (ne (out.round fixed (by decide))).elim⟩
  · obtain ⟨hc, hh⟩ := highArithGuard step box
    exact ⟨highArithFixed hc change.2, fun ne => (ne (highArithFixed hh result.2)).elim⟩

theorem compactDyadic_high_arithmetic {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (lo : 2/2^109 < r)
    (box : inBox r (1/2) u) :
    HRounded 429 Paper.localFlux r u = RN 429 (H Paper.localFlux r u) ∧
    (RN 429 (H Paper.localFlux r u) ≠ H Paper.localFlux r u →
      r = 3/2^109 ∧ 2^106 ≤ |H Paper.localFlux r u| ∧ (|u.1| < 2 ∨ |u.2.2| < 2)) := by
  have fixed := RN_fixed_scaled_int (p := 429) (by decide)
  obtain ⟨a, b, d⟩ := dyadic_state_bounds hu
  obtain ⟨right, fr⟩ := dyadic_localFlux 429 fixed le_rfl b d
  obtain ⟨left, fl⟩ := dyadic_localFlux 429 fixed le_rfl a b
  have bound (x : ℚ) (hx : x ∈ [u.1, u.2.1, u.2.2]) : |x| ≤ 10^32 :=
    (sharp_state (hu.1 x hx).1).trans (by decide +kernel)
  have ha := bound u.1 (by simp)
  have hb := bound u.2.1 (by simp)
  have hd := bound u.2.2 (by simp)
  have diff : DyadicBound 214 214 _ :=
    ⟨(highArithDiff ha hb hd).trans_lt (by decide +kernel), (fr.sub fl).2⟩
  obtain ⟨prod, changed⟩ := highArithFinish hr hu lo box ha hb hd b diff
  refine ⟨?_, changed⟩
  simp only [HRounded, H, right, left, diff.round fixed (by decide), prod]

end NumSpec.Edge
