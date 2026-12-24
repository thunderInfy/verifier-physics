import SchemeFace

/-!
# A whole run

`hh2_scheme_run_positive` is the theorem. It is about the scheme with its flux defined by cases (`schemeFlux`).
`hh2_run_positive` carries it to the formulas read from problem.json. That file writes `q` in one line, with a divisor
that is 0 where a wave has `l = d = 0`; what this means for the second theorem is said there.
-/

namespace OneStep

/-- **Roe's scheme with the second fix of Harten and Hyman keeps every depth positive for a whole run at a CFL number of
at most `1 / kappa2` = 0.8885...**, on a row of any length, from any positive depths and any momenta. The flux is
`schemeFlux`, defined by cases; no division by 0 occurs in it. The steps `lam k` may differ and are bounded only through
the CFL number of the row they start from. They can shrink so fast that a run never reaches its final time, although
every depth stays positive: this theorem does not exclude it, and `Hh2Stall.lean` proves that there are such runs. -/
theorem hh2_scheme_run_positive (g : ℝ) (n : ℕ) (W : Row) (hg : 0 < g) (hW : ∀ i < n, 0 < (W i).1)
    (N : ℕ) (lam : ℕ → ℝ)
    (cfl : ∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * waveSpeed g (schemeRun g n lam W k i) ≤ 1 / kappa2) :
    ∀ k ≤ N, ∀ i < n, 0 < (schemeRun g n lam W k i).1 :=
  schemeRun_pos (one_face hg) hW cfl

/-- The same for the values that Lean gives to the formulas of the file. **This is not a theorem about the bytes alone**:
where a wave of a face has `l = 0` and `d = 0`, the formula as written divides 0 by 0, and the value used here is the one
that Lean's convention `0/0 = 0` gives. That value is the flux of the scheme. So `DefinedRow` is not concluded, unlike
in `hh1_run_positive`; `hh2_run_defined_iff` says when it holds. The steps can shrink so fast that a run never reaches
its final time. -/
theorem hh2_run_positive : ∃ p : Problem, readProblem hh2Bytes = some p ∧
    ∀ (g : ℝ) (n : ℕ) (W : Row), 0 < g → (∀ i < n, 0 < (W i).1) →
      ∀ (N : ℕ) (lam : ℕ → ℝ),
        (∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * p.speedAt g (p.rowRun g n lam W k i) ≤ 1 / kappa2) →
        ∀ k ≤ N, (∀ i < n, 0 < (p.rowRun g n lam W k i).1) ∧
          p.PositiveRow g n (p.rowRun g n lam W k) ∧ p.rowRun g n lam W k = schemeRun g n lam W k := by
  refine ⟨hh2, hh2_reads, fun g n W hg hW N lam cfl k hk => ?_⟩
  have pos : ∀ i < n, 0 < (hh2.rowRun g n lam W k i).1 := by
    rw [rowRun_eq]
    refine hh2_scheme_run_positive g n W hg hW N lam (fun j hj => ⟨(cfl j hj).1, fun i hi => ?_⟩) k hk
    have h := (cfl j hj).2 i hi
    rwa [hh2_speed_eq, rowRun_eq] at h
  exact ⟨pos, fun i hi => (hh2_positive_iff _ _).2 ⟨pos i hi, hg⟩, rowRun_eq g n lam W k⟩

/-- When the formulas of the file are defined in such a run: at a row of the run they are if and only if no face of that
row has a wave with `l = 0` and `d = 0`. -/
theorem hh2_run_defined_iff {g : ℝ} {n : ℕ} {W : Row} (hg : 0 < g) (hW : ∀ i < n, 0 < (W i).1) {N : ℕ} {lam : ℕ → ℝ}
    (cfl : ∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * waveSpeed g (schemeRun g n lam W k i) ≤ 1 / kappa2) :
    ∀ k ≤ N, hh2.DefinedRow g n (hh2.rowRun g n lam W k) ↔ ∀ i < n,
      ¬ZeroWave g (leftOf (schemeRun g n lam W k) i) (schemeRun g n lam W k i) ∧
        ¬ZeroWave g (schemeRun g n lam W k i) (rightOf n (schemeRun g n lam W k) i) := fun k hk => by
  rw [rowRun_eq]
  exact definedRow_iff hg (hh2_scheme_run_positive g n W hg hW N lam cfl k hk)

end OneStep
