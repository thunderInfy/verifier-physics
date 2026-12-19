namespace NumSpec.Edge

/-- Increase one slot from lo to hi, keeping the other two in order. -/
def placements (lo hi a b : ℚ) : List (Triple ℚ × Triple ℚ) :=
  [((lo, a, b), (hi, a, b)), ((a, lo, b), (a, hi, b)), ((a, b, lo), (a, b, hi))]

def candidate (s : Claim) (e : Triple ℚ × Triple ℚ) : Witness :=
  ⟨s.bound / m e.1 e.2, e.1, e.2⟩

/-- Stop at the first accepted edge, allowing repeated values in different slots. -/
def searchList (s : Claim) (levels : List ℚ) : Option Witness :=
  levels.findSome? fun lo =>
    levels.findSome? fun hi =>
      if lo < hi then
        levels.findSome? fun a =>
          levels.findSome? fun b =>
            (placements lo hi a b).findSome? fun e =>
              Option.guard (check s) (candidate s e)
      else none

theorem searchList_sound {s : Claim} {levels : List ℚ} {w : Witness}
    (h : searchList s levels = some w) : check s w = true := by
  unfold searchList at h
  obtain ⟨lo, _, h⟩ := List.exists_of_findSome?_eq_some h
  obtain ⟨hi, _, h⟩ := List.exists_of_findSome?_eq_some h
  obtain ⟨_, h⟩ := Option.ite_none_right_eq_some.mp h
  obtain ⟨a, _, h⟩ := List.exists_of_findSome?_eq_some h
  obtain ⟨b, _, h⟩ := List.exists_of_findSome?_eq_some h
  obtain ⟨e, _, h⟩ := List.exists_of_findSome?_eq_some h
  obtain ⟨rfl, accepted⟩ := Option.guard_eq_some_iff.mp h
  exact accepted

/-- Coverage concerns existence, since an earlier accepted edge may win. -/
theorem searchList_iff (s : Claim) (levels : List ℚ) :
    (∃ w, searchList s levels = some w) ↔
      ∃ lo ∈ levels, ∃ hi ∈ levels, lo < hi ∧
      ∃ a ∈ levels, ∃ b ∈ levels, ∃ e ∈ placements lo hi a b,
        check s (candidate s e) = true := by
  have step (p : Prop) [Decidable p] (r : Option Witness) :
      (if p then r else none).isSome ↔ p ∧ r.isSome := by
    split <;> simp [*]
  rw [← Option.isSome_iff_exists]
  simp only [searchList, List.findSome?_isSome_iff, step, Option.isSome_guard]

def levels (B : ℕ) : List ℚ :=
  (List.range B).map fun n => (Encodable.decode (α := ℚ) n).getD 0

def search (s : Claim) (B : ℕ) : Option Witness :=
  searchList s (levels B)

theorem search_sound {s : Claim} {B : ℕ} {w : Witness}
    (h : search s B = some w) : check s w = true :=
  searchList_sound h

private theorem mem_levels {q : ℚ} {B : ℕ} (h : Encodable.encode q < B) :
    q ∈ levels B := by
  exact List.mem_map.mpr ⟨Encodable.encode q, List.mem_range.mpr h, by simp⟩

private theorem slots {x y : Triple ℚ} (he : OneCoord x y) :
    ∃ lo hi a b, lo < hi ∧ (x, y) ∈ placements lo hi a b := by
  rcases x with ⟨i, j, k⟩
  rcases y with ⟨u, v, w⟩
  simp only [OneCoord] at he
  rcases he with ⟨h, rfl, rfl⟩ | ⟨rfl, h, rfl⟩ | ⟨rfl, rfl, h⟩
  · exact ⟨i, u, j, k, h, by simp [placements]⟩
  · exact ⟨j, v, i, k, h, by simp [placements]⟩
  · exact ⟨k, w, i, j, h, by simp [placements]⟩

theorem search_eventually (s : Claim) (hs : ¬ s.holds) :
    ∃ N, ∀ B ≥ N, ∃ w, search s B = some w := by
  obtain ⟨z, hz, he, _, hr⟩ := (edge_complete s).mp hs
  obtain ⟨lo, hi, a, b, hlt, hm⟩ := slots he
  refine ⟨max (max (Encodable.encode lo) (Encodable.encode hi))
    (max (Encodable.encode a) (Encodable.encode b)) + 1, ?_⟩
  intro B hB
  have h := Nat.lt_of_succ_le hB
  simp only [max_lt_iff] at h
  apply (searchList_iff s (levels B)).mpr
  refine ⟨lo, mem_levels h.1.1, hi, mem_levels h.1.2, hlt, a, mem_levels h.2.1,
    b, mem_levels h.2.2, (z.u, z.v), hm, ?_⟩
  simpa only [candidate, ← hr] using hz

theorem search_complete (s : Claim) :
    (¬ s.holds) ↔ ∃ B w, search s B = some w := by
  constructor
  · intro hs
    obtain ⟨N, hN⟩ := search_eventually s hs
    exact ⟨N, hN N le_rfl⟩
  · rintro ⟨B, w, h⟩
    exact sound s w (search_sound h)

example (s : Claim) : search s 0 = none := by rfl

example :
    let s : Claim := ⟨.scale (-1) .L, 1⟩
    (search s 4).any (check s) = true := by decide +kernel

example : (search ⟨.lit 0, 1⟩ 4).isNone = true := by decide +kernel

example : (searchList Paper.spec [-2/5, 2/5, 1/2]).any (check Paper.spec) = true := by
  decide +kernel

example :
    let s : Claim := ⟨.R, 1⟩
    (searchList s [1, 0]).any (check s) = true := by decide +kernel

example :
    (searchList ⟨.scale (-1) .L, 0⟩ [0, 1]).isNone = true ∧
    (searchList ⟨.scale (-1) .L, -1⟩ [0, 1]).isNone = true := by decide +kernel

end NumSpec.Edge
