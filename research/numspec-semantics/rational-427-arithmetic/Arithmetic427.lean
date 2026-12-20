namespace NumSpec.Edge

private theorem arith427Box {r x : ℚ} (hr : CompactDyadicStep r) (lo : 2/2^109 < r)
    (box : r * |x| ≤ 2/5) : |x| ≤ 16*2^106/15 := by
  have ge : 3/2^109 ≤ r := (highArithStep hr lo).elim Eq.ge
    (le_trans (by decide +kernel))
  linarith only [(mul_le_mul_of_nonneg_right ge (abs_nonneg x)).trans box]

/-- Tighten the final subtraction to 213 magnitude bits using the box. -/
private theorem arith427Flux {k : ℕ} (hk : k ≤ 106) {x y : ℚ}
    (hx : DyadicBound k 107 x) (hy : DyadicBound k 107 y)
    (sx : |x| ≤ 16*2^106/15) (sy : |y| ≤ 16*2^106/15) :
    evalRounded 427 x y Paper.localFlux = eval x y Paper.localFlux ∧
    DyadicBound (k+k+2) 213 (eval x y Paper.localFlux) := by
  have fixed := RN_fixed_scaled_int (p := 427) (by decide)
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
  have last := flux.round fixed (by omega)
  simp only [Paper.localFlux, Paper.rusanov, evalRounded, eval, Rat.cast_id, pow_two] at last ⊢
  rw [show RN 427 (1/4) = 1/4 by decide +kernel, show RN 427 (1/2) = 1/2 by decide +kernel,
    xx.round fixed (by omega), yy.round fixed (by omega), sum.round fixed (by omega),
    avg.round fixed (by omega), jump.round fixed (by omega), prod.round fixed (by omega),
    loss.round fixed (by omega), last]

theorem compactDyadic_427_faces {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (lo : 2/2^109 < r)
    (box : inBox r (2/5) u) :
    let f := Paper.localFlux
    let a := u.1
    let b := u.2.1
    let d := u.2.2
    evalRounded 427 b d f = eval b d f ∧ evalRounded 427 a b f = eval a b f ∧
    RN 427 (eval b d f - eval a b f) = eval b d f - eval a b f := by
  obtain ⟨a, b, d⟩ := dyadic_state_bounds hu
  have ha := arith427Box hr lo box.1
  have hb := arith427Box hr lo box.2.1
  have hd := arith427Box hr lo box.2.2
  obtain ⟨right, fr⟩ := arith427Flux le_rfl b d hb hd
  obtain ⟨left, fl⟩ := arith427Flux le_rfl a b ha hb
  refine ⟨right, left, ?_⟩
  have fixed := RN_fixed_scaled_int (p := 427) (by decide)
  by_cases small : |u.1| < 5/4 ∨ |u.2.2| < 5/4
  · have near : |u.1| < 2 ∨ |u.2.2| < 2 :=
      small.imp (fun h => h.trans (by decide +kernel)) (fun h => h.trans (by decide +kernel))
    have bound := highArithSmall (by decide +kernel) ha hb hd near
    have diff : DyadicBound 214 213 _ := ⟨bound.trans_lt (by decide +kernel), (fr.sub fl).2⟩
    exact diff.round fixed (by decide)
  push Not at small
  have coarse := highArithCoarse
    (penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 small.1) b
    (penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 small.2)
  have diff : DyadicBound 213 214 _ :=
    ⟨(highArithDiff ha hb hd).trans_lt (by decide +kernel), coarse.2⟩
  exact diff.round fixed (by decide)

/-- Equality at the size limit gives a signed power of two. -/
private theorem arith427Fixed {k b : ℕ} {x : ℚ} (hk : 106 ≤ k) (bits : b+k ≤ 427)
    (size : |x| ≤ 2^b) (grid : ∃ n : ℤ, x * 2^k = (n : ℚ)) : RN 427 x = x := by
  have fixed := RN_fixed_scaled_int (p := 427) (by decide)
  rcases size.eq_or_lt with eq | lt
  · have small : ((2 : ℤ)^b).natAbs < 2^427 := by
      rw [Int.natAbs_pow, show (2 : ℤ).natAbs = 2 by decide]
      apply (pow_lt_pow_iff_right₀ (by decide : 1 < (2 : ℕ))).mpr
      omega
    have short : RN 427 (2^b) = 2^b := by
      simpa only [pow_zero, div_one, Int.cast_pow, Int.cast_ofNat] using fixed (2^b) 0 small
    rcases (abs_eq (by positivity : (0 : ℚ) ≤ 2^b)).mp eq with h | h
    · rwa [h]
    · rw [h, (RN_roundLaw 427 (by decide)).1, short]
  exact (show DyadicBound k b x from ⟨lt, grid⟩).round fixed bits

private theorem arith427Guard {r c M : ℚ} {u : Triple ℚ} (pos : 0 < r)
    (box : inBox r c u) (half : c ≤ 1/2) (step : c ≤ r*M) :
    |r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)| ≤ M ∧
    |H Paper.localFlux r u| ≤ M := by
  let S := max |u.1| (max |u.2.1| |u.2.2|)
  have ha : |u.1| ≤ S := le_max_left _ _
  have hb : |u.2.1| ≤ S := le_max_of_le_right (le_max_left _ _)
  have hd : |u.2.2| ≤ S := le_max_of_le_right (le_max_right _ _)
  have small : r*S ≤ c := by
    unfold S
    rw [mul_max_of_nonneg _ _ pos.le, mul_max_of_nonneg _ _ pos.le]
    exact max_le box.1 (max_le box.2.1 box.2.2)
  have bound := le_of_mul_le_mul_left (small.trans step) pos
  refine ⟨?_, (guard_range pos (small.trans half) ha hb hd).trans bound⟩
  rw [abs_mul, abs_of_pos pos]
  apply (mul_le_mul_of_nonneg_left (highArithDiff ha hb hd) pos.le).trans
  apply le_trans _ bound
  linarith only [mul_le_mul_of_nonneg_right (small.trans half) ((abs_nonneg _).trans ha)]

