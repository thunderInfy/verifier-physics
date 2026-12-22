# NO-GO: one of the 24 sign cases is proved in Lean, but all 3905 leaves do not fit the limits

The bars, fixed before the work: the whole case proved, and an estimate for all leaves of at most 2 h and 8 GB. The case is
proved. The rate of this case alone gives 24 min and 5.85 GiB for all leaves, inside the limits. That rate does not
carry over: this case has polynomials of degree 3, and half of the leaves have degree 5. In timing runs on other cases,
two of the seven degree-5 cells tried needed more than 8 GB; one of them hit the limit we set and failed.
**The lower bound 333/400 stays open in Lean.** No novelty is claimed. Lean 4.30.0-rc1, Mathlib f369f66e, 2026-12-22.

## The statements, as compiled
```lean
def LowerBound (p : Problem) (c : ℝ) : Prop :=
  ∀ (g lam : ℝ) (U1 U2 U3 : State), p.Admissible g U1 U2 U3 → p.Defined g U1 U2 U3 → 0 < lam →
    lam * p.S g U1 U2 U3 ≤ c → 0 < p.step g lam U1 U2 U3
def FailingCase (p : Problem) (c : ℝ) : Prop :=
  ∃ (g lam : ℝ) (U1 U2 U3 : State), p.Admissible g U1 U2 U3 ∧ p.Defined g U1 U2 U3 ∧ 0 < lam ∧
    lam * p.S g U1 U2 U3 ≤ c ∧ p.step g lam U1 U2 U3 < 0
def Cell.LeftBound (C : Cell) : Prop :=
  ∀ h m U T φ : ℝ, C.Holds U T φ → p.Positive 1 (h, m) → p.Pair 1 (h, m) (1, U) →
    p.speedAt 1 (h, m) < T → p.speedAt 1 (1, U) < T → m ≤ 0 → 0 ≤ uRoe h m 1 U - cRoe 1 h 1 →
    0 ≤ T / (832563 / 1000000) - φ + p.F 1 (h, m) (1, U)
theorem reads : readProblem bytes = some p
theorem defined (h : p.Admissible g U1 U2 U3) : p.Defined g U1 U2 U3
theorem failing : p.FailingCase (442853 / 500000)
theorem sign_case : ∀ C ∈ cells, C.LeftBound
def OpenTarget : Prop := p.LowerBound (333 / 400)   -- OPEN: a definition, not a theorem
```

`depth_flux` proves that the depth flux read from the bytes is the formula for F in section 1 of `../derived-cfl/ROE_BOUND.md`.
All five theorems depend on `propext`, `Classical.choice`, `Quot.sound` only. No `native_decide`, no `sorry`, no new axiom.

## The sign case
Leaves per case in the certificate; n numbers the signs of the wave speeds as the program does; [degree of the polynomial]:

| face, sign of v_j | v2 > 0: n = 0, 1, 2, 3 | v2 < 0: n = 0, 1, 2, 3 |
|---|---|---|
| right, + | 208 [5], 109 [1] | 203 [5], 308 [3], 108 [1], 92 [5] |
| right, − | 153 [5], 80 [3], 77 [1], 77 [5] | 85 [5], 117 [3] |
| left, + | 201 [5], 276 [3] | 52 [5], 35 [1], 40 [3], 35 [5] |
| left, − | 420 [5], 270 [1], **461 [3]**, 256 [5] | 134 [5], 108 [1] |

- **Proved:** the largest case, 461 leaves in 8 cells (61 with nonnegative coefficients, 233 excluded, 167 with multipliers):
  v2 ≥ 0, left face, v1 ≤ 0, both wave speeds ≥ 0. `sign_case` is about the flux read from the bytes, at h2 = g = 1.
- **Open:** the other 23 cases; that the cells cover every (v2, T) that can occur; adding (R) and (L); scaling back.
- **Method:** one checker, proved sound once (`check_sound`), run by `decide +kernel` on the cuts and multipliers as data. All
  leaves have the same three forms, so one proof serves all, and a leaf costs data, not a generated proof. Cells, φ, cuts,
  multipliers and root bounds are untrusted.
