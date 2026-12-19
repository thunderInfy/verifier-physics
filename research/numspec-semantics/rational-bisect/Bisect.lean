namespace NumSpec.Edge

-- At zero fuel the threshold invariant forces 1 without a probe.
private def bisectPrefix (hit : ℕ → Bool) (fuel : ℕ) : ℕ × List ℕ :=
  match fuel with
  | 0 => (1, [])
  | n + 1 =>
    if hit 1 then (1, [1]) else
      let (m, bs) := bisectPrefix (fun j => hit (2 * j)) n
      let probes := 1 :: bs.map (2 * ·)
      if m = 1 then (2, probes) else
        let b := 2 * m - 1
        (if hit b then b else 2 * m, probes ++ [b])

-- For odd N, doubling a probe below 2 * M alone would only give a bound of 2 * N.
private theorem bisectPrefix_spec (hit : ℕ → Bool) (fuel N k : ℕ)
    (pos : 0 < N) (cap : N ≤ fuel + 1) (size : N ≤ 2 ^ k)
    (threshold : ∀ B, hit B = true ↔ N ≤ B) :
    ∃ bs, bisectPrefix hit fuel = (N, bs) ∧ bs.length ≤ 2 * k + 1 ∧
      ∀ B ∈ bs, 0 < B ∧ B ≤ max 1 (2 * N - 2) := by
  induction fuel generalizing hit N k with
  | zero =>
    have : N = 1 := by omega
    exact ⟨[], by simp [bisectPrefix, this]⟩
  | succ n ih =>
    rw [bisectPrefix]
    split
    · rename_i h
      have : N = 1 := le_antisymm ((threshold 1).mp h) pos
      exact ⟨[1], by simp [this]⟩
    rename_i miss
    have lower := mt (threshold 1).mpr miss
    cases k with
    | zero =>
      simp only [pow_zero] at size
      contradiction
    | succ k =>
      rw [pow_succ] at size
      let M := (N + 1) / 2
      obtain ⟨bs, recEq, len, bounds⟩ := ih (fun j => hit (2 * j)) M k
        (by omega) (by omega) (by omega) (fun j => (threshold _).trans (by omega))
      rw [recEq]
      dsimp only
      let probes := 1 :: bs.map (2 * ·)
      have plen : probes.length ≤ 2 * k + 2 := by
        simp only [probes, List.length_cons, List.length_map]
        omega
      have pbounds : ∀ B ∈ probes, 0 < B ∧ B ≤ max 1 (2 * N - 2) := by
        intro B h
        rcases List.mem_cons.mp h with rfl | h
        · omega
        obtain ⟨j, hj, rfl⟩ := List.mem_map.mp h
        have := bounds j hj
        omega
      by_cases one : M = 1
      · have two : N = 2 := by omega
        exact ⟨probes, by rw [if_pos one, two], by omega, pbounds⟩
      let b := 2 * M - 1
      have answer : (if hit b then b else 2 * M) = N := by
        simp only [threshold]
        split <;> omega
      refine ⟨probes ++ [b], ?_, ?_, ?_⟩
      · rw [if_neg one, answer]
      · simp only [List.length_append, List.length_singleton]
        omega
      intro B h
      rcases List.mem_append.mp h with h | h
      · exact pbounds B h
      obtain rfl := List.mem_singleton.mp h
      omega

/-- Least successful local Rusanov prefix and all probed lengths in call order. -/
def localBisect (c : ℚ) : Option (ℕ × List ℕ) :=
  if c ≤ 1/3 then none
  else some (bisectPrefix (fun B => (searchQuadratic ⟨Paper.localFlux, c⟩ (levels B)).isSome)
    (localBudget (c - 1/3)))

theorem localBisect_bound {c : ℚ} {N k : ℕ} (least : localLeast c = some N)
    (size : N ≤ 2 ^ k) :
    ∃ bs, localBisect c = some (N, bs) ∧ bs.length ≤ 2 * k + 1 ∧
      ∀ B ∈ bs, 0 < B ∧ B < 2 * N := by
  have hc : 1/3 < c := lt_of_not_ge fun h => by
    rw [(localLeast_none_iff c).mpr h] at least
    contradiction
  obtain ⟨n, eq, cap, spec⟩ := localLeast_spec hc
  rw [least] at eq
  obtain rfl := Option.some.inj eq
  let hit := fun B => (searchQuadratic ⟨Paper.localFlux, c⟩ (levels B)).isSome
  have threshold (B) : hit B = true ↔ N ≤ B := by
    unfold hit
    rw [← spec B, Option.isSome_iff_exists]
    exact exists_congr fun w => ⟨fun h => ⟨h, searchQuadratic_sound h⟩, And.left⟩
  have pos : 0 < N := lt_of_not_ge fun h => by
    have := (threshold 0).mpr h
    simp [hit, levels, searchQuadratic] at this
  obtain ⟨bs, result, bounds⟩ := bisectPrefix_spec hit _ N k pos (Nat.le_succ_of_le cap)
    size threshold
  refine ⟨bs, ?_, bounds.1, ?_⟩
  · rw [localBisect, if_neg hc.not_ge]
    exact congrArg some result
  intro B h
  have := bounds.2 B h
  omega

theorem localBisect_fst (c : ℚ) : (localBisect c).map Prod.fst = localLeast c := by
  rcases le_or_gt c (1/3) with hc | hc
  · rw [localBisect, if_pos hc, (localLeast_none_iff c).mpr hc]
    rfl
  obtain ⟨N, least, _⟩ := localLeast_spec hc
  obtain ⟨bs, result, _⟩ := localBisect_bound least (Nat.lt_two_pow_self (n := N)).le
  rw [result, least]
  rfl

end NumSpec.Edge
