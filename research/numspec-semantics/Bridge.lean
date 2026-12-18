/- Append to Checker.lean and independent-target/full/target.lean in that order. -/

namespace NumSpec.Paper

theorem flux_eq (p q : ℝ) : eval p q localFlux = IndependentTargetFull.F p q := by
  unfold localFlux rusanov IndependentTargetFull.F IndependentTargetFull.f IndependentTargetFull.M
  simp only [eval]
  norm_num
  ring

theorem update_eq (lam : ℝ) (u : Triple ℝ) :
    H localFlux lam u = IndependentTargetFull.H lam u := by
  rcases u with ⟨a, b, d⟩
  simp [H, IndependentTargetFull.H, flux_eq]

/-- The fixed-bound monotonicity statement inside the independent target. -/
def independent (c : ℝ) : Prop :=
  ∀ lam : ℝ, 0 < lam → ∀ u v : Triple ℝ,
    u ∈ IndependentTargetFull.cflBox lam c → v ∈ IndependentTargetFull.cflBox lam c →
    IndependentTargetFull.componentwiseLE u v →
    IndependentTargetFull.H lam u ≤ IndependentTargetFull.H lam v

theorem independent_iff (c : ℝ) : MonotoneUnderCFL localFlux c ↔ independent c := by
  unfold MonotoneUnderCFL independent
  simp only [update_eq]
  rfl

/-- Identify the statement of part (i) without assuming its truth. -/
theorem target_i_iff : IndependentTargetFull.target_i ↔
    ∀ c : ℝ, 0 < c → c ≤ 1/3 → MonotoneUnderCFL localFlux c := by
  simp only [independent_iff]
  rfl

theorem independent_refuted : ¬ independent (1/2) := by
  apply mt (independent_iff (1/2)).mpr
  simpa [Claim.holds, spec] using refuted

#print axioms independent_iff
#print axioms target_i_iff
#print axioms independent_refuted

end NumSpec.Paper
