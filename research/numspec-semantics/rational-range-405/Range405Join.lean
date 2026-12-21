namespace NumSpec.Edge

set_option exponentiation.threshold 323 in
theorem compactDyadic_405_join {p : ℕ} (hp : 405 ≤ p) {u v : Triple ℚ} {r c R T y Y : ℚ} {k X n e : ℤ}
    (hi : c ≤ spurious406Guard)
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+89/(20*(k : ℚ)))
    (cu : CompactDyadicStates u) (cv : CompactDyadicStates v) (bv : inBox r c v)
    (low : T-6010 < u.2.1) (lt : u.2.1 < v.2.1)
    (yl : -u.2.1 ≤ y) (ym : y ≤ Y) (yu : Y < -T+9010) (same : e = -1 → y = Y)
    (xl : |(X : ℚ)/2^106| ≤ 6001) (xu : |((X : ℚ)+n)/2^106| ≤ 6001)
    (fields : (e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = y ∧ v.1 = ((X : ℚ)+n)/2^106 ∧ v.2.2 = Y) ∨
       (e = 1 ∧ u.1 = y ∧ u.2.2 = (X : ℚ)/2^106 ∧ v.1 = Y ∧ v.2.2 = ((X : ℚ)+n)/2^106))
    (odd : k % 2 = 1 ∨ k = 4) (bu : inBox r c u) (np : 0 ≤ n)
    (su : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (sv : |v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1)
    (tiny : |H Paper.localFlux r v - H Paper.localFlux r u| < 1/2^293)
    (weighted : (k : ℚ)*|H Paper.localFlux r v - H Paper.localFlux r u| < 15000/2^306)
    (bad : ¬ (H Paper.localFlux r v < H Paper.localFlux r u ↔
      HRounded p Paper.localFlux r v < HRounded p Paper.localFlux r u)) :
    ∃ (M P h j i m β A W G : ℤ) (d : ℕ),
      let g := (2 : ℤ)^d
      M = range405Mesh k ∧
      1 ≤ M ∧ M ≤ 2^24 ∧ M*P = 2^106 ∧ 2^82 ∣ P ∧
      (e = -1 ∨ e = 1) ∧ (e = -1 → m = 0) ∧ 0 < h ∧ 0 ≤ i ∧ 0 ≤ m ∧
      β = 5*k*j-16*M^2*P ∧ -30050*k*M ≤ β ∧ 4*β ≤ 89*M ∧
      |X| ≤ 6001*2^106 ∧ |X+n| ≤ 6001*2^106 ∧
      u = range423State e X ((j-h)*P) ((i-j+h)*P) ∧
      v = range423State e (X+n) (j*P) ((i-j+h+m)*P) ∧
      2^82 < u.2.1 ∧ v.2.1 ≤ 11/10*2^106 ∧ r*v.2.1 ≤ 41/100 ∧
      v.2.1 ≤ T ∧
      A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n ∧
      W = A*(h*P+e*n)+2*n*h*β+10*k*h^2*X ∧
      2^323*(H Paper.localFlux r v - H Paper.localFlux r u) = (G : ℚ) ∧
      5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X ∧
      k ∣ G - 32*(M*P)^2*h*P ∧ |G| < 2^30 ∧ k*|G| < 15000*2^17 ∧
      P*(10*A-M^2*n)+100*k*h*X ≤ 0 ∧ h < 2010*M ∧ n < 2^46 ∧
      0 < n ∧ ¬ (2^13 ∣ X ∧ 2^13 ∣ n) ∧ 0 < h*P-e*n ∧
      (h*P-e*n)*W = h^2*(5*G)-n^2*(A+e*h*(2*β-5*k*h)) ∧
      (5 ∣ W-e*32*((M*n)*(M*n))) ∧
      d ≤ 12 ∧ g ∣ X ∧ g ∣ n ∧ ¬ (2*g ∣ X ∧ 2*g ∣ n) ∧
      (|X| < g*10^32 ∨ |X+n| < g*10^32) ∧
      0 < 100*X+125*g*2^106 ∧ k*g^2 < 40000000 ∧
      5*M ≤ 2*k ∧ g ≤ 4096 ∧ M*g ≤ 2^24 ∧
      319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) < h*(100*β+125*g*M*k-300*k*h) ∧
      300*k*h < M*(125*k*g+2225) ∧ 319*1200*k*n < (125*k*g+2225)^2 ∧
      h ≤ 6990514 ∧ n ≤ 2197346 ∧
      (k*g ≤ 10889035 → M*g ≤ 2^21 ∧ M*n ≤ 932119933825 ∧ |W| < 2) ∧
      ((W = 0 ∧ 5 ∣ n ∧ n^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G) ∨
        (W ≠ 0 ∧ 10889036 ≤ k*g ∧ k % 2 = 1 ∧ (g = 1 ∨ g = 2))) := by
  obtain ⟨M, P, h, j, i, m, β, mesh, ml, mu, scale, grid, side, fixed, ph, ip, mp,
      hb, bl, bt, xlo, xhi, hu, hv, big, upper, speed⟩ :=
    compactDyadic_405_data hi kl ku hr hR hT cu cv bv low lt yl ym yu same xl xu fields
  obtain ⟨step, pos⟩ := compactDyadic_405_step kl ku hr
  have half : c ≤ 1/2 := hi.trans (by
    norm_num [spurious406Guard, first428E, first428Step, first428Lower])
  have top : v.2.1 ≤ T := by
    have guard : r*T = spurious406Guard := by
      have hk : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
      rw [hr, hT, hR, spurious406Guard, first428E, first428Step, first428Lower]
      field_simp
      ring
    apply (mul_le_mul_iff_right₀ pos).mp
    rw [guard]
    exact (mul_le_mul_of_nonneg_left (le_abs_self _) pos.le).trans (bv.2.1.trans hi)
  let A := -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n
  let W := A*(h*P+e*n)+2*n*h*β+10*k*h^2*X
  obtain ⟨G, value, gap, residue, small, weight, signed, hh, hn, pn, miss, den,
      cancel, modFive, zero⟩ :=
    compactDyadic_405_positive (A := A) (W := W) hp half kl ku hr ml mu scale grid
      side fixed ph ip mp np hb bl bt xlo xhi rfl rfl cu cv bu bv hu hv su sv tiny weighted bad
  obtain ⟨d, depth, dx, dn, maximal, bound, shift, gu, gv⟩ :=
    compactDyadic_405_factor cu cv hu hv grid np hn miss
  rw [pow_succ, mul_comm ((2 : ℤ)^d) 2] at maximal
  have cap := compactDyadic_405_cap hp depth kl hr (hT.trans (by rw [hR])) step pos
    big lt top xl xu yl ym yu (fields.imp And.right And.right) gu gv bad
  obtain ⟨⟨b, mb, _⟩, ratio, _⟩ := compactDyadic_405_scale kl ku mesh
  have gl : 1 ≤ (2 : ℤ)^d := one_le_pow₀ (by decide)
  exact ⟨M, P, h, j, i, m, β, A, W, G, d, mesh, ml, mu, scale, grid, side, fixed,
    ph, ip, mp, hb, bl, bt, xlo, xhi, hu, hv, big, upper, speed, top, rfl, rfl,
    value, gap, residue, small, weight, signed, hh, hn, pn, miss, den, cancel, modFive,
    depth, dx, dn, maximal, bound, shift, cap,
    compactDyadic_405_split (A := A) kl odd ml mu ⟨b, mb⟩ scale ratio gl ⟨d, rfl⟩ cap
      ph pn ip mp side bt rfl signed shift small cancel zero⟩

end NumSpec.Edge
