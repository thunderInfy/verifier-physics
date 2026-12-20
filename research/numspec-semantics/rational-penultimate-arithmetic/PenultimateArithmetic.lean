namespace NumSpec.Edge

private theorem penultimateArithSize {x : ℚ} (num : x.num.natAbs < 10^32) :
    |x| ≤ 10^32 :=
  (sharp_state num).trans (by decide +kernel)

/-- Keep the input scale variable to also handle three coarser states. -/
private theorem penultimateArithFlux {k : ℕ} (hk : k ≤ 106) {x y : ℚ}
    (hx : DyadicBound k 107 x) (hy : DyadicBound k 107 y)
    (sx : |x| ≤ 10^32) (sy : |y| ≤ 10^32) :
    evalRounded 428 x y Paper.localFlux = eval x y Paper.localFlux ∧
    DyadicBound (k+k+2) 214 (eval x y Paper.localFlux) := by
  have fixed := RN_fixed_scaled_int (p := 428) (by decide)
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
  have flux : DyadicBound (k+k+2) 214 (eval x y Paper.localFlux) := by
    refine ⟨(sharp_flux sx sy).trans_lt (by decide +kernel), ?_⟩
    simp only [Paper.localFlux, Paper.rusanov, eval, Rat.cast_id, pow_two]
    exact ((avg.widen le_rfl (by decide : 213 ≤ 214)).sub
      (loss.widen (by omega : k+k+1 ≤ k+k+2) le_rfl)).2
  refine ⟨?_, flux⟩
  have last := flux.round fixed (by omega)
  simp only [Paper.localFlux, Paper.rusanov, evalRounded, eval, Rat.cast_id, pow_two] at last ⊢
  rw [show RN 428 (1/4) = 1/4 by decide +kernel, show RN 428 (1/2) = 1/2 by decide +kernel,
    xx.round fixed (by omega), yy.round fixed (by omega), sum.round fixed (by omega),
    avg.round fixed (by omega), jump.round fixed (by omega), prod.round fixed (by omega),
    loss.round fixed (by omega), last]

private theorem penultimateArithDiff {u : Triple ℚ} (hu : CompactDyadicStates u) :
    let f := Paper.localFlux
    evalRounded 428 u.2.1 u.2.2 f = eval u.2.1 u.2.2 f ∧
    evalRounded 428 u.1 u.2.1 f = eval u.1 u.2.1 f ∧
    DyadicBound 214 214 (eval u.2.1 u.2.2 f - eval u.1 u.2.1 f) := by
  obtain ⟨a, b, d⟩ := dyadic_state_bounds hu
  have ha := penultimateArithSize (hu.1 u.1 (by simp)).1
  have hb := penultimateArithSize (hu.1 u.2.1 (by simp)).1
  have hd := penultimateArithSize (hu.1 u.2.2 (by simp)).1
  obtain ⟨right, fr⟩ := penultimateArithFlux le_rfl b d hb hd
  obtain ⟨left, fl⟩ := penultimateArithFlux le_rfl a b ha hb
  exact ⟨right, left, (highArithDiff ha hb hd).trans_lt (by decide +kernel), (fr.sub fl).2⟩

theorem compactDyadic_penultimate_faces {u : Triple ℚ} (hu : CompactDyadicStates u) :
    let f := Paper.localFlux
    let a := u.1
    let b := u.2.1
    let d := u.2.2
    evalRounded 428 b d f = eval b d f ∧ evalRounded 428 a b f = eval a b f ∧
    RN 428 (eval b d f - eval a b f) = eval b d f - eval a b f := by
  obtain ⟨right, left, diff⟩ := penultimateArithDiff hu
  exact ⟨right, left, diff.round (RN_fixed_scaled_int (by decide)) (by decide)⟩

