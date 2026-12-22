-- Unrun Lean proposal. Append after Range405Least in the same joint source.
namespace NumSpec.Edge

/-- The largest magnitude either fits the 82-bit bound or lies on the coarser grid. -/
private theorem r405CellMax {u v : Triple ℚ}
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v) :
    let R := max (max |u.1| (max |u.2.1| |u.2.2|)) (max |v.1| (max |v.2.1| |v.2.2|))
    R < 2^82 ∨ DyadicBound 24 107 R := by
  let P := fun t : ℚ => t < 2^82 ∨ DyadicBound 24 107 t
  have combine {a b : ℚ} (ha : P a) (hb : P b) : P (max a b) := by
    rcases le_total a b with h | h
    · rwa [max_eq_right h]
    · rwa [max_eq_left h]
  have triple {z : Triple ℚ} (hz : CompactDyadicStates z) :
      P (max |z.1| (max |z.2.1| |z.2.2|)) := by
    have coord (x : ℚ) (mem : x ∈ [z.1, z.2.1, z.2.2]) : P |x| := by
      have num := (hz.1 x mem).1
      rcases lt_or_ge x.den (2^(24+1)) with den | den
      · have grid : DyadicBound 24 107 x :=
          DyadicBound.of_field (hz.2 x mem) (num.trans (by decide)) den
        exact Or.inr grid.absolute
      · have bound : x.num.natAbs < 2^82 * x.den :=
          num.trans_le (le_trans (by decide : 10^32 ≤ 2^82 * 2^(24+1))
            (Nat.mul_le_mul_left _ den))
        apply Or.inl
        rw [abs_fraction, div_lt_iff₀ (by exact_mod_cast x.den_pos)]
        exact_mod_cast bound
    exact combine (coord z.1 (by simp))
      (combine (coord z.2.1 (by simp)) (coord z.2.2 (by simp)))
  exact combine (triple hu) (triple hv)

/-- A discrepancy at the source guard forces the maximum product onto the grid. -/
private theorem r405CellMove {p : ℕ} (hp : 405 ≤ p) {c d : ℚ} (half : c ≤ 1/2)
    (same : ⌊2^133 * c⌋ = ⌊2^133 * d⌋) {w : Witness} (hw : CompactDyadicWitness w)
    (bad : checkRounded p ⟨Paper.localFlux,c⟩ w ≠ check ⟨Paper.localFlux,c⟩ w) :
    checkRounded p ⟨Paper.localFlux,d⟩ w ≠ check ⟨Paper.localFlux,d⟩ w := by
  rw [ne_eq, Bool.eq_iff_iff] at bad ⊢
  simp only [checkRounded, check, decide_eq_true_iff] at bad ⊢
  obtain ⟨pos, h⟩ := threeLocAnd bad
  obtain ⟨bu, h⟩ := threeLocAnd h
  obtain ⟨bv, h⟩ := threeLocAnd h
  obtain ⟨_, diff⟩ := threeLocAnd h
  let R := max (max |w.u.1| (max |w.u.2.1| |w.u.2.2|))
    (max |w.v.1| (max |w.v.2.1| |w.v.2.2|))
  have grid : DyadicBound 24 107 R := by
    rcases r405CellMax hw.2.1 hw.2.2 with small | large
    · simp only [max_lt_iff] at small
      have fixed {z : Triple ℚ} (hz : CompactDyadicStates z) (box : inBox w.lam c z)
          (sz : |z.1| < 2^82 ∧ |z.2.1| < 2^82 ∧ |z.2.2| < 2^82) :
          HRounded p Paper.localFlux w.lam z = H Paper.localFlux w.lam z := by
        obtain ⟨a, b, e⟩ := dyadic_state_bounds hz
        exact r405LocExact (b := 82) (j := 106) hp (by decide) hp hw.1 pos box half
          ⟨sz.1, a.2⟩ ⟨sz.2.1, b.2⟩ ⟨sz.2.2, e.2⟩
      exact (diff (by rw [fixed hw.2.1 bu small.1, fixed hw.2.2 bv small.2])).elim
    · exact large
  have boxes (t : ℚ) : w.lam * R ≤ t ↔ inBox w.lam t w.u ∧ inBox w.lam t w.v := by
    simp only [R, mul_max_of_nonneg _ _ pos.le, max_le_iff, inBox]
  obtain ⟨n, hn⟩ : ∃ n : ℤ, w.lam * R * 2^133 = (n : ℚ) :=
    ((dyadic_step_bound hw.1).mul grid).2
  rw [mul_comm _ ((2 : ℚ)^133)] at hn
  have move : w.lam * R ≤ c ↔ w.lam * R ≤ d := by
    have scale : (0 : ℚ) < 2^133 := by positivity
    rw [← mul_le_mul_iff_right₀ scale, hn, ← Int.le_floor, same, Int.le_floor, ← hn,
      mul_le_mul_iff_right₀ scale]
  obtain ⟨du, dv⟩ := (boxes d).mp (move.mp ((boxes c).mpr ⟨bu, bv⟩))
  rw [iff_of_true bu du, iff_of_true bv dv] at bad
  exact bad

