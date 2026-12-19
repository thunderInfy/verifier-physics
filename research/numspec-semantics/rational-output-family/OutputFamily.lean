namespace NumSpec.Edge

/-- The two triples and their common step ratio depend only on the target precision. -/
def outputFamily (p : ℕ) : Witness :=
  let a : ℚ := 3 * (2^p + 3)
  let x : ℚ :=
    if p = 1 then 9/8
    else if p = 2 then 21/16
    else if p = 3 then 33/32
    else a / 2^(p+2)
  let y : ℚ :=
    if p = 1 then (9*10^31 - 1) / (8*10^31 - 1)
    else if p = 2 then 65624999999999999999999999999983 / 49999999999999999999999999999987
    else if p = 3 then 51562499999999999999999999999999 / 49999999999999999999999999999999
    else (a * 2^(104-p) - 3) / (2^106 - 4)
  ⟨1 / (3*x), (-x, x, -x), (-x, y, -x)⟩

private abbrev outputFamilyFacts (p : ℕ) : Prop :=
  let w := outputFamily p
  let x := w.u.2.1
  let y := w.v.2.1
  let A := H Paper.localFlux w.lam w.u
  let B := H Paper.localFlux w.lam w.v
  (CompactStates w.u ∧ CompactStates w.v ∧ w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33) ∧
  (0 < w.lam ∧ inBox w.lam ((1 + 1 / refutationLimit) / 3) w.u ∧
    inBox w.lam ((1 + 1 / refutationLimit) / 3) w.v ∧ ordered w.u w.v) ∧
  (w.lam * y < (1 + 1 / refutationLimit) / 3 ∧
    (4 ≤ p → y/x - 1 = 36 / (3 * (2^p + 3) * (2^106 - 4)))) ∧
  (A = x/3 ∧ B = A - w.lam * (y-x)^2) ∧
  2^(p+2) * A = 4 * ((2^p / 4 : ℕ) : ℚ) + 3 ∧
  (evenProposalIndex p A = proposalIndex p A ∧ evenProposalIndex p B = proposalIndex p B ∧
    evenProposalIndex (p+1) A = proposalIndex (p+1) A ∧
    evenProposalIndex (p+1) B = proposalIndex (p+1) B) ∧
  1/4 < B ∧ B < A ∧ A < 1/2 ∧
  proposalIndex p B < proposalIndex p A ∧ proposalIndex (p+1) B = proposalIndex (p+1) A

