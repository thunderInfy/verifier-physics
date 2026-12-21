namespace NumSpec.Edge

-- Bound both signs of the jump term before choosing the side of the small field.
private theorem r405CornerNeighbors {x y s : ℚ} (large : 2^82 < s)
    (small : |x| ≤ 6001) (lo : -s ≤ y) (hi : y ≤ 0) :
    |x| ≤ s ∧ |y| ≤ s ∧
    5*(x^2 + y^2 + 2*s*(x+y)) ≤ 6*s^2 ∧
    5*(x^2 + y^2 - 2*s*(x+y)) ≤ 16*s^2 := by
  have hs : 0 ≤ s := (by decide : (0 : ℚ) ≤ 2^82).trans large.le
  have tiny : 15*|x| ≤ s := by linarith only [small, large]
  have hx : |x| ≤ s := by linarith only [tiny, hs]
  have hy : |y| ≤ s := abs_le.mpr ⟨lo, hi.trans hs⟩
  have xx := mul_le_mul_of_nonneg_left hx (abs_nonneg x)
  rw [← sq, sq_abs] at xx
  have yy := pow_le_pow_left₀ (abs_nonneg y) hy 2
  rw [sq_abs] at yy
  have err : 5*(x^2 + 2*s*|x|) ≤ s^2 := by
    linarith only [xx, mul_le_mul_of_nonneg_left tiny hs]
  refine ⟨hx, hy, ?_, ?_⟩
  · linarith only [err, yy, mul_le_mul_of_nonneg_left (le_abs_self x) hs,
      mul_le_mul_of_nonneg_left hi hs]
  · linarith only [err, yy, mul_le_mul_of_nonneg_left (neg_le_abs x) hs,
      mul_le_mul_of_nonneg_left lo hs]

private theorem r405CornerFlux {a s c : ℚ} (large : 2^82 < s)
    (fields : (|a| ≤ 6001 ∧ -s ≤ c ∧ c ≤ 0) ∨ (-s ≤ a ∧ a ≤ 0 ∧ |c| ≤ 6001)) :
    |a| ≤ s ∧ |c| ≤ s ∧
    7*s^2 ≤ 10*(eval s c Paper.localFlux - eval a s Paper.localFlux) ∧
    5*(eval s c Paper.localFlux - eval a s Paper.localFlux) ≤ 9*s^2 := by
  have bounds : |a| ≤ s ∧ |c| ≤ s ∧
      5*(a^2 + c^2 + 2*s*(a+c)) ≤ 6*s^2 ∧
      5*(a^2 + c^2 - 2*s*(a+c)) ≤ 16*s^2 := by
    rcases fields with ⟨small, lo, hi⟩ | ⟨lo, hi, small⟩
    · exact r405CornerNeighbors large small lo hi
    · obtain ⟨hc, ha, l, h⟩ := r405CornerNeighbors large small lo hi
      rw [add_comm a c, add_comm (a^2) (c^2)]
      exact ⟨ha, hc, l, h⟩
  obtain ⟨ha, hc, l, h⟩ := bounds
  have hs := (abs_nonneg a).trans ha
  refine ⟨ha, hc, ?_⟩
  simp only [local_formula, speed, abs_of_nonneg hs, max_eq_left hc, max_eq_right ha]
  constructor
  · linarith only [l, sq_nonneg c]
  · linarith only [h, sq_nonneg a]

private theorem r405CornerSizes {s T r Δ B : ℚ} (pos : 0 < r) (hs : 0 < s)
    (top : s ≤ T) (lower : 2/5 ≤ r*T) (upper : r*T ≤ 41/100)
    (cap : 20*T ≤ 27*B) (lo : 7*s^2 ≤ 10*Δ) (hi : 5*Δ ≤ 9*s^2) :
    |r*Δ| < B ∧ |s-r*Δ| < B := by
  have ht := hs.trans_le top
  have rs := (mul_le_mul_of_nonneg_left top pos.le).trans upper
  have nonneg : 0 ≤ r*Δ :=
    mul_nonneg pos.le (by linarith only [lo, sq_nonneg s])
  have corr : 500*(r*Δ) ≤ 369*s := by
    linarith only [mul_le_mul_of_nonneg_left hi pos.le, mul_le_mul_of_nonneg_right rs hs.le]
  have factor : 0 ≤ 10 - 7*r*(T+s) := by linarith only [rs, upper]
  have out : 25*(s-r*Δ) ≤ 18*T := by
    linarith only [mul_le_mul_of_nonneg_left lo pos.le,
      mul_nonneg (sub_nonneg.mpr top) factor, mul_le_mul_of_nonneg_right lower ht.le]
  rw [abs_of_nonneg nonneg, abs_of_nonneg (show 0 ≤ s-r*Δ by linarith only [corr, hs])]
  constructor
  · linarith only [corr, top, cap, ht]
  · linarith only [out, cap, ht]

