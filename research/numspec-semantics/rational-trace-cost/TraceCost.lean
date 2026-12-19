namespace NumSpec.Edge

/-- Each probe replays a fresh search, including any repeated prefix lengths. -/
theorem scheduleChecks_bound (s : Claim) (bs : List ℕ) {k M : ℕ}
    (len : bs.length ≤ k) (cap : ∀ B ∈ bs, B ≤ M) :
    scheduleChecks s bs ≤ 3 * k * M ^ 2 := by
  induction bs generalizing k with
  | nil => simp [scheduleChecks]
  | cons B bs ih =>
    obtain ⟨head, tail⟩ := List.forall_mem_cons.mp cap
    have cost := searchCounted_bound s (levels B)
    rw [show (levels B).length = B by simp [levels]] at cost
    have one : (searchCounted s (levels B)).2 ≤ 3 * M * M :=
      cost.trans (Nat.mul_le_mul (Nat.mul_le_mul_left 3 head) (by omega))
    rw [List.length_cons] at len
    change (searchCounted s (levels B)).2 + scheduleChecks s bs ≤ _
    calc
      _ ≤ 3 * M * M + 3 * bs.length * M ^ 2 := Nat.add_le_add one (ih le_rfl tail)
      _ = 3 * (bs.length + 1) * M ^ 2 := by ring
      _ ≤ _ := Nat.mul_le_mul_right _ (Nat.mul_le_mul_left 3 len)

theorem local_trace_checks {c : ℚ} {N k : ℕ} (least : localLeast c = some N)
    (large : 4 ≤ localBracketIndex c) (size : 16 * (localBracketIndex c + 1) ≤ 2 ^ k) :
    let r := localBracketIndex c
    let s : Claim := ⟨Paper.localFlux, c⟩
    ∃ ds bs, localDirect c = some (N, ds) ∧ localBisect c = some (N, bs) ∧
      scheduleChecks s ds ≤ 243 * k * r ^ 4 ∧ scheduleChecks s bs ≤ 4860 * k * r ^ 4 := by
  intro r s
  have hc : 1/3 < c := lt_of_not_ge fun h => by
    rw [(localLeast_none_iff c).mpr h] at least
    contradiction
  obtain ⟨n, hn, _, upper⟩ := localLeast_bracket hc
  rw [least, Option.some.injEq] at hn
  subst n
  have square : (2 * r + 4) ^ 2 ≤ 9 * r ^ 2 := calc
    _ ≤ (3 * r) ^ 2 := Nat.pow_le_pow_left (by omega) _
    _ = _ := by ring
  have bound : N ≤ 9 * r ^ 2 := upper.trans square
  have power : N ≤ 2 ^ (2 * k) := calc
    N ≤ (2 * r + 4) ^ 2 := upper
    _ ≤ (2 ^ k) ^ 2 := Nat.pow_le_pow_left (le_trans (by omega) size) _
    _ = _ := by rw [← pow_mul, Nat.mul_comm k]
  have pos : 1 ≤ k := by
    cases k with
    | zero => rw [pow_zero] at size; omega
    | succ => exact Nat.succ_pos _
  obtain ⟨ds, direct, dlen, _, dcap⟩ := localDirect_bound least size
  obtain ⟨bs, bisect, blen, bcap⟩ := localBisect_bound least power
  refine ⟨ds, bs, direct, bisect, ?_, ?_⟩
  · calc
      _ ≤ 3 * k * (9 * r ^ 2) ^ 2 :=
        scheduleChecks_bound s ds dlen fun B h => (dcap B h).2.le.trans square
      _ = _ := by ring
  · calc
      _ ≤ 3 * (5 * k) * (18 * r ^ 2) ^ 2 := by
        apply scheduleChecks_bound s bs (by omega)
        intro B h
        have := (bcap B h).2
        omega
      _ = _ := by ring

end NumSpec.Edge
