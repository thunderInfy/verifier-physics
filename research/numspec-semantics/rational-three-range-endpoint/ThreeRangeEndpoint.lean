namespace NumSpec.Edge

-- Bound a speed times a jump before substituting either neighbor.
private theorem threeRangeEndG {b z B l h : ℚ} (pos : 0 < B)
    (center : B ≤ b ∧ b ≤ 11*B/10) (hz : |z| ≤ 11*B/10)
    (nl : 0 ≤ l) (jump : l ≤ b-z ∧ b-z ≤ h) :
    B*l ≤ threeG b z ∧ threeG b z ≤ 11*B/10*h := by
  have speed : B ≤ max |b| |z| ∧ max |b| |z| ≤ 11*B/10 := by
    rw [abs_of_pos (pos.trans_le center.1)]
    exact ⟨center.1.trans (le_max_left _ _), max_le center.2 hz⟩
  exact ⟨mul_le_mul speed.1 jump.1 nl (pos.le.trans speed.1),
    mul_le_mul speed.2 jump.2 (nl.trans jump.1) (by positivity)⟩

-- The sum is symmetric even though the square difference changes sign.
private theorem threeRangeEndSum {s f b B : ℚ} (pos : 0 < B)
    (center : B ≤ b ∧ b ≤ 11*B/10) (small : |s| ≤ B/10) (far : B ≤ -f ∧ -f ≤ 11*B/10) :
    (29*B^2/10 ≤ threeG b s + threeG b f ∧ threeG b s + threeG b f ≤ 374*B^2/100) ∧
    s^2 ≤ 121*B^2/100 ∧ f^2 ≤ 121*B^2/100 := by
  have sq (z : ℚ) (hz : |z| ≤ 11*B/10) : z^2 ≤ 121*B^2/100 := by
    have bound := pow_le_pow_left₀ (abs_nonneg z) hz 2
    rw [sq_abs] at bound
    exact bound.trans_eq (by ring)
  have hs : |s| ≤ 11*B/10 := by linarith only [small, pos]
  have hf : |f| ≤ 11*B/10 := by
    rw [abs_of_neg (by linarith only [far.1, pos] : f < 0)]
    exact far.2
  obtain ⟨sl, su⟩ := abs_le.mp small
  obtain ⟨ls, us⟩ := threeRangeEndG (l := 9*B/10) (h := 12*B/10) pos center hs
    (by positivity) (by constructor <;> linarith only [sl, su, center.1, center.2])
  obtain ⟨lf, uf⟩ := threeRangeEndG (l := 2*B) (h := 22*B/10) pos center hf
    (by positivity) (by constructor <;> linarith only [far.1, far.2, center.1, center.2])
  exact ⟨⟨by linarith only [ls, lf], by linarith only [us, uf]⟩, sq s hs, sq f hf⟩

theorem compactDyadic_three_range_endpoint {a b d B : ℚ} (hB : B = 2^106)
    (center : B ≤ b ∧ b ≤ 11*B/10)
    (side : (|a| ≤ B/10 ∧ B ≤ -d ∧ -d ≤ 11*B/10) ∨
            (|d| ≤ B/10 ∧ B ≤ -a ∧ -a ≤ 11*B/10)) :
    |H Paper.localFlux first428Step (a,b,d)| < B ∧
    |H Paper.localFlux first428Step (-d,-b,-a)| < B := by
  have pos : 0 < B := by
    rw [hB]
    positivity
  have bounds :
      (29*B^2/10 ≤ threeG b a + threeG b d ∧ threeG b a + threeG b d ≤ 374*B^2/100) ∧
      a^2 ≤ 121*B^2/100 ∧ d^2 ≤ 121*B^2/100 := by
    rcases side with ⟨s, f⟩ | ⟨s, f⟩
    · exact threeRangeEndSum pos center s f
    · obtain ⟨sum, hd, ha⟩ := threeRangeEndSum pos center s f
      rw [add_comm (threeG b a)]
      exact ⟨sum, ha, hd⟩
  obtain ⟨⟨lo, hi⟩, ha, hd⟩ := bounds
  let D := eval b d Paper.localFlux - eval a b Paper.localFlux
  have formula : D = (d^2-a^2)/4 + (threeG b a + threeG b d)/2 := by
    unfold D
    rw [local_eval, local_eval, g_flip a b]
    ring
  have dl : 459*B^2/400 ≤ D := by linarith only [formula, lo, ha, sq_nonneg d]
  have du : D ≤ 869*B^2/400 := by linarith only [formula, hi, hd, sq_nonneg a]
  have rate : 8*B*first428Step = 3 := by
    rw [hB]
    decide +kernel
  have scale : 8*B*first428Step*B = 3*B := by rw [rate]
  have step : 0 ≤ first428Step := by decide +kernel
  have cl : 1377*B/3200 ≤ first428Step*D := by
    linarith only [mul_le_mul_of_nonneg_left dl step, scale]
  have cu : first428Step*D ≤ 2607*B/3200 := by
    linarith only [mul_le_mul_of_nonneg_left du step, scale]
  have size : |H Paper.localFlux first428Step (a,b,d)| < B := by
    change |b - first428Step*D| < B
    exact abs_lt.mpr ⟨by linarith only [pos, center.1, cu], by linarith only [pos, center.2, cl]⟩
  refine ⟨size, ?_⟩
  have flip := highGeom_reflect first428Step (a,b,d)
  dsimp only at flip
  rw [flip, abs_neg]
  exact size

theorem compactDyadic_three_range_error {u : Triple ℚ}
    (hu : CompactDyadicStates u) (box : inBox first428Step (1/2) u)
    (size : |H Paper.localFlux first428Step u| < 2^106) :
    |HRounded 428 Paper.localFlux first428Step u -
      H Paper.localFlux first428Step u| ≤ 1/2^323 := by
  rw [(halfSplitEndpoint (r := first428Step) (Or.inl rfl) hu box).2]
  split
  · have bound := RN_abs_pow (p := 428) (k := 106) (by decide)
      (x := H Paper.localFlux first428Step u) (by exact_mod_cast size.le)
    exact bound.trans (by decide +kernel)
  · rw [crossRoundStable size, abs_sub_comm]
    exact (crossRoundError (w := 1/2^322) (by decide +kernel) _).trans (by decide +kernel)

end NumSpec.Edge
