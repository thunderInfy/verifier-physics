namespace NumSpec.RealProbes

open Identify (Promise Positive Agree Distinguishes)

/-- In particular the eight sector probes are all distinct. -/
theorem encard_probes : (Set.range probe).encard = 8 := by
  apply le_antisymm _ (eight_le_encard probe_distinguishes)
  simpa only [ENat.card_eq_coe_fintype_card, sector_card, Nat.cast_ofNat] using
    encard_range_le probe

theorem identification_minimum :
    IsLeast (Set.encard '' {S | Distinguishes S}) 8 := by
  refine ⟨⟨Set.range probe, probe_distinguishes, encard_probes⟩, ?_⟩
  rintro _ ⟨S, h, rfl⟩
  exact eight_le_encard h

theorem eight_suffice : ∃ S : Fin 8 → ℝ × ℝ, Distinguishes (Set.range S) := by
  let e := (Fintype.equivFinOfCardEq sector_card).symm
  exact ⟨probe ∘ e, (e.surjective.range_comp probe).symm ▸ probe_distinguishes⟩

theorem range_lt_eight {n : ℕ} (hn : n < 8) (S : Fin n → ℝ × ℝ) :
    (Set.range S).encard < 8 := by
  apply lt_of_le_of_lt (encard_range_le S)
  rw [ENat.card_eq_coe_fintype_card, Fintype.card_fin]
  exact_mod_cast hn

theorem not_distinguishes {n : ℕ} (hn : n < 8) (S : Fin n → ℝ × ℝ) :
    ¬ Distinguishes (Set.range S) :=
  fun h => (range_lt_eight hn S).not_ge (eight_le_encard h)

theorem eight_le_length (L : List (ℝ × ℝ)) (h : Distinguishes (Set.range L.get)) :
    8 ≤ L.length :=
  le_of_not_gt fun hn => not_distinguishes hn L.get h

/-- The answers of the local Rusanov flux force a positive CFL bound for every match. -/
def CertifiesLocal (S : Set (ℝ × ℝ)) : Prop :=
  ∀ g : Flux, Promise g → Agree S g Paper.localFlux → Positive g

theorem certifiesLocal_iff (S : Set (ℝ × ℝ)) : CertifiesLocal S ↔ Distinguishes S := by
  have hp : Positive Paper.localFlux := by
    refine ⟨1/3, by norm_num, (Join.Examples.local_third.1 _ (by norm_num)).mpr ?_⟩
    norm_num
  exact (Identify.positive_iff_distinguishes Identify.local_promise S).trans
    (and_iff_right hp)

theorem local_minimum : IsLeast (Set.encard '' {S | CertifiesLocal S}) 8 := by
  simpa only [certifiesLocal_iff] using identification_minimum

/-- Even the specific local answers on any shorter sequence allow sharp radius zero. -/
theorem matching_sharp_zero {n : ℕ} (hn : n < 8) (S : Fin n → ℝ × ℝ) :
    ∃ g : Flux, Promise g ∧ Agree (Set.range S) g Paper.localFlux ∧ Join.Sharp g 0 := by
  obtain ⟨_, _, ha, hb, agree, ne⟩ := ambiguity_of_lt_eight (range_lt_eight hn S)
  exact Identify.sharp_zero_of_ambiguity Identify.local_promise ha hb agree ne

#print axioms encard_probes
#print axioms identification_minimum
#print axioms eight_suffice
#print axioms range_lt_eight
#print axioms not_distinguishes
#print axioms eight_le_length
#print axioms certifiesLocal_iff
#print axioms local_minimum
#print axioms matching_sharp_zero

end NumSpec.RealProbes
