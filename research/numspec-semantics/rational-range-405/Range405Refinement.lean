namespace Direct

theorem common_le_refined {v X : Int} {d : Nat} (vp : 1 ≤ v) (vu : v ≤ 341)
    (dx : 2^d ∣ X) (dn : 2^d ∣ 5*v) :
    2^d ≤ gcd (gcd v 512) X := by
  have ax : 2^d ∣ X.natAbs := (Int.ofNat_dvd_left (n := 2^d)).mp dx
  have an : 2^d ∣ (5*v).natAbs := (Int.ofNat_dvd_left (n := 2^d)).mp dn
  rw [Int.natAbs_mul] at an
  have cop : Nat.Coprime (2^d) 5 := Nat.Coprime.pow_left d (by decide)
  have av : 2^d ∣ v.natAbs := cop.dvd_of_dvd_mul_left an
  have vp' : 0 < v.natAbs := by omega
  have limit : 2^d ≤ 341 := Nat.le_trans (Nat.le_of_dvd vp' av) (by omega)
  have depth : d ≤ 8 := by
    by_cases small : d ≤ 8
    · exact small
    · have big : (512 : Nat) ≤ 2^d := Nat.pow_le_pow_of_le (a := 2) (n := 9) (m := d)
        (by decide) (by omega)
      omega
  have cap : 2^d ∣ (512 : Nat) := Nat.pow_dvd_pow 2 (m := d) (n := 9) (by omega)
  have common := Nat.dvd_gcd (Nat.dvd_gcd av cap) ax
  have pos := Nat.gcd_pos_of_pos_left X.natAbs (Nat.gcd_pos_of_pos_left 512 vp')
  exact Int.ofNat_le.mpr (Nat.le_of_dvd pos common)

theorem corrected_of_common {k d : Nat} {v h e m i j X A β G : Int}
    (hk : 3 ≤ k) (hv : 1 ≤ v) (hh : 1 ≤ h) (sign : e = -1 ∨ e = 1)
    (hm : 0 ≤ m) (neg : e = -1 → m = 0) (hi : 0 ≤ i)
    (dx : 2^d ∣ X) (dn : 2^d ∣ 5*v)
    (ok : check k true false = true) :
    let z := Int.ofNat k
    let M := mesh k
    let P := B/M
    let n := 5*v
    let r := z*v
    r ≤ 1024 →
    5*r*((30-5*e)*r-(if e < 0 then 112 else 50)) < z*G →
    β = 5*z*j-16*M*B →
    4*β ≤ 89*M →
    A = -10*h*β + 10*z*h*(i+3*h) + 5*z*m*(2*h+2*i+m) + 32*M^2*n →
    A*(h*P+e*n)+2*n*h*β+10*z*h^2*X = 0 →
    n^2*(A+e*h*(2*β-5*z*h)) = 5*h^2*G →
    319*M^2*n + 100*z*h*i + 50*z*m*(2*h+2*i+m) <
      h*(100*β+125*2^d*M*z-300*z*h) →
    G ≤ z*spread z e → ¬ z ∣ h*P →
    0 ≤ G + (err z e (X+n) - err z e X) := by
  intro z M P n r limit lower hb top ha zero gap cost bound motion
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
  exact corrected_of_zero (j := j) (X := X) (A := A) (β := β) (G := G)
    hk hv hh sign hm neg hi high ok hb top ha zero gap lifted bound allowed residue

end Direct
