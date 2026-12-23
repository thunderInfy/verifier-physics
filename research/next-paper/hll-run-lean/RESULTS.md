# HLL keeps every depth positive for a whole run at state CFL at most 1, in Lean

**Take HLL with Einfeldt's wave speeds for the shallow water equations, on a row of cells with a ghost copy at each
end. From any positive depths and any momenta, every depth stays positive for the whole run, as long as every step has
a state CFL number of at most 1.** This includes the start from which Roe's scheme reaches a negative depth at every
CFL limit ([roe-run-lean](../roe-run-lean/RESULTS.md)).

The theorem is about the flux read from the bytes of [problem.json](problem.json), by the same reader as there. The
grid and the run are the same too. The scheme is of order 1, in real arithmetic.

This kind of result is classical: positivity of HLL-type schemes. Our proof by hand for one step, of 18 December 2026,
is in [SCOPE.md](../../milestone-sw/SCOPE.md), section b. Lean 4.30.0-rc1, 2026-12-23.

## The statement

`Problem`, `readProblem` and `speedAt` are those of `../roe-lean/Statement.lean`. `Row`, `rowRun`, `PositiveRow`,
`DefinedRow` and `rowStart`, and for two cells `Grid`, `run`, `gridSpeed` and `DefinedGrid`, are quoted in the
[RESULTS.md of roe-run-lean](../roe-run-lean/RESULTS.md). All are unchanged. `hllBytes` are the bytes of `problem.json`.
A state is a pair (depth, momentum), and `lam k` is dt/dx in step `k`. From `HllRun.lean`:

```lean
theorem hll_run_positive : ∃ p : Problem, readProblem hllBytes = some p ∧
    ∀ (g : ℝ) (n : ℕ) (W : Row), 0 < g → (∀ i < n, 0 < (W i).1) →
      ∀ (N : ℕ) (lam : ℕ → ℝ),
        (∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * p.speedAt g (p.rowRun g n lam W k i) ≤ 1) →
        ∀ k ≤ N, (∀ i < n, 0 < (p.rowRun g n lam W k i).1) ∧
          p.PositiveRow g n (p.rowRun g n lam W k) ∧ p.DefinedRow g n (p.rowRun g n lam W k)
```

`p.rowRun g n lam W k` is the row before step `k`, counted from 0. The CFL number of a step is taken on the row it
starts from, with |m/h| + √(g·h) as the speed of a cell. It may be exactly 1. The bound is written for each cell, which
is the same as a bound on the largest speed of the row. `DefinedRow` says that no formula of the file divides by 0 or
takes the root of a negative number, in any cell or at any face. It is part of the conclusion.

The start on which Roe's scheme fails, on two cells:

```lean
theorem hll_run_from_the_roe_start : ∃ (p : Problem) (W : Grid), readProblem hllBytes = some p ∧
    W = ((1 / 4, -7 / 10), (1, 1 / 10)) ∧
    ∀ (N : ℕ) (lam : ℕ → ℝ), (∀ k < N, 0 < lam k ∧ lam k * p.gridSpeed 1 (p.run 1 lam W k) ≤ 1) →
      ∀ k ≤ N, 0 < (p.run 1 lam W k).1.1 ∧ 0 < (p.run 1 lam W k).2.1 ∧ p.DefinedGrid 1 (p.run 1 lam W k)
```

The same start on a row of any length `n`, with the jump behind any cell `a`:

```lean
theorem hll_run_from_rowStart : ∃ p : Problem, readProblem hllBytes = some p ∧
    ∀ (n a N : ℕ) (lam : ℕ → ℝ),
      (∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * p.speedAt 1 (p.rowRun 1 n lam (rowStart a) k i) ≤ 1) →
      ∀ k ≤ N, (∀ i < n, 0 < (p.rowRun 1 n lam (rowStart a) k i).1) ∧
        p.DefinedRow 1 n (p.rowRun 1 n lam (rowStart a) k)
```

## The problem file and the solver

