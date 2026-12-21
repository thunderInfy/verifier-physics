namespace NumSpec.Edge

private theorem r405ProductAbs {a x b : ℤ} (ha : 0 ≤ a)
    (lo : -b ≤ a*x) (hi : a*x ≤ b) : a*|x| ≤ b := by
  rw [← abs_of_nonneg ha, ← abs_mul]
  exact abs_le.mpr ⟨lo, hi⟩

theorem compactDyadic_405_coefficient {k M g h n β i m e A : ℤ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (gl : 1 ≤ g)
    (hp : 0 < h) (np : 0 ≤ n) (ip : 0 ≤ i) (mp : 0 ≤ m)
    (side : e = -1 ∨ e = 1) (top : 4*β ≤ 89*M)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (cost : 319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) <
      h*(100*β+125*g*M*k-300*k*h)) :
    4*|A+e*h*(2*β-5*k*h)| ≤ 13*h*M*(5*k*g+92) := by
  have kp : 0 < k := by linarith only [kl]
  have hm : 0 < h*M := mul_pos hp (by linarith only [ml])
  have kg : 0 < h*M*k*g := mul_pos (mul_pos hm kp) (by linarith only [gl])
  have kh : 0 < k*h*h := by positivity
  have nn : 0 ≤ M^2*n := by positivity
  have motion : 0 ≤ 100*k*h*i + 50*k*m*(2*h+2*i+m) := by positivity
  have cap := mul_le_mul_of_nonneg_left top hp.le
  have budget : 300*k*h*h < 100*h*β+125*h*M*k*g := by
    linarith only [cost, motion, nn]
  have offset : 2*|h*(2*β-5*k*h)| ≤ h*M*(5*k*g+92) := by
    apply r405ProductAbs (by decide)
    · linarith only [budget, kh, hm]
    · linarith only [cap, kh, hm, kg]
  have small : 319*M^2*n < 25*h*M*(5*k*g+92) := by
    linarith only [cost, motion, cap, kh, hm]
  -- The cost pays for all but one copy of M²n in 10A.
  have upper : 10*A < 25*h*M*(5*k*g+92) + M^2*n := by
    linarith only [ha, cost, hm]
  have lower : -10*h*β ≤ A := by linarith only [ha, motion, nn, kh]
  have main : 4*|A| ≤ 11*h*M*(5*k*g+92) := by
    apply r405ProductAbs (by decide)
    · linarith only [lower, cap, hm, kg]
    · linarith only [upper, small, hm, kg]
  have unit : |e| = 1 := by rcases side with rfl | rfl <;> norm_num
  rw [mul_assoc e]
  have tri := abs_add_le A (e*(h*(2*β-5*k*h)))
  rw [abs_mul e, unit, one_mul] at tri
  linarith only [tri, main, offset]

private theorem r405ProductMesh {k M g : ℤ} (mesh : 16*2^106*M ≤ 5*10^32*k)
    (gl : 1 ≤ g) (dy : ∃ d : ℕ, M*g = 2^d) (limit : k*g ≤ 10889035) :
    M*g ≤ 2^21 := by
  have strict : M*g < 2^22 := by
    linarith only [mul_le_mul_of_nonneg_right mesh (show 0 ≤ g by linarith only [gl]), limit]
  obtain ⟨d, hd⟩ := dy
  rw [hd] at strict ⊢
  apply pow_le_pow_right₀ (by decide)
  by_contra large
  exact strict.not_ge (pow_le_pow_right₀ (by decide) (show 22 ≤ d by omega))

private theorem r405ProductSquare {k M g n : ℤ} (kp : 0 < k) (mp : 0 < M)
    (mk : M ≤ k) (gp : 0 < g) (limit : k*g ≤ 10889035) (mg : M*g ≤ 2^21)
    (square : 319*1200*k*n < (125*k*g+2225)^2) :
    M*n ≤ 932119933825 := by
  have left : M*(125*k*g+2225) ≤ k*(125*2^21+2225) := by
    linarith only [mk, mul_le_mul_of_nonneg_left mg kp.le]
  have right : 125*k*g+2225 ≤ 125*10889035+2225 := by linarith only [limit]
  have prod := mul_le_mul left right (by positivity) (by positivity)
  apply (mul_le_mul_iff_right₀ kp).mp
  linarith only [mul_lt_mul_of_pos_left square mp, prod]

private theorem r405ProductEstimate {M P h n e D G W L K : ℤ}
    (mp : 0 < M) (scale : M*P = 2^106) (hp : 0 < h) (np : 0 ≤ n)
    (mn : M*n ≤ L) (side : e = -1 ∨ e = 1)
    (coeff : 4*|D| ≤ 13*h*M*(5*K+92))
    (eq : (h*P-e*n)*W = h^2*(5*G)-n^2*D) :
    4*(2^106-L)*|W| ≤ 20*h*M*|G| + 13*(5*K+92)*(M*n)^2 := by
  have shift : M*(e*n) ≤ L := by
    rcases side with rfl | rfl <;> linarith only [mn, mul_nonneg mp.le np]
  have den : h*(2^106-L) ≤ M*|h*P-e*n| := by
    apply le_trans _ (mul_le_mul_of_nonneg_left (le_abs_self _) mp.le)
    have one : 1 ≤ h := hp
    have hL : L ≤ h*L := le_mul_of_one_le_left ((mul_nonneg mp.le np).trans mn) one
    linarith only [congrArg (fun x => h*x) scale, shift, hL]
  apply (mul_le_mul_iff_right₀ hp).mp
  calc
    _ ≤ 4*M*|(h*P-e*n)*W| := by
      rw [abs_mul]
      linarith only [mul_le_mul_of_nonneg_right den (abs_nonneg W)]
    _ ≤ 4*M*(|h^2*(5*G)| + |n^2*D|) := by
      rw [eq]
      exact mul_le_mul_of_nonneg_left (abs_sub _ _) (by positivity)
    _ ≤ _ := by
      rw [abs_mul, abs_mul (5 : ℤ), abs_mul (n^2), abs_of_nonneg (sq_nonneg h),
        abs_of_nonneg (sq_nonneg n), abs_of_pos (by decide : (0 : ℤ) < 5)]
      linarith only [mul_le_mul_of_nonneg_left coeff (show 0 ≤ M*n^2 by positivity)]

