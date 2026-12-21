namespace NumSpec.Edge

theorem compactDyadic_423_agree_iff {c : ℚ} :
    compactDyadicAgrees 423 c ↔ c < first428E + 2 * first428Step := by
  constructor
  · intro agree
    apply lt_of_not_ge
    intro high
    have step : 2 * first428Step = 6/2^109 := by decide +kernel
    rw [step] at high
    obtain ⟨w, hw, hit, miss⟩ := compactDyadic_three_miss_423 c high
    exact Bool.false_ne_true (miss.symm.trans ((agree w hw).trans hit))
  · intro hi w hw
    by_contra bad
    obtain ⟨k, u, v, y, Y, X, n, e, kl, ku, hr, cu, cv, bu, bv, low, lt, su, sv,
      yl, ym, yu, same, np, xl, xu, fields, diff⟩ := compactDyadic_423_normalize hi.le hw bad
    obtain ⟨M, P, h, j, i, m, β, mesh, ml, mu, scale, grid, side, fixed, hp, ip, mp,
      hb, bl, top, left, right, hu, hv, lo, cap, cfl⟩ :=
      compactDyadic_423_data hi kl ku hr rfl rfl cu cv bv low lt yl ym yu same xl xu fields
    have rp : 0 < w.lam := by
      have hk : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
      rw [hr]
      positivity
    have half : c ≤ 1/2 := hi.le.trans (by decide +kernel)
    exact diff (compactDyadic_423_reject kl ku hr mesh ml mu scale grid side fixed hp np ip mp
      hb bl top left right hu hv hw.1 rp half cu cv bu bv lo lt cap cfl su sv)

theorem compactDyadic_423_through_range {p : ℕ} (hp : 423 ≤ p) {c : ℚ}
    (hi : c < first428E + 2 * first428Step) : compactDyadicAgrees p c := by
  rcases hp.eq_or_lt with rfl | high
  · exact compactDyadic_423_agree_iff.mpr hi
  · exact compactDyadic_424_through_range (Nat.succ_le_of_lt high) (hi.trans_le (by decide +kernel))

theorem compactDyadic_423_range_iff {c : ℚ}
    (lo : first428E + first428Step ≤ c) (hi : c < first428E + 2 * first428Step)
    {p : ℕ} (hp : 1 ≤ p) : compactDyadicAgrees p c ↔ 423 ≤ p :=
  ⟨compactDyadic_three_lower hp lo, fun h => compactDyadic_423_through_range h hi⟩

theorem compactDyadic_423_range_least {c : ℚ}
    (lo : first428E + first428Step ≤ c) (hi : c < first428E + 2 * first428Step) :
    IsLeast (compactDyadicPrecisions c) 423 ∧ IsLeast (compactDyadicCutoffs c) 423 := by
  have least : IsLeast (compactDyadicPrecisions c) 423 :=
    ⟨⟨by decide, compactDyadic_423_agree_iff.mpr hi⟩,
      fun _ mem => compactDyadic_three_lower mem.1 lo mem.2⟩
  exact ⟨least, ⟨by decide, fun _ hp => compactDyadic_423_through_range hp hi⟩,
    fun p mem => least.2 ⟨mem.1, mem.2 p le_rfl⟩⟩

end NumSpec.Edge
