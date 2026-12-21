namespace NumSpec.Edge

private theorem r424LocFace {p j b : ℕ} (hp : 422 ≤ p) (bits : 2*(j+b)+3 ≤ p)
    {x y S : ℚ} (hx : DyadicBound j b x) (hy : DyadicBound j b y)
    (sx : |x| ≤ S) (sy : |y| ≤ S) (limit : 2*S^2 < 2^(b+b+1)) :
    evalRounded p x y Paper.localFlux = eval x y Paper.localFlux ∧
    DyadicBound (j+j+2) (b+b+1) (eval x y Paper.localFlux) := by
  have fixed := RN_fixed_scaled_int (p := p) (by omega)
  have one : (1 : ℤ).natAbs < 2^p :=
    lt_of_lt_of_le (by decide : (1 : ℤ).natAbs < 2^3) (Nat.pow_le_pow_right (by decide) (by omega))
  have quarter : RN p (1/4) = 1/4 := by
    rw [show (4 : ℚ) = 2^2 by norm_num]
    simpa only [Int.cast_one] using fixed 1 2 one
  have half : RN p (1/2) = 1/2 := by simpa only [Int.cast_one, pow_one] using fixed 1 1 one
  have xx := hx.mul hx
  have yy := hy.mul hy
  have sum := xx.add yy
  have avg : DyadicBound (j+j+2) (b+b) (1/4 * (x*x + y*y)) := by
    rw [show (4 : ℚ) = 2^2 by norm_num]
    exact DyadicBound.shift (b := b+b) (d := 2) (sum.widen le_rfl (by omega))
  have jump := hy.sub hx
  have prod := (hx.absolute.maximum hy.absolute).mul jump
  have loss : DyadicBound (j+j+1) (b+b) (1/2 * (max |x| |y| * (y-x))) := by
    simpa only [pow_one] using DyadicBound.shift (b := b+b) (d := 1) prod
  have face : DyadicBound (j+j+2) (b+b+1) (eval x y Paper.localFlux) := by
    have bound : 3*S^2/2 ≤ 2*S^2 := by linarith only [sq_nonneg S]
    refine ⟨((sharp_flux sx sy).trans bound).trans_lt limit, ?_⟩
    simp only [Paper.localFlux, Paper.rusanov, eval, Rat.cast_id, pow_two]
    exact (avg.sub (loss.widen (by omega) le_rfl)).2
  refine ⟨?_, face⟩
  have last := face.round fixed (by omega)
  simp only [Paper.localFlux, Paper.rusanov, evalRounded, eval, Rat.cast_id, pow_two] at last ⊢
  rw [quarter, half, xx.round fixed (by omega), yy.round fixed (by omega),
    sum.round fixed (by omega), avg.round fixed (by omega), jump.round fixed (by omega),
    prod.round fixed (by omega), loss.round fixed (by omega), last]

