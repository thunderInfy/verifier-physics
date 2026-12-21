namespace NumSpec.Edge

/-- The largest dyadic denominator at most 5 * 10^32 * k / (16 * 2^106)
for steps from 3 through 53687091. -/
def range405Mesh (k : ℤ) : ℤ :=
  2 ^ ((5*10^32*k / (16*2^106)).toNat.log2)

private theorem r405MeshRatio {k M : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (mesh : M = range405Mesh k) :
    (∃ b : ℕ, M = 2^b ∧ b ≤ 24) ∧
    16*2^106*M ≤ 5*10^32*k ∧ 5*10^32*k < 32*2^106*M := by
  let q := 5*10^32*k / (16*2^106)
  have pos : 1 ≤ q := by
    apply (Int.le_ediv_iff_mul_le (by positivity)).mpr
    linarith only [kl]
  have top : q < 2^25 := by
    apply (Int.ediv_lt_iff_lt_mul (by positivity)).mpr
    linarith only [ku]
  have nz : q.toNat ≠ 0 := by omega
  have ub : q.toNat.log2 < 25 := (Nat.log2_lt nz).mpr (by norm_num; omega)
  have cast : (q.toNat : ℤ) = q := Int.toNat_of_nonneg (by omega)
  change M = 2^q.toNat.log2 at mesh
  have lower : M ≤ (q.toNat : ℤ) := by
    rw [mesh]
    exact_mod_cast Nat.log2_self_le nz
  have upper : (q.toNat : ℤ) < M * 2 := by
    rw [mesh, ← pow_succ]
    exact_mod_cast Nat.lt_log2_self
  rw [cast] at lower upper
  refine ⟨⟨_, mesh, Nat.le_of_lt_succ ub⟩, ?_, ?_⟩
  · rw [mul_comm]
    exact (Int.le_ediv_iff_mul_le (by positivity)).mp lower
  · linarith only [(Int.ediv_lt_iff_lt_mul (by positivity)).mp upper]

-- The upper endpoint controls the magnitude threshold, the lower one the numerator.
private theorem r405MeshEndpoints :
    ∀ b : Fin 25, let M := (2 : ℤ)^b.val
                  let lo := (16*2^106*M-1)/(5*10^32)+1
                  let hi := (32*2^106*M-1)/(5*10^32)
                  (5*10^32+300000*M)*hi < 32*2^106*M ∧
                  (64*2^106+89)*M < 20*10^32*lo := by
  decide +kernel

private theorem r405MeshBounds {k M : ℤ} {b : ℕ}
    (kl : 3 ≤ k) (hm : M = 2^b) (ub : b ≤ 24)
    (low : 16*2^106*M ≤ 5*10^32*k) (high : 5*10^32*k < 32*2^106*M) :
    (10 : ℚ)^32/(2*M) < 16*2^106/(5*(k : ℚ))-30000 ∧
    ((16*2^106/(5*(k : ℚ)))+89/(20*(k : ℚ)))*M < 10^32 := by
  have limits := r405MeshEndpoints ⟨b, Nat.lt_succ_of_le ub⟩
  dsimp only at limits
  rw [← hm] at limits
  have lo : (16*2^106*M-1)/(5*10^32)+1 ≤ k := by
    apply Int.add_one_le_of_lt
    apply (Int.ediv_lt_iff_lt_mul (by positivity)).mpr
    linarith only [low]
  have hi : k ≤ (32*2^106*M-1)/(5*10^32) := by
    apply (Int.le_ediv_iff_mul_le (by positivity)).mpr
    linarith only [high]
  have mp : 0 < M := by rw [hm]; positivity
  have left : (5*10^32+300000*(M : ℚ))*k < 32*2^106*M := by
    exact_mod_cast (mul_le_mul_of_nonneg_left hi (by positivity)).trans_lt limits.1
  have right : (64*2^106+89)*(M : ℚ) < 20*10^32*k := by
    exact_mod_cast limits.2.trans_le (mul_le_mul_of_nonneg_left lo (by positivity))
  have kp : 0 < k := by omega
  constructor
  · field_simp
    linarith only [left]
  · field_simp
    linarith only [right]

theorem compactDyadic_405_scale {k M : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (mesh : M = range405Mesh k) :
    (∃ b : ℕ, M = 2^b ∧ b ≤ 24) ∧
    16*2^106*M ≤ 5*10^32*k ∧ 5*10^32*k < 32*2^106*M ∧
    (∃ P : ℤ, M*P = 2^106 ∧ 2^82 ∣ P) ∧
    (10 : ℚ)^32/(2*M) < 16*2^106/(5*(k : ℚ))-30000 ∧
    ((16*2^106/(5*(k : ℚ)))+89/(20*(k : ℚ)))*M < 10^32 := by
  obtain ⟨⟨b, hm, ub⟩, low, high⟩ := r405MeshRatio kl ku mesh
  refine ⟨⟨b, hm, ub⟩, low, high, ⟨2^(106-b), ?_, ?_⟩,
    r405MeshBounds kl hm ub low high⟩
  · rw [hm, ← pow_add, Nat.add_sub_of_le (by omega : b ≤ 106)]
  · exact pow_dvd_pow (2 : ℤ) (by omega : 82 ≤ 106-b)

theorem compactDyadic_405_mesh {k M : ℤ} {x : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (mesh : M = range405Mesh k)
    (hx : MarginState x) (large : 16*2^106/(5*(k : ℚ))-30000 ≤ |x|) :
    (∃ i : ℤ, x = (i : ℚ)/M) ∧ ∃ j : ℤ, x*2^24 = (j : ℚ) := by
  obtain ⟨⟨b, hm, ub⟩, _, _, _, bound, _⟩ := compactDyadic_405_scale kl ku mesh
  rw [hm, Int.cast_pow, Int.cast_ofNat, mul_comm (2 : ℚ), ← pow_succ] at bound
  have size : x.den < 2^(b+1) := by
    by_contra! den
    apply (bound.trans_le large).not_ge
    rw [abs_fraction]
    exact div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le) (by positivity)
      (by exact_mod_cast den)
  have dvd := compactExact_dvd hx.2.2 size
  obtain ⟨i, hi⟩ := margin_grid dvd
  obtain ⟨j, hj⟩ := margin_grid (dvd.trans (pow_dvd_pow (2 : ℕ) ub))
  rw [hm, Int.cast_pow, Int.cast_ofNat]
  exact ⟨⟨i, (eq_div_iff (by positivity)).mpr (by exact_mod_cast hi)⟩, j, by exact_mod_cast hj⟩

theorem compactDyadic_405_refine {k M : ℤ} {b : ℕ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (mesh : M = range405Mesh k)
    (fits : k ≤ 5*(2 : ℤ)^b) (least : b = 0 ∨ 5*(2 : ℤ)^b < 2*k) :
    (2 : ℤ)^b = M ∨ (2 : ℤ)^b = 2*M := by
  obtain ⟨⟨a, hm, _⟩, low, high⟩ := r405MeshRatio kl ku mesh
  have mp : 0 < M := by rw [hm]; positivity
  have lower : M < (2 : ℤ)^(b+1) := by
    rw [pow_succ]
    linarith only [low, fits, mp]
  have upper : (2 : ℤ)^b < (2 : ℤ)^(a+2) := by
    rw [pow_add, ← hm]
    rcases least with rfl | lt
    · norm_num
      omega
    · linarith only [high, lt, mp]
  rw [hm, pow_lt_pow_iff_right₀ (by decide : (1 : ℤ) < 2)] at lower
  rw [pow_lt_pow_iff_right₀ (by decide : (1 : ℤ) < 2)] at upper
  rcases (show b = a ∨ b = a+1 by omega) with rfl | rfl
  · exact Or.inl hm.symm
  · exact Or.inr (by rw [pow_succ, hm, mul_comm])

end NumSpec.Edge
