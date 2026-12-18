namespace NumSpec.File

namespace Submitted

def original := "(uL^2+uR^2)/4-max(abs(uL),abs(uR))*(uR-uL)/2"

/-- Pin even punctuation erased by compilation. -/
theorem spelling : word = original.toList.map Char.toNat := by decide +kernel

theorem exactFile : bytes = layout (original.toList.map Char.toNat) := by
  obtain ⟨_, h⟩ := sound accepted
  rw [← spelling, h.spelled, h.exactFile]

theorem radius_eq : (cert.radius : ℝ) = 1 / 3 := by norm_num [cert]

theorem refuted : ∃ t, Certified bytes word cert t ∧ ¬ proposed t := by
  obtain ⟨t, h⟩ := sound accepted
  refine ⟨t, h, ?_⟩
  rw [h.claim, radius_eq]
  norm_num

/-- Compare the computed translation with the bridge only after certification. -/
theorem translation : Text.translate (word.map Char.ofNat) = some Paper.localFlux := by rfl

theorem independent_step {c lam : ℝ} (hc : 0 ≤ c) (hl : 0 < lam) :
    (∀ u v : Triple ℝ, inBox lam c u → inBox lam c v → ordered u v →
      IndependentTargetFull.H lam u ≤ IndependentTargetFull.H lam v) ↔
      c ≤ (cert.radius : ℝ) := by
  obtain ⟨t, h⟩ := sound accepted
  have ht := Option.some.inj (h.translated.symm.trans translation)
  simpa only [step, update_eq, ht, Paper.update_eq] using h.sharp c lam hc hl

theorem target_i : IndependentTargetFull.target_i := by
  intro c hc le lam hl
  apply (independent_step hc.le hl).mpr
  rwa [radius_eq]

theorem target_ii : IndependentTargetFull.target_ii := by
  intro c hc gt lam hl
  rw [← radius_eq] at gt
  have failure := mt (independent_step hc.le hl).mp (not_le.mpr gt)
  simp only [not_forall, not_le] at failure
  obtain ⟨u, v, hu, hv, ho, hd⟩ := failure
  exact ⟨u, v, ho, hu, hv, hd⟩

#print axioms spelling
#print axioms exactFile
#print axioms refuted
#print axioms translation
#print axioms independent_step
#print axioms target_i
#print axioms target_ii

end Submitted

namespace Synthetic

def altered := Submitted.original ++ "+(uL+abs(uL))*(uL-uR)/8"

theorem certified :
    bytes = layout (altered.toList.map Char.toNat) ∧
    ∃ t, Certified bytes word cert t ∧
      ∀ c lam : ℝ, 0 ≤ c → 0 < lam → (step t c lam ↔ c ≤ 4/15) := by
  have spelling : word = altered.toList.map Char.toNat := by decide +kernel
  have radius_eq : (cert.radius : ℝ) = 4 / 15 := by norm_num [cert]
  obtain ⟨t, h⟩ := sound accepted
  refine ⟨?_, t, h, ?_⟩
  · rw [← spelling, h.spelled, h.exactFile]
  · simpa only [radius_eq] using h.sharp

#print axioms certified

end Synthetic
end NumSpec.File
