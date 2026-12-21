namespace NumSpec.Edge

/-- Denominator for the large compact fields at each step. -/
def range424Mesh (k : ℤ) : ℤ :=
  if k ≤ 5 then 1 else if k ≤ 10 then 2 else if k ≤ 20 then 4 else
    if k ≤ 41 then 8 else if k ≤ 83 then 16 else 32

private theorem r424DataBand {k M : ℤ} (kl : 3 ≤ k) (ku : k ≤ 102)
    (mesh : M = range424Mesh k) :
    ∃ b : ℕ, M = 2^b ∧ b ≤ 5 ∧ 200*M ≤ 77*k ∧
      (10 : ℚ)^32/2^(b+1) < 16*2^106/(5*(k : ℚ))-20000000 := by
  have hk : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
  have bound (b : ℕ) (K : ℤ) (le : k ≤ K)
      (top : (10 : ℚ)^32/2^(b+1) < 16*2^106/(5*(K : ℚ))-20000000) :
      (10 : ℚ)^32/2^(b+1) < 16*2^106/(5*(k : ℚ))-20000000 := by
    apply top.trans_le
    exact sub_le_sub_right (div_le_div_of_nonneg_left (by positivity) (by positivity)
      (mul_le_mul_of_nonneg_left (by exact_mod_cast le) (by positivity))) _
  unfold range424Mesh at mesh
  split_ifs at mesh <;> subst M
  · exact ⟨0, rfl, by decide, by omega, bound 0 5 (by omega) (by decide +kernel)⟩
  · exact ⟨1, rfl, by decide, by omega, bound 1 10 (by omega) (by decide +kernel)⟩
  · exact ⟨2, rfl, by decide, by omega, bound 2 20 (by omega) (by decide +kernel)⟩
  · exact ⟨3, rfl, by decide, by omega, bound 3 41 (by omega) (by decide +kernel)⟩
  · exact ⟨4, rfl, by decide, by omega, bound 4 83 (by omega) (by decide +kernel)⟩
  · exact ⟨5, rfl, by decide, by omega, bound 5 102 (by omega) (by decide +kernel)⟩

theorem compactDyadic_424_scale {k M : ℤ} (kl : 3 ≤ k) (ku : k ≤ 102)
    (mesh : M = range424Mesh k) :
    1 ≤ M ∧ M ≤ 32 ∧ 200*M ≤ 77*k ∧ ∃ P : ℤ, M*P = 2^106 ∧ 64 ∣ P := by
  obtain ⟨b, rfl, ub, ratio, _⟩ := r424DataBand kl ku mesh
  refine ⟨one_le_pow₀ (by decide), ?_, ratio, 2^(106-b), ?_, ?_⟩
  · exact pow_le_pow_right₀ (by decide : (1 : ℤ) ≤ 2) ub
  · rw [← pow_add, Nat.add_sub_of_le (by omega : b ≤ 106)]
  · exact pow_dvd_pow (2 : ℤ) (by omega : 6 ≤ 106-b)

theorem compactDyadic_424_mesh {k M : ℤ} {R x : ℚ} (kl : 3 ≤ k) (ku : k ≤ 102)
    (mesh : M = range424Mesh k) (hR : R = 16*2^106/(5*(k : ℚ)))
    (hx : MarginState x) (large : R-20000000 ≤ |x|) :
    ∃ i : ℤ, x = (i : ℚ)/M := by
  obtain ⟨b, hm, _, _, bound⟩ := r424DataBand kl ku mesh
  rw [← hR] at bound
  have size : x.den < 2^(b+1) := by
    by_contra! den
    apply (bound.trans_le large).not_ge
    rw [abs_fraction]
    exact div_le_div₀ (by positivity) (by exact_mod_cast hx.1.le) (by positivity)
      (by exact_mod_cast den)
  obtain ⟨i, hi⟩ := margin_grid (compactExact_dvd hx.2.2 size)
  rw [hm, Int.cast_pow, Int.cast_ofNat]
  exact ⟨i, (eq_div_iff (by positivity)).mpr (by exact_mod_cast hi)⟩