/-- At the two endpoints the significand needs just one bit. -/
private theorem penultimateArithFixed {k b : ℕ} {x : ℚ} (hk : 106 ≤ k) (bits : b+k ≤ 428)
    (size : |x| ≤ 2^b) (grid : ∃ n : ℤ, x * 2^k = (n : ℚ)) : RN 428 x = x := by
  have fixed := RN_fixed_scaled_int (p := 428) (by decide)
  rcases size.eq_or_lt with eq | lt
  · have small : ((2 : ℤ)^b).natAbs < 2^428 := by
      rw [Int.natAbs_pow, show (2 : ℤ).natAbs = 2 by decide]
      apply (pow_lt_pow_iff_right₀ (by decide : 1 < (2 : ℕ))).mpr
      omega
    have short : RN 428 (2^b) = 2^b := by
      simpa only [pow_zero, div_one, Int.cast_pow, Int.cast_ofNat] using fixed (2^b) 0 small
    rcases (abs_eq (by positivity : (0 : ℚ) ≤ 2^b)).mp eq with h | h
    · rwa [h]
    · rw [h, (RN_roundLaw 428 (by decide)).1, short]
  exact (show DyadicBound k b x from ⟨lt, grid⟩).round fixed bits

private theorem penultimateArithExact {k m b : ℕ} {r : ℚ} {u : Triple ℚ}
    (hu : CompactDyadicStates u) (hk : 106 ≤ k) (bits : b+k ≤ 428)
    (grid : DyadicBound k m
      (r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)))
    (sizes : |r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)| ≤ 2^b ∧
      |H Paper.localFlux r u| ≤ 2^b) :
    HRounded 428 Paper.localFlux r u = H Paper.localFlux r u := by
  have center := (dyadic_state_bounds hu).2.1
  have out := (center.widen hk (le_max_left 107 m)).sub (grid.widen le_rfl (le_max_right 107 m))
  have prod := penultimateArithFixed hk bits sizes.1 grid.2
  have last := penultimateArithFixed hk bits sizes.2 out.2
  obtain ⟨right, left, diff⟩ := compactDyadic_penultimate_faces hu
  simp only [HRounded, right, left, diff, prod]
  exact last

private theorem penultimateArithGuard {r c : ℚ} {u : Triple ℚ} (pos : 0 < r)
    (box : inBox r c u) (half : c ≤ 1/2) (step : c ≤ r*2^105) :
    |r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)| ≤ 2^105 ∧
    |H Paper.localFlux r u| ≤ 2^105 := by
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

private theorem penultimateArithOuter {x : ℚ} (field : DyadicField x)
    (num : x.num.natAbs < 10^32) (large : 5/4 ≤ |x|) : DyadicBound 105 107 x := by
  apply DyadicBound.of_field field (num.trans (by decide))
  rw [abs_fraction, div_le_div_iff₀ (by decide) (by exact_mod_cast x.den_pos)] at large
  have h : 5 * x.den ≤ x.num.natAbs * 4 := by exact_mod_cast large
  omega

/-- With a small center the two rectangles have interchanged radii. -/
private theorem penultimateArithCenter {u : Triple ℚ} (hu : CompactDyadicStates u)
    (hb : |u.2.1| ≤ 2) :
    let r : ℚ := 3/2^109
    |r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)| ≤ 2^106 ∧
    |H Paper.localFlux r u| ≤ 2^106 := by
  intro r
  let D := eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux
  have ha := penultimateArithSize (hu.1 u.1 (by simp)).1
  have hd := penultimateArithSize (hu.1 u.2.2 (by simp)).1
  have bound : |D| ≤ (10^32)^2 + 2*10^32 := by
    obtain ⟨rl, ru⟩ := highArithCorners hb hd (max_eq_right (by decide))
    obtain ⟨ll, lu⟩ := highArithCorners ha hb (max_eq_left (by decide))
    unfold D
    apply abs_le.mpr
    constructor <;> linarith only [rl, ru, ll, lu]
  have change : |r*D| ≤ 2^106 - 2 := by
    rw [abs_mul]
    exact (mul_le_mul_of_nonneg_left bound (abs_nonneg r)).trans (by decide +kernel)
  refine ⟨change.trans (by decide +kernel), (abs_sub u.2.1 (r*D)).trans ?_⟩
  exact (add_le_add hb change).trans (by decide +kernel)

