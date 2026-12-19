namespace NumSpec.Edge

/-- The largest allowed denominator is a multiple of three. -/
theorem heightProposal_le_of_false {arg : List ℕ} {c : ℚ}
    (decoded : unpackProposal arg = some c) (fail : ¬ (⟨Paper.localFlux, c⟩ : Claim).holds) :
    heightProposal ≤ c := by
  have den := ((unpackProposal_iff _ _).mp decoded).2.2.1
  have hc := lt_of_not_ge (mt (local_holds_iff c).mpr fail)
  have hd : 0 < (c.den : ℚ) := by exact_mod_cast c.pos
  rw [← Rat.num_div_den c, div_lt_div_iff₀ (by norm_num) hd, one_mul, mul_comm] at hc
  have strict : (c.den : ℤ) < 3 * c.num := by exact_mod_cast hc
  have cross : (99999999999999999999999999999999 : ℤ) * c.den ≤
      c.num * (3 * 99999999999999999999999999999998) := by
    -- At the cap the integral gap is at least three. Below it one suffices.
    by_cases full : (c.den : ℤ) = 99999999999999999999999999999999 <;> omega
  have height : heightProposal =
      99999999999999999999999999999999 / (3 * 99999999999999999999999999999998) := by
    decide +kernel
  rw [height, ← Rat.num_div_den c, div_le_div_iff₀ (by norm_num) hd]
  exact_mod_cast cross

theorem heightProposal_isLeast_false :
    IsLeast {c : ℚ | (∃ arg, unpackProposal arg = some c) ∧
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds} heightProposal := by
  obtain ⟨decoded, _, fail⟩ := heightProposal_missed (xs := []) (by simp [HeightBound])
  refine ⟨⟨⟨_, decoded⟩, fail⟩, ?_⟩
  rintro c ⟨⟨arg, input⟩, falseClaim⟩
  exact heightProposal_le_of_false input falseClaim

def denominatorWitness : Witness :=
  let x : ℚ := 97435897435897435897435897435896
  let y := x + 1
  ⟨13 / (39 * x + 1), (-x, x, -x), (-x, y, -x)⟩

theorem denominatorWitness_fields :
    let w := denominatorWitness
    CompactStates w.u ∧ CompactStates w.v ∧ w.lam.num.natAbs = 13 ∧
      w.lam.den = 3799999999999999999999999999999945 := by
  decide +kernel

theorem denominatorWitness_guards :
    let w := denominatorWitness
    0 < w.lam ∧ inBox w.lam heightProposal w.u ∧ inBox w.lam heightProposal w.v ∧
      ordered w.u w.v := by
  decide +kernel

theorem denominatorWitness_coarse_failure :
    let w := denominatorWitness
    let c := (1 + 1 / refutationLimit) / 3
    inBox w.lam c w.u ∧ c < w.lam * |w.v.2.1| ∧ ¬ inBox w.lam c w.v := by
  decide +kernel

local notation "denOutU" => H Paper.localFlux denominatorWitness.lam denominatorWitness.u
local notation "denOutV" => H Paper.localFlux denominatorWitness.lam denominatorWitness.v

theorem denominatorWitness_drop :
    denOutU - denOutV = 12 / (denominatorWitness.lam.den : ℚ) ∧
      1 < 2^108 * (denOutU - denOutV) := by
  decide +kernel

theorem denominatorWitness_output_lt {p : ℕ} (hp : 105 ≤ p) :
    proposalIndex p denOutV < proposalIndex p denOutU := by
  rcases hp.eq_or_lt with rfl | gt
  · decide +kernel
  by_cases next : p = 106
  · subst p
    decide +kernel
  have scale : (2 : ℚ)^108 ≤ 2^(p+1) := pow_le_pow_right₀ (by decide) (by omega)
  have gap : 1 < 2^(p+1) * (denOutU - denOutV) :=
    denominatorWitness_drop.2.trans_le (mul_le_mul_of_nonneg_right scale (by decide +kernel))
  rw [mul_sub] at gap
  unfold proposalIndex
  rw [← Int.add_one_le_iff, ← Int.floor_add_one]
  apply Int.floor_mono
  linarith only [gap]

theorem denominatorWitness_checkOutput_iff {p : ℕ} (hp : 105 ≤ p) {arg : List ℕ} {c : ℚ}
    (decoded : unpackProposal arg = some c) :
    checkOutput p ⟨Paper.localFlux, c⟩ denominatorWitness = true ↔
      ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  refine ⟨checkOutput_sound, fun fail => ?_⟩
  have gap := heightProposal_le_of_false decoded fail
  have widen {r : ℚ} {t : Triple ℚ} (h : inBox r heightProposal t) : inBox r c t :=
    ⟨h.1.trans gap, h.2.1.trans gap, h.2.2.trans gap⟩
  obtain ⟨pos, hu, hv, ord⟩ := denominatorWitness_guards
  rw [checkOutput, decide_eq_true_eq]
  exact ⟨pos, widen hu, widen hv, ord, denominatorWitness_output_lt hp⟩

end NumSpec.Edge
