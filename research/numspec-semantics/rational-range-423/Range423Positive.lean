namespace NumSpec.Edge

private theorem r423PositiveMesh {u : Triple ℚ} {e X z Y P : ℤ}
    (hu : u = range423State e X (z*P) (Y*P)) (dx : 2^79 ∣ X) (grid : 2^100 ∣ P) :
    ∀ x ∈ [u.1, u.2.1, u.2.2], ∃ Z : ℤ, x = (Z : ℚ)/2^106 ∧ 16 ∣ Z := by
  have small : 16 ∣ X := dvd_trans (by decide : (16 : ℤ) ∣ 2^79) dx
  have coarse : 16 ∣ P := dvd_trans (by decide : (16 : ℤ) ∣ 2^100) grid
  intro x hx
  rw [hu, range423State] at hx
  split at hx <;> simp only [List.mem_cons, List.not_mem_nil, or_false] at hx
  · rcases hx with rfl | rfl | rfl
    · exact ⟨X, rfl, small⟩
    · exact ⟨z*P, rfl, dvd_mul_of_dvd_right coarse z⟩
    · exact ⟨Y*P, rfl, dvd_mul_of_dvd_right coarse Y⟩
  · rcases hx with rfl | rfl | rfl
    · exact ⟨Y*P, rfl, dvd_mul_of_dvd_right coarse Y⟩
    · exact ⟨z*P, rfl, dvd_mul_of_dvd_right coarse z⟩
    · exact ⟨X, rfl, small⟩

theorem compactDyadic_423_positive {u w : Triple ℚ} {r c : ℚ} {k M P h n e X A β G j i m : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 204) (ml : 1 ≤ M) (mu : M ≤ 64)
    (scale : M*P = 2^106) (grid : 2^100 ∣ P)
    (side : e = -1 ∨ e = 1) (hp : 0 < h) (np : 0 ≤ n)
    (ip : 0 ≤ i) (mp : 0 ≤ m)
    (hb : β = 5*k*j-16*M^2*P) (bl : -125*k*M ≤ β) (top : β < 41*M)
    (xl : |X| ≤ 11*2^106) (xu : |X+n| ≤ 11*2^106)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (tiny : |G| ≤ 320)
    (hu : u = range423State e X ((j-h)*P) ((i-j+h)*P))
    (hw : w = range423State e (X+n) (j*P) ((i-j+h+m)*P))
    (hr : CompactDyadicStep r) (rp : 0 < r) (half : c ≤ 1/2)
    (cu : CompactDyadicStates u) (cw : CompactDyadicStates w)
    (bu : inBox r c u) (bw : inBox r c w)
    (bad : ¬ (H Paper.localFlux r w < H Paper.localFlux r u ↔
      HRounded 423 Paper.localFlux r w < HRounded 423 Paper.localFlux r u)) :
    0 < n ∧ 5 ∣ n ∧ A*(h*P+e*n)+2*n*h*β+10*k*h^2*X = 0 ∧
      n^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G := by
  have loose : |G| ≤ 2^24 := tiny.trans (by decide)
  have cost := compactDyadic_423_cost kl ku ml mu scale side hp np bl xl xu ha gap loose
  obtain ⟨cancel, square, five, zero⟩ :=
    compactDyadic_423_cancel kl ku ml mu scale grid side hp np ip mp hb top ha cost gap loose
  refine ⟨np.lt_of_ne ?_, five, cancel, square⟩
  intro hn
  have dx := (zero hn.symm).2
  rw [← hn, add_zero] at hw
  have exactU := compactDyadic_423_aligned le_rfl hr cu rp bu half (r423PositiveMesh hu dx grid)
  have exactW := compactDyadic_423_aligned le_rfl hr cw rp bw half (r423PositiveMesh hw dx grid)
  apply bad
  rw [exactU, exactW]

end NumSpec.Edge
