namespace NumSpec.Edge

theorem compactDyadic_405_high (p : ℕ) {k M P g h n e X D G W : ℤ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (mk : 5*M ≤ 2*k)
    (scale : M*P = 2^106) (dy : ∃ d : ℕ, M*g = 2^d)
    (factor : g = 1 ∨ g = 2) (side : e = -1 ∨ e = 1)
    (high : 10889036 ≤ k*g) (odd : k % 2 = 1)
    (dx : g ∣ X) (dn : g ∣ n)
    (hp : 0 < h) (hu : h ≤ 6990514) (np : 0 < n) (nu : n ≤ 2197346)
    (coeff : 4*|D| ≤ 13*h*M*(5*k*g+92))
    (eq : (h*P-e*n)*W = h^2*(5*G)-n^2*D)
    (nz : W ≠ 0) (five : 5 ∣ W-e*32*((M*n)*(M*n)))
    (align : 2^82 ∣ G+k*e*((X+n)^2-X^2))
    (bad : let a := range405Grid p k 1
           let f := range405Grid p k (2+e)
           let d := range405Grid p k (6-e)
           let w := range405Grid p k (k*(6-e))
           ¬ (G < 0 ↔ G + (range424Error k e a f d w (X+n) - range424Error k e a f d w X) < 0)) :
    G = -g^2 ∧ ¬ 2*g ∣ n ∧ k*g ≤ 37580963 ∧ M*g ≤ 2^23 ∧ 61447*g < n ∧
    4*(2^106-2^45)*|W| ≤ 20*h*M*g^2 + 13*(5*37580963+92)*(M*n)^2 := by
  obtain ⟨a, f, d, wp, width, limit⟩ := compactDyadic_405_high_grid p kl side factor high
  simp only [a, f, d] at bad
  obtain ⟨gap, _, wide, step⟩ :=
    compactDyadic_405_lost odd side factor dx dn wp width align bad
  subst G
  have large : 2 ≤ |W| := by
    by_contra! small
    obtain ⟨q, hq⟩ := five
    exact nz (r424RedSmall side small (x := M*n) (q := q) (sub_eq_iff_eq_add.mp hq)).1
  obtain ⟨kg, mg, lower⟩ := compactDyadic_405_floor kl ml mk scale dy factor side
    (limit wide) hp hu np coeff eq large
  refine ⟨rfl, step, kg, mg, lower, ?_⟩
  have mp : 0 < M := ml
  have mn : M*n ≤ 2^45 := calc
    M*n ≤ 2^23 * 2197346 := mul_le_mul
      ((le_mul_of_one_le_right mp.le (show 1 ≤ g by omega)).trans mg) nu np.le (by decide)
    _ ≤ _ := by decide
  have cap : 4*|D| ≤ 13*h*M*(5*37580963+92) := by
    linarith only [coeff, mul_le_mul_of_nonneg_left kg (mul_pos hp mp).le]
  simpa only [abs_neg, abs_of_nonneg (sq_nonneg g)] using
    r405ProductEstimate (K := 37580963) (L := 2^45) mp scale hp np.le mn side cap eq

end NumSpec.Edge
