namespace NumSpec.Edge

private theorem r57DataCenter {k M : ℤ} {R s : ℚ}
    (step : (k = 5 ∧ M = 1) ∨ (k = 7 ∧ M = 2))
    (hR : R = 16*2^106/(5*(k : ℚ))) (hs : MarginState s)
    (bs : |(k : ℚ)*(s-R)| ≤ 3090000) :
    ∃ l : ℤ, s = (l : ℚ)/M ∧ ∃ i : ℤ, 2*s = (i : ℚ) := by
  have large : R-20000000 ≤ |s| := by
    apply le_trans _ (le_abs_self s)
    have lo := (abs_le.mp bs).1
    rcases step with ⟨rfl, _⟩ | ⟨rfl, _⟩ <;> norm_num at lo <;> linarith only [lo]
  obtain ⟨l, hl⟩ := compactDyadic_57_mesh step hR hs large
  refine ⟨l, hl, ?_⟩
  rw [hl]
  rcases step with ⟨_, rfl⟩ | ⟨_, rfl⟩
  · exact ⟨2*l, by norm_num⟩
  · exact ⟨l, by push_cast; ring⟩

private theorem r57DataOffset {k M P l : ℤ} {R s : ℚ}
    (hk : 0 < (k : ℚ)) (hm : 0 < (M : ℚ))
    (scale : M*P = 2^106) (hR : R = 16*2^106/(5*(k : ℚ)))
    (hl : s = (l : ℚ)/M) (bs : |(k : ℚ)*(s-R)| ≤ 3090000) :
    |5*k*l - 16*M^2*P| ≤ 5*M*3090000 := by
  have sc : (M : ℚ)*P = 2^106 := by exact_mod_cast scale
  have offset : 5*(k : ℚ)*l - 16*(M : ℚ)^2*P = 5*M*(k*(s-R)) := by
    rw [hl, hR, ← sc]
    field_simp
  have bound : |5*(k : ℚ)*l - 16*(M : ℚ)^2*P| ≤ 5*(M : ℚ)*3090000 := by
    rw [offset, abs_mul, abs_of_pos (by positivity : 0 < 5*(M : ℚ))]
    exact mul_le_mul_of_nonneg_left bs (by positivity)
  exact_mod_cast bound

private theorem r57DataSmall {M P X : ℤ} (scale : M*P = 2^106)
    (small : |(X : ℚ)/2^106| ≤ 2) : |X| ≤ 2*(M*P) := by
  rw [scale]
  rw [abs_div, abs_of_pos (by positivity : (0 : ℚ) < 2^106),
    div_le_iff₀ (by positivity)] at small
  exact_mod_cast small

private theorem r57DataCost {k M h n : ℤ} {C δ : ℚ}
    (hk : 0 < (k : ℚ)) (hm : 0 < (M : ℚ)) (hd : δ = (h : ℚ)/M)
    (quad : C ≤ δ*(5*3090000/(k : ℚ)-3*δ))
    (motion : (319 : ℚ)*n ≤ 100*k*C) :
    319*k*n*M^2 ≤ 100*k*h*(5*3090000*M-3*k*h) := by
  have cost : 319*(k : ℚ)*n*M^2 ≤ 100*k*h*(5*3090000*M-3*k*h) := by
    calc
      _ = (319 : ℚ)*n*(k*M^2) := by ring
      _ ≤ 100*(k : ℚ)*(δ*(5*3090000/k-3*δ))*(k*M^2) :=
        mul_le_mul_of_nonneg_right
          (motion.trans (mul_le_mul_of_nonneg_left quad (by positivity))) (by positivity)
      _ = _ := by rw [hd]; field_simp
  exact_mod_cast cost

