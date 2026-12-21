namespace Direct

open NumSpec.Edge

theorem corrected_of_original {k d : Nat} {M P v h e m i j X A β G : Int}
    (hk : 3 ≤ k) (hv : 1 ≤ v) (hh : 1 ≤ h) (sign : e = -1 ∨ e = 1)
    (hm : 0 ≤ m) (neg : e = -1 → m = 0) (hi : 0 ≤ i)
    (dx : 2^d ∣ X) (dn : 2^d ∣ 5*v)
    (mesh0 : M = range405Mesh k) (scale : M*P = 2^106) (grid0 : 2^82 ∣ P)
    (ok : check k true false = true) :
    let z := Int.ofNat k
    let n := 5*v
    let r := z*v
    r ≤ 1024 →
    5*r*((30-5*e)*r-(if e < 0 then 112 else 50)) < z*G →
    β = 5*z*j-16*M^2*P →
    4*β ≤ 89*M →
    A = -10*h*β + 10*z*h*(i+3*h) + 5*z*m*(2*h+2*i+m) + 32*M^2*n →
    A*(h*P+e*n)+2*n*h*β+10*z*h^2*X = 0 →
    n^2*(A+e*h*(2*β-5*z*h)) = 5*h^2*G →
    319*M^2*n + 100*z*h*i + 50*z*m*(2*h+2*i+m) <
      h*(100*β+125*2^d*M*z-300*z*h) →
    G ≤ z*spread z e → ¬ z ∣ h*P →
    0 ≤ G + (err z e (X+n) - err z e X) := by
  intro z n r limit lower hb top ha zero gap cost bound motion
  have hz : 0 ≤ z := Int.natCast_nonneg k
  have kv : z ≤ z*v := by
    simpa only [Int.mul_one] using Int.mul_le_mul_of_nonneg_left hv hz
  have ku : k ≤ 1024 := Int.ofNat_le.mp (Int.le_trans kv limit)
  let S := mesh k
  let Q := B/S
  obtain ⟨t, ht, sm, sq⟩ : ∃ t : Int, (t = 1 ∨ t = 2) ∧ S = t*M ∧ t*Q = P :=
    compactDyadic_405_search_mesh hk ku mesh0 scale grid0
  have ht1 : 1 ≤ t := by rcases ht with rfl | rfl <;> decide
  have tp : 0 < t := lt_of_lt_of_le (by decide : (0 : Int) < 1) ht1
  have hh' : 1 ≤ t*h := by
    apply Int.le_trans ht1
    simpa only [Int.mul_one] using Int.mul_le_mul_of_nonneg_left hh tp.le
  have neg' : e = -1 → t*m = 0 := by
    intro he
    rw [neg he, Int.mul_zero]
  have lifted := compactDyadic_405_transfer (k := z) (M := M) (P := P)
    (h := h) (n := n) (e := e) (X := X) (A := A) (β := β) (j := j)
    (i := i) (m := m) (G := G) (g := 2^d) (t := t) (S := S) (Q := Q)
    scale tp sm sq hb top ha zero gap cost
  dsimp only at lifted
  obtain ⟨stride, hb', top', ha', zero', gap', cost'⟩ := lifted
  have motion' : ¬ z ∣ t*h*Q := by
    rw [stride]
    exact motion
  exact corrected_of_common (k := k) (d := d) (v := v) (h := t*h) (e := e)
    (m := t*m) (i := t*i) (j := t*j) (X := X) (A := t^2*A) (β := t*β) (G := G)
    hk hv hh' sign (Int.mul_nonneg tp.le hm) neg' (Int.mul_nonneg tp.le hi)
    dx dn ok limit lower hb' top' ha' zero' gap' cost' bound motion'

end Direct

namespace Direct

open NumSpec.Edge

private theorem round_eq (u x : ℤ) : rn u x = range424Round u x := by
  simp only [rn, range424Round, Bool.or_eq_true, Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq]
  split <;> split <;> first | rfl | omega

theorem err_eq (k e x : ℤ) :
    err k e x = range424Error k e (range405Grid 405 k 1) (range405Grid 405 k (2+e))
      (range405Grid 405 k (6-e)) (range405Grid 405 k (k*(6-e))) x := by
  unfold err range424Error
  dsimp only
  rw [pow_two x, round_eq, round_eq, round_eq, round_eq]
  rfl

theorem corrected_of_low {d : ℕ} {k M P v h e m i j X A β G : ℤ}
    (hk : 3 ≤ k) (hv : 1 ≤ v) (hh : 1 ≤ h) (sign : e = -1 ∨ e = 1)
    (hm : 0 ≤ m) (neg : e = -1 → m = 0) (hi : 0 ≤ i)
    (dx : 2^d ∣ X) (dn : 2^d ∣ 5*v)
    (mesh0 : M = range405Mesh k) (scale : M*P = 2^106) (grid0 : 2^82 ∣ P)
    (pos : 0 < G) (limit : k*v ≤ 1024)
    (lower : 5*(k*v)*((30-5*e)*(k*v)-(if e < 0 then 112 else 50)) < k*G)
    (bound : G < k*(range405Grid 405 k 1 + range405Grid 405 k (2+e) + range405Grid 405 k (6-e)))
    (motion : ¬ k ∣ h*P)
    (hb : β = 5*k*j-16*M^2*P) (top : 4*β ≤ 89*M)
    (ha : A = -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*(5*v))
    (zero : A*(h*P+e*(5*v))+2*(5*v)*h*β+10*k*h^2*X = 0)
    (gap : (5*v)^2*(A+e*h*(2*β-5*k*h)) = 5*h^2*G)
    (cost : 319*M^2*(5*v) + 100*k*h*i + 50*k*m*(2*h+2*i+m) <
      h*(100*β+125*2^d*M*k-300*k*h))
    (ok : check k.toNat true false = true) :
    let a := range405Grid 405 k 1
    let f := range405Grid 405 k (2+e)
    let d0 := range405Grid 405 k (6-e)
    let w := range405Grid 405 k (k*(6-e))
    G < 0 ↔ G + (range424Error k e a f d0 w (X+5*v) - range424Error k e a f d0 w X) < 0 := by
  have kn : 0 ≤ k := le_trans (by decide : (0 : ℤ) ≤ 3) hk
  obtain ⟨l, rfl⟩ : ∃ l : ℕ, k = (l : ℤ) := ⟨k.toNat, (Int.toNat_of_nonneg kn).symm⟩
  have corr := corrected_of_original (k := l) (d := d) (M := M) (P := P) (v := v)
    (h := h) (e := e) (m := m) (i := i) (j := j) (X := X) (A := A) (β := β) (G := G)
    (Int.ofNat_le.mp hk) hv hh sign hm neg hi dx dn mesh0 scale grid0 ok
    limit lower hb top ha zero gap cost bound.le motion
  rw [err_eq, err_eq] at corr
  exact iff_of_false (not_lt_of_ge pos.le) (not_lt_of_ge corr)

end Direct
