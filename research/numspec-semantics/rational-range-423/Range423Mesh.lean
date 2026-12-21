namespace NumSpec.Edge

def range422Mesh (k : ℤ) : ℤ := if k ≤ 332 then range423Mesh k else 128

private theorem r423MeshBound {k : ℤ} (kl : 3 ≤ k) (b : ℕ) (K : ℤ) (le : k ≤ K)
    (top : (10 : ℚ)^32/2^(b+1) < 16*2^106/(5*(K : ℚ))-50) :
    (10 : ℚ)^32/2^(b+1) < 16*2^106/(5*(k : ℚ))-50 := by
  have hk : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
  apply top.trans_le
  exact sub_le_sub_right (div_le_div_of_nonneg_left (by positivity) (by positivity)
    (mul_le_mul_of_nonneg_left (by exact_mod_cast le) (by positivity))) _

/-- At the upper step of each band, the next finer reduced denominator
already forces the field below the large-coordinate threshold. -/
private theorem r423MeshBand {k M : ℤ} (kl : 3 ≤ k) (ku : k ≤ 332)
    (mesh : M = range423Mesh k) :
    ∃ b : ℕ, M = 2^b ∧ b ≤ 6 ∧ (10 : ℚ)^32/2^(b+1) < 16*2^106/(5*(k : ℚ))-50 := by
  unfold range423Mesh at mesh
  split_ifs at mesh <;> subst M
  · exact ⟨0, rfl, by decide, r423MeshBound kl 0 5 (by omega) (by decide +kernel)⟩
  · exact ⟨1, rfl, by decide, r423MeshBound kl 1 10 (by omega) (by decide +kernel)⟩
  · exact ⟨2, rfl, by decide, r423MeshBound kl 2 20 (by omega) (by decide +kernel)⟩
  · exact ⟨3, rfl, by decide, r423MeshBound kl 3 41 (by omega) (by decide +kernel)⟩
  · exact ⟨4, rfl, by decide, r423MeshBound kl 4 83 (by omega) (by decide +kernel)⟩
  · exact ⟨5, rfl, by decide, r423MeshBound kl 5 166 (by omega) (by decide +kernel)⟩
  · exact ⟨6, rfl, by decide, r423MeshBound kl 6 332 ku (by decide +kernel)⟩

private theorem r422MeshBand {k M : ℤ} (kl : 3 ≤ k) (ku : k ≤ 409)
    (mesh : M = range422Mesh k) :
    ∃ b : ℕ, M = 2^b ∧ b ≤ 7 ∧ (10 : ℚ)^32/2^(b+1) < 16*2^106/(5*(k : ℚ))-50 := by
  unfold range422Mesh at mesh
  split at mesh
  · obtain ⟨b, hm, ub, bound⟩ := r423MeshBand kl (by assumption) mesh
    exact ⟨b, hm, by omega, bound⟩
  · subst M
    exact ⟨7, rfl, by decide, r423MeshBound kl 7 409 ku (by decide +kernel)⟩

private theorem r423MeshScale {M : ℤ} {b a : ℕ} (hm : M = 2^b) (ub : b ≤ a) (ha : a ≤ 106) :
    1 ≤ M ∧ M ≤ 2^a ∧ M ∣ 2^a ∧ ∃ P : ℤ, M*P = 2^106 ∧ 2^(106-a) ∣ P := by
  subst M
  refine ⟨one_le_pow₀ (by decide), pow_le_pow_right₀ (by decide : (1 : ℤ) ≤ 2) ub,
    pow_dvd_pow (2 : ℤ) ub, 2^(106-b), ?_, ?_⟩
  · rw [← pow_add, Nat.add_sub_of_le (by omega : b ≤ 106)]
  · exact pow_dvd_pow (2 : ℤ) (by omega : 106-a ≤ 106-b)

theorem compactDyadic_423_scale {k M : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 204) (mesh : M = range423Mesh k) :
    1 ≤ M ∧ M ≤ 64 ∧ M ∣ 64 ∧ ∃ P : ℤ, M*P = 2^106 ∧ 2^100 ∣ P := by
  obtain ⟨b, hm, ub, _⟩ := r423MeshBand kl (by omega) mesh
  exact r423MeshScale hm ub (by decide)

