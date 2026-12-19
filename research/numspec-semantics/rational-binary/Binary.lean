namespace NumSpec.Edge

/-- Only the state significands are bounded. Each state has its own integer exponent. -/
def BinaryStates (xs : List ℚ) (p : ℕ) : Prop :=
  ∀ a ∈ xs, ∃ (m : ℕ) (e : ℤ), m < 2^p ∧ |a| = (m : ℚ) * (2 : ℚ)^e

theorem BinaryStates.mono {xs : List ℚ} {p q : ℕ} (states : BinaryStates xs p)
    (hpq : p ≤ q) : BinaryStates xs q := by
  intro a ha
  obtain ⟨m, e, hm, eq⟩ := states a ha
  exact ⟨m, e, hm.trans_le (Nat.pow_le_pow_right (by decide) hpq), eq⟩

private theorem binary_rescale (m : ℕ) {e f : ℤ} (h : e ≤ f) :
    ∃ n : ℕ, (m : ℚ) * 2^f = (n : ℚ) * 2^e := by
  refine ⟨m * 2^(f - e).toNat, ?_⟩
  rw [Nat.cast_mul, Nat.cast_pow, Nat.cast_ofNat, mul_assoc, ← zpow_natCast,
    Int.toNat_of_nonneg (sub_nonneg.mpr h), ← zpow_add₀ (by norm_num), sub_add_cancel]

theorem BinaryStates.gap {xs : List ℚ} {p : ℕ} (states : BinaryStates xs p) :
    MagnitudeGap xs (1 - 1 / (2 : ℚ)^p) := by
  intro a ha b hb hab
  obtain ⟨m, e, hm, ea⟩ := states a ha
  obtain ⟨n, f, hn, eb⟩ := states b hb
  -- At the smaller exponent at least one significand stays unchanged.
  obtain ⟨A, B, d, hA, hB, small⟩ :
      ∃ (A B : ℕ) (d : ℤ), |a| = (A : ℚ) * 2^d ∧ |b| = (B : ℚ) * 2^d ∧
        (A < 2^p ∨ B < 2^p) := by
    rcases le_total e f with h | h
    · obtain ⟨B, eq⟩ := binary_rescale n h
      exact ⟨m, B, e, ea, eb.trans eq, Or.inl hm⟩
    · obtain ⟨A, eq⟩ := binary_rescale m h
      exact ⟨A, n, f, ea.trans eq, eb, Or.inr hn⟩
  rw [hA, hB] at hab ⊢
  have hd : 0 < (2 : ℚ)^d := zpow_pos (by norm_num) d
  have lt : A < B := by exact_mod_cast lt_of_mul_lt_mul_right hab hd.le
  have top : A < 2^p := small.elim id (lt.trans ·)
  have step : (A : ℚ) + 1 ≤ B := by exact_mod_cast Nat.succ_le_of_lt lt
  have bound : (A : ℚ) + 1 ≤ 2^p := by exact_mod_cast Nat.succ_le_of_lt top
  have pos : 0 < (2 : ℚ)^p := by positivity
  rw [← mul_assoc]
  apply mul_le_mul_of_nonneg_right _ hd.le
  rw [sub_mul, one_mul, one_div, inv_mul_eq_div, le_sub_comm, div_le_iff₀ pos]
  linarith only [bound, mul_le_mul_of_nonneg_right step (sub_nonneg.mpr
    (one_le_pow₀ (by norm_num : (1 : ℚ) ≤ 2) (n := p)))]

def binaryCutoff (p : ℕ) : ℚ := 1 / (1 + 2 * (1 - 1 / (2 : ℚ)^p))

theorem local_binary_safe {xs : List ℚ} {p : ℕ} {c : ℚ} (states : BinaryStates xs p)
    (hc : c ≤ binaryCutoff p) : HoldsOn ⟨Paper.localFlux, c⟩ xs := by
  apply local_spacing_safe _ states.gap hc
  exact sub_nonneg.mpr ((div_le_iff₀ (by positivity)).mpr
    (by rw [one_mul]; exact one_le_pow₀ (by norm_num)))

def binaryLevels (p : ℕ) : List ℚ :=
  let x := 1 - 1 / (2 : ℚ)^p
  [-x, x, 1]

