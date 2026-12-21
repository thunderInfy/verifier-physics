namespace NumSpec.Edge

private theorem r405HalveFraction {x : ℚ} {n : ℤ} {j : ℕ} (h : x = (n : ℚ) / 2^j) :
    x.num.natAbs ≤ n.natAbs ∧ x.den ≤ 2^j ∧ DyadicField x := by
  have repr : x = Rat.divInt n ↑(2^j : ℕ) := by
    rw [Rat.divInt_eq_div, Int.cast_natCast, Nat.cast_pow, Nat.cast_ofNat, h]
  have dvd : x.den ∣ 2^j := by
    rw [repr]
    exact Int.natCast_dvd_natCast.mp (Rat.den_dvd _ _)
  obtain ⟨i, _, hi⟩ := (Nat.dvd_prime_pow Nat.prime_two).mp dvd
  refine ⟨?_, Nat.le_of_dvd (by positivity) dvd, i, hi⟩
  by_cases hn : n = 0
  · simp [h, hn]
  rw [repr]
  exact Int.natAbs_le_of_dvd_ne_zero (Rat.num_dvd _ (by positivity)) hn

private theorem r405HalveStep {r : ℚ} (hr : CompactDyadicStep r) {k : ℤ}
    (grid : r / 2 = (k : ℚ) / 2^109) : CompactDyadicStep (r / 2) := by
  obtain ⟨j, hj⟩ := hr.2.2
  have repr : r / 2 = (r.num : ℚ) / 2^(j+1) := by
    have hx := Rat.num_div_den r
    rw [hj, Nat.cast_pow, Nat.cast_ofNat] at hx
    rw [pow_succ, ← div_div, hx]
  obtain ⟨_, hd, dy⟩ := r405HalveFraction grid
  exact ⟨(r405HalveFraction repr).1.trans_lt hr.1, hd.trans_lt (by decide), dy⟩

private theorem r405HalveField {x : ℚ} (size : x.num.natAbs < 10^32 ∧ x.den < 10^32)
    (dy : DyadicField x) (bound : |2*x| < 10^32) :
    ((2*x).num.natAbs < 10^32 ∧ (2*x).den < 10^32) ∧ DyadicField (2*x) := by
  obtain ⟨j, hj⟩ := dy
  cases j with
  | zero =>
    -- Only integers can acquire a larger reduced numerator.
    have hx : (x.num : ℚ) = x := Rat.coe_int_num_of_den_eq_one hj
    have hd : (2*x).den = 1 := by
      have eq : 2*x = ((2*x.num : ℤ) : ℚ) := by rw [Int.cast_mul, Int.cast_ofNat, hx]
      rw [eq, Rat.den_intCast]
    rw [abs_fraction, hd, Nat.cast_one, div_one] at bound
    exact ⟨⟨by exact_mod_cast bound, by rw [hd]; decide⟩, 0, hd⟩
  | succ i =>
    have repr : 2*x = (x.num : ℚ) / 2^i := by
      have hx := Rat.num_div_den x
      rw [hj, Nat.cast_pow, Nat.cast_ofNat, pow_succ, ← div_div] at hx
      exact (congrArg ((2 : ℚ) * ·) hx).symm.trans (mul_div_cancel₀ _ (by norm_num))
    obtain ⟨hn, hd, hy⟩ := r405HalveFraction repr
    have le : 2^i ≤ x.den := by rw [hj]; exact Nat.pow_le_pow_right (by decide) (Nat.le_succ i)
    exact ⟨⟨hn.trans_lt size.1, (hd.trans le).trans_lt size.2⟩, hy⟩

private def r405HalveDouble (u : Triple ℚ) : Triple ℚ := (2*u.1, 2*u.2.1, 2*u.2.2)

private theorem r405HalveStates {r c : ℚ} (lo : 3 / 2^109 ≤ r / 2) (cap : c ≤ 41/100)
    {u : Triple ℚ} (hu : CompactDyadicStates u) (box : inBox r c u) :
    CompactDyadicStates (r405HalveDouble u) ∧ inBox (r/2) c (r405HalveDouble u) := by
  have keep (x : ℚ) (h : r * |x| ≤ c) : r/2 * |2*x| ≤ c := by
    rw [abs_mul, abs_of_pos (by norm_num : (0 : ℚ) < 2), ← mul_assoc, div_mul_cancel₀ _ (by norm_num)]
    exact h
  have bound (x : ℚ) (h : r * |x| ≤ c) : |2*x| < 10^32 := by
    linarith only [mul_le_mul_of_nonneg_right lo (abs_nonneg (2*x)), keep x h, cap]
  refine ⟨?_, keep _ box.1, keep _ box.2.1, keep _ box.2.2⟩
  simp [CompactDyadicStates, CompactStates, r405HalveDouble] at hu ⊢
  have a := r405HalveField hu.1.1 hu.2.1 (bound _ box.1)
  have b := r405HalveField hu.1.2.1 hu.2.2.1 (bound _ box.2.1)
  have d := r405HalveField hu.1.2.2 hu.2.2.2 (bound _ box.2.2)
  exact ⟨⟨a.1, b.1, d.1⟩, a.2, b.2, d.2⟩

private theorem r405HalveRN (p : ℕ) (x : ℚ) :
    RN p (2*x) = 2 * RN p x := by
  simpa only [zpow_one, mul_comm _ (2 : ℚ)] using fluxGrid_scale p x 1

private theorem r405HalveRN4 (p : ℕ) (x : ℚ) :
    RN p (4*x) = 4 * RN p x := by
  rw [show (4 : ℚ) = 2 * 2 by norm_num, mul_assoc, r405HalveRN, r405HalveRN, mul_assoc]

