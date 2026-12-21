namespace NumSpec.Edge

theorem compactDyadic_405_candidate {k M P g h n e X A β j W : ℤ}
    (kl : 3 ≤ k) (odd : k % 2 = 1) (ml : 1 ≤ M) (scale : M*P = 2^106)
    (mesh : 5*10^32*k < 32*2^106*M) (dy : ∃ d : ℕ, M*g = 2^d)
    (side : e = -1 ∨ e = 1) (factor : g = 1 ∨ g = 2)
    (lo : 10889036 ≤ k*g) (hi : k*g ≤ 37580963) (mg : M*g ≤ 2^23)
    (hp : 0 < h) (hu : h ≤ 6990514) (height : 300*k*h < M*(125*k*g+2225))
    (square : 319*1200*k*n < (125*k*g+2225)^2)
    (floorN : 61447*g < n) (dx : g ∣ X) (dn : g ∣ n) (nr : ¬ 2*g ∣ n)
    (grid : 2^82 ∣ P) (nz : W ≠ 0)
    (prod : 4*(2^106-2^45)*|W| ≤ 20*h*M*g^2 + 13*(5*37580963+92)*(M*n)^2)
    (hb : β = 5*k*j-16*M^2*P)
    (hw : W = A*(h*P+e*n)+2*n*h*β+10*k*h^2*X)
    (gap : 5*(-g^2) = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (res : k ∣ -g^2 - 32*(M*P)^2*h*P) :
    ∃ N H V : ℤ, 61447 < N ∧ N < 1600000 ∧ N % 2 = 1 ∧
      0 < H ∧ H < 3600000 ∧ V ≠ 0 ∧ 1800000000 * |V| ≤ N^2 ∧
      (N^2 ∣ 5*e*H - e*V*2^83 + 5*N*((N+1)/2)^83) ∧
      5444518 ≤ Int.gcd (32*(2^106)^2*H*2^83+g)
        (5*g*(H*2^83+e*N)-g*V*(2^83)^2-32*e*(2^106)^2*N^2) := by
  have dp : g ∣ P := by
    apply dvd_trans _ grid
    rcases factor with rfl | rfl <;> decide +kernel
  have dw : g ∣ W := by
    rw [hw]
    have dsum := dvd_add (dvd_mul_of_dvd_right dp h) (dvd_mul_of_dvd_right dn e)
    have dterm := dvd_mul_of_dvd_left (dvd_mul_of_dvd_right dn 2) h
    exact dvd_add (dvd_add (dvd_mul_of_dvd_right dsum A) (dvd_mul_of_dvd_left dterm β))
      (dvd_mul_of_dvd_right dx _)
  obtain ⟨r, H, N, V, rr, rs, p, hh, nn, vv, hpos, hlt, nl, nu, np, vn, _, low⟩ :=
    compactDyadic_405_sizes kl ml scale mesh dy factor lo hi mg hp height square floorN dn nr dw nz
  have vs := compactDyadic_405_residual_size ml factor hp hu rr rs nn vv vn prod
  have recov := compactDyadic_405_recovery side scale hb hw gap
  rw [scale] at res
  obtain ⟨dv, first, second⟩ :=
    compactDyadic_405_recovered odd np side factor p hh nn vv res recov
  exact ⟨N, H, V, nl, nu, np, hpos, hlt, vn, vs,
    compactDyadic_405_residue np side dv,
    compactDyadic_405_common_divisor low hpos factor first second⟩

end NumSpec.Edge
