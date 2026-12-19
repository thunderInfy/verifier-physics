# Real CFL bounds and rational refutations

[Real.lean](Real.lean) connects real bounds to the unchanged
[rational checker](../Checker.lean) for every `Flux`.

* `NumSpec.real_failure_iff` says a real bound `c` fails exactly when the
  checker accepts a witness at some rational `q < c`. For a positive ratio,
  a negative bound gives an empty box and zero allows only the zero triple.
  A strict drop therefore requires `c > 0`. By continuity of `H`, reducing
  the ratio slightly preserves the drop. All six products of the ratio
  with absolute state values are then strictly below `c`. Choose a rational
  between their maximum and `c` and apply
  [`check_complete`](../rational-complete/Complete.lean). Conversely, a
  checked violation still fits in the larger box.
* `NumSpec.real_holds_iff` follows by negation and rational completeness.
  The bound `c` holds exactly when every smaller rational claim holds.

These are existence and equivalence results. They give no algorithm for
reading an arbitrary real or deciding every claim by witness search.

## Which fluxes work at every bound?

`NumSpec.unbounded_iff_constant` characterizes these fluxes by
`F(p,q) = F(0,0)` for all real inputs, where `F(p,q) = eval p q f`.
For ordered triples the imbalance `F(b,d) − F(a,b)` cannot increase.
Otherwise a large enough ratio would reverse the updated centers, and
we could choose a bound containing both triples.

For `x < y`, raising one outer state at a time puts both diagonal values
between `F(x,y)` and `F(y,x)`. Raising the center of `(x,x,x)` to `y`
forces `F(y,x) ≤ F(x,y)`, so all four values agree. Comparing with zero
gives the result. Conversely, a constant flux leaves the center unchanged.

## Offline replay

From the repository root, set `LEAN_PATH` to the absolute library directories
of the pinned prebuilt packages, separated by colons. Run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-real/replay.py
```

[replay.py](replay.py) extends the [rational completeness replay](../rational-complete/replay.py)
with `Real.lean` immediately after `Complete.lean`. It uses the
[pinned toolchain](../../../lean/lean-toolchain) and
`lean -j1 -DwarningAsError=true --stdin`. It requires exactly the five
inherited axiom reports followed by the three above in order, each listing
only `propext`, `Classical.choice` and `Quot.sound`.
