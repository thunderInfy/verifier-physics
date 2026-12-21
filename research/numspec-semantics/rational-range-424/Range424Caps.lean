namespace NumSpec.Edge

private theorem r424Cap_denominator {h n g t d : ℤ}
    (hp : 0 < h) (np : 0 < n) (nz : g ≠ 0) (tiny : |g| ≤ 35)
    (cover : ∀ z : ℤ, 1 ≤ z → z ≤ 13 → z^2 ∣ 5*g → z ∣ d)
    (square : n^2*t = 5*g*h^2) : n ∣ d*h := by
  let c := n.natAbs.gcd h.natAbs
  let z := n.natAbs / c
  let y := h.natAbs / c
  have cp : 0 < c := Nat.gcd_pos_of_pos_left _ (by omega)
  have cn : c*z = n.natAbs := Nat.mul_div_cancel' (Nat.gcd_dvd_left _ _)
  have ch : c*y = h.natAbs := Nat.mul_div_cancel' (Nat.gcd_dvd_right _ _)
  have zp : 1 ≤ (z : ℤ) := by
    have : z ≠ 0 := by
      intro hz
      rw [hz, mul_zero] at cn
      omega
    exact_mod_cast Nat.one_le_iff_ne_zero.mpr this
  have cop : Nat.Coprime z y := Nat.coprime_div_gcd_div_gcd cp
  have div : n.natAbs^2 ∣ (5*g).natAbs * h.natAbs^2 := by
    have hd := Int.natAbs_dvd_natAbs.mpr (show n^2 ∣ 5*g*h^2 from ⟨t, square.symm⟩)
    rwa [Int.natAbs_mul, Int.natAbs_pow, Int.natAbs_pow] at hd
  have zd : (z : ℤ)^2 ∣ 5*g := by
    apply Int.natAbs_dvd_natAbs.mp
    rw [Int.natAbs_pow, Int.natAbs_natCast]
    apply (cop.pow 2 2).dvd_of_dvd_mul_right
    apply Nat.dvd_of_mul_dvd_mul_left (pow_pos cp 2)
    rw [← mul_pow, cn, mul_left_comm, ← mul_pow, ch]
    exact div
  have zu : (z : ℤ) ≤ 13 := by
    have bound := Int.le_of_dvd (abs_pos.mpr (mul_ne_zero (by decide) nz))
      ((dvd_abs _ _).mpr zd)
    rw [abs_mul, abs_of_pos (by decide : (0 : ℤ) < 5)] at bound
    nlinarith only [bound, tiny]
  have dz := cover z zp zu zd
  have hn : (c : ℤ)*z = n := by
    rw [← Nat.cast_mul, cn, Int.ofNat_natAbs_of_nonneg np.le]
  have hh : (c : ℤ)*y = h := by
    rw [← Nat.cast_mul, ch, Int.ofNat_natAbs_of_nonneg hp.le]
  rw [← hn, ← hh, mul_left_comm]
  exact mul_dvd_mul_left _ (dvd_mul_of_dvd_left dz _)

private theorem r424Cap_height {a b h H : ℤ}
    (hp : 0 < h) (ap : 0 < a) (cap : b < a*(H+1))
    (cost : a*h^2 ≤ b*h) : h ≤ H := by
  rw [sq, ← mul_assoc] at cost
  have lt := (le_of_mul_le_mul_right cost hp).trans_lt cap
  have := lt_of_mul_lt_mul_left lt ap.le
  omega

/-- Bounds for enumerating the height and the reduced denominator of h/n. -/
theorem compactDyadic_424_caps {k M P h n e g t H d : ℤ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (side : e = -1 ∨ e = 1)
    (hp : 0 < h) (np : 0 < n) (five : 5 ∣ n)
    (nz : g ≠ 0) (tiny : |g| ≤ 35) (dp : 0 < d)
    (cover : ∀ z : ℤ, 1 ≤ z → z ≤ 13 → z^2 ∣ 5*g → z ∣ d)
    (pos : |g| < 20*k)
    (cap : 4*((5-e)*(60*k*M+1)) < (20*k-|g|)*(H+1))
    (extra : (0 < 5*k+e*g ∧ (5-e)*(60*k*M+1) < (5*k+e*g)*(H+1)) ∨
      (e = -1 ∧ M = 1 ∧ 800 ≤ H))
    (square : n^2*t = 5*g*h^2)
    (cost : 5*k*h^2+32*M^2*n+5*e*t ≤ (5-e)*(60*k*M+1)*h)
    (left : e = -1 → 10*k*h ∣ 6*h*(-32*M^2*P-5*k*h)-5*k*h^2-32*M^2*n-t) :
    h ≤ H ∧ n ∣ d*h := by
  -- The enumeration uses k ≥ 3 and d > 0. Here pos and cover suffice.
  have _ := kl
  have _ := dp
  refine ⟨?_, r424Cap_denominator hp np nz tiny cover square⟩
  have slack : 0 ≤ 32*M^2*n := by positivity
  rcases show n = 5 ∨ 10 ≤ n by omega with rfl | large
  · have ht : 5*t = g*h^2 := by linarith only [square]
    rcases extra with ⟨ap, bound⟩ | ⟨he, hm, bound⟩
    · apply r424Cap_height hp ap bound
      linarith only [cost, slack, congrArg (fun x => e*x) ht]
    · subst M
      obtain ⟨j, hj⟩ := left he
      have hd : h ∣ 160+t := by
        refine ⟨6*(-32*P-5*k*h)-5*k*h-10*k*j, ?_⟩
        linarith only [hj]
      have div : h ∣ 800 := by
        rw [show (800 : ℤ) = 5*(160+t)-g*h^2 by linarith only [ht]]
        exact dvd_sub (dvd_mul_of_dvd_right hd _)
          (dvd_mul_of_dvd_right (dvd_pow_self _ (by decide : 2 ≠ 0)) _)
      exact (Int.le_of_dvd (by decide) div).trans bound
  · have ht : 20 * |t| ≤ |g| * h^2 := by
      have eq := congrArg abs square
      rw [abs_mul, abs_of_nonneg (sq_nonneg n), abs_mul, abs_mul,
        abs_of_pos (by decide : (0 : ℤ) < 5), abs_of_nonneg (sq_nonneg h)] at eq
      have ns : 100 ≤ n^2 := by nlinarith only [large]
      linarith only [eq, mul_le_mul_of_nonneg_right ns (abs_nonneg t)]
    have low : -|t| ≤ e*t := by
      rcases side with rfl | rfl
      · simpa using neg_le_neg (le_abs_self t)
      · simpa using neg_abs_le t
    apply r424Cap_height hp (sub_pos.mpr pos) cap
    linarith only [cost, slack, ht, low]

end NumSpec.Edge
