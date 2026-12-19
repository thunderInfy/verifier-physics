# Center-only search for local Rusanov flux

[Center.lean](Center.lean) proves that `searchCenter c xs` returns the exact
first witness of [searchQuadratic](../rational-quadratic/Quadratic.lean)
for [Paper.localFlux](../Checker.lean) at every rational bound `c` and on
every rational list `xs`. This includes ties, repeats and nonpositive bounds.

For a strict step `x < y`, the [outer tests](../rational-scores/Scores.lean)
require either `F(y,a) < F(x,a)` or `F(b,x) < F(b,y)`. The local flux is
[nondecreasing in its first argument and nonincreasing in its second](../rational-strict/Strict.lean).
Both tests fail. The search keeps the numeric steps, stable decreasing
magnitude sort and signed run collapse of [searchRuns](../rational-runs/Runs.lean).
It uses the same scores and [bestPairs](../rational-pairs/Pairs.lean) order
for the center block and stops at the first hit.

The proofs count checker calls only. The count never increases relative to
`searchRuns`. A hit saves at least the length of the collapsed list, since
even the successful step skips a full left block. A miss on `levels B` costs
`d * (d - 1)` calls for `d` distinct values, one third of the
[run count on a miss](../rational-run-cost/RunCost.lean). These results give
no bound on elapsed time or bit complexity.

## Evaluations for `Paper.spec`

| Input | Result | `searchCenter` calls | `searchRuns` calls |
| --- | --- | ---: | ---: |
| `levels 11` | Miss | 30 | 90 |
| `levels 12` | Hit | 8 | 29 |

The [replay](replay.py) compares the exact `lam`, `u` and `v` on the hit
and on a list with repeated values and tied magnitudes. Evaluating every
bound in `[20, 12, 8, 10, 11]` gives 82 center calls and 260 run calls in
total. These figures describe the specified inputs only.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-center/replay.py
```

The replay includes the [run-cost](../rational-run-cost/replay.py) and
[strict cutoff](../rational-strict/replay.py) kernel examples once. It
requires exactly 81 axiom reports and 27 evaluations, including the 70
reports and 21 evaluations from run-cost.
