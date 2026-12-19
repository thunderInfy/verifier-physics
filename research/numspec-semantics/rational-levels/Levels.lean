namespace NumSpec.Edge

def OnLevels (xs : List ℚ) (u : Triple ℚ) : Prop :=
  u.1 ∈ xs ∧ u.2.1 ∈ xs ∧ u.2.2 ∈ xs

/-- The physical levels stay fixed as the positive real step ratio varies. -/
def HoldsOn (s : Claim) (xs : List ℚ) : Prop :=
  ∀ lam : ℝ, 0 < lam → ∀ u v : Triple ℚ,
    OnLevels xs u → OnLevels xs v →
    inBox lam (s.bound : ℝ) (toReal u) → inBox lam (s.bound : ℝ) (toReal v) →
    ordered (toReal u) (toReal v) →
    H s.flux lam (toReal u) ≤ H s.flux lam (toReal v)

open Filter

private theorem not_holdsOn_iff (s : Claim) (xs : List ℚ) :
    ¬ HoldsOn s xs ↔ ∃ w : Witness, OnLevels xs w.u ∧ OnLevels xs w.v ∧ check s w = true := by
  constructor
  · intro h
    unfold HoldsOn at h
    push Not at h
    obtain ⟨lam, hl, u, v, hu, hv, bu, bv, ho, hd⟩ := h
    -- Approach the ratio from below with both triples fixed, even on the box boundary.
    obtain ⟨r, _, hr, ht⟩ := Rat.denseRange_cast.exists_seq_strictMono_tendsto_of_lt
      Rat.cast_strictMono.monotone hl
    have hlim (w : Triple ℚ) :=
      tendsto_H s.flux ht (tendsto_const_nhds (x := toReal w))
    obtain ⟨n, drop⟩ := ((hlim v).eventually_lt (hlim u) hd).exists
    have hbox (w : Triple ℝ) (hw : inBox lam (s.bound : ℝ) w) :
        inBox (r n : ℝ) (s.bound : ℝ) w := by
      have step (x : ℝ) := mul_le_mul_of_nonneg_right (hr n).2.le (abs_nonneg x)
      exact ⟨(step _).trans hw.1, (step _).trans hw.2.1, (step _).trans hw.2.2⟩
    exact ⟨⟨r n, u, v⟩, hu, hv, (check_iff s _).mpr
      ⟨(hr n).1, hbox _ bu, hbox _ bv, ho, drop⟩⟩
  · rintro ⟨w, hu, hv, hw⟩ mono
    obtain ⟨hl, bu, bv, ho, hd⟩ := (check_iff s w).mp hw
    exact (not_lt_of_ge (mono _ hl _ _ hu hv bu bv ho)) hd

private theorem compress_levels (s : Claim) (w : Witness) {xs : List ℚ}
    (hu : OnLevels xs w.u) (hv : OnLevels xs w.v) :
    OnLevels xs (compress s w).u ∧ OnLevels xs (compress s w).v := by
  dsimp only [compress, leg]
  split
  · exact ⟨hu, hv.1, hu.2⟩
  · split
    · exact ⟨⟨hv.1, hu.2⟩, hv.1, hv.2.1, hu.2.2⟩
    · exact ⟨⟨hv.1, hv.2.1, hu.2.2⟩, hv⟩

private theorem placement_levels (xs : List ℚ) {lo hi a b : ℚ} {e : Triple ℚ × Triple ℚ}
    (he : e ∈ placements lo hi a b) :
    OnLevels xs e.1 ∧ OnLevels xs e.2 ↔ lo ∈ xs ∧ hi ∈ xs ∧ a ∈ xs ∧ b ∈ xs := by
  simp only [placements, List.mem_cons, List.not_mem_nil, or_false] at he
  rcases he with rfl | rfl | rfl <;> simp only [OnLevels] <;> tauto

theorem searchQuadratic_none_iff (s : Claim) (xs : List ℚ) :
    searchQuadratic s xs = none ↔ HoldsOn s xs := by
  apply not_iff_not.mp
  rw [← ne_eq, Option.ne_none_iff_exists', searchQuadratic_iff, searchList_iff, not_holdsOn_iff]
  constructor
  · rintro ⟨lo, hlo, hi, hhi, _, a, ha, b, hb, e, he, hc⟩
    obtain ⟨hu, hv⟩ := (placement_levels xs he).mpr ⟨hlo, hhi, ha, hb⟩
    exact ⟨candidate s e, hu, hv, hc⟩
  · rintro ⟨w, hu, hv, hw⟩
    obtain ⟨hz, he, _, _, hr⟩ := compress_spec s w hw
    obtain ⟨lo, hi, a, b, hlt, hp⟩ := slots he
    obtain ⟨hlo, hhi, ha, hb⟩ := (placement_levels xs hp).mp (compress_levels s w hu hv)
    refine ⟨lo, hlo, hi, hhi, hlt, a, ha, b, hb, _, hp, ?_⟩
    simpa only [candidate, ← hr] using hz

theorem paper_holdsOn_and_refuted :
    HoldsOn Paper.spec [-2/5, 2/5] ∧ ¬ Paper.spec.holds := by
  refine ⟨(searchQuadratic_none_iff _ _).mp ?_, Paper.refuted⟩
  simp only [searchQuadratic, List.mergeSort_eq_insertionSort (· ≤ ·)]
  rw [List.mergeSort_of_pairwise] <;> decide +kernel

end NumSpec.Edge
