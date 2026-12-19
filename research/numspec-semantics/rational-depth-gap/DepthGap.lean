namespace NumSpec.Edge

namespace Halving

private theorem depthGap_plan (hit : ℕ → Bool) {lo hi k fuel : ℕ}
    (size : 2 ^ k ≤ hi - lo) (enough : k ≤ fuel) :
    k ≤ (run hit (plan fuel lo hi)).2.length := by
  induction k generalizing lo hi fuel with
  | zero => exact Nat.zero_le _
  | succ k ih =>
    rw [pow_succ] at size
    have pos : 0 < 2 ^ k := Nat.pow_pos (by decide)
    cases fuel with
    | zero => omega
    | succ fuel =>
      rw [plan, if_neg (show ¬ hi ≤ lo + 1 by omega), run]
      apply Nat.succ_le_succ
      apply ih
      · split <;> omega
      · omega

/-- Every answer sequence keeps at least half the current width rounded down. -/
theorem bisect_length_ge (hit : ℕ → Bool) {lo hi k : ℕ} (size : 2 ^ k ≤ hi - lo) :
    k ≤ (bisect hit lo hi).2.length :=
  depthGap_plan hit size ((Nat.lt_two_pow_self (n := k)).le.trans size)

end Halving

private theorem depthGap_probe (c : ℚ) {B : ℕ} (large : 4 ≤ B) :
    1 ≤ (searchCenter c (levels B)).2 := by
  by_cases miss : searchQuadratic ⟨Paper.localFlux, c⟩ (levels B) = none
  · have sub : (levels 4).toFinset ⊆ (levels B).toFinset := by
      intro q h
      exact List.mem_toFinset.mpr (levels_subset large (List.mem_toFinset.mp h))
    have card := Finset.card_le_card sub
    rw [show (levels 4).toFinset.card = 2 by decide +kernel] at card
    rw [searchCenter_levels_miss c B miss]
    exact Nat.mul_pos (by omega) (by omega)
  · have hit : (searchCenter c (levels B)).1 ≠ none := by
      rw [searchCenter_fst]
      exact miss
    unfold searchCenter at hit ⊢
    exact centerSteps_pos _ _ _ hit

private theorem depthGap_length (c : ℚ) {bs : List ℕ} (large : ∀ B ∈ bs, 4 ≤ B) :
    bs.length ≤ scheduleCenter c bs := by
  induction bs with
  | nil => exact le_rfl
  | cons b bs ih =>
    rw [List.length_cons, Nat.add_comm]
    exact Nat.add_le_add (depthGap_probe c (large b List.mem_cons_self))
      (ih fun B h => large B (List.mem_cons_of_mem b h))

/-- Reserve the hit and predecessor for validation and count all other probes. -/
private theorem depthGap_schedule {c : ℚ} {N : ℕ} {w : Witness} {bs : List ℕ}
    (ok : checkFirstPrefix ⟨Paper.localFlux, c⟩ N w = true)
    (hit : N ∈ bs) (prev : N - 1 ∈ bs) (large : ∀ B ∈ bs, 4 ≤ B) :
    (checkFirstCenter c N w).2 + (bs.length - 2) ≤ scheduleCenter c bs := by
  have hn := large N hit
  have remain : N - 1 ∈ bs.erase N := (List.mem_erase_of_ne (by omega)).mpr prev
  let rest := (bs.erase N).erase (N - 1)
  have perm : bs.Perm (N :: (N - 1) :: rest) :=
    (List.perm_cons_erase hit).trans ((List.perm_cons_erase remain).cons N)
  have paid := (checkFirstCenter_schedule (bs := [N, N - 1]) ok (by simp) (by simp)).1
  have tail : rest.length ≤ scheduleCenter c rest := by
    apply depthGap_length
    intro B h
    exact large B (perm.mem_iff.mpr (by simp [h]))
  rw [perm.length_eq, scheduleCenter, (perm.map fun b => (searchCenter c (levels b)).2).sum_eq]
  simpa [scheduleCenter, Nat.add_assoc] using Nat.add_le_add paid tail

private theorem depthGap_bracket {c : ℚ} {N : ℕ} {bs : List ℕ} {w : Witness}
    (out : localDirectCertificate c = some (N, bs, w)) (upper : c ≤ 1) :
    1/3 < c ∧ 1 ≤ localBracketIndex c := by
  have lower : 1/3 < c := lt_of_not_ge fun h => by
    rw [localDirectCertificate, if_pos h] at out
    contradiction
  refine ⟨lower, (le_localBracketIndex_iff lower (n := 1) le_rfl).mpr ?_⟩
  norm_num
  exact upper

/-- Price every probe on the returned trace with center search. -/
theorem localDirect_depth_gap {c : ℚ} {N : ℕ} {bs : List ℕ} {w : Witness} {k : ℕ}
    (out : localDirectCertificate c = some (N, bs, w)) (upper : c ≤ 1)
    (size : 2 ^ k ≤ localBracketIndex c + 1) :
    (checkFirstCenter c N w).2 + (k + 2) ≤ scheduleCenter c bs := by
  obtain ⟨lower, index⟩ := depthGap_bracket out upper
  have least : localLeast c = some N := by
    rw [← localDirect_fst, ← localDirectCertificate_projection, out]
    rfl
  obtain ⟨bs', w', result, direct, _, ok, hit, prev⟩ := localDirectCertificate_spec least
  obtain ⟨rfl, rfl⟩ := Prod.mk.inj (Prod.mk.inj (Option.some.inj (result.symm.trans out))).2
  let r := localBracketIndex c
  obtain ⟨trace, eq, _, _, inside⟩ :=
    localDirect_bound least (Nat.lt_two_pow_self (n := 16 * (r + 1))).le
  have same := (Prod.mk.inj (Option.some.inj (eq.symm.trans direct))).2
  subst trace
  have four : 4 ≤ (2 * r) ^ 2 := Nat.pow_le_pow_left (Nat.mul_le_mul_left 2 index) 2
  have paid := depthGap_schedule ok hit prev fun B h => four.trans (inside B h).1.le
  have width : 2 ^ (k + 4) ≤ (2 * r + 4) ^ 2 - (2 * r) ^ 2 := by
    rw [localBracket_width, Nat.add_sub_cancel_left, pow_add, Nat.mul_comm]
    exact Nat.mul_le_mul_left 16 size
  have length := Halving.bisect_length_ge
    (fun B => (searchQuadratic ⟨Paper.localFlux, c⟩ (levels B)).isSome) width
  rw [localDirect, if_neg lower.not_ge, Option.some.injEq] at direct
  rw [direct] at length
  dsimp only at length
  exact le_trans (Nat.add_le_add_left (by omega) _) paid

theorem localDirect_depth_gap_three {c : ℚ} {N : ℕ} {bs : List ℕ} {w : Witness}
    (out : localDirectCertificate c = some (N, bs, w)) (upper : c ≤ 1) :
    (checkFirstCenter c N w).2 + 3 ≤ scheduleCenter c bs :=
  localDirect_depth_gap (k := 1) out upper (Nat.succ_le_succ (depthGap_bracket out upper).2)

end NumSpec.Edge
