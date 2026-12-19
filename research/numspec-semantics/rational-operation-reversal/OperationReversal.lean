namespace NumSpec.Edge

theorem RN_operationRoundLaw {p : ℕ} (hp : 3 ≤ p) : OperationRoundLaw p (RN p) :=
  RN_roundLaw p hp

/-- The expression tree of the local flux rounds exactly the nodes in operationUpdate. -/
theorem operationUpdate_eq_HRounded (p : ℕ) (r : ℚ) (u : Triple ℚ) :
    operationUpdate (RN p) r u = HRounded p Paper.localFlux r u := by
  rcases u with ⟨a, b, d⟩
  rfl

theorem operationPair_inputs {p : ℕ} (hp : 3 ≤ p) :
    let w := operationPair p
    RN p w.lam = w.lam ∧ Prod.map (RN p) (Prod.map (RN p) (RN p)) w.u = w.u ∧
    Prod.map (RN p) (Prod.map (RN p) (RN p)) w.v = w.v := by
  obtain ⟨one, x, y, step, _, _⟩ := operationPair_rounded hp (RN_operationRoundLaw hp)
  exact ⟨step, Prod.ext one (Prod.ext x one), Prod.ext one (Prod.ext y one)⟩

/-- Measure both differences in the direction in which they are positive. -/
theorem operationPair_gaps {p : ℕ} (hp : 3 ≤ p) :
    let t := 1 / (2 : ℚ)^p
    let w := operationPair p
    let h := HRounded p Paper.localFlux w.lam
    H Paper.localFlux w.lam w.v - H Paper.localFlux w.lam w.u = (1-w.lam)*2*t^2 ∧
    0 < (1-w.lam)*2*t^2 ∧ h w.u = t+2*t^2 ∧ h w.v = t ∧
    h w.u - h w.v = 2*t^2 ∧ 0 < 2*t^2 := by
  obtain ⟨_, _, _, _, _, gap, pos⟩ := operationPair_exact hp
  obtain ⟨_, _, _, _, u, v⟩ := operationPair_rounded hp (RN_operationRoundLaw hp)
  rw [operationUpdate_eq_HRounded] at u v
  refine ⟨gap, pos, ?_⟩
  dsimp only
  rw [u, v]
  dsimp only [operationPair]
  exact ⟨by ring, neg_neg _, by ring, by positivity⟩

/-- The unit neighbor forces the CFL bound. All other box inequalities widen with it. -/
theorem operationPair_checkRounded_iff {p : ℕ} (hp : 3 ≤ p) (c : ℚ) :
    checkRounded p ⟨Paper.localFlux, c⟩ (operationPair p) = true ↔ (operationPair p).lam ≤ c := by
  obtain ⟨pos, _, hu, hv, ord, _, drop⟩ := operationPair_reversal hp (RN_operationRoundLaw hp)
  rw [operationUpdate_eq_HRounded, operationUpdate_eq_HRounded] at drop
  rw [checkRounded, decide_eq_true_eq]
  constructor
  · intro h
    have edge := h.2.1.1
    change (operationPair p).lam * |(1 : ℚ)| ≤ c at edge
    rwa [abs_one, mul_one] at edge
  · intro le
    have widen {u : Triple ℚ} (h : inBox (operationPair p).lam (operationPair p).lam u) :
        inBox (operationPair p).lam c u :=
      ⟨h.1.trans le, h.2.1.trans le, h.2.2.trans le⟩
    exact ⟨pos, widen hu, widen hv, ord, drop⟩

theorem operationPair_check {p : ℕ} (hp : 3 ≤ p) (c : ℚ) :
    check ⟨Paper.localFlux, c⟩ (operationPair p) = false := by
  obtain ⟨_, _, _, _, _, rise, _⟩ := operationPair_reversal hp (RN_operationRoundLaw hp)
  rw [check, decide_eq_false_iff_not]
  exact fun h => rise.not_ge h.2.2.2.2.le

theorem operationPair_checkOutput {p : ℕ} (hp : 3 ≤ p) (c : ℚ) (q : ℕ) :
    checkOutput q ⟨Paper.localFlux, c⟩ (operationPair p) = false := by
  apply Bool.eq_false_iff.mpr
  intro hit
  have h := checkOutput_implies_check hit
  rw [operationPair_check hp c] at h
  contradiction

private theorem reciprocal_den_le {c : ℚ} (hc : 0 < c) : 1 / (c.den : ℚ) ≤ c := by
  have num : (1 : ℤ) ≤ c.num := Rat.num_pos.mpr hc
  calc
    _ ≤ (c.num : ℚ) / c.den :=
      div_le_div_of_nonneg_right (by exact_mod_cast num) (by positivity)
    _ = _ := Rat.num_div_den c

