namespace NumSpec.Pick.Examples

private def nonnegative : Option Rays.Line → Bool
  | none => false
  | some (u, v) => decide (0 ≤ u ∧ 0 ≤ v)

private theorem good_of_nonnegative {f : Flux}
    (h : ∀ rev i j first, nonnegative (Sectors.coefficients f rev i j first) = true) :
    Good f := by
  intro rev i j first
  specialize h rev i j first
  cases hc : Sectors.coefficients f rev i j first with
  | none => simp [hc, nonnegative] at h
  | some l =>
    rw [hc] at h
    exact ⟨l.1, l.2, rfl, of_decide_eq_true h⟩

theorem local_good : Good Paper.localFlux := by
  apply good_of_nonnegative
  decide +kernel

-- Both signs at magnitude one attain three. The first wins the tie.
theorem local_tie :
    (atCenter Paper.localFlux false true).M = 3 ∧
    (atCenter Paper.localFlux true true).M = 3 ∧
    (select Paper.localFlux).i = false ∧ (select Paper.localFlux).e = true ∧
    (select Paper.localFlux).M = 3 := by decide +kernel

def challenge : Flux :=
  let z := Flux.sub .L .L
  .scale (1/2) (.add (.add (.square (.max .L z)) (.square (.max (.sub z .R) z)))
    (.square (.max (.sub .L (.max .R z)) z)))

theorem challenge_good : Good challenge := by
  apply good_of_nonnegative
  decide +kernel

theorem challenge_result :
    (select challenge).i = true ∧ (select challenge).e = true ∧
    (select challenge).M = 2 := by decide +kernel

example : Center.lower Paper.localFlux (1/3) = true := by
  simpa only [local_tie.2.2.2.2] using lower local_good (positive local_good (by decide +kernel))

example : Center.lower challenge (1/2) = true := by
  simpa only [challenge_result.2.2] using lower challenge_good (positive challenge_good (by decide +kernel))

#print axioms local_good
#print axioms local_tie
#print axioms challenge_good
#print axioms challenge_result

end NumSpec.Pick.Examples
