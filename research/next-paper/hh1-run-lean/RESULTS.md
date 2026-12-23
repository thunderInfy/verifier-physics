# Roe with Harten and Hyman's first fix keeps every depth positive at state CFL at most 2/3, in Lean

**Take Roe's scheme for the shallow water equations with the first of the two fixes of Harten and Hyman ("hh1"), on a
row of cells with a ghost copy at each end. From any positive depths and any momenta, every depth stays positive for the
whole run, as long as every step has a state CFL number of at most 2/3. This is the exact limit: for every larger CFL
number there is a start with positive depths from which one step gives a negative depth.** Without a fix there is no
such limit: a run of Roe's scheme can reach a negative depth however small the CFL limit is
([roe-run-lean](../roe-run-lean/RESULTS.md)).

The theorem is about the flux read from the bytes of [problem.json](problem.json). The reader, the grid and the run are
those used there and for [HLL](../hll-run-lean/RESULTS.md). The scheme is of order 1, in real arithmetic.

Our proof by hand is in [ROE_EFIX_BOUND.md](../../milestone-sw/ROE_EFIX_BOUND.md). That such fixes can help Roe's scheme
stay positive has been remarked in the literature before. Lean 4.30.0-rc1, 2026-12-23.

## The statement

`Problem`, `readProblem` and `speedAt` are those of `../roe-lean/Statement.lean`. `Row`, `rowRun`, `rowStep`,
`PositiveRow` and `DefinedRow` are quoted in the [RESULTS.md of roe-run-lean](../roe-run-lean/RESULTS.md). All are
unchanged. `hh1Bytes` are the bytes of `problem.json`. A state is a pair (depth, momentum), and `lam k` is dt/dx in
step `k`. From `Hh1Run.lean`:

```lean
theorem hh1_run_positive : ∃ p : Problem, readProblem hh1Bytes = some p ∧
    ∀ (g : ℝ) (n : ℕ) (W : Row), 0 < g → (∀ i < n, 0 < (W i).1) →
      ∀ (N : ℕ) (lam : ℕ → ℝ),
        (∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * p.speedAt g (p.rowRun g n lam W k i) ≤ 2 / 3) →
        ∀ k ≤ N, (∀ i < n, 0 < (p.rowRun g n lam W k i).1) ∧
          p.PositiveRow g n (p.rowRun g n lam W k) ∧ p.DefinedRow g n (p.rowRun g n lam W k)
```

`p.rowRun g n lam W k` is the row before step `k`, counted from 0. The CFL number of a step is taken on the row it
starts from, with |m/h| + √(g·h) as the speed of a cell. It may be exactly 2/3. `DefinedRow` says that no formula of the
file divides by 0 or takes the root of a negative number, in any cell or at any face. It is part of the conclusion.

What one cell can lose through one face, from `Face.lean`. Here `S` is any bound on the speed of the two cells:

```lean
theorem one_face {g S : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1)
    (sU : |U.2 / U.1| + √(g * U.1) ≤ S) (sV : |V.2 / V.1| + √(g * V.1) ≤ S) :
    hh1.numericalFlux.1.value (pairEnv g U V) < U.1 * (3 / 2 * S + U.2 / U.1 / 2) / 2 ∧
      -hh1.numericalFlux.1.value (pairEnv g U V) < V.1 * (3 / 2 * S - V.2 / V.1 / 2) / 2
```

## The fix in the file

`problem.json` differs from the file for HLL only in the flux. For a wave of speed l at the face, whose speed is lL in
the left and lR in the right cell, Harten and Hyman take d = max(0, l − lL, lR − l) and replace |l| by d where |l| < d.
The file writes max(|l|, l − lL, lR − l) instead, and writes each max as a min with signs changed, because the reader
knows `min` and `abs` only. `Flux.lean` proves that the flux of the file is built with this q:

```lean
noncomputable def fixedSpeed (l lL lR : ℝ) : ℝ := max (max |l| (l - lL)) (lR - l)
```

and that it is the q of the definition with d:

```lean
theorem fixedSpeed_eq (l lL lR : ℝ) : fixedSpeed l lL lR =
    if max (max 0 (l - lL)) (lR - l) ≤ |l| then |l| else max (max 0 (l - lL)) (lR - l)
```

That the file gives the flux of the script behind [ROE_EFIX.md](../../milestone-sw/ROE_EFIX.md) is a test, not a proof.
`tests/test_hh1_run_lean.py` evaluates the formulas in binary64 on 6000 seeded random faces and compares both components
with `middle_flux` of `roe_efix.py`. That function has g = 1, so the test scales depth and momentum by g. With S the
larger |u| + √(g·h) of the two cells, the errors stay below 1e-11 · S(hL + hR) for the depth and 1e-11 · S²(hL + hR) for
the momentum. Each wave goes left, goes right and is fixed on some of the faces. A flux without the fix on wave 1 is
rejected, and so are the second fix and no fix.

## Above 2/3

From `Limit.lean`, the start for g = 1:

```lean
def apart (t V : ℝ) : Row := fun i => if i = 0 then (1, -V) else (t ^ 2, t ^ 2 * (V + 1 - t))
```

The row has two cells. Both have the CFL number `C`, and the first has a negative depth after one step:

