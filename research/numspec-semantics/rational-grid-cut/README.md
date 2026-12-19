# A common cutoff for rounded proposals on three levels

Fix a natural number `K ≥ 3`. Use exact rationals and write

```text
x = 1 − 1/K               xs = [−x, x, 1]
s = 1/(2K)                T = K/(3K − 2)
m = floor(2K/3 + 1/2)
```

Rounding `1/3` to the nearest multiple of `s` gives `m s`, with half ties
rounded upward. For **every integer** `j`, [GridCut.lean](GridCut.lean)
proves

```text
m s ≤ T < (m + 1) s
HoldsOn ⟨Paper.localFlux, j s⟩ xs  ↔  j ≤ m.
```

Thus testing order on these levels at the supplied grid value gives the
same verdict as comparing that value with the rounded third.
[`HoldsOn`](../rational-levels/Levels.lean) quantifies over all positive
real step ratios and all ordered pairs of triples on the listed levels
inside the CFL box at the supplied bound.

For binary precision `p ≥ 2` including the leading bit, `K = 2^p` gives
the spacing `s = 2^(−p−1)` in `[1/4, 1/2)` for normal values. The theorem
takes the grid index as input. It assumes no source precision, decoding
rule or method of obtaining `j`. It gives no equivalence to the global
real claim at the original proposal and makes no claim about machine
evaluation of the flux.

## Why the same index works

* `grid_nearest_bound` holds for every natural `K`. The floor inequalities
  give `6m ≤ 4K + 3` and `4K < 6m + 3`. Casting these back to integers
  gives `|3m − 2K| ≤ 1` by integer arithmetic.
* `grid_cut` accepts any integer `m` satisfying that bound. In units of
  `s`, the cutoff is `2K²/(3K − 2) = 2K/3 + 4K/(3(3K − 2))`. For
  `K > 2` the correction lies strictly between `1/3` and `2/3`.
  Since `m` is within `1/3` of `2K/3`, the cutoff lies strictly between
  `m` and `m + 1` in these units. Lean proves the stated weak lower
  and strict upper bounds by multiplying out the positive denominators.
* `local_three_grid_iff` uses the same integer hypothesis. With `y = 1`,
  [`local_three_iff`](../rational-three/Three.lean) gives the bound
  `1/(1 + 2x) = T`. The two inequalities reduce `j s ≤ T` to `j ≤ m`
  because there is no integer between `m` and `m + 1`.
* `local_three_grid_floor_iff` supplies the floor index directly.

At `K = 2` the correction reaches `2/3`. The nearest index is `m = 1`,
yet `j = 2` gives `j s = T = 1/2`, where order still holds.
`local_three_grid_two` applies the three-level theorem and checks the
arithmetic in the kernel.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
containing the prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-grid-cut/replay.py
```

The [driver](replay.py) appends one stage to the complete
[fixed-witness replay](../rational-fixed-witness/replay.py), keeping
both the source and expected transcript as exact prefixes. It runs
`lean -j1 -DwarningAsError=true --stdin` once and requires exit zero,
empty standard error and the exact ordered output of 469 distinct
axiom reports and 240 distinct evaluations. All five new reports list
only `propext`, `Classical.choice` and `Quot.sound`.

Python independently computes the nearest index and cutoff with
`Fraction` and checks strict separation. The five evaluations compare
Lean's index and `1/(1 + 2x)` against these values, check both strict
inequalities and run [`searchQuadratic`](../rational-quadratic/Quadratic.lean)
at both endpoints. Each search returns no witness at `m s` and finds
one at `(m + 1) s`.

| K | m | 3m − 2K |
| --- | ---: | ---: |
| 3 | 2 | 0 |
| 4 | 3 | 1 |
| 2^105 | 27043212804868893898596335048021 | −1 |
| 2^106 | 54086425609737787797192670096043 | 1 |
| 2^107 | 108172851219475575594385340192085 | −1 |

The proofs rely on the Lean kernel, the pinned libraries and the
reported axioms. The example checks also trust Python, source assembly,
Lean evaluation and process I/O. The universal proofs use no example
outputs.