-- Clear the mesh denominators with the same center cap used by the integer bound.
private theorem r424DataOffset {k M P l : ℤ} {R s : ℚ}
    (hk : 0 < (k : ℚ)) (hm : 0 < (M : ℚ))
    (scale : M*P = 2^106) (hR : R = 16*2^106/(5*(k : ℚ)))
    (hl : s = (l : ℚ)/M) (bs : |(k : ℚ)*(s-R)| ≤ 3333333) :
    |5*k*l - 16*M^2*P| ≤ 5*M*3333333 := by
  have sc : (M : ℚ)*P = 2^106 := by exact_mod_cast scale
  have offset : 5*(k : ℚ)*l - 16*(M : ℚ)^2*P = 5*M*(k*(s-R)) := by
    rw [hl, hR, ← sc]
    field_simp
  have bound : |5*(k : ℚ)*l - 16*(M : ℚ)^2*P| ≤ 5*(M : ℚ)*3333333 := by
    rw [offset, abs_mul, abs_of_pos (by positivity : 0 < 5*(M : ℚ))]
    exact mul_le_mul_of_nonneg_left bs (by positivity)
  exact_mod_cast bound

private theorem r424DataCost {k M h n : ℤ} {C δ : ℚ}
    (hk : 0 < (k : ℚ)) (hm : 0 < (M : ℚ)) (hd : δ = (h : ℚ)/M)
    (quad : C ≤ δ*(5*3333333/(k : ℚ)-3*δ))
    (motion : (319 : ℚ)*n ≤ 100*k*C) :
    319*k*n*M^2 ≤ 100*k*h*(5*3333333*M-3*k*h) := by
  have cost : 319*(k : ℚ)*n*M^2 ≤ 100*k*h*(5*3333333*M-3*k*h) := by
    calc
      _ = (319 : ℚ)*n*(k*M^2) := by ring
      _ ≤ 100*(k : ℚ)*(δ*(5*3333333/k-3*δ))*(k*M^2) :=
        mul_le_mul_of_nonneg_right
          (motion.trans (mul_le_mul_of_nonneg_left quad (by positivity))) (by positivity)
      _ = _ := by rw [hd]; field_simp
  exact_mod_cast cost

