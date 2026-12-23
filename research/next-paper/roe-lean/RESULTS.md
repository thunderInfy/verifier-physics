# Proved in Lean about the flux read from the file's bytes: one step of the scheme in the problem file, from admissible data, keeps the depth positive whenever lambda*S <= 333/400

Also in Lean: a **failing case at 442853/500000**. So the best constant lies between 333/400 = 0.8325 and 0.885706.
The theorems here do not say where. The exact limit, about 0.885433, is a limit we proved by hand on 18 Dec, now in
Lean in [roe-limit-lean](../roe-limit-lean/RESULTS.md), by another proof. No novelty is claimed.
Lean 4.30.0-rc1, Mathlib f369f66e, 2026-12-22.

## The theorems, as compiled (`Lower.lean`; `p` is the problem read from the bytes of the file)
```lean
theorem lower : p.LowerBound (333 / 400) := lower_of_used_leaves all_pass
theorem result : ∃ p, readProblem bytes = some p ∧ p.LowerBound (333 / 400) ∧ p.FailingCase (442853 / 500000) :=
  ⟨p, reads, lower, failing⟩
-- LowerBound c: ∀ g lam U1 U2 U3, p.Admissible g U1 U2 U3 → p.Defined g U1 U2 U3 → 0 < lam →
--   lam * p.S g U1 U2 U3 ≤ c → 0 < p.step g lam U1 U2 U3                       (Statement.lean, unchanged)
```
Neither has a hypothesis; for this file `Defined` follows from `Admissible` (theorem `defined`). Lean prints for both: `depends on axioms: [propext, Classical.choice, Quot.sound]`. No `sorry`, no
`native_decide`, no new axiom in any of the 141 modules; `check.py` looks for them before it compiles, and again in `confirm`.

| piece | theorem | file |
|---|---|---|
| each leaf: one theorem, `decide +kernel` on integers | `n0`, `n1`, …; per cell `ok : Passes S V` | the cell modules |
| all cells of a sign case; the 20 cases together | `Rpp0` … `Lmp2`; `all_pass` | `Lower` |
| one link per face, signs as parameters | `right_of_passes`, `left_of_passes` | `Links` |
| empty sign combinations | `not_neg`, `not_pos`, `not_crossed`; together `wave_cases` | `Links` |
| coverage, from a checked cut tree with the 6 dropped cells | `Cut.sound`, `cut_ok`, `negCut_ok`, `covered` | `Coverage`, `Outer`, `LowerBound` |
| sign of v2, then cell and φ, then both faces | `faces` | `LowerBound` |
| scaling, and the sum of both faces at any h2, g | `flux_scale`, `speed_scale`, `pair_scale`, `flux_difference` | `LowerBound` |
| margin: S < T and λT < C1, no limit | `lower_of_used_leaves` | `LowerBound` |

v2 = 0 and points on cell faces need no limit: the links hold on the closed cells. **Against `ROE_BOUND.md`:** no step was
wrong. Lean replaces two arguments: T is chosen between S and C1/λ instead of letting T decrease to S (section 3), and closed
cells with `Face.lean` replace the density argument (section 8). For `pos` with v2 and v_j of opposite signs, the certificate
also lists the constraint w₊ > 0. No tree uses it, and our system leaves it out.

## Cells and leaves
Counted by `check.py confirm` in the module texts on disk, after comparing them with `cells.sha256`. The counts are the
same in both builds (see "Time and memory"). The times in this table are those of the first build, one run each.