```lean
theorem hh1_limit : ∃ p : Problem, readProblem hh1Bytes = some p ∧
    ∀ C : ℝ, 2 / 3 < C → ∃ t V lam : ℝ, 0 < lam ∧ (∀ i, 0 < (apart t V i).1) ∧
      (∀ i < 2, lam * p.speedAt 1 (apart t V i) = C) ∧ (p.rowStep 1 2 lam (apart t V) 0).1 < 0
```

The proof takes t = (3C/2 − 1)/(2C), V = 3/(3C/2 − 1) + 2 and lam = C/(V + 1). The two cells move apart, at a speed that
grows as C comes down to 2/3. So 2/3 is the limit over all starts. For a given start a larger CFL number may be safe.

## Axioms, modules and proof

For all ten theorems that `check.py` prints, Lean prints only `propext`, `Classical.choice` and `Quot.sound` as axioms.
There is no `sorry` and no `native_decide`, and we add no axiom.

| module | content |
|---|---|
| `Hh1Problem.lean` | the bytes of the file and what the reader gives for them; written by `check.py` |
| `Flux.lean` | the flux as a readable formula; it is defined at every face with positive depths |
| `CaseClosing.lean` | the face inequality when the velocity does not grow from left to right |
| `CaseDeep.lean` | the same when it grows and the right cell is at least as deep as the left |
| `CaseShallow.lean` | the same when it grows and the left cell is at least as deep as the right |
| `Face.lean` | scaling to left depth 1, the three cases together, the reflection |
| `Step.lean` | one step: one cell, then a row |
| `Hh1Run.lean` | the theorem on the whole run |
| `Limit.lean` | the start and the step above 2/3 |

A cell of depth h and velocity u loses less than h(3S/2 + u/2)/2 through its right face and less than h(3S/2 − u/2)/2
through its left face. Together that is 3/2 · S · h. With S = (2/3)/lam, lam times this is h, so the depth stays above
0. The first bound is the work. The second follows by looking at the face from the other side.

For the first bound, scale the left depth to 1 and let t² be the right depth, u the left velocity and W = S − u. The
bound is then M < 3/2 · W, with M as in the hand proof. The Lean proof follows the page in its cases. It differs in
these points:

- It proves M < 3/2 · W in every case. The page proves M ≤ W in most of them, which is more than needed here.
- `max` and `|·|` are removed once, in `largest_fixedSpeed`: (q − l)/2 is the largest of four linear expressions.
- Right cell deeper, wave 1 to the left, mean velocity negative (2a on the page): the page uses the second fix as a
  lower bound and a derivative. Lean splits by the sign of the right velocity and completes a square instead.
- Right cell deeper, wave 1 fixed (2b): t ≤ 3/2 · c replaces a bound with √2.
- Left cell deeper, wave 1 fixed and wave 2 to the right (3c): one polynomial bound with rational numbers replaces the
  two ranges of t.

We found no step of the page to be wrong.

## The recorded run

`check.json`: thirteen modules, one Lean process at a time, 368.7 s in all, peak 2.59 GiB.

Each change below keeps the proof. Lean rejects all three, with an error in the theorem named.

| change | errors in |
|---|---|
| CFL number at most 1 | `hh1_run_positive` |
| q1 = \|l1\| | `flux_fst`, `flux_snd` |
| depths > 1/100 | `hh1_run_positive` |

The second change is made in the problem file: wave 1 is not fixed. The third replaces 0 by 1/100 for the depths of the
start and of the run. Such an error shows that the proof does not fit the changed statement, not that the statement is
false. But all three are false, by one step with g = 1. For the first, `hh1_limit` with C = 1 is a proof. The numbers
below are tested in binary64, not in Lean:

| change | cells (h, m) | lam | after the step |
|---|---|---|---|
| CFL number at most 1 | (1, −4), (1/4, 9/8) | 1/5 | depth −0.0937 in cell 1 |
| q1 = \|l1\| | (1/16, −19/80), (1/100, 1/25), (1/16, 21/160) | 20/123 | depth −0.1519 in cell 2 |
| depths > 1/100 | (1/64, 0), (1/64, −1/32), (1/64, 1/32) | 16/51 | depth 0.0058 in cell 2 |

## Not covered

- Floating-point arithmetic.
- Order 2.
- The second fix of Harten and Hyman.
- The fix in Clawpack's Fortran solver. It compares the middle state with one cell and is a different formula
  ([ROE_EFIX.md](../../milestone-sw/ROE_EFIX.md), section 1).
- Whether the run reaches its final time. The time steps may shrink so fast that it never does; positive depths alone do
  not exclude that.
- How small the depths get. The theorem gives no lower bound other than 0.
- Periodic grids.

## How to run it

You need `uv`, Lean through `elan`, and GNU time at `/usr/bin/time` (on Debian and Ubuntu: the package `time`). From
the top of the repository:

```
cd lean && lake exe cache get && cd ..     # the prebuilt Mathlib, several GB; a full `lake build` is not needed
uv run python research/next-paper/hh1-run-lean/check.py
```

With a built Mathlib of the same version elsewhere, skip the first line and add `--packages DIR`, where DIR is its
`.lake/packages`.

The script first compares `Hh1Problem.lean` with what it writes for `problem.json` and stops if they differ. Then it
compiles everything from source except Mathlib, prints the statements and axioms, and runs the three changes. With
`--write` it records the run. `tests/test_hh1_run_lean.py` compares the record with the files, without Lean. CI does
not run Lean on this proof.
