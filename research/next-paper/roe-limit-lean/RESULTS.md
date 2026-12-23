# The exact state-CFL limit for a positive depth after one step of Roe's scheme, in Lean

This is a limit we proved by hand on 18 Dec, now in Lean: the state half of
[ROE_WET.md](../../milestone-sw/ROE_WET.md#sharp-limits). It is about the flux read from the bytes of the
[problem file](../derived-cfl/fixtures/problem.json). The data are three neighbouring cells with positive depths and
g > 0, and both pairs of neighbours satisfy the pair condition of the file, v_R − v_L < 2(√(g·h_L) + √(g·h_R)), where v is
the velocity. From such data the depth stays positive after one step whenever `lambda*S <= c`, **exactly for the c > 0
with 864c³ − 1161c² + 738c − 343 ≤ 0**. Here `lambda` = dt/dx and `S` is the largest |v| + √(g·h) of the three cells.
The limit is the one real root of that cubic, about 0.885433, and it is itself safe. Above it there is a failing case
for every c.

This closes the gap that [roe-lean](../roe-lean/RESULTS.md) left between 333/400 and 442853/500000. The
[blind run](../derived-cfl/RUN_REPORT.md) did not find this limit: its lower number stays 0.8325, and its verdict stays
"missed both bars". No novelty is claimed. Lean 4.30.0-rc1, 2026-12-23.

## The theorems

`p` is the problem read from the file. `LowerBound`, `FailingCase`, `Admissible`, `step`, `S` and `speedAt` are those of
`../roe-lean/Statement.lean`, unchanged. With b(r) = √((1+r²)/2):

```lean
noncomputable def T (r : ℝ) : ℝ := (bRoe r * (1 - r ^ 2) + 2 * r * (1 + r)) / (1 + bRoe r + 2 * r)

theorem middle_cell {c : ℝ} (hc0 : 0 < c) (hc : ∀ r, 0 < r → c * T r ≤ 1) {g lam : ℝ} {U1 U2 U3 : State}
    (adm : p.Admissible g U1 U2 U3) (hlam : 0 < lam) (hcfl : lam * p.speedAt g U2 ≤ c) :
    0 < p.step g lam U1 U2 U3 :=

theorem lowerBound_iff {c : ℝ} (hc : 0 < c) : p.LowerBound c ↔ ∀ r, 0 < r → c * T r ≤ 1 :=

theorem failingCase_iff {c : ℝ} (hc : 0 < c) : p.FailingCase c ↔ ∃ r, 0 < r ∧ 1 < c * T r :=

theorem safe_177_200 : p.LowerBound (177 / 200) :=

theorem fails_886_1000 : p.FailingCase (886 / 1000) :=

theorem lowerBound_iff_cubic {c : ℝ} (hc : 0 < c) :
    p.LowerBound c ↔ 864 * c ^ 3 - 1161 * c ^ 2 + 738 * c - 343 ≤ 0 :=

theorem failingCase_iff_cubic {c : ℝ} (hc : 0 < c) :
    p.FailingCase c ↔ 0 < 864 * c ^ 3 - 1161 * c ^ 2 + 738 * c - 343 :=

theorem result : ∃ p, readProblem bytes = some p ∧
    (∀ c, 0 < c → (∀ r, 0 < r → c * T r ≤ 1) → ∀ (g lam : ℝ) (U1 U2 U3 : State), p.Admissible g U1 U2 U3 →
      0 < lam → lam * p.speedAt g U2 ≤ c → 0 < p.step g lam U1 U2 U3) ∧
    (∀ c, 0 < c → ((p.LowerBound c ↔ ∀ r, 0 < r → c * T r ≤ 1) ∧
      (p.FailingCase c ↔ ∃ r, 0 < r ∧ 1 < c * T r))) ∧
    p.LowerBound (177 / 200) ∧ p.FailingCase (886 / 1000) ∧
    (∀ c, 0 < c → ((p.LowerBound c ↔ 864 * c ^ 3 - 1161 * c ^ 2 + 738 * c - 343 ≤ 0) ∧
      (p.FailingCase c ↔ 0 < 864 * c ^ 3 - 1161 * c ^ 2 + 738 * c - 343))) :=
```

`middle_cell` needs only the speed of the middle cell, not the largest of the three. For all eight theorems Lean prints
`depends on axioms: [propext, Classical.choice, Quot.sound]`. There is no `sorry`, no `native_decide` and no new axiom.

| module | content |
|---|---|
| `Loss.lean` | T, the loss of depth at one face, and the bound for both faces together |
| `MiddleCell.lean` | scaling to depth 1 and g = 1; `middle_cell` |
| `StateLimit.lean` | the failing data; the two equivalences with T; the two decimals |
| `Limit.lean` | the root of the cubic; the point r0 where equality holds; the equivalences with the cubic; `result` |

## The recorded run

`check.json`: seven modules, one Lean process at a time, 271.8 s in all, peak 2.50 GiB. This was the first run after
`lake exe cache get`, on a machine doing other work; the first module alone took 197 s. An earlier run of the same Lean
files, with Mathlib already in use, took 87.8 s.

Each changed statement below keeps its proof. Lean rejects all four, with an error in the theorem named. That shows that
the proof depends on what was changed; it does not by itself prove the changed statement false.

| change | errors in |
|---|---|
| LowerBound (886/1000) | `safe_177_200` |
| FailingCase (177/200) | `fails_886_1000` |
| 343 to 344 in the cubic, everywhere | `b0_sq`, `T_r0`, `tangent`, `mul_T_le_at_root` |
| c * T r < 1 in the equivalence for LowerBound | `lowerBound_iff` |

## Not covered

- More than one step. For a whole run no positive limit exists: see [roe-run-lean](../roe-run-lean/RESULTS.md).
- Dry pairs: the data must satisfy the pair condition of the file, v_R − v_L < 2(√(g·h_L) + √(g·h_R)).
- Roe's scheme with an entropy fix.
- Two dimensions, bed slope, boundaries.
- Floating-point arithmetic.
- PyClaw's code. The theorem is about the formulas in the problem file.
- The limit for wave CFL (1/A in ROE_WET.md). It is proved by hand only.

## How to run it

You need `uv`, Lean through `elan`, and GNU time at `/usr/bin/time` (on Debian and Ubuntu: the package `time`). From the
top of the repository:

```
cd lean && lake exe cache get && cd ..     # the prebuilt Mathlib, several GB; a full `lake build` is not needed
uv run python research/next-paper/roe-limit-lean/check.py
```

With a built Mathlib of the same version elsewhere, skip the first line and add `--packages DIR`, where DIR is its
`.lake/packages`.

The script first compares the bytes in `RoeProblem.lean` with `problem.json` and stops if they differ. Then it compiles
everything from source except Mathlib, prints the statements and axioms, and runs the four changes. With `--write` it
records the run. `tests/test_roe_limit_lean.py` compares the record with the files, without Lean.
CI does not run Lean on this proof.
