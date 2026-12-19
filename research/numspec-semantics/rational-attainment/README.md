# Four levels attain the Burgers CFL bound

[Attainment.lean](Attainment.lean) defines a [flux expression](../Checker.lean)
with `P(x) = max(x, 0)`, `u = P(p)` and `v = P(−q)`.

```text
F(p,q) = max(max(u²/2, v²/2), u v)
```

On the diagonal one part vanishes and the other has magnitude `|p|`, so
`F(p,p) = p²/2`. Scaling both states by any `t ≥ 0` scales each branch by
`t²`. For every real `c`, `monotoneUnderCFL_iff` proves that the update
preserves order exactly when `c ≤ 1`.

## Why one is sharp

Fix `0 ≤ y ≤ M` and increase the first argument of `G(x,y) = max(max(x²/2, y²/2), x y)`
from `x` to `X` within `[0,M]`. Each branch is nondecreasing. The three
increments are `X − x` times `(X + x)/2`, `0` and `y`, respectively.
Each branch at `X` is therefore at most `G(x,y) + M (X − x)`, so the
same holds for their maximum.

For `c ≤ 1` take `M = 1/λ`. A center move from `b` to `B ≥ b` increases
the outgoing flux and decreases the incoming flux by a combined amount
at most

```text
M ((P(B) − P(b)) + (P(−b) − P(−B))) = M (B − b).
```

Multiplication by `λ` cancels `M`, so the update cannot decrease.
Increasing either outer state also preserves order by monotonicity of
`G` and its symmetry.

For `c > 1`, set `λ = c` and move from `(0, 1/2, −1)` to `(0, 1, −1)`.
Both triples lie in the box. The incoming flux stays zero while the
outgoing flux rises from `1/2` to `1`. The update drops by `(c − 1)/2`.

Thus every rational list containing these four levels, in any order and
with any extra entries, has [`HoldsOn`](../rational-levels/Levels.lean)
exactly for rational `c ≤ 1`. The failure at `2` rules out `none`.
Applying [`levelOptimum_spec`](../rational-optimum/Optimum.lean) at `1`
and at the returned cutoff proves `levelOptimum F xs = some (1, w)`
for some witness `w`.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages. From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-attainment/replay.py
```

[The replay](replay.py) preserves the [optimum replay](../rational-optimum/replay.py)
inventory of 47 axiom reports and four evaluations. It adds 11 reports and
checks that the cutoff on `[0, 1/2, 1, −1]` evaluates to `some 1`.