/-- Fix the true claim first. The pair and its step depend on the precision. -/
theorem operationPair_eventually {c : ℚ} (hc : 0 < c) (cap : c ≤ 1/3) :
    ∃ P : ℕ, ∀ p ≥ P,
      let s : Claim := ⟨Paper.localFlux, c⟩
      s.holds ∧ checkRounded p s (operationPair p) = true ∧ check s (operationPair p) = false := by
  refine ⟨2*c.den + 3, ?_⟩
  intro p large
  have hp : 3 ≤ p := by omega
  refine ⟨(local_holds_iff c).mpr cap, (operationPair_checkRounded_iff hp c).mpr ?_,
    operationPair_check hp c⟩
  have size : 2*c.den ≤ 2^p := le_trans (by omega : 2*c.den ≤ p) (Nat.lt_two_pow_self.le)
  apply le_trans _ (reciprocal_den_le hc)
  change 2 * (1 / (2 : ℚ)^p) ≤ _
  rw [← mul_div_assoc, mul_one, div_le_div_iff₀ (by positivity) (by exact_mod_cast c.pos), one_mul]
  exact_mod_cast size

local notation "leastCFL" => (1 / (10^32 - 1) : ℚ)

private theorem operationPair_step_antitone {p q : ℕ} (le : p ≤ q) :
    (operationPair q).lam ≤ (operationPair p).lam :=
  mul_le_mul_of_nonneg_left (one_div_le_one_div_of_le (by positivity)
    (pow_le_pow_right₀ (by norm_num : (1 : ℚ) ≤ 2) le)) (by norm_num)

theorem operationPair_decoded_bound {p : ℕ} (hp : 108 ≤ p) {bytes : List ℕ} {c : ℚ}
    (decoded : unpackProposal bytes = some c) :
    (operationPair p).lam ≤ leastCFL ∧ leastCFL ≤ c := by
  obtain ⟨pos, _, den, _⟩ := (unpackProposal_iff _ _).mp decoded
  refine ⟨(operationPair_step_antitone hp).trans (by decide +kernel), ?_⟩
  apply le_trans _ (reciprocal_den_le pos)
  apply one_div_le_one_div_of_le (by exact_mod_cast c.pos)
  norm_num
  exact_mod_cast (by omega : c.den ≤ 99999999999999999999999999999999)

/-- At each such precision the same pair works for all decoded bounds. -/
theorem operationPair_decoded {p : ℕ} (hp : 108 ≤ p) {bytes : List ℕ} {c : ℚ}
    (decoded : unpackProposal bytes = some c) :
    let s : Claim := ⟨Paper.localFlux, c⟩
    checkRounded p s (operationPair p) = true ∧ check s (operationPair p) = false := by
  have h : 3 ≤ p := by omega
  obtain ⟨step, bound⟩ := operationPair_decoded_bound hp decoded
  exact ⟨(operationPair_checkRounded_iff h c).mpr (step.trans bound), operationPair_check h c⟩

theorem operationPair_boundary :
    let s : Claim := ⟨Paper.localFlux, leastCFL⟩
    unpackProposal (proposalBytes leastCFL) = some leastCFL ∧ s.holds ∧
    checkRounded 107 s (operationPair 107) = false ∧
    checkRounded 108 s (operationPair 108) = true := by
  have decoded : unpackProposal (proposalBytes leastCFL) = some leastCFL :=
    unpackProposal_proposalBytes (by decide +kernel) (by decide +kernel) (by decide +kernel)
  refine ⟨decoded, (local_holds_iff _).mpr (by decide +kernel), Bool.eq_false_iff.mpr ?_,
    (operationPair_decoded le_rfl decoded).1⟩
  intro hit
  have small : leastCFL < (operationPair 107).lam := by decide +kernel
  exact small.not_ge ((operationPair_checkRounded_iff (by decide : 3 ≤ 107) leastCFL).mp hit)

/-- Sharp only for operationPair in the range p ≥ 3. -/
theorem operationPair_all_decoded_iff {p : ℕ} (hp : 3 ≤ p) :
    (∀ (bytes : List ℕ) (c : ℚ), unpackProposal bytes = some c →
      checkRounded p ⟨Paper.localFlux, c⟩ (operationPair p) = true) ↔ 108 ≤ p := by
  constructor
  · intro all
    by_contra! small
    have hit := all _ _ operationPair_boundary.1
    have le := (operationPair_checkRounded_iff hp _).mp hit
    have step := operationPair_step_antitone (by omega : p ≤ 107)
    have bad := (operationPair_checkRounded_iff (by decide : 3 ≤ 107) _).mpr (step.trans le)
    exact (Bool.eq_false_iff.mp operationPair_boundary.2.2.1) bad
  · exact fun large _ _ decoded => (operationPair_decoded large decoded).1

end NumSpec.Edge
