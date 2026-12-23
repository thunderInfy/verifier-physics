import Statement

/-!
# A run of the scheme on two cells with ghost copies

`Statement.lean` (in ../roe-lean) defines one step of the kept component of one cell. A run needs both components of
both cells, so they are defined here, for any problem that the reader accepts. Nothing here is about a particular
scheme. The boundary is the one that copies: the ghost cell on each side holds the state of the cell next to it, and
it is filled again before every step.

The theorem, proved in `Run.lean` about the bytes of ../derived-cfl/fixtures/problem.json (`bytes` in
../roe-lean/RoeProblem.lean):

    theorem no_cfl_limit_for_a_run : ∃ (p : Problem) (W : Grid), readProblem bytes = some p ∧
        W = ((1 / 4, -7 / 10), (1, 1 / 10)) ∧ p.PositiveGrid 1 W ∧ p.DefinedGrid 1 W ∧ p.PairGrid 1 W ∧
        ∀ C : ℝ, 0 < C → ∃ (n : ℕ) (lam : ℕ → ℝ),
          (∀ k ≤ n, 0 < lam k ∧ lam k * p.gridSpeed 1 (p.run 1 lam W k) ≤ C ∧
            0 < (p.run 1 lam W k).1.1 ∧ 0 < (p.run 1 lam W k).2.1 ∧ p.DefinedGrid 1 (p.run 1 lam W k)) ∧
          (p.run 1 lam W (n + 1)).1.1 < 0

`p.run 1 lam W k` is the state before step `k`, with `g = 1`, and steps are counted from 0. So `n + 1` steps are taken,
each with a CFL number of at most `C` on its own input, and the last one gives a negative depth in cell 1. The start `W`
is chosen before `C`.
-/

namespace OneStep

/-- The states of cell 1 and cell 2, each a pair (depth, momentum) for the problem file used here. -/
abbrev Grid := State × State

namespace Problem

/-- One step of **both** components of the cell `U2`, between `U1` on the left and `U3` on the right. -/
noncomputable def update (p : Problem) (g lam : ℝ) (U1 U2 U3 : State) : State :=
  (U2.1 - lam * (p.numericalFlux.1.value (pairEnv g U2 U3) - p.numericalFlux.1.value (pairEnv g U1 U2)),
   U2.2 - lam * (p.numericalFlux.2.value (pairEnv g U2 U3) - p.numericalFlux.2.value (pairEnv g U1 U2)))

/-- **One step of the two cells.** Cell 1 lies between a copy of itself and cell 2, cell 2 between cell 1 and a copy of
itself. The faces are `U|U`, `U|V` and `V|V`. -/
noncomputable def gridStep (p : Problem) (g lam : ℝ) (W : Grid) : Grid :=
  (p.update g lam W.1 W.1 W.2, p.update g lam W.1 W.2 W.2)

/-- **A run**: the state before step `k`, when step `j` uses `lam j = dt/dx`. -/
noncomputable def run (p : Problem) (g : ℝ) (lam : ℕ → ℝ) (W : Grid) : ℕ → Grid
  | 0 => W
  | k + 1 => p.gridStep g (lam k) (run p g lam W k)

/-- The largest speed on the grid. The ghost cells are copies, so they add nothing. -/
noncomputable def gridSpeed (p : Problem) (g : ℝ) (W : Grid) : ℝ := max (p.speedAt g W.1) (p.speedAt g W.2)

/-- Everything that is declared positive is positive, in both cells. -/
def PositiveGrid (p : Problem) (g : ℝ) (W : Grid) : Prop := p.Positive g W.1 ∧ p.Positive g W.2

/-- The data of both updates are defined: both cells and all three faces. -/
def DefinedGrid (p : Problem) (g : ℝ) (W : Grid) : Prop := p.Defined g W.1 W.1 W.2 ∧ p.Defined g W.1 W.2 W.2

/-- The conditions on neighbouring states hold at all three faces. -/
def PairGrid (p : Problem) (g : ℝ) (W : Grid) : Prop := p.Pair g W.1 W.1 ∧ p.Pair g W.1 W.2 ∧ p.Pair g W.2 W.2

/-- The kept component of `update` is `step` of `Statement.lean`. -/
theorem kept_update (p : Problem) (g lam : ℝ) (U1 U2 U3 : State) :
    p.kept (p.update g lam U1 U2 U3) = p.step g lam U1 U2 U3 := by
  unfold step F kept update
  split <;> rfl

/-- When component 0 is the kept one, as in the problem file used here, it is the first component. -/
theorem update_fst (p : Problem) (h : p.keep = false) (g lam : ℝ) (U1 U2 U3 : State) :
    (p.update g lam U1 U2 U3).1 = p.step g lam U1 U2 U3 := by
  rw [← kept_update]
  simp [kept, h]

end Problem
end OneStep
