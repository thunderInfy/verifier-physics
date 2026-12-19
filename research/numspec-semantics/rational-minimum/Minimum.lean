namespace NumSpec.Edge

private def keepMin (cost : Witness → Option ℚ) (best : Option (ℚ × Witness))
    (z : Witness) : Option (ℚ × Witness) :=
  match cost z with
  | none => best
  | some t =>
    match best with
    | none => some (t, z)
    | some (r, _) => if t < r then some (t, z) else best

/-- Scan one block at a time, retaining the first witness of least finite cost. -/
def blockMin {α : Type} (cost : Witness → Option ℚ) (block : α → List Witness)
    (xs : List α) : Option (ℚ × Witness) :=
  xs.foldl (fun best a => (block a).foldl (keepMin cost) best) none

private def MinResult (cost : Witness → Option ℚ) (ws : List Witness) :
    Option (ℚ × Witness) → Prop
  | none => ∀ z ∈ ws, cost z = none
  | some (r, w) => w ∈ ws ∧ cost w = some r ∧ ∀ z ∈ ws, ∀ t, cost z = some t → r ≤ t

private theorem foldMin_result (cost : Witness → Option ℚ) (ws : List Witness) :
    MinResult cost ws (ws.foldl (keepMin cost) none) := by
  induction ws using List.reverseRecOn with
  | nil => simp [MinResult]
  | append_singleton ws z ih =>
    rw [List.foldl_append, List.foldl_cons, List.foldl_nil]
    cases h : ws.foldl (keepMin cost) none with
    | none =>
      rw [h, MinResult] at ih
      cases hz : cost z with
      | none =>
        simp only [keepMin, hz, MinResult, List.forall_mem_append, List.forall_mem_singleton]
        exact ⟨ih, trivial⟩
      | some t =>
        simp only [keepMin, hz, MinResult, List.forall_mem_append, List.forall_mem_singleton]
        refine ⟨by simp, trivial, ?_, by simp⟩
        intro w hw
        simp [ih w hw]
    | some p =>
      obtain ⟨r, w⟩ := p
      rw [h, MinResult] at ih
      obtain ⟨hw, hc, lower⟩ := ih
      cases hz : cost z with
      | none =>
        simp only [keepMin, hz, MinResult, List.forall_mem_append, List.forall_mem_singleton]
        exact ⟨by simp [hw], hc, lower, by simp⟩
      | some t =>
        by_cases ht : t < r
        · simp only [keepMin, hz, if_pos ht, MinResult, List.forall_mem_append,
            List.forall_mem_singleton]
          refine ⟨by simp, trivial, ?_, by simp⟩
          exact fun v hv u hu => ht.le.trans (lower v hv u hu)
        · simp only [keepMin, hz, if_neg ht, MinResult, List.forall_mem_append,
            List.forall_mem_singleton]
          exact ⟨by simp [hw], hc, lower, by simp [le_of_not_gt ht]⟩

-- Only the proof uses the concatenation of the generated blocks.
private theorem blockMin_result {α : Type} (cost : Witness → Option ℚ)
    (block : α → List Witness) (xs : List α) :
    MinResult cost (xs.flatMap block) (blockMin cost block xs) := by
  rw [blockMin, ← List.foldl_flatMap]
  exact foldMin_result cost _

theorem blockMin_none_iff {α : Type} (cost : Witness → Option ℚ) (block : α → List Witness)
    (xs : List α) :
    blockMin cost block xs = none ↔ ∀ a ∈ xs, ∀ w ∈ block a, cost w = none := by
  have result := blockMin_result cost block xs
  rw [← List.forall_mem_flatMap]
  constructor
  · intro h
    rw [h] at result
    exact result
  · intro absent
    cases h : blockMin cost block xs with
    | none => rfl
    | some p =>
      obtain ⟨r, w⟩ := p
      rw [h, MinResult] at result
      exact absurd (result.2.1.symm.trans (absent w result.1)) (by simp)

theorem blockMin_spec {α : Type} {cost : Witness → Option ℚ} {block : α → List Witness}
    {xs : List α} {r : ℚ} {w : Witness} (h : blockMin cost block xs = some (r, w)) :
    (∃ a ∈ xs, w ∈ block a) ∧ cost w = some r ∧
    ∀ a ∈ xs, ∀ z ∈ block a, ∀ t, cost z = some t → r ≤ t := by
  have result := blockMin_result cost block xs
  rw [h, MinResult, List.mem_flatMap, List.forall_mem_flatMap] at result
  exact result

example (cost : Witness → Option ℚ) : blockMin cost id [[], []] = none := rfl

example (w z : Witness) : blockMin (fun _ => none) id [[w], [], [z]] = none := rfl

-- A strict improvement survives an absent cost and a tie in a later block.
example :
    let sample (r marker : ℚ) : Witness := ⟨r, (marker, 0, 0), (0, 0, 0)⟩
    let best := blockMin (fun w => if w.lam = 0 then none else some w.lam) id
      [[sample 2 1, sample (1/2) 2], [], [sample 0 3, sample (1/2) 4]]
    best.map (fun p => (p.1, p.2.u.1)) = some (1/2, 2) := by
  decide +kernel

end NumSpec.Edge
