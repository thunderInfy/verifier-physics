# Streaming minimum with a rational witness

[`NumSpec.Edge.blockMin cost block xs`](Minimum.lean) scans the blocks in
input order. It evaluates `cost` once per witness occurrence, skips `none`
and keeps the first witness attaining the least finite cost. The nested
left folds carry just the best rational and its witness between blocks.
Only the proof uses `xs.flatMap block`.

- `blockMin_none_iff` proves that the result is `none` exactly when
  `cost` returns `none` for every witness in every generated block.
- `blockMin_spec` proves that a returned witness belongs to a generated
  block, has the reported cost and attains a minimum over all finite costs
  in those blocks.

This result concerns the supplied blocks. It does not derive a CFL formula
or prove optimality over actual levels.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-minimum/replay.py
```

[The replay](replay.py) appends the fragment after
[Quadratic.lean](../rational-quadratic/Quadratic.lean) and runs
`lean -j1 -DwarningAsError=true --stdin`. It requires exactly the
[35 inherited axiom reports](../rational-quadratic/README.md) followed by
the three reports for this module. `blockMin` uses no axioms. Both proofs
use only `propext`, `Classical.choice` and `Quot.sound`.

Kernel examples cover empty blocks, absent costs, strict improvement
and a tie across blocks.