/-- Mesh coordinates and the signed upper minus lower gap in units of 2^(-323). -/
theorem compactDyadic_424_data {u v : Triple ℚ} {R r C y Y : ℚ} {k M P X n e : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 102) (mesh : M = range424Mesh k)
    (scale : M*P = 2^106) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ)))
    (hs : MarginState u.2.1) (ht : MarginState v.2.1)
    (hy : MarginState y) (hY : MarginState Y)
    (lt : u.2.1 < v.2.1) (ord : y ≤ Y)
    (bs : |(k : ℚ)*(u.2.1-R)| ≤ 3333333)
    (bt : |(k : ℚ)*(v.2.1-R)| ≤ 3333333)
    (fy : R-20000000 ≤ |y|) (fY : R-20000000 ≤ |Y|)
    (su : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (sv : |v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1)
    (small : |(X : ℚ)/2^106| ≤ 6)
    (quad : C ≤ (v.2.1-u.2.1)*(5*3333333/(k : ℚ)-3*(v.2.1-u.2.1)))
    (motion : (319 : ℚ)*n ≤ 100*k*C)
    (fixed : e = -1 → y = Y)
    (side :
      let x := (X : ℚ)/2^106
      let x' := ((X : ℚ)+n)/2^106
      (e = -1 ∧ u.1 = x ∧ u.2.2 = y ∧ v.1 = x' ∧ v.2.2 = Y) ∨
      (e = 1 ∧ u.1 = y ∧ u.2.2 = x ∧ v.1 = Y ∧ v.2.2 = x')) :
    ∃ h j i m A β G : ℤ, 0 < h ∧ 0 ≤ i ∧ 0 ≤ m ∧ (e = -1 → m = 0) ∧
      u.2.1 = (↑(j-h : ℤ) : ℚ)/M ∧ v.2.1 = (j : ℚ)/M ∧
      y = (↑(i-j+h : ℤ) : ℚ)/M ∧ Y = (↑(i-j+h+m : ℤ) : ℚ)/M ∧
      β = 5*k*j-16*M^2*P ∧
      A = -5*h*(2*β-5*k*h)+5*k*h^2+10*k*h*i+5*k*m*(2*h+2*i+m)+32*M^2*n ∧
      |β-5*k*h| ≤ 5*M*3333333 ∧ |β| ≤ 5*M*3333333 ∧
      |X| ≤ 6*(M*P) ∧ 319*k*n*M^2 ≤ 100*k*h*(5*3333333*M-3*k*h) ∧
      2^323*(H Paper.localFlux r v - H Paper.localFlux r u) = (G : ℚ) ∧
      5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X := by
  have hk : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
  have hm : 0 < (M : ℚ) := by
    have ml := (compactDyadic_424_scale kl ku mesh).1
    exact_mod_cast (show 0 < M by omega)
  have center {s : ℚ} (hs : MarginState s) (bs : |(k : ℚ)*(s-R)| ≤ 3333333) :
      ∃ l : ℤ, s = (l : ℚ)/M := by
    apply compactDyadic_424_mesh kl ku mesh hR hs
    apply le_trans _ (le_abs_self s)
    apply le_of_mul_le_mul_left _ hk
    linarith only [(abs_le.mp bs).1, (show (3 : ℚ) ≤ k by exact_mod_cast kl)]
  obtain ⟨l, hl⟩ := center hs bs
  obtain ⟨j, hj⟩ := center ht bt
  obtain ⟨a, ha⟩ := compactDyadic_424_mesh kl ku mesh hR hy fy
  obtain ⟨d, hd⟩ := compactDyadic_424_mesh kl ku mesh hR hY fY
  have far : -u.2.1 ≤ y := by
    refine (abs_le.mp ?_).1
    rcases side with t | t
    · rw [← t.2.2.1]
      exact su.2
    · rw [← t.2.1]
      exact su.1
  have same : e = -1 → a = d := by
    intro he
    have eq := fixed he
    rw [ha, hd, div_left_inj' hm.ne'] at eq
    exact_mod_cast eq
  let h := j-l
  let i := a+l
  let m := d-a
  let Z := 2*h*(a-2*(l+j))+(d-a)*(2*j+a+d)
  let A := 160*M^2*h*P + 5*k*Z + 32*M^2*n
  let β := 5*k*j - 16*M^2*P
  have diff : v.2.1-u.2.1 = (h : ℚ)/M := by rw [hj, hl, ← sub_div, Int.cast_sub]
  have poly := r57GapPoly (k := k) (M := M) (P := P) (l := l) (j := j) (h := h)
    (n := n) (X := X) (Z := Z) (A := A) (β := β) rfl (side.imp And.left And.left)
    same rfl rfl rfl
  refine ⟨h, j, i, m, A, β, _, ?_, ?_, ?_, ?_, ?_, hj, ?_, ?_, rfl, ?_, ?_,
    r424DataOffset hk hm scale hR hj bt, ?_, r424DataCost hk hm diff quad motion, ?_, poly.1⟩
  · rw [hl, hj] at lt
    exact sub_pos.mpr (by exact_mod_cast (div_lt_div_iff_of_pos_right hm).mp lt)
  · rw [hl, ha, ← neg_div, div_le_div_iff_of_pos_right hm] at far
    exact neg_le_iff_add_nonneg.mp (by exact_mod_cast far : -l ≤ a)
  · rw [ha, hd, div_le_div_iff_of_pos_right hm] at ord
    exact sub_nonneg.mpr (by exact_mod_cast ord)
  · exact fun he => sub_eq_zero.mpr (same he).symm
  · rwa [show j-h = l by unfold h; ring]
  · rwa [show i-j+h = a by unfold i h; ring]
  · rwa [show i-j+h+m = d by unfold i h m; ring]
  · unfold A Z β i h m
    ring
  · rw [show β-5*k*h = 5*k*l - 16*M^2*P by unfold β h; ring]
    exact r424DataOffset hk hm scale hR hl bs
  · rw [scale]
    rw [abs_div, abs_of_pos (by positivity : (0 : ℚ) < 2^106),
      div_le_iff₀ (by positivity)] at small
    exact_mod_cast small
  · have grid (t : ℤ) : (t : ℚ)/M = ((P*t : ℤ) : ℚ)/2^106 := by
      rw [div_eq_div_iff hm.ne' (by positivity)]
      exact_mod_cast (show t*2^106 = P*t*M by rw [← scale]; ring)
    rw [grid l] at hl
    rw [grid j] at hj
    dsimp only at side
    rw [ha, hd, grid a, grid d, ← Int.cast_add] at side
    rw [mul_sub, Int.cast_sub]
    congr 1
    · apply r57GapFace scale hr hj sv
      exact side.imp (fun t => ⟨t.1, t.2.2.2⟩) (fun t => ⟨t.1, t.2.2.2⟩)
    · apply r57GapFace scale hr hl su
      exact side.imp (fun t => ⟨t.1, t.2.1, t.2.2.1⟩) (fun t => ⟨t.1, t.2.1, t.2.2.1⟩)

end NumSpec.Edge