private theorem binary_inner_pos {p : ℕ} (hp : 0 < p) : 0 < 1 - 1 / (2 : ℚ)^p := by
  rw [sub_pos, div_lt_iff₀ (by positivity), one_mul]
  exact one_lt_pow₀ (by norm_num) hp.ne'

theorem binaryLevels_states {p : ℕ} (hp : 0 < p) : BinaryStates (binaryLevels p) p := by
  have big : 1 < (2 : ℕ)^p := one_lt_pow₀ (by decide) hp.ne'
  have repr : |1 - 1 / (2 : ℚ)^p| = ((2^p - 1 : ℕ) : ℚ) * 2^(-(p : ℤ)) := by
    rw [abs_of_pos (binary_inner_pos hp), Nat.cast_sub big.le, Nat.cast_pow, Nat.cast_ofNat,
      Nat.cast_one, zpow_neg, zpow_natCast, ← div_eq_mul_inv, sub_div, div_self (by positivity)]
  intro a ha
  simp only [binaryLevels, List.mem_cons, List.not_mem_nil, or_false] at ha
  rcases ha with rfl | rfl | rfl
  · exact ⟨2^p - 1, -(p : ℤ), by omega, (abs_neg _).trans repr⟩
  · exact ⟨2^p - 1, -(p : ℤ), by omega, repr⟩
  · exact ⟨1, 0, big, by simp⟩

theorem binaryLevels_iff {p : ℕ} (hp : 0 < p) (c : ℚ) :
    HoldsOn ⟨Paper.localFlux, c⟩ (binaryLevels p) ↔ c ≤ binaryCutoff p :=
  local_three_iff (binary_inner_pos hp) (sub_lt_self 1 (by positivity)) c

/-- A single decoded false claim passes the exact check on every such list, of any length. -/
theorem heightProposal_missed_binary {xs : List ℚ} {p : ℕ} (states : BinaryStates xs p)
    (hp : p ≤ 105) :
    unpackProposal (proposalBytes heightProposal) = some heightProposal ∧
      HoldsOn ⟨Paper.localFlux, heightProposal⟩ xs ∧
      ¬ (⟨Paper.localFlux, heightProposal⟩ : Claim).holds := by
  have below : heightProposal < binaryCutoff 105 := by decide +kernel
  refine ⟨unpackProposal_proposalBytes (by decide +kernel) (by decide +kernel)
    (by decide +kernel), local_binary_safe (states.mono hp) below.le, ?_⟩
  rw [local_holds_iff]
  decide +kernel

theorem BinaryStates.no_capturesLocal {xs : List ℚ} {p : ℕ} (states : BinaryStates xs p)
    (hp : p ≤ 105) : ¬ CapturesLocal xs := by
  intro captures
  obtain ⟨decoded, pass, fail⟩ := heightProposal_missed_binary states hp
  exact fail ((captures _ _ decoded).mp pass)

theorem no_capturesLocal_binary53 {xs : List ℚ} (states : BinaryStates xs 53) :
    ¬ CapturesLocal xs :=
  states.no_capturesLocal (by decide)

theorem binaryLevels_card : (binaryLevels 106).toFinset.card = 3 := by decide +kernel

theorem binaryLevels_captures : CapturesLocal (binaryLevels 106) := by
  intro arg c decoded
  constructor
  · intro pass
    apply (local_holds_iff c).mpr
    by_contra! fail
    have den := ((unpackProposal_iff _ _).mp decoded).2.2.1
    have gap : (1 + 1 / refutationLimit) / 3 ≤ c := by
      rw [div_le_iff₀ (by norm_num), mul_comm]
      exact refutation_gap den fail
    have strict : binaryCutoff 106 < (1 + 1 / refutationLimit) / 3 := by decide +kernel
    exact (strict.trans_le gap).not_ge ((binaryLevels_iff (by decide) c).mp pass)
  · exact fun global lam hl u v _ _ => global lam hl (toReal u) (toReal v)

theorem capturesLocal_binary_isLeast :
    IsLeast {p : ℕ | ∃ xs, CapturesLocal xs ∧ BinaryStates xs p} 106 := by
  refine ⟨⟨binaryLevels 106, binaryLevels_captures, binaryLevels_states (by decide)⟩, ?_⟩
  rintro p ⟨xs, captures, states⟩
  by_contra! small
  exact states.no_capturesLocal (Nat.le_of_lt_succ small) captures

end NumSpec.Edge
