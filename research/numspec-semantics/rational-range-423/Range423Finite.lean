namespace NumSpec.Edge

def range423Mesh (k : ℤ) : ℤ :=
  if k ≤ 5 then 1 else if k ≤ 10 then 2 else if k ≤ 20 then 4 else
  if k ≤ 41 then 8 else if k ≤ 83 then 16 else if k ≤ 166 then 32 else 64

def range423State (e X z Y : ℤ) : Triple ℚ :=
  if e = -1 then ((X : ℚ)/2^106, (z : ℚ)/2^106, (Y : ℚ)/2^106)
  else ((Y : ℚ)/2^106, (z : ℚ)/2^106, (X : ℚ)/2^106)

private def r423FiniteAll (lo hi : ℤ) (test : ℤ → Bool) : Bool :=
  (List.range (hi - lo + 1).toNat).all fun index => test (lo + (index : ℤ))

private def r423FiniteEndpoints (k e P j h n m i X T : ℤ) : Bool :=
  let u := range423State e X ((j-h)*P) ((i-j+h)*P)
  let w := range423State e (X+n) (j*P) ((i-j+h+m)*P)
  let r := (k : ℚ)/2^109
  decide (T < 0 ↔ HRounded 423 Paper.localFlux r w < HRounded 423 Paper.localFlux r u)

private def r423FiniteAtI (k e M P j β h n m i : ℤ) : Bool :=
  let A := -10*h*β + 10*k*h*(i+3*h) + 5*k*m*(2*h+2*i+m) + 32*M^2*n
  let T := A + e*h*(2*β-5*k*h)
  if n^2*|T| ≤ 1600*h^2 then
    let num := -A*(h*P+e*n) - 2*n*h*β
    let den := 10*k*h^2
    if den ∣ num then r423FiniteEndpoints k e P j h n m i (num / den) T else true
  else true

private def r423FiniteAtM (k e M P j β h n R m : ℤ) : Bool :=
  let L := R - 5*k*m*(2*h+m)
  r423FiniteAll 0 (L / (10*k*(h+m))) (r423FiniteAtI k e M P j β h n m)

private def r423FiniteAtV (k e M P j β h F v : ℤ) : Bool :=
  let n := 5*v
  let R := F - 32*M^2*n
  r423FiniteAll 0 (if e = -1 then 0 else R / (10*k*h)) (r423FiniteAtM k e M P j β h n R)

private def r423FiniteAtH (k e M P j β b d h : ℤ) : Bool :=
  let F := h*(b*β-d*h)
  r423FiniteAll 1 (F / (160*M^2)) (r423FiniteAtV k e M P j β h F)

private def r423FiniteAtJ (k e M P j : ℤ) : Bool :=
  let β := 5*k*j - 16*M*2^106
  let b := 10 - 2*e
  let d := (30 - 5*e)*k - 64
  r423FiniteAll 1 (b*β / d) (r423FiniteAtH k e M P j β b d)

/-- Enumerate the strict motion ranges at gap cap 320, including noncompact endpoints. -/
def range423Clear (k e : ℤ) : Bool :=
  let M := range423Mesh k
  let P := 2^106 / M
  let top := 41*M - 1
  r423FiniteAll (16*M*2^106 / (5*k) + 1) ((16*M*2^106 + top) / (5*k))
    (r423FiniteAtJ k e M P)

set_option maxHeartbeats 2000000 in
theorem compactDyadic_423_clear {k e : ℤ} (kl : 3 ≤ k) (ku : k ≤ 12)
    (side : e = -1 ∨ e = 1) : range423Clear k e = true := by
  have steps : k = 3 ∨ k = 4 ∨ k = 5 ∨ k = 6 ∨ k = 7 ∨ k = 8 ∨
      k = 9 ∨ k = 10 ∨ k = 11 ∨ k = 12 := by omega
  rcases steps with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
    rcases side with rfl | rfl <;> decide +kernel

end NumSpec.Edge
