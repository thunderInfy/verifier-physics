namespace NumSpec.Edge

private theorem wideArith427Box {r x M : ℚ} (pos : 0 < r)
    (box : r * |x| ≤ 13/32) (limit : 13/32 ≤ r*M) : |x| ≤ M :=
  le_of_mul_le_mul_left (box.trans limit) pos

/-- Both state grids give exact faces and a difference with at most 213 magnitude bits. -/
private theorem wideArith427Faces {j : ℕ} {r : ℚ} {u : Triple ℚ}
    (lo : 4/2^109 ≤ r) (box : inBox r (13/32) u)
    (hj : j ≤ 106) (a : DyadicBound j 107 u.1) (b : DyadicBound j 107 u.2.1)
    (d : DyadicBound j 107 u.2.2) :
    let f := Paper.localFlux
    evalRounded 427 u.2.1 u.2.2 f = eval u.2.1 u.2.2 f ∧
    evalRounded 427 u.1 u.2.1 f = eval u.1 u.2.1 f ∧
    DyadicBound (j+j+2) 213 (eval u.2.1 u.2.2 f - eval u.1 u.2.1 f) := by
  have pos : 0 < r := lt_of_lt_of_le (by decide +kernel) lo
  have limit : 13/32 ≤ r * (13*2^106/16) :=
    le_trans (by decide +kernel) (mul_le_mul_of_nonneg_right lo (by decide +kernel))
  have ha := wideArith427Box pos box.1 limit
  have hb := wideArith427Box pos box.2.1 limit
  have hd := wideArith427Box pos box.2.2 limit
  have fit : (13*2^106/16 : ℚ) ≤ 16*2^106/15 := by decide +kernel
  obtain ⟨right, fr⟩ := arith427Flux hj b d (hb.trans fit) (hd.trans fit)
  obtain ⟨left, fl⟩ := arith427Flux hj a b (ha.trans fit) (hb.trans fit)
  exact ⟨right, left, (highArithDiff ha hb hd).trans_lt (by decide +kernel), (fr.sub fl).2⟩

private theorem wideArith427Update {r : ℚ} {u : Triple ℚ}
    (hu : CompactDyadicStates u) (lo : 4/2^109 ≤ r) (box : inBox r (13/32) u) :
    let f := Paper.localFlux
    let D := eval u.2.1 u.2.2 f - eval u.1 u.2.1 f
    DyadicBound 214 213 D ∧ HRounded 427 f r u = RN 427 (u.2.1 - RN 427 (r*D)) := by
  obtain ⟨a, b, d⟩ := dyadic_state_bounds hu
  obtain ⟨right, left, diff⟩ := wideArith427Faces lo box le_rfl a b d
  refine ⟨diff, ?_⟩
  have fixed := diff.round (RN_fixed_scaled_int (p := 427) (by decide)) (by decide)
  simp only [HRounded, right, left, fixed]

private theorem wideArith427Exact {k m b : ℕ} {r : ℚ} {u : Triple ℚ}
    (hu : CompactDyadicStates u) (lo : 4/2^109 ≤ r) (box : inBox r (13/32) u)
    (hk : 106 ≤ k) (bits : b+k ≤ 427)
    (grid : DyadicBound k m
      (r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)))
    (limit : 13/32 ≤ r * 2^b) :
    HRounded 427 Paper.localFlux r u = H Paper.localFlux r u := by
  have sizes := arith427Guard (lt_of_lt_of_le (by decide +kernel) lo) box (by decide +kernel) limit
  have center := (dyadic_state_bounds hu).2.1
  have out := (center.widen hk (le_max_left 107 m)).sub (grid.widen le_rfl (le_max_right 107 m))
  rw [(wideArith427Update hu lo box).2, arith427Fixed hk bits sizes.1 grid.2]
  exact arith427Fixed hk bits sizes.2 out.2

