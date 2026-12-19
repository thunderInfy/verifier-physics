namespace NumSpec.Edge.Attainment.Mixed

open NumSpec.Adaptive MeasureTheory
open scoped ENNReal

/-- This sequence is fixed independently of the seed and the policy. -/
def bad (n : ℕ) : Flux := G_K ((n : ℚ) + 1)

theorem F_spec :
    (∀ x : ℝ, eval x x F = x^2 / 2) ∧
    (∀ t : ℝ, 0 ≤ t → ∀ p q : ℝ, eval (t * p) (t * q) F = t^2 * eval p q F) ∧
    (∀ c : ℝ, MonotoneUnderCFL F c ↔ c ≤ 1) :=
  ⟨consistent, fun _ => homogeneous, monotoneUnderCFL_iff⟩

theorem bad_spec (n : ℕ) :
    (∀ x : ℝ, eval x x (bad n) = x^2 / 2) ∧
    (∀ t : ℝ, 0 ≤ t → ∀ p q : ℝ, eval (t * p) (t * q) (bad n) = t^2 * eval p q (bad n)) ∧
    (∀ c : ℝ, MonotoneUnderCFL (bad n) c ↔ c ≤ 0) := by
  have hK : 1 ≤ (n : ℚ) + 1 := le_add_of_nonneg_left (Nat.cast_nonneg n)
  exact ⟨consistent_G_K hK, fun _ => homogeneous_G_K _, monotoneUnderCFL_G_K_iff hK⟩

/-- On the unit square the error is small even inside the shrinking support. -/
theorem uniform_error (n : ℕ) {p q : ℝ} (hp : |p| ≤ 1) (_hq : |q| ≤ 1) :
    0 ≤ eval p q (bad n) - eval p q F ∧
    eval p q (bad n) - eval p q F ≤ 1 / ((n : ℝ) + 1) := by
  rw [bad, eval_G_K, add_sub_cancel_left, Rat.cast_add, Rat.cast_natCast, Rat.cast_one]
  have hk : 0 < (n : ℝ) + 1 := add_pos_of_nonneg_of_pos (Nat.cast_nonneg n) zero_lt_one
  refine ⟨mul_nonneg (le_max_right _ _) (le_max_right _ _), ?_⟩
  unfold P
  rcases le_or_gt q 0 with hq | hq
  · rw [max_eq_right hq, zero_mul]
    exact (div_pos zero_lt_one hk).le
  rw [max_eq_left hq.le]
  rcases le_or_gt p (((n : ℝ) + 1) * q) with h | h
  · rw [max_eq_right (sub_nonpos.mpr h), mul_zero]
    exact (div_pos zero_lt_one hk).le
  rw [max_eq_left (sub_nonneg.mpr h.le)]
  have top := (le_abs_self p).trans hp
  have small : q ≤ 1 / ((n : ℝ) + 1) := by
    rw [le_div_iff₀ hk, mul_comm]
    exact h.le.trans top
  exact (mul_le_of_le_one_right hq.le
    ((sub_le_self _ (mul_nonneg hk.le hq.le)).trans top)).trans small

abbrev Query := (ℝ × ℝ) ⊕ ℕ
abbrev Answer := ℝ ⊕ Option ℚ

/-- The second query returns the optimum value only, including unbounded prefixes. -/
noncomputable def answer (f : Flux) : Query → Answer
  | .inl (p, q) => .inl (eval p q f)
  | .inr B => .inr (Plateau.value f B)

private theorem probes (S : List (ℝ × ℝ)) :
    ∃ N : ℕ, ∀ n ≥ N, ∀ s ∈ S, eval s.1 s.2 F = eval s.1 s.2 (bad n) := by
  obtain ⟨K, _, bound⟩ := Attainment.ratios S
  obtain ⟨N, hN⟩ := exists_nat_gt K
  refine ⟨N, fun n hn s hs => Eq.symm (Attainment.outside fun hq => ?_)⟩
  have large : K ≤ (n : ℚ) + 1 :=
    hN.le.trans ((Nat.cast_le.mpr hn).trans (le_add_of_nonneg_right zero_le_one))
  exact (div_le_iff₀ hq).mp ((bound s hs hq).trans (Rat.cast_le.mpr large))

private theorem one_query (x : Query) :
    ∃ N : ℕ, ∀ n ≥ N, answer F x = answer (bad n) x := by
  rcases x with s | B
  · obtain ⟨N, same⟩ := probes [s]
    exact ⟨N, fun n hn => congrArg Sum.inl (same n hn s List.mem_cons_self)⟩
  let xs := levels B
  let pairs : List (ℝ × ℝ) := xs.flatMap fun (p : ℚ) => xs.map fun (q : ℚ) => (p, q)
  obtain ⟨N, same⟩ := probes pairs
  refine ⟨N, fun n hn => congrArg Sum.inr (Plateau.table_value ?_)⟩
  intro p hp q hq
  exact same n hn ((p : ℝ), (q : ℝ))
    (List.mem_flatMap.mpr ⟨p, hp, List.mem_map.mpr ⟨q, hq, rfl⟩⟩)

