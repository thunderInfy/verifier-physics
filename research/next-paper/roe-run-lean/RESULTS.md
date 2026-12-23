# No CFL limit protects a whole Roe run, in Lean

**There is one wet start from which Roe's scheme reaches a negative depth in finitely many steps, at every CFL limit
C > 0.** This is Theorem 1 of [ROE_RUN.md](../../milestone-sw/ROE_RUN.md), which we first proved by hand. Theorems 2
and 3 of that note are proved here too. All are about the flux read from the bytes of the [problem
file](../derived-cfl/fixtures/problem.json), the same bytes and the same reader as in
[roe-limit-lean](../roe-limit-lean/RESULTS.md). That proof gives the exact state-CFL limit for **one** step from wet
data, about 0.885433. For a run there is no such limit, because the states after the start need not be wet.
HLL does have one: [every depth stays positive for a whole run at state CFL at most 1](../hll-run-lean/RESULTS.md).

The setting is two cells with a ghost copy on each side, or [a longer row](#longer-rows-of-cells) with the same
Riemann problem, order 1, no entropy fix, g = 1 and real arithmetic. No novelty is claimed. Lean 4.30.0-rc1,
2026-12-23.

## The statement

`Problem`, `numericalFlux`, `speedAt`, `Positive`, `Defined`, `Pair` and `readProblem` are those of
`../roe-lean/Statement.lean`, unchanged. A state is a pair (depth, momentum), and `lam` is dt/dx. These are all the
other definitions, from `RunStatement.lean`:

```lean
abbrev Grid := State × State

noncomputable def update (p : Problem) (g lam : ℝ) (U1 U2 U3 : State) : State :=
  (U2.1 - lam * (p.numericalFlux.1.value (pairEnv g U2 U3) - p.numericalFlux.1.value (pairEnv g U1 U2)),
   U2.2 - lam * (p.numericalFlux.2.value (pairEnv g U2 U3) - p.numericalFlux.2.value (pairEnv g U1 U2)))

noncomputable def gridStep (p : Problem) (g lam : ℝ) (W : Grid) : Grid :=
  (p.update g lam W.1 W.1 W.2, p.update g lam W.1 W.2 W.2)

noncomputable def run (p : Problem) (g : ℝ) (lam : ℕ → ℝ) (W : Grid) : ℕ → Grid
  | 0 => W
  | k + 1 => p.gridStep g (lam k) (run p g lam W k)

noncomputable def gridSpeed (p : Problem) (g : ℝ) (W : Grid) : ℝ := max (p.speedAt g W.1) (p.speedAt g W.2)

def PositiveGrid (p : Problem) (g : ℝ) (W : Grid) : Prop := p.Positive g W.1 ∧ p.Positive g W.2

def DefinedGrid (p : Problem) (g : ℝ) (W : Grid) : Prop := p.Defined g W.1 W.1 W.2 ∧ p.Defined g W.1 W.2 W.2

def PairGrid (p : Problem) (g : ℝ) (W : Grid) : Prop := p.Pair g W.1 W.1 ∧ p.Pair g W.1 W.2 ∧ p.Pair g W.2 W.2
```

Theorem 1, from `Run.lean`:

```lean
theorem no_cfl_limit_for_a_run : ∃ (p : Problem) (W : Grid), readProblem bytes = some p ∧
    W = ((1 / 4, -7 / 10), (1, 1 / 10)) ∧ p.PositiveGrid 1 W ∧ p.DefinedGrid 1 W ∧ p.PairGrid 1 W ∧
    ∀ C : ℝ, 0 < C → ∃ (n : ℕ) (lam : ℕ → ℝ),
      (∀ k ≤ n, 0 < lam k ∧ lam k * p.gridSpeed 1 (p.run 1 lam W k) ≤ C ∧
        0 < (p.run 1 lam W k).1.1 ∧ 0 < (p.run 1 lam W k).2.1 ∧ p.DefinedGrid 1 (p.run 1 lam W k)) ∧
      (p.run 1 lam W (n + 1)).1.1 < 0
```

The start `W` comes before `C`, so it is the same for every limit. `p.run 1 lam W k` is the state before step `k`,
counted from 0. So `n + 1` steps are taken, each with a CFL number of at most `C` on its own input. All inputs have
positive depths, and the last step makes the depth of cell 1 negative. `PairGrid` is the wet condition, and only the
start has to meet it.

Theorem 2, from the same file. Here `p` is the problem read from the file:

```lean
theorem run_ends {lam : ℕ → ℝ} {c : ℝ} {N : ℕ} (hc : 0 < c)
    (h : ∀ k, (∀ j ≤ k, 0 < (p.run 1 lam ((1 / 4, -7 / 10), (1, 1 / 10)) j).1.1) →
      0 < lam k ∧ lam k * p.gridSpeed 1 (p.run 1 lam ((1 / 4, -7 / 10), (1, 1 / 10)) k) ≤ 1 / 2 ∧
      (N ≤ k → c ≤ lam k * p.gridSpeed 1 (p.run 1 lam ((1 / 4, -7 / 10), (1, 1 / 10)) k))) :
    ∃ k, (p.run 1 lam ((1 / 4, -7 / 10), (1, 1 / 10)) k).1.1 ≤ 0
```

## Longer rows of cells

Theorem 3 of the note: Theorems 1 and 2 hold with any number `a` of extra copies of the left state on the left, and
any number `b` of extra copies of the right state on the right. The cells are 0, ..., a + b + 1. Cell `a` is the one
that empties, and the CFL number is that of the whole row. These are the definitions, from `LongStatement.lean`. For
two cells `rowStep` is `gridStep` (`rowStep_two`).

```lean
abbrev Row := ℕ → State

def leftOf (W : Row) (i : ℕ) : State := W (i - 1)

def rightOf (n : ℕ) (W : Row) (i : ℕ) : State := W (min (i + 1) (n - 1))

noncomputable def rowStep (p : Problem) (g : ℝ) (n : ℕ) (lam : ℝ) (W : Row) : Row :=
  fun i => p.update g lam (leftOf W i) (W i) (rightOf n W i)

noncomputable def rowRun (p : Problem) (g : ℝ) (n : ℕ) (lam : ℕ → ℝ) (W : Row) : ℕ → Row
  | 0 => W
  | k + 1 => p.rowStep g n (lam k) (rowRun p g n lam W k)

def PositiveRow (p : Problem) (g : ℝ) (n : ℕ) (W : Row) : Prop := ∀ i < n, p.Positive g (W i)

def DefinedRow (p : Problem) (g : ℝ) (n : ℕ) (W : Row) : Prop :=
  ∀ i < n, p.Defined g (leftOf W i) (W i) (rightOf n W i)

def PairRow (p : Problem) (g : ℝ) (n : ℕ) (W : Row) : Prop :=
  ∀ i < n, p.Pair g (leftOf W i) (W i) ∧ p.Pair g (W i) (rightOf n W i)

noncomputable def rowStart (a : ℕ) : Row := fun i => if i ≤ a then (1 / 4, -7 / 10) else (1, 1 / 10)
```

The two theorems, from `LongRun.lean`. In the second, `p` is again the problem read from the file:

```lean
theorem no_cfl_limit_on_a_row : ∃ p : Problem, readProblem bytes = some p ∧ ∀ a b : ℕ,
    p.PositiveRow 1 (a + b + 2) (rowStart a) ∧ p.DefinedRow 1 (a + b + 2) (rowStart a) ∧
    p.PairRow 1 (a + b + 2) (rowStart a) ∧
    ∀ C : ℝ, 0 < C → ∃ (n : ℕ) (lam : ℕ → ℝ),
      (∀ k ≤ n, 0 < lam k ∧
        (∀ i < a + b + 2, lam k * p.speedAt 1 (p.rowRun 1 (a + b + 2) lam (rowStart a) k i) ≤ C ∧
          0 < (p.rowRun 1 (a + b + 2) lam (rowStart a) k i).1) ∧
        p.DefinedRow 1 (a + b + 2) (p.rowRun 1 (a + b + 2) lam (rowStart a) k)) ∧
      (p.rowRun 1 (a + b + 2) lam (rowStart a) (n + 1) a).1 < 0

theorem long_run_ends {a b : ℕ} {lam : ℕ → ℝ} {c : ℝ} {N : ℕ} (hc : 0 < c)
    (h : ∀ k, (∀ j ≤ k, 0 < (p.rowRun 1 (a + b + 2) lam (rowStart a) j a).1) → 0 < lam k ∧
      (∀ i < a + b + 2, lam k * p.speedAt 1 (p.rowRun 1 (a + b + 2) lam (rowStart a) k i) ≤ 1 / 2) ∧
      (N ≤ k → ∃ i < a + b + 2, c ≤ lam k * p.speedAt 1 (p.rowRun 1 (a + b + 2) lam (rowStart a) k i))) :
    ∃ k, (p.rowRun 1 (a + b + 2) lam (rowStart a) k a).1 ≤ 0
```

## Axioms, modules and proof

For all four theorems Lean prints `depends on axioms: [propext, Classical.choice, Quot.sound]`. There is no `sorry`,
no `native_decide` and no new axiom.

| module | content |
|---|---|
| `RunStatement.lean` | the definitions above; the first component of `update` is `step` of `Statement.lean` |
| `Recurrence.lean` | real numbers only: inequalities (i) and (ii), the region is kept, the recurrence ends |
| `Faces.lean` | the flux at the three faces; one step of the grid is the recurrence; cell 1 is the faster one |
| `Run.lean` | Theorems 1 and 2 |
| `LongStatement.lean` | the definitions for a row of cells |
| `LeftCells.lean` | real numbers only: a fast cell with a fast right neighbour stays fast |
| `LongRun.lean` | Theorem 3: Theorems 1 and 2 on a row |

The proof follows the note, with these differences. Concavity (i) is used as a tangent inequality, without
derivatives. The step from p to P(x) is one identity instead of a derivative in p. Theorem 2 follows from the
geometric decay of p + A·x for a constant A. In Theorem 1 every step has CFL number min(C, 1/2)/2, and the last one
always twice that, so the case of a depth of exactly 0 needs no treatment of its own.

## The recorded run

`check.json`: eleven modules, one Lean process at a time, 130.4 s in all, peak 2.52 GiB.

Each changed statement below keeps its proof. Lean rejects all three, with an error in the theorem named. That shows
that the proof depends on what was changed; it does not by itself prove the changed statement false.

| change | errors in |
|---|---|
| start momentum -6/10 | `no_cfl_limit_for_a_run` |
| last depth < -1 | `no_cfl_limit_for_a_run` |
| f2 = 52/100 in the step | `gridStep_state` |

f2 is the momentum flux of cell 2, 51/100. It is changed in the lemma that gets the recurrence from the scheme.

## Not covered

- The corollary of the note about PyClaw's step rule. It is proved by hand only.
- Changed statements of Theorem 3. The three changes above are about two cells. For a row of 3 cells, three `example`s
  in `LongStatement.lean` check the ghost copy on each side and the two neighbours of the middle cell.
- Periodic grids.
- Order 2, and Roe's scheme with an entropy fix.
- Wave CFL. The theorem speaks of state CFL: `lam` times the largest |v| + √(g·h) of the cells.
- Other starts. This does not say that typical runs fail.
- The number of steps. The theorem says that it is finite, not how large it is.
- Floating-point arithmetic.
- PyClaw's code. The theorem is about the formulas in the problem file.

## How to run it

You need `uv`, Lean through `elan`, and GNU time at `/usr/bin/time` (on Debian and Ubuntu: the package `time`). From
the top of the repository:

```
cd lean && lake exe cache get && cd ..     # the prebuilt Mathlib, several GB; a full `lake build` is not needed
uv run python research/next-paper/roe-run-lean/check.py
```

With a built Mathlib of the same version elsewhere, skip the first line and add `--packages DIR`, where DIR is its
`.lake/packages`.

The script first compares the bytes in `RoeProblem.lean` with `problem.json` and stops if they differ. Then it
compiles everything from source except Mathlib, prints the statements and axioms, and runs the three changes. With
`--write` it records the run. `tests/test_roe_run_lean.py` compares the record with the files, without Lean. CI does
not run Lean on this proof.
