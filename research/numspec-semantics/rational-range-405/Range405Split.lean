namespace NumSpec.Edge

private theorem r405SplitHigh {k g : ℤ} (odd : k % 2 = 1 ∨ k = 4)
    (gl : 1 ≤ g) (dy : ∃ d : ℕ, g = 2^d)
    (cap : k*g^2 < 40000000) (high : 10889036 ≤ k*g) :
    k % 2 = 1 ∧ (g = 1 ∨ g = 2) := by
  have bound : g < (2 : ℤ)^2 := by
    linarith only [cap, mul_le_mul_of_nonneg_right high (show 0 ≤ g by omega)]
  constructor
  · rcases odd with hk | rfl
    · exact hk
    · omega
  · obtain ⟨d, rfl⟩ := dy
    rw [pow_lt_pow_iff_right₀ (by decide : (1 : ℤ) < 2)] at bound
    rcases (show d = 0 ∨ d = 1 by omega) with rfl | rfl
    · exact Or.inl (pow_zero _)
    · exact Or.inr (pow_one _)

theorem compactDyadic_405_split {k M P g h n e X A β i m G W : ℤ}
    (kl : 3 ≤ k) (odd : k % 2 = 1 ∨ k = 4)
    (ml : 1 ≤ M) (mu : M ≤ 2^24) (md : ∃ b : ℕ, M = 2^b)
    (scale : M*P = 2^106) (mesh : 16*2^106*M ≤ 5*10^32*k)
    (gl : 1 ≤ g) (dy : ∃ d : ℕ, g = 2^d) (cap : k*g^2 < 40000000)
    (hp : 0 < h) (np : 0 < n) (ip : 0 ≤ i) (mp : 0 ≤ m)
    (side : e = -1 ∨ e = 1) (top : 4*β ≤ 89*M)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (signed : P*(10*A-M^2*n)+100*k*h*X ≤ 0)
    (shift : 0 < 100*X+125*g*2^106)
    (tiny : |G| < 2^30)
    (eq : (h*P-e*n)*W = h^2*(5*G)-n^2*(A+e*h*(2*β-5*k*h)))
    (small : |W| < 2 → W = 0 ∧ 5 ∣ n ∧ n^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G) :
    5*M ≤ 2*k ∧ g ≤ 4096 ∧ M*g ≤ 2^24 ∧
    319*M^2*n + 100*k*h*i + 50*k*m*(2*h+2*i+m) < h*(100*β+125*g*M*k-300*k*h) ∧
    300*k*h < M*(125*k*g+2225) ∧ 319*1200*k*n < (125*k*g+2225)^2 ∧
    h ≤ 6990514 ∧ n ≤ 2197346 ∧
    (k*g ≤ 10889035 → M*g ≤ 2^21 ∧ M*n ≤ 932119933825 ∧ |W| < 2) ∧
    ((W = 0 ∧ 5 ∣ n ∧ n^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G) ∨
      (W ≠ 0 ∧ 10889036 ≤ k*g ∧ k % 2 = 1 ∧ (g = 1 ∨ g = 2))) := by
  have pp : 0 < P := pos_of_mul_pos_right (by rw [scale]; positivity : 0 < M*P) (by omega)
  have cost := compactDyadic_405_cost (C := 125*g) kl hp pp scale ha signed shift
  have width : k*g^2 ≤ 53687091 := by omega
  obtain ⟨ratio, gu, mg⟩ := compactDyadic_405_width_bounds kl ml mu mesh gl dy width
  obtain ⟨hb, square, hu, nu⟩ :=
    compactDyadic_405_narrow kl ml mu mesh gl dy width hp np.le ip mp top cost
  have coeff := compactDyadic_405_coefficient kl ml gl hp np.le ip mp side top ha cost
  have grid : ∃ d : ℕ, M*g = 2^d := by
    obtain ⟨b, rfl⟩ := md
    obtain ⟨d, rfl⟩ := dy
    exact ⟨b+d, (pow_add _ _ _).symm⟩
  have low (limit : k*g ≤ 10889035) :=
    compactDyadic_405_product kl ml (by omega) scale mesh gl grid limit hp hu np.le
      square side tiny coeff eq
  refine ⟨ratio, gu, mg, cost, hb, square, hu, nu, low, ?_⟩
  by_cases zero : W = 0
  · exact Or.inl (small (by simp [zero]))
  · have high : 10889036 ≤ k*g := by
      by_contra! below
      exact zero (small (low (by omega)).2.2).1
    exact Or.inr ⟨zero, high, r405SplitHigh odd gl dy cap high⟩

end NumSpec.Edge
