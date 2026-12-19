namespace NumSpec.Edge

/-- Bisect the certified square bracket and record the prefix lengths in query order. -/
def localDirect (c : ℚ) : Option (ℕ × List ℕ) :=
  if c ≤ 1/3 then none
  else
    let r := localBracketIndex c
    let hit := fun B => (searchQuadratic ⟨Paper.localFlux, c⟩ (levels B)).isSome
    some (Halving.bisect hit ((2 * r) ^ 2) ((2 * r + 4) ^ 2))

theorem localDirect_bound {c : ℚ} {N k : ℕ} (least : localLeast c = some N)
    (size : 16 * (localBracketIndex c + 1) ≤ 2 ^ k) :
    let r := localBracketIndex c
    ∃ bs, localDirect c = some (N, bs) ∧ bs.length ≤ k ∧ bs.Nodup ∧
      ∀ B ∈ bs, (2 * r) ^ 2 < B ∧ B < (2 * r + 4) ^ 2 := by
  intro r
  have hc : 1/3 < c := lt_of_not_ge fun h => by
    rw [(localLeast_none_iff c).mpr h] at least
    contradiction
  obtain ⟨n, hn, lower, upper⟩ := localLeast_bracket hc
  obtain ⟨m, hm, _, spec⟩ := localLeast_spec hc
  rw [least, Option.some.injEq] at hn hm
  subst n m
  let hit := fun B => (searchQuadratic ⟨Paper.localFlux, c⟩ (levels B)).isSome
  have threshold (B) : hit B = true ↔ N ≤ B := by
    unfold hit
    rw [← spec B, Option.isSome_iff_exists]
    exact exists_congr fun w => ⟨fun h => ⟨h, searchQuadratic_sound h⟩, And.left⟩
  have width : (2 * r + 4) ^ 2 - (2 * r) ^ 2 ≤ 2 ^ k := by
    rw [localBracket_width, Nat.add_sub_cancel_left]
    exact size
  obtain ⟨bs, result, nodup, inside⟩ := Halving.plan_trace lower upper le_rfl threshold
  refine ⟨bs, ?_, ?_, nodup, inside⟩
  · rw [localDirect, if_neg hc.not_ge]
    exact congrArg some result
  · change (N, bs).2.length ≤ k
    rw [← result]
    exact (Halving.plan_bounds width).length_le hit

theorem localDirect_fst (c : ℚ) : (localDirect c).map Prod.fst = localLeast c := by
  rcases le_or_gt c (1/3) with hc | hc
  · rw [localDirect, if_pos hc, (localLeast_none_iff c).mpr hc]
    rfl
  obtain ⟨N, least, _⟩ := localLeast_bracket hc
  have size := Nat.lt_two_pow_self (n := 16 * (localBracketIndex c + 1))
  obtain ⟨bs, result, _⟩ := localDirect_bound least size.le
  rw [result, least]
  rfl

theorem localDirect_fst_eq_localBisect (c : ℚ) :
    (localDirect c).map Prod.fst = (localBisect c).map Prod.fst := by
  rw [localDirect_fst, localBisect_fst]

/-- The plan must handle every threshold in the bracket using Boolean answers alone. -/
theorem localBracket_exists_plan_iff (r k : ℕ) :
    (∃ p, Halving.Bounds k p ∧ ∀ N, (2 * r) ^ 2 < N → N ≤ (2 * r + 4) ^ 2 →
      (Halving.run (fun B => decide (N ≤ B)) p).1 = N) ↔ 16 * (r + 1) ≤ 2 ^ k := by
  rw [Halving.exists_plan_iff, localBracket_width, Nat.add_sub_cancel_left]

end NumSpec.Edge
