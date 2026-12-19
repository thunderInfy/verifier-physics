# Identical finite CFL optima can hide radii one and zero

A finite run of sharp bounds equal to one cannot certify the continuum
radius for arbitrary [`Flux` expressions](../Checker.lean). Write
`P(x) = max(x, 0)`. The [proof](Plateau.lean) compares two expressions.

| Expression | `MonotoneUnderCFL` holds exactly when |
| --- | --- |
| `F(p,q) = P(p) P(−q)` | `c ≤ 1` |
| `G_K(p,q) = F(p,q) − P(p−K)`, rational `K ≥ 1` | `c ≤ 0` |

For `F`, raising either neighbor preserves order. The center slopes are
`1 − λP(a)` on the negative side and `1 − λP(−d)` on the positive side.
Both are nonnegative in the unit CFL box. For `c > 1`, raising the center
from `(0,0,−1)` to `(0,1,−1)` at `λ = c` drops the update from zero to
`1 − c`. For `G_K`, raising the left state from `K` to `K+1` with both
other states zero drops the update from zero to `−λ` at `λ = c/(K+1)`
for every `c > 0`.

[`finite_plateau`](Plateau.lean) chooses **one** rational `K ≥ 1` at least
as large as every level in any given finite list. The fluxes agree for
every real `p ≤ K` and every `q`. On every subset of the list augmented
with `−1, 0, 1` that contains these three levels, [`HoldsOn`](../rational-levels/Levels.lean)
is equivalent to `c ≤ 1` for both fluxes. Both
[`levelOptimum`](../rational-optimum/Optimum.lean) calls therefore return
`some (1, w)`, with possibly different witnesses. Taking the union of
the levels in a finite run covers all its anchored prefixes.

The threshold depends on the finite table. The indistinguishable data are the
observed flux values and optima. The proof assumes neither Burgers consistency
nor a restricted input grammar.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages. From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-plateau/replay.py
```

[The replay](replay.py) preserves the 47 axiom reports and four evaluations
from the [optimum replay](../rational-optimum/replay.py), then checks nine
more reports and these four computed cutoffs. It rejects any extra output.

| Levels | `F` | `G₂` |
| --- | --- | --- |
| `[−1, 0, 1, 2]` | 1 | 1 |
| `[−1, 0, 1, 2, 3]` | 1 | 0 |
