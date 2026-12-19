# Least state height for a local Rusanov counterexample

For any rational CFL bound `c`, [`localMinHeight`](Minimal.lean) returns
`none` exactly when `c ≤ 1/3`. For every natural `H`, `localMinHeight_iff` proves

```text
(∃ xs : List ℚ, HeightBound xs H ∧ ¬ HoldsOn ⟨Paper.localFlux, c⟩ xs) ↔
  ∃ h, localMinHeight c = some h ∧ h ≤ H
```

[`HeightBound`](../rational-height/Height.lean) requires each state magnitude
to equal `p/q` for naturals `p ≤ H` and `1 ≤ q ≤ H`. Height zero permits only
the empty list. Height leaves the step ratio unrestricted.
[`HoldsOn`](../rational-levels/Levels.lean) requires order preservation for
every positive real step ratio and every ordered pair of triples from the
list satisfying both box conditions.

## Computing the first failure

The [global cutoff](../rational-gap/Gap.lean) is `1/3`. Above it, the
[sharp height bounds](../rational-height/README.md) give the following cases.

| Bound | Least height | Levels |
| --- | --- | --- |
| `c > 1` | 1 | `[−1, 0, 1]` |
| `1/2 < c ≤ 1` | 2 | `[−1/2, 1/2, 1]` |
| `1/3 < c ≤ 1/2` | `k + 2` | `[−x, x, y]` |

In the last row set `t = 2c/(3c−1)` and `k = Nat.sqrt ⌊t⌋₊ ≥ 1`.
For `n ≥ 2` the sharp cutoff gives the equivalences

```text
Failure possible at height n+1  ↔  c > n²/(3n²−2)  ↔  t < n²  ↔  k < n
```

If `t = k²`, height `k+1` is still safe. The first failing index is
`n = k+1`, giving height `k+2`. Set `x = (n−1)/n` and `y = n/(n+1)`.

For example, `c = 1` first fails at height 2. For `c = 1/2, 2/5, 9/25`
the values of `t` are respectively `2, 4, 9`, giving heights `3, 4, 5`.
At `c = 2000000000001/5999999999999`, `t = 10¹² + 1/2` gives height `1000002`.

When the minimum is `some h`, `localHeightWitness_spec` proves that
`localHeightLevels h` has length at most three and satisfies `HeightBound`
at `h`. [`searchQuadratic`](../rational-quadratic/Quadratic.lean) on those
levels and `localHeightWitness c` return the same witness, which passes
[`check`](../Checker.lean). Both the minimum and the witness are absent
for `c ≤ 1/3`.

## Offline replay

Set `LEAN_PATH` to the absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages, separated by colons.
Run from the repository root

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-minimal/replay.py
```

[The replay](replay.py) appends `Minimal.lean` to the
[height module](../rational-height/replay.py) and runs
`lean -j1 -DwarningAsError=true --stdin`. It checks the complete ordered
transcript including the inherited 80 axiom reports and 10 evaluations,
five new axiom reports and seven pairs of minimum and witness checks.
