namespace NumSpec.Edge

private theorem r422ExcludeResidue {k M P β j : ℤ} (kl : 3 ≤ k) (ku : k ≤ 8)
    (scale : M*P = 2^106) (low : k ≤ 5 → M = 1) (mid : 6 ≤ k → k ≤ 8 → M = 2)
    (hb : β = 5*k*j-16*M^2*P) (top : β < 26*M) :
    ∃ b : ℤ, β ≤ b ∧ 0 ≤ b ∧ b^2 ≤ 64*k*M := by
  have eq : β = 5*k*j-16*M*2^106 := by
    rw [hb, ← scale]
    ring
  by_cases hk : k ≤ 5
  · rw [low hk] at eq top ⊢
    rcases (show k = 3 ∨ k = 4 ∨ k = 5 by omega) with rfl | rfl | rfl
    · refine ⟨11, ?_, by decide, by decide⟩
      norm_num at eq top
      omega
    · refine ⟨16, ?_, by decide, by decide⟩
      norm_num at eq top
      omega
    · refine ⟨1, ?_, by decide, by decide⟩
      norm_num at eq top
      omega
  · rw [mid (by omega) ku] at eq top ⊢
    rcases (show k = 6 ∨ k = 7 ∨ k = 8 by omega) with rfl | rfl | rfl
    · refine ⟨22, ?_, by decide, by decide⟩
      norm_num at eq top
      omega
    · refine ⟨27, ?_, by decide, by decide⟩
      norm_num at eq top
      omega
    · refine ⟨32, ?_, by decide, by decide⟩
      norm_num at eq top
      omega

-- Combine the two β terms before replacing β by its upper bound.
private theorem r422ExcludeSmall {k P h e X A β b : ℤ}
    (kl : 3 ≤ k) (scale : P = 2^106) (hp : 0 < h) (side : e = -1 ∨ e = 1)
    (ub : β ≤ b) (bp : 0 ≤ b) (bs : b^2 ≤ 64*k) (small : |X| ≤ 10^32+5)
    (lower : -10*h*β + 30*k*h^2 + 160 ≤ A)
    (zero : A*(h*P+e*5)+2*5*h*β+10*k*h^2*X = 0) : False := by
  let D := h*P+e*5
  have dl : P-5 ≤ D := by
    have := le_mul_of_one_le_left (show 0 ≤ P by omega) (show 1 ≤ h by omega)
    unfold D
    omega
  have dp : 0 < D := by omega
  have xp : 0 < 2*D+X := by
    have := (abs_le.mp small).1
    omega
  have sq : 0 ≤ 10*k*h^2-10*b*h+160 := by
    apply nonneg_of_mul_nonneg_right _ (show 0 < 4*k by positivity)
    rw [show 4*k*(10*k*h^2-10*b*h+160) =
        10*(2*k*h-b)^2 + 10*(64*k-b^2) by ring]
    exact add_nonneg (by positivity) (mul_nonneg (by decide) (sub_nonneg.mpr bs))
  have rest : 0 ≤ A-10*h*(b-β)-20*k*h^2 := by
    ring_nf at lower sq ⊢
    omega
  have delta := sub_nonneg.mpr ub
  have dm : 0 ≤ D-1 := by omega
  have pos : 0 < (A-10*h*(b-β)-20*k*h^2)*D + 10*h*(b-β)*(D-1) +
      10*h*b + 10*k*h^2*(2*D+X) := by positivity
  apply (ne_of_gt pos)
  rw [← zero]
  unfold D
  ring

private theorem r422ExcludeGap {h n N z T G : ℤ}
    (np : 0 < N) (nl : N ≤ n) (zp : 0 < z) (budget : N^2*z = 3200)
    (cancel : n^2*T = 5*h^2*G) (tiny : |G| ≤ 640) : T ≤ z*h^2 := by
  apply le_of_mul_le_mul_left _ (show 0 < n^2 by have := np.trans_le nl; positivity)
  calc
    _ = 5*h^2*G := cancel
    _ ≤ 5*h^2*640 := mul_le_mul_of_nonneg_left (abs_le.mp tiny).2 (by positivity)
    _ = N^2*(z*h^2) := by rw [← mul_assoc, budget]; ring
    _ ≤ _ := mul_le_mul_of_nonneg_right (pow_le_pow_left₀ np.le nl 2) (by positivity)

private theorem r422ExcludeSquare {k M h n e A β N z b : ℤ}
    (hp : 0 < h) (nl : N ≤ n) (ep : 0 < 10-2*e) (ub : β ≤ b)
    (lower : -10*h*β + 30*k*h^2 + 32*M^2*n ≤ A)
    (cap : A+e*h*(2*β-5*k*h) ≤ z*h^2) (dp : 0 < (30-5*e)*k-z) :
    128*N*((30-5*e)*k-z)*M^2 ≤ ((10-2*e)*b)^2 := by
  let d := (30-5*e)*k-z
  let a := 10-2*e
  have bound : 32*M^2*N ≤ (a*b-d*h)*h := calc
    _ ≤ 32*M^2*n := mul_le_mul_of_nonneg_left nl (by positivity)
    _ ≤ (a*β-d*h)*h := by
      unfold a d
      ring_nf at lower cap ⊢
      omega
    _ ≤ _ := mul_le_mul_of_nonneg_right
      (sub_le_sub (mul_le_mul_of_nonneg_left ub ep.le) le_rfl) hp.le
  calc
    _ = 4*d*(32*M^2*N) := by unfold d; ring
    _ ≤ 4*d*((a*b-d*h)*h) := mul_le_mul_of_nonneg_left bound (mul_nonneg (by decide) dp.le)
    _ ≤ (2*d*h-a*b)^2 + 4*d*((a*b-d*h)*h) := le_add_of_nonneg_left (sq_nonneg _)
    _ = _ := by unfold a; ring