private theorem arith427Exact {k m b : ℕ} {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (lo : 2/2^109 < r)
    (box : inBox r (2/5) u) (hk : 106 ≤ k) (bits : b+k ≤ 427)
    (grid : DyadicBound k m
      (r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)))
    (limit : 2/5 ≤ r * 2^b) :
    HRounded 427 Paper.localFlux r u = H Paper.localFlux r u := by
  have sizes := arith427Guard (lt_trans (by decide +kernel) lo) box (by decide +kernel) limit
  have center := (dyadic_state_bounds hu).2.1
  have out := (center.widen hk (le_max_left 107 m)).sub (grid.widen le_rfl (le_max_right 107 m))
  have prod := arith427Fixed hk bits sizes.1 grid.2
  have last := arith427Fixed hk bits sizes.2 out.2
  obtain ⟨right, left, diff⟩ := compactDyadic_427_faces hr hu lo box
  simp only [HRounded, right, left, diff, prod]
  exact last

private theorem arith427Large {x : ℚ} (field : DyadicField x)
    (num : x.num.natAbs < 10^32) (large : 5/2 ≤ |x|) : DyadicBound 104 107 x := by
  apply DyadicBound.of_field field (num.trans (by decide))
  rw [abs_fraction, div_le_div_iff₀ (by decide) (by exact_mod_cast x.den_pos)] at large
  have h : 5 * x.den ≤ x.num.natAbs * 2 := by exact_mod_cast large
  omega

