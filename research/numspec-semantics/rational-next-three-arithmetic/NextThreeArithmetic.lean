namespace NumSpec.Edge

/-- Tighten the final subtraction to 213 magnitude bits using the box. -/
private theorem nextThreeArithFlux {p k : ℕ} (hp : 427 ≤ p) (hk : k ≤ 106) {x y : ℚ}
    (hx : DyadicBound k 107 x) (hy : DyadicBound k 107 y)
    (sx : |x| ≤ (first428Lower : ℚ) + 1) (sy : |y| ≤ (first428Lower : ℚ) + 1) :
    evalRounded p x y Paper.localFlux = eval x y Paper.localFlux ∧
    DyadicBound (k+k+2) 213 (eval x y Paper.localFlux) := by
  have fixed := RN_fixed_scaled_int (p := p) (by omega)
  have unit (j : ℕ) : RN p (1 / 2^j) = 1 / 2^j := by
    have small : (1 : ℤ).natAbs < 2^p :=
      lt_of_lt_of_le (by decide : (1 : ℤ).natAbs < 2^1) (Nat.pow_le_pow_right (by decide) (by omega))
    simpa only [Int.cast_one] using fixed 1 j small
  have xx := hx.mul hx
  have yy := hy.mul hy
  have sum := xx.add yy
  have avg : DyadicBound (k+k+2) 213 (1/4 * (x*x + y*y)) := by
    rw [show (4 : ℚ) = 2^2 by norm_num]
    exact DyadicBound.shift (b := 213) (d := 2) sum
  have jump := hy.sub hx
  have prod := (hx.absolute.maximum hy.absolute).mul jump
  have loss : DyadicBound (k+k+1) 214 (1/2 * (max |x| |y| * (y-x))) := by
    simpa only [pow_one] using DyadicBound.shift (b := 214) (d := 1) prod
  have flux : DyadicBound (k+k+2) 213 (eval x y Paper.localFlux) := by
    refine ⟨(sharp_flux sx sy).trans_lt (by decide +kernel), ?_⟩
    simp only [Paper.localFlux, Paper.rusanov, eval, Rat.cast_id, pow_two]
    exact ((avg.widen le_rfl (by decide : 213 ≤ 214)).sub
      (loss.widen (by omega : k+k+1 ≤ k+k+2) le_rfl)).2
  refine ⟨?_, flux⟩
  have quarter := unit 2
  have half := unit 1
  norm_num at quarter half
  have last := flux.round fixed (by omega)
  simp only [Paper.localFlux, Paper.rusanov, evalRounded, eval, Rat.cast_id, pow_two] at last ⊢
  rw [quarter, half,
    xx.round fixed (by omega), yy.round fixed (by omega), sum.round fixed (by omega),
    avg.round fixed (by omega), jump.round fixed (by omega), prod.round fixed (by omega),
    loss.round fixed (by omega), last]

private theorem nextThreeArithRadius {r x : ℚ} (step : r = 3/2^109)
    (bound : r * |x| ≤ first428E + first428Step) : |x| ≤ (first428Lower : ℚ) + 1 := by
  rw [step] at bound
  apply le_of_mul_le_mul_left _ (by decide +kernel : (0 : ℚ) < 3/2^109)
  rw [mul_add, mul_one]
  exact bound

private theorem nextThreeArithFaces {p : ℕ} {u : Triple ℚ} (hp : 427 ≤ p)
    (hu : CompactDyadicStates u) (ha : |u.1| ≤ (first428Lower : ℚ) + 1)
    (hb : |u.2.1| ≤ (first428Lower : ℚ) + 1) (hd : |u.2.2| ≤ (first428Lower : ℚ) + 1) :
    let f := Paper.localFlux
    let a := u.1
    let b := u.2.1
    let d := u.2.2
    evalRounded p b d f = eval b d f ∧ evalRounded p a b f = eval a b f ∧
    RN p (eval b d f - eval a b f) = eval b d f - eval a b f := by
  obtain ⟨a, b, d⟩ := dyadic_state_bounds hu
  obtain ⟨right, fr⟩ := nextThreeArithFlux hp le_rfl b d hb hd
  obtain ⟨left, fl⟩ := nextThreeArithFlux hp le_rfl a b ha hb
  refine ⟨right, left, ?_⟩
  have fixed := RN_fixed_scaled_int (p := p) (by omega)
  by_cases small : |u.1| < 5/4 ∨ |u.2.2| < 5/4
  · have near : |u.1| < 2 ∨ |u.2.2| < 2 :=
      small.imp (fun h => h.trans (by decide +kernel)) (fun h => h.trans (by decide +kernel))
    have bound := highArithSmall (by decide +kernel) ha hb hd near
    have diff : DyadicBound 214 213 _ := ⟨bound.trans_lt (by decide +kernel), (fr.sub fl).2⟩
    exact diff.round fixed hp
  push Not at small
  have coarse := highArithCoarse
    (penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 small.1) b
    (penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 small.2)
  have diff : DyadicBound 213 214 _ :=
    ⟨(highArithDiff ha hb hd).trans_lt (by decide +kernel), coarse.2⟩
  exact diff.round fixed hp