private theorem penultimateArithNeighbors {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (lo : 2/2^109 < r)
    (box : inBox r (1/2) u) (left : 5/4 ≤ |u.1|) (right : 5/4 ≤ |u.2.2|) :
    HRounded 428 Paper.localFlux r u = H Paper.localFlux r u := by
  have a := penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 left
  have d := penultimateArithOuter (hu.2 _ (by simp)) (hu.1 _ (by simp)).1 right
  have step := dyadic_step_bound hr
  have coarse := step.mul (highArithCoarse a (dyadic_state_bounds hu).2.1 d)
  rcases highArithStep hr lo with eq | ge
  · rcases le_total |u.2.1| 2 with small | large
    · subst r
      exact penultimateArithExact hu (by decide) (by decide) coarse
        (penultimateArithCenter hu small)
    have b := penultimateArithOuter (hu.2 u.2.1 (by simp)) (hu.1 _ (by simp)).1
      (le_trans (by decide +kernel) large)
    have size (x : ℚ) (hx : x ∈ [u.1, u.2.1, u.2.2]) :=
      penultimateArithSize (hu.1 x hx).1
    have fr := (penultimateArithFlux (by decide) b d (size _ (by simp)) (size _ (by simp))).2
    have fl := (penultimateArithFlux (by decide) a b (size _ (by simp)) (size _ (by simp))).2
    obtain ⟨hc, hh⟩ := guard_sizes hu (lt_trans (by decide +kernel) lo) box
    exact penultimateArithExact (b := 107) hu (by decide) (by decide) (step.mul (fr.sub fl)) ⟨hc.le, hh.le⟩
  · exact penultimateArithExact hu (by decide) (by decide) coarse (highArithGuard ge box)

private theorem penultimateArithSteps {r : ℚ} (hr : CompactDyadicStep r) (lo : 2/2^109 < r) :
    (r = 3/2^109 ∨ r = 5/2^109 ∨ r = 7/2^109) ∨
    (4/2^109 ≤ r ∧ DyadicBound 108 110 r) ∨ 8/2^109 ≤ r := by
  obtain ⟨k, hk⟩ := (dyadic_step_bound hr).2
  have pos : (0 : ℚ) < 2^109 := by decide
  rw [div_lt_iff₀ pos, hk] at lo
  have large : (2 : ℤ) < k := by exact_mod_cast lo
  rcases (show (k = 3 ∨ k = 5 ∨ k = 7) ∨ k = 4 ∨ k = 6 ∨ 8 ≤ k by omega) with h | h | h | h
  · left
    simp only [eq_div_iff pos.ne', hk]
    exact_mod_cast h
  · have eq : r = 4/2^109 := by rw [eq_div_iff pos.ne', hk, h, Int.cast_ofNat]
    subst r
    exact .inr (.inl ⟨le_rfl, by decide +kernel, 2, by decide +kernel⟩)
  · have eq : r = 6/2^109 := by rw [eq_div_iff pos.ne', hk, h, Int.cast_ofNat]
    subst r
    exact .inr (.inl ⟨by decide +kernel, by decide +kernel, 3, by decide +kernel⟩)
  · right
    right
    rw [div_le_iff₀ pos, hk]
    exact_mod_cast h

theorem compactDyadic_penultimate_arithmetic {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (lo : 2/2^109 < r)
    (box : inBox r (1/2) u) :
    let f := Paper.localFlux
    let D := eval u.2.1 u.2.2 f - eval u.1 u.2.1 f
    HRounded 428 f r u ≠ H f r u →
      (r = 3/2^109 ∨ r = 5/2^109 ∨ r = 7/2^109) ∧
      (|u.1| < 5/4 ∨ |u.2.2| < 5/4) ∧
      (2^105 < |r*D| ∨ 2^105 < |H f r u|) := by
  intro f D ne
  have diff := (penultimateArithDiff hu).2.2
  have big : 2^105 < |r*D| ∨ 2^105 < |H f r u| := by
    by_contra! small
    exact ne (penultimateArithExact hu (by decide) (by decide) ((dyadic_step_bound hr).mul diff)
      small)
  refine ⟨?_, ?_, big⟩
  · rcases penultimateArithSteps hr lo with odd | ⟨ge, step⟩ | ge
    · exact odd
    · exact (ne (penultimateArithExact hu (by decide) (by decide) (step.mul diff)
        (highArithGuard ge box))).elim
    · have sizes := penultimateArithGuard (lt_trans (by decide +kernel) lo) box le_rfl
        (by linarith only [ge])
      exact (big.elim (not_lt_of_ge sizes.1) (not_lt_of_ge sizes.2)).elim
  · by_contra! large
    exact ne (penultimateArithNeighbors hr hu lo box large.1 large.2)

theorem compactDyadic_penultimate_error {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (lo : 2/2^109 < r)
    (box : inBox r (1/2) u) :
    |HRounded 428 Paper.localFlux r u - H Paper.localFlux r u| ≤ 1/2^300 := by
  let x := r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)
  let y := u.2.1 - RN 428 x
  obtain ⟨right, left, diff⟩ := compactDyadic_penultimate_faces hu
  obtain ⟨hc, hh⟩ := guard_sizes hu (lt_trans (by decide +kernel) lo) box
  have first : |y - H Paper.localFlux r u| ≤ 1/2^321 := by
    change |u.2.1 - RN 428 x - (u.2.1 - x)| ≤ _
    rw [sub_sub_sub_cancel_left, abs_sub_comm]
    by_cases small : |x| ≤ 2^105
    · have grid := (dyadic_step_bound hr).mul (penultimateArithDiff hu).2.2
      rw [penultimateArithFixed (by decide) (by decide) small grid.2, sub_self, abs_zero]
      decide +kernel
    apply (RN_relative 428 (by decide) x).trans
    exact (mul_le_mul_of_nonneg_left hc.le (by decide +kernel)).trans (by decide +kernel)
  have pre : |y| ≤ 2^108 := by
    rw [← sub_add_cancel y (H Paper.localFlux r u)]
    exact (abs_add_le _ _).trans ((add_le_add first hh.le).trans (by decide +kernel))
  simp only [HRounded, right, left, diff]
  apply (abs_sub_le (RN 428 y) y _).trans
  exact (add_le_add ((RN_relative 428 (by decide) y).trans
    (mul_le_mul_of_nonneg_left pre (by decide +kernel))) first).trans (by decide +kernel)

theorem compactDyadic_penultimate_small {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) (lo : 2/2^109 < r)
    (box : inBox r (2/5) u) :
    HRounded 428 Paper.localFlux r u ≠ H Paper.localFlux r u →
      (r = 3/2^109 ∨ r = 5/2^109) ∧ (|u.1| < 5/4 ∨ |u.2.2| < 5/4) := by
  intro ne
  obtain ⟨steps, small, big⟩ :=
    compactDyadic_penultimate_arithmetic hr hu lo (guard_widen box (by decide +kernel)) ne
  refine ⟨?_, small⟩
  rcases steps with h | h | h
  · exact .inl h
  · exact .inr h
  · have sizes := penultimateArithGuard (lt_trans (by decide +kernel) lo) box (by decide +kernel)
      (by rw [h]; decide +kernel)
    exact (big.elim (not_lt_of_ge sizes.1) (not_lt_of_ge sizes.2)).elim

end NumSpec.Edge
