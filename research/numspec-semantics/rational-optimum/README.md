# Sharp CFL bounds on finite levels

[`NumSpec.Edge.levelOptimum f xs`](Optimum.lean) computes the largest safe
rational CFL bound on the supplied levels or reports that all bounds are
safe. The proofs cover any flux expression, list order and multiplicity.
[`HoldsOn`](../rational-levels/Levels.lean) requires order preservation for
every positive real step ratio and every ordered pair of triples from
`xs³` in the corresponding CFL box. The result says nothing about sharpness
on a continuous state space.

- `levelOptimum_none_iff` proves that `none` means exactly that every rational
  bound is safe. This includes empty lists and lists with just one distinct level.
- `levelOptimum_spec` proves that for `some (r, w)`, both triples use only
  listed levels and `w` has nonnegative cutoff `r`. A rational bound `c`
  is safe exactly when `c ≤ r`. Equality is safe even when `r = 0`.

**Rebuild the ratio** with `candidate ⟨f, c⟩ (w.u, w.v)`. The stored ratio
uses bound `1`. The [checker](../Checker.lean) accepts the rebuilt witness
exactly when `r < c`, so one endpoint pair certifies every larger bound.

The scan uses the two sorts from [quadratic search](../rational-quadratic/Quadratic.lean).
Each strictly increasing adjacent step generates a shortlist at bound `1`
using the shared descending magnitude order. Ties give empty blocks.
For `n` input entries, [`blockMin`](../rational-minimum/Minimum.lean) scans
at most `3n(n − 1)` candidates across the blocks. It keeps the first pair
attaining the least finite [cutoff](../rational-cutoff/Cutoff.lean).
Changing the bound preserves the shortlisted endpoints, so one scan suffices.

## Examples

| Flux | Levels | Largest safe bound |
| --- | --- | --- |
| `Paper.localFlux` | `[-2/5, 2/5]` | `1` |
| `Paper.localFlux` | `[-2/5, 2/5, 1/2]` | `5/13` |
| `F(p,q) = −p` | `[0, 1]` | `0` |
| `F(p,q) = 0` | `[0, 1]` | Unbounded (`none`) |

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages. From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-optimum/replay.py
```

[The replay](replay.py) extends the [levels replay](../rational-levels/replay.py)
with the cutoff, minimum and optimum fragments. It requires exactly 47 ordered
axiom reports followed by the four results above.