private theorem r405CornerGrid {j d b : ℕ} {x : ℚ} (den : j+d = 106)
    (bound : |x| < 2^b) (grid : ∃ Z : ℤ, x = (Z : ℚ)/2^106 ∧ 2^d ∣ Z) :
    DyadicBound j b x := by
  obtain ⟨Z, eq, n, rfl⟩ := grid
  refine ⟨bound, n, ?_⟩
  rw [eq, Int.cast_mul, Int.cast_pow, Int.cast_ofNat, ← den, pow_add]
  field_simp

theorem compactDyadic_405_corner {p d : ℕ} (hp : 405 ≤ p) (depth : d ≤ 12)
    {r T : ℚ} {u : Triple ℚ}
    (step : CompactDyadicStep r) (pos : 0 < r)
    (lower : 2/5 ≤ r*T) (upper : r*T ≤ 41/100)
    (cap : 20*T ≤ 27*2^(82+2*d))
    (center : 2^82 < u.2.1) (top : u.2.1 ≤ T)
    (fields : (|u.1| ≤ 6001 ∧ -u.2.1 ≤ u.2.2 ∧ u.2.2 ≤ 0) ∨
              (-u.2.1 ≤ u.1 ∧ u.1 ≤ 0 ∧ |u.2.2| ≤ 6001))
    (grid : ∀ x ∈ [u.1, u.2.1, u.2.2], ∃ Z : ℤ, x = (Z : ℚ)/2^106 ∧ 2^d ∣ Z) :
    HRounded p Paper.localFlux r u = H Paper.localFlux r u := by
  let b := 82+2*d
  let j := 106-d
  have den : j+d = 106 := by omega
  have bits : 2*(j+(b+1))+3 ≤ p := by omega
  have hs := lt_trans (by decide : (0 : ℚ) < 2^82) center
  obtain ⟨ha, hc, lo, hi⟩ := r405CornerFlux center fields
  have hb : |u.2.1| ≤ u.2.1 := (abs_of_pos hs).le
  have sizes := r405CornerSizes pos hs top lower upper cap lo hi
  have wide : u.2.1 < 2^(b+1) := by
    change 20*T ≤ 27*2^b at cap
    rw [pow_succ]
    linarith only [hs, top, cap]
  have left := r405CornerGrid den (ha.trans_lt wide) (grid _ (by simp))
  have mid := r405CornerGrid den (hb.trans_lt wide) (grid _ (by simp))
  have right := r405CornerGrid den (hc.trans_lt wide) (grid _ (by simp))
  have limit : 2*u.2.1^2 < 2^((b+1)+(b+1)+1) := by
    rw [pow_succ (2 : ℚ) ((b+1)+(b+1)), pow_add, sq, mul_comm (2 : ℚ)]
    exact mul_lt_mul_of_pos_right (mul_self_lt_mul_self hs.le wide) (by decide)
  obtain ⟨er, fr⟩ := r405LocFace hp bits mid right hb hc limit
  obtain ⟨el, fl⟩ := r405LocFace hp bits left mid ha hb limit
  have diff : DyadicBound (j+j+2) ((b+1)+(b+1)+1)
      (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux) :=
    ⟨(highArithDiff ha hb hc).trans_lt limit, (fr.sub fl).2⟩
  have corr : DyadicBound (109+(j+j+2)) b _ :=
    ⟨sizes.1, ((dyadic_step_bound step).mul diff).2⟩
  -- Only the scaled integer is needed from the center at the output denominator.
  have aligned : DyadicBound (109+(j+j+2)) (b+1) u.2.1 := mid.widen (by omega) le_rfl
  have out : DyadicBound (109+(j+j+2)) b (H Paper.localFlux r u) :=
    ⟨sizes.2, (aligned.sub (corr.widen le_rfl (by omega))).2⟩
  have fixed := RN_fixed_scaled_int (p := p) (by omega)
  simp only [HRounded, er, el, diff.round fixed (by omega), corr.round fixed (by omega)]
  exact out.round fixed (by omega)

end NumSpec.Edge
