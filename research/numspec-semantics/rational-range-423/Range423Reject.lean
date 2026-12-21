namespace NumSpec.Edge

theorem compactDyadic_423_reject {u v : Triple ℚ} {r c : ℚ} {k M P h n e X β j i m : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 204) (hr : r = (k : ℚ)/2^109)
    (mesh : M = range423Mesh k) (ml : 1 ≤ M) (mu : M ≤ 64)
    (scale : M*P = 2^106) (grid : 2^100 ∣ P)
    (side : e = -1 ∨ e = 1) (fixed : e = -1 → m = 0)
    (hp : 0 < h) (np : 0 ≤ n) (ip : 0 ≤ i) (mp : 0 ≤ m)
    (hb : β = 5*k*j-16*M^2*P) (bl : -125*k*M ≤ β) (top : β < 41*M)
    (xl : |X| ≤ 11*2^106) (xu : |X+n| ≤ 11*2^106)
    (hu : u = range423State e X ((j-h)*P) ((i-j+h)*P))
    (hv : v = range423State e (X+n) (j*P) ((i-j+h+m)*P))
    (step : CompactDyadicStep r) (rp : 0 < r) (half : c ≤ 1/2)
    (cu : CompactDyadicStates u) (cv : CompactDyadicStates v)
    (bu : inBox r c u) (bv : inBox r c v)
    (lo : 352 < u.2.1) (lt : u.2.1 < v.2.1)
    (cap : v.2.1 ≤ 11/10*2^106) (cfl : r*v.2.1 ≤ 41/100)
    (su : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (sv : |v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1) :
    H Paper.localFlux r v < H Paper.localFlux r u ↔
      HRounded 423 Paper.localFlux r v < HRounded 423 Paper.localFlux r u := by
  by_contra bad
  let A := -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n
  obtain ⟨G, scaled, gap, tiny⟩ := compactDyadic_423_gap (A := A) scale grid hr rp side fixed
    hb rfl hu hv cu cv lo lt cap cfl su sv xl xu bad
  obtain ⟨pos, five, zero, square⟩ := compactDyadic_423_positive kl ku ml mu scale grid side
    hp np ip mp hb bl top xl xu rfl gap tiny hu hv step rp half cu cv bu bv bad
  have bounds := compactDyadic_423_caps (A := A) kl ml side hp pos five ip mp top.le rfl square tiny
  have sign : H Paper.localFlux r v < H Paper.localFlux r u ↔ G < 0 := by
    rw [← Int.cast_lt_zero (R := ℚ), ← scaled, ← mul_zero ((2 : ℚ)^323),
      mul_lt_mul_iff_right₀ (by positivity), sub_neg]
  apply bad
  refine sign.trans ?_
  rw [hu, hv, hr]
  exact compactDyadic_423_coverage (G := G) kl ml mesh scale side hp ip mp fixed hb top rfl
    zero bounds

end NumSpec.Edge