private theorem queries (xs : List Query) :
    ∃ N : ℕ, ∀ n ≥ N, ∀ x ∈ xs, answer F x = answer (bad n) x := by
  induction xs with
  | nil => exact ⟨0, by simp⟩
  | cons x xs ih =>
    obtain ⟨A, head⟩ := one_query x
    obtain ⟨B, rest⟩ := ih
    refine ⟨max A B, fun n hn y hy => ?_⟩
    rcases List.mem_cons.mp hy with rfl | hy
    · exact head n ((le_max_left _ _).trans hn)
    · exact rest n ((le_max_right _ _).trans hn) y hy

/-- The cutoff may depend on this run. Both the query list and the output are preserved. -/
theorem replay_tail {Z : Type*} {π : Policy Query Answer Z} {xs : List Query} {z : Z}
    (run : Run π (answer F) xs z) :
    ∃ N : ℕ, ∀ n ≥ N, (∀ x ∈ xs, answer F x = answer (bad n) x) ∧
      Run π (answer (bad n)) xs z := by
  obtain ⟨N, same⟩ := queries xs
  exact ⟨N, fun n hn => ⟨same n hn, run.replay (same n hn)⟩⟩

variable {Ω : Type*} (π : Ω → Policy Query Answer Bool)

/-- Only finite runs returning true contribute to acceptance. -/
def Yes (f : Flux) : Set Ω := {ω | ∃ xs, Run (π ω) (answer f) xs true}

variable [MeasurableSpace Ω] (μ : Measure Ω) {α β : ℝ≥0∞}

theorem acceptance_le_tail (bound : ∃ M : ℕ, ∀ n ≥ M, μ (Yes π (bad n)) ≤ α) :
    μ (Yes π F) ≤ α := by
  obtain ⟨M, upper⟩ := bound
  let tail (N : ℕ) := {ω | ∀ n ≥ N, ω ∈ Yes π (bad n)}
  have increasing : Monotone tail := by
    intro i j hij ω hω n hn
    exact hω n (hij.trans hn)
  have cover : Yes π F ⊆ ⋃ N, tail N := by
    rintro ω ⟨xs, run⟩
    obtain ⟨N, same⟩ := replay_tail run
    exact Set.mem_iUnion.mpr ⟨N, fun n hn => ⟨xs, (same n hn).2⟩⟩
  apply (measure_mono cover).trans
  rw [increasing.measure_iUnion]
  refine iSup_le fun N => ?_
  have sub : tail N ⊆ Yes π (bad (max N M)) := fun _ h => h _ (le_max_left _ _)
  exact (measure_mono sub).trans (upper _ (le_max_right _ _))

theorem acceptance_le (bound : ∀ n, μ (Yes π (bad n)) ≤ α) : μ (Yes π F) ≤ α :=
  acceptance_le_tail π μ ⟨0, fun n _ => bound n⟩

theorem no_tail_gap (gap : α < β) :
    ¬ ((∃ M : ℕ, ∀ n ≥ M, μ (Yes π (bad n)) ≤ α) ∧ β ≤ μ (Yes π F)) :=
  fun h => gap.not_ge (h.2.trans (acceptance_le_tail π μ h.1))

theorem no_gap (gap : α < β) :
    ¬ ((∀ n, μ (Yes π (bad n)) ≤ α) ∧ β ≤ μ (Yes π F)) :=
  fun h => gap.not_ge (h.2.trans (acceptance_le π μ h.1))

/-- Arbitrarily late counterexamples exceed any acceptance threshold strictly below that of F. -/
theorem nearby_counterexample (accepted : α < μ (Yes π F)) {ε : ℝ} (hε : 0 < ε) (M : ℕ) :
    ∃ n ≥ M, α < μ (Yes π (bad n)) ∧
      ∀ p q : ℝ, |p| ≤ 1 → |q| ≤ 1 → |eval p q (bad n) - eval p q F| < ε := by
  obtain ⟨N, hN⟩ := exists_nat_gt (1 / ε)
  have hit : ∃ n ≥ max M N, α < μ (Yes π (bad n)) := by
    by_contra miss
    exact accepted.not_ge (acceptance_le_tail π μ
      ⟨max M N, fun n hn => le_of_not_gt fun h => miss ⟨n, hn, h⟩⟩)
  obtain ⟨n, hn, high⟩ := hit
  refine ⟨n, (le_max_left _ _).trans hn, high, fun p q hp hq => ?_⟩
  obtain ⟨pos, bound⟩ := uniform_error n hp hq
  rw [abs_of_nonneg pos]
  apply bound.trans_lt
  rw [div_lt_iff₀ (add_pos_of_nonneg_of_pos (Nat.cast_nonneg n) zero_lt_one), mul_comm]
  apply (div_lt_iff₀ hε).mp
  exact hN.trans_le ((Nat.cast_le.mpr ((le_max_right _ _).trans hn)).trans
    (le_add_of_nonneg_right zero_le_one))

end NumSpec.Edge.Attainment.Mixed
