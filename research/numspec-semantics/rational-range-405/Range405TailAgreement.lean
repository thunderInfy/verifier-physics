namespace NumSpec.Edge

/-- The center of the upper state lies strictly inside the 406-bit guard.
Multiplying the resulting bound by the positive mesh preserves strictness. -/
private theorem r405TailStrict {c r : ℚ} {v : Triple ℚ} {k e x y j M P β : ℤ}
    (hc : c < spurious406Guard) (kl : 3 ≤ k) (hr : r = (k : ℚ)/2^109)
    (bv : inBox r c v) (hv : v = range423State e x (j*P) y)
    (scale : M*P = 2^106) (hb : β = 5*k*j-16*M^2*P) (ml : 1 ≤ M) :
    4*β < 89*M := by
  have hk : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
  have hm : 0 < (M : ℚ) := by exact_mod_cast (show 0 < M by omega)
  have rp : 0 < r := by
    rw [hr]
    positivity
  have inside : r*v.2.1 < spurious406Guard :=
    lt_of_le_of_lt (mul_le_mul_of_nonneg_left (le_abs_self _) rp.le) (lt_of_le_of_lt bv.2.1 hc)
  have face : 4*(5*(k : ℚ)*v.2.1-16*2^106) < 89 := by
    have guard : spurious406Guard = (64*2^106+89)/(20*2^109) := by decide +kernel
    rw [hr, guard] at inside
    linarith only [inside]
  have center : v.2.1 = ((j*P : ℤ) : ℚ)/2^106 := by
    rw [hv, range423State]
    split <;> rfl
  have hj : v.2.1*M = (j : ℚ) := by
    rw [center, Int.cast_mul, div_mul_eq_mul_div]
    apply (div_eq_iff (by positivity)).mpr
    rw [mul_assoc, mul_comm (P : ℚ) (M : ℚ), show (M : ℚ)*P = 2^106 by exact_mod_cast scale]
  have scaled : (β : ℚ) = (5*(k : ℚ)*v.2.1-16*2^106)*(M : ℚ) := by
    rw [hb, show 16*M^2*P = 16*M*(M*P) by ring, scale]
    push_cast
    rw [← hj]
    ring
  have upper : 4*(β : ℚ) < 89*(M : ℚ) := by
    rw [scaled, ← mul_assoc]
    exact mul_lt_mul_of_pos_right face hm
  exact_mod_cast upper

theorem compactDyadic_tail_agree {p : ℕ} (pl : 405 ≤ p) (pu : p ≤ 421)
    {c : ℚ} (hi : c ≤ spurious406Guard) (strict : p = 406 → c < spurious406Guard) :
    compactDyadicAgrees p c := by
  intro w hw
  by_contra bad
  obtain ⟨k, u, v, y, Y, X, n, e, kl, ku, odd, cu, cv, bu, bv, _, _, low, lt,
      su, sv, yl, ym, yu, same, np, xl, xu, fields, tiny, weighted, diff⟩ :=
    compactDyadic_405_normalize (p := p) pl hi hw bad
  let r := (k : ℚ)/2^109
  let R := 16*2^106/(5*(k : ℚ))
  let T := R+89/(20*(k : ℚ))
  obtain ⟨M, P, h, j, i, m, β, A, W, G, d, mesh, ml, _, scale, grid, side, fixed,
      ph, ip, mp, hb, _, top, _, _, hu, hv, center, bound, speed, high, ha, hW,
      value, gap, res, _, _, _, _, _, pn, _, _, cancel, modFive, _, dx, dn,
      _, _, _, _, ratio, _, _, cost, height, square, hupp, nu, _, split⟩ :=
    compactDyadic_405_join (p := p) (r := r) (R := R) (T := T) pl hi kl ku
      rfl rfl rfl cu cv bv low lt yl ym yu same xl xu fields odd bu np su sv tiny weighted diff
  have far : (e = -1 ∧ u.2.2 = y ∧ v.2.2 = Y) ∨ (e = 1 ∧ u.1 = y ∧ v.1 = Y) := by
    rcases fields with ⟨he, _, hy, _, hY⟩ | ⟨he, hy, _, hY, _⟩
    · exact .inl ⟨he, hy, hY⟩
    · exact .inr ⟨he, hy, hY⟩
  have discrepancy := compactDyadic_405_pair (p := p) (r := r) (R := R) (T := T)
    (G := G) pl kl ku rfl rfl rfl cu cv hu hv
    (dvd_mul_of_dvd_right grid (j-h)) (dvd_mul_of_dvd_right grid j)
    (dvd_mul_of_dvd_right grid (i-j+h)) (dvd_mul_of_dvd_right grid (i-j+h+m))
    low lt high center bound speed ym yu xl xu far su sv value diff
  apply discrepancy
  rcases split with ⟨zero, five, eq⟩ | ⟨nz, large, parity, factor⟩
  · have below : p = 406 → 4*β < 89*M := by
      intro eq406
      exact r405TailStrict (r := r) (strict eq406) kl rfl bv hv scale hb ml
    exact compactDyadic_tail_zero pl pu (d := d) Direct.tailCheck_closed kl odd mesh ml ratio
      scale grid ph pn ip mp side fixed dx dn five hb top below ha (hW.symm.trans zero)
      eq gap res cost
  · exact compactDyadic_405_nonzero p compactDyadic_405_exhaust (g := (2 : ℤ)^d) kl ku parity
      mesh ml ratio scale grid ph pn ip mp side factor dx dn large hb top ha hW nz
      modFive cancel gap res cost height square hupp nu

end NumSpec.Edge
