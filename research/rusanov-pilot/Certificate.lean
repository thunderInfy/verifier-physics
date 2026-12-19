namespace RusanovPilot.Certificate
open NumSpec

theorem sharp : RusanovPilot.Sharp := by
  obtain ⟨t, d, hs, hf, hr, _, _⟩ := NumSpec.Pipeline.Input.paper
  intro c hc lam hl
  have h := hs.sharp c lam hc hl
  simp only [File.step, File.update_eq, hf, Paper.update_eq, hr] at h
  push_cast at h
  exact h

theorem positive : RusanovPilot.Positive := by
  intro lam hl
  exact (sharp (1/3) (by norm_num) lam hl).mpr le_rfl

-- Transport both box checks, the order and the strict drop for the supplied pair.
theorem pair : RusanovPilot.Pair := by
  have h := (NumSpec.check_iff Paper.spec Paper.witness).mp Paper.accepted
  simp only [Paper.spec, Paper.witness, toReal, Paper.update_eq] at h
  push_cast at h
  exact h.2

end RusanovPilot.Certificate

example : RusanovPilot.Sharp := RusanovPilot.Certificate.sharp
example : RusanovPilot.Positive := RusanovPilot.Certificate.positive
example : RusanovPilot.Pair := RusanovPilot.Certificate.pair

#print axioms RusanovPilot.Certificate.sharp
#print axioms RusanovPilot.Certificate.positive
#print axioms RusanovPilot.Certificate.pair