theorem compactDyadic_405_product {k M P g h n e D G W : ℤ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (mk : M ≤ k)
    (scale : M*P = 2^106) (mesh : 16*2^106*M ≤ 5*10^32*k)
    (gl : 1 ≤ g) (dy : ∃ d : ℕ, M*g = 2^d) (limit : k*g ≤ 10889035)
    (hp : 0 < h) (hu : h ≤ 6990514) (np : 0 ≤ n)
    (square : 319*1200*k*n < (125*k*g+2225)^2)
    (side : e = -1 ∨ e = 1) (tiny : |G| < 2^30)
    (coeff : 4*|D| ≤ 13*h*M*(5*k*g+92))
    (eq : (h*P-e*n)*W = h^2*(5*G)-n^2*D) :
    M*g ≤ 2^21 ∧ M*n ≤ 932119933825 ∧ |W| < 2 := by
  have kp : 0 < k := by linarith only [kl]
  have mp : 0 < M := ml
  have gp : 0 < g := gl
  have mg := r405ProductMesh mesh gl dy limit
  have mn := r405ProductSquare kp mp mk gp limit mg square
  refine ⟨mg, mn, ?_⟩
  have mu : M ≤ 2^21 := by linarith only [mg, mul_le_mul_of_nonneg_left gl mp.le]
  have cap : 4*|D| ≤ 13*h*M*(5*10889035+92) := by
    linarith only [coeff, mul_le_mul_of_nonneg_left limit (mul_pos hp mp).le]
  have bound : M*n ≤ 933000000000 := by linarith only [mn]
  have est := r405ProductEstimate (K := 10889035) mp scale hp np bound side cap eq
  have fields := mul_le_mul
    (mul_le_mul (show h ≤ 2^23 by linarith only [hu]) mu mp.le (by decide))
    tiny.le (abs_nonneg G) (by decide)
  have sq : (M*n)^2 ≤ 933000000000^2 := by
    rw [sq, sq]
    exact mul_le_mul bound bound (mul_nonneg mp.le np) (by decide)
  linarith only [est, fields, sq]

theorem compactDyadic_405_floor {k M P g h n e D W : ℤ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (mk : 5*M ≤ 2*k)
    (scale : M*P = 2^106) (dy : ∃ d : ℕ, M*g = 2^d)
    (factor : g = 1 ∨ g = 2) (side : e = -1 ∨ e = 1)
    (width : 25*k*g^2 ≤ (6-e)*2^27)
    (hp : 0 < h) (hu : h ≤ 6990514) (np : 0 < n)
    (coeff : 4*|D| ≤ 13*h*M*(5*k*g+92))
    (eq : (h*P-e*n)*W = h^2*(5*(-g^2))-n^2*D)
    (large : 2 ≤ |W|) :
    k*g ≤ 37580963 ∧ M*g ≤ 2^23 ∧ 61447*g < n := by
  have mp : 0 < M := ml
  obtain ⟨gp, gu, gs⟩ : 0 < g ∧ g ≤ 2 ∧ g ≤ g^2 := by
    rcases factor with rfl | rfl <;> decide
  have limit : k*g ≤ 37580963 := by
    have el : -1 ≤ e := by rcases side with rfl | rfl <;> decide
    have bound : 25*k*g ≤ 7*2^27 := calc
      25*k*g ≤ 25*k*g^2 := mul_le_mul_of_nonneg_left gs (by linarith only [kl])
      _ ≤ (6-e)*2^27 := width
      _ ≤ 7*2^27 := by linarith only [el]
    by_contra! larger
    linarith only [bound, Int.add_one_le_of_lt larger]
  have mg : M*g ≤ 2^23 := by
    have strict : M*g < 2^24 := by
      linarith only [mul_le_mul_of_nonneg_right mk gp.le, limit]
    obtain ⟨d, hd⟩ := dy
    rw [hd] at strict ⊢
    apply pow_le_pow_right₀ (by decide)
    by_contra larger
    exact strict.not_ge (pow_le_pow_right₀ (by decide) (show 24 ≤ d by omega))
  refine ⟨limit, mg, ?_⟩
  by_contra! small
  have mn : M*n ≤ 61447*2^23 := by
    linarith only [mul_le_mul_of_nonneg_left small mp.le, mg]
  have cap : 4*|D| ≤ 13*h*M*(5*37580963+92) := by
    linarith only [coeff, mul_le_mul_of_nonneg_left limit (mul_pos hp mp).le]
  have est := r405ProductEstimate (K := 37580963) mp scale hp np.le mn side cap eq
  have fields : h*M*|-(g^2)| ≤ 2^23*2^23*2 := by
    rw [abs_neg, abs_of_nonneg (sq_nonneg g)]
    calc
      _ = h*(M*g)*g := by ring
      _ ≤ _ := mul_le_mul
        (mul_le_mul (show h ≤ 2^23 by linarith only [hu]) mg (mul_pos mp gp).le (by decide))
        gu gp.le (by decide)
  have sq : (M*n)^2 ≤ (61447*2^23)^2 := by
    rw [sq, sq]
    exact mul_le_mul mn mn (mul_pos mp np).le (by decide)
  linarith only [est, fields, sq, large]

end NumSpec.Edge