theorem compactDyadic_agrees_grid133 {p : ℕ} (hp : 405 ≤ p) {c d : ℚ}
    (hc : c ≤ 1/2) (hd : d ≤ 1/2) (same : ⌊2^133 * c⌋ = ⌊2^133 * d⌋) :
    compactDyadicAgrees p c ↔ compactDyadicAgrees p d := by
  constructor
  · intro agree w hw
    by_contra bad
    exact r405CellMove hp hd same.symm hw bad (agree w hw)
  · intro agree w hw
    by_contra bad
    exact r405CellMove hp hc same hw bad (agree w hw)

/-- The full sets agree throughout the half-open cell starting at the 406-bit guard. -/
theorem compactDyadic_406_guard_sets {c : ℚ} (lo : spurious406Guard ≤ c)
    (hi : c < spurious406Guard + 1/2^133) :
    compactDyadicPrecisions c = compactDyadicPrecisions spurious406Guard ∧
    compactDyadicCutoffs c = compactDyadicCutoffs spurious406Guard := by
  have same : ⌊2^133 * c⌋ = ⌊2^133 * spurious406Guard⌋ := by
    have grid : (⌊2^133 * spurious406Guard⌋ : ℚ) = 2^133 * spurious406Guard := by
      decide +kernel
    have pos : (0 : ℚ) < 2^133 := by positivity
    rw [Int.floor_eq_iff, grid]
    refine ⟨mul_le_mul_of_nonneg_left lo pos.le, ?_⟩
    have upper := mul_lt_mul_of_pos_left hi pos
    rwa [mul_add, mul_div_cancel₀ _ pos.ne'] at upper
  have half : c ≤ 1/2 := hi.le.trans (by decide +kernel)
  have guard : earlySpuriousGuard ≤ spurious406Guard := by decide +kernel
  have agree (p : ℕ) (pos : 1 ≤ p) :
      compactDyadicAgrees p c ↔ compactDyadicAgrees p spurious406Guard := by
    constructor
    · intro h
      have hp := compactDyadic_spurious_lower pos (guard.trans lo) h
      exact (compactDyadic_agrees_grid133 hp half (lo.trans half) same).mp h
    · intro h
      have hp := compactDyadic_spurious_lower pos guard h
      exact (compactDyadic_agrees_grid133 hp half (lo.trans half) same).mpr h
  constructor
  · apply Set.ext
    intro p
    exact ⟨fun h => ⟨h.1, (agree p h.1).mp h.2⟩,
      fun h => ⟨h.1, (agree p h.1).mpr h.2⟩⟩
  · apply Set.ext
    intro b
    constructor
    · intro h
      exact ⟨h.1, fun p hp => (agree p (h.1.trans hp)).mp (h.2 p hp)⟩
    · intro h
      exact ⟨h.1, fun p hp => (agree p (h.1.trans hp)).mpr (h.2 p hp)⟩

/-- Choose the least uniform cutoff once at the left endpoint. -/
theorem compactDyadic_406_guard_minima :
    ∃ b : ℕ, 407 ≤ b ∧ b ≤ 422 ∧
      ∀ c : ℚ, spurious406Guard ≤ c → c < spurious406Guard + 1/2^133 →
        IsLeast (compactDyadicPrecisions c) 405 ∧ ¬ compactDyadicAgrees 406 c ∧
          IsLeast (compactDyadicCutoffs c) b := by
  obtain ⟨least, fail406, b, hb, lower, upper⟩ :=
    compactDyadic_405_minima (c := spurious406Guard) le_rfl (by decide +kernel)
  refine ⟨b, lower, upper, ?_⟩
  intro c lo hi
  obtain ⟨precisionEq, cutoffEq⟩ := compactDyadic_406_guard_sets lo hi
  rw [precisionEq, cutoffEq]
  refine ⟨least, ?_, hb⟩
  intro h
  have mem : 406 ∈ compactDyadicPrecisions c := ⟨by decide, h⟩
  rw [precisionEq] at mem
  exact fail406 mem.2

end NumSpec.Edge