private theorem r422ExcludeMargin {k M P β j e N z : ℤ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (scale : M*P = 2^106)
    (low : k ≤ 5 → M = 1) (mid : 6 ≤ k → k ≤ 8 → M = 2)
    (hb : β = 5*k*j-16*M^2*P) (top : β < 26*M) (side : e = -1 ∨ e = 1)
    (cases : (N = 5 ∧ z = 128 ∧ 6 ≤ k) ∨ (N = 10 ∧ z = 32)) :
    ∃ b : ℤ, β ≤ b ∧ ((10-2*e)*b)^2 < 128*N*((30-5*e)*k-z)*M^2 := by
  by_cases high : 9 ≤ k ∨ (N = 10 ∧ 5 ≤ k)
  · refine ⟨26*M, top.le, ?_⟩
    rw [← mul_assoc, mul_pow]
    apply mul_lt_mul_of_pos_right _ (by positivity)
    rcases cases with ⟨rfl, rfl, _⟩ | ⟨rfl, rfl⟩ <;>
      rcases side with rfl | rfl <;> norm_num <;> omega
  obtain ⟨b, ub, _, bs⟩ := r422ExcludeResidue kl (by omega) scale low mid hb top
  refine ⟨b, ub, ?_⟩
  rw [mul_pow]
  apply lt_of_le_of_lt (mul_le_mul_of_nonneg_left bs (sq_nonneg _))
  rcases cases with ⟨rfl, rfl, hk⟩ | ⟨rfl, rfl⟩
  · rw [mid hk (by omega)]
    rcases side with rfl | rfl <;> norm_num <;> omega
  · rw [low (by omega)]
    rcases side with rfl | rfl <;> norm_num <;> omega

/-- Conditional integer exclusion under cancellation and the gap bound at 422 bits. -/
theorem compactDyadic_422_exclude {k M P h n e X A β G j i m : ℤ}
    (kl : 3 ≤ k) (ml : 1 ≤ M) (scale : M*P = 2^106)
    (low : k ≤ 5 → M = 1) (mid : 6 ≤ k → k ≤ 8 → M = 2)
    (side : e = -1 ∨ e = 1) (hp : 0 < h) (np : 0 < n) (five : 5 ∣ n)
    (ip : 0 ≤ i) (mp : 0 ≤ m)
    (hb : β = 5*k*j-16*M^2*P) (top : β < 26*M)
    (small : n = 5 → |X| ≤ 10^32+5)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (zero : A*(h*P+e*n)+2*n*h*β+10*k*h^2*X = 0)
    (cancel : n^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G) (tiny : |G| ≤ 640) : False := by
  have lower : -10*h*β + 30*k*h^2 + 32*M^2*n ≤ A := by
    rw [ha]
    refine add_le_add ?_ le_rfl
    exact le_trans (add_le_add le_rfl (by
      rw [show 30*k*h^2 = 10*k*h*(3*h) by ring]
      exact mul_le_mul_of_nonneg_left (le_add_of_nonneg_left ip) (by positivity)))
      (le_add_of_nonneg_right (by positivity))
  have finish (N z : ℤ) (nl : N ≤ n)
      (cases : (N = 5 ∧ z = 128 ∧ 6 ≤ k) ∨ (N = 10 ∧ z = 32)) : False := by
    have budget : N^2*z = 3200 := by
      rcases cases with ⟨rfl, rfl, _⟩ | ⟨rfl, rfl⟩ <;> decide
    have cap := r422ExcludeGap (by omega) nl (by omega) budget cancel tiny
    have dp : 0 < (30-5*e)*k-z := by
      rcases side with rfl | rfl <;> norm_num <;> omega
    obtain ⟨b, ub, margin⟩ := r422ExcludeMargin kl ml scale low mid hb top side cases
    exact (not_lt_of_ge (r422ExcludeSquare hp nl (by omega) ub lower cap dp)) margin
  by_cases hn : n = 5
  · subst n
    by_cases hk : k ≤ 5
    · obtain ⟨b, ub, bp, bs⟩ := r422ExcludeResidue kl (by omega) scale low mid hb top
      rw [low hk] at scale bs lower
      norm_num at scale bs
      rw [show (32 : ℤ)*1^2*5 = 160 by decide] at lower
      exact r422ExcludeSmall kl scale hp side ub bp bs (small rfl) lower zero
    · exact finish 5 128 le_rfl (.inl ⟨rfl, rfl, by omega⟩)
  · obtain ⟨v, hv⟩ := five
    exact finish 10 32 (by omega) (.inr ⟨rfl, rfl⟩)

end NumSpec.Edge