| case | v2 | face | v_j | speeds | cells | out / pos / mult | leaves | s, first build |
|---|---|---|---|---|---|---|---|---|
| Rpp0 | + | right | + | mixed | 8 | 84 / 14 / 110 | 208 | 249.8 |
| Rpp1 | + | right | + | pos | 8 | 44 / 65 / 0 | 109 | 30.6 |
| Rpm0 (`Right1` …) | + | right | − | mixed | 8 | 32 / 22 / 99 | 153 | 157.8 |
| Rpm1 | + | right | − | neg | 8 | 39 / 41 / 0 | 80 | 29.8 |
| Rpm2 | + | right | − | pos | 8 | 31 / 46 / 0 | 77 | 28.1 |
| Lpp0 | + | left | + | mixed | 8 | 98 / 33 / 70 | 201 | 114.2 |
| Lpp1 | + | left | + | pos | 8 | 115 / 161 / 0 | 276 | 48.1 |
| Lpm0 | + | left | − | mixed | 8 | 226 / 109 / 85 | 420 | 209.8 |
| Lpm1 | + | left | − | neg | 8 | 241 / 29 / 0 | 270 | 49.8 |
| Lpm2 (`Left1` …) | + | left | − | pos | 8 | 233 / 61 / 167 | 461 | 125.1 |
| Rmm0 | − | right | − | mixed | 4 | 40 / 14 / 31 | 85 | 36.0 |
| Rmm1 | − | right | − | neg | 4 | 47 / 70 / 0 | 117 | 22.1 |
| Rmp0 | − | right | + | mixed | 4 | 109 / 46 / 48 | 203 | 92.0 |
| Rmp1 | − | right | + | neg | 4 | 114 / 62 / 132 | 308 | 73.4 |
| Rmp2 | − | right | + | pos | 4 | 80 / 28 / 0 | 108 | 20.7 |
| Lmm0 | − | left | − | mixed | 4 | 55 / 5 / 74 | 134 | 83.3 |
| Lmm1 | − | left | − | neg | 4 | 42 / 66 / 0 | 108 | 19.9 |
| Lmp0 | − | left | + | mixed | 4 | 16 / 8 / 28 | 52 | 30.7 |
| Lmp1 | − | left | + | neg | 4 | 14 / 21 / 0 | 35 | 14.5 |
| Lmp2 | − | left | + | pos | 4 | 22 / 18 / 0 | 40 | 14.7 |
| **all 20** | | | | | **120** | 1682 / 919 / 844 | **3445** | 1450.4 |

The certificate has 3905 leaves. The other **460** belong to the 4 cases w₋ > 0 > w₊ (`crossed`: 77, 256, 92, 35), which are
impossible (`not_crossed`), so the theorem does not need them. Lean had accepted the smallest cell of each; they are still built.

## Time and memory
**First build, all 141 modules, one Lean process at a time: 1691 s = 28 min of wall time, peak 4.75 GiB** (`Rmp1_3`), with
`/usr/bin/time -v`, 4 CPUs, 15 GiB. No cell had to be split.

**Built a second time, 2026-12-22, from a clean checkout** of main at cbe6ec76, on the same machine and with the same Mathlib
build; Mathlib was not rebuilt. Two edits came first: the docstring of `LowerBound.lean`, and the name `BoundStatement` in
`RoeProblem.lean` (before: `OpenTarget`). All 141 modules compiled, 1587 s = 26 min, peak 4.75 GiB (`Rmp1_3`), and `confirm` passed.
Lean printed for `lower` and for `result`: `depends on axioms: [propext, Classical.choice, Quot.sound]`. Modules, leaves by kind
and case, axioms and Lean's messages are the same as in the first build; only times and peaks differ. No module's peak
changed by more than 8 %. Single times vary much more: `Rpp0_2` and `SpecReader` took a third of their first time, `Left6` and
`Left7` less than half, `Lpp0_5` and `Lpm0_5` twice as long. We did not look for the cause; a few light tests ran on the
machine during the second build.

| module | first build: wall (s) | peak (GiB) | second build: wall (s) | peak (GiB) |
|---|---|---|---|---|
| cell `Rpp0_2` | 144.2 | 3.79 | 44.5 | 3.93 |
| cell `Right4` | 57.4 | 3.87 | 58.0 | 4.09 |
| cell `Right6` | 53.9 | 3.62 | 56.2 | 3.49 |
| cell `Rmp1_3` | 53.5 | 4.75 | 54.8 | 4.75 |
| all 120 cells | 1450.4 | 4.75 | 1414.3 | 4.75 |
| the 17 modules that are not cells | 220.8 | 2.49 | 151.5 | 2.50 |
| of these, `SpecReader` | 99.9 | 2.41 | 29.8 | 2.44 |
| of these, `Lower` | 5.5 | 2.29 | 4.1 | 2.29 |

