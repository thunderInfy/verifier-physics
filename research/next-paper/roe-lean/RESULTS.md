# The lower bound 333/400 is proved in Lean conditional on the leaves; it is still open in Lean until all leaves are built

Proved now: the conditional theorem `lower_of_leaves` below, and, without a condition, 2 of the 24 sign cases (`sign_case`,
`hard_sign_case`). No novelty is claimed. Lean 4.30.0-rc1, Mathlib f369f66e, 2026-12-22.

## The conditional theorem, as compiled (`p` is the problem read from the bytes of the file)
```lean
theorem lower_of_leaves (H : ∀ k ∈ cases, ∀ C ∈ cellsOf k.mid, Passes k.system C.root) : p.LowerBound (333 / 400)
-- LowerBound c: ∀ g lam U1 U2 U3, p.Admissible g U1 U2 U3 → p.Defined g U1 U2 U3 → 0 < lam →
--   lam * p.S g U1 U2 U3 ≤ c → 0 < p.step g lam U1 U2 U3                       (Statement.lean, unchanged)
structure Case where (right mid nb : Bool) (wave : Wave)    -- face, sign of v2, sign of v_j; mixed | neg | pos | crossed
def cases : List Case := …                                  -- 24 of them (`cases_length`)
def cellsOf : Bool → List Cell | true => cells | false => negCells     -- 8 cells for v2 ≥ 0, 4 in |v2| for v2 ≤ 0
def Passes (S : System) (V : Gens) : Prop := ∃ tree, check S tree V = true  -- Checker.lean, unchanged
```
`H` is only this: for each of the 24 cases, the checker accepts some tree for every shared cell of its sign of v2 (144
statements). It claims nothing about coverage, signs or the flux. `lower_of_used_leaves` is the same conditional theorem with
`k.wave ≠ .crossed` added to `H`: the 4 cases w₋ > 0 > w₊ are impossible, so their leaves are not needed.

| piece | theorem | file |
|---|---|---|
| one link per face, signs as parameters | `right_of_passes`, `left_of_passes` | `Links` |
| the two proved cases are instances, by `rfl` | `system_sys`, `system_sysR` | `Systems` |
| empty sign combinations | `not_neg`, `not_pos`, `not_crossed`; together `wave_cases` | `Links` |
| coverage, from a checked cut tree with the 6 dropped cells | `Cut.sound`, `cut_ok`, `negCut_ok`, `covered` | `Coverage`, `Outer`, `LowerBound` |
| sign of v2, then cell and φ, then both faces | `faces` | `LowerBound` |
| scaling, and the sum of both faces at any h2, g | `flux_scale`, `speed_scale`, `pair_scale`, `flux_difference` | `LowerBound` |
| margin: S < T and λT < C1, no limit | `lower_of_used_leaves` | `LowerBound` |

All of these depend on `propext`, `Classical.choice`, `Quot.sound` only (`cut_ok`, `negCut_ok`: `propext`). No `sorry`, no
`native_decide`. v2 = 0 and points on cell faces need no limit: the links hold on the closed cells.

**Against `ROE_BOUND.md`:** no step was wrong. Lean replaces two arguments: T is chosen between S and C1/λ instead of letting T
decrease to S (section 3), and closed cells with `Face.lean` replace the density argument (section 8). For `pos` with v2 and v_j
of opposite signs, the certificate also lists the constraint w₊ > 0. No tree uses it, and our system leaves it out.

## Can the hypothesis be met? The smallest cell of each of the other 22 cases
Fewest leaves, the first on ties. Lean checked the certificate's tree under the system that occurs in `H`.

| v2 | face | v_j | speeds | cell | out / pos / mult | passed | s |
|---|---|---|---|---|---|---|---|
| + | right | + | mixed | 3 | 4 / 0 / 6 | yes | 19.4 |
| + | right | + | pos | 3 | 4 / 6 / 0 | yes | 8.7 |
| + | right | − | neg | 1 | 5 / 5 / 0 | yes | 9.5 |
| + | right | − | pos | 1 | 3 / 4 / 0 | yes | 7.2 |
| + | right | − | crossed | 1 | 4 / 0 / 3 | yes | 10.7 |
| + | left | + | mixed | 8 | 4 / 6 / 0 | yes | 18.4 |
| + | left | + | pos | 8 | 4 / 6 / 0 | yes | 9.4 |
| + | left | − | mixed | 8 | 15 / 25 / 0 | yes | 155.9 |
| + | left | − | neg | 8 | 16 / 2 / 0 | yes | 5.8 |
| + | left | − | crossed | 1 | 14 / 0 / 2 | yes | 6.6 |
| − | right | + | mixed | 4 | 13 / 14 / 6 | yes | 21.4 |
| − | right | + | neg | 1 | 17 / 2 / 4 | yes | 5.9 |
| − | right | + | pos | 4 | 14 / 9 / 0 | yes | 5.4 |
| − | right | + | crossed | 1 | 15 / 0 / 1 | yes | 6.8 |
| − | right | − | mixed | 4 | 4 / 6 / 0 | yes | 7.0 |
| − | right | − | neg | 4 | 4 / 6 / 0 | yes | 5.3 |
| − | left | + | mixed | 1 | 4 / 2 / 4 | yes | 6.5 |
| − | left | + | neg | 1 | 3 / 4 / 0 | yes | 3.8 |
| − | left | + | pos | 1 | 5 / 5 / 0 | yes | 4.1 |
| − | left | + | crossed | 1 | 4 / 0 / 3 | yes | 5.5 |
| − | left | − | mixed | 4 | 7 / 5 / 8 | yes | 12.8 |
| − | left | − | neg | 4 | 7 / 12 / 0 | yes | 4.7 |

