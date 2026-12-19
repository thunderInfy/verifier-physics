namespace NumSpec.Edge

-- Scaling changes the spacing by the same factor as the argument.
private theorem fluxGrid_scale (p : ℕ) (x : ℚ) (k : ℤ) :
    RN p (x * 2^k) = RN p x * 2^k := by
  by_cases hx : x = 0
  · simp [hx, RN]
  have two : (0 : ℚ) < 2 := by norm_num
  have pos := zpow_pos two k
  have nz := mul_ne_zero hx pos.ne'
  obtain ⟨lo, hi⟩ := binaryExponent_bounds x hx
  have he : binaryExponent (x * 2^k) = binaryExponent x + k := by
    apply binaryExponent_eq _ nz
    · rw [abs_mul, abs_of_pos pos, zpow_add₀ two.ne']
      exact mul_le_mul_of_nonneg_right lo pos.le
    · rw [abs_mul, abs_of_pos pos, add_right_comm, zpow_add₀ two.ne']
      exact mul_lt_mul_of_pos_right hi pos
  have spacing : (2 : ℚ)^(binaryExponent (x * 2^k) + 1 - (p : ℤ)) =
      2^(binaryExponent x + 1 - (p : ℤ)) * 2^k := by
    rw [he, ← zpow_add₀ two.ne']
    congr 1
    omega
  simp only [RN, if_neg nz, if_neg hx, spacing, mul_div_mul_right _ _ pos.ne', mul_assoc]

/-- A rounded significand remains exact after division by any power of two. -/
theorem RN_fixed_shift (p : ℕ) (hp : 3 ≤ p) (x : ℚ) (j : ℕ) :
    RN p ((1 / 2^j) * RN p x) = (1 / 2^j) * RN p x := by
  obtain ⟨i, k, hi, repr⟩ := dyadicLower_index p x
  have fixed (n : ℤ) (hn : |n| < 2^p) : RN p n = n := by
    have h : n.natAbs < 2^p := by
      rw [← Nat.cast_lt (α := ℤ), Int.natCast_natAbs, Nat.cast_pow, Nat.cast_ofNat]
      exact hn
    simpa using RN_fixed_scaled_int hp n 0 h
  have coeff : RN p i = i := by
    rcases hi.lt_or_eq with small | carry
    · exact fixed i small
    have one : RN p 1 = 1 := by
      simpa using fixed 1 (by
        rw [abs_one]
        exact one_lt_pow₀ (by decide) (by omega))
    have power : RN p (2^p) = 2^p := by
      simpa only [one, one_mul, zpow_natCast] using fluxGrid_scale p 1 (p : ℤ)
    rcases (abs_eq (by positivity)).mp carry with h | h
    · rw [h, Int.cast_pow, Int.cast_ofNat, power]
    · rw [h, Int.cast_neg, Int.cast_pow, Int.cast_ofNat, (RN_roundLaw p hp).1, power]
  rw [repr, mul_comm (1 / _), one_div, ← zpow_natCast, ← zpow_neg,
    fluxGrid_scale, fluxGrid_scale, coeff]

theorem flux214_square {p : ℕ} (hp : 214 ≤ p) {x : ℚ} (hx : MarginState x) :
    RN p (x*x) = x*x := by
  obtain ⟨k, hk⟩ := hx.2.2
  have small : (x.num * x.num).natAbs < 2^p := by
    rw [Int.natAbs_mul]
    exact (Nat.mul_lt_mul_of_lt_of_lt hx.1 hx.1).trans_le
      (le_trans (by decide : 10^32 * 10^32 ≤ 2^214) (Nat.pow_le_pow_right (by decide) hp))
  have repr := (Rat.num_div_den x).symm
  rw [hk, Nat.cast_pow, Nat.cast_ofNat] at repr
  rw [repr, div_mul_div_comm, ← Int.cast_mul, ← pow_add]
  exact RN_fixed_scaled_int (by omega) _ _ small

theorem flux214_jump {p : ℕ} (hp : 214 ≤ p) {x y : ℚ} (hx : MarginState x)
    (hy : MarginState y) : RN p (y-x) = y-x := by
  have grid {z : ℚ} (hz : MarginState z) : DyadicBound 106 107 z :=
    DyadicBound.of_field hz.2.2 (hz.1.trans (by decide)) (hz.2.1.trans (by decide))
  exact ((grid hy).sub (grid hx)).round (RN_fixed_scaled_int (by omega : 3 ≤ p)) hp

-- Only the sum and the product still need rounding before subtraction.
private theorem fluxGrid_pre {p : ℕ} (hp : 214 ≤ p) {x y : ℚ} (hx : MarginState x)
    (hy : MarginState y) :
    verdictFluxPre p x y =
      RN p (x^2+y^2) / 4 - RN p (max |x| |y| * (y-x)) / 2 := by
  have h : 3 ≤ p := by omega
  have unit (j : ℕ) : RN p (1 / 2^j) = 1 / 2^j := by
    have small : (1 : ℤ).natAbs < 2^p :=
      lt_of_lt_of_le (by decide : (1 : ℤ).natAbs < 2^3) (Nat.pow_le_pow_right (by decide) h)
    simpa only [Int.cast_one] using RN_fixed_scaled_int h 1 j small
  rw [verdictFluxPre, flux214_square hp hx, flux214_square hp hy, flux214_jump hp hx hy,
    show (4 : ℚ) = 2^2 by norm_num, unit 2, RN_fixed_shift p h _ 2]
  have half := unit 1
  have shift (t : ℚ) := RN_fixed_shift p h t 1
  simp only [pow_one] at half shift
  rw [half, shift, ← sq, ← sq]
  ring

theorem flux214_error {p : ℕ} (hp : 214 ≤ p) {x y : ℚ} (hx : MarginState x) (hy : MarginState y) :
    |verdictFluxPre p x y - eval x y Paper.localFlux| ≤
      (1 / (2 : ℚ)^214) * ((x^2+y^2)/4 + max |x| |y| * |y-x| / 2) := by
  have rel (z : ℚ) : |RN p z - z| ≤ (1 / (2 : ℚ)^214) * |z| :=
    (RN_relative p (by omega) z).trans (mul_le_mul_of_nonneg_right
      (one_div_le_one_div_of_le (by positivity) (pow_le_pow_right₀ (by decide) hp)) (abs_nonneg _))
  have sum := rel (x^2+y^2)
  have prod := rel (max |x| |y| * (y-x))
  rw [abs_of_nonneg (add_nonneg (sq_nonneg x) (sq_nonneg y))] at sum
  rw [abs_mul, abs_of_nonneg (le_max_of_le_left (abs_nonneg x))] at prod
  rw [fluxGrid_pre hp hx hy, local_formula, speed]
  have diff (a b c d : ℚ) :
      a/4 - b/2 - (c/4 + -d/2) = (a-c)/4 - (b-d)/2 := by ring
  rw [← neg_sub y x, mul_neg, diff]
  apply (abs_sub _ _).trans
  rw [abs_div, abs_div, abs_of_pos (by decide : (0 : ℚ) < 4),
    abs_of_pos (by decide : (0 : ℚ) < 2)]
  exact (add_le_add (div_le_div_of_nonneg_right sum (by decide : (0 : ℚ) ≤ 4))
    (div_le_div_of_nonneg_right prod (by decide : (0 : ℚ) ≤ 2))).trans_eq (by ring)

-- The input with the finer denominator bounds the common scale.
private theorem fluxGrid_pair {x y M : ℚ} (hx : MarginState x) (hy : MarginState y)
    (lx : 9*M/10 ≤ |x|) (ly : 9*M/10 ≤ |y|) :
    ∃ k : ℕ, DyadicBound k 107 x ∧ DyadicBound k 107 y ∧ M * 2^k < 10^32 * 10/9 := by
  obtain ⟨i, hi⟩ := hx.2.2
  obtain ⟨j, hj⟩ := hy.2.2
  have grid {z : ℚ} {k : ℕ} (hz : MarginState z) (hd : z.den ∣ 2^k) :
      DyadicBound k 107 z := by
    obtain ⟨n, hn⟩ := margin_grid hd
    rw [Nat.cast_pow, Nat.cast_ofNat] at hn
    exact ⟨(margin_size hz).trans (by decide +kernel), n, hn⟩
  have bound {z : ℚ} {k : ℕ} (hz : MarginState z) (lo : 9*M/10 ≤ |z|) (hd : z.den = 2^k) :
      M * 2^k < 10^32 * 10/9 := by
    rw [abs_fraction, hd, Nat.cast_pow, Nat.cast_ofNat, le_div_iff₀ (by positivity)] at lo
    have small : (z.num.natAbs : ℚ) < 10^32 := by exact_mod_cast hz.1
    linarith only [lo, small]
  rcases le_total i j with h | h
  · exact ⟨j, grid hx (by rw [hi]; exact pow_dvd_pow _ h), grid hy (dvd_of_eq hj), bound hy ly hj⟩
  · exact ⟨i, grid hx (dvd_of_eq hi), grid hy (by rw [hj]; exact pow_dvd_pow _ h), bound hx lx hi⟩

private theorem fluxGrid_round {p k b : ℕ} (hp : 214 ≤ p) {M z : ℚ}
    (hm : 0 ≤ M) (bound : M * 2^k < 10^32 * 10/9)
    (grid : DyadicBound (k+k) b z) (size : |z| ≤ 2 * M^2) : RN p z = z := by
  obtain ⟨n, hn⟩ := grid.2
  have pos : (0 : ℚ) < 2^(k+k) := by positivity
  have small : (n.natAbs : ℚ) < 2^214 := calc
    _ = |z| * 2^(k+k) := by rw [Nat.cast_natAbs, Int.cast_abs, ← hn, abs_mul, abs_of_pos pos]
    _ ≤ 2 * M^2 * 2^(k+k) := mul_le_mul_of_nonneg_right size pos.le
    _ = 2 * (M * 2^k)^2 := by rw [pow_add]; ring
    _ ≤ 2 * (10^32 * 10/9)^2 :=
      mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (by positivity) bound.le _) (by decide)
    _ < _ := by decide +kernel
  have bits : n.natAbs < 2^214 := by exact_mod_cast small
  rw [(eq_div_iff pos.ne').mpr hn]
  exact RN_fixed_scaled_int (by omega : 3 ≤ p) n _ (bits.trans_le (Nat.pow_le_pow_right (by decide) hp))

theorem flux214_exact {p : ℕ} (hp : 214 ≤ p) {x y M : ℚ} (hx : MarginState x) (hy : MarginState y)
    (ux : |x| ≤ M) (uy : |y| ≤ M) (lx : 9*M/10 ≤ |x|) (ly : 9*M/10 ≤ |y|) :
    verdictFluxPre p x y = eval x y Paper.localFlux := by
  obtain ⟨k, gx, gy, bound⟩ := fluxGrid_pair hx hy lx ly
  have hm := (abs_nonneg x).trans ux
  have sum : RN p (x^2+y^2) = x^2+y^2 := by
    rw [sq x, sq y]
    apply fluxGrid_round hp hm bound ((gx.mul gx).add (gy.mul gy))
    rw [two_mul, sq]
    apply (abs_add_le _ _).trans
    rw [abs_mul, abs_mul]
    exact add_le_add (mul_le_mul ux ux (abs_nonneg _) hm) (mul_le_mul uy uy (abs_nonneg _) hm)
  have prod : RN p (max |x| |y| * (y-x)) = max |x| |y| * (y-x) := by
    apply fluxGrid_round hp hm bound ((gx.absolute.maximum gy.absolute).mul (gy.sub gx))
    rw [abs_mul, abs_of_nonneg (le_max_of_le_left (abs_nonneg x))]
    exact (mul_le_mul (max_le ux uy) ((abs_sub _ _).trans (add_le_add uy ux))
      (abs_nonneg _) hm).trans_eq (by ring)
  rw [fluxGrid_pre hp hx hy, sum, prod, local_formula, speed]
  ring

end NumSpec.Edge
