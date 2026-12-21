namespace NumSpec.Edge

theorem compactDyadic_405_agree
    (closed : ∀ {k : ℕ}, 3 ≤ k → k ≤ 1024 → (k % 2 = 1 ∨ k = 4) → Direct.check k true false = true)
    (exhaust : ∀ {N H V e g : ℤ},
      61447 < N → N < 1600000 → N % 2 = 1 →
      0 < H → H < 3600000 → V ≠ 0 → 1800000000 * |V| ≤ N^2 →
      (e = -1 ∨ e = 1) → (g = 1 ∨ g = 2) →
      (N^2 ∣ 5*e*H - e*V*2^83 + 5*N*((N+1)/2)^83) →
      5444518 ≤ Int.gcd (32*(2^106)^2*H*2^83+g)
        (5*g*(H*2^83+e*N)-g*V*(2^83)^2-32*e*(2^106)^2*N^2) → False)
    {c : ℚ} (hi : c ≤ spurious406Guard) : compactDyadicAgrees 405 c := by
  intro w hw
  by_contra bad
  obtain ⟨k, u, v, y, Y, X, n, e, kl, ku, odd, cu, cv, bu, bv, _, _, low, lt,
      su, sv, yl, ym, yu, same, np, xl, xu, fields, tiny, weighted, diff⟩ :=
    compactDyadic_405_normalize (p := 405) le_rfl hi hw bad
  let r := (k : ℚ)/2^109
  let R := 16*2^106/(5*(k : ℚ))
  let T := R+89/(20*(k : ℚ))
  obtain ⟨M, P, h, j, i, m, β, A, W, G, d, mesh, ml, _, scale, grid, side, fixed,
      ph, ip, mp, hb, _, top, _, _, hu, hv, center, bound, speed, high, ha, hW,
      value, gap, res, _, _, _, _, _, pn, _, _, cancel, modFive, _, dx, dn,
      _, _, _, _, ratio, _, _, cost, height, square, hupp, nu, _, split⟩ :=
    compactDyadic_405_join (p := 405) (r := r) (R := R) (T := T) le_rfl hi kl ku
      rfl rfl rfl cu cv bv low lt yl ym yu same xl xu fields odd bu np su sv tiny weighted diff
  have far : (e = -1 ∧ u.2.2 = y ∧ v.2.2 = Y) ∨ (e = 1 ∧ u.1 = y ∧ v.1 = Y) := by
    rcases fields with ⟨he, _, hy, _, hY⟩ | ⟨he, hy, _, hY, _⟩
    · exact .inl ⟨he, hy, hY⟩
    · exact .inr ⟨he, hy, hY⟩
  have discrepancy := compactDyadic_405_pair (p := 405) (r := r) (R := R) (T := T)
    (G := G) le_rfl kl ku rfl rfl rfl cu cv hu hv
    (dvd_mul_of_dvd_right grid (j-h)) (dvd_mul_of_dvd_right grid j)
    (dvd_mul_of_dvd_right grid (i-j+h)) (dvd_mul_of_dvd_right grid (i-j+h+m))
    low lt high center bound speed ym yu xl xu far su sv value diff
  apply discrepancy
  rcases split with ⟨zero, five, eq⟩ | ⟨nz, large, parity, factor⟩
  · exact compactDyadic_405_zero (d := d) closed kl odd mesh ml ratio scale grid
      ph pn ip mp side fixed dx dn five hb top ha (hW.symm.trans zero) eq gap res cost
  · exact compactDyadic_405_nonzero 405 exhaust (g := (2 : ℤ)^d) kl ku parity
      mesh ml ratio scale grid ph pn ip mp side factor dx dn large hb top ha hW nz
      modFive cancel gap res cost height square hupp nu

end NumSpec.Edge
