import Step

/-!
# A whole run

The steps `lam k` may differ and are bounded only through the CFL number of the row they start from. `hllBytes` are the
bytes of problem.json. `rowRun`, `PositiveRow`, `DefinedRow`, `run`, `gridSpeed` are those of ../roe-run-lean.
-/

namespace OneStep

/-- **HLL keeps every depth positive for a whole run at a CFL number of at most 1**, on a row of any length, from any
positive depths and any momenta, and every formula of the file stays defined. -/
theorem hll_run_positive : ∃ p : Problem, readProblem hllBytes = some p ∧
    ∀ (g : ℝ) (n : ℕ) (W : Row), 0 < g → (∀ i < n, 0 < (W i).1) →
      ∀ (N : ℕ) (lam : ℕ → ℝ),
        (∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * p.speedAt g (p.rowRun g n lam W k i) ≤ 1) →
        ∀ k ≤ N, (∀ i < n, 0 < (p.rowRun g n lam W k i).1) ∧
          p.PositiveRow g n (p.rowRun g n lam W k) ∧ p.DefinedRow g n (p.rowRun g n lam W k) := by
  refine ⟨hll, hll_reads, fun g n W hg hW N lam cfl k hk => ?_⟩
  have pos : ∀ k ≤ N, ∀ i < n, 0 < (hll.rowRun g n lam W k i).1 := by
    intro k
    induction k with
    | zero => exact fun _ => hW
    | succ k ih => exact fun hk => rowStep_pos hg (ih (by omega)) (cfl k hk).1 (cfl k hk).2
  exact ⟨pos k hk, fun i hi => (positive_iff _ _).2 ⟨pos k hk i hi, hg⟩, definedRow hg (pos k hk)⟩

/-- A run of two cells is a run of a row of length 2. -/
theorem rowRun_two (p : Problem) (g : ℝ) (lam : ℕ → ℝ) (W : Row) (k : ℕ) :
    (p.rowRun g 2 lam W k 0, p.rowRun g 2 lam W k 1) = p.run g lam (W 0, W 1) k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [Problem.run, ← ih]
    exact p.rowStep_two g (lam k) _

/-- **The start on which Roe's scheme fails at every CFL number**, on two cells with ghost copies: with HLL both depths
stay positive at a CFL number of at most 1. -/
theorem hll_run_from_the_roe_start : ∃ (p : Problem) (W : Grid), readProblem hllBytes = some p ∧
    W = ((1 / 4, -7 / 10), (1, 1 / 10)) ∧
    ∀ (N : ℕ) (lam : ℕ → ℝ), (∀ k < N, 0 < lam k ∧ lam k * p.gridSpeed 1 (p.run 1 lam W k) ≤ 1) →
      ∀ k ≤ N, 0 < (p.run 1 lam W k).1.1 ∧ 0 < (p.run 1 lam W k).2.1 ∧ p.DefinedGrid 1 (p.run 1 lam W k) := by
  obtain ⟨p, hp, h⟩ := hll_run_positive
  refine ⟨p, _, hp, rfl, fun N lam cfl k hk => ?_⟩
  have e : ∀ k, (p.rowRun 1 2 lam (rowStart 0) k 0, p.rowRun 1 2 lam (rowStart 0) k 1) =
      p.run 1 lam ((1 / 4, -7 / 10), (1, 1 / 10)) k := fun k => by
    rw [rowRun_two]
    simp [rowStart]
  have two : ∀ {P : ℕ → Prop}, P 0 → P 1 → ∀ i < 2, P i := fun h0 h1 i hi => by
    obtain rfl | rfl : i = 0 ∨ i = 1 := by omega
    exacts [h0, h1]
  obtain ⟨d, -, D⟩ := h 1 2 (rowStart 0) one_pos (two (by norm_num [rowStart]) (by norm_num [rowStart])) N lam
    (fun k hk => by
      obtain ⟨h0, h1⟩ := cfl k hk
      rw [← e] at h1
      exact ⟨h0, two ((mul_le_mul_of_nonneg_left (le_max_left _ _) h0.le).trans h1)
        ((mul_le_mul_of_nonneg_left (le_max_right _ _) h0.le).trans h1)⟩) k hk
  rw [← e]
  exact ⟨d 0 two_pos, d 1 one_lt_two, D 0 two_pos, D 1 one_lt_two⟩

/-- **The same start on a row of any length**, with the jump behind any cell `a`. -/
theorem hll_run_from_rowStart : ∃ p : Problem, readProblem hllBytes = some p ∧
    ∀ (n a N : ℕ) (lam : ℕ → ℝ),
      (∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * p.speedAt 1 (p.rowRun 1 n lam (rowStart a) k i) ≤ 1) →
      ∀ k ≤ N, (∀ i < n, 0 < (p.rowRun 1 n lam (rowStart a) k i).1) ∧
        p.DefinedRow 1 n (p.rowRun 1 n lam (rowStart a) k) := by
  obtain ⟨p, hp, h⟩ := hll_run_positive
  refine ⟨p, hp, fun n a N lam cfl k hk => ?_⟩
  have start : ∀ i < n, 0 < (rowStart a i).1 := fun i _ => by
    unfold rowStart
    split <;> norm_num
  exact ⟨(h 1 n _ one_pos start N lam cfl k hk).1, (h 1 n _ one_pos start N lam cfl k hk).2.2⟩

end OneStep
