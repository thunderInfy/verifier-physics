import RunStatement

/-!
# A run of the scheme on a row of cells

The definitions of `RunStatement.lean` for any number `n` of cells, numbered `0, ..., n - 1` from left to right. Cell 0
has a copy of itself on its left and cell `n - 1` a copy of itself on its right. The theorems are in `LongRun.lean`.
-/

namespace OneStep

/-- The states of a row of cells. In a row of `n` cells only the values at `0, ..., n - 1` have a meaning. -/
abbrev Row := ℕ → State

/-- The left neighbour of cell `i` in a row. On natural numbers `0 - 1 = 0`, so cell 0 sees a copy of itself. -/
def leftOf (W : Row) (i : ℕ) : State := W (i - 1)

/-- The right neighbour of cell `i` in a row of `n` cells. The last cell sees a copy of itself. -/
def rightOf (n : ℕ) (W : Row) (i : ℕ) : State := W (min (i + 1) (n - 1))

-- In a row of 3 cells, the left neighbour of cell 0 is cell 0: the left ghost copy.
example (W : Row) : leftOf W 0 = W 0 := rfl

-- In a row of 3 cells, the right neighbour of cell 2 is cell 2: the right ghost copy.
example (W : Row) : rightOf 3 W 2 = W 2 := rfl

-- In a row of 3 cells, the neighbours of cell 1 are cells 0 and 2.
example (W : Row) : leftOf W 1 = W 0 ∧ rightOf 3 W 1 = W 2 := ⟨rfl, rfl⟩

namespace Problem

/-- **One step of a row of `n` cells**: both components of every cell, from its two neighbours. -/
noncomputable def rowStep (p : Problem) (g : ℝ) (n : ℕ) (lam : ℝ) (W : Row) : Row :=
  fun i => p.update g lam (leftOf W i) (W i) (rightOf n W i)

/-- **A run of a row**: the state before step `k`, when step `j` uses `lam j = dt/dx`. -/
noncomputable def rowRun (p : Problem) (g : ℝ) (n : ℕ) (lam : ℕ → ℝ) (W : Row) : ℕ → Row
  | 0 => W
  | k + 1 => p.rowStep g n (lam k) (rowRun p g n lam W k)

/-- Everything that is declared positive is positive, in every cell. -/
def PositiveRow (p : Problem) (g : ℝ) (n : ℕ) (W : Row) : Prop := ∀ i < n, p.Positive g (W i)

/-- The data of every update are defined. -/
def DefinedRow (p : Problem) (g : ℝ) (n : ℕ) (W : Row) : Prop :=
  ∀ i < n, p.Defined g (leftOf W i) (W i) (rightOf n W i)

/-- The conditions on neighbouring states hold at both faces of every cell. -/
def PairRow (p : Problem) (g : ℝ) (n : ℕ) (W : Row) : Prop :=
  ∀ i < n, p.Pair g (leftOf W i) (W i) ∧ p.Pair g (W i) (rightOf n W i)

/-- For two cells this is `gridStep` of `RunStatement.lean`. -/
theorem rowStep_two (p : Problem) (g lam : ℝ) (W : Row) :
    (p.rowStep g 2 lam W 0, p.rowStep g 2 lam W 1) = p.gridStep g lam (W 0, W 1) := rfl

end Problem

/-- Our Riemann problem on a longer row: `(1/4, -7/10)` in the cells `0, ..., a`, and `(1, 1/10)` to the right. -/
noncomputable def rowStart (a : ℕ) : Row := fun i => if i ≤ a then (1 / 4, -7 / 10) else (1, 1 / 10)

end OneStep
