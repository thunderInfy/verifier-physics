import Step

/-!
# A whole run

The steps `lam k` may differ and are bounded only through the CFL number of the row they start from. `hh1Bytes` are the
bytes of problem.json. `rowRun`, `PositiveRow`, `DefinedRow` are those of ../roe-run-lean.
-/

namespace OneStep

/-- **Roe's scheme with the first fix of Harten and Hyman keeps every depth positive for a whole run at a CFL number of
at most 2/3**, on a row of any length, from any positive depths and any momenta, and every formula of the file stays
defined. -/
theorem hh1_run_positive : ∃ p : Problem, readProblem hh1Bytes = some p ∧
    ∀ (g : ℝ) (n : ℕ) (W : Row), 0 < g → (∀ i < n, 0 < (W i).1) →
      ∀ (N : ℕ) (lam : ℕ → ℝ),
        (∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * p.speedAt g (p.rowRun g n lam W k i) ≤ 2 / 3) →
        ∀ k ≤ N, (∀ i < n, 0 < (p.rowRun g n lam W k i).1) ∧
          p.PositiveRow g n (p.rowRun g n lam W k) ∧ p.DefinedRow g n (p.rowRun g n lam W k) := by
  refine ⟨hh1, hh1_reads, fun g n W hg hW N lam cfl k hk => ?_⟩
  have pos : ∀ k ≤ N, ∀ i < n, 0 < (hh1.rowRun g n lam W k i).1 := by
    intro k
    induction k with
    | zero => exact fun _ => hW
    | succ k ih => exact fun hk => rowStep_pos hg (ih (by omega)) (cfl k hk).1 (cfl k hk).2
  exact ⟨pos k hk, fun i hi => (positive_iff _ _).2 ⟨pos k hk i hi, hg⟩, definedRow hg (pos k hk)⟩

end OneStep
