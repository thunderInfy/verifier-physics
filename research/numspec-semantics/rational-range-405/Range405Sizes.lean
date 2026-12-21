namespace NumSpec.Edge

private theorem r405SizesMesh {k M g : ℤ} (gp : 0 < g)
    (mesh : 5*10^32*k < 32*2^106*M) (lo : 10889036 ≤ k*g)
    (dy : ∃ d : ℕ, M*g = 2^d) (mg : M*g ≤ 2^23) :
    ∃ r : ℤ, (r = 1 ∨ r = 2) ∧ r*(M*g) = 2^23 := by
  have lower : 2^21 < M*g := by
    apply lt_of_mul_lt_mul_left _ (by decide +kernel : (0 : ℤ) ≤ 32*2^106)
    calc
      _ < 5*10^32*10889036 := by decide +kernel
      _ ≤ 5*10^32*(k*g) := mul_le_mul_of_nonneg_left lo (by decide +kernel)
      _ < 32*2^106*(M*g) := by
        rw [← mul_assoc, ← mul_assoc (32*2^106)]
        exact mul_lt_mul_of_pos_right mesh gp
  obtain ⟨d, hd⟩ := dy
  rw [hd] at lower mg
  have dl := (pow_lt_pow_iff_right₀ (by decide : (1 : ℤ) < 2)).mp lower
  have du := (pow_le_pow_iff_right₀ (by decide : (1 : ℤ) < 2)).mp mg
  rcases show d = 22 ∨ d = 23 by omega with rfl | rfl
  · exact ⟨2, Or.inr rfl, by rw [hd]; decide⟩
  · exact ⟨1, Or.inl rfl, by rw [hd]; decide⟩

