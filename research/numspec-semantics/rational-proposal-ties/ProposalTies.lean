namespace NumSpec.Edge

def ProposalTie (p : ℕ) (c : ℚ) : Prop :=
  ∃ j : ℤ, 2 ^ (p + 2) * c = 2 * (j : ℚ) + 1

/-- No constraint on the selector outside decoded proposals in the critical binade. -/
def NearestProposal (p : ℕ) (R : ℚ → ℤ) : Prop :=
  ∀ arg c, unpackProposal arg = some c → 1/4 ≤ c → c < 1/2 →
    |2 ^ (p + 1) * c - (R c : ℚ)| ≤ 1/2

theorem proposalTie_den {p : ℕ} {c : ℚ} (tie : ProposalTie p c) :
    c.den = 2 ^ (p + 2) := by
  obtain ⟨j, hj⟩ := tie
  have odd : Odd (2 * j + 1).natAbs := Nat.odd_iff.mpr (by omega)
  have cop : Nat.Coprime (2 * j + 1).natAbs ((2 : ℤ) ^ (p + 2)).natAbs := by
    rw [Int.natAbs_pow]
    exact odd.coprime_two_right.pow_right _
  have frac : c = ((2 * j + 1 : ℤ) : ℚ) / ((2 : ℤ) ^ (p + 2) : ℤ) := by
    push_cast
    rw [eq_div_iff (by positivity), mul_comm]
    exact hj
  rw [frac]
  exact_mod_cast Rat.den_div_eq_of_coprime (by positivity) cop

private theorem proposalTie_bound {arg : List ℕ} {c : ℚ} {p : ℕ}
    (decoded : unpackProposal arg = some c) (tie : ProposalTie p c) : p ≤ 104 := by
  have cap := ((unpackProposal_iff _ _).mp decoded).2.2.1
  rw [proposalTie_den tie] at cap
  by_contra! large
  exact cap.not_ge (le_trans (by decide : 10^32 ≤ (2 : ℕ)^107)
    (Nat.pow_le_pow_right (by decide) (by omega)))

theorem decodedProposalTie_iff {p : ℕ} (hp : 1 ≤ p) :
    (∃ arg c, unpackProposal arg = some c ∧ 1/4 ≤ c ∧ c < 1/2 ∧ ProposalTie p c) ↔
      1 ≤ p ∧ p ≤ 104 := by
  constructor
  · rintro ⟨_, _, decoded, _, _, tie⟩
    exact ⟨hp, proposalTie_bound decoded tie⟩
  rintro ⟨_, small⟩
  let c : ℚ := (2 ^ p + 1) / 2 ^ (p + 2)
  have tie : ProposalTie p c := by
    obtain ⟨k, rfl⟩ := Nat.exists_eq_succ_of_ne_zero (show p ≠ 0 by omega)
    refine ⟨2 ^ k, ?_⟩
    dsimp [c]
    rw [mul_div_cancel₀ _ (by positivity)]
    push_cast
    rw [pow_succ, mul_comm]
  have lo : 1/4 ≤ c := by
    apply (le_div_iff₀ (by positivity : (0 : ℚ) < 2 ^ (p + 2))).mpr
    rw [pow_add]
    linarith
  have hi : c < 1/2 := by
    apply (div_lt_iff₀ (by positivity : (0 : ℚ) < 2 ^ (p + 2))).mpr
    rw [pow_add]
    linarith [one_lt_pow₀ (by decide : (1 : ℚ) < 2) (show p ≠ 0 by omega)]
  have hd : c.den < 10^32 := by
    rw [proposalTie_den tie]
    exact lt_of_le_of_lt (Nat.pow_le_pow_right (by decide) (show p + 2 ≤ 106 by omega))
      (by decide)
  have pos : 0 < c := lt_of_lt_of_le (by norm_num) lo
  have hn : c.num.natAbs < c.den := by
    have h : (c.num : ℚ) / c.den < 1 := by rw [Rat.num_div_den]; linarith
    rw [div_lt_iff₀ (by exact_mod_cast c.den_pos), one_mul] at h
    rw [← Int.natAbs_of_nonneg (Rat.num_nonneg.mpr pos.le)] at h
    exact_mod_cast h
  exact ⟨_, c, unpackProposal_proposalBytes pos (hn.trans hd) hd, lo, hi, tie⟩

theorem boundaryProposals_not_ties (p : ℕ) :
    ¬ ProposalTie p (1/3) ∧ ¬ ProposalTie p heightProposal := by
  have noTie {c : ℚ} (h : ¬ 4 ∣ c.den) : ¬ ProposalTie p c := by
    intro tie
    apply h
    rw [proposalTie_den tie, pow_add]
    exact dvd_mul_left (2^2) _
  exact ⟨noTie (by decide +kernel), noTie (by decide +kernel)⟩

theorem proposalIndex_nearest (p : ℕ) (c : ℚ) :
    |2 ^ (p + 1) * c - (proposalIndex p c : ℚ)| ≤ 1/2 := by
  obtain ⟨lo, hi⟩ := Int.floor_eq_iff.mp (show ⌊2 ^ (p + 1) * c + 1/2⌋ = proposalIndex p c
    from rfl)
  rw [abs_le]
  constructor <;> linarith

