namespace NumSpec.Edge

/-- The three integer arguments after the sign are center and far offsets and
the small numerator. The center and far field are scaled by B inside the update. -/
private def threeRangeGapVal (S B e a c X : ℤ) : ℤ :=
  let z := B * (S + a)
  let Y := B * (c - S)
  32*B^2*z - 3*(e*(X^2-Y^2) + 2*z*(2*z-X-Y))

set_option exponentiation.threshold 323 in
private theorem threeRangeGapFace {u : Triple ℚ} {B e a c X : ℤ}
    (hb : B = 2^106) (hu : u.2.1 = (first428Lower : ℚ) + a)
    (speed : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (side : (e = -1 ∧ u.1 = (X : ℚ)/B ∧ u.2.2 = (c : ℚ) - first428Lower) ∨
      (e = 1 ∧ u.1 = (c : ℚ) - first428Lower ∧ u.2.2 = (X : ℚ)/B)) :
    2^323 * H Paper.localFlux first428Step u =
      (threeRangeGapVal first428Lower B e a c X : ℚ) := by
  have center := (abs_nonneg _).trans speed.1
  simp only [H, local_eval, threeG, abs_of_nonneg center, max_eq_left speed.2,
    max_eq_right speed.1, first428Step, threeRangeGapVal]
  rcases side with ⟨he, hl, hr⟩ | ⟨he, hl, hr⟩ <;>
    rw [hl, hr, hu, he, hb] <;> push_cast <;> ring

private theorem threeRangeGapPoly {S B e a b c d n X h m Q A : ℤ}
    (hs : 15*S = 16*B+11) (hh : h = b-a) (hm : m = d-c)
    (side : e = -1 ∨ e = 1) (fixed : e = -1 → m = 0)
    (hq : Q = h*B-e*n)
    (ha : A = 30*h*(c-2*(a+b))-110*h+15*m*(2*b+c+d)+32*n) :
    5*(threeRangeGapVal S B e b d (X+n) - threeRangeGapVal S B e a c X) =
      A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X := by
  have far : (e-1)*m = 0 := by
    rcases side with neg | pos
    · rw [fixed neg, mul_zero]
    · rw [pos, sub_self, zero_mul]
  have scale : 15*S-(16*B+11) = 0 := sub_eq_zero.mpr hs
  apply sub_eq_zero.mp
  calc
    _ = (15*S-(16*B+11))*(2*B*n-10*B^2*h) + (e-1)*m*(15*B^2*(c+d-2*S)) := by
      rw [ha, hq, hh, hm]
      unfold threeRangeGapVal
      ring
    _ = 0 := by rw [scale, far, zero_mul, zero_mul, add_zero]

/-- An even displacement gives residue zero modulo four. An odd one gives
an odd residue for either orientation. -/
private theorem threeRangeGapMod {B e b n X h Q A : ℤ}
    (hb : B = 2^106) (side : e = -1 ∨ e = 1) (hq : Q = h*B-e*n) :
    let J : ℤ := A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X
    J % 4 = 0 ∨ J % 2 = 1 ∧ n % 2 = 1 := by
  obtain ⟨r, hr⟩ : (4 : ℤ) ∣ B := by rw [hb]; decide +kernel
  let t := r*(A*B+2*n*(11+15*b)+30*h*X)-4*e*n*(n+2*X)
  have split : A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X = e*n*(n+2*X)+4*t := by
    unfold t
    rw [hq, hr]
    ring
  dsimp only
  rw [split]
  by_cases even : n % 2 = 0
  · left
    obtain ⟨k, hk⟩ := Int.dvd_of_emod_eq_zero even
    rw [Int.add_mul_emod_self_left, hk, show e*(2*k)*(2*k+2*X) = 4*(e*k*(k+X)) by ring,
      Int.mul_emod_right]
  · have odd : n % 2 = 1 := by omega
    have odd' : (n+2*X) % 2 = 1 := by omega
    have sign : e % 2 = 1 := by omega
    have four : 4*t % 2 = 0 := by omega
    refine Or.inr ⟨?_, odd⟩
    rw [Int.add_emod, four, Int.mul_emod, Int.mul_emod e n, sign, odd, odd']
    decide

section

variable {u v : Triple ℚ} {a b c d n X e h m B Q A : ℤ}
    (hb : B = 2^106) (hh : h = b-a) (hm : m = d-c) (hn : 0 ≤ n)
    (fixed : e = -1 → m = 0)
    (hq : Q = h*B-e*n)
    (ha : A = 30*h*(c-2*(a+b))-110*h+15*m*(2*b+c+d)+32*n)
    (hu : u.2.1 = (first428Lower : ℚ) + a) (hv : v.2.1 = (first428Lower : ℚ) + b)
    (su : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (sv : |v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1)
    (side :
      let x := (X : ℚ)/B
      let x' := ((X : ℚ)+n)/B
      let y := (c : ℚ) - first428Lower
      let y' := (d : ℚ) - first428Lower
      (e = -1 ∧ u.1 = x ∧ u.2.2 = y ∧ v.1 = x' ∧ v.2.2 = y') ∨
      (e = 1 ∧ u.1 = y ∧ u.2.2 = x ∧ v.1 = y' ∧ v.2.2 = x'))

include hb hh hm fixed hq ha hu hv su sv side

private theorem threeRangeGapInt :
    let Δ := H Paper.localFlux first428Step v - H Paper.localFlux first428Step u
    ∃ k : ℤ, 2^323*Δ = (k : ℚ) ∧
      5*k = A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X := by
  have hs : 15*(first428Lower : ℤ) = 16*B+11 := by rw [hb]; decide +kernel
  dsimp only at side ⊢
  refine ⟨_, ?_, threeRangeGapPoly hs hh hm (side.imp And.left And.left) fixed hq ha⟩
  rw [mul_sub, Int.cast_sub]
  congr 1
  · apply threeRangeGapFace hb hv sv
    rw [Int.cast_add]
    exact side.imp (fun t => ⟨t.1, t.2.2.2⟩) (fun t => ⟨t.1, t.2.2.2⟩)
  · apply threeRangeGapFace hb hu su
    exact side.imp (fun t => ⟨t.1, t.2.1, t.2.2.1⟩) (fun t => ⟨t.1, t.2.1, t.2.2.1⟩)

include hn

/-- Exact signed step-three gap with the center setting both speeds. -/
theorem compactDyadic_three_range_gap :
    let J : ℤ := A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X
    let Δ := H Paper.localFlux first428Step v - H Paper.localFlux first428Step u
    5*2^323*Δ = (J : ℚ) := by
  -- Keep the common motion hypothesis. Only the unit conclusion needs its sign.
  have _ := hn
  obtain ⟨k, gap, eq⟩ := threeRangeGapInt hb hh hm fixed hq ha hu hv su sv side
  dsimp only
  rw [mul_assoc, gap, ← eq, Int.cast_mul, Int.cast_ofNat]

/-- A strict drop of at most two units must be one unit with positive motion. -/
theorem compactDyadic_three_range_unit
    (drop :
      let Δ := H Paper.localFlux first428Step v - H Paper.localFlux first428Step u
      (-2 : ℚ)/2^323 ≤ Δ ∧ Δ < 0) :
    let J : ℤ := A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X
    J = -5 ∧ 0 < n := by
  obtain ⟨k, gap, eq⟩ := threeRangeGapInt hb hh hm fixed hq ha hu hv su sv side
  have pos : (0 : ℚ) < 2^323 := by decide +kernel
  have lo : -2 ≤ k := by
    have bound := (div_le_iff₀ pos).mp drop.1
    rw [mul_comm, gap] at bound
    exact_mod_cast bound
  have hi : k < 0 := by
    have bound := mul_neg_of_pos_of_neg pos drop.2
    rw [gap] at bound
    exact_mod_cast bound
  dsimp only at side ⊢
  have rem := threeRangeGapMod (A := A) (b := b) (X := X) hb (side.imp And.left And.left) hq
  dsimp only at rem
  omega

end

end NumSpec.Edge
