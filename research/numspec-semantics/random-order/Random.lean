/-! Randomized comparisons with a common seed law on checked Burgers files. -/

namespace NumSpec.Adaptive.Order

open Rigidity MeasureTheory
open Text.Optimal (meaning)
open scoped ENNReal

/-- The files are fixed before the policy, flux and run. Only the start of
the matching tail depends on the finite transcript. -/
theorem false_sequence :
    ∃ (bytes : ℕ → List ℕ) (t : ℕ → Text.Tree .expr) (d : ℕ → Rays.Certificate),
      (∀ n : ℕ, Decode.decode (bytes n) = some (true, t n) ∧
        Pipeline.run (bytes n) = .certified (d n) (some false) ∧
        meaning (t n) = Grid.flux (2 + 1 / (210 : ℝ)^(n+1)) ∧
        ((d n).radius : ℝ) = 1 / (2 + 1 / (210 : ℝ)^(n+1)) ∧
        (∀ c : ℝ, 0 < c → (UnderCFL (meaning (t n)) c ↔ c ≤ ((d n).radius : ℝ)))) ∧
      ∀ (π : Policy Query Bool Bool) (F : ℝ → ℝ → ℝ) (xs : List Query) (b : Bool),
        UnderCFL F (1/2) → Run π (answer F) xs b →
        ∃ N : ℕ, ∀ n ≥ N, (∀ q ∈ xs, answer F q = answer (meaning (t n)) q) ∧
          Run π (answer (meaning (t n))) xs b := by
  classical
  let W := fun n : ℕ => 2 + 1 / (210 : ℝ)^(n+1)
  obtain ⟨t, trees⟩ := Classical.axiomOfChoice fun n : ℕ =>
    Pipeline.order_file (Pipeline.order_weight (n+1)).1 (Pipeline.order_weight (n+1)).2
  obtain ⟨d, files⟩ := Classical.axiomOfChoice trees
  obtain ⟨bytes, checked⟩ := Classical.axiomOfChoice fun n => (files n).2.1 true
  have flux (n : ℕ) : meaning (t n) = Grid.flux (W n) := (files n).1
  refine ⟨bytes, t, d, ?_, ?_⟩
  · intro n
    obtain ⟨_, decoded, certified⟩ := checked n
    obtain ⟨_, _, _, radius, _, _, sharp⟩ := files n
    exact ⟨decoded, certified, flux n, radius, by rw [radius]; exact sharp⟩
  intro π F xs b half run
  let tests := (xs.map fun q => (q.lam, q.u, q.v)).toFinset
  have valid : ∀ lam u v, (lam, u, v) ∈ tests → 0 < lam ∧ inBox lam (1/2) u ∧
      inBox lam (1/2) v ∧ ordered u v := by
    intro lam u v h
    simp only [tests, List.mem_toFinset, List.mem_map, Prod.mk.injEq] at h
    obtain ⟨q, _, rfl, rfl, rfl⟩ := h
    exact ⟨q.positive, q.left, q.right, q.le⟩
  obtain ⟨h, hh, _, pass⟩ := Pipeline.order_suite_gap tests valid
  obtain ⟨N, close⟩ := Pipeline.order_weight_close (ε := h/2) (by positivity)
  refine ⟨N, ?_⟩
  intro n hn
  have small : W n < 2 + h/2 := by
    have powers : (210 : ℝ)^N ≤ 210^(n+1) :=
      pow_le_pow_right₀ (by norm_num) (hn.trans (Nat.le_succ n))
    exact lt_of_le_of_lt (add_le_add_right
      (one_div_le_one_div_of_le (by positivity) powers) _) close
  have agree : ∀ q ∈ xs, answer F q = answer (meaning (t n)) q := by
    intro q hq
    have mem : (q.lam, q.u, q.v) ∈ tests :=
      List.mem_toFinset.mpr (List.mem_map.mpr ⟨q, hq, rfl⟩)
    rw [flux n]
    exact ((answer_true_iff q).mpr (half _ q.positive _ _ q.left q.right q.le)).trans
      ((answer_true_iff q).mpr (pass (W n) (Pipeline.order_weight (n+1)).2 small _ _ _ mem)).symm
  exact ⟨agree, run.replay agree⟩

variable {Ω : Type*} (π : Ω → Policy Query Bool Bool)

/-- Acceptance requires a finite positive run. Other seeds may diverge. -/
def Yes (F : ℝ → ℝ → ℝ) : Set Ω :=
  {ω | ∃ xs, Run (π ω) (answer F) xs true}

variable [MeasurableSpace Ω] (μ : Measure Ω) {α β : ℝ≥0∞}

/-- A uniform bound on checked false proposals transfers to every flux
satisfying the half bound, even for outer measures of acceptance events. -/
theorem acceptance_le
    (bound : ∀ (bytes : List ℕ) (t : Text.Tree .expr) (d : Rays.Certificate),
      Decode.decode bytes = some (true, t) → Pipeline.run bytes = .certified d (some false) →
      μ (Yes π (meaning t)) ≤ α)
    {F : ℝ → ℝ → ℝ} (half : UnderCFL F (1/2)) : μ (Yes π F) ≤ α := by
  obtain ⟨bytes, t, d, checked, replay⟩ := false_sequence
  let tail (N : ℕ) := {ω | ∀ n ≥ N, ω ∈ Yes π (meaning (t n))}
  have increasing : Monotone tail := by
    intro i j hij ω hω n hn
    exact hω n (hij.trans hn)
  have cover : Yes π F ⊆ ⋃ N, tail N := by
    rintro ω ⟨xs, run⟩
    obtain ⟨N, same⟩ := replay (π ω) F xs true half run
    exact Set.mem_iUnion.mpr ⟨N, fun n hn => ⟨xs, (same n hn).2⟩⟩
  apply (measure_mono cover).trans
  rw [increasing.measure_iUnion]
  refine iSup_le fun N => ?_
  have sub : tail N ⊆ Yes π (meaning (t N)) := fun _ h => h N le_rfl
  exact (measure_mono sub).trans (bound (bytes N) (t N) (d N) (checked N).1 (checked N).2.1)

/-- In particular, no fixed seed law separates false and true checked
proposals by any strict acceptance gap. -/
theorem no_gap (gap : α < β) :
    ¬ ((∀ (bytes : List ℕ) (t : Text.Tree .expr) (d : Rays.Certificate),
        Decode.decode bytes = some (true, t) → Pipeline.run bytes = .certified d (some false) →
        μ (Yes π (meaning t)) ≤ α) ∧
      (∀ (bytes : List ℕ) (t : Text.Tree .expr) (d : Rays.Certificate),
        Decode.decode bytes = some (true, t) → Pipeline.run bytes = .certified d (some true) →
        β ≤ μ (Yes π (meaning t)))) := by
  rintro ⟨upper, lower⟩
  obtain ⟨bytes, t, d, _, decoded, certified, _, sharp⟩ := half_file
  have half := (sharp (1/2) (by norm_num)).mpr le_rfl
  exact gap.not_ge ((lower bytes t d decoded certified).trans (acceptance_le π μ upper half))

end NumSpec.Adaptive.Order
