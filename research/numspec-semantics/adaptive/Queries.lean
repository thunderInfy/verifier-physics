namespace NumSpec.Adaptive

/-- Exact point evaluation is the policy's only access to the flux. -/
noncomputable def oracle (f : Flux) (x : ℝ × ℝ) : ℝ := eval x.1 x.2 f

/-- Every terminating local run is also a run on an arbitrarily close flux
    with sharp radius zero. The list includes repeated queries in their original order. -/
theorem matching_run {Z : Type*} {π : Policy (ℝ × ℝ) ℝ Z} {xs : List (ℝ × ℝ)} {z : Z}
    (run : Run π (oracle Paper.localFlux) xs z) {ε : ℝ} (hε : 0 < ε) :
    Admissible Paper.localFlux ∧ Join.Sharp Paper.localFlux (1/3) ∧
    ∃ g : Flux, Admissible g ∧ Join.Sharp g 0 ∧ CloseOnUnitBox g Paper.localFlux ε ∧
      (∀ x ∈ xs, oracle Paper.localFlux x = oracle g x) ∧ Run π (oracle g) xs z := by
  obtain ⟨g, hg, sharp, close, eq⟩ := close_sample xs hε
  have agree : ∀ x ∈ xs, oracle Paper.localFlux x = oracle g x :=
    fun x hx => (eq x hx).symm
  exact ⟨local_admissible, Join.Examples.local_third, g, hg, sharp, close, agree,
    run.replay agree⟩

def HasPositiveBound (f : Flux) : Prop :=
  ∃ c : ℝ, 0 < c ∧ MonotoneUnderCFL f c

theorem local_positive : HasPositiveBound Paper.localFlux := by
  have pos : 0 < ((1/3 : ℚ) : ℝ) := by norm_num
  exact ⟨_, pos, (Join.Examples.local_third.1 _ pos.le).mpr le_rfl⟩

/-- Soundness only constrains runs returning true. -/
def SoundYes (π : Policy (ℝ × ℝ) ℝ Bool) : Prop :=
  ∀ f : Flux, Admissible f → ∀ xs, Run π (oracle f) xs true → HasPositiveBound f

theorem no_sound_yes {π : Policy (ℝ × ℝ) ℝ Bool} (sound : SoundYes π)
    (xs : List (ℝ × ℝ)) : ¬ Run π (oracle Paper.localFlux) xs true := by
  intro run
  obtain ⟨_, _, g, hg, sharp, _, _, same⟩ := matching_run run zero_lt_one
  obtain ⟨c, hc, mono⟩ := sound g hg xs same
  have le := (sharp.1 c hc.le).mp mono
  rw [Rat.cast_zero] at le
  exact hc.not_ge le

#print axioms matching_run
#print axioms local_positive
#print axioms no_sound_yes

end NumSpec.Adaptive
