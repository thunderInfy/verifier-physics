namespace NumSpec.Edge

set_option exponentiation.threshold 323 in
theorem compactDyadic_405_positive {p : ℕ} (hp : 405 ≤ p)
    {u w : Triple ℚ} {r c : ℚ} {k M P h n e X A β j i m W : ℤ}
    (half : c ≤ 1/2) (kl : 3 ≤ k) (ku : k ≤ 53687091) (hr : r = (k : ℚ)/2^109)
    (ml : 1 ≤ M) (mu : M ≤ 2^24) (scale : M*P = 2^106) (mesh : 2^82 ∣ P)
    (side : e = -1 ∨ e = 1) (fixed : e = -1 → m = 0)
    (ph : 0 < h) (ip : 0 ≤ i) (mp : 0 ≤ m) (np : 0 ≤ n)
    (hb : β = 5*k*j-16*M^2*P) (bl : -30050*k*M ≤ β) (top : 4*β ≤ 89*M)
    (xl : |X| ≤ 6001*2^106) (xu : |X+n| ≤ 6001*2^106)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n)
    (rem : W = A*(h*P+e*n)+2*n*h*β+10*k*h^2*X)
    (cu : CompactDyadicStates u) (cw : CompactDyadicStates w)
    (bu : inBox r c u) (bw : inBox r c w)
    (hu : u = range423State e X ((j-h)*P) ((i-j+h)*P))
    (hw : w = range423State e (X+n) (j*P) ((i-j+h+m)*P))
    (su : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (sw : |w.1| ≤ w.2.1 ∧ |w.2.2| ≤ w.2.1)
    (tiny : |H Paper.localFlux r w - H Paper.localFlux r u| < 1/2^293)
    (weighted : (k : ℚ)*|H Paper.localFlux r w - H Paper.localFlux r u| < 15000/2^306)
    (bad : ¬ (H Paper.localFlux r w < H Paper.localFlux r u ↔
      HRounded p Paper.localFlux r w < HRounded p Paper.localFlux r u)) :
    ∃ G : ℤ, 2^323*(H Paper.localFlux r w - H Paper.localFlux r u) = (G : ℚ) ∧
      5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X ∧
      k ∣ G - 32*(M*P)^2*h*P ∧ |G| < 2^30 ∧ k*|G| < 15000*2^17 ∧
      P*(10*A-M^2*n)+100*k*h*X ≤ 0 ∧ h < 2010*M ∧ n < 2^46 ∧
      0 < n ∧ ¬ (2^13 ∣ X ∧ 2^13 ∣ n) ∧ 0 < h*P-e*n ∧
      (h*P-e*n)*W = h^2*(5*G)-n^2*(A+e*h*(2*β-5*k*h)) ∧
      (5 ∣ W-e*32*((M*n)*(M*n))) ∧
      (|W| < 2 → W = 0 ∧ 5 ∣ n ∧ n^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G) := by
  obtain ⟨G, value, gap, residue, small, weight⟩ :=
    compactDyadic_405_gap scale hr side fixed hb ha hu hw su sw tiny weighted
  have signed := compactDyadic_405_signed_cost kl ku ml mu scale side np bl xl xu gap small
  have pp : 0 < P :=
    pos_of_mul_pos_right (show 0 < M*P by rw [scale]; positivity) (by omega)
  have shift : 0 < 100*X+600200*2^106 := by
    linarith only [(abs_le.mp xl).1]
  have cost := compactDyadic_405_cost kl ph pp scale ha signed shift
  obtain ⟨hh, hn⟩ := compactDyadic_405_motion_bounds kl ku ml ph np ip mp top cost
  obtain ⟨pos, cancel, five, reduce, stationary⟩ :=
    compactDyadic_405_cancel kl ku ml mu scale mesh side ph hh np hn hb ha gap small rem
  obtain ⟨step, pr⟩ := compactDyadic_405_step kl ku hr
  obtain ⟨unaligned, motion⟩ :=
    compactDyadic_405_unaligned hp step pr half cu cw bu bw hu hw mesh bad
  exact ⟨G, value, gap, residue, small, weight, signed, hh, hn,
    motion np (fun hz => (stationary hz).2.2), unaligned, pos, cancel, five, reduce⟩

end NumSpec.Edge