**All 22 passed** (peak in the build at most 3.00 GiB). Each has a `pos` or a `mult` leaf, so each looks at the target.
**13 have no `mult` leaf**, so these cases don't exercise it here; (v_j, speeds) for v2 +, right: (+, pos), (−, neg), (−, pos); v2 +, left: (+, mixed), (+, pos), (−, mixed), (−, neg);
v2 −, right: (+, pos), (−, mixed), (−, neg); v2 −, left: (+, neg), (+, pos), (−, neg).
**7 of the 22 use no speed constraint**; (v2, face, v_j, speeds): (+, right, +, pos), (+, left, +, mixed), (+, left, +, pos),
(+, left, −, mixed), (−, right, −, mixed), (−, right, −, neg), (−, left, −, neg). A false speed constraint there, or a target that is too weak, is
caught only by the links, which are proved (see the mutations). The smallest cells of the two proved cases have `mult` leaves.

## Time and memory
**Stop rule: GO** (bars: 8 GB for each cell, 2 h for all leaves). The two largest untimed cells, run once with
`/usr/bin/time -v`, not split, with only the polynomials of `Systems.lean` imported (the links did not exist yet):

| cell | leaves | multiplier entries | wall (s) | peak (GiB) |
|---|---|---|---|---|
| v2 < 0, right, v_j > 0, both speeds negative, cell 3 (no root) | 206 | 635 | 127.65 | 4.59 |
| v2 < 0, right, v_j > 0, mixed, cell 2 (root) | 65 | 349 | 67.96 | 3.37 |

**Estimate for all 3905 leaves, not a measurement**, by the old counting rule: module times of a kind (root or no root), times
the larger of the ratios of leaves and of multiplier entries, plus one link per case (227 s; `Links` now serves all cases in 25 s).
- From the two proved cases, as before: 2999 s (50 min). With the two cells above added: **3172 s = 53 min, peak 4.59 GiB**.
- From the two cells above alone: 4516 s = 75 min. **Doubt:** small cell (+, left, −, mixed) 8 is slower per leaf than both: 40 leaves, 155.9 s in the build next to other jobs,
  83.8 s when run again (75 s of CPU, 3.15 GiB). Added to the cells above it gives 58 min; all root leaves at its rate,
  the most pessimistic, 5557 s = **93 min**, still below 2 h.

| module | wall (s) | peak (GiB) |
|---|---|---|
| 8 cells of (left, −, v2 > 0, `pos`), 461 leaves; 8 of (right, −, v2 > 0, `mixed`), 153 leaves (medians of 3) | 103.7; 174.9 | 3.65; 4.03 |
| `Systems`; `CellsNeg`; `Links`; `Coverage`; `Outer`; `LowerBound` | 6.3; 5.1; 25.5; 10.0; 8.4; 14.6 | 2.43 |

## Mutations
| change | what Lean reports |
|---|---|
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
| older, hard proved case: φ or a multiplier less 10 % | a `mult` leaf fails; φ at another generator less 10 % or that multiplier plus 10 % **pass**: slack, not a hole |
| older: `/(2*sqrt` to `/(3*sqrt` in the bytes; also with `p` rewritten | `reads` fails; `depth_flux` and `defined` fail |

## Not proved
- **The lower bound itself.** `lower_of_leaves` is conditional, and the trees of the other 22 cases (3291 of 3905 leaves) are
  not built, apart from the cells above. Next: generate and build them, then apply the theorem.
- `speed` is declared in the problem file. Nobody proves here that abs(m/h) + sqrt(g*h) is the largest wave speed of the PDE flux.

## Trusted, and how to run it
Trusted: Lean's kernel, Mathlib, the three axioms, `Statement.lean` with the JSON reader, and the comparison of the bytes with
`problem.json` (`tests/test_roe_lean.py`; CI does not run Lean). Cells, φ, cuts, trees, multipliers and the systems are not trusted.
`check.py write`, then `build`, `measure`, `estimate`, `mutants`; records: `runs.json`. `build` also writes the cell modules
that are not in git (sha256: `cells.sha256`). The first checker failed on one cell (kernel memory, 9.04 GiB); we changed the
method after seeing that: one theorem per leaf, and integer arithmetic on recursors. The details are in the git history.
