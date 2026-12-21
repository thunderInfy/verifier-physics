namespace NumSpec.Edge

theorem compactDyadic_422_aligned {p : ℕ} (hp : 422 ≤ p) {r c : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u)
    (pos : 0 < r) (box : inBox r c u) (half : c ≤ 1/2)
    (mesh : ∀ x ∈ [u.1, u.2.1, u.2.2], ∃ X : ℤ, x = (X : ℚ)/2^106 ∧ 16 ∣ X) :
    HRounded p Paper.localFlux r u = H Paper.localFlux r u := by
  obtain ⟨a, b, d⟩ := dyadic_state_bounds hu
  have bound {x : ℚ} (h : DyadicBound 106 107 x) (mem : x ∈ [u.1, u.2.1, u.2.2]) :
      DyadicBound 102 107 x := by
    obtain ⟨_, hx, n, rfl⟩ := mesh x mem
    refine ⟨h.1, n, ?_⟩
    rw [hx, Int.cast_mul, Int.cast_ofNat]
    ring
  exact r424LocExact (j := 102) (b := 107) hp (by decide) (by omega) hr pos box half
    (bound a (by simp)) (bound b (by simp)) (bound d (by simp))

theorem compactDyadic_423_aligned {p : ℕ} (hp : 423 ≤ p) {r c : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u)
    (pos : 0 < r) (box : inBox r c u) (half : c ≤ 1/2)
    (mesh : ∀ x ∈ [u.1, u.2.1, u.2.2], ∃ X : ℤ, x = (X : ℚ)/2^106 ∧ 16 ∣ X) :
    HRounded p Paper.localFlux r u = H Paper.localFlux r u :=
  compactDyadic_422_aligned (by omega) hr hu pos box half mesh

end NumSpec.Edge
