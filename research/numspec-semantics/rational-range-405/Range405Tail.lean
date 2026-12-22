namespace Direct

open NumSpec.Edge

-- Unrun proposal for the joint source after the visitor and budget lemmas.
def tailErr (p : ℕ) (k e x : ℤ) : ℤ :=
  range424Error k e (range405Grid p k 1) (range405Grid p k (2+e))
    (range405Grid p k (6-e)) (range405Grid p k (k*(6-e))) x

def tailScaled (p : ℕ) (r : Row) : ℤ :=
  5*r.v*r.v*r.D + r.h*r.h*(tailErr p r.k r.e (r.X+5*r.v) - tailErr p r.k r.e r.X)

def tailAt (r : Row) (p : ℕ) : Bool :=
  decide ((p = 406 ∧ 4*(5*r.k*r.j-16*r.M*B) = 89*r.M) ∨ 0 ≤ tailScaled p r)

-- through uses only skip and join. The outer search supplies the row once.
def tailAccept (r : Row) : Bool :=
  if refine r then through boolWalk 405 421 (fun q => tailAt r q.toNat) else true

def tailCheck (k : ℕ) : Bool := search (visitWalk tailAccept) k

theorem tailAccept_member {r : Row} {p : ℕ}
    (ok : tailAccept r = true) (keep : refine r = true)
    (pl : 405 ≤ p) (pu : p ≤ 421)
    (strict406 : p = 406 → 4*(5*r.k*r.j-16*r.M*B) < 89*r.M) :
    0 ≤ tailScaled p r := by
  unfold tailAccept at ok
  rw [if_pos keep] at ok
  have hp : tailAt r p = true :=
    through_member (x := Int.ofNat p) (lo := 405) (hi := 421)
      (f := fun q => tailAt r q.toNat) ok (Int.ofNat_le.mpr pl) (Int.ofNat_le.mpr pu)
  unfold tailAt at hp
  rcases of_decide_eq_true hp with ⟨at406, eq⟩ | nonneg
  · exact False.elim ((ne_of_lt (strict406 at406)) eq)
  · exact nonneg

theorem tail_scaled_of_bounds {k : Nat} {v h e m i t X : Int}
    (hk : 3 ≤ k) (hv : 1 ≤ v) (hh : 1 ≤ h) (sign : e = -1 ∨ e = 1)
    (hm : 0 ≤ m) (neg : e = -1 → m = 0) (hi : 0 ≤ i) (ht : 0 ≤ t)
    (high : v ≤ 1024 / Int.ofNat k) (ok : tailCheck k = true)
    {p : ℕ} (pl : 405 ≤ p) (pu : p ≤ 421) :
    let z := Int.ofNat k
    let M := mesh k
    let b := offset k
    let T := 20*b+25*gcd v 512*M*z
    let base := 319*v*M*M
    let motion := h*(B/M)
    let a := 6*z*h*h-2*h*b+32*M*M*v
    let H := motion+e*(5*v)
    let Y := -a*H-2*v*h*b
    let D0 := 5*a+e*h*(2*b-5*z*h)
    let R := h*h*z*spread z e-5*v*v*D0
    let s := z*m*(2*h+m)
    let I := 2*z*(h+m)
    let l := (h+m)*H
    let r : Row := ⟨z,e,M,jStart k-t,h,v,i,m,X,D0+5*(s+I*i)+(10-2*e)*5*z*h*t⟩
    side z v e = true → motion % z ≠ 0 →
    2*z*h*h*X = Y-s*H-2*z*l*i-2*z*h*(5*H-5*v)*t →
    base+10*s+10*I*i+100*z*h*t < h*(T-60*z*h) →
    25*v*v*(s+I*i+(10-2*e)*z*h*t) ≤ R →
    refine r = true →
    (p = 406 → 4*(5*r.k*r.j-16*r.M*B) < 89*r.M) → 0 ≤ tailScaled p r := by
  intro z M b T base motion a H Y D0 R s I l r allowed translation row cost radius keep strict406
  obtain ⟨guards, literal⟩ := retained_of_bounds (X := X) hk hv hh sign hm neg hi ht
    allowed translation row cost radius keep
  have pass : tailAccept (candidate k v h e m i t) = true :=
    visit_member (accept := tailAccept) (k := k) ok hv high guards
  rw [literal] at pass
  exact tailAccept_member pass keep pl pu strict406

end Direct
