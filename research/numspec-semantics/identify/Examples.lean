namespace NumSpec.Identify

theorem local_promise : Promise Paper.localFlux :=
  ⟨Language.localFlux_mem, Language.localFlux_consistent⟩

/-- The very same rational answers are compatible with both sharp radii. -/
theorem matching_sharp_radii {n : ℕ} (hn : n < 14) (S : Fin n → ℚ × ℚ) :
    ∃ f g : Flux, Promise f ∧ Promise g ∧
      (∀ i, eval (S i).1 (S i).2 g = eval (S i).1 (S i).2 f) ∧
      Join.Sharp f (1/3) ∧ Join.Sharp g 0 := by
  obtain ⟨g, hg, hc, he, bad⟩ := QueryLower.indistinguishable hn S
  exact ⟨Paper.localFlux, g, local_promise, ⟨hg, hc⟩, he, Join.Examples.local_third,
    sharp_zero_of_violations bad⟩

/-- The diagonal supplies the other endpoint of a strict decrease for free. -/
theorem one_answer_forces_zero {f : Flux} (hf : Promise f)
    (he : eval (-1 : ℚ) 0 f = 1/4) : Join.Sharp f 0 := by
  have hs := eval_cast (-1) 0 f
  rw [he] at hs
  apply sharp_zero_of_drop hf (a := -1) (b := 0) (z := 0) (by norm_num)
  rw [hf.2 0]
  norm_num at hs ⊢
  linarith only [hs]

def central : Flux := .scale (1/4) (.add (.square .L) (.square .R))

theorem central_witness : Promise central ∧ eval (-1 : ℚ) 0 central = 1/4 := by
  have h : Language.Quadratic central :=
    .scale (1/4) (.add (.square (.atom .L)) (.square (.atom .R)))
  exact ⟨⟨h, h.resolved.consistency_iff.mp (by decide +kernel)⟩, by decide +kernel⟩

theorem empty_cannot_force_zero (f : Flux) :
    ¬ ∀ g : Flux, Promise g → Agree ∅ g f → Join.Sharp g 0 := by
  intro cert
  have hz := cert Paper.localFlux local_promise (fun _ _ h => False.elim h)
  apply not_positive_of_sharp_zero hz
  refine ⟨1/3, by norm_num, (Join.Examples.local_third.1 _ (by norm_num)).mpr ?_⟩
  norm_num

#print axioms local_promise
#print axioms matching_sharp_radii
#print axioms one_answer_forces_zero
#print axioms central_witness
#print axioms empty_cannot_force_zero

end NumSpec.Identify