private theorem arith427Grid {j : ℕ} {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (lo : 2/2^109 < r) (box : inBox r (2/5) u)
    (hj : j ≤ 106) (a : DyadicBound j 107 u.1) (b : DyadicBound j 107 u.2.1)
    (d : DyadicBound j 107 u.2.2) :
    DyadicBound (j+j+2) 214
      (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux) := by
  have hb := arith427Box hr lo box.2.1
  have right := (arith427Flux hj b d hb (arith427Box hr lo box.2.2)).2
  have left := (arith427Flux hj a b (arith427Box hr lo box.1) hb).2
  exact right.sub left

/-- Exhaust the scaled integer interval before using any shorter step grids. -/
private theorem arith427Steps {r : ℚ} (hr : CompactDyadicStep r) (lo : 2/2^109 < r) :
    r = 3/2^109 ∨
    (r = 5/2^109 ∨ r = 6/2^109 ∨ r = 7/2^109 ∨ r = 9/2^109 ∨ r = 11/2^109) ∨
    (4/2^109 ≤ r ∧ DyadicBound 107 110 r) ∨
    (8/2^109 ≤ r ∧ DyadicBound 108 110 r) ∨ 13/2^109 ≤ r := by
  obtain ⟨k, hk⟩ := (dyadic_step_bound hr).2
  have pos : (0 : ℚ) < 2^109 := by decide
  rw [div_lt_iff₀ pos, hk] at lo
  have large : (2 : ℤ) < k := by exact_mod_cast lo
  rcases (show k = 3 ∨ (k = 5 ∨ k = 6 ∨ k = 7 ∨ k = 9 ∨ k = 11) ∨
      k = 4 ∨ (k = 8 ∨ k = 10 ∨ k = 12) ∨ 13 ≤ k by omega) with h | h | h | h | h
  · left
    rw [eq_div_iff pos.ne', hk, h, Int.cast_ofNat]
  · right
    left
    simp only [eq_div_iff pos.ne', hk]
    exact_mod_cast h
  · have eq : r = 4/2^109 := by rw [eq_div_iff pos.ne', hk, h, Int.cast_ofNat]
    subst r
    exact .inr (.inr (.inl ⟨le_rfl, by decide +kernel, 1, by decide +kernel⟩))
  · refine .inr (.inr (.inr (.inl ?_)))
    have eq : r = 8/2^109 ∨ r = 10/2^109 ∨ r = 12/2^109 := by
      simp only [eq_div_iff pos.ne', hk]
      exact_mod_cast h
    rcases eq with rfl | rfl | rfl
    · exact ⟨le_rfl, by decide +kernel, 4, by decide +kernel⟩
    · exact ⟨by decide +kernel, by decide +kernel, 5, by decide +kernel⟩
    · exact ⟨by decide +kernel, by decide +kernel, 6, by decide +kernel⟩
  · refine .inr (.inr (.inr (.inr ?_)))
    rw [div_le_iff₀ pos, hk]
    exact_mod_cast h

theorem compactDyadic_427_localize {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (lo : 2/2^109 < r)
    (box : inBox r (2/5) u)
    (ne : HRounded 427 Paper.localFlux r u ≠ H Paper.localFlux r u) :
    ∃ L : ℚ, ((r = 3/2^109 ∧ L = 5/2) ∨
      ((r = 5/2^109 ∨ r = 6/2^109 ∨ r = 7/2^109 ∨ r = 9/2^109 ∨ r = 11/2^109) ∧
        L = 5/4)) ∧ (|u.1| < L ∨ |u.2.1| < L ∨ |u.2.2| < L) := by
  obtain ⟨a, b, d⟩ := dyadic_state_bounds hu
  have diff := arith427Grid hr lo box le_rfl a b d
  have step := dyadic_step_bound hr
  rcases arith427Steps hr lo with h | h | ⟨ge, short⟩ | ⟨ge, short⟩ | ge
  · refine ⟨5/2, .inl ⟨h, rfl⟩, ?_⟩
    by_contra! large
    have grid := arith427Grid hr lo box (by decide : 104 ≤ 106)
      (arith427Large (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.1)
      (arith427Large (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.2.1)
      (arith427Large (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.2.2)
    exact ne (arith427Exact (b := 108) hr hu lo box (by decide) (by decide) (step.mul grid)
      (by rw [h]; decide +kernel))
  · refine ⟨5/4, .inr ⟨h, rfl⟩, ?_⟩
    by_contra! large
    have grid := arith427Grid hr lo box (by decide : 105 ≤ 106)
      (penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.1)
      (penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.2.1)
      (penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.2.2)
    apply ne
    apply arith427Exact (b := 106) hr hu lo box (by decide) (by decide) (step.mul grid)
    rcases h with rfl | rfl | rfl | rfl | rfl <;> decide +kernel
  · exact (ne (arith427Exact (b := 106) hr hu lo box (by decide) (by decide) (short.mul diff)
      (by linarith only [ge]))).elim
  · exact (ne (arith427Exact (b := 105) hr hu lo box (by decide) (by decide) (short.mul diff)
      (by linarith only [ge]))).elim
  · exact (ne (arith427Exact (b := 104) hr hu lo box (by decide) (by decide) (step.mul diff)
      (by linarith only [ge]))).elim

theorem compactDyadic_427_error {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (lo : 2/2^109 < r)
    (box : inBox r (2/5) u) :
    |HRounded 427 Paper.localFlux r u - H Paper.localFlux r u| ≤ 1/2^300 := by
  let x := r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)
  let y := u.2.1 - RN 427 x
  obtain ⟨right, left, diff⟩ := compactDyadic_427_faces hr hu lo box
  obtain ⟨hc, hh⟩ := guard_sizes hu (lt_trans (by decide +kernel) lo) (guard_widen box (by decide +kernel))
  have first : |y - H Paper.localFlux r u| ≤ 1/2^320 := by
    change |u.2.1 - RN 427 x - (u.2.1 - x)| ≤ _
    rw [sub_sub_sub_cancel_left, abs_sub_comm]
    apply (RN_relative 427 (by decide) x).trans
    exact (mul_le_mul_of_nonneg_left hc.le (by decide +kernel)).trans (by decide +kernel)
  have pre : |y| ≤ 2^108 := by
    rw [← sub_add_cancel y (H Paper.localFlux r u)]
    exact (abs_add_le _ _).trans ((add_le_add first hh.le).trans (by decide +kernel))
  simp only [HRounded, right, left, diff]
  apply (abs_sub_le (RN 427 y) y _).trans
  exact (add_le_add ((RN_relative 427 (by decide) y).trans
    (mul_le_mul_of_nonneg_left pre (by decide +kernel))) first).trans (by decide +kernel)

end NumSpec.Edge