## Mutations
| change | what Lean reports |
|---|---|
| **`mult` leaf `n2` of cell `Rpp0_4`**: its largest entry less 10 %, more 10 %, or with the other sign | all three: only `n2` fails, and the kernel proves its check `false` |
| **`Lower.lean` without cell `Rpp0_4`**: neither imported nor used; or imported and not used | both: type mismatch in theorem `Rpp0`: `Passes … cell5.root` where `cell4.root` is expected |
| `Lower.lean` uses `Rpp0_4` but does not import it | unknown identifier `Rpp0_4.ok`, in theorem `Rpp0` |
| **outer cell** 3 (v2 > 0), one coordinate, (2, 5, 8) to (2, 5, 9) | coverage fails: the kernel proves `Cut.check … = false` |
| outer cell 2 (v2 < 0), (0, 3, 4) to (0, 3, 5); a kept cell claimed empty | both: `Cut.check … = false` |
| φ of outer cell 3 set to 0 | **coverage passes**, and must: it does not read φ |
| **sign of the flux** in (R), both speeds < 0, cell (+, right, −, neg) 1 | 5 `pos` leaves fail; the kernel proves each check `false` |
| sign of the flux in (L), both speeds < 0, cell (+, left, −, neg) 8 | 2 `pos` leaves fail, checks `false` |
| the same change, cell (−, left, +, neg) 1 | **passes**, and must: for v2 ≤ 0 the changed inequality is weaker |
| a sign in the rational part, mixed speeds, cell (−, left, −, mixed) 4 | 3 `pos` and 7 `mult` leaves fail, checks `false` |
| speed constraint w₋ < 0 replaced by w₊ > 0 (also true), cell (+, right, +, mixed) 3 | 6 `mult` leaves fail, checks `false`; `Links` still compiles |
| w₊ > 0 replaced by w₋ < 0 (also true), cell (−, right, −, mixed) 4 | **passes, and `Links` too**: harmless, both hold |
| w₋ > 0 replaced by w₋ < 0 (false), cell (+, right, +, pos) 3 | **cell passes**, no leaf uses it; `Links` fails in `waves_pos` |
| `Links.lean` compiled with each of the 4 other changed systems above | fails every time, in `goal_eval` |
| older, hard case (+, right, −, mixed): φ or a multiplier less 10 % | a `mult` leaf fails; φ at another generator less 10 % or that multiplier plus 10 % **pass**: slack, not a hole |
| older: `/(2*sqrt` to `/(3*sqrt` in the bytes; also with `p` rewritten | `reads` fails; `depth_flux` and `defined` fail |

All rows were run after the first full build, and not again after the second. The rows from "outer cell" on
had been run before the first full build too, with the same outcomes.

## Not proved
- The best constant. Nothing is said here about lambda*S between 333/400 and 442853/500000;
  [roe-limit-lean](../roe-limit-lean/RESULTS.md) proves the exact limit, without this certificate.
- **Real arithmetic only.** Nothing here is about floating-point rounding, or about a program that computes the step.
- `speed` is declared in the problem file. Nobody proves here that abs(m/h) + sqrt(g*h) is the largest wave speed of the PDE flux.
- One step from admissible data, for the depth. Nothing about many steps, accuracy or the momentum.

## Trusted, and how to run it
Trusted: Lean's kernel, Mathlib, the three axioms, `Statement.lean` with the JSON reader, and the comparison of the bytes with
`problem.json` (`tests/test_roe_lean.py`; CI does not run Lean). Cells, φ, cuts, trees and multipliers were found by a search
outside Lean. Lean does not need to trust it: it checks every leaf.
```
uv run python research/next-paper/roe-lean/check.py build --packages DIR     # DIR: a .lake/packages with a built Mathlib
uv run python research/next-paper/roe-lean/check.py confirm --packages DIR   # hashes, counts, axioms; then: mutants, mutants-lower
```
`build` writes the cell modules, which are not in git (sha256: `cells.sha256`), runs one Lean process at a time, and goes on
where it stopped. Records: `runs.json`. Its parts `build`, `rejected` and `confirm` are those of the second build; the other parts,
with the mutations, are older. The record of the first build is in the git history (`runs.json` at cbe6ec76).
The first checker failed on one cell (kernel memory, 9.04 GiB); we changed the method after seeing that: one theorem per
leaf, and integer arithmetic on recursors. The details, and the earlier conditional report, are in the git history.