theorem compactDyadic_422_scale {k M : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 409) (mesh : M = range422Mesh k) :
    1 ≤ M ∧ M ≤ 128 ∧ M ∣ 128 ∧ ∃ P : ℤ, M*P = 2^106 ∧ 2^99 ∣ P := by
  obtain ⟨b, hm, ub, _⟩ := r422MeshBand kl ku mesh
  exact r423MeshScale hm ub (by decide)

private theorem r423MeshGrid {k M : ℤ} {x R T δ : ℚ} {b a : ℕ}
    (kl : 3 ≤ k) (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+δ/(5*(k : ℚ)))
    (hd : 0 ≤ δ) (hm : M = 2^b) (ub : b ≤ a)
    (bound : (10 : ℚ)^32/2^(b+1) < 16*2^106/(5*(k : ℚ))-50)
    (hx : MarginState x) (large : T-50 ≤ |x|) :
    (∃ i : ℤ, x = (i : ℚ)/M) ∧ ∃ j : ℤ, x*2^a = (j : ℚ) := by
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

theorem compactDyadic_423_mesh {k M : ℤ} {x R T : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 204) (mesh : M = range423Mesh k)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+41/(5*(k : ℚ)))
    (hx : MarginState x) (large : T-50 ≤ |x|) :
    (∃ i : ℤ, x = (i : ℚ)/M) ∧ ∃ j : ℤ, x*2^6 = (j : ℚ) := by
  obtain ⟨b, hm, ub, bound⟩ := r423MeshBand kl (by omega) mesh
  exact r423MeshGrid kl hR hT (by decide) hm ub bound hx large

theorem compactDyadic_422_mesh {k M : ℤ} {x R T : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 409) (mesh : M = range422Mesh k)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+26/(5*(k : ℚ)))
    (hx : MarginState x) (large : T-50 ≤ |x|) :
    (∃ i : ℤ, x = (i : ℚ)/M) ∧ ∃ j : ℤ, x*2^7 = (j : ℚ) := by
  obtain ⟨b, hm, ub, bound⟩ := r422MeshBand kl ku mesh
  exact r423MeshGrid kl hR hT (by decide) hm ub bound hx large

private theorem r423MeshLimits {k : ℤ} {r R T δ edge : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 409) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+δ/(5*(k : ℚ)))
    (dl : 0 ≤ δ) (du : δ ≤ 41) (eq : (16*2^106+δ)/5/2^109 = edge) (cap : edge ≤ 41/100) :
    352 < T-50 ∧ T ≤ 11/10*2^106 ∧ r*T = edge ∧ r*T ≤ 41/100 := by
  have hk : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
  have total : (k : ℚ)*T = (16*2^106+δ)/5 := by
    rw [hT, hR, ← add_div, ← mul_div_assoc, mul_comm (5 : ℚ), mul_div_mul_left _ _ hk.ne']
  have guard : r*T = edge := by rw [hr, div_mul_eq_mul_div, total, eq]
  refine ⟨?_, ?_, guard, guard.le.trans cap⟩
  · rw [lt_sub_iff_add_lt, ← mul_lt_mul_iff_right₀ hk, total]
    linarith only [dl, show (k : ℚ) ≤ 409 by exact_mod_cast ku]
  · rw [← mul_le_mul_iff_right₀ hk, total]
    linarith only [du, show (3 : ℚ) ≤ k by exact_mod_cast kl]

theorem compactDyadic_423_limits {k : ℤ} {r R T : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 204) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+41/(5*(k : ℚ))) :
    352 < T-50 ∧ T ≤ 11/10*2^106 ∧ r*T = first428E + 2*first428Step ∧ r*T ≤ 41/100 := by
  exact r423MeshLimits kl (by omega) hr hR hT (by decide) (by decide)
    (by decide +kernel) (by decide +kernel)

theorem compactDyadic_422_limits {k : ℤ} {r R T : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 409) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+26/(5*(k : ℚ))) :
    352 < T-50 ∧ T ≤ 11/10*2^106 ∧ r*T = first428E + first428Step ∧ r*T ≤ 41/100 := by
  exact r423MeshLimits kl ku hr hR hT (by decide) (by decide)
    (by decide +kernel) (by decide +kernel)

end NumSpec.Edge
