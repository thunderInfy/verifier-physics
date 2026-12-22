# GO: two of the 24 sign cases are proved in Lean, and all 3905 leaves are estimated at 50 min and 4.03 GiB

The bars, unchanged: both cases proved with the link to the flux, and an estimate for all 3905 leaves of at most 2 h and 8 GB,
counting every module with its imports, one Lean process at a time. We spelled out this counting rule after the first timings.
**The lower bound 333/400 stays open in Lean.** No novelty is claimed. Lean 4.30.0-rc1, Mathlib f369f66e, 2026-12-22.

**We changed the method after seeing numbers.** The first checker met the bars on its own case, but not on others: cell 7 below
took 65.6 s and 5.18 GiB; cell 4 failed with "(kernel) excessive memory consumption detected" after 643.8 s at 9.04 GiB (limit
9000 MB); a cell of (left, −, v2 > 0, n = 0) needed 8.12 GiB; the estimate was 98 min without the failed cell and at least 121 with
it. Two earlier tries at cell 4, made while a 2 h search was running, also failed: with the default recursion limit after 286 s at
9.2 GB, and with a higher `maxRecDepth` and an 11 GB limit after 606 s, out of memory. So kernel memory was the obstacle, not
recursion depth. Statement, certificate, case and bars stayed as they were. This is the last design under these bars.

## The statements, as compiled (`p` is the problem read from the bytes of the file)
```lean
def Cell.LeftBound (C : Cell) : Prop :=
  ∀ h m U T φ : ℝ, C.Holds U T φ → p.Positive 1 (h, m) → p.Pair 1 (h, m) (1, U) →
    p.speedAt 1 (h, m) < T → p.speedAt 1 (1, U) < T → m ≤ 0 → 0 ≤ uRoe h m 1 U - cRoe 1 h 1 →
    0 ≤ T / (832563 / 1000000) - φ + p.F 1 (h, m) (1, U)
def Cell.RightBound (C : Cell) : Prop :=
  ∀ h m U T φ : ℝ, C.Holds U T φ → p.Positive 1 (h, m) → p.Pair 1 (1, U) (h, m) →
    p.speedAt 1 (h, m) < T → p.speedAt 1 (1, U) < T → m ≤ 0 →
    uRoe 1 U h m - cRoe 1 1 h < 0 → 0 < uRoe 1 U h m + cRoe 1 1 h → 0 ≤ φ - p.F 1 (1, U) (h, m)
theorem sign_case : ∀ C ∈ cells, C.LeftBound         -- left, −, v2 > 0, n = 2: 461 leaves, 816 multiplier entries
theorem hard_sign_case : ∀ C ∈ cells, C.RightBound   -- right, −, v2 > 0, n = 0: 153 leaves, 3930 entries
theorem right_face (h2 : 0 < U2.1) (hh : 0 < h)      -- `left_face` likewise, with K + p.F g (h, m) U2
    (H : ∀ m, p.Pair g U2 (h, m) → p.speedAt g (h, m) < T → m ≠ 0 → uRoe U2.1 U2.2 h m - cRoe g U2.1 h ≠ 0 →
      uRoe U2.1 U2.2 h m + cRoe g U2.1 h ≠ 0 → 0 ≤ φ - p.F g U2 (h, m)) :
    ∀ m, p.Pair g U2 (h, m) → p.speedAt g (h, m) < T → 0 ≤ φ - p.F g U2 (h, m)
theorem flux_consistent (h : p.Positive g U) :
    p.numericalFlux.1.value (pairEnv g U U) = p.flux.1.value (cellEnv g U) ∧
      p.numericalFlux.2.value (pairEnv g U U) = p.flux.2.value (cellEnv g U)
```
These five and `reads`, `depth_flux`, `defined`, `failing` depend on `propext`, `Classical.choice`, `Quot.sound` only. No
`sorry`, no `native_decide`. **Clean rebuild first:** at c3b48f4a on main all seven modules compiled from nothing, with the
same axioms for `reads`, `depth_flux`, `defined`, `failing` and `sign_case`.

## Not proved
- The lower bound; the other 22 sign cases; that the cells cover every (v2, T); adding (R) and (L); scaling back from h2 = g = 1.
- `speed` is declared in the problem file. Nobody proves here that abs(m/h) + sqrt(g*h) is the largest wave speed of the PDE flux.
- **For the final assembly.** Zero wave speeds and zero momenta: `right_face` and `left_face` fill them in, with the middle state,
  the other depth, T and φ held fixed. So each state first gets one sign of v2 (either, if v2 = 0) and one cell, before either face
  is treated. The certificate lists only some sign combinations; the empty ones (for example w₋ > 0 > w₊) must be proved empty.

## What a leaf cost, and what changed
Leaves of cell 4 alone, first checker, wall seconds with 3.0 s of imports in each:

