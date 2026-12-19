namespace NumSpec.Density

open Adaptive (Admissible CloseOnUnitBox Policy Run SoundYes oracle)

variable {f : Flux}

/-- The same finite run, including its output, occurs on a nearby zero-radius term. -/
theorem matching_run {Z : Type*} {π : Policy (ℝ × ℝ) ℝ Z} {xs : List (ℝ × ℝ)} {z : Z}
    (hf : Admissible f) (run : Run π (oracle f) xs z) {ε : ℝ} (hε : 0 < ε) :
    ∃ g : Flux, Admissible g ∧ Join.Sharp g 0 ∧ CloseOnUnitBox g f ε ∧
      (∀ x ∈ xs, oracle f x = oracle g x) ∧ Run π (oracle g) xs z := by
  obtain ⟨g, hg, sharp, close, eq⟩ := close_sample hf xs hε
  have agree : ∀ x ∈ xs, oracle f x = oracle g x := fun x hx => (eq x hx).symm
  exact ⟨g, hg, sharp, close, agree, run.replay agree⟩

/-- Soundness on all admissible terms precludes any terminating positive answer. -/
theorem no_sound_yes {π : Policy (ℝ × ℝ) ℝ Bool} (sound : SoundYes π)
    (hf : Admissible f) (xs : List (ℝ × ℝ)) : ¬ Run π (oracle f) xs true := by
  intro run
  obtain ⟨g, hg, sharp, _, _, same⟩ := matching_run hf run zero_lt_one
  obtain ⟨c, hc, mono⟩ := sound g hg xs same
  have le := (sharp.1 c hc.le).mp mono
  rw [Rat.cast_zero] at le
  exact hc.not_ge le

#print axioms matching_run
#print axioms no_sound_yes

end NumSpec.Density