/-- The difference fits the same magnitude bound as each face. The step adds
109 more denominator bits to the correction and final subtraction. -/
private theorem r424LocExact {p j b : ℕ} (hp : 422 ≤ p) (size : b ≤ 108)
    (outBits : b+2*j+111 ≤ p) {r c : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (pos : 0 < r) (box : inBox r c u) (half : c ≤ 1/2)
    (left : DyadicBound j b u.1) (mid : DyadicBound j b u.2.1)
    (right : DyadicBound j b u.2.2) :
    HRounded p Paper.localFlux r u = H Paper.localFlux r u := by
  let S := max |u.1| (max |u.2.1| |u.2.2|)
  have ha : |u.1| ≤ S := le_max_left _ _
  have hb : |u.2.1| ≤ S := le_max_of_le_right (le_max_left _ _)
  have hd : |u.2.2| ≤ S := le_max_of_le_right (le_max_right _ _)
  have small : S < 2^b := max_lt left.1 (max_lt mid.1 right.1)
  have cap : r*S ≤ c := by
    unfold S
    rw [mul_max_of_nonneg _ _ pos.le, mul_max_of_nonneg _ _ pos.le]
    exact max_le box.1 (max_le box.2.1 box.2.2)
  have tight : inBox r (r*S) u :=
    ⟨mul_le_mul_of_nonneg_left ha pos.le, mul_le_mul_of_nonneg_left hb pos.le,
      mul_le_mul_of_nonneg_left hd pos.le⟩
  have sizes := arith427Guard pos tight (cap.trans half) le_rfl
  have limit : 2*S^2 < 2^(b+b+1) := by
    rw [pow_succ (2 : ℚ) (b+b), pow_add, sq, mul_comm (2 : ℚ)]
    exact mul_lt_mul_of_pos_right (mul_self_lt_mul_self ((abs_nonneg _).trans ha) small)
      (by decide)
  have bits : 2*(j+b)+3 ≤ p := by omega
  obtain ⟨er, fr⟩ := r424LocFace hp bits mid right hb hd limit
  obtain ⟨el, fl⟩ := r424LocFace hp bits left mid ha hb limit
  have diff : DyadicBound (j+j+2) (b+b+1)
      (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux) :=
    ⟨(highArithDiff ha hb hd).trans_lt limit, (fr.sub fl).2⟩
  have corr : DyadicBound (109+(j+j+2)) b _ :=
    ⟨sizes.1.trans_lt small, ((dyadic_step_bound hr).mul diff).2⟩
  have out : DyadicBound (109+(j+j+2)) b (H Paper.localFlux r u) :=
    ⟨sizes.2.trans_lt small, ((mid.widen (by omega) le_rfl).sub corr).2⟩
  have fixed := RN_fixed_scaled_int (p := p) (by omega)
  simp only [HRounded, er, el, diff.round fixed (by omega), corr.round fixed (by omega)]
  exact out.round fixed (by omega)

private theorem r424LocReduce {p b j m : ℕ} {n : ℤ} (hp : 422 ≤ p)
    {r c : ℚ} {u : Triple ℚ} (hr : CompactDyadicStep r) (hu : CompactDyadicStates u)
    (lo : 2/2^109 < r) (pos : 0 < r) (box : inBox r c u) (half : c ≤ 1/2)
    (changed : HRounded p Paper.localFlux r u ≠ H Paper.localFlux r u)
    (cap : c < ((n : ℚ) + 1)/2^109 * 2^b) (cut : 10^32 ≤ m * 2^(j+1))
    (stepBits : b+2*106+111 ≤ p) (fieldBits : 107+2*j+111 ≤ p)
    (size : b ≤ 108) :
    (∃ k : ℤ, 3 ≤ k ∧ k ≤ n ∧ r = (k : ℚ)/2^109) ∧
      (|u.1| < m ∨ |u.2.1| < m ∨ |u.2.2| < m) := by
  constructor
  · obtain ⟨k, hk⟩ := (dyadic_step_bound hr).2
    have two : (0 : ℚ) < 2^109 := by decide
    rw [div_lt_iff₀ two, hk] at lo
    have gt : (2 : ℤ) < k := by exact_mod_cast lo
    refine ⟨k, by omega, ?_, (eq_div_iff two.ne').mpr hk⟩
    by_contra! big
    have ge : ((n : ℚ) + 1)/2^109 ≤ r := by
      rw [div_le_iff₀ two, hk]
      exact_mod_cast (show n + 1 ≤ k by omega)
    have bound {x : ℚ} (grid : DyadicBound 106 107 x) (h : r * |x| ≤ c) :
        DyadicBound 106 b x := by
      refine ⟨?_, grid.2⟩
      exact lt_of_mul_lt_mul_left ((h.trans_lt cap).trans_le
        (mul_le_mul_of_nonneg_right ge (by positivity))) pos.le
    obtain ⟨a, b, d⟩ := dyadic_state_bounds hu
    exact changed (r424LocExact hp size stepBits hr pos box half
      (bound a box.1) (bound b box.2.1) (bound d box.2.2))
  · by_contra! large
    have bound {x : ℚ} (mem : x ∈ [u.1, u.2.1, u.2.2]) (h : (m : ℚ) ≤ |x|) :
        DyadicBound j 107 x := by
      have num := (hu.1 x mem).1
      apply DyadicBound.of_field (hu.2 x mem) (num.trans (by decide))
      rw [abs_fraction, le_div_iff₀ (by exact_mod_cast x.den_pos)] at h
      have prod : m * x.den ≤ x.num.natAbs := by exact_mod_cast h
      exact lt_of_mul_lt_mul_left (prod.trans_lt (num.trans_le cut)) (Nat.zero_le _)
    exact changed (r424LocExact hp (by decide) fieldBits hr pos box half
      (bound (by simp) large.1) (bound (by simp) large.2.1) (bound (by simp) large.2.2))

/-- Closed upper bound for the geometric reduction of a disagreement. -/
def range424Guard : ℚ := (16*2^106/5 + 3333210)/2^109

theorem compactDyadic_424_localize {p : ℕ} (hp : 424 ≤ p) {r c : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u)
    (lo : 2/2^109 < r)
    (hi : c ≤ range424Guard)
    (box : inBox r c u)
    (changed : HRounded p Paper.localFlux r u ≠ H Paper.localFlux r u) :
    (∃ k : ℤ, 3 ≤ k ∧ k ≤ 102 ∧ r = (k : ℚ)/2^109) ∧
      (|u.1| < 5 ∨ |u.2.1| < 5 ∨ |u.2.2| < 5) := by
  have pos : 0 < r := lt_trans (by decide +kernel) lo
  have cap : c < 103/256 := hi.trans_lt (by decide +kernel)
  have half : c ≤ 1/2 := cap.le.trans (by decide +kernel)
  exact r424LocReduce (b := 101) (j := 103) (m := 5) (by omega) hr hu lo pos box half
    changed (cap.trans_le (by decide +kernel)) (by decide) (by omega) (by omega)
    (by decide)

theorem compactDyadic_423_localize {p : ℕ} (hp : 423 ≤ p) {r c : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u)
    (lo : 2/2^109 < r)
    (hi : c ≤ first428E + 2 * first428Step)
    (box : inBox r c u)
    (changed : HRounded p Paper.localFlux r u ≠ H Paper.localFlux r u) :
    (∃ k : ℤ, 3 ≤ k ∧ k ≤ 204 ∧ r = (k : ℚ)/2^109) ∧
      (|u.1| < 10 ∨ |u.2.1| < 10 ∨ |u.2.2| < 10) := by
  have pos : 0 < r := lt_trans (by decide +kernel) lo
  have cap : c < 205/512 := hi.trans_lt (by decide +kernel)
  have half : c ≤ 1/2 := cap.le.trans (by decide +kernel)
  exact r424LocReduce (b := 100) (j := 102) (m := 10) (by omega) hr hu lo pos box half
    changed (cap.trans_le (by decide +kernel)) (by decide) (by omega) (by omega)
    (by decide)

theorem compactDyadic_422_localize {p : ℕ} (hp : 422 ≤ p) {r c : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u)
    (lo : 2/2^109 < r)
    (hi : c ≤ first428E + first428Step)
    (box : inBox r c u)
    (changed : HRounded p Paper.localFlux r u ≠ H Paper.localFlux r u) :
    (∃ k : ℤ, 3 ≤ k ∧ k ≤ 409 ∧ r = (k : ℚ)/2^109) ∧
      (|u.1| < 10 ∨ |u.2.1| < 10 ∨ |u.2.2| < 10) := by
  have pos : 0 < r := lt_trans (by decide +kernel) lo
  have cap : c < 410/1024 := hi.trans_lt (by decide +kernel)
  have half : c ≤ 1/2 := cap.le.trans (by decide +kernel)
  exact r424LocReduce (b := 99) (j := 102) (m := 10) hp hr hu lo pos box half
    changed (cap.trans_le (by decide +kernel)) (by decide) (by omega) (by omega)
    (by decide)

end NumSpec.Edge
