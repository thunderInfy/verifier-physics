namespace NumSpec.Edge

private theorem halfParity_square {k i m n : ℤ} (hk : k = 3 ∨ k = 7)
    (eq : 4*m + k*i^2 = 4*n + 1) : False := by
  have sq : ∃ j : ℤ, i^2 = 4*j ∨ i^2 = 4*j + 1 := by
    obtain ⟨t, ht | ht⟩ : ∃ t : ℤ, i = 2*t ∨ i = 2*t + 1 := ⟨i/2, by omega⟩
    · exact ⟨t^2, .inl (by rw [ht]; ring)⟩
    · exact ⟨t^2 + t, .inr (by rw [ht]; ring)⟩
  obtain ⟨j, hj⟩ := sq
  rcases hk with rfl | rfl <;> omega

/-- Adding back the left square contribution lowers the required scale from 214 to 212. -/
private theorem halfParity_remainder {a b d : ℚ} (ha : DyadicBound 106 107 a)
    (hb : DyadicBound 105 107 b) (hd : DyadicBound 105 107 d) (dom : |a| ≤ |b|) :
    DyadicBound 212 216 (eval b d Paper.localFlux - eval a b Paper.localFlux + a^2/4) := by
  have left := hb.absolute.mul ((hb.widen (by decide : 105 ≤ 106) le_rfl).sub ha)
  have right := (hb.absolute.maximum hd.absolute).mul (hb.sub hd)
  have jumps := left.add (right.widen (by decide : 105+105 ≤ 105+106) le_rfl)
  have loss := DyadicBound.shift (b := 215) (d := 1) jumps
  have square := DyadicBound.shift (b := 212) (d := 2) (hd.mul hd)
  have sum := (square.widen le_rfl (by decide : 212 ≤ 215)).add loss
  rw [local_formula, local_formula, speed, speed, max_eq_right dom]
  convert sum using 1
  ring

private theorem halfParity_obstruction {a b D r : ℚ} {k n : ℤ} {s : ℕ}
    (hk : k = 3 ∨ k = 7) (step : r = (k : ℚ)/2^109)
    (ha : DyadicBound 106 107 a) (grid : DyadicBound 321 s (b - r*(D + a^2/4)))
    (odd : (b - r*D) * 2^323 = 4 * (n : ℚ) + 1) : False := by
  obtain ⟨i, hi⟩ := ha.2
  obtain ⟨m, hm⟩ := grid.2
  have eq : 4 * (m : ℚ) + k * (i : ℚ)^2 = 4 * (n : ℚ) + 1 := by
    rw [← hm, ← hi, ← odd, step, show 323 = 321 + 2 by rfl, pow_add,
      show 321 = 109 + 212 by rfl, pow_add]
    ring
  exact halfParity_square (i := i) (m := m) (n := n) hk (by exact_mod_cast eq)

theorem compactDyadic_half_parity {r : ℚ} {v : Triple ℚ}
    (step : r = 3/2^109 ∨ r = 7/2^109)
    (hv : CompactDyadicStates v)
    (odd : ∃ n : ℤ, H Paper.localFlux r v * 2^323 = 4 * (n : ℚ) + 1) :
    (|v.1| < 5/4 ∨ |v.2.2| < 5/4) ∧ (2 < v.2.1 → |v.2.2| < 5/4) := by
  obtain ⟨n, hn⟩ := odd
  obtain ⟨a, b, _⟩ := dyadic_state_bounds hv
  have hr : DyadicBound 109 110 r := by
    rcases step with h | h <;> rw [h]
    · exact ⟨by decide +kernel, 3, by decide +kernel⟩
    · exact ⟨by decide +kernel, 7, by decide +kernel⟩
  have small : |v.1| < 5/4 ∨ |v.2.2| < 5/4 := by
    by_contra! large
    have left := penultimateArithOuter (hv.2 _ (by simp)) (hv.1 _ (by simp)).1 large.1
    have right := penultimateArithOuter (hv.2 _ (by simp)) (hv.1 _ (by simp)).1 large.2
    have prod := hr.mul (highArithCoarse left b right)
    obtain ⟨m, hm⟩ := ((b.widen (by decide : 106 ≤ 322) (by decide : 107 ≤ 326)).sub prod).2
    have even : H Paper.localFlux r v * 2^323 = 2 * (m : ℚ) := by
      rw [pow_succ (2 : ℚ) 322, ← mul_assoc, mul_comm _ (2 : ℚ)]
      exact congrArg (fun x : ℚ => 2*x) hm
    have eq : 2*m = 4*n + 1 := by exact_mod_cast even.symm.trans hn
    omega
  refine ⟨small, ?_⟩
  intro center
  by_contra! large
  have big : 5/4 ≤ |v.2.1| :=
    le_trans (by decide +kernel : (5 : ℚ)/4 ≤ 2) (center.le.trans (le_abs_self _))
  have mid := penultimateArithOuter (hv.2 _ (by simp)) (hv.1 _ (by simp)).1 big
  have right := penultimateArithOuter (hv.2 _ (by simp)) (hv.1 _ (by simp)).1 large
  have dom := (small.resolve_right (not_lt.mpr large)).le.trans big
  have prod := hr.mul (halfParity_remainder a mid right dom)
  have grid := (b.widen (by decide : 106 ≤ 321) (by decide : 107 ≤ 326)).sub prod
  rcases step with h | h
  · exact halfParity_obstruction (k := 3) (.inl rfl) (by simpa using h) a grid hn
  · exact halfParity_obstruction (k := 7) (.inr rfl) (by simpa using h) a grid hn

end NumSpec.Edge
