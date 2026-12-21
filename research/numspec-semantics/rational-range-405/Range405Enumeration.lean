namespace Direct

-- Both floors use the integer order, including the top cell.
theorem search_index {k : Nat} {j β : Int} (hk : 3 ≤ k)
    (hb : β = 5*Int.ofNat k*j-16*mesh k*B) (top : 4*β ≤ 89*mesh k) :
    0 ≤ jStart k-j ∧ β = offset k-5*Int.ofNat k*(jStart k-j) := by
  have hz : 0 < Int.ofNat k := by
    change (0 : Int) < (k : Int)
    omega
  have inner : β ≤ 89*mesh k/4 := by
    apply (Int.le_ediv_iff_mul_le (by decide : (0 : Int) < 4)).mpr
    rw [Int.mul_comm]
    exact top
  have outer : j ≤ jStart k := by
    apply (Int.le_ediv_iff_mul_le (Int.mul_pos (by decide : (0 : Int) < 5) hz)).mpr
    calc
      j*(5*Int.ofNat k) = 16*mesh k*B+β := by rw [hb]; ring
      _ ≤ 16*mesh k*B+89*mesh k/4 := Int.add_le_add_left inner _
  refine ⟨sub_nonneg.mpr outer, ?_⟩
  rw [hb, offset]
  ring

theorem refined_gcd_le (v X : Int) : gcd (gcd v 512) X ≤ gcd v 512 := by
  have pos := Nat.gcd_pos_of_pos_right v.natAbs (by decide : 0 < (512 : Int).natAbs)
  exact Int.ofNat_le.mpr (Nat.le_of_dvd pos (Nat.gcd_dvd_left _ X.natAbs))

-- The two polynomial expansions share the mixed term in m and i.
theorem search_expansions {z M v h e m i t b β A : Int}
    (shift : β = b-5*z*t)
    (ha : A = -10*h*β + 10*z*h*(i+3*h) + 5*z*m*(2*h+2*i+m) + 32*M^2*(5*v)) :
    let a := 6*z*h*h-2*h*b+32*M*M*v
    let s := z*m*(2*h+m)
    let I := 2*z*(h+m)
    let D0 := 5*a+e*h*(2*b-5*z*h)
    A = 5*(a+s+I*i+10*z*h*t) ∧
    A+e*h*(2*β-5*z*h) = D0+5*(s+I*i)+(10-2*e)*5*z*h*t := by
  intro a s I D0
  have eq : A = 5*(a+s+I*i+10*z*h*t) := by
    rw [ha, shift]
    unfold a s I
    ring
  refine ⟨eq, ?_⟩
  rw [eq, shift]
  unfold D0
  ring

theorem quotient_of_zero {z v h H m i t a b β A X : Int}
    (shift : β = b-5*z*t)
    (ha : A = 5*(a+z*m*(2*h+m)+2*z*(h+m)*i+10*z*h*t))
    (zero : A*H+2*(5*v)*h*β+10*z*h^2*X = 0) :
    let Y := -a*H-2*v*h*b
    let l := (h+m)*H
    2*z*h*h*X = Y-z*m*(2*h+m)*H-2*z*l*i-2*z*h*(5*H-5*v)*t := by
  intro Y l
  let num := Y-z*m*(2*h+m)*H-2*z*l*i-2*z*h*(5*H-5*v)*t
  apply Int.eq_of_mul_eq_mul_left (by decide : (5 : Int) ≠ 0)
  calc
    5*(2*z*h*h*X) = 5*num + (A*H+2*(5*v)*h*β+10*z*h^2*X) := by
      rw [ha, shift]
      unfold num Y l
      ring
    _ = 5*num := by rw [zero, add_zero]

