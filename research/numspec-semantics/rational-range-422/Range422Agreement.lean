namespace NumSpec.Edge

theorem compactDyadic_422_agree_iff {c : ℚ} :
    compactDyadicAgrees 422 c ↔ c < first428E + first428Step := by
  constructor
  · intro agree
    apply lt_of_not_ge
    intro high
    obtain ⟨w, hw, hit, miss⟩ :=
      compactDyadic_three_miss_range (p := 422) (by decide) le_rfl c high
    exact Bool.false_ne_true (miss.symm.trans ((agree w hw).trans hit))
  · intro hi w hw
    by_contra bad
    obtain ⟨k, u, v, y, Y, X, n, e, kl, ku, hr, cu, cv, bu, bv, low, lt, su, sv,
      yl, ym, yu, same, np, xl, xu, fields, diff⟩ := compactDyadic_422_normalize hi.le hw bad
    obtain ⟨M, P, h, j, i, m, β, mesh, ml, mu, scale, grid, side, fixed, hp, ip, mp,
      hb, bl, top, left, right, hu, hv, lo, cap, cfl, five⟩ :=
      compactDyadic_422_data hi kl ku hr rfl rfl cu cv bv low lt yl ym yu same xl xu fields
    have rp : 0 < w.lam := by
      have hk : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
      rw [hr]
      positivity
    have half : c ≤ 1/2 := hi.le.trans (by decide +kernel)
    exact diff (compactDyadic_422_reject kl ku hr mesh ml mu scale grid side fixed hp np ip mp
      hb bl top left right five hu hv hw.1 rp half cu cv bu bv lo lt cap cfl su sv)

theorem compactDyadic_422_through_range {p : ℕ} (hp : 422 ≤ p) {c : ℚ}
    (hi : c < first428E + first428Step) : compactDyadicAgrees p c := by
  rcases hp.eq_or_lt with rfl | high
  · exact compactDyadic_422_agree_iff.mpr hi
  · exact compactDyadic_423_through_range (Nat.succ_le_of_lt high) (hi.trans_le (by decide +kernel))

end NumSpec.Edge
