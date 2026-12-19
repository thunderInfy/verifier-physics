namespace NumSpec.Edge.Halving

variable {α : Type*}

/-- Follow the selected branch and carry the latest successful probe. -/
def runCached (probe : ℕ → Option α) : Plan → Option α → ℕ × List ℕ × Option α
  | .done n, cache => (n, [], cache)
  | .ask b next, cache =>
    let result := match probe b with
      | none => runCached probe (next false) cache
      | some w => runCached probe (next true) (some w)
    (result.1, b :: result.2.1, result.2.2)

def bisectCached (probe : ℕ → Option α) (lo hi : ℕ) : ℕ × List ℕ × Option α :=
  runCached probe (plan (hi - lo) lo hi) none

theorem runCached_projection (probe : ℕ → Option α) (p : Plan) (cache : Option α) :
    let result := runCached probe p cache
    (result.1, result.2.1) = run (fun B => (probe B).isSome) p := by
  induction p generalizing cache with
  | done => rfl
  | ask b next ih =>
    simp only [runCached, run]
    cases probe b with
    | none => exact congrArg (fun r => (r.1, b :: r.2)) (ih false cache)
    | some w => exact congrArg (fun r => (r.1, b :: r.2)) (ih true (some w))

/-- At the upper endpoint the search preserves the incoming cache. -/
theorem planCached_spec {probe : ℕ → Option α} {lo hi N fuel : ℕ} (cache : Option α)
    (lower : lo < N) (upper : N ≤ hi) (enough : hi - lo ≤ fuel)
    (threshold : ∀ B, (probe B).isSome = true ↔ N ≤ B) :
    ∃ bs, runCached probe (plan fuel lo hi) cache =
        (N, bs, if N = hi then cache else probe N) ∧
      (N ∈ bs ↔ N < hi) ∧ (N - 1 ∈ bs ↔ lo < N - 1) := by
  induction fuel generalizing lo hi cache with
  | zero => omega
  | succ fuel ih =>
    rw [plan]
    split
    · exact ⟨[], by simp [runCached, show hi = N by omega, show ¬ lo < N - 1 by omega]⟩
    · let mid := (lo + hi) / 2
      cases h : probe mid with
      | none =>
        have miss : ¬ N ≤ mid := by simp [← threshold, h]
        obtain ⟨bs, result, mem, prev⟩ :=
          ih (lo := mid) cache (by omega) upper (by omega)
        refine ⟨mid :: bs, ?_, ?_, ?_⟩
        · simp [runCached, mid, h, result]
        · rw [List.mem_cons, mem]
          omega
        · rw [List.mem_cons, prev]
          omega
      | some w =>
        have hit : N ≤ mid := (threshold mid).mp (by simp [h])
        obtain ⟨bs, result, mem, prev⟩ :=
          ih (some w) lower hit (by omega)
        refine ⟨mid :: bs, ?_, ?_, ?_⟩
        · have saved : (if N = mid then some w else probe N) = probe N := by
            split
            · rename_i eq
              rw [eq, h]
            · rfl
          simp [runCached, mid, h, result, saved, show N ≠ hi by omega]
        · rw [List.mem_cons, mem]
          omega
        · rw [List.mem_cons, prev]
          omega

theorem bisectCached_spec {probe : ℕ → Option α} {lo hi N : ℕ}
    (lower : lo < N) (upper : N ≤ hi)
    (threshold : ∀ B, (probe B).isSome = true ↔ N ≤ B) :
    ∃ bs, bisectCached probe lo hi = (N, bs, if N = hi then none else probe N) ∧
      bisect (fun B => (probe B).isSome) lo hi = (N, bs) ∧
      (N ∈ bs ↔ N < hi) ∧ (N - 1 ∈ bs ↔ lo < N - 1) := by
  obtain ⟨bs, result, mem, prev⟩ := planCached_spec none lower upper le_rfl threshold
  refine ⟨bs, result, ?_, mem, prev⟩
  have projection := runCached_projection probe (plan (hi - lo) lo hi) none
  rw [result] at projection
  exact projection.symm

end NumSpec.Edge.Halving