theorem compactDyadic_405_sizes {k M P g h n W : ℤ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (scale : M*P = 2^106)
    (mesh : 5*10^32*k < 32*2^106*M) (dy : ∃ d : ℕ, M*g = 2^d)
    (factor : g = 1 ∨ g = 2) (lo : 10889036 ≤ k*g)
    (hi : k*g ≤ 37580963) (mg : M*g ≤ 2^23)
    (hp : 0 < h) (height : 300*k*h < M*(125*k*g+2225))
    (square : 319*1200*k*n < (125*k*g+2225)^2)
    (floorN : 61447*g < n) (dn : g ∣ n) (odd : ¬ 2*g ∣ n)
    (dw : g ∣ W) (nz : W ≠ 0) :
    ∃ r H N V : ℤ, (r = 1 ∨ r = 2) ∧ r*(M*g) = 2^23 ∧ P = r*g*2^83 ∧
      H = r*h ∧ n = g*N ∧ g*V = -(r^2*W) ∧
      0 < H ∧ H < 3600000 ∧ 61447 < N ∧ N < 1600000 ∧ N%2 = 1 ∧
      V ≠ 0 ∧ M*n ≤ 2^45 ∧ 5444518 ≤ k := by
  have gp : 0 < g := by omega
  have kp : 0 < k := by omega
  have mp : 0 < M := by omega
  obtain ⟨r, rr, rs⟩ := r405SizesMesh gp mesh lo dy mg
  have rp : 0 < r := by omega
  have ps : P = r*g*2^83 := by
    apply mul_left_cancel₀ mp.ne'
    calc
      M*P = 2^23*2^83 := by rw [scale]; decide +kernel
      _ = M*(r*g*2^83) := by rw [← rs]; ring
  obtain ⟨N, nn⟩ := dn
  obtain ⟨w, ww⟩ := dw
  have small : 125*k*g+2225 < 126*(k*g) := by
    rw [mul_assoc]
    omega
  have hu : r*h < 3600000 := by
    apply lt_of_mul_lt_mul_left _ (mul_nonneg (by decide : (0 : ℤ) ≤ 300) kp.le)
    calc
      300*k*(r*h) = r*(300*k*h) := by ring
      _ < r*(M*(126*(k*g))) :=
        mul_lt_mul_of_pos_left (height.trans (mul_lt_mul_of_pos_left small mp)) rp
      _ = 126*(r*(M*g))*k := by ring
      _ < 300*k*3600000 := by
        rw [rs, mul_right_comm 300 k]
        exact mul_lt_mul_of_pos_right (by decide +kernel) kp
  have nl : 61447 < N := by
    rw [nn, mul_comm 61447] at floorN
    exact lt_of_mul_lt_mul_left floorN gp.le
  have nu : N < 1600000 := by
    have kg := mul_pos kp gp
    have base : 0 ≤ 125*k*g+2225 := by rw [mul_assoc]; omega
    apply lt_of_mul_lt_mul_left _ (mul_nonneg (by decide : (0 : ℤ) ≤ 319*1200) kg.le)
    calc
      319*1200*(k*g)*N = 319*1200*k*n := by rw [nn]; ring
      _ < (126*(k*g))^2 := square.trans_le (pow_le_pow_left₀ base small.le 2)
      _ = 126^2*(k*g)*(k*g) := by ring
      _ ≤ 126^2*37580963*(k*g) :=
        mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hi (by decide)) kg.le
      _ < 319*1200*(k*g)*1600000 := by
        rw [mul_right_comm (319*1200) (k*g)]
        exact mul_lt_mul_of_pos_right (by decide +kernel) kg
  have parity : N%2 = 1 := by
    have nd : ¬ 2 ∣ N := by
      rintro ⟨a, ha⟩
      exact odd ⟨a, by rw [nn, ha]; ring⟩
    omega
  have mn : M*n ≤ 2^45 := by
    rw [nn, ← mul_assoc]
    exact (mul_le_mul mg nu.le (by omega) (by decide)).trans (by decide +kernel)
  have low : 5444518 ≤ k := by
    rcases factor with rfl | rfl <;> omega
  have wp : w ≠ 0 := by
    intro hw
    exact nz (by rw [ww, hw, mul_zero])
  refine ⟨r, r*h, N, -(r^2*w), rr, rs, ps, rfl, nn, ?_, mul_pos rp hp, hu, nl, nu,
    parity, neg_ne_zero.mpr (mul_ne_zero (pow_ne_zero _ rp.ne') wp), mn, low⟩
  rw [ww]
  ring

theorem compactDyadic_405_residual_size {M g h n W r N V : ℤ}
    (ml : 1 ≤ M) (factor : g = 1 ∨ g = 2) (hp : 0 < h) (hu : h ≤ 6990514)
    (rr : r = 1 ∨ r = 2) (scale : r*(M*g) = 2^23)
    (nn : n = g*N) (vv : g*V = -(r^2*W)) (nz : V ≠ 0)
    (prod : 4*(2^106-2^45)*|W| ≤ 20*h*M*g^2 + 13*(5*37580963+92)*(M*n)^2) :
    1800000000*|V| ≤ N^2 := by
  have gp : 0 < g := by omega
  have rp : 0 < r := by omega
  have vp : 1 ≤ |V| := abs_pos.mpr nz
  have weight : |V| ≤ r^2*|W| := by
    have eq := congrArg abs vv
    rw [abs_mul, abs_of_pos gp, abs_neg, abs_mul, abs_of_nonneg (sq_nonneg r)] at eq
    exact (le_mul_of_one_le_left (abs_nonneg V) gp).trans_eq eq
  have motion : r*(M*n) = 2^23*N := by
    rw [nn, ← mul_assoc M, ← mul_assoc r, scale]
  -- Reserve the linear term using the nonzero integral residual.
  have cost : r^2*(20*h*M*g^2) ≤ 4*20*2^23*2^23*2*|V| := by
    have mg : M*g ≤ 2^23 :=
      (le_mul_of_one_le_left (mul_nonneg (by omega : 0 ≤ M) gp.le) rp).trans_eq scale
    have rs : r^2 ≤ 4 := by rcases rr with rfl | rfl <;> decide
    calc
      _ = r^2*(20*h)*(M*g)*g := by ring
      _ ≤ 4*(20*2^23)*2^23*2 := by
        apply mul_le_mul _ (by omega) gp.le (by decide)
        apply mul_le_mul _ mg (mul_nonneg (by omega) gp.le) (by decide)
        exact mul_le_mul rs (mul_le_mul_of_nonneg_left (by omega) (by decide))
          (mul_nonneg (by decide) hp.le) (by decide)
      _ ≤ _ := by
        rw [← mul_assoc 4 20]
        exact le_mul_of_one_le_right (by decide +kernel) vp
  let C : ℤ := 13*(5*37580963+92)*(2^23)^2
  have bound : 4*(2^106-2^45)*|V| ≤ 4*20*2^23*2^23*2*|V| + C*N^2 := by
    calc
      _ ≤ 4*(2^106-2^45)*(r^2*|W|) :=
        mul_le_mul_of_nonneg_left weight (by decide +kernel)
      _ = r^2*(4*(2^106-2^45)*|W|) := by ring
      _ ≤ r^2*(20*h*M*g^2 + 13*(5*37580963+92)*(M*n)^2) :=
        mul_le_mul_of_nonneg_left prod (sq_nonneg r)
      _ = r^2*(20*h*M*g^2) + 13*(5*37580963+92)*(r*(M*n))^2 := by ring
      _ ≤ _ := by
        rw [motion, mul_pow, ← mul_assoc (13*(5*37580963+92))]
        exact add_le_add_left cost _
  apply le_of_mul_le_mul_left _ (show 0 < C by decide +kernel)
  apply le_of_add_le_add_left (a := 4*20*2^23*2^23*2*|V|)
  calc
    _ = (4*20*2^23*2^23*2+C*1800000000)*|V| := by ring
    _ ≤ 4*(2^106-2^45)*|V| :=
      mul_le_mul_of_nonneg_right (by decide +kernel) (abs_nonneg V)
    _ ≤ _ := bound

end NumSpec.Edge