| leaf | read data | root bounds | + substitution | + products | + signs = all |
|---|---|---|---|---|---|
| multipliers, first / a larger one (105 coefficients) | 3.05 / – | 3.08 / 3.19 | 5.64 / 5.78 | 7.73 / 8.73 | 8.59 / 9.64 |
| nonnegative coefficients; excluded | 2.97; 2.94 | | | | 6.24; 2.97 |

So reading costs nothing, and the arithmetic on polynomials costs nearly all. Variants, on cells 4 and 7 only, seconds:

| variant | excluded | nonneg. | mult., first | mult., larger | cell 7 | cell 4 |
|---|---|---|---|---|---|---|
| first checker | 2.97 | 6.24 | 8.59 | 9.64 | 65.6, 5.18 GiB | failed, 9.04 GiB |
| one theorem per leaf | | | | | 44.61, 2.77 GiB | |
| + each polynomial evaluated once, before use | 2.63 | 5.42 | 6.81 | 8.20 | | |
| + integer arithmetic on recursors, short cuts for 0 | 2.62 | 3.26 | 3.73 | 4.01 | 10.21, 2.20 GiB | 56.16, 3.55 GiB |
| the last, but one theorem for the cell | | | | | 11.31, 2.53 GiB | |
| **committed:** the last, target of the hard case factored | | | | | 10.76, 2.56 GiB | 59.73, 3.73 GiB |

One theorem per leaf saves memory; the recursors save most of the time. Four versions of the checker and one trial file did not
compile. `check_sound` keeps its meaning. `Passes.split` joins leaves; each cell is a module.

## Cost of the committed design (`/usr/bin/time -v`, three runs, medians below)
| module | wall, 3 runs (s) | peak (GiB) |
|---|---|---|
| **easy case**, `Left1` … `Left8` (first checker: 171.49, 166.8, 229.92 s, 5.85 GiB) | 107.6, 98.0, 103.7 | 3.65 |
| **hard case**, `Right1` … `Right8` | 174.9, 203.7, 166.8 | 4.03 |
| links: `SignCase`; `RightCase` | 9.43, 10.54, 11.23; 6.90, 9.07, 8.38 | 2.33 |
| `SpecReader`; `Statement` | 19.75, 20.86, 23.34; 25.04, 26.51, 26.27 | 2.44 |
| `RoeProblem`; `Failing` | 6.61, 7.05, 6.84; 12.89, 13.71, 15.51 | 2.50 |
| `Face`; `Checker`; `Cells`; `SignCases` | 3.7, 3.7, 4.2; 6.7, 7.0, 8.9; 2.9, 3.3, 3.2; 3.1, 3.5, 3.2 | 2.27 |

**Estimate, not a measurement.** Sums of module medians, times the larger of the two ratios; each case also gets one link:
- 12 cases without a root: leaves 1989/461 = 4.315, entries 1537/816 = 1.884. 101.29 s × 4.315 = 437 s; links 12 × 10.54 = 126 s.
- 12 cases with a root: leaves 1916/153 = 12.523, entries 15259/3930 = 3.883. 179.68 s × 12.523 = 2250 s; links 12 × 8.38 = 101 s.
- Once: 85 s. **Total 2999 s = 50 min, peak 4.03 GiB.**

Doubts: scaling by leaves undercounts imports in small cells of the first kind, by about 110 s. The peak for the other cases is
assumed: the largest cell in multiplier entries (1600) was timed, but the largest in leaves (206, no root) was not; it can be split.

## Mutations
| change | what Lean reports (for the first three failures also "Error pretty printing: maximum recursion depth") |
|---|---|
| none (cell 1 of the hard case) | passes |
| φ at generator 2, less 10 % | leaf `n8` (multipliers) fails; the kernel proves `check … = false` |
| largest multiplier entry of the first such leaf, less 10 % | leaf `n1` (multipliers) fails; the kernel proves `check … = false` |
| depth flux `/(2*sqrt` to `/(3*sqrt`, in the bytes only | `reads` fails; `#eval`: the bytes are read, but not as `p` |
| the same, with `p` written again to match | `depth_flux` fails at `… / (3 * …) = … / (2 * …)`; so does `defined` |

**Our first two choices passed:** φ at generator 1 less 10 %, and the same multiplier plus 10 %. That is slack in the
certificate, not a hole: any φ and multiplier that satisfy the checks are a proof. We then tried more changes and chose two that fail.

## Trusted, and how to run it
Trusted: Lean's kernel, Mathlib, the three axioms, `Statement.lean` with the JSON reader, and the comparison of the bytes with
`problem.json` (`tests/test_roe_lean.py`; CI does not run Lean). Cells, φ, cuts and multipliers are not trusted. `check.py write`, then
`build`, `measure`, `estimate`, `mutants`; records: `runs.json`. `build` writes `Left*`, `Right*` (1.4 MB; sha256: `cells.sha256`).