theorem enumeration_cost {z M v h m i t b β X : Int}
    (hz : 0 ≤ z) (hM : 0 ≤ M) (hh : 1 ≤ h) (shift : β = b-5*z*t)
    (cost : 319*M^2*(5*v) + 100*z*h*i + 50*z*m*(2*h+2*i+m) <
      h*(100*β+125*gcd (gcd v 512) X*M*z-300*z*h)) :
    let T := 20*b+25*gcd v 512*M*z
    let base := 319*v*M*M
    let s := z*m*(2*h+m)
    let I := 2*z*(h+m)
    base+10*s+10*I*i+100*z*h*t < h*(T-60*z*h) := by
  intro T base s I
  have mono := Int.mul_le_mul_of_nonneg_right
    (Int.mul_le_mul_of_nonneg_right
      (Int.mul_le_mul_of_nonneg_left (refined_gcd_le v X) (by decide : (0 : Int) ≤ 125)) hM) hz
  have weak := Int.lt_of_lt_of_le cost (Int.mul_le_mul_of_nonneg_left
    (Int.sub_le_sub_right (Int.add_le_add_left mono (100*β)) (300*z*h)) (show 0 ≤ h by omega))
  apply Int.lt_of_mul_lt_mul_left _ (by decide : (0 : Int) ≤ 5)
  calc
    5*(base+10*s+10*I*i+100*z*h*t) =
        (319*M^2*(5*v) + 100*z*h*i + 50*z*m*(2*h+2*i+m)) + 500*z*h*t := by
          unfold base s I
          ring
    _ < h*(100*β+125*gcd v 512*M*z-300*z*h) + 500*z*h*t :=
      Int.add_lt_add_right weak _
    _ = 5*(h*(T-60*z*h)) := by
      rw [shift]
      unfold T
      ring

theorem gap_and_radius {z v h e m i t D0 D G S : Int}
    (decomp : D = D0+5*(z*m*(2*h+m)+2*z*(h+m)*i)+(10-2*e)*5*z*h*t)
    (gap : (5*v)^2*D = 5*h^2*G) (bound : G ≤ z*S) :
    h*h*G = 5*v*v*D ∧
    25*v*v*(z*m*(2*h+m)+2*z*(h+m)*i+(10-2*e)*z*h*t) ≤ h*h*z*S-5*v*v*D0 := by
  have eq : h*h*G = 5*v*v*D := by
    apply Int.eq_of_mul_eq_mul_left (by decide : (5 : Int) ≠ 0)
    calc
      5*(h*h*G) = 5*h^2*G := by ring
      _ = (5*v)^2*D := gap.symm
      _ = 5*(5*v*v*D) := by ring
  refine ⟨eq, le_sub_iff_add_le.mpr ?_⟩
  calc
    25*v*v*(z*m*(2*h+m)+2*z*(h+m)*i+(10-2*e)*z*h*t) + 5*v*v*D0 = 5*v*v*D := by
      rw [decomp]
      ring
    _ = h*h*G := eq.symm
    _ ≤ h*h*(z*S) := Int.mul_le_mul_of_nonneg_left bound (mul_self_nonneg _)
    _ = h*h*z*S := by ring

theorem corrected_of_zero {k : Nat} {v h e m i j X A β G : Int}
    (hk : 3 ≤ k) (hv : 1 ≤ v) (hh : 1 ≤ h) (sign : e = -1 ∨ e = 1)
    (hm : 0 ≤ m) (neg : e = -1 → m = 0) (hi : 0 ≤ i)
    (high : v ≤ 1024 / Int.ofNat k) (ok : check k true false = true) :
    let z := Int.ofNat k
    let M := mesh k
    let P := B/M
    let n := 5*v
    let g := gcd (gcd v 512) X
    β = 5*z*j-16*M*B →
    4*β ≤ 89*M →
    A = -10*h*β + 10*z*h*(i+3*h) + 5*z*m*(2*h+2*i+m) + 32*M^2*n →
    A*(h*P+e*n)+2*n*h*β+10*z*h^2*X = 0 →
    n^2*(A+e*h*(2*β-5*z*h)) = 5*h^2*G →
    319*M^2*n + 100*z*h*i + 50*z*m*(2*h+2*i+m) <
      h*(100*β+125*g*M*z-300*z*h) →
    G ≤ z*spread z e →
    side z v e = true → (h*P) % z ≠ 0 →
    0 ≤ G + (err z e (X+n) - err z e X) := by
  intro z M P n g hb top ha zero gap cost bound allowed translation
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
  have result := scaled_of_bounds (t := t) (X := X) hk hv hh sign hm neg hi ht high ok
    allowed translation row budget radius (by
      have literal := keep
      unfold D at literal
      rw [expD] at literal
      exact literal)
  let delta := err z e (X+n) - err z e X
  have scaledD : 0 ≤ 5*v*v*D + h*h*delta := by
    unfold D
    rw [expD]
    exact result
  have hp : 0 < h := by omega
  apply Int.le_of_mul_le_mul_left _ (Int.mul_pos hp hp)
  rw [Int.mul_zero, Int.mul_add, eq]
  exact scaledD

end Direct