`problem.json` differs from the [file for Roe's scheme](../derived-cfl/fixtures/problem.json) in two entries: the flux,
and the list of conditions on pairs of cells, which is empty. The speeds are those of PyClaw's
[`shallow_hll_1D`](../../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py). PyClaw takes the min and the
max over four numbers each. The file leaves out two of the four in each, which never decide the result.

That the file gives PyClaw's flux is a test, not a proof. `tests/test_hll_run_lean.py` evaluates the formulas of the
file in binary64 on 6000 seeded random faces and compares both components with f(q_l) + amdq of the vendored solver.
With S the larger |u| + √(g·h) of the two cells, the errors stay below 1e-11 · S(hL + hR) for the depth and
1e-11 · S²(hL + hR) for the momentum. All three branches of the solver are reached, and a flux with one speed left out
is rejected.

## Axioms, modules and proof

For all eight theorems that `check.py` prints, Lean prints `depends on axioms: [propext, Classical.choice, Quot.sound]`.
There is no `sorry` and no `native_decide`, and we add no axiom.

| module | content |
|---|---|
| `HllProblem.lean` | the bytes of the file and what the reader gives for them; written by `check.py` |
| `Flux.lean` | the flux as a readable formula; it is defined at every face with positive depths |
| `Face.lean` | the bounds on the wave speeds and on the depth flux at one face |
| `Step.lean` | one step: one cell, then a row |
| `HllRun.lean` | the three theorems above |

Write p = max(s2, 0) and q = max(−s1, 0) for the outer speeds of a face, and S = 1/lam. At CFL number at most 1, each
cell has |u| + √(g·h) ≤ S. Then p ≤ S and q ≤ S at each face, by the lemma on the state CFL in SCOPE.md. This gives,
for the depth flux F between a left cell (hL, uL) and a right cell (hR, uR),

    −(S − uR)/2 · hR ≤ F ≤ (S + uL)/2 · hL,

with a strict upper bound if q > 0 and a strict lower bound if p > 0. A cell of depth h and velocity u so loses at most
(S + u)/2 · h through its right face and (S − u)/2 · h through its left face. Together that is S · h, which times lam
is h. One of the two bounds is always strict, so the depth stays above 0 even at CFL number 1.

The hand proof writes the update as a combination of the three depths instead. The bounds behind it are the same.

## The recorded run

`check.json`: nine modules, one Lean process at a time, 77.8 s in all, peak 2.52 GiB.

Each change below keeps the proof. Lean rejects all three, with an error in the theorem named.

| change | errors in |
|---|---|
| CFL number at most 2 | `hll_run_positive`, `hll_run_from_the_roe_start`, `hll_run_from_rowStart` |
| uR + cR dropped from s2 | `flux_fst`, `flux_snd`, `defined_pair` |
| depths > 1/100 | `hll_run_positive`, `hll_run_from_the_roe_start`, `hll_run_from_rowStart` |

The second change is made in the problem file. The third replaces 0 by 1/100 for the depths of the start and of the
run. Such an error shows that the proof does not fit the changed statement, not that the statement is false. But all
three are false, by one step on two cells with g = 1. These numbers are by hand and tested in binary64, not in Lean:

| change | cells (h, m) | lam | after the step |
|---|---|---|---|
| CFL number at most 2 | (1, −6), (25, 150) | 2/11 | depth −11 in cell 2 |
| uR + cR dropped from s2 | (4, −24), (4, 24) | 1/8 | depth −4/5 in cell 1 |
| depths > 1/100 | (1/25, −19/125), (1/25, 19/125) | 1/4 | depth 1/500 in both cells |

## Not covered

- Floating-point arithmetic. In binary64 the step can return a depth of 0.0
  ([HLL_FLOAT.md](../../milestone-sw/HLL_FLOAT.md)).
- PyClaw's code and its step rule. The link to the code is the test above.
- Periodic grids. For those, [ShallowWaterHLL.lean](../../../lean/PhysVerify/ShallowWaterHLL.lean) has theorems about
  one step.
- Order 2.
- CFL numbers above 1. The theorem does not say that HLL fails there; the example at 2 is one step.
- How small the depths get. The theorem gives no lower bound other than 0.

## How to run it

You need `uv`, Lean through `elan`, and GNU time at `/usr/bin/time` (on Debian and Ubuntu: the package `time`). From
the top of the repository:

```
cd lean && lake exe cache get && cd ..     # the prebuilt Mathlib, several GB; a full `lake build` is not needed
uv run python research/next-paper/hll-run-lean/check.py
```

With a built Mathlib of the same version elsewhere, skip the first line and add `--packages DIR`, where DIR is its
`.lake/packages`.

The script first compares `HllProblem.lean` with what it writes for `problem.json` and stops if they differ. Then it
compiles everything from source except Mathlib, prints the statements and axioms, and runs the three changes. With
`--write` it records the run. `tests/test_hll_run_lean.py` compares the record with the files, without Lean. CI does
not run Lean on this proof.
