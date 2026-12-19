# Three candidates per level for one increasing pair

[Shortlist.lean](Shortlist.lean) fixes an increase from `x` to `y` and a list
`zs` of `n` rational levels. For each of the three [placements](../rational-search/Search.lean),
`shortlist` emits one block of `n` witnesses. `shortlist_length` proves the
total is exactly `3n`, counting duplicates, even for unsorted input.

- On the left and right, the [flux tests](../rational-scores/Scores.lean)
  ignore the far slot, so we repeat the fixed center value there.
- In the center, one [suffix scan](../rational-pairs/Pairs.lean) chooses the
  two score maximizers independently. For levels in nonincreasing order of
  absolute value, every neighbor pair has a suffix choice with both scores
  at least as high and maximum magnitude no larger. `center_dominates`
  transfers acceptance to that choice.

For `x < y` and this ordering, `shortlist_iff` proves that some witness
passes exactly when some placement over all `n²` neighbor pairs passes.
The endpoints need not occur in `zs`. Ties, repeated levels and nonpositive
bounds are allowed. The count covers one increase and excludes sorting,
selection of adjacent pairs and the bit cost of rational arithmetic.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-shortlist/replay.py
```

[replay.py](replay.py) checks all 27 axiom reports in order, including
13 shared reports, five for pairs, six for scores and three for the shortlist.
Kernel examples check a unique mixed-neighbor hit, tied scores and a miss
at the strict inequality boundary.