theorem nearest_eq_proposalIndex {p : ℕ} {c : ℚ} {i : ℤ}
    (off : ¬ ProposalTie p c) (near : |2 ^ (p + 1) * c - (i : ℚ)| ≤ 1/2) :
    i = proposalIndex p c := by
  obtain ⟨lo, hi⟩ := abs_le.mp near
  apply Eq.symm
  apply Int.floor_eq_iff.mpr
  refine ⟨by linarith, ?_⟩
  by_contra! ge
  apply off
  refine ⟨i, ?_⟩
  rw [pow_succ _ (p + 1)]
  linarith

theorem nearestProposal_unique {p : ℕ} {c : ℚ} (off : ¬ ProposalTie p c) :
    ∃! i : ℤ, |2 ^ (p + 1) * c - (i : ℚ)| ≤ 1/2 :=
  ⟨proposalIndex p c, proposalIndex_nearest p c, fun _ near => nearest_eq_proposalIndex off near⟩

/-- Keep the upward index unless it is odd and exactly half a cell above the input. -/
def evenProposalIndex (p : ℕ) (c : ℚ) : ℤ :=
  let i := proposalIndex p c
  if 2 ^ (p + 1) * c = (i : ℚ) - 1/2 ∧ i % 2 = 1 then i - 1 else i

theorem evenProposalIndex_nearest (p : ℕ) : NearestProposal p (evenProposalIndex p) := by
  intro _ c _ _ _
  dsimp only [evenProposalIndex]
  split
  · rename_i h
    rw [abs_le, Int.cast_sub, Int.cast_one]
    constructor <;> linarith [h.1]
  · exact proposalIndex_nearest p c

theorem evenProposalIndex_even {p : ℕ} {c : ℚ} (tie : ProposalTie p c) :
    Even (evenProposalIndex p c) := by
  obtain ⟨j, hj⟩ := tie
  rw [pow_succ _ (p + 1)] at hj
  have up : proposalIndex p c = j + 1 := by
    unfold proposalIndex
    rw [show 2 ^ (p + 1) * c + 1/2 = ((j + 1 : ℤ) : ℚ) by push_cast; linarith,
      Int.floor_intCast]
  have eq : 2 ^ (p + 1) * c = (proposalIndex p c : ℚ) - 1/2 := by
    rw [up, Int.cast_add, Int.cast_one]
    linarith
  rw [Int.even_iff]
  dsimp only [evenProposalIndex]
  split
  · omega
  · rename_i h
    exact (by omega : proposalIndex p c % 2 ≠ 1 → proposalIndex p c % 2 = 0)
      (fun odd => h ⟨eq, odd⟩)

theorem NearestProposal.agrees {p : ℕ} {R : ℚ → ℤ} (nearest : NearestProposal p R)
    (large : 105 ≤ p) {arg : List ℕ} {c : ℚ} (decoded : unpackProposal arg = some c)
    (lo : 1/4 ≤ c) (hi : c < 1/2) : R c = proposalIndex p c :=
  nearest_eq_proposalIndex (fun tie => (proposalTie_bound decoded tie).not_gt large)
    (nearest arg c decoded lo hi)

theorem nearestProposal_collision {p : ℕ} {R : ℚ → ℤ} (hp : 1 ≤ p)
    (nearest : NearestProposal p R) (bad : p ≤ 104 ∨ p = 106) :
    R (1/3) = R heightProposal := by
  obtain ⟨third, height⟩ := boundaryProposals_not_ties p
  have decoded := (heightProposal_missed (xs := []) (by simp [HeightBound])).1
  have a := nearest [49, 47, 51] (1/3) (by decide +kernel) (by decide +kernel) (by decide +kernel)
  have b := nearest _ _ decoded (by decide +kernel) (by decide +kernel)
  rw [nearest_eq_proposalIndex third a, nearest_eq_proposalIndex height b]
  exact proposalIndex_collision hp bad

/-- Each nearest selector has the same successful precisions, even with unrelated tie choices. -/
theorem nearestProposalPredictor_iff {p : ℕ} (hp : 1 ≤ p) {R : ℚ → ℤ}
    (nearest : NearestProposal p R) :
    (∃ predict : ℤ → Bool, ∀ arg c, unpackProposal arg = some c → 1/4 ≤ c → c < 1/2 →
      (predict (R c) = true ↔ ¬ (⟨Paper.localFlux, c⟩ : Claim).holds)) ↔
      p = 105 ∨ 107 ≤ p := by
  constructor
  · rintro ⟨predict, correct⟩
    by_cases large : 105 ≤ p
    · apply (proposalPredictor_iff hp).mp
      refine ⟨predict, ?_⟩
      intro arg c decoded lo hi
      rw [← nearest.agrees large decoded lo hi]
      exact correct arg c decoded lo hi
    have same := nearestProposal_collision hp nearest (.inl (by omega))
    obtain ⟨decoded, _, fails⟩ := heightProposal_missed (xs := []) (by simp [HeightBound])
    have yes := (correct _ _ decoded (by decide +kernel) (by decide +kernel)).mpr fails
    rw [← same] at yes
    have third : unpackProposal [49, 47, 51] = some (1/3) := by decide +kernel
    exact False.elim ((correct _ _ third (by decide +kernel) (by decide +kernel)).mp yes
      ((local_holds_iff _).mpr le_rfl))
  · intro good
    refine ⟨roundedRefutes p, ?_⟩
    intro arg c decoded lo hi
    rw [nearest.agrees (by omega) decoded lo hi]
    exact roundedRefutes_iff good decoded

end NumSpec.Edge
