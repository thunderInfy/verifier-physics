namespace NumSpec.Edge

set_option exponentiation.threshold 323 in
private theorem r405PairEndpoint {p : ℕ} (hp : 405 ≤ p)
    {u : Triple ℚ} {r R T y : ℚ} {k e z X t : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+89/(20*(k : ℚ)))
    (cu : CompactDyadicStates u) (hu : u = range423State e X z t)
    (hz : 2^82 ∣ z) (ht : 2^82 ∣ t)
    (low : T-6010 < u.2.1) (high : u.2.1 ≤ T)
    (center : 2^82 < u.2.1) (bound : u.2.1 ≤ 11/10*2^106) (top : r*u.2.1 ≤ 41/100)
    (yu : y < -T+9010) (small : |(X : ℚ)/2^106| ≤ 6001)
    (place : (e = -1 ∧ u.2.2 = y) ∨ (e = 1 ∧ u.1 = y))
    (speed : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1) :
    let a := range405Grid p k 1
    let f := range405Grid p k (2+e)
    let d := range405Grid p k (6-e)
    let w := range405Grid p k (k*(6-e))
    2^323 * (HRounded p Paper.localFlux r u - H Paper.localFlux r u) =
      (range424Error k e a f d w X : ℚ) := by
  have side : e = -1 ∨ e = 1 := place.imp And.left And.left
  obtain ⟨hs, hy, scale, pos, step, near, far, exactH, rounded⟩ :=
    compactDyadic_405_state hp kl hr hR hT cu hu speed place low high yu hz ht
  let s := u.2.1
  let x := (X : ℚ)/2^106
  let S := s^2+x^2
  let A := (RN p S+2*(e : ℚ)*s*(s-x))/4
  let D := (e : ℚ)*RN p A-((e : ℚ)*(s^2+y^2)-2*s*(s-y))/4
  let C := r*RN p D
  let O := s-RN p C
  obtain ⟨_, _, _, _, last⟩ := compactDyadic_405_stages (X := X) (x := x)
    (S := S) (A := A) (D := D) (C := C) (O := O) hp kl ku side hs rfl hy hr scale
    center bound near small far pos step top rfl rfl rfl rfl rfl
  obtain ⟨ha, hf, hd, hw, ho, _, _, _, ow⟩ := compactDyadic_405_widths p kl side
  have trace := compactDyadic_405_trace (k := k) (X := X) side hz ht ha hf hd hw ho.1 ow
  dsimp only
  rw [mul_sub, exactH, rounded, last, trace, mul_div_cancel₀ _ (by positivity),
    Int.cast_add, add_sub_cancel_left]

set_option exponentiation.threshold 323 in
theorem compactDyadic_405_pair {p : ℕ} (hp : 405 ≤ p) {u v : Triple ℚ}
    {r R T y Y : ℚ} {k X n e z Z t U G : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+89/(20*(k : ℚ)))
    (cu : CompactDyadicStates u) (cv : CompactDyadicStates v)
    (hu : u = range423State e X z t) (hv : v = range423State e (X+n) Z U)
    (hz : 2^82 ∣ z) (hZ : 2^82 ∣ Z) (ht : 2^82 ∣ t) (hU : 2^82 ∣ U)
    (low : T-6010 < u.2.1) (lt : u.2.1 < v.2.1) (high : v.2.1 ≤ T)
    (center : 2^82 < u.2.1) (bound : v.2.1 ≤ 11/10*2^106) (top : r*v.2.1 ≤ 41/100)
    (ym : y ≤ Y) (yu : Y < -T+9010)
    (xl : |(X : ℚ)/2^106| ≤ 6001) (xu : |((X : ℚ)+n)/2^106| ≤ 6001)
    (fields : (e = -1 ∧ u.2.2 = y ∧ v.2.2 = Y) ∨ (e = 1 ∧ u.1 = y ∧ v.1 = Y))
    (su : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (sv : |v.1| ≤ v.2.1 ∧ |v.2.2| ≤ v.2.1)
    (gap : 2^323*(H Paper.localFlux r v - H Paper.localFlux r u) = (G : ℚ))
    (bad : ¬ (H Paper.localFlux r v < H Paper.localFlux r u ↔
      HRounded p Paper.localFlux r v < HRounded p Paper.localFlux r u)) :
    let a := range405Grid p k 1
    let f := range405Grid p k (2+e)
    let d := range405Grid p k (6-e)
    let w := range405Grid p k (k*(6-e))
    ¬ (G < 0 ↔ G + (range424Error k e a f d w (X+n) - range424Error k e a f d w X) < 0) := by
  intro a f d w agree
  have pos : 0 < r := by
    have kp : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
    rw [hr]
    positivity
  have eu := r405PairEndpoint hp kl ku hr hR hT cu hu hz ht low (lt.le.trans high)
    center (lt.le.trans bound) ((mul_le_mul_of_nonneg_left lt.le pos.le).trans top)
    (ym.trans_lt yu) xl (fields.imp (fun h => ⟨h.1, h.2.1⟩) (fun h => ⟨h.1, h.2.1⟩)) su
  have ev := r405PairEndpoint hp kl ku hr hR hT cv hv hZ hU (low.trans lt) high
    (center.trans lt) bound top yu (by rw [Int.cast_add]; exact xu)
    (fields.imp (fun h => ⟨h.1, h.2.2⟩) (fun h => ⟨h.1, h.2.2⟩)) sv
  have roundedGap :
      2^323 * (HRounded p Paper.localFlux r v - HRounded p Paper.localFlux r u) =
        ((G + (range424Error k e a f d w (X+n) - range424Error k e a f d w X) : ℤ) : ℚ) := by
    rw [Int.cast_add, Int.cast_sub, ← gap, ← ev, ← eu]
    ring
  have strict {x y : ℚ} {g : ℤ} (h : 2^323 * (x-y) = (g : ℚ)) : x < y ↔ g < 0 := by
    have scale : (0 : ℚ) < 2^323 := by positivity
    rw [← sub_neg, ← mul_lt_mul_iff_right₀ scale, mul_zero, h, Int.cast_lt_zero]
  exact bad ((strict gap).trans (agree.trans (strict roundedGap).symm))

end NumSpec.Edge
