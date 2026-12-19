namespace NumSpec.Edge

/-- Two adjacent centers near the compact state limit. We use t = 1 and t = 2. -/
def outputTail (t : ℕ) : Witness :=
  let M : ℚ := 10^32 - 1
  let y := M - t
  let x := y - 1
  ⟨3 / (9*x + 1), (-x, x, -x), (-x, y, -x)⟩

theorem outputTail_fields {t : ℕ} (ht : t = 1 ∨ t = 2) :
    let w := outputTail t
    CompactStates w.u ∧ CompactStates w.v ∧ w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33 := by
  rcases ht with rfl | rfl <;> decide +kernel

theorem outputTail_guards {t : ℕ} (ht : t = 1 ∨ t = 2) :
    let w := outputTail t
    0 < w.lam ∧ inBox w.lam ((1 + 1 / refutationLimit) / 3) w.u ∧
      inBox w.lam ((1 + 1 / refutationLimit) / 3) w.v ∧ ordered w.u w.v := by
  rcases ht with rfl | rfl <;> decide +kernel

theorem outputTail_values {t : ℕ} (ht : t = 1 ∨ t = 2) :
    let w := outputTail t
    let x := w.u.2.1
    let A := H Paper.localFlux w.lam w.u
    let B := H Paper.localFlux w.lam w.v
    A = x*(3*x + 1) / (9*x + 1) ∧ B = (x*(3*x + 1) - 2) / (9*x + 1) ∧
      A - B = 2 / (9*x + 1) ∧ B < A ∧ 1 < 2^109 * (A - B) := by
  rcases ht with rfl | rfl <;> decide +kernel

/-- Once the drop exceeds a grid spacing, adding the rounding offset preserves the gap. -/
private theorem outputTail_large {a b : ℚ} (drop : b < a) (wide : 1 < 2^109 * (a - b))
    {p : ℕ} (hp : 108 ≤ p) : proposalIndex p b < proposalIndex p a := by
  have scale : (2 : ℚ)^109 ≤ 2^(p+1) := pow_le_pow_right₀ (by decide) (by omega)
  have gap := wide.trans_le (mul_le_mul_of_nonneg_right scale (sub_nonneg.mpr drop.le))
  rw [mul_sub] at gap
  unfold proposalIndex
  rw [← Int.add_one_le_iff, ← Int.floor_add_one]
  apply Int.floor_mono
  linarith only [gap]

theorem outputTail_index_iff {t p : ℕ} (ht : t = 1 ∨ t = 2) (hp : 105 ≤ p) :
    let w := outputTail t
    proposalIndex p (H Paper.localFlux w.lam w.v) < proposalIndex p (H Paper.localFlux w.lam w.u) ↔
      108 ≤ p ∨ (p = 106 ∧ t = 1) ∨ ((p = 105 ∨ p = 107) ∧ t = 2) := by
  by_cases large : 108 ≤ p
  · obtain ⟨_, _, _, drop, wide⟩ := outputTail_values ht
    exact iff_of_true (outputTail_large drop wide large) (.inl large)
  have small : p = 105 ∨ p = 106 ∨ p = 107 := by omega
  rcases small with rfl | rfl | rfl <;> rcases ht with rfl | rfl <;> decide +kernel

theorem outputTail_checkOutput_iff {t p : ℕ} (ht : t = 1 ∨ t = 2) (hp : 105 ≤ p)
    {arg : List ℕ} {c : ℚ} (decoded : unpackProposal arg = some c) :
    checkOutput p ⟨Paper.localFlux, c⟩ (outputTail t) = true ↔
      (108 ≤ p ∨ (p = 106 ∧ t = 1) ∨ ((p = 105 ∨ p = 107) ∧ t = 2)) ∧
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  constructor
  · intro hit
    refine ⟨(outputTail_index_iff ht hp).mp ?_, checkOutput_sound hit⟩
    rw [checkOutput, decide_eq_true_eq] at hit
    exact hit.2.2.2.2
  · rintro ⟨bits, fail⟩
    have hc := lt_of_not_ge (mt (local_holds_iff c).mpr fail)
    have gap : (1 + 1 / refutationLimit) / 3 ≤ c := by
      rw [div_le_iff₀ (by norm_num), mul_comm]
      exact refutation_gap ((unpackProposal_iff _ _).mp decoded).2.2.1 hc
    have widen {r : ℚ} {s : Triple ℚ} (h : inBox r ((1 + 1 / refutationLimit) / 3) s) :
        inBox r c s := ⟨h.1.trans gap, h.2.1.trans gap, h.2.2.trans gap⟩
    obtain ⟨pos, hu, hv, ord⟩ := outputTail_guards ht
    rw [checkOutput, decide_eq_true_eq]
    exact ⟨pos, widen hu, widen hv, ord, (outputTail_index_iff ht hp).mpr bits⟩

def outputList106 : List Witness :=
  (List.range' 1 104).map outputFamily ++ [outputTail 1, outputTail 2]

theorem outputList106_length : outputList106.length = 106 := by
  simp [outputList106]

theorem outputList106_fields {w : Witness} (hw : w ∈ outputList106) :
    CompactStates w.u ∧ CompactStates w.v ∧ w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33 := by
  rw [outputList106, List.mem_append, List.mem_map, List.mem_cons, List.mem_singleton] at hw
  rcases hw with ⟨p, hp, rfl⟩ | rfl | rfl
  · obtain ⟨lo, hi⟩ := List.mem_range'_1.mp hp
    exact outputFamily_fields lo (by omega)
  · exact outputTail_fields (t := 1) (.inl rfl)
  · exact outputTail_fields (t := 2) (.inr rfl)

theorem outputList106_iff {p : ℕ} (lo : 1 ≤ p)
    {arg : List ℕ} {c : ℚ} (decoded : unpackProposal arg = some c) :
    (∃ w ∈ outputList106, checkOutput p ⟨Paper.localFlux, c⟩ w = true) ↔
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  constructor
  · rintro ⟨_, _, hit⟩
    exact checkOutput_sound hit
  · intro fail
    by_cases hi : p ≤ 104
    · refine ⟨outputFamily p, List.mem_append.mpr (.inl ?_),
        (outputFamily_checkOutput lo hi decoded).1.mpr fail⟩
      exact List.mem_map.mpr ⟨p, List.mem_range'_1.mpr ⟨lo, by omega⟩, rfl⟩
    have hp : 105 ≤ p := by omega
    by_cases mid : p = 106
    · exact ⟨outputTail 1, List.mem_append.mpr (.inr (List.mem_cons_self ..)),
        (outputTail_checkOutput_iff (t := 1) (.inl rfl) hp decoded).mpr ⟨by omega, fail⟩⟩
    · exact ⟨outputTail 2, List.mem_append.mpr (.inr (List.mem_cons.mpr (.inr
        (List.mem_singleton.mpr rfl)))),
        (outputTail_checkOutput_iff (t := 2) (.inr rfl) hp decoded).mpr ⟨by omega, fail⟩⟩

theorem outputList106_cover (N : ℕ) : CompactOutputCover N outputList106 :=
  ⟨fun _ mem => outputList106_fields mem, fun _ lo _ _ _ decoded => outputList106_iff lo decoded⟩

end NumSpec.Edge
