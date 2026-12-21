namespace NumSpec.Edge

-- A multiple of four units of 2^(-323) wins both ties on the 428-bit grid.
private theorem pairedEndRound {B C w : ℚ} (hB : B = 2^106)
    (bounds : B/2 < C ∧ C < 4*B/5) (grid : ∃ n : ℤ, w * 2^321 = (n : ℚ))
    (err : |C - w| ≤ 1/2^323) : RN 428 C = w := by
  rw [hB] at bounds
  have lo : 2^105 < C := lt_of_le_of_lt (by decide +kernel) bounds.1
  have hi : |C| < 2^106 := by
    rw [abs_of_pos (lt_trans (by decide +kernel) lo)]
    exact bounds.2.trans (by decide +kernel)
  obtain ⟨n, hn⟩ := grid
  have index : w / (1/2^322) = ↑(2*n : ℤ) := by
    rw [one_div, div_inv_eq_mul, Int.cast_mul, Int.cast_ofNat, ← hn,
      show (2 : ℚ)^322 = 2^321 * 2 by decide +kernel, ← mul_assoc, mul_comm _ (2 : ℚ)]
  have pos : (0 : ℚ) < 1/2^322 := by decide +kernel
  have near : |C / (1/2^322) - ↑(2*n : ℤ)| ≤ 1/2 := by
    rw [← index, ← sub_div, abs_div, abs_of_pos pos, div_le_iff₀ pos]
    exact err.trans (by decide +kernel)
  have round : nearestEvenInt (C / (1/2^322)) = 2*n :=
    nearestEvenInt_eq _ _ (near.lt_or_eq.imp_right fun h => ⟨h, even_two_mul n⟩)
  rw [crossRoundBinade (lo.trans_le (le_abs_self C)) hi, crossRoundGrid, round, ← index,
    div_mul_cancel₀ _ pos.ne']

theorem compactDyadic_paired_endpoint {a b d x y B : ℚ}
    (hB : B = 2^106) (hu : CompactDyadicStates (a,b,d))
    (ib : ∃ i : ℤ, b = (i : ℚ)) (iy : ∃ j : ℤ, y = (j : ℚ))
    (center : 1066*B/1000 ≤ b ∧ b ≤ 1067*B/1000)
    (far : 1066*B/1000 ≤ -y ∧ -y ≤ 1067*B/1000)
    (small : |x| ≤ 3) (speed : |y| ≤ b)
    (side : (a = x ∧ d = y) ∨ (a = y ∧ d = x))
    (diff : RN 427 (evalRounded 427 b d Paper.localFlux - evalRounded 427 a b Paper.localFlux) =
      eval b d Paper.localFlux - eval a b Paper.localFlux)
    (diff' : RN 428 (evalRounded 428 b d Paper.localFlux - evalRounded 428 a b Paper.localFlux) =
      eval b d Paper.localFlux - eval a b Paper.localFlux) :
    HRounded 427 Paper.localFlux first428Step (a,b,d) =
    HRounded 428 Paper.localFlux first428Step (a,b,d) := by
  let C := first428Step * (eval b d Paper.localFlux - eval a b Paper.localFlux)
  let z := HRounded 427 Paper.localFlux first428Step (a,b,d)
  have endpoint := compactDyadic_three427_endpoint hB hu ib iy center far small speed side diff
  have err : |z - (b - C)| ≤ 1/2^323 := endpoint.1
  have big : 3 ≤ B/1024 := by rw [hB]; decide +kernel
  obtain ⟨e, he, form⟩ := three427EndFaces hB (small.trans (by linarith)) speed side
  have bounds : B/2 < C ∧ C < 4*B/5 :=
    three427EndBounds (by linarith) center far (small.trans big) he form
  have grid : ∃ n : ℤ, (b - z) * 2^321 = (n : ℚ) := by
    obtain ⟨i, hi⟩ := ib
    obtain ⟨n, hn⟩ : ∃ n : ℤ, z * 2^321 = (n : ℚ) := endpoint.2.1
    refine ⟨i*2^321-n, ?_⟩
    rw [sub_mul, hn, hi, Int.cast_sub, Int.cast_mul, Int.cast_pow, Int.cast_ofNat]
  have rounded : RN 428 C = b - z := by
    apply pairedEndRound hB bounds grid
    rwa [show C - (b - z) = z - (b - C) by ring]
  have size : DyadicBound 321 106 z := by
    refine ⟨?_, endpoint.2.1⟩
    have slack : (1 : ℚ)/2^323 ≤ B/10 := by rw [hB]; decide +kernel
    obtain ⟨lo, hi⟩ := abs_le.mp (err.trans slack)
    rw [← hB, abs_lt]
    constructor <;> linarith only [lo, hi, center.1, center.2, bounds.1, bounds.2, big]
  have fixed : RN 428 z = z := size.round (RN_fixed_scaled_int (by decide)) (by decide)
  conv_rhs => simp only [HRounded, diff']
  change z = RN 428 (b - RN 428 C)
  rw [rounded, sub_sub_cancel, fixed]

end NumSpec.Edge
