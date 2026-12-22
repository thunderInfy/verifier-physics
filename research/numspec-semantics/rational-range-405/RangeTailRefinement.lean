namespace Direct

theorem tail_corrected_of_common {p : ℕ} (pl : 405 ≤ p) (pu : p ≤ 421)
    {k d : Nat} {v h e m i j X A β G : Int}
    (hk : 3 ≤ k) (hv : 1 ≤ v) (hh : 1 ≤ h) (sign : e = -1 ∨ e = 1)
    (hm : 0 ≤ m) (neg : e = -1 → m = 0) (hi : 0 ≤ i)
    (dx : 2^d ∣ X) (dn : 2^d ∣ 5*v)
    (ok : Direct.tailCheck k = true) :
    let z := Int.ofNat k
    let M := mesh k
    let P := B/M
    let n := 5*v
    let r := z*v
    r ≤ 1024 →
    5*r*((30-5*e)*r-(if e < 0 then 112 else 50)) < z*G →
    β = 5*z*j-16*M*B →
    4*β ≤ 89*M →
    (p = 406 → 4*β < 89*M) →
    A = -10*h*β + 10*z*h*(i+3*h) + 5*z*m*(2*h+2*i+m) + 32*M^2*n →
    A*(h*P+e*n)+2*n*h*β+10*z*h^2*X = 0 →
    n^2*(A+e*h*(2*β-5*z*h)) = 5*h^2*G →
    319*M^2*n + 100*z*h*i + 50*z*m*(2*h+2*i+m) <
      h*(100*β+125*2^d*M*z-300*z*h) →
    G ≤ z*spread z e → ¬ z ∣ h*P →
    0 ≤ G + (tailErr p z e (X+n) - tailErr p z e X) := by
  intro z M P n r limit lower hb top strict ha zero gap cost bound motion
  have hz : 3 ≤ z := by
    change (3 : Int) ≤ (k : Int)
    omega
  have zp : 0 < z := by omega
  have high : v ≤ 1024 / z := by
    apply (Int.le_ediv_iff_mul_le zp).mpr
    rw [Int.mul_comm]
    exact limit
  have small : 3*v ≤ 1024 :=
    Int.le_trans (Int.mul_le_mul_of_nonneg_right hz (show 0 ≤ v by omega)) limit
  have vu : v ≤ 341 := by omega
  have hM : 0 ≤ M := by
    change 0 ≤ (2 : Int) ^ bitLength ((k-1)/5)
    exact Int.pow_nonneg (by decide)
  have mono := Int.mul_le_mul_of_nonneg_right
    (Int.mul_le_mul_of_nonneg_right
      (Int.mul_le_mul_of_nonneg_left (common_le_refined hv vu dx dn)
        (by decide : (0 : Int) ≤ 125)) hM) (Int.le_of_lt zp)
  have lifted := Int.lt_of_lt_of_le cost (Int.mul_le_mul_of_nonneg_left
    (Int.sub_le_sub_right (Int.add_le_add_left mono (100*β)) (300*z*h)) (show 0 ≤ h by omega))
  have allowed : side z v e = true := by
    unfold side
    apply decide_eq_true
    have upper := Int.mul_le_mul_of_nonneg_left bound (Int.le_of_lt zp)
    rw [← Int.mul_assoc] at upper
    exact Int.le_trans (Int.le_of_lt lower) upper
  have residue : (h*P) % z ≠ 0 := fun eq => motion (Int.dvd_iff_emod_eq_zero.mpr eq)
  exact tail_corrected_of_zero (k := k) (j := j) (X := X) (A := A) (β := β) (G := G)
    pl pu hk hv hh sign hm neg hi high ok hb top strict ha zero gap lifted bound allowed residue

end Direct