private theorem r405HalveFace (p : ℕ) (a b : ℚ) :
    evalRounded p (2*a) (2*b) Paper.localFlux = 4 * evalRounded p a b Paper.localFlux := by
  -- Both branches scale by four, with the rounded coefficients held fixed.
  have prod (x y : ℚ) : 2*x * (2*y) = 4*(x*y) := by ring
  have scale (x y : ℚ) : x * (4*y) = 4*(x*y) := by ring
  simp only [Paper.localFlux, Paper.rusanov, evalRounded]
  rw [prod, prod, r405HalveRN4, r405HalveRN4, ← mul_add, r405HalveRN4, scale, r405HalveRN4,
    abs_mul, abs_mul, abs_of_pos (by norm_num : (0 : ℚ) < 2),
    ← mul_max_of_nonneg _ _ (by norm_num : (0 : ℚ) ≤ 2), ← mul_sub, r405HalveRN,
    prod, r405HalveRN4, scale, r405HalveRN4, ← mul_sub, r405HalveRN4]

private theorem r405HalveH (p : ℕ) (r : ℚ) (u : Triple ℚ) :
    H Paper.localFlux (r/2) (r405HalveDouble u) = 2 * H Paper.localFlux r u ∧
    HRounded p Paper.localFlux (r/2) (r405HalveDouble u) = 2 * HRounded p Paper.localFlux r u := by
  rcases u with ⟨a, b, d⟩
  constructor
  · simp only [H, r405HalveDouble, localFlux_rescale (by norm_num : (0 : ℚ) < 2)]
    ring
  · simp only [HRounded, r405HalveDouble, r405HalveFace]
    rw [← mul_sub, r405HalveRN4, show ∀ x : ℚ, r/2 * (4*x) = 2*(r*x) by intro x; ring,
      r405HalveRN, ← mul_sub, r405HalveRN]

theorem compactDyadic_reduce_step (p : ℕ) {c : ℚ} (cap : c ≤ 41/100)
    {w : Witness} (hw : CompactDyadicWitness w)
    (bu : inBox w.lam c w.u) (bv : inBox w.lam c w.v) (ord : ordered w.u w.v)
    {k : ℤ} (kl : 3 ≤ k) (grid : w.lam = (k : ℚ)/2^109) :
    ∃ (K : ℤ) (z : Witness) (t : ℕ),
      3 ≤ K ∧ K ≤ k ∧ (K % 2 = 1 ∨ K = 4) ∧ k = K * 2^t ∧
      z.lam = (K : ℚ)/2^109 ∧ CompactDyadicWitness z ∧
      inBox z.lam c z.u ∧ inBox z.lam c z.v ∧ ordered z.u z.v ∧
      H Paper.localFlux z.lam z.v - H Paper.localFlux z.lam z.u =
        2^t * (H Paper.localFlux w.lam w.v - H Paper.localFlux w.lam w.u) ∧
      HRounded p Paper.localFlux z.lam z.v - HRounded p Paper.localFlux z.lam z.u =
        2^t * (HRounded p Paper.localFlux w.lam w.v - HRounded p Paper.localFlux w.lam w.u) := by
  generalize hn : k.toNat = n
  induction n using Nat.strong_induction_on generalizing k w with
  | h n ih =>
    by_cases stop : k % 2 = 1 ∨ k = 4
    · exact ⟨k, w, 0, kl, le_rfl, stop, by simp, grid, hw, bu, bv, ord, by simp, by simp⟩
    let j := k / 2
    have jl : 3 ≤ j := by unfold j; omega
    have split : k = j * 2 := by unfold j; omega
    have half : w.lam / 2 = (j : ℚ) / 2^109 := by
      rw [grid, split, Int.cast_mul, Int.cast_ofNat]
      ring
    have lo : 3 / 2^109 ≤ w.lam / 2 := by
      rw [half]
      exact div_le_div_of_nonneg_right (by exact_mod_cast jl) (by positivity)
    obtain ⟨hu, bu'⟩ := r405HalveStates lo cap hw.2.1 bu
    obtain ⟨hv, bv'⟩ := r405HalveStates lo cap hw.2.2 bv
    let y : Witness := ⟨w.lam / 2, r405HalveDouble w.u, r405HalveDouble w.v⟩
    have hy : CompactDyadicWitness y := ⟨r405HalveStep hw.1 half, hu, hv⟩
    have oy : ordered y.u y.v :=
      ⟨mul_le_mul_of_nonneg_left ord.1 (by norm_num : (0 : ℚ) ≤ 2),
       mul_le_mul_of_nonneg_left ord.2.1 (by norm_num : (0 : ℚ) ≤ 2),
       mul_le_mul_of_nonneg_left ord.2.2 (by norm_num : (0 : ℚ) ≤ 2)⟩
    obtain ⟨K, z, t, low, high, done, fac, gz, hz, bz, cz, oz, ex, rn⟩ :=
      ih j.toNat (by omega) (w := y) (k := j) hy bu' bv' oy jl half rfl
    refine ⟨K, z, t+1, low, by omega, done, ?_, gz, hz, bz, cz, oz, ?_, ?_⟩
    · rw [split, fac, pow_succ, mul_assoc]
    · rw [ex, pow_succ]
      dsimp only [y]
      rw [(r405HalveH p _ _).1, (r405HalveH p _ _).1, ← mul_sub, mul_assoc]
    · rw [rn, pow_succ]
      dsimp only [y]
      rw [(r405HalveH p _ _).2, (r405HalveH p _ _).2, ← mul_sub, mul_assoc]

end NumSpec.Edge
