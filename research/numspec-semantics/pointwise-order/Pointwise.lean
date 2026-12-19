/-! Pointwise detection by a fixed countable family of one-query policies. -/

namespace NumSpec.Adaptive.Order

open Rigidity MeasureTheory ProbabilityTheory
open Text.Optimal (meaning)
open scoped ENNReal

private theorem checked_half {bytes : List ℕ} {t : Text.Tree .expr} {d : Rays.Certificate}
    {b : Bool} (decoded : Decode.decode bytes = some (true, t))
    (certified : Pipeline.run bytes = .certified d (some b)) :
    Pipeline.Spec bytes d (some b) true t ∧ (b = true ↔ File.proposed t) := by
  obtain ⟨flag, s, spec⟩ := Pipeline.sound certified
  cases Option.some.inj (spec.decoded.symm.trans decoded)
  have verdict : ∃ b', some b = some b' ∧ (b' = true ↔ File.proposed t) := spec.verdict
  obtain ⟨b', eq, iff⟩ := verdict
  exact ⟨spec, (Option.some.inj eq) ▸ iff⟩

/-- Each checked false proposal fails at some index of the fixed rational enumeration. -/
theorem exists_rejecting_probe {bytes : List ℕ} {t : Text.Tree .expr} {d : Rays.Certificate}
    (decoded : Decode.decode bytes = some (true, t))
    (certified : Pipeline.run bytes = .certified d (some false)) :
    ∃ n, answer (meaning t) (probeQuery n) = false := by
  obtain ⟨spec, verdict⟩ := checked_half decoded certified
  have small : (d.radius : ℝ) < 1/2 := by
    apply lt_of_not_ge
    intro le
    exact Bool.false_ne_true (verdict.mpr fun lam hl =>
      (spec.sharp _ lam (by norm_num) hl).mpr le)
  obtain ⟨u, v, ord, left, right, drop⟩ := spec.counterexample _ small (1/2) (by norm_num)
  rw [File.update_eq, File.update_eq] at drop
  have half : ((1/2 : ℚ) : ℝ) = 1/2 := by norm_num
  rw [← half] at left right drop
  obtain ⟨a, b, accepted⟩ := fixed_ratio_witness ⟨t.compile, 1/2⟩ (1/2) (by norm_num)
    u v left right ord drop
  obtain ⟨n, hit⟩ := probe_covers t.compile a b accepted
  refine ⟨n, (probe_answer t n).mpr ?_⟩
  rw [hit]
  exact accepted

/-- Perfect acceptance of checked true proposals forces checked false acceptance
arbitrarily close to one under the same law. -/
theorem false_acceptance_cofinal {Ω : Type*} [MeasurableSpace Ω]
    (π : Ω → Policy Query Bool Bool) (μ : Measure Ω) [IsProbabilityMeasure μ]
    (perfect : ∀ (bytes : List ℕ) (t : Text.Tree .expr) (d : Rays.Certificate),
      Decode.decode bytes = some (true, t) → Pipeline.run bytes = .certified d (some true) →
      Yes π (meaning t) = Set.univ)
    (α : ℝ≥0∞) (ha : α < 1) :
    ∃ (bytes : List ℕ) (t : Text.Tree .expr) (d : Rays.Certificate),
      Decode.decode bytes = some (true, t) ∧ Pipeline.run bytes = .certified d (some false) ∧
      α < μ (Yes π (meaning t)) := by
  by_contra none
  obtain ⟨bytes, t, d, _, decoded, certified, _, sharp⟩ := half_file
  have half := (sharp (1/2) (by norm_num)).mpr le_rfl
  have upper := acceptance_le π μ (α := α) (fun bs s c hd hc =>
    le_of_not_gt fun gt => none ⟨bs, s, c, hd, hc, gt⟩) half
  rw [perfect bytes t d decoded certified, measure_univ] at upper
  exact ha.not_ge upper

/-- One probability law and one rational enumeration work for every checked proposal.
Each false file loses positive mass, with supremum of acceptance still one. -/
theorem pointwise_separation :
    ∃ (μ : Measure ℕ) (π : ℕ → Policy Query Bool Bool),
      IsProbabilityMeasure μ ∧ (∀ n : ℕ, 0 < μ {n}) ∧
      (∀ n, (probeQuery n).lam = 1/2 ∧
        ∀ F, Run (π n) (answer F) [probeQuery n] (answer F (probeQuery n))) ∧
      (∀ F, MeasurableSet (Yes π F)) ∧
      (∀ (bytes : List ℕ) (t : Text.Tree .expr) (d : Rays.Certificate),
        Decode.decode bytes = some (true, t) → Pipeline.run bytes = .certified d (some true) →
        Yes π (meaning t) = Set.univ) ∧
      (∀ (bytes : List ℕ) (t : Text.Tree .expr) (d : Rays.Certificate),
        Decode.decode bytes = some (true, t) → Pipeline.run bytes = .certified d (some false) →
        μ (Yes π (meaning t)) < 1) ∧
      ∀ α : ℝ≥0∞, α < 1 → ∃ (bytes : List ℕ) (t : Text.Tree .expr) (d : Rays.Certificate),
        Decode.decode bytes = some (true, t) ∧ Pipeline.run bytes = .certified d (some false) ∧
        α < μ (Yes π (meaning t)) := by
  have pos : (0 : ℝ) < 1/2 := by norm_num
  have lt : (1/2 : ℝ) < 1 := by norm_num
  let μ := geometricMeasure pos lt.le
  haveI prob : IsProbabilityMeasure μ := isProbabilityMeasure_geometricMeasure pos lt.le
  have mass (n : ℕ) : 0 < μ {n} := by
    rw [show μ = (geometricPMF pos lt.le).toMeasure from rfl,
      PMF.toMeasure_apply_singleton _ _ (measurableSet_singleton n)]
    exact ENNReal.ofReal_pos.mpr (geometricPMFReal_pos pos lt)
  let π : ℕ → Policy Query Bool Bool := fun n history =>
    match history with
    | [] => .inl (probeQuery n)
    | (_, bit) :: _ => .inr bit
  have run (n : ℕ) (F : ℝ → ℝ → ℝ) :
      Run (π n) (answer F) [probeQuery n] (answer F (probeQuery n)) :=
    .ask rfl (.done rfl)
  have perfect : ∀ (bytes : List ℕ) (t : Text.Tree .expr) (d : Rays.Certificate),
      Decode.decode bytes = some (true, t) → Pipeline.run bytes = .certified d (some true) →
      Yes π (meaning t) = Set.univ := by
    intro bytes t d hd hc
    have half : UnderCFL (meaning t) (1/2) := (checked_half hd hc).2.mp rfl
    apply Set.eq_univ_of_forall
    intro n
    have pass := (answer_true_iff (F := meaning t) (probeQuery n)).mpr
      (half _ (probeQuery n).positive _ _ (probeQuery n).left (probeQuery n).right (probeQuery n).le)
    exact ⟨[probeQuery n], pass ▸ run n (meaning t)⟩
  refine ⟨μ, π, prob, mass, fun n => ⟨probeQuery_lam n, run n⟩,
    fun _ => .of_discrete, perfect, ?_, false_acceptance_cofinal π μ perfect⟩
  intro bytes t d hd hc
  obtain ⟨n, fail⟩ := exists_rejecting_probe hd hc
  have rejects : {n} ⊆ (Yes π (meaning t))ᶜ := by
    apply Set.singleton_subset_iff.mpr
    rintro ⟨xs, yes⟩
    exact Bool.false_ne_true (fail.symm.trans ((run n (meaning t)).unique yes).2)
  have loss := (mass n).trans_le (measure_mono rejects)
  exact lt_of_le_of_ne prob_le_one fun eq =>
    loss.ne' ((prob_compl_eq_zero_iff .of_discrete).mpr eq)

end NumSpec.Adaptive.Order