/-- Integer mesh and gap data for the localized comparison at steps five and seven. -/
theorem compactDyadic_57_data {u v : Triple ℚ} {R r C y Y : ℚ} {k M P X n e : ℤ}
    (step : (k = 5 ∧ M = 1) ∨ (k = 7 ∧ M = 2))
    (scale : M*P = 2^106) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ)))
    (hs : MarginState u.2.1) (ht : MarginState v.2.1)
    (hy : MarginState y) (hY : MarginState Y)
    (lt : u.2.1 < v.2.1)
    (bs : |(k : ℚ)*(u.2.1-R)| ≤ 3090000)
    (bt : |(k : ℚ)*(v.2.1-R)| ≤ 3090000)
    (fy : R-20000000 ≤ |y|) (fY : R-20000000 ≤ |Y|)
    (su : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (sv : |v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1)
    (small : |(X : ℚ)/2^106| ≤ 2)
    (quad : C ≤ (v.2.1-u.2.1)*(5*3090000/(k : ℚ)-3*(v.2.1-u.2.1)))
    (motion : (319 : ℚ)*n ≤ 100*k*C)
    (fixed : e = -1 → y = Y)
    (side :
      let x := (X : ℚ)/2^106
      let x' := ((X : ℚ)+n)/2^106
      (e = -1 ∧ u.1 = x ∧ u.2.2 = y ∧ v.1 = x' ∧ v.2.2 = Y) ∨
      (e = 1 ∧ u.1 = y ∧ u.2.2 = x ∧ v.1 = Y ∧ v.2.2 = x')) :
    (∃ i : ℤ, 2*u.2.1 = (i : ℚ)) ∧ (∃ i : ℤ, 2*v.2.1 = (i : ℚ)) ∧
    ∃ h j Z A β G : ℤ, 0 < h ∧
      |β-5*k*h| ≤ 5*M*3090000 ∧ |β| ≤ 5*M*3090000 ∧
      |X| ≤ 2*(M*P) ∧ 319*k*n*M^2 ≤ 100*k*h*(5*3090000*M-3*k*h) ∧
      A = 160*M^2*h*P + 5*k*Z + 32*M^2*n ∧ β = 5*k*j - 16*M^2*P ∧
      5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X ∧
      k ∣ G - 32*(M*P)^2*h*P ∧
      2^323*(H Paper.localFlux r v - H Paper.localFlux r u) = (G : ℚ) := by
  have pos : 0 < (k : ℚ) ∧ 0 < (M : ℚ) := by
    rcases step with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ <;> norm_num
  obtain ⟨hk, hm⟩ := pos
  obtain ⟨l, hl, dl⟩ := r57DataCenter step hR hs bs
  obtain ⟨j, hj, dj⟩ := r57DataCenter step hR ht bt
  obtain ⟨a, ha⟩ := compactDyadic_57_mesh step hR hy fy
  obtain ⟨d, hd⟩ := compactDyadic_57_mesh step hR hY fY
  let h := j-l
  let Z := 2*h*(a-2*(l+j))+(d-a)*(2*j+a+d)
  let A := 160*M^2*h*P + 5*k*Z + 32*M^2*n
  let β := 5*k*j - 16*M^2*P
  have same : e = -1 → a = d := by
    intro he
    have eq := fixed he
    rw [ha, hd, div_left_inj' hm.ne'] at eq
    exact_mod_cast eq
  rw [ha, hd] at side
  obtain ⟨G, gap, poly, dvd⟩ := compactDyadic_57_gap
    (h := h) (Z := Z) (A := A) (β := β) (X := X) (n := n)
    step scale hr rfl same rfl rfl rfl hl hj su sv side
  have diff : v.2.1-u.2.1 = (h : ℚ)/M := by rw [hj, hl, ← sub_div, Int.cast_sub]
  refine ⟨dl, dj, h, j, Z, A, β, G, ?_, ?_, r57DataOffset hk hm scale hR hj bt,
    r57DataSmall scale small, r57DataCost hk hm diff quad motion, rfl, rfl, poly, dvd, gap⟩
  · rw [hl, hj] at lt
    exact sub_pos.mpr (by exact_mod_cast (div_lt_div_iff_of_pos_right hm).mp lt)
  · rw [show β-5*k*h = 5*k*l - 16*M^2*P by unfold β h; ring]
    exact r57DataOffset hk hm scale hR hl bs

end NumSpec.Edge
