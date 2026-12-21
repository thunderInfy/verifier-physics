namespace NumSpec.Edge

private theorem r405CapBounds {k : ℤ} {d : ℕ} {r T : ℚ}
    (kl : 3 ≤ k) (hr : r = (k : ℚ)/2^109)
    (hT : T = 16*2^106/(5*(k : ℚ))+89/(20*(k : ℚ)))
    (large : 40000000 ≤ k*(2^d)^2) :
    2/5 ≤ r*T ∧ r*T ≤ 41/100 ∧ 20*T ≤ 27*2^(82+2*d) := by
  have hk : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
  have scale : 20*(k : ℚ)*T = 64*2^106+89 := by
    rw [hT]
    field_simp
    ring
  rw [hr]
  refine ⟨by linarith only [scale], by linarith only [scale], ?_⟩
  have h : 40000000 ≤ (k : ℚ)*(2^d)^2 := by exact_mod_cast large
  apply le_of_mul_le_mul_left _ hk
  rw [pow_add, Nat.mul_comm 2 d, pow_mul]
  linarith only [scale, h]

theorem compactDyadic_405_cap {p d : ℕ} (hp : 405 ≤ p) (depth : d ≤ 12)
    {k : ℤ} {r T x X y Y : ℚ} {u v : Triple ℚ}
    (kl : 3 ≤ k) (hr : r = (k : ℚ)/2^109)
    (hT : T = 16*2^106/(5*(k : ℚ))+89/(20*(k : ℚ)))
    (step : CompactDyadicStep r) (pos : 0 < r)
    (low : 2^82 < u.2.1) (lt : u.2.1 < v.2.1) (top : v.2.1 ≤ T)
    (xl : |x| ≤ 6001) (xu : |X| ≤ 6001)
    (yl : -u.2.1 ≤ y) (ym : y ≤ Y) (yu : Y < -T+9010)
    (fields : (u.1 = x ∧ u.2.2 = y ∧ v.1 = X ∧ v.2.2 = Y) ∨
              (u.1 = y ∧ u.2.2 = x ∧ v.1 = Y ∧ v.2.2 = X))
    (gu : ∀ t ∈ [u.1, u.2.1, u.2.2], ∃ Z : ℤ, t = (Z : ℚ)/2^106 ∧ 2^d ∣ Z)
    (gv : ∀ t ∈ [v.1, v.2.1, v.2.2], ∃ Z : ℤ, t = (Z : ℚ)/2^106 ∧ 2^d ∣ Z)
    (bad : ¬ (H Paper.localFlux r v < H Paper.localFlux r u ↔
      HRounded p Paper.localFlux r v < HRounded p Paper.localFlux r u)) :
    k*(2^d)^2 < 40000000 := by
  by_contra! large
  obtain ⟨lower, upper, cap⟩ := r405CapBounds kl hr hT large
  have nonpos : Y ≤ 0 := by linarith only [low, lt, top, yu]
  have far : -v.2.1 ≤ Y := (neg_le_neg lt.le).trans (yl.trans ym)
  have eu : HRounded p Paper.localFlux r u = H Paper.localFlux r u := by
    refine compactDyadic_405_corner hp depth step pos lower upper cap low (lt.le.trans top) ?_ gu
    rcases fields with ⟨a, b, _, _⟩ | ⟨a, b, _, _⟩ <;> rw [a, b]
    · exact Or.inl ⟨xl, yl, ym.trans nonpos⟩
    · exact Or.inr ⟨yl, ym.trans nonpos, xl⟩
  have ev : HRounded p Paper.localFlux r v = H Paper.localFlux r v := by
    refine compactDyadic_405_corner hp depth step pos lower upper cap (low.trans lt) top ?_ gv
    rcases fields with ⟨_, _, a, b⟩ | ⟨_, _, a, b⟩ <;> rw [a, b]
    · exact Or.inl ⟨xu, far, nonpos⟩
    · exact Or.inr ⟨far, nonpos, xu⟩
  apply bad
  rw [eu, ev]

end NumSpec.Edge
