namespace NumSpec.Edge

theorem compactDyadic_405_width_bounds {k M g : ℤ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (mu : M ≤ 2^24)
    (mesh : 16*2^106*M ≤ 5*10^32*k)
    (gl : 1 ≤ g) (dy : ∃ d : ℕ, g = 2^d) (width : k*g^2 ≤ 53687091) :
    5*M ≤ 2*k ∧ g ≤ 4096 ∧ M*g ≤ 2^24 := by
  have ratio : 5*M ≤ 2*k := by linarith only [mesh, ml]
  refine ⟨ratio, ?_, ?_⟩
  · obtain ⟨d, hd⟩ := dy
    have small : g < (2 : ℤ)^13 := by
      by_contra! large
      have sq := pow_le_pow_left₀ (by positivity) large 2
      have bound := mul_le_mul kl sq (by positivity) (by omega)
      linarith only [bound, width]
    rw [hd, pow_lt_pow_iff_right₀ (by decide : (1 : ℤ) < 2)] at small
    rw [hd]
    exact pow_le_pow_right₀ (by decide : (1 : ℤ) ≤ 2) (show d ≤ 12 by omega)
  · by_cases one : g = 1
    · simpa [one] using mu
    have twice : 2 ≤ g := by omega
    have lower := mul_le_mul_of_nonneg_right twice (show 0 ≤ 5*M*g by positivity)
    have upper := mul_le_mul_of_nonneg_right ratio (sq_nonneg g)
    linarith only [lower, upper, width]

private theorem r405NarrowSquare {k M h n T : ℤ}
    (kp : 0 < k) (hp : 0 < h) (np : 0 ≤ n)
    (cost : 319*M^2*n < h*(M*T-300*k*h)) :
    300*k*h < M*T ∧ 319*1200*k*n < T^2 := by
  constructor
  · exact sub_pos.mp (pos_of_mul_pos_right (lt_of_le_of_lt (by positivity) cost) hp.le)
  · apply lt_of_mul_lt_mul_left _ (sq_nonneg M)
    calc
      M^2*(319*1200*k*n) = 1200*k*(319*M^2*n) := by ring
      _ < 1200*k*(h*(M*T-300*k*h)) := mul_lt_mul_of_pos_left cost (by positivity)
      _ ≤ M^2*T^2 := by linarith only [sq_nonneg (M*T-600*k*h)]

theorem compactDyadic_405_narrow {k M g h n β i m : ℤ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (mu : M ≤ 2^24)
    (mesh : 16*2^106*M ≤ 5*10^32*k)
    (gl : 1 ≤ g) (dy : ∃ d : ℕ, g = 2^d) (width : k*g^2 ≤ 53687091)
    (hp : 0 < h) (np : 0 ≤ n) (ip : 0 ≤ i) (mp : 0 ≤ m)
    (top : 4*β ≤ 89*M)
    (cost : 319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) <
      h*(100*β+125*g*M*k-300*k*h)) :
    300*k*h < M*(125*k*g+2225) ∧
    319*1200*k*n < (125*k*g+2225)^2 ∧
    h ≤ 6990514 ∧ n ≤ 2197346 := by
  obtain ⟨ratio, gu, product⟩ := compactDyadic_405_width_bounds kl ml mu mesh gl dy width
  have kp : 0 < k := by omega
  have reduced : 319*M^2*n < h*(M*(125*k*g+2225)-300*k*h) := by
    calc
      319*M^2*n ≤ 319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) :=
        le_trans (le_add_of_nonneg_right (by positivity)) (le_add_of_nonneg_right (by positivity))
      _ < h*(100*β+125*g*M*k-300*k*h) := cost
      _ ≤ _ := mul_le_mul_of_nonneg_left (by linarith only [top]) hp.le
  obtain ⟨hb, nb⟩ := r405NarrowSquare kp hp np reduced
  refine ⟨hb, nb, ?_, ?_⟩
  · have mk : M ≤ k := by omega
    have bound : 300*h < 125*(M*g)+2225 := by
      apply lt_of_mul_lt_mul_left _ kp.le
      linarith only [hb, mk]
    omega
  · have bound : 319*1200*n < 125^2*53687091+250*2225*4096+2225^2 := by
      apply lt_of_mul_lt_mul_left _ kp.le
      have kw := mul_le_mul_of_nonneg_left width kp.le
      have kg := mul_le_mul_of_nonneg_left gu kp.le
      linarith only [nb, kw, kg, kl]
    omega

end NumSpec.Edge
