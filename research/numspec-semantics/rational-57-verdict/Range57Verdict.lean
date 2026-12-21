namespace NumSpec.Edge

/-- Negating and reversing the states negates the rounded update throughout the box. -/
theorem compactDyadic_57_reflect {r : ℚ} {u : Triple ℚ}
    (hu : CompactDyadicStates u) (lo : 4/2^109 ≤ r) (box : inBox r (13/32) u) :
    HRounded 427 Paper.localFlux r (-u.2.2,-u.2.1,-u.1) =
      -HRounded 427 Paper.localFlux r u := by
  have form {z : Triple ℚ} (hz : CompactDyadicStates z) (bz : inBox r (13/32) z) :
      HRounded 427 Paper.localFlux r z =
        RN 427 (z.2.1 - RN 427 (z.2.1 - H Paper.localFlux r z)) := by
    simp only [H, sub_sub_cancel]
    exact (wideArith427Update hz lo bz).2
  have hv : CompactDyadicStates (-u.2.2,-u.2.1,-u.1) := by
    obtain ⟨hc, hd⟩ := hu
    simp [CompactDyadicStates, CompactStates, DyadicField] at hc hd ⊢
    exact ⟨⟨hc.2.2, hc.2.1, hc.1⟩, hd.2.2, hd.2.1, hd.1⟩
  have bv : inBox r (13/32) (-u.2.2,-u.2.1,-u.1) := by
    simp only [inBox, abs_neg]
    exact ⟨box.2.2, box.2.1, box.1⟩
  have neg (x y : ℚ) : -x - -y = -(x-y) := by ring
  rw [form hv bv, form hu box, highGeom_reflect]
  simp only [neg, (RN_roundLaw 427 (by decide)).1]

/-- On either localized side, the step and side determine a common rounding grid. -/
theorem compactDyadic_57_end {k e : ℤ} {a b d x y R r : ℚ}
    (step : k = 5 ∨ k = 7) (hr : r = (k : ℚ)/2^109) (hR : R = 16*2^106/(5*(k : ℚ)))
    (hu : CompactDyadicStates (a,b,d)) (box : inBox r (13/32) (a,b,d))
    (center : |b-R| ≤ 20000000) (far : |(-y)-R| ≤ 20000000)
    (small : |x| ≤ 2) (speed : |y| ≤ b)
    (mesh : ∃ i : ℤ, 2*b = (i : ℚ))
    (side : (e = -1 ∧ a = x ∧ d = y) ∨ (e = 1 ∧ a = y ∧ d = x)) :
    let h := H Paper.localFlux r (a,b,d)
    let z := HRounded 427 Paper.localFlux r (a,b,d)
    let w : ℚ := if k = 7 ∧ e = 1 then 1/2^323 else 1/2^322
    |z-h| ≤ 2/2^323 ∧ z = RN 427 (crossRoundGrid w h) := by
  have lo : 4/2^109 ≤ r := by
    rw [hr]
    rcases step with rfl | rfl <;> decide +kernel
  obtain ⟨ha, hb, hd⟩ := dyadic_state_bounds hu
  obtain ⟨right, left, diff⟩ := wideArith427Faces lo box le_rfl ha hb hd
  refine compactDyadic_57_round step (B := 2^106) rfl ?_ hR center far small speed mesh side ?_
  · rw [hr, show (8 : ℚ)*2^106 = 2^109 by decide +kernel]
  · simp only [right, left]
    exact diff.round (RN_fixed_scaled_int (p := 427) (by decide)) (by decide)

/-- A disagreement would force a gap of at most four units divisible by five or seven. -/
theorem compactDyadic_57_localized {k M P h n e j Z X A β G : ℤ} {x y a b w : ℚ}
    (step : (k = 5 ∧ M = 1) ∨ (k = 7 ∧ M = 2))
    (scale : M*P = 2^106) (side : e = -1 ∨ e = 1)
    (hp : 0 < h) (np : 0 ≤ n)
    (bot : |β-5*k*h| ≤ 5*M*3090000) (top : |β| ≤ 5*M*3090000)
    (small : |X| ≤ 2*(M*P))
    (cost : 319*k*n*M^2 ≤ 100*k*h*(5*3090000*M-3*k*h))
    (ha : A = 160*M^2*h*P + 5*k*Z + 32*M^2*n)
    (hb : β = 5*k*j - 16*M^2*P)
    (gap : 5*G = A*P^2+2*n*β*P-5*k*e*n^2+10*k*(h*P-e*n)*X)
    (update : k ∣ G - 32*(M*P)^2*h*P)
    (exactGap : 2^323*(y-x) = (G : ℚ))
    (left : |a-x| ≤ 2/2^323 ∧ a = RN 427 (crossRoundGrid w x))
    (right : |b-y| ≤ 2/2^323 ∧ b = RN 427 (crossRoundGrid w y)) :
    b < a ↔ y < x := by
  by_contra bad
  have near := threeLocGap left.1 right.1 bad
  have bound : |(G : ℚ)| ≤ 4 := by
    rw [← exactGap, abs_mul, abs_sub_comm y x]
    exact (mul_le_mul_of_nonneg_left near (abs_nonneg _)).trans (by decide +kernel)
  have tiny : |G| ≤ 4 := by exact_mod_cast bound
  let W := A*(h*P+e*n)+2*n*h*β+10*k*h^2*X
  have zero : W = 0 := compactDyadic_57_size step scale side rfl hp np bot top small cost
    gap (tiny.trans (by decide)) rfl
  have div := (compactDyadic_57_quotient step scale side ha hb rfl zero update).2
  have gz : G = 0 := by
    obtain ⟨lower, upper⟩ := abs_le.mp tiny
    rcases step with ⟨rfl, _⟩ | ⟨rfl, _⟩ <;> omega
  rw [gz, Int.cast_zero] at exactGap
  have eq : y = x := sub_eq_zero.mp ((mul_eq_zero.mp exactGap).resolve_left (by decide +kernel))
  exact bad (by simp only [right.2, left.2, eq, lt_self_iff_false])

end NumSpec.Edge
