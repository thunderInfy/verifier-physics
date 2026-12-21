namespace NumSpec.Edge

theorem compactDyadic_422_reject {u v : Triple ℚ} {r c : ℚ} {k M P h n e X β j i m : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 409) (hr : r = (k : ℚ)/2^109)
    (mesh : M = range422Mesh k) (ml : 1 ≤ M) (mu : M ≤ 128)
    (scale : M*P = 2^106) (grid : 2^99 ∣ P)
    (side : e = -1 ∨ e = 1) (fixed : e = -1 → m = 0)
    (hp : 0 < h) (np : 0 ≤ n) (ip : 0 ≤ i) (mp : 0 ≤ m)
    (hb : β = 5*k*j-16*M^2*P) (bl : -125*k*M ≤ β) (top : β < 26*M)
    (xl : |X| ≤ 11*2^106) (xu : |X+n| ≤ 11*2^106)
    (small : n = 5 → |X| ≤ 10^32+5)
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
      HRounded 422 Paper.localFlux r v < HRounded 422 Paper.localFlux r u := by
  by_contra bad
  let A := -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n
  obtain ⟨G, _signed, gap, tiny⟩ := compactDyadic_422_gap (A := A) scale grid hr rp
    side fixed hb rfl hu hv cu cv lo lt cap cfl su sv xl xu bad
  obtain ⟨pos, five, zero, cancel⟩ := compactDyadic_422_positive kl ku ml mu scale grid
    side hp np ip mp hb bl top xl xu rfl gap tiny hu hv step rp half cu cv bu bv bad
  have low (hk : k ≤ 5) : M = 1 := by
    rw [mesh, range422Mesh, if_pos (by omega), range423Mesh, if_pos hk]
  have mid (hk : 6 ≤ k) (hk' : k ≤ 8) : M = 2 := by
    rw [mesh, range422Mesh, if_pos (by omega), range423Mesh, if_neg (by omega), if_pos (by omega)]
  exact compactDyadic_422_exclude kl ml scale low mid side hp pos five ip mp hb top small
    rfl zero cancel tiny

end NumSpec.Edge
