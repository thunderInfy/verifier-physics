namespace Direct

theorem tail_corrected_of_zero {p : ℕ} (pl : 405 ≤ p) (pu : p ≤ 421)
    {k : Nat} {v h e m i j X A β G : Int}
    (hk : 3 ≤ k) (hv : 1 ≤ v) (hh : 1 ≤ h) (sign : e = -1 ∨ e = 1)
    (hm : 0 ≤ m) (neg : e = -1 → m = 0) (hi : 0 ≤ i)
    (high : v ≤ 1024 / Int.ofNat k) (ok : Direct.tailCheck k = true) :
    let z := Int.ofNat k
    let M := mesh k
    let P := B/M
    let n := 5*v
    let g := gcd (gcd v 512) X
    β = 5*z*j-16*M*B →
    4*β ≤ 89*M →
    (p = 406 → 4*β < 89*M) →
    A = -10*h*β + 10*z*h*(i+3*h) + 5*z*m*(2*h+2*i+m) + 32*M^2*n →
    A*(h*P+e*n)+2*n*h*β+10*z*h^2*X = 0 →
    n^2*(A+e*h*(2*β-5*z*h)) = 5*h^2*G →
    319*M^2*n + 100*z*h*i + 50*z*m*(2*h+2*i+m) <
      h*(100*β+125*g*M*z-300*z*h) →
    G ≤ z*spread z e →
    side z v e = true → (h*P) % z ≠ 0 →
    0 ≤ G + (tailErr p z e (X+n) - tailErr p z e X) := by
  intro z M P n g hb top strict ha zero gap cost bound allowed translation
  let t := jStart k-j
  let b := offset k
  have hz : 0 < z := by
    change (0 : Int) < (k : Int)
    omega
  have hM : 0 ≤ M := by
    change 0 ≤ (2 : Int) ^ bitLength ((k-1)/5)
    exact Int.pow_nonneg (by decide)
  obtain ⟨ht, shift⟩ := search_index hk hb top
  have step : β = b-5*z*t := shift
  have atJ : jStart k-t = j := sub_sub_cancel _ _
  obtain ⟨expA, expD⟩ := search_expansions (e := e) (v := v) (M := M)
    (m := m) (i := i) (h := h) step ha
  have row := quotient_of_zero (v := v) (H := h*P+e*n) (m := m) (i := i)
    (h := h) (X := X) step expA zero
  have budget := enumeration_cost (v := v) (X := X) (m := m) (i := i)
    (Int.le_of_lt hz) hM hh step cost
  let D := A+e*h*(2*β-5*z*h)
  obtain ⟨eq, radius⟩ := gap_and_radius (v := v) (z := z) (h := h) (e := e)
    (m := m) (i := i) (t := t) (D := D) (G := G) expD gap bound
  have keep : refine ⟨z,e,M,jStart k-t,h,v,i,m,X,D⟩ = true := by
    change decide (319*(5*v)*M*M + 100*z*h*i + 50*z*m*(2*h+2*i+m) <
      h*(100*(5*z*(jStart k-t)-16*M*B)+125*g*M*z-300*z*h)) = true
    apply decide_eq_true
    rw [atJ, ← hb, show 319*(5*v)*M*M = 319*M^2*n by unfold n; ring]
    exact cost
  have literalStrict : p = 406 → 4*(5*z*(jStart k-t)-16*M*B) < 89*M := by
    rw [atJ, ← hb]
    exact strict
  have result := tail_scaled_of_bounds (p := p) (k := k) (v := v) (h := h)
    (e := e) (m := m) (i := i) (t := t) (X := X) hk hv hh sign hm neg hi ht high ok pl pu
    allowed translation row budget radius (by
      have literal := keep
      unfold D at literal
      rw [expD] at literal
      exact literal) literalStrict
  let delta := tailErr p z e (X+n) - tailErr p z e X
  have scaledD : 0 ≤ 5*v*v*D + h*h*delta := by
    unfold D
    rw [expD]
    exact result
  have hp : 0 < h := by omega
  apply Int.le_of_mul_le_mul_left _ (Int.mul_pos hp hp)
  rw [Int.mul_zero, Int.mul_add, eq]
  exact scaledD

end Direct
