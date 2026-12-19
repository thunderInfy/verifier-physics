namespace NumSpec.Edge

private def levelSteps (xs : List ℚ) : List (ℚ × ℚ) :=
  let ys := xs.mergeSort
  ys.zip ys.tail

private def levelBlock (f : Flux) (zs : List ℚ) (p : ℚ × ℚ) : List Witness :=
  if p.1 < p.2 then shortlist ⟨f, 1⟩ p.1 p.2 zs else []

/-- Least finite CFL cutoff and its endpoints. Rebuild the ratio for each proposed bound. -/
def levelOptimum (f : Flux) (xs : List ℚ) : Option (ℚ × Witness) :=
  let zs := xs.mergeSort (fun a b => |b| ≤ |a|)
  blockMin (cutoff f) (levelBlock f zs) (levelSteps xs)

private theorem holdsOn_iff_cutoffs (f : Flux) (xs : List ℚ) (c : ℚ) :
    HoldsOn ⟨f, c⟩ xs ↔ ∀ p ∈ levelSteps xs,
      ∀ w ∈ levelBlock f (xs.mergeSort (fun a b => |b| ≤ |a|)) p,
        ∀ t, cutoff f w = some t → c ≤ t := by
  rw [← searchQuadratic_none_iff]
  apply not_iff_not.mp
  rw [← ne_eq, Option.ne_none_iff_exists', ← Option.isSome_iff_exists]
  push Not
  simp only [searchQuadratic, levelSteps, List.findSome?_isSome_iff]
  refine exists_congr fun p => and_congr_right fun _ => ?_
  by_cases h : p.1 < p.2
  · rw [if_pos h, shortlist_rebind]
    simp only [levelBlock, if_pos h, List.findSome?_isSome_iff, Option.isSome_guard, List.mem_map]
    constructor
    · rintro ⟨_, ⟨w, hw, rfl⟩, hit⟩
      exact ⟨w, hw, (cutoff_iff f w c).mp hit⟩
    · rintro ⟨w, hw, hit⟩
      exact ⟨_, ⟨w, hw, rfl⟩, (cutoff_iff f w c).mpr hit⟩
  · simp [levelBlock, h]

private theorem levelBlock_levels {f : Flux} {xs : List ℚ} {p : ℚ × ℚ} {w : Witness}
    (hp : p ∈ levelSteps xs)
    (hw : w ∈ levelBlock f (xs.mergeSort (fun a b => |b| ≤ |a|)) p) :
    OnLevels xs w.u ∧ OnLevels xs w.v := by
  obtain ⟨hx, hy⟩ := List.of_mem_zip hp
  have hx' := List.mem_mergeSort.mp hx
  have hy' := List.mem_mergeSort.mp (List.mem_of_mem_tail hy)
  unfold levelBlock at hw
  split at hw
  · simp only [shortlist, List.mem_append, List.mem_map, List.mem_mergeSort] at hw
    rcases hw with (⟨a, ha, rfl⟩ | ⟨q, hq, rfl⟩) | ⟨b, hb, rfl⟩
    · exact ⟨⟨hx', ha, ha⟩, hy', ha, ha⟩
    · obtain ⟨ha, hb⟩ := bestPairs_mem hq
      simp only [List.mem_mergeSort] at ha hb
      exact ⟨⟨ha, hx', hb⟩, ha, hy', hb⟩
    · exact ⟨⟨hb, hb, hx'⟩, hb, hb, hy'⟩
  · simp at hw

theorem levelOptimum_none_iff (f : Flux) (xs : List ℚ) :
    levelOptimum f xs = none ↔ ∀ c : ℚ, HoldsOn ⟨f, c⟩ xs := by
  simp only [levelOptimum, blockMin_none_iff, holdsOn_iff_cutoffs]
  constructor
  · intro absent c p hp w hw t ht
    simp [absent p hp w hw] at ht
  · intro all p hp w hw
    cases ht : cutoff f w with
    | none => rfl
    | some t => exact absurd (all (t + 1) p hp w hw t ht) (by simp)

theorem levelOptimum_spec {f : Flux} {xs : List ℚ} {r : ℚ} {w : Witness}
    (h : levelOptimum f xs = some (r, w)) :
    0 ≤ r ∧ cutoff f w = some r ∧ OnLevels xs w.u ∧ OnLevels xs w.v ∧
    ∀ c : ℚ, (HoldsOn ⟨f, c⟩ xs ↔ c ≤ r) ∧
      (check ⟨f, c⟩ (candidate ⟨f, c⟩ (w.u, w.v)) = true ↔ r < c) := by
  unfold levelOptimum at h
  obtain ⟨⟨p, hp, hw⟩, hr, lower⟩ := blockMin_spec h
  obtain ⟨hu, hv⟩ := levelBlock_levels hp hw
  refine ⟨cutoff_nonneg hr, hr, hu, hv, fun c => ⟨?_, ?_⟩⟩
  · rw [holdsOn_iff_cutoffs]
    exact ⟨fun all => all p hp w hw r hr,
      fun hc q hq z hz t ht => hc.trans (lower q hq z hz t ht)⟩
  · simp [cutoff_iff, hr]

end NumSpec.Edge
