namespace NumSpec.Language

theorem localFlux_mem : Quadratic Paper.localFlux :=
  .sub (.scale (1/4) (.add (.square (.atom .L)) (.square (.atom .R))))
    (.scale (1/2) (.mul (.atom (.max (.abs .L) (.abs .R))) (.sub (.atom .R) (.atom .L))))

theorem challenge_mem : Quadratic Center.Challenge.flux :=
  .scale (1/2) (.add
    (.add (.square (.atom (.max .L .zero))) (.square (.atom (.max (.neg .R) .zero))))
    (.square (.posSub .L (.max .R .zero))))

theorem localFlux_consistent : ∀ x : ℝ, eval x x Paper.localFlux = x ^ 2 / 2 :=
  localFlux_mem.resolved.consistency_iff.mp (by decide +kernel)

theorem challenge_consistent : ∀ x : ℝ, eval x x Center.Challenge.flux = x ^ 2 / 2 :=
  challenge_mem.resolved.consistency_iff.mp (by decide +kernel)

theorem signedSquare_mem : Quadratic signedSquare :=
  .scale (1/2) (.mul (.atom .L) (.atom (.abs .L)))

theorem signedSquare_inconsistent : ¬ ∀ x : ℝ, eval x x signedSquare = x ^ 2 / 2 := by
  intro h
  have hn := (signedSquare_mem.resolved.consistency_iff.mpr h).2
  rw [signedSquare_samples.2] at hn
  norm_num at hn

/-- On L ≥ R ≥ 0 the inner difference has generator values 1 and -1. -/
def crossing : Flux := .square (.abs (.sub .L (.scale 2 .R)))

theorem crossing_unresolved : ¬ Resolved crossing := by
  intro h
  obtain ⟨u, v, huv⟩ := h false true true true
  have miss : Sectors.coefficients crossing false true true true = none := by decide +kernel
  rw [miss] at huv
  contradiction

#print axioms localFlux_mem
#print axioms challenge_mem
#print axioms localFlux_consistent
#print axioms challenge_consistent
#print axioms signedSquare_mem
#print axioms signedSquare_inconsistent
#print axioms crossing_unresolved

end NumSpec.Language
