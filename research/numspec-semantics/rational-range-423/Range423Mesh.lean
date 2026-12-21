namespace NumSpec.Edge

/-- At the upper step of each band, the next finer reduced denominator
already forces the field below the large-coordinate threshold. -/
private theorem r423MeshBand {k M : ℤ} (kl : 3 ≤ k) (ku : k ≤ 204)
    (mesh : M = range423Mesh k) :
    ∃ b : ℕ, M = 2^b ∧ b ≤ 6 ∧ (10 : ℚ)^32/2^(b+1) < 16*2^106/(5*(k : ℚ))-50 := by
  have hk : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
  have bound (b : ℕ) (K : ℤ) (le : k ≤ K)
      (top : (10 : ℚ)^32/2^(b+1) < 16*2^106/(5*(K : ℚ))-50) :
      (10 : ℚ)^32/2^(b+1) < 16*2^106/(5*(k : ℚ))-50 := by
    apply top.trans_le
    exact sub_le_sub_right (div_le_div_of_nonneg_left (by positivity) (by positivity)
      (mul_le_mul_of_nonneg_left (by exact_mod_cast le) (by positivity))) _
  unfold range423Mesh at mesh
  split_ifs at mesh <;> subst M
  · exact ⟨0, rfl, by decide, bound 0 5 (by omega) (by decide +kernel)⟩
  · exact ⟨1, rfl, by decide, bound 1 10 (by omega) (by decide +kernel)⟩
  · exact ⟨2, rfl, by decide, bound 2 20 (by omega) (by decide +kernel)⟩
  · exact ⟨3, rfl, by decide, bound 3 41 (by omega) (by decide +kernel)⟩
  · exact ⟨4, rfl, by decide, bound 4 83 (by omega) (by decide +kernel)⟩
  · exact ⟨5, rfl, by decide, bound 5 166 (by omega) (by decide +kernel)⟩
  · exact ⟨6, rfl, by decide, bound 6 204 ku (by decide +kernel)⟩

theorem compactDyadic_423_scale {k M : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 204) (mesh : M = range423Mesh k) :
    1 ≤ M ∧ M ≤ 64 ∧ M ∣ 64 ∧ ∃ P : ℤ, M*P = 2^106 ∧ 2^100 ∣ P := by
  obtain ⟨b, rfl, ub, _⟩ := r423MeshBand kl ku mesh
  refine ⟨one_le_pow₀ (by decide), pow_le_pow_right₀ (by decide : (1 : ℤ) ≤ 2) ub,
    pow_dvd_pow (2 : ℤ) ub, 2^(106-b), ?_, ?_⟩
  · rw [← pow_add, Nat.add_sub_of_le (by omega : b ≤ 106)]
  · exact pow_dvd_pow (2 : ℤ) (by omega : 100 ≤ 106-b)

theorem compactDyadic_423_mesh {k M : ℤ} {x R T : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 204) (mesh : M = range423Mesh k)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+41/(5*(k : ℚ)))
    (hx : MarginState x) (large : T-50 ≤ |x|) :
    (∃ i : ℤ, x = (i : ℚ)/M) ∧ ∃ j : ℤ, x*2^6 = (j : ℚ) := by
  obtain ⟨b, hm, ub, bound⟩ := r423MeshBand kl ku mesh
  have hk : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
  have rt : R ≤ T := by
    rw [hT]
    exact le_add_of_nonneg_right (by positivity)
  rw [← hR] at bound
  have size : x.den < 2^(b+1) := by
    by_contra! den
    apply (bound.trans_le ((sub_le_sub_right rt 50).trans large)).not_ge
    rw [abs_fraction]
    exact div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le) (by positivity)
      (by exact_mod_cast den)
  have dvd := compactExact_dvd hx.2.2 size
  obtain ⟨i, hi⟩ := margin_grid dvd
  obtain ⟨j, hj⟩ := margin_grid (dvd.trans (pow_dvd_pow (2 : ℕ) ub))
  rw [hm, Int.cast_pow, Int.cast_ofNat]
  exact ⟨⟨i, (eq_div_iff (by positivity)).mpr (by exact_mod_cast hi)⟩, j, by exact_mod_cast hj⟩

theorem compactDyadic_423_limits {k : ℤ} {r R T : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 204) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+41/(5*(k : ℚ))) :
    352 < T-50 ∧ T ≤ 11/10*2^106 ∧ r*T = first428E + 2*first428Step ∧ r*T ≤ 41/100 := by
  have hk : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
  have total : (k : ℚ)*T = (16*2^106+41)/5 := by
    rw [hT, hR, ← add_div, ← mul_div_assoc, mul_comm (5 : ℚ), mul_div_mul_left _ _ hk.ne']
  have guard : r*T = first428E + 2*first428Step := by
    rw [hr, div_mul_eq_mul_div, total]
    decide +kernel
  refine ⟨?_, ?_, guard, ?_⟩
  · rw [lt_sub_iff_add_lt, ← mul_lt_mul_iff_right₀ hk, total]
    linarith only [show (k : ℚ) ≤ 204 by exact_mod_cast ku]
  · rw [← mul_le_mul_iff_right₀ hk, total]
    linarith only [show (3 : ℚ) ≤ k by exact_mod_cast kl]
  · rw [guard]
    decide +kernel

end NumSpec.Edge
