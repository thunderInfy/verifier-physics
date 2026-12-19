namespace NumSpec.Edge

private def firstStateCode (a : ℚ) : ℕ :=
  if a = 0 then 0 else Encodable.encode a

private theorem firstStateCode_lt_iff (a : ℚ) (B : ℕ) :
    firstStateCode a < B ↔ a ∈ levels B := by
  by_cases h : a = 0
  · subst a
    simp only [firstStateCode, if_true]
    constructor
    · intro hB
      exact List.mem_map.mpr ⟨0, List.mem_range.mpr hB, by decide +kernel⟩
    · intro ha
      obtain ⟨n, hn, _⟩ := List.mem_map.mp ha
      exact Nat.zero_lt_of_lt (List.mem_range.mp hn)
  · rw [firstStateCode, if_neg h, mem_levels_iff_encode_lt h]

private def tripleCode (u : Triple ℚ) : ℕ :=
  max (firstStateCode u.1) (max (firstStateCode u.2.1) (firstStateCode u.2.2))

/-- First prefix containing all six states, independent of the step ratio. -/
def witnessDepth (w : Witness) : ℕ :=
  max (tripleCode w.u) (tripleCode w.v) + 1

theorem witnessDepth_le_iff (w : Witness) (B : ℕ) :
    witnessDepth w ≤ B ↔ OnLevels (levels B) w.u ∧ OnLevels (levels B) w.v := by
  simp only [witnessDepth, Nat.succ_le_iff, tripleCode, max_lt_iff, firstStateCode_lt_iff,
    OnLevels]

/-- Only a valid witness at the claimed depth triggers the predecessor search. -/
def checkFirstPrefix (s : Claim) (N : ℕ) (w : Witness) : Bool :=
  check s w && (decide (witnessDepth w = N) && (searchQuadratic s (levels (N - 1))).isNone)

private theorem holdsOn_shorter_prefix {s : Claim} {B D : ℕ} (h : B ≤ D)
    (safe : HoldsOn s (levels D)) : HoldsOn s (levels B) := by
  have sub : levels B ⊆ levels D := List.map_subset _ (List.range_subset.mpr h)
  have lift {u : Triple ℚ} (hu : OnLevels (levels B) u) : OnLevels (levels D) u :=
    ⟨sub hu.1, sub hu.2.1, sub hu.2.2⟩
  exact fun lam hl u v hu hv => safe lam hl u v (lift hu) (lift hv)

theorem checkFirstPrefix_iff (s : Claim) (N : ℕ) (w : Witness) :
    checkFirstPrefix s N w = true ↔
      check s w = true ∧ OnLevels (levels N) w.u ∧ OnLevels (levels N) w.v ∧
      IsLeast {B | ¬ HoldsOn s (levels B)} N := by
  simp only [checkFirstPrefix, Bool.and_eq_true, decide_eq_true_eq, Option.isNone_iff_eq_none,
    searchQuadratic_none_iff]
  constructor
  · rintro ⟨ok, depth, safe⟩
    obtain ⟨hu, hv⟩ := (witnessDepth_le_iff w N).mp depth.le
    refine ⟨ok, hu, hv, (not_holdsOn_iff _ _).mpr ⟨w, hu, hv, ok⟩, ?_⟩
    intro B fail
    by_contra lt
    exact fail (holdsOn_shorter_prefix (by omega) safe)
  · rintro ⟨ok, hu, hv, least⟩
    have le := (witnessDepth_le_iff w N).mpr ⟨hu, hv⟩
    obtain ⟨du, dv⟩ := (witnessDepth_le_iff w (witnessDepth w)).mp le_rfl
    have ge : N ≤ witnessDepth w := least.2 ((not_holdsOn_iff _ _).mpr ⟨w, du, dv, ok⟩)
    refine ⟨ok, le.antisymm ge, ?_⟩
    by_contra fail
    have pred : N ≤ N - 1 := least.2 fail
    have pos : 0 < witnessDepth w := Nat.succ_pos _
    omega

theorem exists_checkFirstPrefix_iff (s : Claim) (N : ℕ) :
    (∃ w, checkFirstPrefix s N w = true) ↔ IsLeast {B | ¬ HoldsOn s (levels B)} N := by
  constructor
  · rintro ⟨w, h⟩
    exact ((checkFirstPrefix_iff s N w).mp h).2.2.2
  · intro least
    obtain ⟨w, hu, hv, ok⟩ := (not_holdsOn_iff s (levels N)).mp least.1
    exact ⟨w, (checkFirstPrefix_iff s N w).mpr ⟨ok, hu, hv, least⟩⟩

theorem searchQuadratic_onLevels {s : Claim} {xs : List ℚ} {w : Witness}
    (hit : searchQuadratic s xs = some w) : OnLevels xs w.u ∧ OnLevels xs w.v := by
  unfold searchQuadratic at hit
  obtain ⟨p, hp, hit⟩ := List.exists_of_findSome?_eq_some hit
  obtain ⟨_, hit⟩ := Option.ite_none_right_eq_some.mp hit
  obtain ⟨v, hv, hit⟩ := List.exists_of_findSome?_eq_some hit
  obtain ⟨rfl, _⟩ := Option.guard_eq_some_iff.mp hit
  obtain ⟨hx, hy⟩ := List.of_mem_zip hp
  have hx' := List.mem_mergeSort.mp hx
  have hy' := List.mem_mergeSort.mp (List.mem_of_mem_tail hy)
  simp only [shortlist, List.mem_append, List.mem_map, List.mem_mergeSort] at hv
  rcases hv with (⟨a, ha, rfl⟩ | ⟨q, hq, rfl⟩) | ⟨b, hb, rfl⟩
  · exact ⟨⟨hx', ha, ha⟩, hy', ha, ha⟩
  · obtain ⟨ha, hb⟩ := bestPairs_mem hq
    simp only [List.mem_mergeSort] at ha hb
    exact ⟨⟨ha, hx', hb⟩, ha, hy', hb⟩
  · exact ⟨⟨hb, hb, hx'⟩, hb, hb, hy'⟩

theorem searchQuadratic_checkFirstPrefix {s : Claim} {N : ℕ} {w : Witness}
    (least : IsLeast {B | ¬ HoldsOn s (levels B)} N)
    (hit : searchQuadratic s (levels N) = some w) : checkFirstPrefix s N w = true := by
  obtain ⟨hu, hv⟩ := searchQuadratic_onLevels hit
  exact (checkFirstPrefix_iff s N w).mpr ⟨searchQuadratic_sound hit, hu, hv, least⟩

end NumSpec.Edge
