namespace NumSpec.Edge

local notation "N₀" => (8164965809277261 : ℕ)

/-- The sharp cutoff at height k + 1 for k ≥ 2. -/
def probeHeightCutoff (k : ℕ) : ℚ :=
  (k : ℚ) ^ 2 / (3 * k ^ 2 - 2)

def minHeightLevels : List ℚ :=
  let n : ℚ := N₀
  let x := (n - 1) / n
  [-x, x, n / (n + 1)]

theorem minHeightLevels_height : HeightBound minHeightLevels 8164965809277262 :=
  height_three (n := N₀) (by decide)

theorem minHeightLevels_card : minHeightLevels.toFinset.card = 3 := by decide +kernel

theorem minHeightLevels_iff (c : ℚ) :
    HoldsOn ⟨Paper.localFlux, c⟩ minHeightLevels ↔ c ≤ probeHeightCutoff N₀ :=
  local_height_iff (n := N₀) (by decide) minHeightLevels_height
    (by simp [minHeightLevels]) (by simp [minHeightLevels]) (by simp [minHeightLevels]) c

theorem minHeightLevels_captures : CapturesLocal minHeightLevels := by
  intro arg c decoded
  constructor
  · intro pass
    apply (local_holds_iff c).mpr
    by_contra! fail
    have den := ((unpackProposal_iff _ _).mp decoded).2.2.1
    have gap : (1 + 1 / refutationLimit) / 3 ≤ c := by
      rw [div_le_iff₀ (by norm_num), mul_comm]
      exact refutation_gap den fail
    have strict : probeHeightCutoff N₀ < (1 + 1 / refutationLimit) / 3 := by
      decide +kernel
    exact (strict.trans_le gap).not_ge ((minHeightLevels_iff c).mp pass)
  · exact fun global lam hl u v _ _ => global lam hl (toReal u) (toReal v)

def heightProposal : ℚ :=
  33333333333333333333333333333333 / 99999999999999999999999999999998

/-- The same decoded proposal escapes every list of smaller height, of any length. -/
theorem heightProposal_missed {xs : List ℚ} (height : HeightBound xs 8164965809277261) :
    unpackProposal (proposalBytes heightProposal) = some heightProposal ∧
      HoldsOn ⟨Paper.localFlux, heightProposal⟩ xs ∧
      ¬ (⟨Paper.localFlux, heightProposal⟩ : Claim).holds := by
  refine ⟨unpackProposal_proposalBytes (by decide +kernel) (by decide +kernel)
    (by decide +kernel), ?_, ?_⟩
  · have bound : heightProposal ≤ probeHeightCutoff (N₀ - 1) := by decide +kernel
    exact local_height_safe (n := N₀ - 1) (by decide) height bound
  · rw [local_holds_iff]
    decide +kernel

theorem capturesLocal_height_isLeast :
    IsLeast {H : ℕ | ∃ xs, CapturesLocal xs ∧ HeightBound xs H} 8164965809277262 := by
  refine ⟨⟨minHeightLevels, minHeightLevels_captures, minHeightLevels_height⟩, ?_⟩
  rintro H ⟨xs, captures, height⟩
  by_contra! small
  obtain ⟨decoded, pass, fail⟩ := heightProposal_missed (height.mono (Nat.le_of_lt_succ small))
  exact fail ((captures _ _ decoded).mp pass)

theorem capturesLocal_sixteen_digits :
    ∃ xs, CapturesLocal xs ∧ xs.toFinset.card = 3 ∧ HeightBound xs (10^16 - 1) :=
  ⟨minHeightLevels, minHeightLevels_captures, minHeightLevels_card,
    minHeightLevels_height.mono (by decide)⟩

theorem no_capturesLocal_fifteen_digits :
    ¬ ∃ xs, CapturesLocal xs ∧ HeightBound xs (10^15 - 1) := by
  intro small
  exact (by decide : ¬ 8164965809277262 ≤ (10^15 - 1 : ℕ))
    (capturesLocal_height_isLeast.2 small)

end NumSpec.Edge