theorem compactDyadic_427_wide_localize {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (lo : 4/2^109 ≤ r)
    (box : inBox r (13/32) u)
    (ne : HRounded 427 Paper.localFlux r u ≠ H Paper.localFlux r u) :
    (r = 5/2^109 ∨ r = 6/2^109 ∨ r = 7/2^109 ∨ r = 9/2^109 ∨ r = 11/2^109) ∧
      (|u.1| < 5/4 ∨ |u.2.1| < 5/4 ∨ |u.2.2| < 5/4) := by
  have diff := (wideArith427Update hu lo box).1
  have step := dyadic_step_bound hr
  have limit : 13/32 ≤ r * 2^106 :=
    le_trans (by decide +kernel) (mul_le_mul_of_nonneg_right lo (by decide +kernel))
  rcases arith427Steps hr (lt_of_lt_of_le (by decide +kernel) lo) with
    h | h | ⟨_, short⟩ | ⟨ge, short⟩ | ge
  · subst r
    exact absurd lo (by decide +kernel)
  · refine ⟨h, ?_⟩
    by_contra! large
    obtain ⟨_, _, coarse⟩ := wideArith427Faces lo box (by decide : 105 ≤ 106)
      (penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.1)
      (penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.2.1)
      (penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 large.2.2)
    exact ne (wideArith427Exact (b := 106) hu lo box (by decide) (by decide) (step.mul coarse) limit)
  · exact (ne (wideArith427Exact (b := 106) hu lo box (by decide) (by decide)
      (short.mul diff) limit)).elim
  · exfalso
    apply ne
    apply wideArith427Exact (b := 105) hu lo box (by decide) (by decide) (short.mul diff)
    exact le_trans (by decide +kernel) (mul_le_mul_of_nonneg_right ge (by decide +kernel))
  · exfalso
    apply ne
    apply wideArith427Exact (b := 104) hu lo box (by decide) (by decide) (step.mul diff)
    exact le_trans (by decide +kernel) (mul_le_mul_of_nonneg_right ge (by decide +kernel))

theorem compactDyadic_427_wide_error {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (lo : 4/2^109 ≤ r)
    (box : inBox r (13/32) u) :
    |HRounded 427 Paper.localFlux r u - H Paper.localFlux r u| ≤ 1/2^300 := by
  have _ := dyadic_step_bound hr
  let x := r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)
  let y := u.2.1 - RN 427 x
  obtain ⟨hc, hh⟩ := guard_sizes hu (lt_of_lt_of_le (by decide +kernel) lo)
    (guard_widen box (by decide +kernel))
  have first : |y - H Paper.localFlux r u| ≤ 1/2^320 := by
    change |u.2.1 - RN 427 x - (u.2.1 - x)| ≤ _
    rw [sub_sub_sub_cancel_left, abs_sub_comm]
    apply (RN_relative 427 (by decide) x).trans
    exact (mul_le_mul_of_nonneg_left hc.le (by decide +kernel)).trans (by decide +kernel)
  have pre : |y| ≤ 2^108 := by
    rw [← sub_add_cancel y (H Paper.localFlux r u)]
    exact (abs_add_le _ _).trans ((add_le_add first hh.le).trans (by decide +kernel))
  rw [(wideArith427Update hu lo box).2]
  apply (abs_sub_le (RN 427 y) y _).trans
  exact (add_le_add ((RN_relative 427 (by decide) y).trans
    (mul_le_mul_of_nonneg_left pre (by decide +kernel))) first).trans (by decide +kernel)

theorem compactDyadic_427_wide_eleven {r : ℚ} {u : Triple ℚ}
    (step : r = 11/2^109) (hu : CompactDyadicStates u)
    (box : inBox r (13/32) u)
    (ne : HRounded 427 Paper.localFlux r u ≠ H Paper.localFlux r u) :
    2^104 < |H Paper.localFlux r u| := by
  subst r
  have pos : (0 : ℚ) < 11/2^109 := by decide +kernel
  have limit : (13/32 : ℚ) ≤ 11/2^109 * (13*2^106/44) := by decide +kernel
  have bound := highArithDiff (wideArith427Box pos box.1 limit)
    (wideArith427Box pos box.2.1 limit) (wideArith427Box pos box.2.2 limit)
  obtain ⟨diff, update⟩ := wideArith427Update hu (by decide +kernel) box
  have grid := (show DyadicBound 109 0 (11/2^109) from
    ⟨by decide +kernel, 11, by decide +kernel⟩).mul diff
  have size : |11/2^109 *
      (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)| < 2^104 := by
    rw [abs_mul, abs_of_pos pos]
    exact (mul_le_mul_of_nonneg_left bound pos.le).trans_lt (by decide +kernel)
  have correction := arith427Fixed (k := 323) (b := 104) (by decide) (by decide) size.le grid.2
  by_contra! small
  apply ne
  rw [update, correction]
  have center := (dyadic_state_bounds hu).2.1
  have out := (center.widen (by decide : 106 ≤ 323) (by decide : 107 ≤ 213)).sub grid
  exact arith427Fixed (k := 323) (b := 104) (by decide) (by decide) small out.2

end NumSpec.Edge