private theorem nextThreeArithExact {p : ℕ} {r : ℚ} {z : Triple ℚ}
    (hp : 427 ≤ p) (step : r = 3/2^109) (hz : CompactDyadicStates z)
    (box : inBox r (first428E + first428Step) z)
    (a : DyadicBound 104 107 z.1) (b : DyadicBound 104 107 z.2.1)
    (d : DyadicBound 104 107 z.2.2) :
    HRounded p Paper.localFlux r z = H Paper.localFlux r z := by
  have hb := nextThreeArithRadius step box.2.1
  obtain ⟨right, fr⟩ := nextThreeArithFlux hp (by decide) b d hb (nextThreeArithRadius step box.2.2)
  obtain ⟨left, fl⟩ := nextThreeArithFlux hp (by decide) a b (nextThreeArithRadius step box.1) hb
  have diff := fr.sub fl
  have pos : 0 < r := by rw [step]; decide +kernel
  obtain ⟨hc, hh⟩ := guard_sizes hz pos (guard_widen box (by decide +kernel))
  have grid : DyadicBound 109 0 r := by
    rw [step]
    exact ⟨by decide +kernel, 3, by decide +kernel⟩
  have change : DyadicBound 319 107 _ := ⟨hc, (grid.mul diff).2⟩
  have result : DyadicBound 319 107 (H Paper.localFlux r z) :=
    ⟨hh, ((b.widen (by decide : 104 ≤ 319) le_rfl).sub change).2⟩
  have fixed := RN_fixed_scaled_int (p := p) (by omega)
  simp only [HRounded, right, left, diff.round fixed (by omega), change.round fixed (by omega)]
  exact result.round fixed (by omega)

theorem compactDyadic_next_three_coarse {p : ℕ} {r : ℚ} {z : Triple ℚ}
    (hp : 427 ≤ p) (step : r = 3/2^109) (hz : CompactDyadicStates z)
    (box : inBox r (first428E + first428Step) z)
    (a : ∃ n : ℤ, z.1 * 2^104 = (n : ℚ)) (b : ∃ n : ℤ, z.2.1 * 2^104 = (n : ℚ))
    (d : ∃ n : ℤ, z.2.2 * 2^104 = (n : ℚ)) :
    HRounded p Paper.localFlux r z = H Paper.localFlux r z := by
  obtain ⟨ha, hb, hd⟩ := dyadic_state_bounds hz
  exact nextThreeArithExact hp step hz box ⟨ha.1, a⟩ ⟨hb.1, b⟩ ⟨hd.1, d⟩

theorem compactDyadic_next_three_arithmetic {p : ℕ} {r : ℚ} {z : Triple ℚ}
    (hp : 427 ≤ p) (step : r = 3/2^109) (hz : CompactDyadicStates z)
    (box : inBox r (first428E + first428Step) z) :
    |HRounded p Paper.localFlux r z - H Paper.localFlux r z| ≤ 32/2^323 ∧
      (HRounded p Paper.localFlux r z ≠ H Paper.localFlux r z →
        |z.1| < 5/2 ∨ |z.2.1| < 5/2 ∨ |z.2.2| < 5/2) := by
  constructor
  · obtain ⟨right, left, diff⟩ := nextThreeArithFaces hp hz (nextThreeArithRadius step box.1)
      (nextThreeArithRadius step box.2.1) (nextThreeArithRadius step box.2.2)
    have pos : 0 < r := by rw [step]; decide +kernel
    obtain ⟨hc, hh⟩ := guard_sizes hz pos (guard_widen box (by decide +kernel))
    simp only [HRounded, right, left, diff]
    let x := r * (eval z.2.1 z.2.2 Paper.localFlux - eval z.1 z.2.1 Paper.localFlux)
    let y := z.2.1 - RN p x
    have relative (t : ℚ) : |RN p t - t| ≤ 1/2^427 * |t| := by
      apply (RN_relative p (by omega) t).trans
      exact mul_le_mul_of_nonneg_right (one_div_le_one_div_of_le (by positivity)
        (pow_le_pow_right₀ (by decide) hp)) (abs_nonneg t)
    have first : |y - H Paper.localFlux r z| ≤ 8/2^323 := by
      change |z.2.1 - RN p x - (z.2.1 - x)| ≤ _
      rw [sub_sub_sub_cancel_left, abs_sub_comm]
      exact (relative x).trans ((mul_le_mul_of_nonneg_left hc.le (by decide +kernel)).trans
        (by decide +kernel))
    have pre : |y| ≤ 2^108 := by
      rw [← sub_add_cancel y (H Paper.localFlux r z)]
      exact (abs_add_le _ _).trans ((add_le_add first hh.le).trans (by decide +kernel))
    have last : |RN p y - y| ≤ 16/2^323 :=
      (relative y).trans ((mul_le_mul_of_nonneg_left pre (by decide +kernel)).trans
        (by decide +kernel))
    exact (abs_sub_le (RN p y) y _).trans ((add_le_add last first).trans (by decide +kernel))
  · intro ne
    by_contra! large
    have a := arith427Large (hz.2 _ (by simp)) (hz.1 _ (by simp)).1 large.1
    have b := arith427Large (hz.2 _ (by simp)) (hz.1 _ (by simp)).1 large.2.1
    have d := arith427Large (hz.2 _ (by simp)) (hz.1 _ (by simp)).1 large.2.2
    exact ne (nextThreeArithExact hp step hz box a b d)

end NumSpec.Edge