private theorem outputFamily_facts {p : ℕ} (lo : 1 ≤ p) (hi : p ≤ 104) :
    outputFamilyFacts p := by
  have all : (List.range' 1 104).all (fun i => decide (outputFamilyFacts i)) = true := by
    decide +kernel
  exact of_decide_eq_true (List.all_eq_true.mp all p (List.mem_range'_1.mpr ⟨lo, by omega⟩))

theorem outputFamily_fields {p : ℕ} (lo : 1 ≤ p) (hi : p ≤ 104) :
    let w := outputFamily p
    CompactStates w.u ∧ CompactStates w.v ∧ w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33 :=
  (outputFamily_facts lo hi).1

theorem outputFamily_gap {p : ℕ} (lo : 1 ≤ p) (hi : p ≤ 104) :
    let w := outputFamily p
    let x := w.u.2.1
    let y := w.v.2.1
    w.lam * y < (1 + 1 / refutationLimit) / 3 ∧
      (4 ≤ p → y/x - 1 = 36 / (3 * (2^p + 3) * (2^106 - 4))) :=
  (outputFamily_facts lo hi).2.2.1

theorem outputFamily_values {p : ℕ} (lo : 1 ≤ p) (hi : p ≤ 104) :
    let w := outputFamily p
    let A := H Paper.localFlux w.lam w.u
    let B := H Paper.localFlux w.lam w.v
    A = w.u.2.1 / 3 ∧ B = A - w.lam * (w.v.2.1 - w.u.2.1)^2 := by
  obtain ⟨_, _, _, values, _⟩ := outputFamily_facts lo hi
  exact values

theorem outputFamily_midpoint {p : ℕ} (lo : 1 ≤ p) (hi : p ≤ 104) :
    let w := outputFamily p
    ∃ k : ℕ, 2^(p+2) * H Paper.localFlux w.lam w.u = 4 * (k : ℚ) + 3 := by
  obtain ⟨_, _, _, _, mid, _⟩ := outputFamily_facts lo hi
  exact ⟨2^p / 4, mid⟩

/-- Only the two final outputs are rounded, with ties upward. -/
theorem outputFamily_reversal {p : ℕ} (lo : 1 ≤ p) (hi : p ≤ 104) :
    let w := outputFamily p
    let A := H Paper.localFlux w.lam w.u
    let B := H Paper.localFlux w.lam w.v
    1/4 < B ∧ B < A ∧ A < 1/2 ∧
    proposalIndex p B < proposalIndex p A ∧ proposalIndex (p+1) B = proposalIndex (p+1) A := by
  obtain ⟨_, _, _, _, _, _, reversal⟩ := outputFamily_facts lo hi
  exact reversal

theorem outputFamily_check_iff {p : ℕ} (lo : 1 ≤ p) (hi : p ≤ 104)
    {arg : List ℕ} {c : ℚ} (decoded : unpackProposal arg = some c) :
    check ⟨Paper.localFlux, c⟩ (outputFamily p) = true ↔
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  refine ⟨sound _ _, fun fail => ?_⟩
  have hc := lt_of_not_ge (mt (local_holds_iff c).mpr fail)
  have gap : (1 + 1 / refutationLimit) / 3 ≤ c := by
    rw [div_le_iff₀ (by norm_num), mul_comm]
    exact refutation_gap ((unpackProposal_iff _ _).mp decoded).2.2.1 hc
  have widen {r : ℚ} {t : Triple ℚ} (h : inBox r ((1 + 1 / refutationLimit) / 3) t) :
      inBox r c t := ⟨h.1.trans gap, h.2.1.trans gap, h.2.2.trans gap⟩
  obtain ⟨pos, hu, hv, ord⟩ := (outputFamily_facts lo hi).2.1
  rw [check, decide_eq_true_eq]
  exact ⟨pos, widen hu, widen hv, ord, (outputFamily_reversal lo hi).2.1⟩

/-- On these witnesses ties to even give the same comparisons at both precisions. -/
theorem outputFamily_even_reversal {p : ℕ} (lo : 1 ≤ p) (hi : p ≤ 104) :
    let w := outputFamily p
    let A := H Paper.localFlux w.lam w.u
    let B := H Paper.localFlux w.lam w.v
    evenProposalIndex p B < evenProposalIndex p A ∧
    evenProposalIndex (p+1) B = evenProposalIndex (p+1) A := by
  obtain ⟨_, _, _, _, _, ⟨a, b, a', b'⟩, _⟩ := outputFamily_facts lo hi
  dsimp only
  rw [a, b, a', b']
  exact (outputFamily_reversal lo hi).2.2.2

theorem outputFamily_checkOutput {p : ℕ} (lo : 1 ≤ p) (hi : p ≤ 104)
    {arg : List ℕ} {c : ℚ} (decoded : unpackProposal arg = some c) :
    (checkOutput p ⟨Paper.localFlux, c⟩ (outputFamily p) = true ↔
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds) ∧
    checkOutput (p+1) ⟨Paper.localFlux, c⟩ (outputFamily p) = false := by
  obtain ⟨_, _, _, drop, same⟩ := outputFamily_reversal lo hi
  constructor
  · rw [checkOutput_iff_boundary, ← proposalIndex_lt_iff_boundary,
      outputFamily_check_iff lo hi decoded, and_iff_left drop]
  · rw [Bool.eq_false_iff, Ne, checkOutput_iff_boundary, ← proposalIndex_lt_iff_boundary]
    exact fun hit => (ne_of_lt hit.2) same

/-- Multiplying a half-grid point by three preserves its odd scaled numerator. -/
theorem proposalTie_div_three_bound {p : ℕ} {x : ℚ} (cap : x.den < 10^32)
    (tie : ProposalTie p (x/3)) : p ≤ 104 := by
  obtain ⟨j, mid⟩ := tie
  have triple : ProposalTie p x := by
    refine ⟨3*j + 1, ?_⟩
    push_cast
    linarith only [mid]
  rw [proposalTie_den triple] at cap
  by_contra! large
  exact cap.not_ge (le_trans (by decide : 10^32 ≤ (2 : ℕ)^107)
    (Nat.pow_le_pow_right (by decide) (by omega)))

/-- One compact witness works uniformly over decoded proposals at an exact x/3 midpoint. -/
theorem compactOutput_midpoint_iff {p : ℕ} (lo : 1 ≤ p) :
    (∃ w : Witness,
      let A := H Paper.localFlux w.lam w.u
      let B := H Paper.localFlux w.lam w.v
      CompactStates w.u ∧ CompactStates w.v ∧ w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33 ∧
      A = w.u.2.1 / 3 ∧ ProposalTie p A ∧
      1/4 ≤ A ∧ A < 1/2 ∧ 1/4 ≤ B ∧ B < 1/2 ∧
      ∀ arg c, unpackProposal arg = some c →
        (checkOutput p ⟨Paper.localFlux, c⟩ w = true ↔
          ¬ (⟨Paper.localFlux, c⟩ : Claim).holds) ∧
        checkOutput (p+1) ⟨Paper.localFlux, c⟩ w = false) ↔ p ≤ 104 := by
  constructor
  · rintro ⟨w, hu, _, _, _, value, tie, _⟩
    rw [value] at tie
    exact proposalTie_div_three_bound (hu w.u.2.1 (by simp)).2 tie
  · intro hi
    obtain ⟨hu, hv, num, den⟩ := outputFamily_fields lo hi
    obtain ⟨k, mid⟩ := outputFamily_midpoint lo hi
    obtain ⟨lower, drop, upper, _⟩ := outputFamily_reversal lo hi
    refine ⟨outputFamily p, hu, hv, num, den, (outputFamily_values lo hi).1, ?_,
      (lower.trans drop).le, upper, lower.le, drop.trans upper,
      fun _ _ decoded => outputFamily_checkOutput lo hi decoded⟩
    refine ⟨2*(k : ℤ) + 1, ?_⟩
    push_cast
    linarith only [mid]

end NumSpec.Edge