- **The density argument (section 8) is not needed here.** With the five slacks strict, an excluded leaf is contradicted on
  the closed cell too, so cell faces and zero momenta are covered. A wave speed equal to 0 is not covered by that alone,
  because its constraint is then 0. There we decrease a = √h1 slightly at fixed v2, T, φ and v1, which makes the wave speed positive, and
  pass to the limit in this one variable (`closed_of_check`).

## Cost (`/usr/bin/time -v`, three runs, after 18:00 UTC, one Lean process)
| module | wall, 3 runs (s) | peak (GiB) |
|---|---|---|
| **`Leaves`, the per-leaf work** | 171.49, 166.8, 229.92 | 5.85, 5.79, 5.79 |
| `SignCase`, from the formula to the polynomial | 9.65, 9.55, 9.86 | 2.33 |
| `Checker`; `Failing` | 6.31, 6.34, 6.36; 13.31, 13.15, 13.51 | at most 2.34 |
| `RoeProblem` | 6.55, 6.74, 6.73 | at most 2.51 |
| `Statement`; `SpecReader` (the JSON reader, unchanged) | 24.86, 25.95, 25.39; 28.69, 19.66, 19.54 | at most 2.46 |

All but `Leaves` are compiled once. We do not know why its third run was slower.
**Other cases, timing only.** The kernel ran the checker on nine cells from eight other cases, all with v2 > 0, one run each.
These polynomials are copied from the program and not linked to the flux, so **the runs prove nothing about the scheme**.

| case of degree 5: face, v_j, n | leaves (with multiplier) | wall (s) | peak (GiB) |
|---|---|---|---|
| right, +, 0 | 18 (10) | 73.38 | 6.13 |
| right, −, 0 | 11 (7) | 65.61 | 5.18 |
| right, −, 0, a second cell | 48 (35) | 643.8, **failed** | 9.04 |
| right, −, 3 | 10 (6) | 41.52 | 4.64 |
| left, +, 0 | 26 (11) | 75.59 | 6.30 |
| left, −, 0 | 49 (17) | 118.67 | **8.12** |
| left, −, 3 | 16 (2) | 16.84 | 3.20 |

The failure is "(kernel) excessive memory consumption detected", with Lean's memory limit set to 9000 MB. One cell each of degree
3 (left, +, 1) and 1 (left, −, 1) took 5.38 s and 5.9 s, at most 2.47 GiB; neither has a multiplier leaf.

**Estimates for all 3905 leaves (not measurements).** At the rate of the proved case: 24 min. With the rate of the probed cell
for its case and the mean rate of its degree elsewhere: 98 min (degree 5: 91, 3: 6, 1: 1), without the failed cell. With that
cell counted at the time it ran before it stopped: 121 min, still too low. So time is at the edge of the bar, and
one cell per case is a small sample. What blocks it is memory in the degree-5 cells. One module per subtree should cap that;
we did not try it, and it does not lower the time.

## Mutations: all fail, for the intended reason
| change | what Lean reports |
|---|---|
| none (cell 1 alone) | passes |
| depth flux `/(2*sqrt` to `/(3*sqrt`, in the bytes only | `reads` fails; `#eval` shows the bytes are read, but not as `p` |
| the same, with `p` written again to match | `reads` passes; `depth_flux` stops at `… / (3 * …) = … / (2 * …)` |
| φ of cell 1 at one generator, 629967 to 692964 | `decide` proves the check is false; 3 multiplier leaves fail |
| first multiplier of cell 1, less 10 % | `decide` proves the check is false; 1 multiplier leaf fails |

For the first change Lean's own message is only "Error pretty printing: maximum recursion depth", hence the `#eval`. Doubling that
multiplier still passes. That is correct: any multiplier that works is a proof, and there is room at this leaf.

## Trusted, and how to run it
- Trusted: Lean's kernel, Mathlib and the three axioms; the definitions in `Statement.lean`, with the JSON reader behind them, as
  the meaning of the file; the comparison of the byte list with `problem.json` (`tests/test_roe_lean.py`). CI does not run Lean.
- `check.py write` makes `RoeProblem.lean` and `Leaves.lean`, then `build`, `measure`, `probe`, `estimate`, `mutants`. Raw
  records: `runs.json`. Mathlib was read from another built checkout with `--packages`.
