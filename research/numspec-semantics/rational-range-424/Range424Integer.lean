namespace NumSpec.Edge

/-- With positive motion, a tie or a listed signed gap forces a tie
and opposite endpoint residues modulo 32. -/
theorem compactDyadic_424_integer {k M P h n e X A β G j i m : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 102) (ml : 1 ≤ M) (mu : M ≤ 32)
    (ratio : 200*M ≤ 77*k) (scale : M*P = 2^106)
    (side : e = -1 ∨ e = 1) (hp : 0 < h) (np : 0 < n)
    (ip : 0 ≤ i) (mp : 0 ≤ m) (fixed : e = -1 → m = 0)
    (hb : β = 5*k*j-16*M^2*P)
    (ha : A = -5*h*(2*β-5*k*h)+5*k*h^2+10*k*h*i+5*k*m*(2*h+2*i+m)+32*M^2*n)
    (bot : |β-5*k*h| ≤ 5*M*3333333) (top : |β| ≤ 5*M*3333333)
    (small : |X| ≤ 6*(M*P))
    (cost : 319*k*n*M^2 ≤ 100*k*h*(5*3333333*M-3*k*h))
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (sx : MarginState ((X : ℚ)/2^106))
    (sy : MarginState (((X : ℚ)+n)/2^106))
    (candidate : G = 0 ∨ (k,M,e,-G) ∈ range424Rows) :
    G = 0 ∧ (X+n) % 32 = (-X) % 32 := by
  have tiny : |G| ≤ 35 := by
    rcases candidate with zero | row
    · rw [zero, abs_zero]
      decide
    · rw [← abs_neg G]
      exact (compactDyadic_424_rows row scale).2.1
  let W := A*(h*P+e*n)+2*n*h*β+10*k*h^2*X
  obtain ⟨cap, sa, sw, sharp⟩ := compactDyadic_424_size (W := W) (J := 3333333)
    kl ku ml mu ratio scale side rfl hp np.le bot top small cost gap tiny rfl
  have kp : 0 < k := lt_of_lt_of_le (by decide : (0 : ℤ) < 3) kl
  rcases candidate with zero | row
  · rw [zero, mul_zero] at gap
    exact ⟨zero, compactDyadic_424_tie kp ml mu scale side np cap gap⟩
  obtain ⟨nz, bound, pos, H, d, dp, cover, height, extra, clear⟩ :=
    compactDyadic_424_rows row scale
  have oddA : n % 2 = 1 → 2*|A| ≤ (25*k*M+2)*h := by
    intro odd
    have nc := lt_of_le_of_lt (le_mul_of_one_le_left np.le (show 1 ≤ k from kp)) cap
    apply sharp
    rw [mul_assoc, scale]
    exact compactDyadic_424_odd sx sy (div_mul_cancel₀ _ (by positivity))
      (by rw [Int.cast_add, div_mul_cancel₀ _ (by positivity)]) np nc odd
  -- The table and the reduction both use g = -G.
  obtain ⟨_, five, residue, t, square, coarse, fine, integral, left⟩ :=
    compactDyadic_424_reduction (g := -G) (W := W) kl ml scale side hp np ip mp
      fixed hb ha ((neg_mul_neg (5 : ℤ) G).trans gap) rfl sw sa oddA
  obtain ⟨high, divides⟩ := compactDyadic_424_caps kl ml side hp np five nz bound dp
    cover pos height extra square coarse left
  exact (compactDyadic_424_sieve hp np dp five high divides residue square coarse fine
    integral left clear).elim

end NumSpec.Edge
