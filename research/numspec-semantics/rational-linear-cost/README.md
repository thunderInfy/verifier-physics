# Candidate checks before the first hit

For any claim and natural `r ≥ 4`, [`prefix_miss_checks`](LinearCost.lean)
proves that a miss on [`levels B`](../rational-search/Search.lean) costs at
least `2 * r^3` candidate checks when `2 * r^2 ≤ B`.

With `H = r / 2` rounded down, `(2 * H + 1)^2 ≤ (r + 1)^2 ≤ 2 * r^2`.
The [height bound](../rational-encoding/Encoding.lean) puts every `i/1`
from zero through `H` in the prefix. These give at least `H + 1` distinct
values. The [exact miss count](../rational-miss/Miss.lean) is therefore
at least `3 * B * H`, and `3 * H ≥ r`.

[`linear_miss_checks`](LinearCost.lean) assumes `4 * r^2 ≤ N` and a miss
at every `B < N`. A fresh search of each prefix in `List.range N` costs
at least `4 * r^5` checks. Induction adds the single-prefix bound for each
size from `2 * r^2` through `N - 1`, covering at least `2 * r^2` misses.
The [schedule](../rational-counted/Counted.lean) counts candidate calls
only. The bound is independent of whether a search runs at `N`. It gives
no bit complexity, runtime or allocation bound.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-linear-cost/replay.py
```

[The replay](replay.py) retains the kernel examples and 11 evaluations.
It checks 49 [miss](../rational-miss/replay.py) reports, three
[encoding](../rational-encoding/replay.py) reports and three new reports
in order, including private names. Extra output fails.
