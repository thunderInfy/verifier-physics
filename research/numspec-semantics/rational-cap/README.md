# Exact local Rusanov threshold for 64 slots

For every rational CFL proposal `c`, [`local_cap_iff`](Cap.lean) proves
that [`HoldsOn`](../rational-levels/Levels.lean) for the first 64
[decoded slots](../rational-search/Search.lean) is equivalent to
`c ≤ 8/23`. Repetitions and failed decodes count toward the length.

`localLeast_cap_iff` gives the strict threshold for the demo transport's
prefix cap. The [first checked failure](../rational-least/Least.lean)
fits exactly when **`8/23 < c`**. At `c ≤ 1/3` the guard returns `none`.
For `1/3 < c ≤ 8/23` the first failure exists at a length greater than 64.
This result concerns prefix length alone. It gives no guarantee about
digit limits, continuum safety or running time.

## Why signs matter

The [magnitude gap](../rational-spacing/Spacing.lean) must allow
`(4/7)/(3/5) = 20/21`, giving at best `21/61 < 8/23`.
But only `-4/7` occurs. When the speed increases to `|y|`, the old
center and the fixed neighbor both have magnitude strictly below `|y|`.
[`local_span_safe`](Cap.lean) bounds their distance by `2ρ |y|`,
which suffices for the center increment at `c ≤ 1/(1 + 2ρ)`.

The kernel checks coverage by 37 signed states and compares pairs.
At `ρ = 15/16`, each smaller state lies in `[-ρ |y|, ρ |y|]` except
when `|y| = 3/5`. There the interval `[-4/7, 1/2]` has width
`15/14 ≤ 9/8 = 2ρ |y|`. This proves safety through equality.

Already at length 62, the ordered triples `u = (3/4, -4/5, 3/4)` and
`v = (3/4, -3/4, 3/4)` with step ratio `c/(4/5)` give an update difference
of `H(v) - H(u) = (1 - 23c/8)/20`. The [checker](../Checker.lean) therefore accepts
the drop above the threshold. [Search completeness](../rational-levels/Levels.lean)
and `localLeast_spec` transfer the result to the first successful length.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned prebuilt packages](../../../lean/lake-manifest.json). From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-cap/replay.py
```

[The replay](replay.py) appends Cap to the [Least module](../rational-least/replay.py)
and checks the complete ordered output of `lean -j1 -DwarningAsError=true --stdin`.
It retains all 49 inherited examples, 110 axiom reports and 21 evaluations.
The 11 new reports include private helpers. Four evaluations check both
signs of `4/7` and the witness at `8/23` and `7/20`.
