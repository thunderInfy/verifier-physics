namespace NumSpec.Edge

-- The caller guarantees a hit at start + fuel, so the endpoint needs no test.
private def scanPrefix (hit : ℕ → Bool) (start fuel : ℕ) : ℕ :=
  match fuel with
  | 0 => start
  | n + 1 => if hit start then start else scanPrefix hit (start + 1) n

private theorem scanPrefix_least (hit : ℕ → Bool) (start fuel : ℕ)
    (last : hit (start + fuel)) (lower : ∀ B, hit B → start ≤ B) :
    IsLeast {B | hit B = true} (scanPrefix hit start fuel) := by
  induction fuel generalizing start with
  | zero => exact ⟨last, fun {B} => lower B⟩
  | succ n ih =>
    rw [scanPrefix]
    split
    · exact ⟨by assumption, fun {B} => lower B⟩
    · rename_i miss
      apply ih (start + 1) (by rwa [Nat.add_right_comm, Nat.add_assoc])
      intro B hB
      exact Nat.succ_le_of_lt (lt_of_le_of_ne (lower B hB) (fun eq => miss (eq.symm ▸ hB)))

/-- Least decoded prefix with a checked local Rusanov refutation, if one exists. -/
def localLeast (c : ℚ) : Option ℕ :=
  if c ≤ 1/3 then none
  else some (scanPrefix (fun B => (searchQuadratic ⟨Paper.localFlux, c⟩ (levels B)).isSome)
    0 (localBudget (c - 1/3)))

theorem localLeast_none_iff (c : ℚ) : localLeast c = none ↔ c ≤ 1/3 := by
  simp [localLeast]

theorem searchQuadratic_local_none {c : ℚ} (hc : c ≤ 1/3) (B : ℕ) :
    searchQuadratic ⟨Paper.localFlux, c⟩ (levels B) = none := by
  apply (searchQuadratic_none_iff _ _).mpr
  exact fun lam hl u v _ _ => (local_holds_iff c).mpr hc lam hl (toReal u) (toReal v)

theorem localLeast_spec {c : ℚ} (hc : 1/3 < c) :
    ∃ N, localLeast c = some N ∧ N ≤ localBudget (c - 1/3) ∧
      ∀ B, (∃ w, searchQuadratic ⟨Paper.localFlux, c⟩ (levels B) = some w ∧
        check ⟨Paper.localFlux, c⟩ w = true) ↔ N ≤ B := by
  let s : Claim := ⟨Paper.localFlux, c⟩
  let hit := fun B => (searchQuadratic s (levels B)).isSome
  let bound := localBudget (c - 1/3)
  obtain ⟨w, hw, _⟩ := searchQuadratic_local_budget hc le_rfl
  have last : hit bound := Option.isSome_iff_exists.mpr ⟨w, hw⟩
  have least := scanPrefix_least hit 0 bound (by rwa [zero_add]) (fun B _ => Nat.zero_le B)
  refine ⟨scanPrefix hit 0 bound, if_neg hc.not_ge, least.2 last, ?_⟩
  intro B
  constructor
  · rintro ⟨z, hz, _⟩
    exact least.2 (Option.isSome_iff_exists.mpr ⟨z, hz⟩)
  · intro le
    have found : searchQuadratic s (levels B) ≠ none := by
      intro miss
      have safe := refineBound_restrict (levels_subset le) ((searchQuadratic_none_iff _ _).mp miss)
      exact Option.isSome_iff_ne_none.mp least.1 ((searchQuadratic_none_iff _ _).mpr safe)
    obtain ⟨z, hz⟩ := Option.ne_none_iff_exists'.mp found
    exact ⟨z, hz, searchQuadratic_sound hz⟩

theorem localLeast_half : localLeast (1/2) = some 12 := by
  obtain ⟨N, result, _, spec⟩ := localLeast_spec (show (1/3 : ℚ) < 1/2 by norm_num)
  have eq : N = 12 := le_antisymm
    ((spec 12).mp ((paper_first_prefix_iff 12).mpr le_rfl))
    ((paper_first_prefix_iff N).mp ((spec N).mpr le_rfl))
  exact eq ▸ result

end NumSpec.Edge
